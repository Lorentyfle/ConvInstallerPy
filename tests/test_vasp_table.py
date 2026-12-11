"""The INCAR keyword table, its blocks, its batches and the generated Incar.

incar.py is generated from data/incar_tags.toml. After a change of the
table, check the new output, then regenerate it with
CONVINSTALLER_UPDATE_SNAPSHOTS=1 pixi run test.
"""

import os
from collections import Counter
from dataclasses import fields
from pathlib import Path

import pytest

from convinstallerpy.vasp import incar
from convinstallerpy.vasp.blocks import (
    BLOCK_NAMES,
    BLOCKS,
    OTHERS,
    PRIORITY,
    block_from_categories,
)
from convinstallerpy.vasp.incar import TAG_NAMES, Incar
from convinstallerpy.vasp.table import (
    IncarTag,
    default_table_path,
    incar_module_text,
    python_name,
    python_type,
    read_table,
    write_table,
)

UNREVIEWED_AT_MOST: int = 501
"""Tags not reviewed yet (614 - 113 after batch 1). Only ever lower it."""

USER_BLOCKS: dict[str, list[str]] = {
    "First": ["SYSTEM"],
    "Essential": ["ISTART", "ENCUT", "GGA", "ISYM"],
    "Loops or thresholds": ["NELM", "EDIFF", "EDIFFG", "SIGMA"],
    "Molecular dynamics": [
        "IBRION",
        "MDALGO",
        "ISIF",
        "POTIM",
        "NSW",
        "NBLOCK",
        "TEBEG",
        "TEEND",
    ],
    "Nose-Hoover": ["SMASS", "VALUE_MAX", "VALUE_MIN"],
    "Langevin": ["LANGEVIN_GAMMA", "LANGEVIN_GAMMA_L", "PMASS", "PSTRESS"],
    "Machine Learning": ["ML_LMLFF", "ML_MODE", "ML_MCONF", "ML_MB"],
    "Parallelisation and efficiency": ["NCORE", "KPAR"],
}
"""The blocks of gw_vasp_gen and their tags, in their order (ALGO and PREC
moved out of parallelisation on 2026-12-11)."""


@pytest.fixture(scope="module")
def table() -> dict[str, IncarTag]:
    """The shipped table."""
    return read_table()


def test_blocks() -> None:
    assert len(set(BLOCK_NAMES)) == len(BLOCK_NAMES)
    assert BLOCK_NAMES[-1] == OTHERS
    assert set(PRIORITY) <= set(BLOCK_NAMES)
    every: Counter[str] = Counter(
        category for block in BLOCKS for category in block.wiki_categories
    )
    assert max(every.values()) == 1, "a wiki category belongs to one block"


@pytest.mark.parametrize(
    ("categories", "block"),
    [
        (
            ["Bethe-Salpeter equations", "Electronic minimization", "GW"],
            "Electronic minimization and mixing",
        ),
        (
            ["Exchange-correlation functionals", "Van der Waals functionals"],
            "Van der Waals",
        ),
        (["Machine-learned force fields", "Memory"], "Machine Learning"),
        (["Memory"], "Parallelisation and efficiency"),
        (["Ionic minimization", "Molecular dynamics", "Phonons"], "Ionic relaxation"),
        (["INCAR tag"], OTHERS),
    ],
)
def test_block_from_categories(categories: list[str], block: str) -> None:
    assert block_from_categories(categories) == block


def test_every_tag_has_a_block(table: dict[str, IncarTag]) -> None:
    assert len(table) == 614
    homeless: list[str] = [
        tag.name for tag in table.values() if tag.effective_block == OTHERS
    ]
    assert homeless == []


def test_unreviewed_only_go_down(table: dict[str, IncarTag]) -> None:
    unreviewed: int = sum(1 for tag in table.values() if tag.batch == 0)
    assert unreviewed <= UNREVIEWED_AT_MOST


def test_reviewed_tags(table: dict[str, IncarTag]) -> None:
    reviewed: list[IncarTag] = [tag for tag in table.values() if tag.batch > 0]
    assert len(reviewed) >= 113
    tag: IncarTag
    for tag in reviewed:
        assert tag.block in BLOCK_NAMES and tag.block != OTHERS, tag.name
        assert tag.summary and "\n" not in tag.summary, tag.name
        assert tag.url.startswith("https://vasp.at/wiki/index.php/"), tag.name
        assert tag.revision > 0, tag.name
        assert python_type(tag) != "Value", f"{tag.name}: type unknown"


def test_user_blocks_kept(table: dict[str, IncarTag]) -> None:
    block: str
    names: list[str]
    for block, names in USER_BLOCKS.items():
        in_block: list[str] = [t.name for t in table.values() if t.block == block]
        assert in_block[: len(names)] == names, block
    assert table["ALGO"].block == "Electronic minimization and mixing"
    assert table["PREC"].block == "PAW and POTCAR"
    assert table["LWAVE"].block == "Charge density and output files"


def test_types(table: dict[str, IncarTag]) -> None:
    expected: dict[str, str] = {
        "ENCUT": "float",
        "ISMEAR": "int",
        "LWAVE": "bool",
        "LREAL": "bool | str",
        "ALGO": "str",
        "MAGMOM": "list[float]",
        "LDAUL": "list[int]",
        "ANDERSEN_PROB": "float",
        "ML_CTIFOR": "float",
    }
    name: str
    for name, annotation in expected.items():
        assert python_type(table[name]) == annotation, name
    assert table["ML_MODE"].since == "6.4.0"
    assert table["KPAR"].since == "5.3.2"
    assert table["GGA"].since == ""


def test_python_names(table: dict[str, IncarTag]) -> None:
    assert python_name("PLUGINS/ML_MODE") == "plugins_ml_mode"
    assert python_name("lambda") == "lambda_"
    assert python_name("3D") == "tag_3d"
    names: list[str] = [tag.python_name for tag in table.values()]
    assert len(set(names)) == len(names)


def test_table_file_is_stable(table: dict[str, IncarTag], tmp_path: Path) -> None:
    written: Path = tmp_path / "incar_tags.toml"
    write_table(table, written)
    assert written.read_text() == default_table_path().read_text()
    assert read_table(written) == table


def test_generated_incar(table: dict[str, IncarTag]) -> None:
    module: Path = Path(incar.__file__)
    text: str = incar_module_text(table)
    if os.environ.get("CONVINSTALLER_UPDATE_SNAPSHOTS"):
        module.write_text(text, encoding="utf-8")
    assert module.read_text(encoding="utf-8") == text, (
        "incar.py differs from the table: regenerate it "
        "(CONVINSTALLER_UPDATE_SNAPSHOTS=1 pixi run test)"
    )
    names: list[str] = [item.name for item in fields(Incar)]
    assert set(names) == {tag.python_name for tag in table.values()}
    assert TAG_NAMES["langevin_gamma"] == "LANGEVIN_GAMMA"
    assert names[:5] == ["system", "istart", "encut", "gga", "isym"]


def test_incar_object() -> None:
    settings: Incar = Incar(encut=520, ismear=0, lreal="Auto", magmom=[1.0, -1.0])
    assert settings.encut == 520
    assert settings.nsw is None
