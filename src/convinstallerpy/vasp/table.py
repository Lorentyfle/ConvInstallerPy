"""The INCAR keyword table: one entry per tag of the VASP wiki.

docs/spec/vasp.qmd, "Keyword library". The table (data/incar_tags.toml)
holds facts read from the wiki (types, named values, default, first
version, categories, link, revision) and fields written by hand when a tag
is reviewed (block, summary, batch). The wiki's prose is never stored.

The typed Incar class (incar.py) is generated from the table by
incar_module_text(); a test checks that the two agree.
"""

import json
import keyword
import re
import textwrap
import tomllib
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from importlib.resources import files
from pathlib import Path
from typing import Any

from convinstallerpy.vasp.blocks import BLOCK_NAMES, block_from_categories
from convinstallerpy.vasp.wiki import (
    TagDefinition,
    WikiPage,
    def_default,
    def_values,
    parse_tagdef,
    since_version,
    tag_name,
)

WIKI_PAGE: str = "https://vasp.at/wiki/index.php/"
"""Address of a wiki page, followed by its title with underscores."""

Value = bool | int | float | str | list[bool] | list[int] | list[float] | list[str]
"""Any INCAR value (type of a tag whose type the wiki does not give)."""

_INTEGER: re.Pattern[str] = re.compile(r"[+-]?\d+")
_REAL: re.Pattern[str] = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eEdD][+-]?\d+)?")
_LOGICAL: frozenset[str] = frozenset(
    {".TRUE.", ".FALSE.", "T", "F", "TRUE", "FALSE", ".T.", ".F."}
)
_KINDS: dict[str, str] = {
    "integer": "int",
    "positive integer": "int",
    "real": "float",
    "positive real": "float",
    "logical": "bool",
    "string": "str",
    "character": "str",
    "integer array": "list[int]",
    "array of three integers": "list[int]",
    "real array": "list[float]",
    "3x3 real": "list[float]",
    "real real real": "list[float]",
    "logical array": "list[bool]",
    "string array": "list[str]",
}
"""Python type of each type name the wiki uses."""

_TYPE_ORDER: tuple[str, ...] = (
    "bool",
    "int",
    "float",
    "str",
    "list[bool]",
    "list[int]",
    "list[float]",
    "list[str]",
)
"""Order of the members of a union (bool before int: bool is an int)."""


class TableError(ValueError):
    """The table does not follow its format."""


@dataclass
class IncarTag:
    """One INCAR tag: facts from the wiki, and the review."""

    name: str
    """Tag name as on the wiki, spaces as "_" (e.g. "LANGEVIN_GAMMA")."""

    types: list[str] = field(default_factory=list)
    """Wiki type names: "integer", "real", "logical", "real array", ..."""

    condition: str = ""
    """Condition on a numeric value, e.g. ">0" (rarely given)."""

    allowed: list[list[str]] = field(default_factory=list)
    """Named values; each a list of synonyms (["Normal", "N"])."""

    default: str = ""
    """Default, as plain text (may be a sentence)."""

    since: str = ""
    """First VASP version that has the tag, "" when the wiki states none."""

    wiki_categories: list[str] = field(default_factory=list)
    url: str = ""
    revision: int = 0
    """Wiki revision id of the page these facts were read from."""

    block: str = ""
    """Block written by hand ("" until reviewed: from the wiki categories)."""

    summary: str = ""
    """One line written by us (never copied from the wiki)."""

    batch: int = 0
    """Review batch (0: not reviewed yet)."""

    @property
    def effective_block(self) -> str:
        """Block the tag is written in.

        Returns:
            The block written by hand, else the one of its wiki categories.
        """
        block: str = self.block or block_from_categories(self.wiki_categories)
        return block

    @property
    def python_name(self) -> str:
        """Name of the tag's field in Incar.

        Returns:
            The lowercase name, any other character than a letter, digit or
            "_" replaced by "_"; "_" appended to a Python keyword.
        """
        return python_name(self.name)


