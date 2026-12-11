"""Turn the probe sections into profile values.

Only what is found is returned: a missing command or file leaves its keys
out, so it never overrides a preset value with an empty one. Values are
returned by dotted key (see profile.flatten). Which section gives which value
is listed in docs/spec/machine-profile.qmd.
"""

import re
from collections.abc import Mapping
from typing import Any

from convinstallerpy.machine.probe import ProbeSection, parse_probe_output
from convinstallerpy.machine.profile import FlatProfile

CPU_FLAGS_OF_INTEREST: tuple[str, ...] = (
    "sse4_2",
    "avx",
    "avx2",
    "fma",
    "avx512f",
    "avx512cd",
    "avx512bw",
    "avx512dq",
    "avx512vl",
    "avx512_vnni",
    "avx512_bf16",
    "avx_vnni",
    "amx_tile",
)
"""CPU flags kept in the profile: the vector instruction sets compilers use."""

CODE_MODULE: re.Pattern[str] = re.compile(r"(^|/)(vasp|lammps|conquest)", re.I)
"""Module names providing a supported code."""

_COMPILER_FAMILIES: tuple[tuple[str, str, str, str], ...] = (
    ("gnu", "gcc", "g++", "gfortran"),
    ("intel", "icx", "icpx", "ifx"),
    ("nvhpc", "nvc", "nvc++", "nvfortran"),
)
"""Compiler families and their C, C++ and Fortran commands, by preference.

The Cray wrappers (cc, CC, ftn) come before all of them when present: on a
Cray system they are the way to build.
"""

_PROBED_COMPILERS: tuple[str, ...] = (
    "gcc",
    "g++",
    "gfortran",
    "icx",
    "icpx",
    "ifx",
    "nvc",
    "nvc++",
    "nvfortran",
    "cc",
    "CC",
    "ftn",
)
"""Compiler commands the probe looks for, in its order."""

_VERSION: re.Pattern[str] = re.compile(r"\d+\.\d+(?:\.\d+)?")
"""A version number like 13.3 or 13.3.0."""


def detect_from_text(text: str) -> FlatProfile:
    """Profile values found in the output of the probe script.

    Args:
        text: Whole output of collect_machine_info.sh.

    Returns:
        Values by dotted key, only for what was found.
    """
    values: FlatProfile = detect(parse_probe_output(text))
    return values


def detect(sections: Mapping[str, ProbeSection]) -> FlatProfile:
    """Profile values found in the probe sections.

    Args:
        sections: Sections by name, from parse_probe_output.

    Returns:
        Values by dotted key, only for what was found.
    """
    values: FlatProfile = {}
    _detect_os_cpu(sections, values)
    _detect_gpu(sections, values)
    _detect_compilers(sections, values)
    _detect_mpi(sections, values)
    _detect_modules(sections, values)
    _detect_maths(sections, values)
    _detect_tools_runtimes(sections, values)
    _detect_scheduler(sections, values)
    return values


def _output(sections: Mapping[str, ProbeSection], name: str) -> str | None:
    """Output of a section if its command exists and succeeded.

    Args:
        sections: Sections by name.
        name: Section name.

    Returns:
        The output, or None if the section is absent or failed.
    """
    section: ProbeSection | None = sections.get(name)
    if section is None or not section.ok:
        return None
    return section.output


def _search(pattern: str, text: str | None) -> str | None:
    """First group of a regular expression in a text.

    Args:
        pattern: Regular expression with one group.
        text: Text to search; None gives None.

    Returns:
        The group, or None if text is None or nothing matches.
    """
    if text is None:
        return None
    match: re.Match[str] | None = re.search(pattern, text, re.MULTILINE)
    if match is None:
        return None
    return match.group(1)


def _put(values: FlatProfile, key: str, value: Any) -> None:
    """Store a value unless it is None or empty.

    Args:
        values: Values being collected.
        key: Dotted key.
        value: Value found, or None.
    """
    if value is None or value == "" or value == []:
        return
    values[key] = value


def _numeric_version(text: str | None) -> str | None:
    """Leading version number of a text, e.g. "6.4.2" from "6.4.2-120".

    Args:
        text: Text starting with a version, or None.

    Returns:
        The version, or None.
    """
    return _search(r"^\s*(\d+(?:\.\d+)*)", text)


