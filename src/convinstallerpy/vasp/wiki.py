"""Read INCAR tag pages of the VASP wiki: definition, notes, versions.

The pages are MediaWiki source text (from the wiki's API). A tag page holds a
{{TAGDEF|NAME|values|default}} template, notes {{NB|level|text}}, and
sometimes the first VASP version that has the tag. Parsing is ported from
ml_dft_gw's vasp_online.py (docs/spec/vasp.qmd).
"""

import html
import re
from dataclasses import dataclass

NOTE_LEVELS: tuple[str, ...] = ("warning", "important", "mind", "tip")
"""Levels of the wiki's {{NB|level|text}} notes, most serious first."""

_VERSION: re.Pattern[str] = re.compile(
    r"(?:available|supported)\s+(?:since|as of|from)\s+VASP[. ]?(\d+\.\d+(?:\.\d+)?)",
    re.IGNORECASE,
)
"""A version phrase: "available since VASP.6.4.0", "supported as of VASP
6.3", "available from VASP 6.5.0 onwards"."""

_CONDITION: re.Pattern[str] = re.compile(
    r"(?:[<>]=?|[≤≥])\s*[+-]?[\d.]+|[+-]?[\d.]+\s*[<≤]=?x[<≤]=?\s*[+-]?[\d.]+|"
)
"""A numeric condition on a typed value: ">0", "≥ 0", "0≤x≤1", or none."""

_TAG_NOTE: re.Pattern[str] = re.compile(
    r"(?:This (?:tag|feature)|Only (?:available|supported)|(?:available|supported))"
    r"[^:]*\.\s*$",
    re.IGNORECASE,
)
"""A note about the tag itself ("This tag is only available as of
VASP.6.4.0."). Notes about one value ("This option ...") or heading a list
("available as of VASP.6.4:") do not match."""


@dataclass(frozen=True)
class WikiPage:
    """A tag page as downloaded from the wiki's API."""

    title: str
    revision: int
    """Revision id of the page (only ever increases on the wiki)."""

    timestamp: str
    """Date of that revision (ISO 8601)."""

    categories: tuple[str, ...]
    wikitext: str
    """Source text of the page."""


@dataclass(frozen=True)
class TagType:
    """A type accepted by a tag, as the wiki writes it."""

    kind: str
    """"integer", "real", "logical", "string", "real array", ..."""

    condition: str = ""
    """Condition on the value, e.g. ">0" (rarely given)."""


@dataclass(frozen=True)
class TagDefinition:
    """What a {{TAGDEF}} template says about a tag."""

    types: tuple[TagType, ...]
    allowed: tuple[tuple[str, ...], ...]
    """Named values; each is a tuple of synonyms ("Normal", "N")."""

    default: str
    """Default value, as plain text (may be a sentence)."""


@dataclass(frozen=True)
class Note:
    """A note box of a tag page."""

    level: str
    """One of NOTE_LEVELS."""

    text: str
    """Plain text of the note."""

    values: tuple[str, ...] = ()
    """Values of the page's tag that the note names ({{TAG|ML_MODE|select}})."""


def tag_name(title: str) -> str:
    """INCAR tag name of a wiki page title.

    Args:
        title: Page title, e.g. "LANGEVIN GAMMA".

    Returns:
        The name with underscores, e.g. "LANGEVIN_GAMMA".
    """
    name: str = title.strip().replace(" ", "_")
    return name


def find_templates(wikitext: str, name: str) -> list[str]:
    """Insides of every {{name|...}} template, nested templates included.

    Args:
        wikitext: Page source.
        name: Template name, e.g. "NB".

    Returns:
        The text between "{{name|" and the matching "}}", in page order.
    """
    found: list[str] = []
    opening: str = "{{" + name + "|"
    start: int = wikitext.find(opening)
    while start >= 0:
        depth: int = 0
        index: int = start
        end: int = -1
        while index < len(wikitext):
            if wikitext.startswith("{{", index):
                depth += 1
                index += 2
                continue
            if wikitext.startswith("}}", index):
                depth -= 1
                index += 2
                if depth == 0:
                    end = index
                    break
                continue
            index += 1
        if end < 0:
            break
        found.append(wikitext[start + len(opening) : end - 2])
        start = wikitext.find(opening, end)
    return found


