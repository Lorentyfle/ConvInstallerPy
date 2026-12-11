"""Check an Incar against the keyword table and the wiki's notes.

docs/spec/vasp.qmd, "Checks". Errors: a value of the wrong type, a value
not allowed, a value outside its condition, a tag newer than the installed
VASP. Warnings: a tag that is not on the wiki, a "warning" note of a tag set.
Infos: the other notes. The checks only report; check="error" in the
callers stops before writing (raise_for).
"""

import difflib
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from convinstallerpy.vasp.incar import Incar
from convinstallerpy.vasp.incar_file import format_value, incar_values
from convinstallerpy.vasp.table import IncarTag, Value, python_type, read_table
from convinstallerpy.vasp.wiki import Note

LEVELS: tuple[str, ...] = ("error", "warning", "info")
"""Levels of an issue, most serious first."""

CHECK_MODES: tuple[str, ...] = ("warn", "error", "off")
"""Values of the check input: report, stop on an error, or do nothing."""

_NUMBER: str = r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?"
_BOUND: re.Pattern[str] = re.compile(rf"(>=|<=|>|<|≥|≤)\s*({_NUMBER})")
_RANGE: re.Pattern[str] = re.compile(
    rf"({_NUMBER})\s*(<=|<|≤)\s*x\s*(<=|<|≤)\s*({_NUMBER})"
)
_LOGICAL_TRUE: frozenset[str] = frozenset({".TRUE.", "T", "TRUE", ".T."})
_LOGICAL_FALSE: frozenset[str] = frozenset({".FALSE.", "F", "FALSE", ".F."})


class CheckError(ValueError):
    """The INCAR has errors and the check mode is "error"."""


@dataclass(frozen=True)
class Issue:
    """One finding of the check."""

    level: str
    """One of LEVELS."""

    tag: str
    value: str
    """The value as it would be written ("" for a tag not set)."""

    message: str
    url: str = ""
    """Wiki page saying so ("" for a tag not on the wiki)."""


def check_incar(
    incar: Incar,
    extra: Mapping[str, Value] | None = None,
    vasp_version: str | None = None,
    notes: Mapping[str, Sequence[Note]] | None = None,
    table: Mapping[str, IncarTag] | None = None,
) -> list[Issue]:
    """Check the tags set in an Incar.

    Args:
        incar: The settings.
        extra: Tags that are not wiki INCAR tags (written under Others).
        vasp_version: Version of the VASP that will run, e.g. "6.4.3"
            (from the install record); None skips the version check.
        notes: Notes of the wiki pages by tag name (from the cache); None
            skips them.
        table: Keyword table; None reads the shipped one.

    Returns:
        The issues, errors first, then warnings, then infos; in file order
        within a level.
    """
    tags: Mapping[str, IncarTag] = table if table is not None else read_table()
    issues: list[Issue] = []
    name: str
    value: Value
    for name, value in incar_values(incar).items():
        tag: IncarTag = tags[name]
        issues.extend(_check_value(tag, value))
        if vasp_version is not None and tag.since and _older(vasp_version, tag.since):
            issues.append(
                Issue(
                    "error",
                    name,
                    _text(value),
                    f"needs VASP {tag.since} or later; this VASP is {vasp_version}",
                    tag.url,
                )
            )
        if notes is not None:
            issues.extend(_note_issues(tag, value, notes.get(name, ())))
    known: list[str] = list(tags)
    for name, value in (extra or {}).items():
        close: list[str] = difflib.get_close_matches(
            name.upper(), known, n=3, cutoff=0.75
        )
        hint: str = f"; did you mean {', '.join(close)}?" if close else ""
        issues.append(
            Issue(
                "warning",
                name.upper(),
                _text(value),
                "not an INCAR tag of the VASP wiki (written as given)" + hint,
            )
        )
    ordered: list[Issue] = sorted(issues, key=lambda issue: LEVELS.index(issue.level))
    return ordered


