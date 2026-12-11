"""Parsing of VASP wiki pages: templates, definitions, notes, versions.

The snippets follow the wiki's source format; their wording is ours (no wiki
text is stored in the repository).
"""

from convinstallerpy.vasp.table import IncarTag, tag_from_page
from convinstallerpy.vasp.wiki import (
    Note,
    TagDefinition,
    TagType,
    def_default,
    find_templates,
    parse_notes,
    parse_tagdef,
    plain,
    since_version,
    split_template_arguments,
    tag_name,
)


def test_templates_and_arguments() -> None:
    text: str = "a {{NB|tip|x {{TAG|ENCUT}} y}} b {{NB|mind|z}}"
    assert find_templates(text, "NB") == ["tip|x {{TAG|ENCUT}} y", "mind|z"]
    assert find_templates(text, "DEF") == []
    assert split_template_arguments("A|b {{!}} c|[[x|y]]|d {{=}} 1") == [
        "A",
        "b ¦ c",
        "[[x|y]]",
        "d = 1",
    ]
    assert tag_name("LANGEVIN GAMMA") == "LANGEVIN_GAMMA"


def test_plain() -> None:
    assert (
        plain("Set {{TAG|ISMEAR|0}} with {{TAG|SIGMA}}.")
        == "Set ISMEAR = 0 with SIGMA."
    )
    assert (
        plain("in &Aring;<sup>-1</sup>, see [[Page|this page]]")
        == "in Å-1, see this page"
    )
    assert plain("'''bold''' {{cite|x}} text") == "bold text"


def test_tagdef_named_values() -> None:
    text: str = "{{TAGDEF|ALGO|Normal (or N) {{!}} Fast (or F) {{!}} All|Normal}}"
    assert parse_tagdef(text) == TagDefinition(
        types=(),
        allowed=(("Normal", "N"), ("Fast", "F"), ("All",)),
        default="Normal",
    )


def test_tagdef_types_and_conditions() -> None:
    integer: TagDefinition | None = parse_tagdef("{{TAGDEF|NCORE|[integer]|1}}")
    assert integer is not None
    assert integer.types == (TagType("integer"),)
    assert integer.default == "1"
    bounded: TagDefinition | None = parse_tagdef(
        "{{TAGDEF|ANDERSEN_PROB|0&le;[real]&le;1|0}}"
    )
    assert bounded is not None
    assert bounded.types == (TagType("real", "0≤x≤1"),)
    positive: TagDefinition | None = parse_tagdef("{{TAGDEF|X|[integer]>0}}")
    assert positive is not None
    assert positive.types == (TagType("integer", ">0"),)
    assert parse_tagdef("no template here") is None


def test_default_from_def() -> None:
    text: str = (
        "{{TAGDEF|LTAU|.True. {{!}} .False.}}\n"
        "{{DEF|LTAU|.False.| |.True.|if the functional needs it}}"
    )
    definition: TagDefinition | None = parse_tagdef(text)
    assert definition is not None
    assert definition.default == ".False.; .True. if the functional needs it"
    only_def: str = (
        "{{DEF|ML_CTIFOR|0.002|if {{TAG|ML_CALGO}} {{=}} 0"
        "|0.02|if {{TAG|ML_CALGO}} {{=}} 1}}"
    )
    assert def_default(only_def) == "0.002 if ML_CALGO = 0; 0.02 if ML_CALGO = 1"
    tag: IncarTag = tag_from_page("ML CTIFOR", 7, ["INCAR tag"], only_def)
    assert tag.types == ["real"]
    assert tag.wiki_categories == []


def test_notes() -> None:
    text: str = (
        "{{NB|warning|With {{TAG|ML_MODE|select}} no prediction is made.}}"
        "{{NB|tip|Use {{TAG|ML_MODE|refit}} or {{TAG|ML_MODE|refit}} later.}}"
        "{{NB|other|ignored level}}"
    )
    assert parse_notes(text, "ML_MODE") == [
        Note("warning", "With ML_MODE = select no prediction is made.", ("select",)),
        Note("tip", "Use ML_MODE = refit or ML_MODE = refit later.", ("refit",)),
    ]


def test_version_of_the_tag_only() -> None:
    # The description line, or a one-sentence note about the tag.
    assert (
        since_version("Description: X does Y (available as of VASP.5.3.2).") == "5.3.2"
    )
    assert (
        since_version("{{NB|mind|This tag is only available as of VASP.6.4.0.}}")
        == "6.4.0"
    )
    assert since_version("{{NB|mind|Only available as of VASP 6.5.0.}}") == "6.5.0"
    # Versions of single values, or headings of lists, are not the tag's.
    assert since_version("* {{TAG|ISIF|8}} is only available as of VASP.6.4.1.") is None
    assert (
        since_version("{{NB|mind|This option is available as of VASP 6.4.3.}}") is None
    )
    assert since_version("{{NB|important|available as of VASP.6.4:}}") is None
    assert (
        since_version("| PBE_X || Exchange only. Available since VASP.6.4.3.") is None
    )
    # Several statements about the tag: the lowest version.
    both: str = (
        "Description: A tag (available as of VASP.6.4.0)."
        "\n{{NB|mind|This tag is only available as of VASP.6.3.2.}}"
    )
    assert since_version(both) == "6.3.2"


def test_refresh_keeps_the_review() -> None:
    text: str = "{{TAGDEF|ENCUT|[real]|largest ENMAX}}"
    reviewed: IncarTag = IncarTag(
        name="ENCUT", block="Essential", summary="Cutoff.", batch=1, revision=1
    )
    tag: IncarTag = tag_from_page(
        "ENCUT", 2, ["INCAR tag", "Projector-augmented-wave method"], text, reviewed
    )
    assert (tag.block, tag.summary, tag.batch, tag.revision) == (
        "Essential",
        "Cutoff.",
        1,
        2,
    )
    assert tag.types == ["real"]
    assert tag.url == "https://vasp.at/wiki/index.php/ENCUT"


def test_tagdef_several_types() -> None:
    three: TagDefinition | None = parse_tagdef(
        "{{TAGDEF|RANDOM_SEED|[integer][integer][integer]|from the clock}}"
    )
    assert three is not None
    assert three.types == (TagType("integer array"),)
    optional: TagDefinition | None = parse_tagdef(
        "{{TAGDEF|BEXT|[real] ( [real] [real] )}}"
    )
    assert optional is not None
    assert optional.types == (TagType("real"), TagType("real array"))
    either: TagDefinition | None = parse_tagdef(
        "{{TAGDEF|LIBXC1|[string] or [integer]}}"
    )
    assert either is not None
    assert either.types == (TagType("string"), TagType("integer"))
    numbered: TagDefinition | None = parse_tagdef(
        "{{TAGDEF|EINT| [real1] [real2] {{!}} [real1]}}"
    )
    assert numbered is not None
    assert numbered.types == (TagType("real array"), TagType("real"))
    prose: TagDefinition | None = parse_tagdef(
        "{{TAGDEF|ROPT|[real array], one entry for each species}}"
    )
    assert prose is not None
    assert prose.types == (TagType("real array"),)
