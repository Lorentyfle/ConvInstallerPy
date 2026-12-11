"""Download the INCAR tag pages from the VASP wiki, safely.

docs/spec/vasp.qmd, "Online update". Only https://vasp.at is contacted,
through the MediaWiki API (JSON, never scraped HTML). Certificates are
validated; a redirect to another host, a non-HTTPS address, an answer that
is too large or not of the expected shape stops the download.

The network is behind a JsonFetcher (one API call: parameters in, JSON
out), so the tests replace it with recorded answers.
"""

import json
import ssl
import time
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping
from typing import Any
from urllib.response import addinfourl

import convinstallerpy
from convinstallerpy.vasp.wiki import WikiPage

API: str = "https://vasp.at/wiki/api.php"
"""The wiki's API: the only address the update contacts."""

ALLOWED_HOSTS: frozenset[str] = frozenset({"vasp.at"})
"""Hosts the update may contact (redirects included)."""

INCAR_CATEGORY: str = "Category:INCAR_tag"
"""Wiki category listing every INCAR tag page."""

MAX_BYTES: int = 20_000_000
"""Largest accepted answer (50 tag pages are about 0.2 MB)."""

PAGES_PER_CALL: int = 50
"""Pages asked per call (MediaWiki's limit for page content)."""

JsonFetcher = Callable[[Mapping[str, str]], dict[str, Any]]
"""One API call: query parameters in, decoded JSON answer out."""


class WikiError(RuntimeError):
    """The wiki could not be read, or its answer is not trusted."""


def check_url(url: str) -> None:
    """Refuse any address but HTTPS on an allowed host.

    Args:
        url: Address about to be contacted (or redirected to).

    Raises:
        WikiError: Not HTTPS, or a host outside ALLOWED_HOSTS.
    """
    parts: urllib.parse.SplitResult = urllib.parse.urlsplit(url)
    if parts.scheme != "https":
        raise WikiError(f"refused {url}: only HTTPS is allowed")
    if parts.hostname not in ALLOWED_HOSTS:
        raise WikiError(
            f"refused {url}: host {parts.hostname} is not {sorted(ALLOWED_HOSTS)}"
        )


class _AllowedRedirects(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only to an allowed HTTPS address."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> urllib.request.Request | None:
        """Check the new address before following it.

        Args:
            req: Request being redirected.
            fp: Response body.
            code: HTTP status.
            msg: HTTP reason.
            headers: Response headers.
            newurl: Address redirected to.

        Returns:
            The new request, as urllib makes it.

        Raises:
            WikiError: The new address is not allowed.
        """
        check_url(newurl)
        request: urllib.request.Request | None = super().redirect_request(
            req, fp, code, msg, headers, newurl
        )
        return request


def https_fetcher(
    api: str = API, timeout: float = 60.0, delay: float = 0.5
) -> JsonFetcher:
    """A JsonFetcher calling the wiki's API over validated HTTPS.

    Args:
        api: API address (checked by check_url).
        timeout: Seconds before a call is abandoned.
        delay: Seconds to wait after each call, to be gentle with the wiki.

    Returns:
        The fetcher.

    Raises:
        WikiError: api is not allowed.
    """
    check_url(api)
    context: ssl.SSLContext = ssl.create_default_context()
    opener: urllib.request.OpenerDirector = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=context), _AllowedRedirects()
    )
    agent: str = f"convinstallerpy/{convinstallerpy.__version__} (INCAR keyword table)"

    def fetch(parameters: Mapping[str, str]) -> dict[str, Any]:
        """Call the API once.

        Args:
            parameters: Query parameters (format=json is added).

        Returns:
            The decoded answer.

        Raises:
            WikiError: Network error, refused address, answer too large,
                not JSON, or an API error.
        """
        query: dict[str, str] = dict(parameters, format="json")
        url: str = api + "?" + urllib.parse.urlencode(query)
        request: urllib.request.Request = urllib.request.Request(
            url, headers={"User-Agent": agent}
        )
        try:
            response: addinfourl
            with opener.open(request, timeout=timeout) as response:
                check_url(response.geturl())
                body: bytes = response.read(MAX_BYTES + 1)
        except WikiError:
            raise
        except OSError as error:
            raise WikiError(f"cannot reach {api}: {error}") from error
        if len(body) > MAX_BYTES:
            raise WikiError(f"answer of {api} larger than {MAX_BYTES} bytes: refused")
        time.sleep(delay)
        return decode_answer(body)

    return fetch


def decode_answer(body: bytes) -> dict[str, Any]:
    """Decode an API answer.

    Args:
        body: Raw answer.

    Returns:
        The JSON object.

    Raises:
        WikiError: Not a JSON object, or an API error.
    """
    try:
        data: Any = json.loads(body)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise WikiError(f"the wiki did not answer JSON: {error}") from error
    if not isinstance(data, dict):
        raise WikiError("the wiki's answer is not a JSON object")
    if "error" in data:
        raise WikiError(f"the wiki answered an error: {data['error']}")
    return data