def raise_for(issues: Sequence[Issue], mode: str) -> None:
    """Apply a check mode to the issues found.

    Args:
        issues: Result of check_incar.
        mode: One of CHECK_MODES: "error" raises on any error; "warn" and
            "off" never raise.

    Raises:
        CheckError: mode is "error" and there is an error.
        ValueError: Unknown mode.
    """
    if mode not in CHECK_MODES:
        raise ValueError(f"check = {mode!r}: expected one of {CHECK_MODES}")
    errors: list[Issue] = [issue for issue in issues if issue.level == "error"]
    if mode == "error" and errors:
        raise CheckError("INCAR check failed:\n" + format_issues(errors))


def format_issues(issues: Sequence[Issue], infos: bool = True) -> str:
    """Issues as lines of text.

    Args:
        issues: The issues.
        infos: Include the infos (notes = True of the callers).

    Returns:
        One line per issue: "[level] TAG = value: message (url)".
    """
    lines: list[str] = []
    issue: Issue
    for issue in issues:
        if issue.level == "info" and not infos:
            continue
        setting: str = f"{issue.tag} = {issue.value}" if issue.value else issue.tag
        link: str = f" ({issue.url})" if issue.url else ""
        lines.append(f"[{issue.level}] {setting}: {issue.message}{link}")
    return "\n".join(lines)


def _check_value(tag: IncarTag, value: Value) -> list[Issue]:
    """Type, allowed values and condition of one value.

    Args:
        tag: The tag.
        value: Its value.

    Returns:
        Error issues (none if the value is fine).
    """
    annotation: str = python_type(tag)
    if not _has_type(value, annotation):
        return [
            Issue(
                "error",
                tag.name,
                _text(value),
                f"expected {annotation}, got {type(value).__name__}",
                tag.url,
            )
        ]
    issues: list[Issue] = []
    named: bool = not isinstance(value, list) and _allowed(tag, value)
    if tag.allowed and not isinstance(value, list) and not named:
        names: str = ", ".join(" or ".join(names) for names in tag.allowed)
        typed: str = f" or a value of type {', '.join(tag.types)}" if tag.types else ""
        if not (tag.types and _fits_wiki_types(tag, value)):
            issues.append(
                Issue(
                    "error",
                    tag.name,
                    _text(value),
                    f"not an allowed value: {names}{typed}",
                    tag.url,
                )
            )
    if named:
        # The condition is on the typed form ("[integer]>0"), not on the
        # named values beside it (ISMEAR: 0, -1, -5, ... or an integer > 0).
        return issues
    violated: str | None = _violated_condition(tag.condition, value)
    if violated is not None:
        issues.append(Issue("error", tag.name, _text(value), violated, tag.url))
    return issues


def _has_type(value: Value, annotation: str) -> bool:
    """Whether a value fits a Python type of the table.

    Args:
        value: The value.
        annotation: e.g. "bool | str", "list[float]", "Value".

    Returns:
        True if it fits one member of the union.
    """
    member: str
    for member in (part.strip() for part in annotation.split("|")):
        if member == "Value":
            return True
        if member.startswith("list["):
            if isinstance(value, list) and value:
                element: str = member[5:-1]
                if all(_scalar_fits(item, element) for item in value):
                    return True
            continue
        if _scalar_fits(value, member):
            return True
    return False


def _scalar_fits(value: object, kind: str) -> bool:
    """Whether a scalar fits "bool", "int", "float" or "str".

    Args:
        value: The value.
        kind: The type name.

    Returns:
        True if it fits (an int fits float; a bool fits only bool).
    """
    if isinstance(value, bool):
        return kind == "bool"
    if kind == "int":
        return isinstance(value, int)
    if kind == "float":
        return isinstance(value, int | float)
    if kind == "str":
        return isinstance(value, str)
    return False


def _fits_wiki_types(tag: IncarTag, value: Value) -> bool:
    """Whether a value fits one of the tag's wiki types (not its names).

    Args:
        tag: The tag.
        value: A scalar value.

    Returns:
        True if a wiki type of the tag accepts it.
    """
    kinds: dict[str, str] = {
        "integer": "int",
        "positive integer": "int",
        "real": "float",
        "positive real": "float",
        "logical": "bool",
        "string": "str",
        "character": "str",
    }
    kind: str
    for kind in tag.types:
        if kind in kinds and _scalar_fits(value, kinds[kind]):
            return True
    return False


