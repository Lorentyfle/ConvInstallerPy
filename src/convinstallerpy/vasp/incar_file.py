"""Write and read INCAR files, in blocks (docs/spec/vasp.qmd).

Writing: the tags set in an Incar (and extra tags the wiki does not list,
such as the VTST ones), each block under a "# <block>" comment, blocks in
file order, a block with no tag set left out. Values are written exactly as
given: no rounding, no added tag.

Reading: the inverse, so an existing INCAR can be checked or rewritten.
"""

import re
from collections.abc import Mapping
from dataclasses import fields
from pathlib import Path
from typing import Any

import convinstallerpy
from convinstallerpy.vasp.blocks import BLOCK_NAMES, OTHERS
from convinstallerpy.vasp.incar import TAG_NAMES, Incar
from convinstallerpy.vasp.table import IncarTag, Value, python_type, read_table

FIRST_BLOCK: str = BLOCK_NAMES[0]
"""Block written without its comment line (SYSTEM, the title)."""

_LOGICAL_TRUE: frozenset[str] = frozenset({".TRUE.", "T", "TRUE", ".T."})
_LOGICAL_FALSE: frozenset[str] = frozenset({".FALSE.", "F", "FALSE", ".F."})
_INTEGER: re.Pattern[str] = re.compile(r"[+-]?\d+")
_REAL: re.Pattern[str] = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eEdD][+-]?\d+)?")
_REPEAT: re.Pattern[str] = re.compile(r"(\d+)\*(\S+)")


class IncarError(ValueError):
    """An INCAR that cannot be written or read as asked."""


def format_value(value: Value) -> str:
    """INCAR text of a value.

    Args:
        value: bool, int, float, str, or a list of them.

    Returns:
        .TRUE./.FALSE. for booleans, repr() for numbers (no digit lost),
        strings as given, lists space-separated.

    Raises:
        IncarError: Another type, or an empty list.
    """
    if isinstance(value, bool):
        return ".TRUE." if value else ".FALSE."
    if isinstance(value, int | float):
        return repr(value)
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        if not value:
            raise IncarError("an empty list cannot be written")
        items: list[str] = []
        item: Any
        for item in value:
            if isinstance(item, list):
                raise IncarError(f"nested list {value!r}: give a flat list")
            items.append(format_value(item))
        return " ".join(items)
    raise IncarError(f"cannot write {value!r} ({type(value).__name__})")


def incar_values(incar: Incar) -> dict[str, Value]:
    """Tags set in an Incar, by INCAR name, in field order.

    Args:
        incar: The settings.

    Returns:
        {tag name: value} of every field that is not None.
    """
    values: dict[str, Value] = {}
    item: Any
    for item in fields(incar):
        value: Any = getattr(incar, item.name)
        if value is not None:
            values[TAG_NAMES[item.name]] = value
    return values


def incar_text(
    incar: Incar,
    extra: Mapping[str, Value] | None = None,
    table: Mapping[str, IncarTag] | None = None,
) -> str:
    """Text of the INCAR file.

    Args:
        incar: The settings.
        extra: Tags that are not INCAR tags of the wiki (e.g. VTST's IOPT),
            written under "# Others" in the order given.
        table: Keyword table; None reads the shipped one.

    Returns:
        The file text.

    Raises:
        IncarError: An extra tag that is in fact a field of Incar, or a
            value that cannot be written.
    """
    tags: Mapping[str, IncarTag] = table if table is not None else read_table()
    by_block: dict[str, list[tuple[str, str]]] = {name: [] for name in BLOCK_NAMES}
    name: str
    value: Value
    for name, value in incar_values(incar).items():
        by_block[tags[name].effective_block].append((name, format_value(value)))
    upper: dict[str, str] = {tag.upper(): tag for tag in tags}
    for name, value in (extra or {}).items():
        if name.upper() in upper:
            raise IncarError(
                f"extra tag {name} is an INCAR tag: set it in Incar "
                f"({tags[upper[name.upper()]].python_name}=...)"
            )
        by_block[OTHERS].append((name.upper(), format_value(value)))
    lines: list[str] = [
        f"# INCAR written by ConvInstallerPy {convinstallerpy.__version__}"
    ]
    block: str
    for block in BLOCK_NAMES:
        entries: list[tuple[str, str]] = by_block[block]
        if not entries:
            continue
        if block != FIRST_BLOCK:
            lines.append(f"# {block}")
        width: int = max(len(entry[0]) for entry in entries)
        text: str
        for name, text in entries:
            lines.append(f"  {name.ljust(width)} = {text}")
    return "\n".join(lines) + "\n"