def python_name(name: str) -> str:
    """Field name of a tag in Incar.

    Args:
        name: Tag name, e.g. "PLUGINS/ML_MODE".

    Returns:
        A Python name, e.g. "plugins_ml_mode".
    """
    result: str = re.sub(r"[^0-9a-z_]", "_", name.lower())
    if result[0].isdigit():
        result = "tag_" + result
    if keyword.iskeyword(result):
        result += "_"
    return result


def python_type(tag: IncarTag) -> str:
    """Python type of a tag's value, from its wiki types and named values.

    Args:
        tag: The tag.

    Returns:
        A type expression, e.g. "bool | str", or "Value" when the wiki gives
        nothing usable.
    """
    found: set[str] = set()
    kind: str
    for kind in tag.types:
        found.add(_KINDS.get(kind, "Value"))
    names: list[str]
    for names in tag.allowed:
        found.add(_value_type(names[0]))
    if "float" in found:
        found.discard("int")
    if not found or "Value" in found:
        return "Value"
    ordered: list[str] = [name for name in _TYPE_ORDER if name in found]
    return " | ".join(ordered)


def _value_type(value: str) -> str:
    """Python type of a named value of the wiki.

    Args:
        value: e.g. "2", ".TRUE.", "Normal".

    Returns:
        "int", "float", "bool" or "str".
    """
    if value.upper() in _LOGICAL:
        return "bool"
    if _INTEGER.fullmatch(value):
        return "int"
    if _REAL.fullmatch(value):
        return "float"
    return "str"


def tag_from_page(
    title: str,
    revision: int,
    categories: Iterable[str],
    wikitext: str,
    previous: IncarTag | None = None,
) -> IncarTag:
    """Table entry of a wiki page, keeping the review of a previous entry.

    Args:
        title: Page title.
        revision: Page revision id.
        categories: Page categories.
        wikitext: Page source.
        previous: Entry of the same tag in the current table, if any: its
            block, summary and batch are kept.

    Returns:
        The entry.
    """
    name: str = tag_name(title)
    definition: TagDefinition | None = parse_tagdef(wikitext)
    tag: IncarTag = IncarTag(
        name=name,
        wiki_categories=sorted(set(categories) - {"INCAR tag"}),
        url=WIKI_PAGE + name,
        revision=revision,
        since=since_version(wikitext) or "",
    )
    if definition is not None:
        tag.types = [item.kind for item in definition.types]
        tag.condition = next(
            (item.condition for item in definition.types if item.condition), ""
        )
        tag.allowed = [list(names) for names in definition.allowed]
        tag.default = definition.default
    else:
        tag.default = def_default(wikitext)
        tag.types = _kinds_of_values(def_values(wikitext))
    if "\\" in tag.default and "{" in tag.default:
        tag.default = "a formula: see the wiki page"
    if previous is not None:
        tag.block = previous.block
        tag.summary = previous.summary
        tag.batch = previous.batch
    return tag


def table_from_pages(
    pages: Mapping[str, WikiPage], reviews: Mapping[str, IncarTag]
) -> dict[str, IncarTag]:
    """Table of downloaded pages, keeping the review of an existing table.

    Args:
        pages: Tag pages by title.
        reviews: Existing table (block, summary and batch are kept).

    Returns:
        Tags by name: those of reviews first, in their order, then the new
        ones alphabetically.
    """
    built: dict[str, IncarTag] = {}
    page: WikiPage
    for page in pages.values():
        name: str = tag_name(page.title)
        built[name] = tag_from_page(
            page.title, page.revision, page.categories, page.wikitext, reviews.get(name)
        )
    ordered_tags: dict[str, IncarTag] = {
        name: built[name] for name in reviews if name in built
    }
    for name in sorted(built):
        ordered_tags.setdefault(name, built[name])
    return ordered_tags


def _kinds_of_values(values: Iterable[str]) -> list[str]:
    """Wiki type of example values, for a page that gives no type.

    Args:
        values: Values, e.g. the defaults of a {{DEF}} template.

    Returns:
        ["integer"], ["real"] or ["logical"] when every value is of that
        type (integers count as reals among reals), else [].
    """
    found: set[str] = set()
    value: str
    for value in values:
        found.add(_value_type(value))
    if found == {"int"}:
        return ["integer"]
    if found and found <= {"int", "float"}:
        return ["real"]
    if found == {"bool"}:
        return ["logical"]
    return []