def _allowed(tag: IncarTag, value: Value) -> bool:
    """Whether a scalar is one of the tag's named values.

    Booleans match the logical names, numbers match equal numbers, strings
    match a name or synonym regardless of case.

    Args:
        tag: The tag.
        value: A scalar value.

    Returns:
        True if it is one of them.
    """
    names: list[str]
    for names in tag.allowed:
        name: str
        for name in names:
            upper: str = name.upper()
            if isinstance(value, bool):
                if (value and upper in _LOGICAL_TRUE) or (
                    not value and upper in _LOGICAL_FALSE
                ):
                    return True
                continue
            if isinstance(value, int | float):
                try:
                    if float(name) == float(value):
                        return True
                except ValueError:
                    pass
                continue
            if isinstance(value, str) and value.strip().upper() == upper:
                return True
    return False


def _violated_condition(condition: str, value: Value) -> str | None:
    """Message when a number breaks the wiki's condition on its tag.

    Args:
        condition: e.g. ">0", "0≤x≤1" ("" for none).
        value: The value (only numbers are checked).

    Returns:
        The message, or None if the condition holds, is absent, or is not
        in a form understood here.
    """
    if not condition or isinstance(value, bool) or not isinstance(value, int | float):
        return None
    number: float = float(value)
    bound: re.Match[str] | None = _BOUND.fullmatch(condition.strip())
    if bound is not None:
        if not _compare(number, bound.group(1), float(bound.group(2))):
            return f"must be {condition.strip()}"
        return None
    between: re.Match[str] | None = _RANGE.fullmatch(condition.strip())
    if between is not None:
        low_ok: bool = _compare(float(between.group(1)), between.group(2), number)
        high_ok: bool = _compare(number, between.group(3), float(between.group(4)))
        if not (low_ok and high_ok):
            return f"must satisfy {condition.strip()}"
    return None


def _compare(left: float, operator: str, right: float) -> bool:
    """left <operator> right.

    Args:
        left: Left number.
        operator: One of >, >=, <, <=, ≥, ≤.
        right: Right number.

    Returns:
        The comparison.
    """
    if operator in (">=", "≥"):
        return left >= right
    if operator in ("<=", "≤"):
        return left <= right
    if operator == ">":
        return left > right
    return left < right


def _note_issues(tag: IncarTag, value: Value, notes: Sequence[Note]) -> list[Issue]:
    """Issues from the wiki notes of a tag that is set.

    A "warning" note is a warning, unless it is about other values than the
    one set (then an info). The other levels are infos.

    Args:
        tag: The tag.
        value: Its value.
        notes: The notes of its page.

    Returns:
        The issues.
    """
    issues: list[Issue] = []
    written: str = _text(value).upper()
    note: Note
    for note in notes:
        named: list[str] = [item.upper() for item in note.values]
        about_this: bool = bool(named) and written in named
        about_other: bool = bool(named) and written not in named
        level: str = (
            "warning" if note.level == "warning" and not about_other else "info"
        )
        prefix: str = "about your value: " if about_this else ""
        issues.append(
            Issue(
                level,
                tag.name,
                _text(value),
                f"{prefix}{note.level}: {note.text}",
                tag.url,
            )
        )
    return issues


def _older(version: str, since: str) -> bool:
    """Whether version is older than since.

    Args:
        version: e.g. "6.4.3".
        since: e.g. "6.5" (missing parts count as 0).

    Returns:
        True if version < since.
    """
    left: list[int] = [int(part) for part in re.findall(r"\d+", version)]
    right: list[int] = [int(part) for part in re.findall(r"\d+", since)]
    length: int = max(len(left), len(right))
    left += [0] * (length - len(left))
    right += [0] * (length - len(right))
    return left < right


def _text(value: Value) -> str:
    """A value as it is written in the INCAR (for messages).

    Args:
        value: The value.

    Returns:
        Its text, or repr() if it cannot be written.
    """
    try:
        return format_value(value)
    except ValueError:
        return repr(value)