def split_template_arguments(inside: str) -> list[str]:
    """Top-level "|"-separated arguments of a template's inside.

    {{!}} is a literal "|" (kept as "¦"), {{=}} a literal "=".

    Args:
        inside: Text between "{{name|" and "}}".

    Returns:
        The arguments, stripped.
    """
    text: str = inside.replace("{{!}}", "¦").replace("{{=}}", "=")
    arguments: list[str] = []
    depth: int = 0
    current: str = ""
    index: int = 0
    while index < len(text):
        pair: str = text[index : index + 2]
        if pair in ("{{", "[["):
            depth += 1
            current += pair
            index += 2
            continue
        if pair in ("}}", "]]"):
            depth -= 1
            current += pair
            index += 2
            continue
        if text[index] == "|" and depth == 0:
            arguments.append(current.strip())
            current = ""
        else:
            current += text[index]
        index += 1
    arguments.append(current.strip())
    return arguments


def plain(text: str) -> str:
    """Plain text of wiki source.

    {{TAG|X}} gives X, {{TAG|X|v}} gives "X = v", [[a|b]] gives b; other
    templates, HTML tags and bold/italic marks are removed.

    Args:
        text: Wiki source.

    Returns:
        One line of plain text.
    """
    result: str = re.sub(r"\{\{(?:TAG|TAGBL)\|([^}|]*)\|([^}|]*)\}\}", r"\1 = \2", text)
    result = re.sub(r"\{\{(?:TAG|FILE|TAGBL)\|([^}|]*)[^}]*\}\}", r"\1", result)
    result = re.sub(r"\{\{VASP\}\}", "VASP", result)
    result = re.sub(r"\{\{[^{}]*\}\}", "", result)
    result = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", result)
    result = re.sub(r"\[https?://\S+ ([^\]]*)\]", r"\1", result)
    result = re.sub(r"<[^>]+>", "", result)
    result = html.unescape(result).replace("'''", "").replace("''", "")
    result = re.sub(r"\s+", " ", result).strip()
    return result


def parse_tagdef(wikitext: str) -> TagDefinition | None:
    """Types, named values and default from a page's {{TAGDEF}} template.

    Args:
        wikitext: Page source.

    Returns:
        The definition, or None if the page has no TAGDEF.
    """
    insides: list[str] = find_templates(wikitext, "TAGDEF")
    if not insides:
        return None
    arguments: list[str] = split_template_arguments(insides[0])
    values: str = arguments[1] if len(arguments) > 1 else ""
    default: str = plain(arguments[2]) if len(arguments) > 2 else ""
    if not default:
        default = def_default(wikitext)
    types: list[TagType] = []
    allowed: list[tuple[str, ...]] = []
    token: str
    for token in values.split("¦"):
        token = token.strip()
        if not token:
            continue
        token = html.unescape(token)
        if token.count("[") > 1:
            types.extend(_several_types(token))
            continue
        match: re.Match[str] | None = re.fullmatch(
            r"([^\[]*)\[\s*([^\]]+?)\s*\](.*)", token
        )
        if match is not None:
            before: str = match.group(1).strip()
            after: str = match.group(3).strip()
            condition: str = f"{before}x{after}" if before else after
            if not _CONDITION.fullmatch(condition):
                condition = ""  # prose after the type, not a condition
            types.append(
                TagType(re.sub(r"\d+$", "", match.group(2).lower()), condition)
            )
            continue
        names: list[str] = [token.split("(")[0].strip()]
        names += re.findall(r"\(or ([^)]+)\)", token)
        kept: tuple[str, ...] = tuple(plain(name) for name in names if name.strip())
        if kept:
            allowed.append(kept)
    definition: TagDefinition = TagDefinition(
        types=tuple(types), allowed=tuple(allowed), default=default
    )
    return definition


def _several_types(token: str) -> list[TagType]:
    """Types of a TAGDEF value written with several bracketed types.

    "[integer][integer][integer]" is a list of integers; "[real] ( [real]
    [real] )" is one real or a list (the parenthesised part is optional);
    "[string] or [integer]" is either type.

    Args:
        token: One "¦"-separated part of the TAGDEF values.

    Returns:
        The types.
    """
    kinds: list[str] = [
        re.sub(r"\d+$", "", kind.strip().lower())
        for kind in re.findall(r"\[([^\]]+)\]", token)
    ]
    if " or " in token and len(set(kinds)) > 1:
        return [TagType(kind) for kind in dict.fromkeys(kinds)]
    kind: str = kinds[0]
    if len(set(kinds)) > 1 or kind.endswith("array"):
        return [TagType(kind) for kind in dict.fromkeys(kinds)]
    if "(" in token:
        return [TagType(kind), TagType(f"{kind} array")]
    return [TagType(f"{kind} array")]


