"""convinstallerpy: install VASP, LAMMPS and CONQUEST on any machine.

The builds are made natively or in containers (Apptainer, Docker, stacked HPC
images), from a machine profile that is detected and then checked by the user.
"""

from importlib.metadata import version

__version__: str = version("convinstallerpy")
"""Installed version of the package, read from its metadata."""
