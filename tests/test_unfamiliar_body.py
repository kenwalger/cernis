"""Tests for the article body on unfamiliar sites, and for how an assumed site type is reported.

The generic extractor, version 2 (Session 11).

Every page is a synthetic, hand-written snippet.
"""

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fetch_support import Site, make_fetcher, respond
from selectolax.lexbor import LexborHTMLParser

from cernis.audit import Target, audit
from cernis.model import Actor, ExtractorSelection, Status
from cernis.parse import SiteType
from cernis.parse.extractors import GENERIC, find_body, read_article
from cernis.report import report_json, report_markdown

HTML = {"content-type": "text/html; charset=utf-8"}
ASSUMED = (
    "Site type: owned (assumed: Cernis did not recognize this site; declare it with "
    "`--site-type` or a map entry to confirm)."
)


def page(body: str) -> LexborHTMLParser:
    """Parse a synthetic page.

    :param body: Markup for ``<body>``.
    :return: The tree.
    """
    return LexborHTMLParser(f"<!doctype html><html><head></head><body>{body}</body></html>")


def body_text(body: str) -> str | None:
    """Read the body text the generic extractor finds.

    :param body: Markup for ``<body>``.
    :return: The text, or ``None`` if no body was found.
    """
    return read_article(page(body), "https://www.example.com/a/").text


def test_generic_is_version_2() -> None:
    """The body rule is a new version of the generic extractor."""
    assert GENERIC.version == "2"


def test_exactly_one_article_is_the_body() -> None:
    """An <article> is "a complete, or self-contained, composition" (HTML standard)."""
    assert body_text("<nav>Menu</nav><article><p>The post.</p></article>") == "The post."


def test_two_articles_and_nothing_else_give_no_body() -> None:
    """More than one candidate is never guessed between."""
    match = find_body(page("<article>One</article><article>Two</article>"), GENERIC)

    assert match.node is None
    assert match.problem is not None
    assert "2 <article> elements" in match.problem


def test_two_articles_fall_through_to_exactly_one_main() -> None:
    """Each step needs exactly one; otherwise the next is tried."""
    text = body_text("<main><article>One</article><article>Two</article></main>")

    assert text == "One Two"


def test_exactly_one_main_is_the_body() -> None:
    """With no <article>, <main> is "the dominant contents of the document"."""
    assert body_text("<header>Site</header><main><p>The post.</p></main>") == "The post."


def test_a_hidden_main_is_not_counted() -> None:
    """The standard allows several <main> only when the others are hidden."""
    assert body_text("<main><p>The post.</p></main><main hidden>Old</main>") == "The post."


def test_an_h_entry_e_content_is_the_body() -> None:
    """With no <article> or <main>, an h-entry's e-content is "the full content of the entry"."""
    markup = (
        '<div class="h-entry"><h1 class="p-name">Title</h1>'
        '<div class="e-content"><p>The post.</p></div></div>'
    )

    assert body_text(markup) == "The post."


def test_nothing_gives_no_body_with_the_reason() -> None:
    """None found is recorded, not silent."""
    match = find_body(page("<div><p>Text.</p></div>"), GENERIC)

    assert match.node is None
    assert match.problem == "generic: no <article>, <main>, or h-entry with an e-content"


def test_nav_header_footer_and_aside_children_are_left_out() -> None:
    """Direct children that are site furniture are not the author's text."""
    markup = (
        "<article><header>Byline</header><nav>Prev Next</nav>"
        '<p>The post <a href="https://other.example.org/">cites</a> this</p>'
        '<aside>Related</aside><footer><a href="/tags/x">x</a></footer></article>'
    )
    article = read_article(page(markup), "https://www.example.com/a/")

    assert article.text == "The post cites this"
    assert [link.href for link in article.links] == ["https://other.example.org/"]


def test_furniture_deeper_inside_the_text_stays() -> None:
    """Only direct children are left out; a figure's own footer is part of the text."""
    markup = "<article><p>The post.</p><blockquote>Q<footer>Who</footer></blockquote></article>"

    assert body_text(markup) == "The post. Q Who"


# Through a run and its reports


def clock() -> Callable[[], datetime]:
    """Return a clock that moves a second each read.

    :return: The clock.
    """
    moments = iter(
        datetime(2026, 12, 1, 12, 0, tzinfo=UTC) + timedelta(seconds=n) for n in range(999)
    )
    return lambda: next(moments)


UNFAMILIAR = (
    b"<!doctype html><html lang='en'><head><title>A post</title>"
    b"<link rel='canonical' href='https://www.example.com/a/'></head>"
    b"<body><nav>Menu</nav><article><p>The post.</p></article></body></html>"
)


