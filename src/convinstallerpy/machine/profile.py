"""Machine profile: everything a build needs to know about a machine.

The profile is a TOML file (docs/spec/machine-profile.qmd). In Python it is a
tree of dataclasses; reading a file checks it strictly: an unknown key, a wrong
type or a value outside its allowed set is an error, never a silent default.

Values are also handled as a flat mapping of dotted keys ("target.gpu.arch"),
which is how presets, detection, known-issue rules and the [sources] table
address them.
"""

import tomllib
import typing
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field, fields, is_dataclass
from pathlib import Path
from typing import Any

import tomli_w

SCHEMA_VERSION: int = 1
"""Version of the profile format written by this package."""

TRI_STATE: tuple[str, ...] = ("yes", "no", "unknown")
"""Allowed values of a fact that may be unknown (TOML has no null)."""

FlatProfile = dict[str, Any]
"""Profile values by dotted key, without the [sources] table."""

_HEADER: str = (
    "# Machine profile of ConvInstallerPy (docs/spec/machine-profile.qmd).\n"
    "# Check and edit it: what is in this file is what is built.\n"
    "# [sources] says where each value that is not a default came from.\n\n"
)
"""Comment written at the top of every profile file."""


class ProfileError(ValueError):
    """A profile (file, preset or set of values) does not follow the schema."""


def _choice(default: str, choices: tuple[str, ...]) -> Any:
    """Field with a default and a closed set of allowed values.

    Args:
        default: Default value, one of choices.
        choices: Allowed values.

    Returns:
        A dataclass field carrying the choices in its metadata.
    """
    result: Any = field(default=default, metadata={"choices": choices})
    return result


@dataclass
class Compiler:
    """One compiler command."""

    command: str = ""
    """Command or path, e.g. "gfortran"; "" if none."""

    version: str = ""
    """Version, e.g. "13.3.0"."""


@dataclass
class Compilers:
    """Compilers used for builds on the host."""

    family: str = _choice("", ("", "gnu", "intel", "nvhpc", "cray"))
    """Compiler family the c, cxx and fortran entries belong to."""

    c: Compiler = field(default_factory=Compiler)
    cxx: Compiler = field(default_factory=Compiler)
    fortran: Compiler = field(default_factory=Compiler)

    modules: list[str] = field(default_factory=list)
    """Modules to load before building (module systems only)."""

    found: list[str] = field(default_factory=list)
    """Every compiler the probe found, as "command version"."""


@dataclass
class Mpi:
    """MPI library of the host."""

    flavour: str = _choice(
        "none", ("none", "unknown", "openmpi", "mpich", "intelmpi", "cray-mpich")
    )
    """MPI implementation; "unknown" if a wrapper exists but its kind is not."""

    wrapper: str = ""
    """Path of the mpicc wrapper."""

    version: str = ""
    """Version of the MPI library, if known."""

    slurm_plugins: list[str] = field(default_factory=list)
    """MPI plugins of srun, e.g. ["pmix", "pmi2"]."""


@dataclass
class Maths:
    """Maths libraries found on the host.

    Values: "" (not found), "reference" (netlib), "openblas", "mkl",
    "cray-libsci", "cray-fftw", or "system" (found, kind not told). Found means
    the run-time library is installed; development files are not checked.
    """

    blas: str = ""
    lapack: str = ""
    scalapack: str = ""
    fftw: str = ""
    libxc: str = ""
    hdf5: str = ""
    mkl_root: str = ""
    """Value of MKLROOT, if set."""


@dataclass
class Tools:
    """Versions of build tools of the host ("" if missing)."""

    cmake: str = ""
    make: str = ""
    git: str = ""
    curl: str = ""
    """Downloads the sources of native builds."""

    python: str = ""
    """System Python; informative only (ConvInstallerPy brings its own)."""


@dataclass
class Runtimes:
    """Container runtimes of the host: versions, "" if missing."""

    apptainer: str = ""
    singularity: str = ""
    docker: str = ""
    podman: str = ""
    fakeroot: str = _choice("unknown", TRI_STATE)
    """Whether "build --fakeroot" works; never detected (see the spec)."""


