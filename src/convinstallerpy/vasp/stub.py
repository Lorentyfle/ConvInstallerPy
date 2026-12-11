"""Local type stub of Incar: richer hover, only the tags your VASP has.

docs/spec/vasp.qmd, "Online update". The stub is written in a typings/
folder of the user's workspace (Pylance reads it before the package; never
committed). Its fields are those of the shipped Incar, so it never offers a
field the real class lacks; on hover each also shows the wiki's description
and notes from the accepted copy. Given a VASP version, the tags that version
does not have are left out, so the editor neither completes nor accepts
them (the check also reports them as errors).
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from convinstallerpy.vasp.table import (
    IncarTag,
    field_docstring,
    ordered,
    python_type,
    read_table,
)
from convinstallerpy.vasp.update import (
    Snapshot,
    accepted_snapshot,
    cached_notes,
    current_table,
)
from convinstallerpy.vasp.wiki import (
    Note,
    WikiPage,
    description,
    tag_name,
    version_older,
)

STUB_PATH: tuple[str, ...] = ("convinstallerpy", "vasp", "incar.pyi")
"""Place of the stub in the typings folder."""


@dataclass
class Stub:
    """A written stub."""

    path: Path
    fields: int
    hidden: list[str] = field(default_factory=list)
    """Tags left out: newer than the VASP version given."""

    source: str = ""
    """Where the wiki text comes from ("accepted copy of <date>" or none)."""


def stub_text(
    shipped: Mapping[str, IncarTag],
    current: Mapping[str, IncarTag],
    descriptions: Mapping[str, str],
    notes: Mapping[str, Sequence[Note]],
    vasp_version: str | None = None,
    source: str = "",
) -> tuple[str, list[str]]:
    """Source of the stub.

    Args:
        shipped: Shipped table (the fields of the real Incar).
        current: Facts of the copy in use (shipped facts where it has none).
        descriptions: Wiki description by tag name.
        notes: Wiki notes by tag name.
        vasp_version: Leave out the tags newer than this version; None keeps
            every tag.
        source: What the wiki text comes from, for the header.

    Returns:
        The stub text, and the names of the tags left out.
    """
    hidden: list[str] = []
    body: list[str] = []
    tag: IncarTag
    for tag in ordered(shipped):
        facts: IncarTag = current.get(tag.name, tag)
        if vasp_version and facts.since and version_older(vasp_version, facts.since):
            hidden.append(tag.name)
            continue
        extra: list[str] = []
        if tag.name not in current:
            extra.append("Not on the wiki any more (copy in use).")
        if descriptions.get(tag.name):
            extra.append(f"Wiki: {descriptions[tag.name]}")
        note: Note
        for note in notes.get(tag.name, ()):
            extra.append(f"{note.level.capitalize()}: {note.text}")
        if body:
            body.append("")
        body.append(f"    {tag.python_name}: {python_type(facts)} | None = None")
        body.extend(field_docstring(facts, extra))
    version: str = f" for VASP {vasp_version}" if vasp_version else ""
    lines: list[str] = [
        f'"""Local stub of Incar{version}: written by convinstaller vasp stub.',
        "",
        "Not part of the package and never committed: the editor reads it for the",
        f"hover. Wiki text: {source or 'none (no accepted copy)'}.",
    ]
    if hidden:
        lines.append(f"Left out (newer than VASP {vasp_version}): {', '.join(hidden)}.")
    lines += [
        '"""',
        "",
        "from dataclasses import dataclass",
        "",
        "from convinstallerpy.vasp.table import Value",
        "",
        "@dataclass(kw_only=True)",
        "class Incar:",
        f'    """INCAR tags of a VASP calculation{version}."""',
        "",
        *body,
        "",
        "TAG_NAMES: dict[str, str]",
    ]
    return "\n".join(lines) + "\n", hidden


def write_stub(
    output: Path,
    vasp_version: str | None = None,
    folder: Path | None = None,
) -> Stub:
    """Write <output>/convinstallerpy/vasp/incar.pyi from the copy in use.

    Args:
        output: The typings folder of the workspace (e.g. ./typings).
        vasp_version: Leave out the tags newer than this version.
        folder: Cache folder; None as update.cache_folder().

    Returns:
        The written stub.
    """
    shipped: dict[str, IncarTag] = read_table()
    snapshot: Snapshot | None = accepted_snapshot(folder)
    descriptions: dict[str, str] = {}
    notes: dict[str, list[Note]] = cached_notes(folder)
    source: str = ""
    if snapshot is not None:
        source = f"accepted copy of {snapshot.fetched_at}"
        page: WikiPage
        for page in snapshot.pages.values():
            descriptions[tag_name(page.title)] = description(page.wikitext)
    text: str
    hidden: list[str]
    text, hidden = stub_text(
        shipped, current_table(folder), descriptions, notes, vasp_version, source
    )
    path: Path = output.joinpath(*STUB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    stub: Stub = Stub(
        path=path, fields=len(shipped) - len(hidden), hidden=hidden, source=source
    )
    return stub