def write_incar(
    incar: Incar,
    folder: Path,
    extra: Mapping[str, Value] | None = None,
) -> Path:
    """Write <folder>/INCAR.

    Args:
        incar: The settings.
        folder: Existing folder.
        extra: Tags that are not INCAR tags of the wiki (see incar_text).

    Returns:
        Path of the written file.
    """
    path: Path = folder / "INCAR"
    path.write_text(incar_text(incar, extra), encoding="utf-8")
    return path


def parse_incar_text(text: str) -> dict[str, str]:
    """Tags of an INCAR file, as text.

    Comments (# or !) are removed; ";" separates statements on one line;
    tag names are upper-cased.

    Args:
        text: File text.

    Returns:
        {TAG: value text}, the last one winning when a tag is repeated.
    """
    tags: dict[str, str] = {}
    line: str
    for line in text.splitlines():
        statement: str
        for statement in re.split(r"[#!]", line, maxsplit=1)[0].split(";"):
            if "=" not in statement:
                continue
            key: str
            value: str
            key, _, value = statement.partition("=")
            if key.strip():
                tags[key.strip().upper()] = value.strip()
    return tags


def parse_value(text: str, annotation: str) -> Value:
    """Typed value of an INCAR entry.

    Args:
        text: The value as written, e.g. ".TRUE.", "4*1.0 2*0".
        annotation: Python type of the tag (python_type), e.g. "bool | str".

    Returns:
        The value; lists expand VASP's "n*x" repetitions.

    Raises:
        IncarError: The text fits none of the types.
    """
    members: list[str] = [member.strip() for member in annotation.split("|")]
    tokens: list[str] = []
    token: str
    for token in text.split():
        repeat: re.Match[str] | None = _REPEAT.fullmatch(token)
        if repeat is not None:
            tokens.extend([repeat.group(2)] * int(repeat.group(1)))
        else:
            tokens.append(token)
    if len(tokens) > 1:
        # Several values: a list type first (a str would take them all).
        lists: list[str] = [m for m in members if m.startswith("list[")]
        members = lists + [m for m in members if m not in lists]
    member: str
    for member in members:
        if member.startswith("list["):
            element: str = member[5:-1]
            items: list[Any] = []
            for token in tokens:
                parsed: Any = _scalar(token, element)
                if parsed is None:
                    break
                items.append(parsed)
            else:
                if items:
                    return items
            continue
        if member == "Value":
            if len(tokens) > 1:
                return tokens
            kind: str
            for kind in ("bool", "int", "float", "str"):
                guess: Value | None = _scalar(text, kind)
                if guess is not None:
                    return guess
            continue
        scalar: Value | None = _scalar(text, member)
        if scalar is not None:
            return scalar
    raise IncarError(f"{text!r} is not a {annotation}")


def _scalar(text: str, kind: str) -> Value | None:
    """A scalar of a given Python type, or None when the text is not one.

    Args:
        text: The value text.
        kind: "bool", "int", "float" or "str".

    Returns:
        The value, or None.
    """
    upper: str = text.strip().upper()
    if kind == "bool":
        if upper in _LOGICAL_TRUE:
            return True
        if upper in _LOGICAL_FALSE:
            return False
        return None
    if kind == "int":
        return int(text) if _INTEGER.fullmatch(text.strip()) else None
    if kind == "float":
        clean: str = text.strip().replace("d", "e").replace("D", "e")
        return float(clean) if _REAL.fullmatch(text.strip()) else None
    if kind == "str":
        return text.strip() if text.strip() else None
    return None


def incar_from_text(
    text: str, table: Mapping[str, IncarTag] | None = None
) -> tuple[Incar, dict[str, str]]:
    """Incar of an INCAR file.

    Args:
        text: File text.
        table: Keyword table; None reads the shipped one.

    Returns:
        The settings, and the tags that are not wiki INCAR tags (as text).

    Raises:
        IncarError: A value that does not fit its tag's type.
    """
    tags: Mapping[str, IncarTag] = table if table is not None else read_table()
    upper: dict[str, IncarTag] = {name.upper(): tag for name, tag in tags.items()}
    values: dict[str, Any] = {}
    extra: dict[str, str] = {}
    name: str
    raw: str
    for name, raw in parse_incar_text(text).items():
        tag: IncarTag | None = upper.get(name)
        if tag is None:
            extra[name] = raw
            continue
        try:
            values[tag.python_name] = parse_value(raw, python_type(tag))
        except IncarError as error:
            raise IncarError(f"{name}: {error}") from error
    return Incar(**values), extra


def read_incar(
    path: Path, table: Mapping[str, IncarTag] | None = None
) -> tuple[Incar, dict[str, str]]:
    """Incar of an INCAR file on disk.

    Args:
        path: The INCAR file.
        table: Keyword table; None reads the shipped one.

    Returns:
        As incar_from_text.
    """
    result: tuple[Incar, dict[str, str]] = incar_from_text(
        path.read_text(encoding="utf-8"), table
    )
    return result