@dataclass
class Host:
    """Where the build runs."""

    os_id: str = ""
    """ID of /etc/os-release, e.g. "ubuntu"."""

    os_version: str = ""
    """VERSION_ID of /etc/os-release, e.g. "24.04"."""

    arch: str = ""
    """Machine architecture, e.g. "x86_64"."""

    cpu_vendor: str = ""
    cpu_model: str = ""
    cpu_flags: list[str] = field(default_factory=list)
    """Vector instruction sets that matter for builds, e.g. ["avx2", "avx512f"]."""

    cores: int = 0
    """Logical CPUs of the node (not of the Slurm allocation)."""

    memory_gb: int = 0
    module_system: str = _choice("none", ("none", "lmod", "environment-modules"))

    code_modules: list[str] = field(default_factory=list)
    """Modules of the site that provide a supported code (e.g. a site VASP)."""

    admin_privileges: bool = False
    """The user may install system packages here. Set by the user only."""

    fallback_to_container: bool = True
    """Build the container when a native build fails. Set by the user only."""

    tmp_writable: str = _choice("unknown", TRI_STATE)
    rocprim_cmake: str = _choice("unknown", TRI_STATE)
    """Whether ROCm ships the rocprim CMake files (Kokkos rocThrust needs them)."""

    compilers: Compilers = field(default_factory=Compilers)
    mpi: Mpi = field(default_factory=Mpi)
    maths: Maths = field(default_factory=Maths)
    tools: Tools = field(default_factory=Tools)
    runtimes: Runtimes = field(default_factory=Runtimes)


@dataclass
class Gpu:
    """GPU a build targets: one type per build."""

    vendor: str = _choice("none", ("none", "nvidia", "amd"))
    model: str = ""
    """Model name, e.g. "L40S", "AMD Instinct MI250X"."""

    arch: str = ""
    """Architecture, e.g. "sm_89" (NVIDIA) or "gfx90a" (AMD)."""

    runtime_version: str = ""
    """Version of the CUDA or ROCm toolkit, e.g. "12.6", "6.4.2"."""

    driver_version: str = ""
    max_cuda: str = ""
    """Highest CUDA version the NVIDIA driver supports ("CUDA Version" line)."""


@dataclass
class Target:
    """Where the built code runs."""

    gpu: Gpu = field(default_factory=Gpu)


@dataclass
class Build:
    """Options of the build itself, set by presets, rules or the user."""

    linker: str = _choice("", ("", "bfd", "gold", "lld"))
    """Linker to force ("" = the toolchain's default)."""

    parallel_jobs: str = "auto"
    """make -j: "auto" (CPUs given to the build) or a number."""

    kokkos_rocthrust: bool = True
    """Build Kokkos with rocThrust (HIP builds)."""

    cupy_from_source: bool = False
    """Compile CuPy instead of installing a wheel (no wheel for the toolkit)."""


@dataclass
class Container:
    """Options of the container backends."""

    base_image: str = "ubuntu:24.04"
    bind_dirs: list[str] = field(default_factory=list)
    """Mount points to create in images, for the cluster's bind paths."""

    stack_on: str = ""
    """Site image the stacked backend starts from."""

    runtime: str = _choice("", ("", "apptainer", "singularity"))
    """Command building and running images; "" = the one found by the probe."""


@dataclass
class Partition:
    """A Slurm partition, as sinfo shows it."""

    name: str = ""
    default: bool = False
    time_limit: str = ""
    nodes: str = ""
    gres: list[str] = field(default_factory=list)
    """Generic resources, e.g. ["gpu:l40s:8"]."""


@dataclass
class Scheduler:
    """Batch scheduler, and what the generated jobs ask for."""

    kind: str = _choice("none", ("none", "slurm"))
    version: str = ""
    account: str = ""
    qos: str = ""
    partition_cpu: str = ""
    partition_gpu: str = ""
    partition_build: str = ""
    """Partition of the build jobs."""

    gpu_gres: str = ""
    """--gres of GPU jobs, e.g. "gpu:l40s:1"."""

    partitions: list[Partition] = field(default_factory=list)


