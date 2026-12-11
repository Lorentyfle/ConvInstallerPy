#!/usr/bin/bash -l
# Collect what ConvInstallerPy's machine detection will read, on one node.
# Its output is read by "convinstaller detect --from <output>", and recorded
# outputs (tests/fixtures/machines/) are the inputs of the detection tests.
# Run it on the host, never in a container (a container shows its own OS).
#
# Read-only: loads no module, builds nothing, prints no environment dump
# (only the few variables named below). Check the output before sharing it:
# it contains paths and partition names of the cluster.
#
# Usage, one file per node type:
#   bash collect_machine_info.sh > <machine>_<node>.txt
#
# Each section starts with "===== <name>", then "$ <command>", the output,
# and "[exit <code>]" (127: command not found, 124: timed out). With
# pipefail a pipe fails when any of its commands fails, so a missing command
# is not hidden by "| head"; the code is that of the last command that failed.

START_DATE=$(date)

## Seconds before a command is given up
TIMEOUT=30

run() {
    # run <name> <command string>: print one section.
    local name="$1"
    local cmd="$2"
    echo "===== ${name}"
    echo "\$ ${cmd}"
    timeout "${TIMEOUT}" bash -o pipefail -c "${cmd}" 2>&1
    echo "[exit $?]"
    echo
}

echo "# collect_machine_info.sh, started ${START_DATE}"
echo

## OS and CPU
run os_release      "cat /etc/os-release"
run uname           "uname -srm"
run lscpu           "lscpu"
run cpu_flags       "grep -m1 '^flags' /proc/cpuinfo"
run nproc           "nproc"
run memory          "free -g"

## GPU
run nvidia_smi_query "nvidia-smi --query-gpu=name,compute_cap,driver_version,memory.total --format=csv"
run nvidia_smi      "nvidia-smi"
run rocminfo_gfx    "rocminfo | grep -E 'Marketing Name|Name: +gfx'"
run rocm_smi        "rocm-smi --showproductname"
run rocm_version    "cat /opt/rocm/.info/version"
run nvcc            "nvcc --version"
run hipcc           "hipcc --version"
run rocprim_cmake   "ls -d /opt/rocm/lib/cmake/rocprim"

## Compilers
for c in gcc g++ gfortran icx icpx ifx nvc nvc++ nvfortran cc CC ftn; do
    run "compiler_${c}" "command -v ${c} && ${c} --version | head -n 3"
done

## MPI
run mpicc_show      "command -v mpicc && mpicc -show"
run mpicc_showme    "mpicc --showme"
run mpirun_version  "command -v mpirun && mpirun --version | head -n 5"
run mpichversion    "mpichversion"
run ompi_info       "ompi_info --version"
run mpicc_verbose   "mpicc -v"
run srun_mpi_list   "srun --mpi=list"

## Maths libraries
run mklroot         "echo MKLROOT=\${MKLROOT:-}"
run pkg_config      "pkg-config --list-all | grep -iE 'blas|lapack|scalapack|fftw|xc|hdf5|mkl'"
run ldconfig        "ldconfig -p | grep -iE 'libopenblas|libblas|liblapack|libscalapack|libfftw3|libxc|libhdf5|libmkl_core'"

## Build tools
run cmake           "cmake --version | head -n 1"
run make            "make --version | head -n 1"
run git             "git --version"
run curl            "curl --version | head -n 1"
run python3         "command -v python3 && python3 --version"

## Module system (a shell function: needs a login shell, hence bash -l above)
echo "===== module_system"
echo "LMOD_CMD=${LMOD_CMD:-}"
echo "LMOD_VERSION=${LMOD_VERSION:-}"
echo "MODULESHOME=${MODULESHOME:-}"
echo
echo "===== module_avail"
echo "\$ module -t avail"
if type module > /dev/null 2>&1; then
    module -t avail 2>&1
    echo "[exit $?]"
else
    echo "module: not available"
    echo "[exit 127]"
fi
echo

## Containers
run apptainer       "apptainer --version"
run singularity     "singularity --version"
run docker          "docker --version"
run podman          "podman --version"
run subuid          "grep -c \"^\$(id -un):\" /etc/subuid"
run tmp_writable    "echo TMPDIR=\${TMPDIR:-}; test -w /tmp && echo '/tmp writable' || echo '/tmp NOT writable'; df -h /tmp"

## Scheduler
run sbatch          "sbatch --version"
run sinfo_summary   "sinfo -s"
run sinfo_gres      "sinfo -o '%P %G %c %m %l'"

END_DATE=$(date)
echo "# finished ${END_DATE}"