def _detect_os_cpu(sections: Mapping[str, ProbeSection], values: FlatProfile) -> None:
    """OS, architecture, CPU, memory, temporary space.

    Args:
        sections: Sections by name.
        values: Values being collected.
    """
    os_release: str | None = _output(sections, "os_release")
    _put(values, "host.os_id", _search(r'^ID="?([^"\n]+)"?$', os_release))
    _put(values, "host.os_version", _search(r'^VERSION_ID="?([^"\n]+)"?$', os_release))
    uname: str | None = _output(sections, "uname")
    if uname is not None and len(uname.split()) >= 3:
        _put(values, "host.arch", uname.split()[-1])
    lscpu: str | None = _output(sections, "lscpu")
    _put(values, "host.cpu_vendor", _search(r"^Vendor ID:\s+(.+)$", lscpu))
    _put(values, "host.cpu_model", _search(r"^Model name:\s+(.+)$", lscpu))
    # lscpu gives the CPUs of the node; nproc only those of the Slurm job.
    cpus: str | None = _search(r"^CPU\(s\):\s+(\d+)$", lscpu)
    if cpus is None:
        cpus = _search(r"^(\d+)$", _output(sections, "nproc"))
    if cpus is not None:
        values["host.cores"] = int(cpus)
    memory: str | None = _search(r"^Mem:\s+(\d+)", _output(sections, "memory"))
    if memory is not None:
        values["host.memory_gb"] = int(memory)
    flags_line: str | None = _search(
        r"^flags\s*:\s*(.*)$", _output(sections, "cpu_flags")
    )
    if flags_line is not None:
        present: set[str] = set(flags_line.split())
        flags: list[str] = [flag for flag in CPU_FLAGS_OF_INTEREST if flag in present]
        _put(values, "host.cpu_flags", flags)
    tmp: str | None = _output(sections, "tmp_writable")
    if tmp is not None:
        values["host.tmp_writable"] = "no" if "NOT writable" in tmp else "yes"


def _detect_gpu(sections: Mapping[str, ProbeSection], values: FlatProfile) -> None:
    """GPU of the node (NVIDIA first, then AMD), and the ROCm rocprim check.

    A GPU found on the probed node becomes the target GPU (the node is then a
    compute node). The first GPU listed is used.

    Args:
        sections: Sections by name.
        values: Values being collected.
    """
    query: str | None = _output(sections, "nvidia_smi_query")
    rows: list[str] = []
    if query is not None:
        rows = [line for line in query.splitlines()[1:] if line.count(",") >= 2]
    if rows:
        cells: list[str] = [cell.strip() for cell in rows[0].split(",")]
        model: str = cells[0].removeprefix("NVIDIA ").strip()
        capability: str = cells[1]
        values["target.gpu.vendor"] = "nvidia"
        _put(values, "target.gpu.model", model)
        if re.fullmatch(r"\d+\.\d+", capability):
            values["target.gpu.arch"] = "sm_" + capability.replace(".", "")
        _put(values, "target.gpu.driver_version", cells[2])
        _put(
            values,
            "target.gpu.max_cuda",
            _search(r"CUDA Version:\s*([\d.]+)", _output(sections, "nvidia_smi")),
        )
        _put(
            values,
            "target.gpu.runtime_version",
            _search(r"release (\d+\.\d+)", _output(sections, "nvcc")),
        )
        return
    rocminfo: str | None = _output(sections, "rocminfo_gfx")
    arch: str | None = _search(r"Name:\s+(gfx\w+)", rocminfo)
    rocm_version: str | None = _numeric_version(_output(sections, "rocm_version"))
    if arch is not None and rocminfo is not None:
        after: str = rocminfo[rocminfo.index(arch) :]
        values["target.gpu.vendor"] = "amd"
        values["target.gpu.arch"] = arch
        _put(values, "target.gpu.model", _search(r"Marketing Name:\s+(.+)$", after))
        _put(values, "target.gpu.runtime_version", rocm_version)
    if _output(sections, "rocprim_cmake") is not None:
        values["host.rocprim_cmake"] = "yes"
    elif rocm_version is not None and "rocprim_cmake" in sections:
        values["host.rocprim_cmake"] = "no"


def _detect_compilers(
    sections: Mapping[str, ProbeSection], values: FlatProfile
) -> None:
    """Compilers found, and the family used for builds.

    Args:
        sections: Sections by name.
        values: Values being collected.
    """
    found: dict[str, tuple[str, str]] = {}
    command: str
    for command in _PROBED_COMPILERS:
        output: str | None = _output(sections, f"compiler_{command}")
        if output is None:
            continue
        lines: list[str] = output.splitlines()
        if not lines:
            continue
        path: str = lines[0].strip()
        version: str = ""
        if len(lines) > 1:
            version = _search(f"({_VERSION.pattern})", lines[1]) or ""
        found[command] = (path, version)
    _put(
        values,
        "host.compilers.found",
        [f"{name} {version}".strip() for name, (_, version) in found.items()],
    )
    families: list[tuple[str, str, str, str]] = list(_COMPILER_FAMILIES)
    if "CC" in found or "ftn" in found:
        families.insert(0, ("cray", "cc", "CC", "ftn"))
    family: tuple[str, str, str, str]
    for family in families:
        if family[1] not in found:
            continue
        values["host.compilers.family"] = family[0]
        role: str
        name: str
        for role, name in zip(("c", "cxx", "fortran"), family[1:], strict=True):
            if name in found:
                values[f"host.compilers.{role}.command"] = found[name][0]
                _put(values, f"host.compilers.{role}.version", found[name][1])
        return


