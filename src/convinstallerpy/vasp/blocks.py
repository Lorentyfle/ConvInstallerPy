"""Blocks of the INCAR: their order in the file, and how a tag gets one.

docs/spec/vasp.qmd, "Blocks of the INCAR". The order of BLOCKS is the order
of the file; PRIORITY is the order in which a tag's wiki categories are tried
when the table does not give its block.
"""

from collections.abc import Iterable
from dataclasses import dataclass

OTHERS: str = "Others"
"""Block of a tag that no rule places (written last)."""


@dataclass(frozen=True)
class Block:
    """A block of the INCAR."""

    name: str
    """Comment line of the block, e.g. "Molecular dynamics"."""

    wiki_categories: tuple[str, ...] = ()
    """Wiki categories whose tags go in this block (none: hand-picked)."""


BLOCKS: tuple[Block, ...] = (
    # What the calculation is.
    Block("First"),
    Block("Essential"),
    # Hamiltonian.
    Block(
        "PAW and POTCAR",
        (
            "Projector-augmented-wave method",
            "Pseudopotentials",
            "POTCAR tag",
            "Potential",
        ),
    ),
    Block("Exchange-correlation", ("Exchange-correlation functionals",)),
    Block("Hybrid functionals", ("Hybrid functionals",)),
    Block("DFT+U and strong correlation", ("DFT+U", "Strongly correlated electrons")),
    Block("Van der Waals", ("Van der Waals functionals",)),
    Block(
        "Magnetism and spin-orbit",
        ("Magnetism", "Noncollinear magnetism", "Spin spirals", "Spin-orbit coupling"),
    ),
    Block(
        "Electrostatics, surfaces and molecules",
        ("Electrostatics", "2D materials", "Molecules", "Electrochemistry"),
    ),
    # Electronic ground state.
    Block("Symmetry and k-points", ("Symmetry", "Crystal momentum")),
    Block(
        "Electronic minimization and mixing",
        ("Electronic minimization", "Density mixing", "Electronic occupancy"),
    ),
    Block("Loops or thresholds"),
    # Ions.
    Block("Ionic relaxation", ("Ionic minimization", "Forces")),
    Block("Molecular dynamics", ("Molecular dynamics",)),
    Block(
        "Thermostats and ensembles",
        ("Thermostats", "Ensembles", "Ensemble properties"),
    ),
    Block("Nose-Hoover"),
    Block("Langevin"),
    Block("Advanced MD sampling", ("Advanced molecular-dynamics sampling",)),
    Block("Machine Learning", ("Machine-learned force fields",)),
    Block("Transition states (NEB, dimer)", ("Transition states",)),
    Block("Phonons", ("Phonons",)),
    # Properties of the ground state.
    Block(
        "Density of states and bands",
        ("Density of states", "Band structure", "Electronic ground-state properties"),
    ),
    Block(
        "Linear response and dielectric",
        ("Linear response", "Dielectric properties", "Berry phases"),
    ),
    Block("Electron-phonon", ("Electron-phonon interactions",)),
    Block("NMR and EFG", ("NMR",)),
    Block("Core-level spectroscopy (XAS)", ("XAS",)),
    Block("Wannier functions", ("Wannier functions",)),
    # Beyond DFT.
    Block(
        "GW, RPA and MP2",
        (
            "GW",
            "Low-scaling GW and RPA",
            "ACFDT",
            "MP2",
            "Constrained-random-phase approximation",
            "Many-body perturbation theory",
        ),
    ),
    Block("BSE and optical spectra", ("Bethe-Salpeter equations",)),
    # Technical: no effect on the result.
    Block(
        "Parallelisation and efficiency", ("Parallelization", "Performance", "Memory")
    ),
    Block("Charge density and output files", ("Charge density", "Files")),
    Block("Python plugins"),
    Block("General", ("VASP", "Howto", "Installation", "Calculation setup")),
    Block(OTHERS),
)
"""Every block, in the order of the INCAR file."""

PRIORITY: tuple[str, ...] = (
    "Electronic minimization and mixing",
    "Ionic relaxation",
    "Thermostats and ensembles",
    "Molecular dynamics",
    "Parallelisation and efficiency",
    "Density of states and bands",
    "Magnetism and spin-orbit",
    "Symmetry and k-points",
    "PAW and POTCAR",
    "Van der Waals",
    "Hybrid functionals",
    "DFT+U and strong correlation",
    "Exchange-correlation",
    "Charge density and output files",
    "Machine Learning",
    "Advanced MD sampling",
    "Transition states (NEB, dimer)",
    "Electrostatics, surfaces and molecules",
    "Phonons",
    "Electron-phonon",
    "Core-level spectroscopy (XAS)",
    "Linear response and dielectric",
    "NMR and EFG",
    "Wannier functions",
    "BSE and optical spectra",
    "GW, RPA and MP2",
    "General",
)
"""Blocks tried in this order for a tag with several wiki categories: general
topics before methods (ALGO: electronic minimization, not BSE), a specific
topic before its parent (IVDW: van der Waals, not exchange-correlation)."""

WEAK_CATEGORIES: frozenset[str] = frozenset({"Memory", "Performance"})
"""Categories that count only for a tag that has no other one (ML_MCONF is
"Memory" and "Machine-learned force fields": machine learning)."""

BLOCK_NAMES: tuple[str, ...] = tuple(block.name for block in BLOCKS)
"""Names of the blocks, in file order."""


def block_from_categories(categories: Iterable[str]) -> str:
    """Block of a tag from its wiki categories.

    Args:
        categories: The tag page's categories ("INCAR tag" is ignored).

    Returns:
        The first block of PRIORITY having one of the categories, or OTHERS.
    """
    given: set[str] = set(categories) - {"INCAR tag"}
    strong: set[str] = given - WEAK_CATEGORIES or given
    by_name: dict[str, Block] = {block.name: block for block in BLOCKS}
    name: str
    for name in PRIORITY:
        if strong & set(by_name[name].wiki_categories):
            return name
    return OTHERS
