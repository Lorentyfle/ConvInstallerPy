"""Checks of an Incar: types, values, conditions, versions, notes, unknown tags."""

import pytest

from convinstallerpy.vasp.check import (
    CheckError,
    Issue,
    check_incar,
    format_issues,
    raise_for,
)
from convinstallerpy.vasp.incar import Incar
from convinstallerpy.vasp.wiki import Note


def _levels(issues: list[Issue]) -> list[tuple[str, str]]:
    """(level, tag) of each issue."""
    return [(issue.level, issue.tag) for issue in issues]


def test_a_usual_incar_is_clean() -> None:
    incar: Incar = Incar(
        encut=520,
        ismear=0,
        sigma=0.05,
        lreal="Auto",
        algo="Fast",
        ibrion=0,
        mdalgo=3,
        langevin_gamma=[10.0, 10.0],
        smass=-3,
        isym=0,
        magmom=[1, 2.0],
        ldaul=[2, -1],
        random_seed=[1, 0, 0],
    )
    assert check_incar(incar, vasp_version="6.4.3") == []


@pytest.mark.parametrize(
    ("incar", "message"),
    [
        (Incar(encut="520"), "expected float, got str"),  # type: ignore[arg-type]
        (Incar(lwave=1), "expected bool, got int"),  # type: ignore[arg-type]
        (Incar(magmom=[1.0, "a"]), "expected list[float]"),  # type: ignore[list-item]
        (Incar(ibrion=4), "not an allowed value"),
        (Incar(lreal="maybe"), "not an allowed value"),
        (Incar(ml_mode="trains"), "not an allowed value"),
        (Incar(ismear=-7), "must be >0"),
        (Incar(smass=-7.0), "must be ≥ 0"),
        (Incar(andersen_prob=1.5), "must satisfy 0≤x≤1"),
    ],
)
def test_errors(incar: Incar, message: str) -> None:
    issues: list[Issue] = check_incar(incar)
    assert [issue.level for issue in issues] == ["error"]
    assert message in issues[0].message
    assert issues[0].url.startswith("https://vasp.at/wiki/index.php/")


@pytest.mark.parametrize(
    "incar",
    [
        Incar(ismear=0),  # named values are not held to the "> 0" of the integer
        Incar(ismear=-5),
        Incar(ismear=2),
        Incar(smass=-3),
        Incar(smass=0.5),
        Incar(ml_mode="TRAIN"),  # names match regardless of case
        Incar(lreal="a"),  # synonym of Auto
        Incar(ibrion=44),
    ],
)
def test_allowed(incar: Incar) -> None:
    assert check_incar(incar) == []


def test_version() -> None:
    incar: Incar = Incar(ml_mode="train", kpar=2)
    too_old: list[Issue] = check_incar(incar, vasp_version="6.3.2")
    assert _levels(too_old) == [("error", "ML_MODE")]
    assert "needs VASP 6.4.0 or later; this VASP is 6.3.2" in too_old[0].message
    assert check_incar(incar, vasp_version="6.4") == []
    assert check_incar(incar, vasp_version="6.4.3") == []
    assert check_incar(incar) == []  # no version: no check


def test_notes() -> None:
    notes: dict[str, list[Note]] = {
        "ML_MODE": [
            Note("warning", "Select makes no prediction.", ("select",)),
            Note("warning", "Spelling must be exact."),
            Note("tip", "Raise ML_MCONF_NEW."),
        ]
    }
    selected: list[Issue] = check_incar(Incar(ml_mode="select"), notes=notes)
    assert _levels(selected) == [
        ("warning", "ML_MODE"),
        ("warning", "ML_MODE"),
        ("info", "ML_MODE"),
    ]
    assert selected[0].message.startswith("about your value: warning:")
    trained: list[Issue] = check_incar(Incar(ml_mode="train"), notes=notes)
    # The warning about "select" does not concern train: an info only.
    assert [issue.level for issue in trained] == ["warning", "info", "info"]
    assert check_incar(Incar(encut=400), notes=notes) == []


def test_unknown_tags() -> None:
    issues: list[Issue] = check_incar(Incar(), extra={"encutt": 400, "LCLIMB": True})
    assert _levels(issues) == [("warning", "ENCUTT"), ("warning", "LCLIMB")]
    assert "did you mean ENCUT" in issues[0].message
    assert "did you mean" not in issues[1].message


def test_errors_come_first() -> None:
    notes: dict[str, list[Note]] = {"ENCUT": [Note("tip", "x")]}
    issues: list[Issue] = check_incar(
        Incar(encut=400, ibrion=4), extra={"FOO": 1}, notes=notes
    )
    assert [issue.level for issue in issues] == ["error", "warning", "info"]


def test_modes_and_format() -> None:
    issues: list[Issue] = check_incar(Incar(ibrion=4), extra={"FOO": 1})
    raise_for(issues, "warn")
    raise_for(issues, "off")
    with pytest.raises(CheckError, match="IBRION = 4"):
        raise_for(issues, "error")
    raise_for(check_incar(Incar(), extra={"FOO": 1}), "error")  # warnings only
    with pytest.raises(ValueError, match="expected one of"):
        raise_for(issues, "strict")
    info: Issue = Issue("info", "ENCUT", "400", "tip: x")
    text: str = format_issues([*issues, info], infos=False)
    assert text.splitlines()[0].startswith("[error] IBRION = 4: not an allowed value")
    assert "[info]" not in text
    assert "[info] ENCUT = 400: tip: x" in format_issues([info])