def _detect_mpi(sections: Mapping[str, ProbeSection], values: FlatProfile) -> None:
    """MPI wrapper, its implementation and version, and srun's MPI plugins.

    Args:
        sections: Sections by name.
        values: Values being collected.
    """
    show: str | None = _output(sections, "mpicc_show")
    flavour: str | None = None
    version: str | None = None
    if show is not None:
        values["host.mpi.wrapper"] = show.splitlines()[0].strip()
        flavour = "unknown"
        if "-lmpich" in show:
            flavour = "mpich"
        elif "open-pal" in show or "-lmpi_mpifh" in show:
            flavour = "openmpi"
    mpichversion: str | None = _output(sections, "mpichversion")
    ompi_info: str | None = _output(sections, "ompi_info")
    mpirun: str = _output(sections, "mpirun_version") or ""
    verbose: str = _output(sections, "mpicc_verbose") or ""
    if mpichversion is not None:
        flavour = "mpich"
        version = _search(r"MPICH Version:\s+(\S+)", mpichversion)
    elif ompi_info is not None:
        flavour = "openmpi"
        version = _search(r"Open MPI v(\S+)", ompi_info)
    elif "Open MPI" in mpirun:
        flavour = "openmpi"
        version = _search(r"\(Open MPI\) (\S+)", mpirun)
    elif "Intel(R) MPI" in mpirun or "Intel(R) MPI" in verbose:
        flavour = "intelmpi"
        version = _search(r"Version (\S+)", mpirun)
    elif "HYDRA" in mpirun or "for MPICH" in verbose:
        flavour = "mpich"
        version = _search(r"MPICH version (\S+)", verbose)
    if values.get("host.compilers.family") == "cray":
        flavour = "cray-mpich"
    _put(values, "host.mpi.flavour", flavour)
    _put(values, "host.mpi.version", version)
    plugins: list[str] = []
    srun: str | None = _output(sections, "srun_mpi_list")
    line: str
    for line in (srun or "").splitlines():
        text: str = line.strip().removeprefix("srun:").strip()
        if "versions available:" in text:
            text = text.split(":", 1)[1]
        elif " are" in text:
            continue
        word: str
        for word in text.replace(",", " ").split():
            if word != "none" and word not in plugins:
                plugins.append(word)
    _put(values, "host.mpi.slurm_plugins", plugins)


def _module_names(sections: Mapping[str, ProbeSection]) -> list[str]:
    """Names listed by "module -t avail" (folder headers left out).

    Args:
        sections: Sections by name.

    Returns:
        The module names, [] without a module system.
    """
    output: str | None = _output(sections, "module_avail")
    names: list[str] = []
    line: str
    for line in (output or "").splitlines():
        name: str = line.strip()
        if name and not name.endswith(":"):
            names.append(name)
    return names


def _detect_modules(sections: Mapping[str, ProbeSection], values: FlatProfile) -> None:
    """Module system, and modules of supported codes.

    Args:
        sections: Sections by name.
        values: Values being collected.
    """
    variables: str = _output(sections, "module_system") or ""
    if _search(r"^LMOD_CMD=(\S+)$", variables) is not None:
        values["host.module_system"] = "lmod"
    elif _search(r"^MODULESHOME=(\S+)$", variables) is not None:
        values["host.module_system"] = "environment-modules"
    names: list[str] = [n for n in _module_names(sections) if CODE_MODULE.search(n)]
    _put(values, "host.code_modules", names)


def _library_names(sections: Mapping[str, ProbeSection]) -> set[str]:
    """Library and pkg-config names found by the probe.

    Args:
        sections: Sections by name.

    Returns:
        Names like "libopenblas" (ldconfig) and "openblas" (pkg-config).
    """
    names: set[str] = set()
    line: str
    for line in (_output(sections, "ldconfig") or "").splitlines():
        library: str | None = _search(r"^\s*(lib[\w+-]+?)(?:\.so)", line)
        if library is not None:
            names.add(library)
    for line in (_output(sections, "pkg_config") or "").splitlines():
        if line.split():
            names.add(line.split()[0])
    return names


