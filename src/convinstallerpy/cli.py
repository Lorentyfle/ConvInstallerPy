"""The convinstaller command: probe script, machine profile, build folder.

Each subcommand is a thin layer over the Python API, so both give the same
result:

- probe-script: write collect_machine_info.sh (machine.probe).
- detect: assemble profile.toml from a probe output and a preset
  (machine.assemble).
- generate: write the build folder of a code (build.generate).

Running builds (convinstaller build) comes with milestone 5.
"""

import argparse
import sys
import tomllib
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import convinstallerpy
from convinstallerpy.build.codes import CODES
from convinstallerpy.build.generate import BACKENDS, Generated, generate
from convinstallerpy.machine.assemble import (
    Assembly,
    assemble_profile,
    available_presets,
)
from convinstallerpy.machine.probe import write_probe_script
from convinstallerpy.machine.profile import (
    Profile,
    ProfileError,
    read_profile,
    write_profile,
)
from convinstallerpy.vasp.check import (
    CHECK_MODES,
    Issue,
    check_incar,
    format_issues,
    raise_for,
)
from convinstallerpy.vasp.incar import Incar
from convinstallerpy.vasp.incar_file import read_incar
from convinstallerpy.vasp.online import WikiError
from convinstallerpy.vasp.stub import Stub, write_stub
from convinstallerpy.vasp.update import (
    Report,
    Snapshot,
    UpdateError,
    accept,
    age_warning,
    cache_folder,
    cached_notes,
    current_table,
    update,
)


class CommandError(Exception):
    """An error of the user's input, reported as one line without traceback."""


def main(argv: Sequence[str] | None = None) -> int:
    """Run the convinstaller command.

    Args:
        argv: Arguments without the program name; None reads sys.argv.

    Returns:
        Exit status: 0 on success, 1 on an error of the input.
    """
    parser: argparse.ArgumentParser = _parser()
    arguments: argparse.Namespace = parser.parse_args(argv)
    try:
        arguments.run(arguments)
    except (
        CommandError,
        ProfileError,
        ValueError,
        OSError,
        WikiError,
        UpdateError,
    ) as error:
        print(f"convinstaller: error: {error}", file=sys.stderr)
        return 1
    return 0


def _parser() -> argparse.ArgumentParser:
    """Parser of the command and its subcommands.

    Returns:
        The parser; each subcommand sets "run", the function to call.
    """
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        prog="convinstaller",
        description=(
            "Install VASP, LAMMPS and CONQUEST on any machine. Steps: "
            "probe-script, run the probe on the machine, detect, check "
            "profile.toml, generate."
        ),
    )
    parser.add_argument(
        "--version", action="version", version=convinstallerpy.__version__
    )
    commands: Any = parser.add_subparsers(
        title="commands", dest="command", required=True
    )

    probe: argparse.ArgumentParser = commands.add_parser(
        "probe-script",
        help="write collect_machine_info.sh, to run on the machine itself",
        description=(
            "Write the probe script. Run it on the machine to install on (not "
            "in a container): bash collect_machine_info.sh > machine.txt"
        ),
    )
    probe.add_argument(
        "--output",
        type=Path,
        default=Path("."),
        help="folder to write the script into (default: current folder)",
    )
    probe.set_defaults(run=_probe_script)

    detect: argparse.ArgumentParser = commands.add_parser(
        "detect",
        help="write profile.toml from a probe output and a preset",
        description=(
            "Assemble the machine profile: defaults < preset < probe output < "
            "known-issue rules < --set values. Check the written file before "
            "generating."
        ),
    )
    detect.add_argument(
        "--from",
        dest="probe_output",
        type=Path,
        default=None,
        help="output of collect_machine_info.sh (default: none, preset only)",
    )
    detect.add_argument(
        "--preset",
        default=None,
        help=(
            f"shipped preset ({', '.join(available_presets())}) or path of a "
            ".toml preset (default: none)"
        ),
    )
    detect.add_argument(
        "--set",
        dest="overrides",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help=(
            "set a profile value, e.g. host.admin_privileges=true; VALUE is "
            "read as TOML, else as text; repeatable (default: none)"
        ),
    )
    detect.add_argument(
        "--output",
        type=Path,
        default=Path("profile.toml"),
        help="profile file to write (default: profile.toml)",
    )
    detect.add_argument(
        "--force",
        action="store_true",
        help="overwrite an existing profile file (default: refuse)",
    )
    detect.set_defaults(run=_detect)

    build: argparse.ArgumentParser = commands.add_parser(
        "generate",
        help="write the build folder of a code (nothing is built)",
        description=(
            "Write <output>/<code>-<version>-<backend>/: recipe, Slurm job, "
            "profile, plan and README. Nothing is built."
        ),
    )
    build.add_argument("code", choices=sorted(CODES), help="code to build")
    build.add_argument(
        "--profile",
        type=Path,
        default=Path("profile.toml"),
        help="machine profile (default: profile.toml)",
    )
    build.add_argument(
        "--backend",
        choices=BACKENDS,
        default=None,
        help="default: native when the machine allows it, apptainer otherwise",
    )
    build.add_argument(
        "--version",
        dest="code_version",
        default=None,
        help="code version (default: the recipe's)",
    )
    build.add_argument(
        "--prefix",
        default=None,
        help="native installation folder (default: $HOME/software/<code>/<version>)",
    )
    build.add_argument(
        "--output",
        type=Path,
        default=Path("."),
        help="folder in which the build folder is made (default: current folder)",
    )
    build.set_defaults(run=_generate)
    _vasp_parser(commands)
    return parser


