"""Online update: pending copy, report, accept, notes, stub (all offline)."""

import ast
import datetime
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from convinstallerpy.vasp.check import Issue, check_incar
from convinstallerpy.vasp.incar import Incar
from convinstallerpy.vasp.stub import Stub, stub_text, write_stub
from convinstallerpy.vasp.table import IncarTag, read_table
from convinstallerpy.vasp.update import (
    Report,
    Snapshot,
    UpdateError,
    accept,
    accepted_snapshot,
    age_warning,
    cache_folder,
    cached_notes,
    compare,
    current_table,
    load_snapshot,
    update,
)
from convinstallerpy.vasp.wiki import Note, WikiPage

DAY: datetime.datetime = datetime.datetime(2026, 12, 11, tzinfo=datetime.UTC)


def _page(title: str, revision: int, text: str, *categories: str) -> WikiPage:
    """A wiki page for compare()."""
    return WikiPage(
        title, revision, "2026-12-01T00:00:00Z", ("INCAR tag", *categories), text
    )


def test_cache_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CONVINSTALLER_CACHE", str(tmp_path))
    assert cache_folder() == tmp_path
    assert cache_folder(tmp_path / "x") == tmp_path / "x"
    monkeypatch.delenv("CONVINSTALLER_CACHE")
    assert cache_folder() == Path.home() / ".cache" / "convinstallerpy" / "vasp"


def test_update_then_accept(tmp_path: Path, fake_wiki: Callable[..., Any]) -> None:
    report: Report = update(fake_wiki(), tmp_path, now=DAY)
    # 3 pages against the 614 tags of the shipped table: an update to distrust.
    assert report.baseline == "shipped table"
    assert report.tags == 3
    assert len(report.removed_tags) == 611
    # The fake revisions are older than the shipped ones: also suspect.
    assert report.suspect[-1] == "611 of 614 tags disappeared (more than 5%)"
    assert "ML_MODE: revision went back from" in report.suspect[2]
    assert "**SUSPECT" in (tmp_path / "pending" / "report.md").read_text()
    # Nothing is used before accepting.
    assert accepted_snapshot(tmp_path) is None
    assert cached_notes(tmp_path) == {}
    assert current_table(tmp_path) == read_table()
    snapshot: Snapshot = accept(tmp_path)
    assert snapshot.fetched_at == "2026-12-11T00:00:00+00:00"
    assert not (tmp_path / "pending").exists()
    notes: dict[str, list[Note]] = cached_notes(tmp_path)
    assert [note.level for note in notes["ML_MODE"]] == ["mind", "warning"]
    assert notes["ML_MODE"][1].values == ("select",)
    table: dict[str, IncarTag] = current_table(tmp_path)
    assert sorted(table) == ["ENCUT", "ISMEAR", "ML_MODE"]
    assert table["ENCUT"].summary == read_table()["ENCUT"].summary  # review kept
    with pytest.raises(UpdateError, match="nothing to accept"):
        accept(tmp_path)


def test_second_update_against_the_accepted_copy(
    tmp_path: Path, fake_wiki: Callable[..., Any]
) -> None:
    update(fake_wiki(), tmp_path, now=DAY)
    accept(tmp_path)
    wiki: Any = fake_wiki()
    revision: int
    categories: list[str]
    text: str
    revision, categories, text = wiki.pages["ENCUT"]
    wiki.pages["ENCUT"] = (
        revision + 1,
        categories,
        text.replace("largest ENMAX", "400"),
    )
    revision, categories, text = wiki.pages["ML MODE"]
    wiki.pages["ML MODE"] = (revision - 5, categories, text + "{{NB|tip|New (test).}}")
    report: Report = update(wiki, tmp_path, now=DAY + datetime.timedelta(days=1))
    assert report.baseline == "accepted copy of 2026-12-11T00:00:00+00:00"
    assert report.new_tags == [] and report.removed_tags == []
    assert report.changes == ["ENCUT: default: 'largest ENMAX' -> '400'"]
    assert report.note_changes == ["ML_MODE: notes changed (2 -> 3)"]
    assert report.revisions_changed == 2
    assert report.suspect == ["ML_MODE: revision went back from 20 to 15"]
    # The copy in use is still the first one.
    assert current_table(tmp_path)["ENCUT"].default == "largest ENMAX"


