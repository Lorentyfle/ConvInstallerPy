"""Build plan: what to build, independent of how and where.

A code recipe (codes/) turns a profile and a toolchain into a BuildPlan; a
backend (backends.py) wraps the plan into a .def, a Dockerfile or a build.sh
(docs/spec/recipes-and-backends.qmd).

Shell commands of a plan run from the unpacked source folder, with these
variables set by every backend:

- PREFIX: installation folder.
- JOBS: number of parallel make jobs.
- SRC: the unpacked source folder.
"""

import json
from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class Source:
    """A source tarball, checked against a pinned SHA-256 before use."""

    url: str
    sha256: str
    filename: str
    folder: str
    """Folder the tarball unpacks to."""


@dataclass(frozen=True)
class Toolchain:
    """Compilers a build uses."""

    family: str
    cc: str
    cxx: str
    fc: str = ""


GNU_TOOLCHAIN: Toolchain = Toolchain(family="gnu", cc="gcc", cxx="g++", fc="gfortran")
"""Compilers of the container images (build-essential, gfortran)."""


@dataclass(frozen=True)
class Step:
    """One stage of a build: a title and its shell commands."""

    title: str
    commands: tuple[str, ...]


@dataclass(frozen=True)
class JobResources:
    """What the Slurm job building the code asks for."""

    time: str = "01:00:00"
    mem: str = "8G"
    cpus: int = 4


@dataclass(frozen=True)
class BuildPlan:
    """Everything needed to build and test one code, for any backend."""

    code: str
    """Code identifier, e.g. "zeopp"."""

    name: str
    """Display name, e.g. "Zeo++"."""

    version: str
    source: Source
    toolchain: Toolchain

    apt_packages: tuple[str, ...]
    """Ubuntu/Debian packages the build needs (images, or native with admin)."""

    requires: tuple[str, ...]
    """What a native build needs from the host, as profile keys that must not
    be empty, e.g. "host.compilers.cxx.command"."""

    steps: tuple[Step, ...]
    """Build and install, run in order from the source folder."""

    checks: tuple[Step, ...]
    """Tests run at the end of the build, while the sources still exist."""

    smoke_test: tuple[str, ...]
    """Commands that must succeed on the installed code (also the %test of
    an image), with PREFIX/bin on PATH."""

    binaries: tuple[str, ...]
    """Programs installed in PREFIX/bin."""

    resources: JobResources = field(default_factory=JobResources)
    notes: tuple[str, ...] = ()
    """Choices worth knowing about, written to the build folder's README."""

    def to_json(self) -> str:
        """The plan as JSON, written to plan.json of the build folder.

        Returns:
            Indented JSON text.
        """
        text: str = json.dumps(asdict(self), indent=2)
        return text
