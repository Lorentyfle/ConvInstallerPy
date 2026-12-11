"""Shared test helpers: the recorded probe outputs of real machines."""

from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import pytest

MACHINES: Path = Path(__file__).parent / "fixtures" / "machines"
"""Probe outputs (collect_machine_info.sh) recorded on real machines.

- aicloud_login.txt, biocloud_login.txt, biocloud_node02.txt: first version of
  the probe (no pipefail, no MPI flavour sections), 2026-12-11.
- devvm.txt: current version, on the development VM (nvidia-smi without a
  driver).
"""


def _read_machine(stem: str) -> str:
    """Text of tests/fixtures/machines/<stem>.txt.

    Args:
        stem: File name without .txt, e.g. "aicloud_login".

    Returns:
        The recorded probe output.
    """
    text: str = (MACHINES / f"{stem}.txt").read_text(encoding="utf-8")
    return text


@pytest.fixture
def machine_output() -> Callable[[str], str]:
    """Reader of the recorded probe outputs, by file stem."""
    return _read_machine


FakePages = dict[str, tuple[int, list[str], str]]
"""Fake wiki pages: title -> (revision id, categories, source)."""

FAKE_PAGES: FakePages = {
    "ENCUT": (
        10,
        ["INCAR tag", "Projector-augmented-wave method"],
        "{{TAGDEF|ENCUT|[real]|largest ENMAX}}\n"
        "Description: Cutoff of the basis set (test text).\n"
        "{{NB|tip|Converge it (test text).}}",
    ),
    "ML MODE": (
        20,
        ["INCAR tag", "Machine-learned force fields"],
        "{{TAGDEF|ML_MODE|train {{!}} select {{!}} run|none}}\n"
        "Description: Mode of the force field (test text).\n"
        "{{NB|mind|This tag is only available as of VASP.6.4.0.}}\n"
        "{{NB|warning|With {{TAG|ML_MODE|select}} nothing is predicted (test).}}",
    ),
    "ISMEAR": (
        30,
        ["INCAR tag", "Electronic occupancy", "Density of states"],
        "{{TAGDEF|ISMEAR|0 {{!}} -5 {{!}} [integer]>0|1}}\n"
        "Description: Smearing of the occupations (test text).",
    ),
}
"""Three tag pages, worded for the tests (no wiki text)."""


class FakeWiki:
    """Answers API calls like the VASP wiki, from FakePages.

    The category listing comes two titles per call and the categories of a
    page one per call, so the "continue" handling is exercised.
    """

    def __init__(self, pages: FakePages) -> None:
        """Keep the pages.

        Args:
            pages: Fake pages.
        """
        self.pages: FakePages = pages
        self.calls: list[dict[str, str]] = []

    def __call__(self, parameters: Mapping[str, str]) -> dict[str, Any]:
        """One API call.

        Args:
            parameters: Query parameters.

        Returns:
            The answer.
        """
        self.calls.append(dict(parameters))
        if parameters.get("list") == "categorymembers":
            titles: list[str] = list(self.pages)
            start: int = int(parameters.get("cmcontinue", "0"))
            members: list[dict[str, Any]] = [
                {"ns": 0, "title": title} for title in titles[start : start + 2]
            ]
            answer: dict[str, Any] = {"query": {"categorymembers": members}}
            if start + 2 < len(titles):
                answer["continue"] = {"cmcontinue": str(start + 2), "continue": "-||"}
            return answer
        asked: list[str] = parameters["titles"].split("|")
        step: int = int(parameters.get("clcontinue", "0"))
        found: dict[str, Any] = {}
        more: bool = False
        index: int
        title: str
        for index, title in enumerate(asked):
            revision: int
            categories: list[str]
            text: str
            revision, categories, text = self.pages[title]
            entry: dict[str, Any] = {"title": title}
            if step == 0:
                entry["revisions"] = [
                    {
                        "revid": revision,
                        "timestamp": "2026-12-01T00:00:00Z",
                        "slots": {"main": {"*": text}},
                    }
                ]
            if step < len(categories):
                entry["categories"] = [{"title": "Category:" + categories[step]}]
                more = more or step + 1 < len(categories)
            found[str(-index - 1)] = entry
        answer = {"query": {"pages": found}}
        if more:
            answer["continue"] = {"clcontinue": str(step + 1), "continue": "||"}
        return answer


@pytest.fixture
def fake_wiki() -> Callable[[FakePages | None], FakeWiki]:
    """Maker of fake wikis (FAKE_PAGES by default)."""

    def make(pages: FakePages | None = None) -> FakeWiki:
        """A fake wiki.

        Args:
            pages: Its pages; None gives FAKE_PAGES.

        Returns:
            The fake.
        """
        return FakeWiki(dict(FAKE_PAGES if pages is None else pages))

    return make