def test_compare_new_and_removed() -> None:
    shipped: dict[str, IncarTag] = {
        name: tag for name, tag in read_table().items() if name in ("ENCUT", "NSW")
    }
    snapshot: Snapshot = Snapshot(
        "now",
        {
            "ENCUT": _page("ENCUT", 1, "{{TAGDEF|ENCUT|[real]|x}}", "Phonons"),
            "NEW TAG": _page("NEW TAG", 1, "{{TAGDEF|NEW_TAG|[integer]|0}}", "Phonons"),
        },
    )
    report: Report = compare(snapshot, None, shipped)
    assert report.new_tags == ["NEW_TAG"]
    assert report.removed_tags == ["NSW"]
    assert report.not_reviewed == ["NEW_TAG"]
    assert "ENCUT: default: 'largest ENMAX in the POTCAR file' -> 'x'" in report.changes
    assert report.suspect[0].startswith("ENCUT: revision went back from")
    assert report.suspect[1] == "1 of 2 tags disappeared (more than 5%)"
    text: str = report.text()
    assert "## New tags (not reviewed yet): 1" in text
    assert "convinstaller vasp accept" in text


def test_broken_copy(tmp_path: Path) -> None:
    (tmp_path / "pages.json").write_text('{"pages": {}}')
    with pytest.raises(UpdateError, match="not a copy"):
        load_snapshot(tmp_path)


def test_age_warning(tmp_path: Path, fake_wiki: Callable[..., Any]) -> None:
    warning: str | None = age_warning(tmp_path)
    assert warning is not None and "no accepted copy" in warning
    update(fake_wiki(), tmp_path, now=DAY)
    accept(tmp_path)
    assert age_warning(tmp_path, now=DAY + datetime.timedelta(days=10)) is None
    old: str | None = age_warning(tmp_path, now=DAY + datetime.timedelta(days=45))
    assert old is not None and "45 days old" in old


def test_check_with_the_accepted_copy(
    tmp_path: Path, fake_wiki: Callable[..., Any]
) -> None:
    update(fake_wiki(), tmp_path, now=DAY)
    accept(tmp_path)
    issues: list[Issue] = check_incar(
        Incar(ml_mode="select", nsw=10),
        vasp_version="6.4.3",
        notes=cached_notes(tmp_path),
        table=current_table(tmp_path),
    )
    assert [(issue.level, issue.tag) for issue in issues] == [
        ("warning", "NSW"),
        ("warning", "ML_MODE"),
        ("info", "ML_MODE"),
    ]
    assert issues[1].message.startswith(
        "about your value: warning: With ML_MODE = select"
    )
    assert "no longer an INCAR tag" in issues[0].message


def test_stub_text() -> None:
    shipped: dict[str, IncarTag] = read_table()
    text: str
    hidden: list[str]
    text, hidden = stub_text(
        shipped,
        shipped,
        {"ENCUT": "Cutoff of the basis set (test)."},
        {"ENCUT": [Note("tip", "Converge it (test).")]},
        vasp_version="6.3.2",
        source="accepted copy of today",
    )
    ast.parse(text)
    assert "ML_MODE" in hidden and "KPAR" not in hidden
    assert "    ml_mode:" not in text
    assert "    kpar: int | None = None" in text
    assert "Wiki: Cutoff of the basis set (test)." in text
    assert "Tip: Converge it (test)." in text
    assert "TAG_NAMES: dict[str, str]" in text
    every: str = stub_text(shipped, shipped, {}, {})[0]
    assert every.count(" | None = None") == len(shipped)


def test_write_stub(tmp_path: Path, fake_wiki: Callable[..., Any]) -> None:
    cache: Path = tmp_path / "cache"
    plain: Stub = write_stub(tmp_path / "typings", folder=cache)
    assert plain.path == tmp_path / "typings" / "convinstallerpy" / "vasp" / "incar.pyi"
    assert plain.fields == 614 and plain.source == ""
    update(fake_wiki(), cache, now=DAY)
    accept(cache)
    rich: Stub = write_stub(tmp_path / "typings", vasp_version="6.3.0", folder=cache)
    assert "ML_MODE" in rich.hidden
    text: str = rich.path.read_text()
    assert "Wiki: Cutoff of the basis set (test text)." in text
    assert "Not on the wiki any more" in text  # NSW is not in the fake copy