@pytest.fixture
def unfamiliar(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> object:
    """Audit one unrecognized page, with no plugins installed.

    :param tmp_path: The cache directory.
    :param monkeypatch: The patcher.
    :return: The run.
    """
    monkeypatch.setattr("cernis.platforms.registry.entry_points", lambda group: [])
    site = Site()
    site.add("https://www.example.com/a/", respond(200, UNFAMILIAR, HTML))
    fetcher = make_fetcher(site, tmp_path, min_interval=0)
    return audit([Target(url="https://www.example.com/a/")], fetcher, now=clock())


def test_an_unrecognized_page_is_owned_assumed_with_author_actors(unfamiliar: object) -> None:
    """Findings keep AUTHOR; the snapshot says assumed and owned."""
    (snapshot,) = unfamiliar.snapshots  # type: ignore[attr-defined]
    assert snapshot.extractor_selection is ExtractorSelection.ASSUMED
    assert snapshot.site_type == "owned"
    assert snapshot.content_sha256 is not None
    title = [f for f in unfamiliar.findings if f.check_id == "peri.title"]  # type: ignore[attr-defined]
    assert title[0].actor is Actor.AUTHOR


def test_the_markdown_report_states_the_assumption_once_per_site(unfamiliar: object) -> None:
    """The header names the assumption and how to confirm it."""
    text = report_markdown(unfamiliar)  # type: ignore[arg-type]

    assert text.count(ASSUMED) == 1
    assert "https://www.example.com" in text.split(ASSUMED)[0].rsplit("\n", 1)[-1]


def test_the_json_report_carries_the_selection_and_the_assumption(unfamiliar: object) -> None:
    """Anything assumed is labeled as assumed in the JSON too."""
    data = json.loads(report_json(unfamiliar))  # type: ignore[arg-type]

    (site,) = data["sites"]
    assert site["origin"] == "https://www.example.com"
    assert (site["site_type"], site["selection"], site["assumed"]) == ("owned", "assumed", True)
    assert site["note"] == ASSUMED
    assert data["snapshots"][0]["extractor_selection"] == "assumed"
    assert data["snapshots"][0]["site_type"] == "owned"


def test_the_body_on_an_unrecognized_page_answers_the_body_questions(unfamiliar: object) -> None:
    """Links, served content, and <time> dates are no longer not determinable for want of a body."""
    open_questions = [
        f.check_id
        for f in unfamiliar.findings  # type: ignore[attr-defined]
        if f.status is Status.NOT_DETERMINABLE
    ]

    assert "peri.content.served" not in open_questions
    assert "epi.links.resolve" not in open_questions


def test_a_declared_site_type_is_not_assumed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A declaration wins, and the report says declared, with no assumption line."""
    monkeypatch.setattr("cernis.platforms.registry.entry_points", lambda group: [])
    site = Site()
    site.add("https://www.example.com/a/", respond(200, UNFAMILIAR, HTML))
    fetcher = make_fetcher(site, tmp_path, min_interval=0)

    result = audit(
        [Target(url="https://www.example.com/a/", site=SiteType.OWNED)], fetcher, now=clock()
    )

    assert result.snapshots[0].extractor_selection is ExtractorSelection.DECLARED
    assert ASSUMED not in report_markdown(result)
    assert json.loads(report_json(result))["sites"][0]["assumed"] is False


# The Owner's decision (Session 11): on hosted pages the body is the author's


HOSTED_URL = "https://someone.hashnode.dev/a-post"
HOSTED = (
    b"<!doctype html><html lang='en'><head><title>A post</title>"
    b"<meta name='description' content='About it.'>"
    b"<meta property='article:published_time' content='2026-11-30T10:00:00Z'>"
    b"<link rel='canonical' href='https://someone.hashnode.dev/a-post'></head>"
    b"<body><nav>Menu</nav><article><p>The post <a href='https://other.example.org/x'>cites</a>"
    b" this.</p><p><time class='published' datetime='2026-11-30'>Nov 30</time></p>"
    b"</article></body></html>"
)


def test_on_a_hosted_page_body_findings_are_the_authors_and_the_rest_unknown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Links, served content, and body <time> dates are AUTHOR; template and head stay UNKNOWN."""
    monkeypatch.setattr("cernis.platforms.registry.entry_points", lambda group: [])
    site = Site()
    site.add(HOSTED_URL, respond(200, HOSTED, HTML))
    site.add("https://other.example.org/x", respond(200, b"ok", HTML))
    fetcher = make_fetcher(site, tmp_path, min_interval=0)

    result = audit([Target(url=HOSTED_URL)], fetcher, now=clock())

    assert result.snapshots[0].site_type == "hosted"
    mine = [f for f in result.findings if f.subject_url == HOSTED_URL]
    body = [
        f
        for f in mine
        if f.check_id in ("epi.links.resolve", "peri.content.served")
        or (f.check_id == "peri.dates" and f.target.startswith("time"))
    ]
    assert {f.check_id for f in body} == {"epi.links.resolve", "peri.content.served", "peri.dates"}
    assert {f.actor for f in body} == {Actor.AUTHOR}
    for check_id in ("peri.title", "peri.meta.description", "peri.canonical.present"):
        assert {f.actor for f in mine if f.check_id == check_id} == {Actor.UNKNOWN}, check_id
    published = [f for f in mine if f.target == "article:published_time"]
    assert {f.actor for f in published} == {Actor.UNKNOWN}
    versions = {f.check_id: f.check_version for f in body}
    assert versions == {"epi.links.resolve": "4", "peri.content.served": "3", "peri.dates": "3"}
