"""The online update: download, compare, report, accept (docs/spec/vasp.qmd).

update() downloads the INCAR tag pages into a pending copy and writes a
report of what changed since the copy in use; nothing else changes until
accept() makes the pending copy the one in use. The copy in use gives the
wiki notes to the checks (cached_notes), the current facts of the tags
(current_table) and the rich hover (stub.py). The table shipped with the
package changes only by a commit, after review.

Copies live in CONVINSTALLER_CACHE (default ~/.cache/convinstallerpy/vasp):
pending/ and accepted/, each with pages.json and report.md.
"""

import datetime
import json
import os
import shutil
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from convinstallerpy.vasp.online import JsonFetcher, fetch_incar_pages, https_fetcher
from convinstallerpy.vasp.table import IncarTag, read_table, table_from_pages
from convinstallerpy.vasp.wiki import Note, WikiPage, parse_notes, tag_name

PENDING: str = "pending"
ACCEPTED: str = "accepted"
SUSPECT_DROP: float = 0.05
"""Fraction of tags whose disappearance in one update marks it as suspect
(every removed tag is listed in any case)."""

MAX_AGE_DAYS: float = 30.0
"""Age of the copy in use above which a warning is given."""

_FACTS: tuple[str, ...] = (
    "types",
    "condition",
    "allowed",
    "default",
    "since",
    "wiki_categories",
)
"""Fields of a tag that come from the wiki and are compared."""


class UpdateError(RuntimeError):
    """No pending copy to accept, or a copy that cannot be read."""


@dataclass
class Snapshot:
    """A downloaded copy of the INCAR tag pages."""

    fetched_at: str
    """When it was downloaded (UTC, ISO 8601)."""

    pages: dict[str, WikiPage]
    """Pages by title."""


@dataclass
class Report:
    """What an update changes, compared with the copy in use."""

    fetched_at: str
    baseline: str
    """What it is compared with: "accepted copy of <date>" or "shipped table"."""

    tags: int = 0
    new_tags: list[str] = field(default_factory=list)
    removed_tags: list[str] = field(default_factory=list)
    changes: list[str] = field(default_factory=list)
    """"TAG: field: old -> new" for each fact that changed."""

    note_changes: list[str] = field(default_factory=list)
    """"TAG: notes changed" (or added), against the accepted copy."""

    revisions_changed: int = 0
    not_reviewed: list[str] = field(default_factory=list)
    suspect: list[str] = field(default_factory=list)
    """Reasons not to trust this download."""

    def text(self) -> str:
        """The report as Markdown.

        Returns:
            The text written to report.md.
        """
        lines: list[str] = [
            f"# VASP wiki update of {self.fetched_at}",
            "",
            f"Compared with: {self.baseline}. {self.tags} INCAR tag pages.",
            "",
        ]
        if self.suspect:
            lines += ["**SUSPECT: check before accepting.**", ""]
            lines += [f"- {reason}" for reason in self.suspect] + [""]
        sections: list[tuple[str, list[str]]] = [
            ("New tags (not reviewed yet)", self.new_tags),
            ("Removed tags", self.removed_tags),
            ("Changed facts", self.changes),
            ("Changed notes", self.note_changes),
        ]
        title: str
        items: list[str]
        for title, items in sections:
            lines.append(f"## {title}: {len(items)}")
            lines.append("")
            lines += [f"- {item}" for item in items]
            if items:
                lines.append("")
        lines += [
            f"Pages with a new revision: {self.revisions_changed}.",
            f"Tags not reviewed yet: {len(self.not_reviewed)}.",
            "",
            "Nothing is used until accepted: convinstaller vasp accept",
        ]
        return "\n".join(lines) + "\n"


def cache_folder(folder: Path | None = None) -> Path:
    """Folder of the downloaded copies.

    Args:
        folder: Given folder; None reads CONVINSTALLER_CACHE, else
            ~/.cache/convinstallerpy/vasp.

    Returns:
        The folder (not created).
    """
    if folder is not None:
        return folder
    variable: str | None = os.environ.get("CONVINSTALLER_CACHE")
    if variable:
        return Path(variable)
    return Path.home() / ".cache" / "convinstallerpy" / "vasp"


