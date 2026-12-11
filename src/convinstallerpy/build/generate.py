"""Write a build folder: one code, one backend, one machine profile.

Generating only writes files; nothing is built (docs/spec/recipes-and-backends
.qmd). The folder holds the recipe, a Slurm job, the profile used, the plan
and a README saying how to build and what to check first.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jinja2 import Environment, PackageLoader, StrictUndefined

import convinstallerpy
from convinstallerpy.build.codes import CODES, PlanFunction
from convinstallerpy.build.plan import GNU_TOOLCHAIN, BuildPlan, Toolchain
from convinstallerpy.machine.assemble import UNVERIFIED
from convinstallerpy.machine.known_issues import check_profile
from convinstallerpy.machine.profile import (
    FlatProfile,
    Profile,
    flatten,
    write_profile,
)

BACKENDS: tuple[str, ...] = ("apptainer", "docker", "native")
"""Backends generate() supports (the stacked one comes with LAMMPS)."""

_DEBIAN_FAMILY: tuple[str, ...] = ("ubuntu", "debian")
"""OS ids whose missing packages a native build can install with apt."""

_ENVIRONMENT: Environment = Environment(
    loader=PackageLoader("convinstallerpy.build", "templates"),
    undefined=StrictUndefined,
    keep_trailing_newline=True,
    trim_blocks=True,
    lstrip_blocks=True,
    autoescape=False,
)
"""Templates of the recipes (shell and TOML-like text: no HTML escaping)."""


@dataclass
class Generated:
    """A written build folder."""

    folder: Path
    backend: str
    """Backend actually generated (a native request may become apptainer)."""

    plan: BuildPlan
    files: list[str] = field(default_factory=list)
    messages: list[str] = field(default_factory=list)
    """What the user should read before building (also in README.md)."""


def generate(
    code: str,
    profile: Profile,
    output: Path,
    backend: str | None = None,
    version: str | None = None,
    prefix: str | None = None,
) -> Generated:
    """Write the build folder of a code for a profile.

    Args:
        code: Code identifier, one of CODES (e.g. "zeopp").
        profile: Machine profile, as checked by the user.
        output: Folder in which the build folder is created.
        backend: One of BACKENDS; None picks native when the machine allows
            it, apptainer otherwise.
        version: Code version; None gives the recipe's default.
        prefix: Installation folder of a native build; None gives
            $HOME/software/<code>/<version>. Images always use /opt/<code>.

    Returns:
        The folder, the backend used, the plan, the files and the messages.

    Raises:
        ValueError: Unknown code or backend.
    """
    if code not in CODES:
        raise ValueError(f"unknown code {code!r}: known codes are {sorted(CODES)}")
    if backend is not None and backend not in BACKENDS:
        raise ValueError(f"unknown backend {backend!r}: backends are {BACKENDS}")
    plan_function: PlanFunction
    default_version: str
    plan_function, default_version = CODES[code]
    chosen_version: str = version or default_version
    messages: list[str] = []
    values: FlatProfile = flatten(profile)

    native_plan: BuildPlan = plan_function(host_toolchain(profile), chosen_version)
    missing: list[str] = [key for key in native_plan.requires if not values[key]]
    apt_install: bool = False
    chosen: str = backend or "native"
    if chosen == "native" and missing:
        can_apt: bool = profile.host.os_id in _DEBIAN_FAMILY
        if profile.host.admin_privileges and can_apt:
            apt_install = True
            native_plan = plan_function(GNU_TOOLCHAIN, chosen_version)
            messages.append(
                f"Missing on this machine: {', '.join(missing)}. build.sh installs "
                f"{' '.join(native_plan.apt_packages)} with sudo apt-get "
                "(admin_privileges = true)."
            )
        else:
            reason: str = (
                "admin_privileges = false"
                if not profile.host.admin_privileges
                else f"no package manager support for os {profile.host.os_id!r}"
            )
            messages.append(
                f"No native build: missing {', '.join(missing)} and {reason}. "
                "The Apptainer build is generated instead."
            )
            chosen = "apptainer"
    container_plan: BuildPlan = plan_function(GNU_TOOLCHAIN, chosen_version)
    plan: BuildPlan = native_plan if chosen == "native" else container_plan
    fallback: bool = chosen == "native" and profile.host.fallback_to_container

    folder: Path = output / f"{code}-{chosen_version}-{chosen}"
    folder.mkdir(parents=True, exist_ok=True)
    context: dict[str, Any] = _context(profile, plan, chosen, prefix, fallback)
    messages.extend(_profile_messages(profile, chosen, fallback, context))
    files: list[tuple[str, str]] = []

    if chosen == "native":
        _write(folder, "build.sh", _render("build.sh.j2", context, apt_install), True)
        files.append(("build.sh", "native build and install, then its test"))
    if chosen == "apptainer" or fallback:
        def_context: dict[str, Any] = _context(
            profile, container_plan, "apptainer", None, False
        )
        _write(folder, context["def_file"], _render("apptainer.def.j2", def_context))
        what: str = "Apptainer recipe" + (" (fallback)" if fallback else "")
        files.append((context["def_file"], what))
    if chosen == "docker":
        _write(folder, "Dockerfile", _render("Dockerfile.j2", context))
        files.append(("Dockerfile", "Docker recipe"))
        if not profile.host.runtimes.docker:
            messages.append("The probe found no docker on this machine.")
    if profile.scheduler.kind == "slurm":
        _write(folder, "build_job.sh", _render("build_job.sh.j2", context), True)
        files.append(("build_job.sh", "Slurm job running the build"))
    write_profile(profile, folder / "profile.toml")
    files.append(("profile.toml", "the machine profile used"))
    _write(folder, "plan.json", plan.to_json())
    files.append(("plan.json", "the build plan: what the recipe does"))
    files.append(("README.md", "this file"))
    context["files"] = files
    context["messages"] = messages
    _write(folder, "README.md", _render("README.md.j2", context))
    generated: Generated = Generated(
        folder=folder,
        backend=chosen,
        plan=plan,
        files=[name for name, _ in files],
        messages=messages,
    )
    return generated


def host_toolchain(profile: Profile) -> Toolchain:
    """Compilers of the host, from the profile.

    Args:
        profile: Machine profile.

    Returns:
        The profile's compilers ("" where none was found).
    """
    compilers: Any = profile.host.compilers
    toolchain: Toolchain = Toolchain(
        family=compilers.family,
        cc=compilers.c.command,
        cxx=compilers.cxx.command,
        fc=compilers.fortran.command,
    )
    return toolchain


def _context(
    profile: Profile,
    plan: BuildPlan,
    backend: str,
    prefix: str | None,
    fallback: bool,
) -> dict[str, Any]:
    """Values the templates use.

    Args:
        profile: Machine profile.
        plan: Build plan of the file being written.
        backend: Backend of the build folder.
        prefix: Native installation folder, or None for the default.
        fallback: Whether a native build falls back to the container.

    Returns:
        Template variables.
    """
    image_prefix: str = f"/opt/{plan.code}"
    native_prefix: str = prefix or f"$HOME/software/{plan.code}/{plan.version}"
    runtime: str = profile.container.runtime
    if not runtime:
        runtime = "apptainer"
        if not profile.host.runtimes.apptainer and profile.host.runtimes.singularity:
            runtime = "singularity"
    context: dict[str, Any] = {
        "profile": profile,
        "plan": plan,
        "backend": backend,
        "fallback": fallback,
        "prefix": native_prefix if backend == "native" else image_prefix,
        "modules": profile.host.compilers.modules if backend == "native" else [],
        "runtime": runtime,
        "fakeroot": profile.host.runtimes.fakeroot != "no",
        "def_file": f"{plan.code}.def",
        "sif_file": f"{plan.code}_{plan.version}.sif",
        "package_version": convinstallerpy.__version__,
    }
    return context


def _profile_messages(
    profile: Profile, backend: str, fallback: bool, context: dict[str, Any]
) -> list[str]:
    """Warnings about the profile that matter for this build.

    Args:
        profile: Machine profile.
        backend: Backend generated.
        fallback: Whether a native build falls back to the container.
        context: Template variables (runtime, fakeroot).

    Returns:
        Messages for the user.
    """
    messages: list[str] = list(check_profile(profile))
    container: bool = backend == "apptainer" or fallback
    if container and profile.host.runtimes.fakeroot == "unknown":
        messages.append(
            f"Whether `{context['runtime']} build --fakeroot` works here is "
            "unknown: the job tries it. If it is refused, build the image on a "
            "machine that allows it and copy the .sif."
        )
    if container and profile.host.runtimes.fakeroot == "no":
        messages.append(
            "host.runtimes.fakeroot = no: the image is built without --fakeroot, "
            "which needs root on the build machine."
        )
    unverified: list[str] = sorted(
        key for key, source in profile.sources.items() if source.endswith(UNVERIFIED)
    )
    if unverified:
        messages.append(
            "Profile values not yet checked on this machine: " + ", ".join(unverified)
        )
    return messages


def _render(template: str, context: dict[str, Any], apt_install: bool = False) -> str:
    """Render a template, with the shared build body.

    Args:
        template: Template file name.
        context: Template variables.
        apt_install: Whether build.sh installs the plan's apt packages.

    Returns:
        The rendered text.
    """
    body: str = _ENVIRONMENT.get_template("body.sh.j2").render(**context).rstrip()
    text: str = _ENVIRONMENT.get_template(template).render(
        **context, body=body, apt_install=apt_install
    )
    return text


def _write(folder: Path, name: str, text: str, executable: bool = False) -> None:
    """Write one file of the build folder.

    Args:
        folder: Build folder.
        name: File name.
        text: Content.
        executable: Make it executable (scripts).
    """
    path: Path = folder / name
    path.write_text(text, encoding="utf-8")
    if executable:
        path.chmod(0o755)
