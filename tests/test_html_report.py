"""Tests for the HTML report (Session 13): structure, safety, badges, contrast, and the golden.

Every page is synthetic. The hostile-content tests feed a page built to break
out of the report, and check that nothing in it becomes markup.
"""

import re
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from html.parser import HTMLParser
from itertools import pairwise
from pathlib import Path

import httpx
from fetch_support import Site, make_fetcher, respond
from test_reports import GOLDEN, check_golden, golden_run

from cernis.audit import Target, audit
from cernis.model import Run, Status
from cernis.parse import SiteType
from cernis.report import report_html
from cernis.report.actionable import ASSUMED_PAGES, NOTHING, actionable
from cernis.report.html import CSP, PRINCIPLES, TEXT_PAIRS, contrast, link

HTML = {"content-type": "text/html; charset=utf-8"}
PAGE = "https://blog.example.com/a-post/"


def clock() -> Callable[[], datetime]:
    """Return a clock that moves a second each read.

    :return: The clock.
    """
    moments = iter(
        datetime(2026, 12, 2, 12, 0, tzinfo=UTC) + timedelta(seconds=n) for n in range(999)
    )
    return lambda: next(moments)


class Elements(HTMLParser):
    """Collect every start tag and its attributes, as a browser's parser sees them."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, list[tuple[str, str | None]]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Record a start tag.

        :param tag: The tag name.
        :param attrs: Its attributes.
        """
        self.tags.append((tag, attrs))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Record a self-closing tag.

        :param tag: The tag name.
        :param attrs: Its attributes.
        """
        self.tags.append((tag, attrs))


def parse(text: str) -> Elements:
    """Parse a report.

    :param text: The HTML.
    :return: Its elements.
    """
    found = Elements()
    found.feed(text)
    found.close()
    return found


def assert_inert(text: str) -> None:
    """Assert a report has no script element, no event handler, and no script URL.

    :param text: The HTML.
    """
    elements = parse(text)
    assert not [tag for tag, _ in elements.tags if tag in ("script", "iframe", "object", "embed")]
    for tag, attrs in elements.tags:
        for name, value in attrs:
            assert not name.lower().startswith("on"), (tag, name)
            # The report sets no inline style, image source set, or SVG link anywhere.
            assert name.lower() not in ("style", "srcset", "xlink:href"), (tag, name)
            if name.lower() == "http-equiv":
                assert value == "Content-Security-Policy", (tag, value)
            if name in ("href", "src", "action", "formaction"):
                assert value is not None
                assert value.startswith(("https://", "http://", "#")), (tag, name, value)


# Structure


def test_the_report_is_one_self_contained_document(tmp_path: Path) -> None:
    """Inline CSS only, a strict CSP, no referrer, and nothing fetched from anywhere."""
    text = report_html(golden_run(tmp_path))
    elements = parse(text)
    tags = [tag for tag, _ in elements.tags]

    assert text.startswith("<!DOCTYPE html>\n")
    assert '<meta charset="utf-8">' in text
    assert f'<meta http-equiv="Content-Security-Policy" content="{CSP}">' in text
    assert "default-src 'none'" in CSP
    assert "style-src 'unsafe-inline'" in CSP
    assert "img-src data:" in CSP
    assert "script-src" not in CSP
    assert '<meta name="referrer" content="no-referrer">' in text
    assert tags.count("style") == 1
    assert not {"link", "img", "script", "iframe", "object", "embed", "base"} & set(tags)
    assert "@import" not in text
    assert "url(" not in text


def test_headings_never_skip_a_level(tmp_path: Path) -> None:
    """For readers who move by heading: each is at most one level below the one before."""
    for text in (
        report_html(golden_run(tmp_path)),
        hostile(tmp_path / "single", "<title>T</title>")[1],
    ):
        levels = [int(tag[1]) for tag, _ in parse(text).tags if re.fullmatch(r"h[1-6]", tag)]
        for before, after in pairwise(levels):
            assert after <= before + 1, (before, after)


def test_the_sections_come_in_order(tmp_path: Path) -> None:
    """Header, sites, summary, what you can act on, all findings, footer."""
    text = report_html(golden_run(tmp_path))

    marks = [
        "<header",
        'id="sites"',
        'id="summary"',
        'id="actionable"',
        'id="findings"',
        "<footer",
    ]
    positions = [text.index(mark) for mark in marks]
    assert positions == sorted(positions)
    assert '<details class="actionable" open>' in text or 'id="actionable" open' in text
    assert PRINCIPLES in text
    assert PRINCIPLES == (
        "Observed, recommended, and not determinable are kept apart. "
        "No scores. No predicted outcomes."
    )


def test_every_finding_is_a_details_element_with_a_stable_anchor(tmp_path: Path) -> None:
    """Each finding is a <details id="f-NNN">, or, shown only in a table, a row with that id.

    Recommendations link to what they rest on (Session 14 put per-target
    findings that do not matter only in their table rows).
    """
    result = golden_run(tmp_path)
    text = report_html(result)

    for finding in result.findings:
        assert (
            f'<details id="{finding.id}" class="finding' in text
            or f'<tr id="{finding.id}" data-finding="{finding.id}"' in text
        )
    recommendation = next(f for f in result.findings if f.status is Status.RECOMMENDATION)
    for ref in recommendation.based_on:
        assert f'href="#{ref}"' in text


def test_badges_are_told_apart_by_line_before_color(tmp_path: Path) -> None:
    """Solid for observed, outlined for recommendation, dashed for not determinable."""
    text = report_html(golden_run(tmp_path))

    assert re.search(r"\.badge-observed\s*\{[^}]*border:[^;}]*solid", text)
    assert re.search(
        r"\.badge-recommendation\s*\{[^}]*border:[^;}]*solid[^}]*background:\s*transparent", text
    )
    assert re.search(r"\.badge-not-determinable\s*\{[^}]*border:[^;}]*dashed", text)
    for badge in ("badge-observed", "badge-recommendation", "badge-not-determinable"):
        assert f'class="badge {badge}"' in text


def test_the_summary_is_plain_counts(tmp_path: Path) -> None:
    """Counts by status and author defects per article; no percentages, bars, or meters."""
    result = golden_run(tmp_path)
    text = report_html(result)
    summary = text[text.index('id="summary"') : text.index('id="actionable"')]
    observed = sum(1 for f in result.findings if f.status is Status.OBSERVED)

    assert f"<dd>{observed}</dd>" in summary
    assert "%" not in summary
    assert "<meter" not in text
    assert "<progress" not in text


def test_the_text_colors_meet_wcag_aa() -> None:
    """Every text and background pair in both themes is at least 4.5:1."""
    for theme, pairs in TEXT_PAIRS.items():
        for text_color, background in pairs:
            assert contrast(text_color, background) >= 4.5, (theme, text_color, background)


def test_the_header_names_the_ledger(tmp_path: Path) -> None:
    """Without a store the header says the run was not recorded, and why."""
    text = report_html(golden_run(tmp_path))

    assert "Ledger: not recorded" in text


def test_the_html_report_matches_its_golden_file(tmp_path: Path) -> None:
    """The whole HTML report, byte for byte, with the version replaced."""
    check_golden("audit.html", report_html(golden_run(tmp_path)))
    assert (GOLDEN / "audit.html").exists()


# The actionable section in HTML


def test_an_empty_actionable_section_says_so_and_nothing_more(tmp_path: Path) -> None:
    """Only the plain sentence."""
    site = Site()
    site.add(PAGE, httpx.ConnectTimeout("slow"))
    result = audit(
        [Target(url=PAGE, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )
    text = report_html(result)
    part = text[text.index('id="actionable"') : text.index('id="findings"')]

    assert actionable(result) == ()
    assert NOTHING in part
    assert ASSUMED_PAGES not in part
    assert "<details" not in part


def test_an_assumed_site_is_labeled(tmp_path: Path) -> None:
    """The Sites section marks an assumed site visibly, and the actionable section says so once."""
    site = Site()
    site.add(
        PAGE,
        respond(
            200,
            b"<html><head><title>T</title></head><body><article>x</article></body></html>",
            HTML,
        ),
    )
    result = audit([Target(url=PAGE)], make_fetcher(site, tmp_path, min_interval=0), now=clock())
    text = report_html(result)

    assert 'class="assumed"' in text
    if actionable(result):
        assert text.count(ASSUMED_PAGES) == 1


# Hostile content


def hostile(
    tmp_path: Path, head: str, body: str = "<article><p>Text.</p></article>"
) -> tuple[Run, str]:
    """Audit a synthetic hostile page, declared owned, and render it.

    :param tmp_path: The cache directory.
    :param head: Markup for <head>.
    :param body: Markup for <body>.
    :return: The run and its HTML report.
    """
    site = Site()
    page = f"<!doctype html><html lang='en'><head>{head}</head><body>{body}</body></html>"
    site.add(PAGE, respond(200, page.encode(), HTML))
    result = audit(
        [Target(url=PAGE, site=SiteType.OWNED)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )
    return result, report_html(result)


def test_a_title_with_a_script_stays_text(tmp_path: Path) -> None:
    """<title>...<script>...</title> is shown as escaped text, in the title and the page."""
    _, text = hostile(tmp_path, "<title>Hi<script>alert(1)</script></title>")

    assert_inert(text)
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in text
    assert "<script>" not in text.lower()


def test_json_ld_that_decodes_to_a_closing_script_and_a_handler_stays_text(
    tmp_path: Path,
) -> None:
    """Valid JSON-LD whose headline decodes to </script> and an onerror image is shown as text.

    The JSON escapes ``<`` and ``>``, so the block parses and the decoded headline
    reaches the report: the test fails if it never surfaces.
    """
    headline = "x\\u003c/script\\u003e\\u003cimg src=x onerror=alert(1)\\u003e"
    payload = (
        f'<script type="application/ld+json">{{"@type":"Article","headline":"{headline}"}}</script>'
    )
    _, text = hostile(tmp_path, f"<title>T</title>{payload}")

    assert_inert(text)
    assert "x&lt;/script&gt;&lt;img src=x onerror=alert(1)&gt;" in text
    assert "<img" not in text.lower()


def test_a_javascript_url_never_becomes_a_link(tmp_path: Path) -> None:
    """In a body link and in a canonical: shown as text, never as an href."""
    _, text = hostile(
        tmp_path,
        "<title>T</title><link rel='canonical' href='javascript:alert(1)'>",
        "<article><a href='javascript:alert(2)'>x</a></article>",
    )

    assert_inert(text)
    assert 'href="javascript:' not in text.lower()
    assert "javascript:alert(1)" in text


def test_the_link_helper_links_only_http_and_https() -> None:
    """Every other scheme is text; links carry rel=noopener noreferrer nofollow."""
    good = str(link("https://example.com/a?b=1&c=2"))
    assert good == (
        '<a href="https://example.com/a?b=1&amp;c=2" rel="noopener noreferrer nofollow">'
        "https://example.com/a?b=1&amp;c=2</a>"
    )
    for bad in (
        "javascript:alert(1)",
        "data:text/html,<b>x</b>",
        "vbscript:x",
        "//evil.example/x",
        "JaVaScRiPt:alert(1)",
    ):
        rendered = str(link(bad))
        assert "<a" not in rendered, bad


def test_quotes_in_text_stay_text(tmp_path: Path) -> None:
    """A title with quotes and a handler is escaped where it is shown as text."""
    _, text = hostile(tmp_path, "<title>\" onmouseover=\"alert(1)' x='</title>")

    assert_inert(text)
    assert "&quot; onmouseover=&quot;alert(1)&#x27; x=&#x27;" in text


def test_quotes_cannot_break_out_of_an_href(tmp_path: Path) -> None:
    """A page URL with quotes, shown as a link, keeps them inside the href attribute."""
    url = "https://blog.example.com/a\"onmouseover=\"alert(1)'x='"
    site = Site()
    site.add(url, respond(200, b"<title>T</title><article>x</article>", HTML))
    result = audit(
        [Target(url=url, site=SiteType.OWNED)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )
    text = report_html(result)

    assert_inert(text)
    hrefs = [value for _, attrs in parse(text).tags for name, value in attrs if name == "href"]
    assert any(value is not None and "onmouseover" in value for value in hrefs)


def test_a_url_with_a_space_or_a_control_character_is_text() -> None:
    """Whitespace and control characters (tab, newline, DEL) make a URL text, never a link.

    A browser drops a tab inside a URL, so ``java<TAB>script:`` would become
    ``javascript:``; Cernis does not link such a URL at all.
    """
    for bad in (
        "https://example.com/a b",
        "https://example.com/a\tb",
        "https://example.com/a\nb",
        "https://example.com/a\x7fb",
    ):
        assert "<a" not in str(link(bad)), repr(bad)
    assert 'href="https://example.com/&quot;x"' in str(link('https://example.com/"x'))


def test_a_very_long_value_is_cut_with_its_length(tmp_path: Path) -> None:
    """A 10,000-character meta description is shown cut, with its full length stated."""
    long = "word " * 2000
    _, text = hostile(tmp_path, f"<title>T</title><meta name='description' content='{long}'>")

    assert "(9999 characters)" in text
    assert long.strip() not in text


def test_no_report_has_a_script_or_a_handler_anywhere(tmp_path: Path) -> None:
    """Every hostile input at once, parsed as a browser would: nothing executable."""
    head = (
        "<title>\"'><script>alert(1)</script></title>"
        "<link rel='canonical' href='javascript:alert(1)'>"
        "<meta property='og:url' content='\"><svg onload=alert(1)>'>"
        '<script type="application/ld+json">{"headline":"</script>'
        '<script>alert(2)</script>"}</script>'
    )
    _, text = hostile(
        tmp_path, head, "<article><a href='data:text/html,<script>x</script>'>d</a></article>"
    )

    assert_inert(text)
    assert "<svg onload" not in text
