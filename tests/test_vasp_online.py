"""Download of the wiki pages: allowed addresses, answer checks, paging."""

import urllib.request
from collections.abc import Callable
from typing import Any

import pytest

from convinstallerpy.vasp.online import (
    WikiError,
    _AllowedRedirects,
    check_url,
    decode_answer,
    fetch_incar_pages,
    https_fetcher,
)
from convinstallerpy.vasp.wiki import WikiPage


@pytest.mark.parametrize(
    "url",
    [
        "http://vasp.at/wiki/api.php",
        "https://vasp.at.example.com/wiki/api.php",
        "https://example.com/vasp.at/wiki/api.php",
        "https://www.vasp.at.evil.org/",
        "ftp://vasp.at/wiki",
    ],
)
def test_refused_addresses(url: str) -> None:
    with pytest.raises(WikiError, match="refused"):
        check_url(url)


def test_allowed_address() -> None:
    check_url("https://vasp.at/wiki/api.php?action=query")
    with pytest.raises(WikiError, match="only HTTPS"):
        https_fetcher("http://vasp.at/wiki/api.php")


def test_redirects() -> None:
    handler: _AllowedRedirects = _AllowedRedirects()
    request: urllib.request.Request = urllib.request.Request(
        "https://vasp.at/wiki/api.php"
    )
    with pytest.raises(WikiError, match="refused"):
        handler.redirect_request(
            request, None, 302, "Found", {}, "https://evil.example/api.php"
        )
    followed: urllib.request.Request | None = handler.redirect_request(
        request, None, 302, "Found", {}, "https://vasp.at/wiki/index.php"
    )
    assert followed is not None
    assert followed.full_url == "https://vasp.at/wiki/index.php"


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (b"<html>not json</html>", "did not answer JSON"),
        (b"[1, 2]", "not a JSON object"),
        (b'{"error": {"code": "badtitle"}}', "answered an error"),
        (b"\xff\xfe", "did not answer JSON"),
    ],
)
def test_bad_answers(body: bytes, message: str) -> None:
    with pytest.raises(WikiError, match=message):
        decode_answer(body)


def test_fetch_pages(fake_wiki: Callable[..., Any]) -> None:
    wiki: Any = fake_wiki()
    pages: dict[str, WikiPage] = fetch_incar_pages(wiki)
    assert sorted(pages) == ["ENCUT", "ISMEAR", "ML MODE"]
    assert pages["ISMEAR"].categories == (
        "INCAR tag",
        "Electronic occupancy",
        "Density of states",
    )
    assert pages["ML MODE"].revision == 20
    assert "TAGDEF|ML_MODE" in pages["ML MODE"].wikitext
    listings: list[dict[str, str]] = [
        call for call in wiki.calls if call.get("list") == "categorymembers"
    ]
    assert len(listings) == 2  # the listing continued once
    assert all(call.get("cmtitle") == "Category:INCAR_tag" for call in listings)


@pytest.mark.parametrize(
    ("bad", "message"),
    [
        ({"query": {}}, "no query.categorymembers"),
        ({"query": {"categorymembers": [{"ns": 0}]}}, "unexpected member"),
        ({"query": {"categorymembers": "x"}}, "no list of members"),
    ],
)
def test_bad_listing(bad: dict[str, Any], message: str) -> None:
    with pytest.raises(WikiError, match=message):
        fetch_incar_pages(lambda parameters: bad)


def test_bad_pages() -> None:
    def wiki(parameters: Any) -> dict[str, Any]:
        """A listing of one page, then a page without a usable revision."""
        if parameters.get("list") == "categorymembers":
            return {"query": {"categorymembers": [{"ns": 0, "title": "ENCUT"}]}}
        return {"query": {"pages": {"1": {"title": "ENCUT", "revisions": [{}]}}}}

    with pytest.raises(WikiError, match="unexpected revision entry"):
        fetch_incar_pages(wiki)

    def intruder(parameters: Any) -> dict[str, Any]:
        """Answers with a page that was not asked for."""
        if parameters.get("list") == "categorymembers":
            return {"query": {"categorymembers": [{"ns": 0, "title": "ENCUT"}]}}
        return {"query": {"pages": {"1": {"title": "Main Page"}}}}

    with pytest.raises(WikiError, match="unexpected page"):
        fetch_incar_pages(intruder)

    def silent(parameters: Any) -> dict[str, Any]:
        """Answers without the page's source."""
        if parameters.get("list") == "categorymembers":
            return {"query": {"categorymembers": [{"ns": 0, "title": "ENCUT"}]}}
        return {"query": {"pages": {"1": {"title": "ENCUT"}}}}

    with pytest.raises(WikiError, match="no source received"):
        fetch_incar_pages(silent)