def _vasp_parser(commands: Any) -> None:
    """Add "convinstaller vasp" and its subcommands.

    Args:
        commands: The subparsers of the main parser.
    """
    vasp: argparse.ArgumentParser = commands.add_parser(
        "vasp",
        help="VASP keyword library: wiki update, editor stub, INCAR check",
        description=(
            "Keep the VASP wiki copy up to date (update, then accept), write the "
            "editor stub, check an INCAR."
        ),
    )
    actions: Any = vasp.add_subparsers(title="actions", dest="action", required=True)
    cache_help: str = (
        "cache folder (default: $CONVINSTALLER_CACHE, "
        "else ~/.cache/convinstallerpy/vasp)"
    )

    update: argparse.ArgumentParser = actions.add_parser(
        "update",
        help="download the INCAR tag pages and report the changes (nothing used yet)",
    )
    update.add_argument("--cache", type=Path, default=None, help=cache_help)
    update.set_defaults(run=_vasp_update)

    accept: argparse.ArgumentParser = actions.add_parser(
        "accept", help="use the last download (after reading its report)"
    )
    accept.add_argument("--cache", type=Path, default=None, help=cache_help)
    accept.set_defaults(run=_vasp_accept)

    stub: argparse.ArgumentParser = actions.add_parser(
        "stub",
        help="write the editor stub of Incar (wiki text on hover, tags of your VASP)",
    )
    stub.add_argument(
        "--output",
        type=Path,
        default=Path("typings"),
        help="typings folder of your workspace (default: typings)",
    )
    stub.add_argument(
        "--vasp-version",
        default=None,
        help="leave out the tags newer than this VASP version (default: keep all)",
    )
    stub.add_argument("--cache", type=Path, default=None, help=cache_help)
    stub.set_defaults(run=_vasp_stub)

    check: argparse.ArgumentParser = actions.add_parser(
        "check", help="check an INCAR file against the wiki"
    )
    check.add_argument("incar", type=Path, help="INCAR file to check")
    check.add_argument(
        "--vasp-version",
        default=None,
        help="VASP version that will run it (default: no version check)",
    )
    check.add_argument(
        "--check",
        choices=CHECK_MODES,
        default="warn",
        help="error: exit 1 on an error (default: warn)",
    )
    check.add_argument(
        "--notes",
        action="store_true",
        help="also print the infos (wiki notes other than warnings)",
    )
    check.add_argument("--cache", type=Path, default=None, help=cache_help)
    check.set_defaults(run=_vasp_check)


def _vasp_update(arguments: argparse.Namespace) -> None:
    """Download the wiki pages into the pending copy and print the report.

    Args:
        arguments: Parsed arguments (cache).
    """
    report: Report = update(folder=arguments.cache)
    print(report.text(), end="")
    print(f"Report kept in {cache_folder(arguments.cache) / 'pending' / 'report.md'}")


def _vasp_accept(arguments: argparse.Namespace) -> None:
    """Make the pending copy the copy in use.

    Args:
        arguments: Parsed arguments (cache).
    """
    snapshot: Snapshot = accept(arguments.cache)
    print(f"Accepted the copy of {snapshot.fetched_at} ({len(snapshot.pages)} pages).")


def _vasp_stub(arguments: argparse.Namespace) -> None:
    """Write the editor stub.

    Args:
        arguments: Parsed arguments (output, vasp_version, cache).
    """
    stub: Stub = write_stub(arguments.output, arguments.vasp_version, arguments.cache)
    print(
        f"Wrote {stub.path} ({stub.fields} tags; wiki text: {stub.source or 'none'})."
    )
    if stub.hidden:
        print(
            f"Left out, newer than VASP {arguments.vasp_version}: "
            + ", ".join(stub.hidden)
        )
    warning: str | None = age_warning(arguments.cache)
    if warning:
        print(f"Warning: {warning}")