def ordered(tags: Mapping[str, IncarTag]) -> list[IncarTag]:
    """Tags in the order of the INCAR.

    Blocks in file order; within a block, reviewed tags in table order, then
    the others alphabetically.

    Args:
        tags: Tags by name, in table order.

    Returns:
        The tags.
    """
    position: dict[str, int] = {name: index for index, name in enumerate(tags)}
    rank: dict[str, int] = {name: index for index, name in enumerate(BLOCK_NAMES)}

    def key(tag: IncarTag) -> tuple[int, int, int, str]:
        """Sort key: block, reviewed first, table position, name.

        Args:
            tag: A tag.

        Returns:
            The key.
        """
        reviewed: bool = tag.batch > 0
        return (
            rank[tag.effective_block],
            0 if reviewed else 1,
            position[tag.name] if reviewed else 0,
            tag.name,
        )

    result: list[IncarTag] = sorted(tags.values(), key=key)
    return result


def default_table_path() -> Path:
    """Path of the table shipped with the package.

    Returns:
        data/incar_tags.toml of convinstallerpy.vasp.
    """
    path: Path = Path(
        str(files("convinstallerpy.vasp").joinpath("data", "incar_tags.toml"))
    )
    return path


def read_table(path: Path | None = None) -> dict[str, IncarTag]:
    """Read and check the table.

    Args:
        path: TOML file; None reads the one shipped with the package.

    Returns:
        Tags by name, in file order.

    Raises:
        TableError: Unknown field, wrong type, or unknown block.
    """
    source: Path = path or default_table_path()
    data: dict[str, Any] = tomllib.loads(source.read_text(encoding="utf-8"))
    tags: dict[str, IncarTag] = {}
    allowed_fields: set[str] = set(IncarTag.__dataclass_fields__) - {"name"}
    name: str
    entry: Any
    for name, entry in data.get("tags", {}).items():
        unknown: set[str] = set(entry) - allowed_fields
        if unknown:
            raise TableError(f"{source}: tag {name}: unknown fields {sorted(unknown)}")
        try:
            tag: IncarTag = IncarTag(name=name, **entry)
        except TypeError as error:
            raise TableError(f"{source}: tag {name}: {error}") from error
        if tag.block and tag.block not in BLOCK_NAMES:
            raise TableError(f"{source}: tag {name}: unknown block {tag.block!r}")
        tags[name] = tag
    return tags


def write_table(tags: Mapping[str, IncarTag], path: Path) -> None:
    """Write the table, tags in the order of the INCAR.

    Args:
        tags: Tags by name.
        path: TOML file (overwritten).
    """
    blocks: list[str] = []
    tag: IncarTag
    for tag in ordered(tags):
        lines: list[str] = [f"[tags.{_toml_key(tag.name)}]"]
        key: str
        for key in IncarTag.__dataclass_fields__:
            value: Any = getattr(tag, key)
            if key != "name" and value not in ("", 0, []):
                lines.append(f"{key} = {_toml_value(value)}")
        blocks.append("\n".join(lines))
    header: str = (
        "# INCAR tags of the VASP wiki (docs/spec/vasp.qmd, Keyword library).\n"
        "# Facts from the wiki: types, condition, allowed, default, since,\n"
        "# wiki_categories, url, revision. By hand: block, summary, batch.\n"
        "# After a change: CONVINSTALLER_UPDATE_SNAPSHOTS=1 pixi run test\n"
        "# regenerates src/convinstallerpy/vasp/incar.py.\n\n"
    )
    path.write_text(header + "\n\n".join(blocks) + "\n", encoding="utf-8")