@dataclass
class Profile:
    """A whole machine profile."""

    schema_version: int = SCHEMA_VERSION
    name: str = ""
    host: Host = field(default_factory=Host)
    target: Target = field(default_factory=Target)
    build: Build = field(default_factory=Build)
    container: Container = field(default_factory=Container)
    scheduler: Scheduler = field(default_factory=Scheduler)
    sources: dict[str, str] = field(default_factory=dict)
    """Where values came from, by dotted key: "preset:<name>", "detected", ..."""


def profile_from_dict(data: Mapping[str, Any]) -> Profile:
    """Build a profile from nested values, checking them against the schema.

    Args:
        data: Nested mapping, as tomllib returns it. Missing keys take their
            default.

    Returns:
        The profile.

    Raises:
        ProfileError: Unknown key, wrong type, value outside its choices, or
            another schema version.
    """
    version: Any = data.get("schema_version", SCHEMA_VERSION)
    if version != SCHEMA_VERSION:
        raise ProfileError(
            f"schema_version {version!r}: this ConvInstallerPy reads version "
            f"{SCHEMA_VERSION}"
        )
    profile: Profile = _load(Profile, data, "")
    return profile


def profile_to_dict(profile: Profile) -> dict[str, Any]:
    """Nested values of a profile, ready for TOML.

    Args:
        profile: The profile.

    Returns:
        Nested dictionaries and lists of plain values.
    """
    data: dict[str, Any] = asdict(profile)
    return data


def read_profile(path: Path) -> Profile:
    """Read and check a profile file.

    Args:
        path: TOML file.

    Returns:
        The profile.

    Raises:
        ProfileError: The file does not follow the schema (the message names
            the file).
    """
    data: dict[str, Any] = tomllib.loads(path.read_text(encoding="utf-8"))
    try:
        profile: Profile = profile_from_dict(data)
    except ProfileError as error:
        raise ProfileError(f"{path}: {error}") from error
    return profile


def write_profile(profile: Profile, path: Path) -> None:
    """Write a profile file, with a header comment.

    Args:
        profile: The profile.
        path: TOML file to write (overwritten).
    """
    text: str = _HEADER + tomli_w.dumps(profile_to_dict(profile))
    path.write_text(text, encoding="utf-8")


def flatten(profile: Profile) -> FlatProfile:
    """Values of a profile by dotted key, without [sources].

    Lists (including the list of partitions) are single values.

    Args:
        profile: The profile.

    Returns:
        Mapping like {"target.gpu.arch": "sm_89", ...}.
    """
    data: dict[str, Any] = profile_to_dict(profile)
    data.pop("sources")
    flat: FlatProfile = {}
    _flatten_into(data, "", flat)
    return flat


def profile_from_flat(flat: Mapping[str, Any], sources: Mapping[str, str]) -> Profile:
    """Build and check a profile from dotted keys.

    Args:
        flat: Values by dotted key; missing keys take their default.
        sources: The [sources] table.

    Returns:
        The profile.

    Raises:
        ProfileError: As profile_from_dict.
    """
    nested: dict[str, Any] = {}
    key: str
    value: Any
    for key, value in flat.items():
        parts: list[str] = key.split(".")
        node: dict[str, Any] = nested
        part: str
        for part in parts[:-1]:
            child: Any = node.setdefault(part, {})
            if not isinstance(child, dict):
                raise ProfileError(f"{key}: {part} is a value, not a table")
            node = child
        node[parts[-1]] = value
    nested["sources"] = dict(sources)
    profile: Profile = profile_from_dict(nested)
    return profile


def profile_keys() -> frozenset[str]:
    """Every dotted key of the schema (the leaves of flatten).

    Returns:
        The keys, e.g. "host.compilers.c.command".
    """
    keys: frozenset[str] = frozenset(flatten(Profile()))
    return keys