def fetch_incar_pages(fetch: JsonFetcher) -> dict[str, WikiPage]:
    """Every INCAR tag page of the wiki: source, revision, categories.

    Args:
        fetch: The API caller (https_fetcher(), or recorded answers).

    Returns:
        Pages by title.

    Raises:
        WikiError: An answer of an unexpected shape, or a page without its
            source.
    """
    titles: list[str] = _category_titles(fetch)
    pages: dict[str, WikiPage] = {}
    start: int
    for start in range(0, len(titles), PAGES_PER_CALL):
        batch: list[str] = titles[start : start + PAGES_PER_CALL]
        pages.update(_page_batch(fetch, batch))
    missing: list[str] = [title for title in titles if title not in pages]
    if missing:
        raise WikiError(f"no source received for {missing[:5]}")
    return pages


def _category_titles(fetch: JsonFetcher) -> list[str]:
    """Titles of the pages of the INCAR tag category.

    Args:
        fetch: The API caller.

    Returns:
        The titles, in the wiki's order.

    Raises:
        WikiError: Unexpected answer.
    """
    parameters: dict[str, str] = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": INCAR_CATEGORY,
        "cmlimit": "500",
    }
    titles: list[str] = []
    while True:
        answer: dict[str, Any] = fetch(parameters)
        members: Any = _path(answer, "query", "categorymembers")
        if not isinstance(members, list):
            raise WikiError("category listing: no list of members")
        member: Any
        for member in members:
            if not isinstance(member, dict) or not isinstance(member.get("title"), str):
                raise WikiError(f"category listing: unexpected member {member!r}")
            if member.get("ns", 0) == 0:
                titles.append(member["title"])
        if "continue" not in answer:
            return titles
        parameters = dict(parameters, **_strings(answer["continue"]))


def _page_batch(fetch: JsonFetcher, titles: list[str]) -> dict[str, WikiPage]:
    """Source, revision and categories of up to PAGES_PER_CALL pages.

    Args:
        fetch: The API caller.
        titles: Page titles.

    Returns:
        Pages by title.

    Raises:
        WikiError: Unexpected answer.
    """
    parameters: dict[str, str] = {
        "action": "query",
        "prop": "revisions|categories",
        "rvprop": "content|ids|timestamp",
        "rvslots": "main",
        "cllimit": "max",
        "titles": "|".join(titles),
    }
    sources: dict[str, tuple[int, str, str]] = {}
    categories: dict[str, list[str]] = {title: [] for title in titles}
    while True:
        answer: dict[str, Any] = fetch(parameters)
        found: Any = _path(answer, "query", "pages")
        if not isinstance(found, dict):
            raise WikiError("page query: no pages")
        page: Any
        for page in found.values():
            title: Any = page.get("title") if isinstance(page, dict) else None
            if title not in categories:
                raise WikiError(f"page query: unexpected page {title!r}")
            revisions: Any = page.get("revisions")
            if isinstance(revisions, list) and revisions:
                sources[title] = _revision(title, revisions[0])
            category: Any
            for category in page.get("categories", []):
                name: Any = (
                    category.get("title") if isinstance(category, dict) else None
                )
                if not isinstance(name, str):
                    raise WikiError(f"page {title}: unexpected category {category!r}")
                categories[title].append(name.removeprefix("Category:"))
        if "continue" not in answer:
            break
        parameters = dict(parameters, **_strings(answer["continue"]))
    pages: dict[str, WikiPage] = {}
    for title, (revision, timestamp, text) in sources.items():
        pages[title] = WikiPage(
            title=title,
            revision=revision,
            timestamp=timestamp,
            categories=tuple(dict.fromkeys(categories[title])),
            wikitext=text,
        )
    return pages


def _revision(title: str, revision: Any) -> tuple[int, str, str]:
    """Revision id, date and source of a page's revision entry.

    Args:
        title: Page title (for messages).
        revision: The API's revision entry.

    Returns:
        (revision id, timestamp, source).

    Raises:
        WikiError: Unexpected entry.
    """
    try:
        number: Any = revision["revid"]
        stamp: Any = revision["timestamp"]
        text: Any = revision["slots"]["main"]["*"]
    except (KeyError, TypeError) as error:
        raise WikiError(f"page {title}: unexpected revision entry") from error
    if (
        not isinstance(number, int)
        or not isinstance(stamp, str)
        or not isinstance(text, str)
    ):
        raise WikiError(f"page {title}: unexpected revision entry")
    return number, stamp, text


def _path(data: Mapping[str, Any], *keys: str) -> Any:
    """Nested value of a JSON answer.

    Args:
        data: The answer.
        keys: Keys from the top.

    Returns:
        The value.

    Raises:
        WikiError: A key is missing.
    """
    value: Any = data
    key: str
    for key in keys:
        if not isinstance(value, dict) or key not in value:
            raise WikiError(f"unexpected answer: no {'.'.join(keys)}")
        value = value[key]
    return value


def _strings(data: Any) -> dict[str, str]:
    """The "continue" parameters of an answer, as strings.

    Args:
        data: The answer's "continue" object.

    Returns:
        Its entries as strings.

    Raises:
        WikiError: Not an object.
    """
    if not isinstance(data, dict):
        raise WikiError("unexpected answer: continue is not an object")
    return {str(key): str(value) for key, value in data.items()}