def update(
    fetch: JsonFetcher | None = None,
    folder: Path | None = None,
    now: datetime.datetime | None = None,
) -> Report:
    """Download the tag pages into the pending copy and report the changes.

    Args:
        fetch: API caller; None uses https_fetcher().
        folder: Cache folder; None as cache_folder().
        now: Date of the download (tests); None is the current UTC time.

    Returns:
        The report (also written to <folder>/pending/report.md).
    """
    base: Path = cache_folder(folder)
    pages: dict[str, WikiPage] = fetch_incar_pages(fetch or https_fetcher())
    stamp: str = (now or datetime.datetime.now(datetime.UTC)).isoformat(
        timespec="seconds"
    )
    snapshot: Snapshot = Snapshot(fetched_at=stamp, pages=pages)
    accepted: Snapshot | None = load_snapshot(base / ACCEPTED)
    report: Report = compare(snapshot, accepted, read_table())
    pending: Path = base / PENDING
    save_snapshot(snapshot, pending)
    (pending / "report.md").write_text(report.text(), encoding="utf-8")
    return report


def accept(folder: Path | None = None) -> Snapshot:
    """Make the pending copy the copy in use.

    Args:
        folder: Cache folder; None as cache_folder().

    Returns:
        The accepted copy.

    Raises:
        UpdateError: No pending copy.
    """
    base: Path = cache_folder(folder)
    pending: Path = base / PENDING
    snapshot: Snapshot | None = load_snapshot(pending)
    if snapshot is None:
        raise UpdateError(
            f"nothing to accept in {pending}: run convinstaller vasp update"
        )
    accepted: Path = base / ACCEPTED
    if accepted.exists():
        shutil.rmtree(accepted)
    pending.rename(accepted)
    return snapshot


def compare(
    snapshot: Snapshot, accepted: Snapshot | None, shipped: Mapping[str, IncarTag]
) -> Report:
    """Changes of a download against the copy in use.

    Facts are compared with the accepted copy, or with the shipped table
    when nothing was accepted yet; notes with the accepted copy only.

    Args:
        snapshot: The new download.
        accepted: The copy in use, if any.
        shipped: The table shipped with the package (reviews, first facts).

    Returns:
        The report.
    """
    new_table: dict[str, IncarTag] = table_from_pages(snapshot.pages, shipped)
    old_table: Mapping[str, IncarTag] = (
        table_from_pages(accepted.pages, shipped) if accepted is not None else shipped
    )
    baseline: str = (
        f"accepted copy of {accepted.fetched_at}"
        if accepted is not None
        else "shipped table"
    )
    report: Report = Report(
        fetched_at=snapshot.fetched_at, baseline=baseline, tags=len(new_table)
    )
    report.new_tags = sorted(name for name in new_table if name not in old_table)
    report.removed_tags = sorted(name for name in old_table if name not in new_table)
    report.not_reviewed = sorted(
        name for name, tag in new_table.items() if tag.batch == 0
    )
    name: str
    for name in new_table:
        if name not in old_table:
            continue
        old: IncarTag = old_table[name]
        new: IncarTag = new_table[name]
        key: str
        for key in _FACTS:
            before: Any = getattr(old, key)
            after: Any = getattr(new, key)
            if before != after:
                report.changes.append(f"{name}: {key}: {before!r} -> {after!r}")
        if new.revision != old.revision:
            report.revisions_changed += 1
        if new.revision < old.revision:
            report.suspect.append(
                f"{name}: revision went back from {old.revision} to {new.revision}"
            )
    if accepted is not None:
        report.note_changes = _note_changes(accepted.pages, snapshot.pages)
    dropped: int = len(report.removed_tags)
    if old_table and dropped > SUSPECT_DROP * len(old_table):
        report.suspect.append(
            f"{dropped} of {len(old_table)} tags disappeared (more than "
            f"{SUSPECT_DROP:.0%})"
        )
    return report


def _note_changes(
    old: Mapping[str, WikiPage], new: Mapping[str, WikiPage]
) -> list[str]:
    """Tags whose notes changed between two copies.

    Args:
        old: Pages of the copy in use.
        new: Pages of the download.

    Returns:
        "TAG: notes changed" or "TAG: notes added", sorted.
    """
    changed: list[str] = []
    title: str
    page: WikiPage
    for title, page in new.items():
        name: str = tag_name(title)
        after: list[Note] = parse_notes(page.wikitext, name)
        if title not in old:
            if after:
                changed.append(f"{name}: notes added ({len(after)})")
            continue
        before: list[Note] = parse_notes(old[title].wikitext, name)
        if before != after:
            changed.append(f"{name}: notes changed ({len(before)} -> {len(after)})")
    return sorted(changed)