def _toml_key(name: str) -> str:
    """TOML key of a tag name, quoted when it is not a bare key.

    Args:
        name: Tag name, e.g. "PLUGINS/ML_MODE".

    Returns:
        The key, e.g. '"PLUGINS/ML_MODE"'.
    """
    if re.fullmatch(r"[A-Za-z0-9_-]+", name):
        return name
    return json.dumps(name)


def _toml_value(value: Any) -> str:
    """TOML text of a table value, lists on one line.

    JSON strings are valid TOML basic strings, so strings are written by
    json.dumps (a test reads the written table back).

    Args:
        value: A string, an integer, or a (nested) list of strings.

    Returns:
        The TOML text.
    """
    if isinstance(value, list):
        items: list[str] = []
        item: Any
        for item in value:
            items.append(_toml_value(item))
        return "[" + ", ".join(items) + "]"
    if isinstance(value, bool) or not isinstance(value, int | str):
        raise TableError(f"unexpected value in the table: {value!r}")
    if isinstance(value, int):
        return str(value)
    return json.dumps(value, ensure_ascii=False)


def incar_module_text(tags: Mapping[str, IncarTag]) -> str:
    """Source of incar.py: the Incar class, one typed field per tag.

    Args:
        tags: Tags by name.

    Returns:
        Python source, formatted as ruff formats it.
    """
    lines: list[str] = [
        '"""Typed INCAR tags: the Incar class.',
        "",
        "GENERATED from data/incar_tags.toml by table.incar_module_text(): do not",
        "edit. Each field is one INCAR tag; None (the default) means not written,",
        "so VASP's own default applies. Hovering a field shows its documentation.",
        '"""',
        "",
        "from dataclasses import dataclass",
        "",
        "from convinstallerpy.vasp.table import Value",
        "",
        "",
        "@dataclass(kw_only=True)",
        "class Incar:",
        '    """INCAR tags of a VASP calculation (fields in the order of the file)."""',
        "",
    ]
    tag: IncarTag
    first: bool = True
    for tag in ordered(tags):
        if not first:
            lines.append("")
        first = False
        annotation: str = python_type(tag)
        lines.append(f"    {tag.python_name}: {annotation} | None = None")
        lines.extend(field_docstring(tag))
    names: list[str] = [
        f'    "{tag.python_name}": "{tag.name}",' for tag in ordered(tags)
    ]
    lines += [
        "",
        "",
        "TAG_NAMES: dict[str, str] = {",
        *names,
        "}",
        '"""INCAR name of each field of Incar."""',
    ]
    return "\n".join(lines) + "\n"


def field_docstring(tag: IncarTag, extra: Sequence[str] = ()) -> list[str]:
    """Docstring lines of a tag's field.

    Args:
        tag: The tag.
        extra: Lines added after the summary (the local stub adds the wiki's
            description and notes), each its own paragraph.

    Returns:
        Indented lines, quotes included.
    """
    facts: list[str] = []
    if tag.types:
        condition: str = f" ({tag.condition})" if tag.condition else ""
        facts.append("Type: " + ", ".join(tag.types) + condition)
    if tag.allowed:
        facts.append(
            "Values: " + ", ".join(" or ".join(names) for names in tag.allowed)
        )
    if tag.default:
        facts.append(f"Default: {tag.default}")
    if tag.since:
        facts.append(f"Since VASP {tag.since}")
    paragraphs: list[list[str]] = [
        [tag.summary or "Not reviewed yet: see the wiki page."],
        *([line] for line in extra),
        facts or ["Type: not given by the wiki"],
        [f"Block: {tag.effective_block}", f"{tag.url} (revision {tag.revision})"],
    ]
    lines: list[str] = []
    paragraph: list[str]
    for paragraph in paragraphs:
        if lines:
            lines.append("")
        line: str
        for line in paragraph:
            safe: str = line.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
            lines.extend(
                textwrap.wrap(
                    safe, width=80, break_long_words=False, break_on_hyphens=False
                )
            )
    lines[0] = '"""' + lines[0]
    if len(lines) == 1:
        lines[0] += '"""'
    else:
        lines.append('"""')
    indented: list[str] = ["    " + line if line else "" for line in lines]
    return indented
