"""Detection on probe outputs recorded on real machines, and on GPU outputs.

The expected values were read by hand from the recorded files.
"""

from collections.abc import Callable
from typing import Any

import pytest

from convinstallerpy.machine.detect import detect_from_text
from convinstallerpy.machine.profile import FlatProfile, Profile, profile_from_flat


def _section(name: str, command: str, output: str, exit_code: int = 0) -> str:
    """One section in the probe's format."""
    return f"===== {name}\n$ {command}\n{output}\n[exit {exit_code}]\n\n"


def test_aicloud_login(machine_output: Callable[[str], str]) -> None:
    values: FlatProfile = detect_from_text(machine_output("aicloud_login"))
    assert values["host.os_id"] == "ubuntu"
    assert values["host.os_version"] == "20.04"
    assert values["host.arch"] == "x86_64"
    assert values["host.cpu_vendor"] == "GenuineIntel"
    assert values["host.cores"] == 8
    assert values["host.memory_gb"] == 62
    assert "avx512f" in values["host.cpu_flags"]
    assert values["host.compilers.family"] == "gnu"
    assert values["host.compilers.c.command"] == "/usr/bin/gcc"
    assert values["host.compilers.c.version"] == "9.4.0"
    assert "host.compilers.fortran.command" not in values  # no gfortran
    assert "host.tools.cmake" not in values  # missing, despite "[exit 0]"
    assert values["host.tools.python"] == "3.8.10"
    assert "host.mpi.wrapper" not in values
    assert values["host.mpi.slurm_plugins"] == [
        "pmix_v3",
        "cray_shasta",
        "pmi2",
        "pmix",
    ]
    assert values["host.maths.fftw"] == "system"
    assert "host.maths.blas" not in values
    assert "host.maths.libxc" not in values  # libxcb is not libxc
    assert "host.runtimes.apptainer" not in values  # none on the login node
    assert "host.module_system" not in values
    assert not any(key.startswith("target.") for key in values)  # no GPU here
    assert values["scheduler.kind"] == "slurm"
    assert values["scheduler.version"] == "21.08.8-2"
    partitions: dict[str, dict[str, Any]] = {
        p["name"]: p for p in values["scheduler.partitions"]
    }
    assert partitions["prioritized"]["default"] is True
    assert "gpu:l40s:8" in partitions["prioritized"]["gres"]
    assert partitions["aicentre-a100"]["gres"] == ["gpu:a100:8"]
    assert partitions["cpu"]["gres"] == []


def test_biocloud_login(machine_output: Callable[[str], str]) -> None:
    values: FlatProfile = detect_from_text(machine_output("biocloud_login"))
    assert values["host.os_version"] == "24.04"
    assert values["host.cpu_vendor"] == "AuthenticAMD"
    assert values["host.cores"] == 64
    assert "host.compilers.fortran.command" not in values
    assert values["host.mpi.wrapper"] == "/usr/local/bin/mpicc"
    assert values["host.mpi.flavour"] == "unknown"  # mpiexec.slurm wrapper
    assert values["host.mpi.slurm_plugins"] == [
        "cray_shasta",
        "pmix",
        "pmi2",
        "pmix_v5",
    ]
    assert values["host.maths.blas"] == "reference"
    assert "host.maths.scalapack" not in values
    assert values["host.tools.cmake"] == "3.28.3"
    assert values["host.runtimes.apptainer"] == "1.5.5"
    assert values["host.runtimes.docker"] == "29.9.3"
    assert values["host.tmp_writable"] == "yes"
    assert "host.runtimes.fakeroot" not in values  # never detected
    partitions: dict[str, dict[str, Any]] = {
        p["name"]: p for p in values["scheduler.partitions"]
    }
    assert partitions["gpu-a10"]["gres"] == ["gpu:a10:2"]
    assert partitions["interactive"]["nodes"] == "bio-node02"
    assert partitions["zen3"]["default"] is True


# The build node of BioCloud has what its login node lacks.
def test_biocloud_node02(machine_output: Callable[[str], str]) -> None:
    values: FlatProfile = detect_from_text(machine_output("biocloud_node02"))
    assert values["host.cores"] == 192  # lscpu, not the 2 CPUs of the job
    assert values["host.compilers.fortran.command"] == "/usr/bin/gfortran"
    assert values["host.compilers.fortran.version"] == "13.3.0"
    assert values["host.maths.blas"] == "reference"
    assert values["host.maths.lapack"] == "reference"


# nvidia-smi exists but has no driver: no GPU.
def test_devvm(machine_output: Callable[[str], str]) -> None:
    values: FlatProfile = detect_from_text(machine_output("devvm"))
    assert "target.gpu.vendor" not in values
    assert "host.mpi.wrapper" not in values  # no mpicc on the VM
    assert "host.rocprim_cmake" not in values  # no ROCm: stays unknown