def save_snapshot(snapshot: Snapshot, folder: Path) -> None:
    """Write a copy as <folder>/pages.json.

    Args:
        snapshot: The copy.
        folder: Its folder (created, emptied of an older pages.json).
    """
    folder.mkdir(parents=True, exist_ok=True)
    data: dict[str, Any] = {
        "fetched_at": snapshot.fetched_at,
        "pages": {title: asdict(page) for title, page in snapshot.pages.items()},
    }
    (folder / "pages.json").write_text(json.dumps(data, indent=1), encoding="utf-8")


def load_snapshot(folder: Path) -> Snapshot | None:
    """Read a copy written by save_snapshot.

    Args:
        folder: Its folder.

    Returns:
        The copy, or None if the folder has none.

    Raises:
        UpdateError: The file exists but is not a copy.
    """
    path: Path = folder / "pages.json"
    if not path.is_file():
        return None
    try:
        data: Any = json.loads(path.read_text(encoding="utf-8"))
        pages: dict[str, WikiPage] = {}
        title: str
        entry: dict[str, Any]
        for title, entry in data["pages"].items():
            pages[title] = WikiPage(
                title=entry["title"],
                revision=int(entry["revision"]),
                timestamp=str(entry["timestamp"]),
                categories=tuple(entry["categories"]),
                wikitext=str(entry["wikitext"]),
            )
        snapshot: Snapshot = Snapshot(fetched_at=str(data["fetched_at"]), pages=pages)
    except (KeyError, TypeError, ValueError) as error:
        raise UpdateError(f"{path} is not a copy of the wiki: {error}") from error
    return snapshot


def accepted_snapshot(folder: Path | None = None) -> Snapshot | None:
    """The copy in use.

    Args:
        folder: Cache folder; None as cache_folder().

    Returns:
        The accepted copy, or None if nothing was accepted.
    """
    return load_snapshot(cache_folder(folder) / ACCEPTED)


def current_table(folder: Path | None = None) -> dict[str, IncarTag]:
    """Tag facts of the copy in use, with the shipped reviews.

    Args:
        folder: Cache folder; None as cache_folder().

    Returns:
        The table of the accepted copy, or the shipped table if nothing was
        accepted.
    """
    shipped: dict[str, IncarTag] = read_table()
    snapshot: Snapshot | None = accepted_snapshot(folder)
    if snapshot is None:
        return shipped
    return table_from_pages(snapshot.pages, shipped)


def cached_notes(folder: Path | None = None) -> dict[str, list[Note]]:
    """Wiki notes of every tag, from the copy in use.

    Args:
        folder: Cache folder; None as cache_folder().

    Returns:
        Notes by tag name ({} if nothing was accepted).
    """
    snapshot: Snapshot | None = accepted_snapshot(folder)
    notes: dict[str, list[Note]] = {}
    if snapshot is None:
        return notes
    page: WikiPage
    for page in snapshot.pages.values():
        name: str = tag_name(page.title)
        notes[name] = parse_notes(page.wikitext, name)
    return notes


def age_warning(
    folder: Path | None = None,
    max_age_days: float = MAX_AGE_DAYS,
    now: datetime.datetime | None = None,
) -> str | None:
    """Warning about the copy in use: missing, or older than max_age_days.

    Args:
        folder: Cache folder; None as cache_folder().
        max_age_days: Age above which to warn.
        now: Current time (tests); None is the current UTC time.

    Returns:
        The warning, or None.
    """
    snapshot: Snapshot | None = accepted_snapshot(folder)
    if snapshot is None:
        return (
            "no accepted copy of the VASP wiki: the wiki notes are not checked "
            "(convinstaller vasp update, then accept, where there is internet)"
        )
    fetched: datetime.datetime = datetime.datetime.fromisoformat(snapshot.fetched_at)
    age: datetime.timedelta = (now or datetime.datetime.now(datetime.UTC)) - fetched
    days: float = age.total_seconds() / 86400
    if days > max_age_days:
        return (
            f"the copy of the VASP wiki in use is {days:.0f} days old "
            f"(from {snapshot.fetched_at}): update it where there is internet"
        )
    return None
