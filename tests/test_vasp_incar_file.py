"""Writing and reading INCAR files: blocks, values, round trips."""

from pathlib import Path

import pytest

from convinstallerpy.vasp.incar import Incar
from convinstallerpy.vasp.incar_file import (
    IncarError,
    format_value,
    incar_from_text,
    incar_text,
    parse_incar_text,
    parse_value,
    read_incar,
    write_incar,
)

AIMD: Incar = Incar(
    system="Li2O npt 600K",
    istart=0,
    encut=600,
    gga="PS",
    isym=0,
    algo="Normal",
    prec="Normal",
    nelm=60,
    ediff=1e-6,
    ediffg=-0.01,
    sigma=0.05,
    ibrion=0,
    mdalgo=3,
    isif=3,
    potim=1.0,
    nsw=1000,
    tebeg=600,
    langevin_gamma=[10.0, 10.0],
    langevin_gamma_l=1.0,
    pmass=1000.0,
    ml_lmlff=True,
    ml_mode="train",
    ncore=8,
    kpar=1,
    lreal=False,
    ismear=0,
    lcharg=False,
    lwave=False,
    magmom=[1.0, 1.0, 0.0],
    random_seed=[123, 0, 0],
)
"""An MD run with a machine-learned force field, as in your AIMD studies."""


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (True, ".TRUE."),
        (False, ".FALSE."),
        (520, "520"),
        (520.0, "520.0"),
        (1e-6, "1e-06"),
        (0.1, "0.1"),
        (1 / 3, "0.3333333333333333"),
        ("Fast", "Fast"),
        ([10.0, 10], "10.0 10"),
        ([True, False], ".TRUE. .FALSE."),
    ],
)
def test_format_value(value: object, text: str) -> None:
    assert format_value(value) == text  # type: ignore[arg-type]  # all Value members


def test_format_value_refuses() -> None:
    with pytest.raises(IncarError, match="empty"):
        format_value([])
    with pytest.raises(IncarError, match="nested"):
        format_value([[1.0]])  # type: ignore[arg-type]  # refused at run time too


def test_blocks_in_order_and_only_set_tags() -> None:
    text: str = incar_text(AIMD, extra={"lclimb": True})
    lines: list[str] = text.splitlines()
    assert lines[0].startswith("# INCAR written by ConvInstallerPy")
    assert lines[1] == "  SYSTEM = Li2O npt 600K"
    comments: list[str] = [line for line in lines[2:] if line.startswith("#")]
    assert comments == [
        "# Essential",
        "# PAW and POTCAR",
        "# Magnetism and spin-orbit",
        "# Electronic minimization and mixing",
        "# Loops or thresholds",
        "# Molecular dynamics",
        "# Langevin",
        "# Machine Learning",
        "# Parallelisation and efficiency",
        "# Charge density and output files",
        "# Others",
    ]
    tags: list[str] = [line.split("=")[0].strip() for line in lines if " = " in line]
    assert len(tags) == 31  # 30 fields set, 1 extra: nothing added
    assert "  ENCUT  = 600" in lines  # aligned within its block
    assert "  RANDOM_SEED = 123 0 0" in lines
    assert lines[-1] == "  LCLIMB = .TRUE."
    assert "  EDIFF  = 1e-06" in lines


def test_extra_must_not_be_a_wiki_tag() -> None:
    with pytest.raises(IncarError, match="encut="):
        incar_text(Incar(), extra={"ENCUT": 400})


def test_empty_incar() -> None:
    assert incar_text(Incar()).count("\n") == 1  # the header only


def test_parse_text() -> None:
    text: str = (
        "# comment = not a tag\n"
        "  encut = 400 ! comment\n"
        "ISMEAR = 0; SIGMA = 0.1\n"
        "ENCUT = 500\n"
        "# Langevin\n"
    )
    assert parse_incar_text(text) == {"ENCUT": "500", "ISMEAR": "0", "SIGMA": "0.1"}


@pytest.mark.parametrize(
    ("text", "annotation", "value"),
    [
        (".FALSE.", "bool | str", False),
        ("Auto", "bool | str", "Auto"),
        ("F", "bool", False),
        ("1E-6", "float", 1e-6),
        ("1d-6", "float", 1e-6),
        ("600", "float", 600.0),
        ("4*1.0 2*0", "list[float]", [1.0, 1.0, 1.0, 1.0, 0.0, 0.0]),
        ("2", "list[int]", [2]),
        ("1 2 3", "int | list[int]", [1, 2, 3]),
        ("7", "int | list[int]", 7),
        ("whatever 2", "Value", ["whatever", "2"]),
        (".TRUE.", "Value", True),
    ],
)
def test_parse_value(text: str, annotation: str, value: object) -> None:
    assert parse_value(text, annotation) == value


def test_parse_value_refuses() -> None:
    with pytest.raises(IncarError, match="not a float"):
        parse_value("abc", "float")


def test_round_trip(tmp_path: Path) -> None:
    path: Path = write_incar(AIMD, tmp_path, extra={"IOPT": 3})
    incar: Incar
    extra: dict[str, str]
    incar, extra = read_incar(path)
    assert incar == AIMD
    assert extra == {"IOPT": "3"}
    # A real given as 600 is read back as 600.0 (same value for VASP); from
    # then on the text is stable.
    again: str = incar_text(incar, extra={"IOPT": 3})
    assert "  ENCUT  = 600.0" in again
    assert incar_text(incar_from_text(again)[0], extra={"IOPT": 3}) == again


def test_reads_an_incar_of_gw_vasp_gen() -> None:
    # Layout written by ml_dft_gw's gw_vasp_gen: empty blocks, "  TAG  = value".
    text: str = (
        "# INCAR file generated using GW library.\n"
        "  SYSTEM = Li2O bulk\n"
        "# Essential\n"
        "  ENCUT  = 600\n"
        "  GGA  = PS\n"
        "# Loops or thresholds\n"
        "  EDIFF  = 0.000001\n"
        "# Nose-Hoover\n"
        "# Others\n"
        "  LREAL  = .FALSE.\n"
        "  LCLIMB  = .TRUE.\n"
    )
    incar: Incar
    extra: dict[str, str]
    incar, extra = incar_from_text(text)
    assert incar == Incar(
        system="Li2O bulk", encut=600.0, gga="PS", ediff=1e-6, lreal=False
    )
    assert extra == {"LCLIMB": ".TRUE."}


def test_bad_value_names_the_tag() -> None:
    with pytest.raises(IncarError, match="ENCUT"):
        incar_from_text("ENCUT = high\n")