def _vasp_check(arguments: argparse.Namespace) -> None:
    """Check an INCAR file and print the issues.

    Args:
        arguments: Parsed arguments (incar, vasp_version, check, notes, cache).

    Raises:
        CommandError: The file does not exist.
        CheckError: An error and --check error.
    """
    if not arguments.incar.is_file():
        raise CommandError(f"{arguments.incar} not found")
    incar: Incar
    extra: dict[str, str]
    incar, extra = read_incar(arguments.incar)
    warning: str | None = age_warning(arguments.cache)
    if warning:
        print(f"Warning: {warning}")
    issues: list[Issue] = check_incar(
        incar,
        extra=extra,
        vasp_version=arguments.vasp_version,
        notes=cached_notes(arguments.cache),
        table=current_table(arguments.cache),
    )
    text: str = format_issues(issues, infos=arguments.notes)
    print(text or f"{arguments.incar}: no issue.")
    raise_for(issues, arguments.check)


def _probe_script(arguments: argparse.Namespace) -> None:
    """Write the probe script and say how to run it.

    Args:
        arguments: Parsed arguments (output).

    Raises:
        CommandError: The output folder does not exist.
    """
    folder: Path = arguments.output
    if not folder.is_dir():
        raise CommandError(f"{folder} is not a folder")
    path: Path = write_probe_script(folder)
    print(f"Wrote {path}")
    print(f"Run it on the machine itself: bash {path} > machine.txt")


def _detect(arguments: argparse.Namespace) -> None:
    """Assemble and write the profile, and report what to check.

    Args:
        arguments: Parsed arguments (probe_output, preset, overrides, output,
            force).

    Raises:
        CommandError: Neither --from nor --preset, an existing output without
            --force, or a --set without "=".
    """
    if arguments.probe_output is None and arguments.preset is None:
        raise CommandError("give --from <probe output>, --preset <name>, or both")
    output: Path = arguments.output
    if output.exists() and not arguments.force:
        raise CommandError(
            f"{output} exists (it may hold your edits): use --force to overwrite, "
            "or --output for another file"
        )
    probe_text: str | None = None
    if arguments.probe_output is not None:
        probe_text = arguments.probe_output.read_text(encoding="utf-8")
    overrides: dict[str, Any] = _parse_overrides(arguments.overrides)
    assembly: Assembly = assemble_profile(
        probe_text=probe_text, preset=arguments.preset, overrides=overrides
    )
    write_profile(assembly.profile, output)
    print(f"Wrote {output}")
    _report("Preset and probe disagree", assembly.conflicts)
    _report("Known-issue rules applied", assembly.applied_rules)
    _report("Values from the preset, not yet checked here", assembly.unverified)
    print(f"Check {output} (its [sources] table says where each value comes from),")
    print(f"then: convinstaller generate <code> --profile {output}")


def _generate(arguments: argparse.Namespace) -> None:
    """Write the build folder and report what to read.

    Args:
        arguments: Parsed arguments (code, profile, backend, code_version,
            prefix, output).

    Raises:
        CommandError: The profile file does not exist.
    """
    if not arguments.profile.is_file():
        raise CommandError(
            f"{arguments.profile} not found: write it with convinstaller detect"
        )
    profile: Profile = read_profile(arguments.profile)
    generated: Generated = generate(
        arguments.code,
        profile,
        arguments.output,
        backend=arguments.backend,
        version=arguments.code_version,
        prefix=arguments.prefix,
    )
    print(f"Wrote {generated.folder} ({generated.backend}): nothing is built yet.")
    _report("Files", generated.files)
    _report("Read before building", generated.messages)
    print(f"How to build: {generated.folder / 'README.md'}")


def _parse_overrides(pairs: Sequence[str]) -> dict[str, Any]:
    """Profile values given as KEY=VALUE.

    VALUE is read as a TOML value (true, 4, "text", ["a", "b"]); a VALUE
    that is not TOML is kept as text, so host.os_id=ubuntu needs no quotes.

    Args:
        pairs: The --set arguments.

    Returns:
        Values by dotted key (checked later against the schema).

    Raises:
        CommandError: An argument without "=".
    """
    overrides: dict[str, Any] = {}
    pair: str
    for pair in pairs:
        key: str
        separator: str
        text: str
        key, separator, text = pair.partition("=")
        if not separator or not key.strip():
            raise CommandError(f"--set {pair!r}: expected KEY=VALUE")
        value: Any
        try:
            value = tomllib.loads(f"value = {text}")["value"]
        except tomllib.TOMLDecodeError:
            value = text
        overrides[key.strip()] = value
    return overrides


def _report(title: str, lines: Sequence[str]) -> None:
    """Print a titled list, or nothing when it is empty.

    Args:
        title: Title of the list.
        lines: Its items.
    """
    if not lines:
        return
    print(f"{title}:")
    line: str
    for line in lines:
        print(f"  - {line}")