def _detect_maths(sections: Mapping[str, ProbeSection], values: FlatProfile) -> None:
    """BLAS, LAPACK, ScaLAPACK, FFTW, libxc, HDF5 and MKL.

    Args:
        sections: Sections by name.
        values: Values being collected.
    """
    names: set[str] = _library_names(sections)
    mkl_root: str | None = _search(r"^MKLROOT=(\S+)$", _output(sections, "mklroot"))
    _put(values, "host.maths.mkl_root", mkl_root)
    if mkl_root is not None or "libmkl_core" in names:
        values["host.maths.blas"] = "mkl"
        values["host.maths.lapack"] = "mkl"
    elif "libopenblas" in names or "openblas" in names:
        values["host.maths.blas"] = "openblas"
        values["host.maths.lapack"] = "openblas"
    else:
        if {"libblas", "blas", "blas-netlib"} & names:
            values["host.maths.blas"] = "reference"
        if {"liblapack", "lapack", "lapack-netlib"} & names:
            values["host.maths.lapack"] = "reference"
    library: str
    key: str
    for library, key in (
        ("libscalapack", "scalapack"),
        ("libfftw3", "fftw"),
        ("libxc", "libxc"),
        ("libhdf5", "hdf5"),
    ):
        if any(name == library or name.startswith(library + "-") for name in names):
            values[f"host.maths.{key}"] = "system"
    modules: list[str] = _module_names(sections)
    if any(name.startswith("cray-libsci") for name in modules):
        values["host.maths.blas"] = "cray-libsci"
        values["host.maths.lapack"] = "cray-libsci"
        values["host.maths.scalapack"] = "cray-libsci"
    if any(name.startswith("cray-fftw") for name in modules):
        values["host.maths.fftw"] = "cray-fftw"


def _detect_tools_runtimes(
    sections: Mapping[str, ProbeSection], values: FlatProfile
) -> None:
    """Build tools and container runtimes.

    Args:
        sections: Sections by name.
        values: Values being collected.
    """
    key: str
    name: str
    pattern: str
    for key, name, pattern in (
        ("host.tools.cmake", "cmake", r"cmake version (\S+)"),
        ("host.tools.make", "make", r"GNU Make (\S+)"),
        ("host.tools.git", "git", r"git version (\S+)"),
        ("host.tools.curl", "curl", r"curl (\S+)"),
        ("host.tools.python", "python3", r"Python (\S+)"),
        ("host.runtimes.apptainer", "apptainer", r"version (\S+)"),
        ("host.runtimes.singularity", "singularity", r"version (\S+)"),
        ("host.runtimes.docker", "docker", r"Docker version ([^,\s]+)"),
        ("host.runtimes.podman", "podman", r"version (\S+)"),
    ):
        _put(values, key, _search(pattern, _output(sections, name)))


def _detect_scheduler(
    sections: Mapping[str, ProbeSection], values: FlatProfile
) -> None:
    """Slurm version and partitions (with their GPUs).

    Args:
        sections: Sections by name.
        values: Values being collected.
    """
    version: str | None = _search(r"slurm (\S+)", _output(sections, "sbatch"))
    if version is None:
        return
    values["scheduler.kind"] = "slurm"
    values["scheduler.version"] = version
    partitions: dict[str, dict[str, Any]] = {}
    line: str
    for line in (_output(sections, "sinfo_summary") or "").splitlines()[1:]:
        cells: list[str] = line.split()
        if len(cells) < 5:
            continue
        name: str = cells[0].rstrip("*")
        partitions[name] = {
            "name": name,
            "default": cells[0].endswith("*"),
            "time_limit": cells[2],
            "nodes": cells[4],
            "gres": [],
        }
    for line in (_output(sections, "sinfo_gres") or "").splitlines()[1:]:
        cells = line.split()
        if len(cells) < 2:
            continue
        name = cells[0].rstrip("*")
        partition: dict[str, Any] = partitions.setdefault(
            name,
            {
                "name": name,
                "default": cells[0].endswith("*"),
                "time_limit": "",
                "nodes": "",
                "gres": [],
            },
        )
        gres: str
        for gres in cells[1].split(","):
            cleaned: str = re.sub(r"\(.*?\)", "", gres).strip()
            if cleaned and cleaned != "null" and cleaned not in partition["gres"]:
                partition["gres"].append(cleaned)
    _put(values, "scheduler.partitions", list(partitions.values()))