def _flatten_into(data: Mapping[str, Any], prefix: str, flat: FlatProfile) -> None:
    """Add the leaves of a nested mapping to flat, under a key prefix.

    Args:
        data: Nested mapping.
        prefix: Dotted prefix of data's keys ("" at the top).
        flat: Mapping to fill.
    """
    key: str
    value: Any
    for key, value in data.items():
        dotted: str = f"{prefix}{key}"
        if isinstance(value, dict):
            _flatten_into(value, dotted + ".", flat)
        else:
            flat[dotted] = value


def _load[T](cls: type[T], data: Any, where: str) -> T:
    """Build one dataclass from a mapping, checking keys, types and choices.

    Args:
        cls: Dataclass to build.
        data: Its values (a mapping, else ProfileError).
        where: Dotted prefix of the table, for error messages.

    Returns:
        The dataclass instance.

    Raises:
        ProfileError: Unknown key, wrong type, value outside its choices.
    """
    if not isinstance(data, Mapping):
        raise ProfileError(f"{where.rstrip('.') or 'profile'}: expected a table")
    if not is_dataclass(cls):
        raise TypeError(f"{cls} is not a dataclass")
    hints: dict[str, Any] = typing.get_type_hints(cls)
    names: set[str] = {f.name for f in fields(cls)}
    unknown: list[str] = sorted(str(key) for key in data if key not in names)
    if unknown:
        raise ProfileError(f"unknown key {where}{unknown[0]}")
    values: dict[str, Any] = {}
    item: Any
    for item in fields(cls):
        if item.name not in data:
            continue
        key: str = f"{where}{item.name}"
        value: Any = _check(hints[item.name], data[item.name], key)
        choices: tuple[str, ...] | None = item.metadata.get("choices")
        if choices is not None and value not in choices:
            raise ProfileError(f"{key} = {value!r}: allowed values are {choices}")
        values[item.name] = value
    instance: T = cls(**values)
    return instance


def _check(hint: Any, value: Any, key: str) -> Any:
    """Check one value against its type hint, converting tables to dataclasses.

    Args:
        hint: Type hint of the field.
        value: Value read.
        key: Dotted key, for error messages.

    Returns:
        The value, or the dataclass(es) built from it.

    Raises:
        ProfileError: The value does not have the hinted type.
    """
    origin: Any = typing.get_origin(hint)
    args: tuple[Any, ...] = typing.get_args(hint)
    if isinstance(hint, type) and is_dataclass(hint):
        return _load(hint, value, key + ".")
    if origin is list:
        if not isinstance(value, list):
            raise ProfileError(f"{key}: expected a list, got {value!r}")
        checked_list: list[Any] = []
        element: Any
        for element in value:
            checked_list.append(_check(args[0], element, f"{key}[]"))
        return checked_list
    if origin is dict:
        if not isinstance(value, Mapping):
            raise ProfileError(f"{key}: expected a table, got {value!r}")
        checked_dict: dict[str, Any] = {}
        entry_key: Any
        entry: Any
        for entry_key, entry in value.items():
            checked_dict[str(entry_key)] = _check(args[1], entry, f"{key}.{entry_key}")
        return checked_dict
    # bool is a subclass of int: an int field must not accept true/false.
    is_bool: bool = isinstance(value, bool)
    if hint is bool and is_bool:
        return value
    if hint in (int, str) and isinstance(value, hint) and not is_bool:
        return value
    name: str = getattr(hint, "__name__", str(hint))
    raise ProfileError(f"{key}: expected {name}, got {value!r}")


def default_of(key: str) -> Any:
    """Default value of a dotted key.

    Args:
        key: Dotted key of the schema.

    Returns:
        Its default value.

    Raises:
        ProfileError: The key is not in the schema.
    """
    defaults: FlatProfile = flatten(Profile())
    if key not in defaults:
        raise ProfileError(f"unknown key {key}")
    return defaults[key]