def def_default(wikitext: str) -> str:
    """Default from a page's {{DEF|TAG|value|condition|value|condition...}}.

    Args:
        wikitext: Page source.

    Returns:
        "value condition; value condition", or "" without DEF.
    """
    parts: list[str] = []
    value: str
    condition: str
    for value, condition in _def_pairs(wikitext):
        parts.append(f"{value} {condition}" if condition else value)
    return "; ".join(parts)


def def_values(wikitext: str) -> list[str]:
    """Values of a page's {{DEF}} template, without their conditions.

    Args:
        wikitext: Page source.

    Returns:
        The values ([] without DEF).
    """
    values: list[str] = []
    value: str
    for value, _ in _def_pairs(wikitext):
        values.append(value)
    return values


def _def_pairs(wikitext: str) -> list[tuple[str, str]]:
    """(value, condition) pairs of the first {{DEF}} template of a page.

    Args:
        wikitext: Page source.

    Returns:
        The pairs as plain text, without empty values.
    """
    definitions: list[str] = find_templates(wikitext, "DEF")
    if not definitions:
        return []
    arguments: list[str] = split_template_arguments(definitions[0])[1:]
    pairs: list[tuple[str, str]] = []
    index: int
    for index in range(0, len(arguments), 2):
        value: str = plain(arguments[index])
        condition: str = (
            plain(arguments[index + 1]) if index + 1 < len(arguments) else ""
        )
        if value:
            pairs.append((value, condition))
    return pairs


def parse_notes(wikitext: str, tag: str) -> list[Note]:
    """Note boxes of a tag page.

    Args:
        wikitext: Page source.
        tag: The page's tag, to find the values a note names.

    Returns:
        The notes whose level is one of NOTE_LEVELS, in page order.
    """
    notes: list[Note] = []
    inside: str
    for inside in find_templates(wikitext, "NB"):
        level: str
        _: str
        body: str
        level, _, body = inside.partition("|")
        level = level.strip().lower()
        if level not in NOTE_LEVELS:
            continue
        pattern: str = (
            r"\{\{TAG\|" + re.escape(tag).replace("_", "[_ ]") + r"\|([^}|]+)\}\}"
        )
        values: tuple[str, ...] = tuple(
            dict.fromkeys(value.strip() for value in re.findall(pattern, body))
        )
        notes.append(Note(level=level, text=plain(body), values=values))
    return notes


def description(wikitext: str) -> str:
    """The "Description:" line of a tag page, as plain text.

    Args:
        wikitext: Page source.

    Returns:
        The description, or "" if the page has none.
    """
    match: re.Match[str] | None = re.search(r"Description:([^\n]*)", wikitext)
    if match is None:
        return ""
    return plain(match.group(1))


def since_version(wikitext: str) -> str | None:
    """First VASP version that has the tag, when the page states it.

    Pages give versions for single values too ("ISIF = 8 is only available
    as of VASP.6.4.1"), in lists and tables. Only two places speak of the tag
    itself: the description line, and a note about the tag (_TAG_NOTE). The
    lowest version found there is the tag's.

    Args:
        wikitext: Page source.

    Returns:
        The version, e.g. "6.4.0", or None if the page states none there.
    """
    places: list[str] = []
    description: re.Match[str] | None = re.search(r"Description:([^\n]*)", wikitext)
    if description is not None:
        places.append(description.group(1))
    inside: str
    for inside in find_templates(wikitext, "NB"):
        body: str = plain(inside.partition("|")[2])
        if _TAG_NOTE.match(body):
            places.append(body)
    versions: list[str] = []
    place: str
    for place in places:
        versions.extend(_VERSION.findall(place))
    if not versions:
        return None
    lowest: str = min(versions, key=_version_key)
    return lowest


def _version_key(version: str) -> tuple[int, ...]:
    """Sort key of a version.

    Args:
        version: Dotted version, e.g. "6.4.0".

    Returns:
        Its numbers, e.g. (6, 4, 0).
    """
    key: tuple[int, ...] = tuple(int(part) for part in version.split("."))
    return key


def version_older(version: str, since: str) -> bool:
    """Whether a VASP version is older than another.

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
