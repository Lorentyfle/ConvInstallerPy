# ConvInstallerPy container: runs "convinstaller" where the machine's Python is too old (AI Cloud login: 3.8).
# The probe (collect_machine_info.sh) always runs on the host, and builds use the host's apptainer.

# 1) Copy of the repository next to the .def (a clean copy: the working folder has a .pixi/ of several GB):
mkdir -p libraries && git clone https://github.com/Lorentyfle/ConvInstallerPy.git libraries/ConvInstallerPy
#    or, from your working folder: git archive --format=tar --prefix=ConvInstallerPy/ HEAD | tar -x -C <this folder>/libraries/

# 2) Build (a few minutes), from this folder:
sbatch job_build_convinstallerpy
#    -> convinstallerpy.sif. Without Slurm, on a machine allowing --fakeroot:
apptainer build --fakeroot convinstallerpy.sif convinstallerpy.def

# 3) Check:
singularity exec convinstallerpy.sif python -c "import convinstallerpy; print(convinstallerpy.__version__)"

# 4) Use (once the command line exists, milestone 5):
singularity exec convinstallerpy.sif convinstaller detect --from aicloud_login.txt
