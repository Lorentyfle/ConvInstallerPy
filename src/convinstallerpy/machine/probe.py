"""Read the output of the probe script, collect_machine_info.sh.

The probe runs on the machine itself (see docs/spec/machine-profile.qmd) and
prints one section per command::

    ===== <name>
    $ <command>
    <output lines>
    [exit <code>]

This module splits that text into sections. It does not interpret them: that
is the job of detect.py.
"""

import re
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

PROBE_SCRIPT_NAME: str = "collect_machine_info.sh"
"""File name of the probe script, shipped inside this package."""

_MISSING_MARKERS: tuple[str, ...] = (
    "command not found",
    "No such file or directory",
    "cannot access",
)
"""Texts meaning that the command or file probed does not exist.

They are looked for as well as the exit code: outputs of the first version of
the probe (before pipefail) could end with "[exit 0]" for a missing command
followed by "| head".
"""

_EXIT_LINE: re.Pattern[str] = re.compile(r"^\[exit (-?\d+)\]$")
"""Last line of a section."""


@dataclass(frozen=True)
class ProbeSection:
    """One section of the probe output: one command and what it printed."""

    name: str
    """Name of the section, e.g. "nvidia_smi_query"."""

    command: str
    """Command line as the probe ran it ("" if the section has none)."""

    output: str
    """What the command printed (stdout and stderr), without the exit line."""

    exit_code: int | None
    """Exit code of the command, None if the section has no exit line."""

    @property
    def ok(self) -> bool:
        """True if the command exists and succeeded.

        Returns:
            False when the exit code is not 0 or when the output says the
            command or file is missing, True otherwise.
        """
        succeeded: bool = self.exit_code in (0, None)
        missing: bool = any(marker in self.output for marker in _MISSING_MARKERS)
        return succeeded and not missing


def parse_probe_output(text: str) -> dict[str, ProbeSection]:
    """Split the output of the probe script into its sections.

    Lines before the first section (the header comment) and comment lines
    starting with "# " between sections are ignored. A section without an exit
    line (the module system one) gets exit_code None. Unknown text never raises:
    a damaged file gives fewer sections, not an error.

    Args:
        text: Whole output of collect_machine_info.sh.

    Returns:
        The sections by name, in file order. If a name appears twice, the last
        section wins.
    """
    sections: dict[str, ProbeSection] = {}
    name: str | None = None
    body: list[str] = []
    line: str
    for line in text.splitlines():
        if line.startswith("===== "):
            if name is not None:
                sections[name] = _make_section(name, body)
            name = line[len("===== ") :].strip()
            body = []
        elif name is not None:
            body.append(line)
    if name is not None:
        sections[name] = _make_section(name, body)
    return sections


def _make_section(name: str, body: list[str]) -> ProbeSection:
    """Build one section from the lines that follow its "=====" line.

    Args:
        name: Name of the section.
        body: Lines of the section, after the "=====" line.

    Returns:
        The section, with its command, output and exit code separated.
    """
    lines: list[str] = list(body)
    # Trailing blank lines and the "# finished" comment of the last section.
    while lines and (not lines[-1].strip() or lines[-1].startswith("# ")):
        lines.pop()
    command: str = ""
    if lines and lines[0].startswith("$ "):
        command = lines.pop(0)[2:]
    exit_code: int | None = None
    if lines:
        match: re.Match[str] | None = _EXIT_LINE.match(lines[-1].strip())
        if match is not None:
            exit_code = int(match.group(1))
            lines.pop()
    output: str = "\n".join(lines).strip("\n")
    return ProbeSection(name=name, command=command, output=output, exit_code=exit_code)


def probe_script_text() -> str:
    """Text of the probe script shipped with the package.

    Returns:
        The bash script, to write out and run on a machine.
    """
    text: str = (
        files("convinstallerpy.machine")
        .joinpath(PROBE_SCRIPT_NAME)
        .read_text(encoding="utf-8")
    )
    return text


def write_probe_script(folder: Path) -> Path:
    """Write the probe script into a folder, executable.

    Args:
        folder: Existing folder to write into.

    Returns:
        Path of the written script.
    """
    path: Path = folder / PROBE_SCRIPT_NAME
    path.write_text(probe_script_text(), encoding="utf-8")
    path.chmod(0o755)
    return path