@pytest.mark.parametrize(
    "stem", ["aicloud_login", "biocloud_login", "biocloud_node02", "devvm"]
)
def test_detected_values_fit_the_schema(
    stem: str, machine_output: Callable[[str], str]
) -> None:
    values: FlatProfile = detect_from_text(machine_output(stem))
    profile: Profile = profile_from_flat(values, {})
    assert profile.host.os_id == "ubuntu"


def test_nvidia_gpu_node() -> None:
    text: str = (
        _section(
            "nvidia_smi_query",
            "nvidia-smi --query-gpu=...",
            "name, compute_cap, driver_version, memory.total [MiB]\n"
            "NVIDIA L40S, 8.9, 560.35.03, 46068 MiB\n"
            "NVIDIA L40S, 8.9, 560.35.03, 46068 MiB",
        )
        + _section(
            "nvidia_smi",
            "nvidia-smi",
            "| NVIDIA-SMI 560.35.03   Driver Version: 560.35.03   CUDA Version: 12.6 |",
        )
        + _section(
            "nvcc", "nvcc --version", "Cuda compilation tools, release 12.6, V12.6.85"
        )
    )
    values: FlatProfile = detect_from_text(text)
    assert values["target.gpu.vendor"] == "nvidia"
    assert values["target.gpu.model"] == "L40S"
    assert values["target.gpu.arch"] == "sm_89"
    assert values["target.gpu.driver_version"] == "560.35.03"
    assert values["target.gpu.max_cuda"] == "12.6"
    assert values["target.gpu.runtime_version"] == "12.6"


def test_amd_gpu_node_with_rocm() -> None:
    text: str = (
        _section(
            "rocminfo_gfx",
            "rocminfo | grep ...",
            "  Marketing Name:          AMD EPYC 7A53 64-Core Processor\n"
            "  Name:                    gfx90a\n"
            "  Marketing Name:          AMD Instinct MI250X",
        )
        + _section("rocm_version", "cat /opt/rocm/.info/version", "6.4.2-120")
        + _section(
            "rocprim_cmake",
            "ls -d /opt/rocm/lib/cmake/rocprim",
            "ls: cannot access '/opt/rocm/lib/cmake/rocprim': "
            "No such file or directory",
            2,
        )
    )
    values: FlatProfile = detect_from_text(text)
    assert values["target.gpu.vendor"] == "amd"
    assert values["target.gpu.arch"] == "gfx90a"
    assert values["target.gpu.model"] == "AMD Instinct MI250X"
    assert values["target.gpu.runtime_version"] == "6.4.2"
    assert values["host.rocprim_cmake"] == "no"


def test_mpi_flavours() -> None:
    show: str = _section(
        "mpicc_show", "command -v mpicc && mpicc -show", "/usr/bin/mpicc\ngcc -lmpi"
    )
    mpich: FlatProfile = detect_from_text(
        show + _section("mpichversion", "mpichversion", "MPICH Version:      4.2.0")
    )
    assert (mpich["host.mpi.flavour"], mpich["host.mpi.version"]) == ("mpich", "4.2.0")
    openmpi: FlatProfile = detect_from_text(
        show + _section("ompi_info", "ompi_info --version", "Open MPI v4.1.6")
    )
    assert openmpi["host.mpi.flavour"] == "openmpi"
    assert openmpi["host.mpi.version"] == "4.1.6"


def test_cray_wrappers_win() -> None:
    text: str = (
        _section("compiler_gcc", "...", "/usr/bin/gcc\ngcc (SUSE Linux) 7.5.0")
        + _section("compiler_cc", "...", "/opt/cray/pe/craype/bin/cc\ngcc (GCC) 12.2.0")
        + _section("compiler_CC", "...", "/opt/cray/pe/craype/bin/CC\ng++ (GCC) 12.2.0")
        + _section(
            "compiler_ftn", "...", "/opt/cray/pe/craype/bin/ftn\nGNU Fortran 12.2.0"
        )
        + _section(
            "module_avail",
            "module -t avail",
            "/opt/modulefiles:\ncray-libsci/24.03.0\nVASP/6.4.3\ncray-fftw/3.3.10",
        )
    )
    values: FlatProfile = detect_from_text(text)
    assert values["host.compilers.family"] == "cray"
    assert values["host.compilers.fortran.command"] == "/opt/cray/pe/craype/bin/ftn"
    assert values["host.maths.scalapack"] == "cray-libsci"
    assert values["host.maths.fftw"] == "cray-fftw"
    assert values["host.code_modules"] == ["VASP/6.4.3"]
