"""The four GEO/AEO peritext checks of Session 9, against hand-written fixtures.

``peri.jsonld.article``, ``peri.dates``, ``peri.author``, and
``peri.content.served`` (DESIGN.md section 4). Each fixture's expected
rows were written from the fixture and the section 4 table before the checks
existed; one count, the WordPress fixture's words, was first pinned wrong
(39, with three punctuation marks) and corrected after the Session 9 audit.
A row is ``(check_id, target, status, defect, actor)``.
"""

import itertools
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fetch_support import Site, make_fetcher, respond
from parse_support import DEV_URL, WORDPRESS_URL, fixture, receipt_for

from cernis.audit import Target, audit
from cernis.checks.geo import NO_AUTHOR, geo_findings, iso_date
from cernis.checks.recommend import geo_recommendations
from cernis.evaluate import evaluate_findings
from cernis.model import Actor, Finding, ReasonCode, Status
from cernis.parse import SiteType, parse_page
from cernis.parse.extractors import read_article
from cernis.parse.html import parse_tree
from cernis.promises import find_outcome_language
from cernis.report import report_json

A, P, U = Actor.AUTHOR, Actor.PLATFORM, Actor.UNKNOWN
OBS, ND = Status.OBSERVED, Status.NOT_DETERMINABLE
GENERIC_URL = "https://www.example.org/posts/a-generic-synthetic-post"
APP_URL = "https://app.example.com/post/42"
HTML = {"content-type": "text/html; charset=utf-8"}
GEO_CHECKS = ("peri.jsonld.article", "peri.dates", "peri.author", "peri.content.served")

Row = tuple[str, str, Status, bool, Actor]

FULLWIDTH_YEAR = "".join(chr(0xFF10 + int(digit)) for digit in "2026")
"""A year written in full-width digits, which Python reads as digits and ISO 8601 does not."""


def run(
    name: str, url: str = WORDPRESS_URL, site: SiteType | None = SiteType.WORDPRESS
) -> list[Finding]:
    """Run the four checks over a fixture, as the audit does.

    :param name: The fixture's name.
    :param url: The page's URL.
    :param site: The page's site type.
    :return: The findings.
    """
    body = fixture(name)
    receipt = receipt_for(body, url)
    page = parse_page(receipt, body)
    tree, _ = parse_tree(body, receipt.header("content-type"))
    article = read_article(tree, url, site)
    counter = itertools.count(1)
    return geo_findings(
        page,
        receipt,
        tree=tree,
        article=article,
        subject_url=url,
        site=site,
        new_id=lambda: f"f-{next(counter):03d}",
    )


def rows(findings: list[Finding]) -> list[Row]:
    """Reduce findings to rows.

    :param findings: The findings.
    :return: The rows, in order.
    """
    return [(f.check_id, f.target, f.status, f.defect, f.actor) for f in findings]


def summary(findings: list[Finding], check_id: str, target: str) -> str:
    """Return one finding's summary.

    :param findings: The findings.
    :param check_id: The check.
    :param target: The target.
    :return: The summary.
    """
    return next(f.summary for f in findings if f.check_id == check_id and f.target == target)


def recommend(findings: list[Finding], site: SiteType | None) -> list[Finding]:
    """Make the recommendations the audit would.

    :param findings: The findings.
    :param site: The page's site type.
    :return: The recommendations.
    """
    counter = itertools.count(900)
    return geo_recommendations(findings, site=site, new_id=lambda: f"f-{next(counter):03d}")


WP_ITEM = "the BlogPosting item in JSON-LD block 1 (@graph[1])"


def test_the_wordpress_graph_page() -> None:
    """An SEO plugin's @graph: every property present, every source agreeing, all AUTHOR."""
    findings = run("geo-wordpress")
    assert rows(findings) == [
        ("peri.jsonld.article", "headline", OBS, False, A),
        ("peri.jsonld.article", "author", OBS, False, A),
        ("peri.jsonld.article", "datePublished", OBS, False, A),
        ("peri.jsonld.article", "dateModified", OBS, False, A),
        ("peri.jsonld.article", "image", OBS, False, A),
        ("peri.jsonld.article", "publisher", OBS, False, A),
        ("peri.dates", "json-ld datePublished", OBS, False, A),
        ("peri.dates", "json-ld dateModified", OBS, False, A),
        ("peri.dates", "article:published_time", OBS, False, A),
        ("peri.dates", "article:modified_time", OBS, False, A),
        ("peri.dates", "time elements in the article body", OBS, False, A),
        ("peri.dates", "agreement", OBS, False, A),
        ("peri.author", "meta author", OBS, False, A),
        ("peri.author", "json-ld author", OBS, False, A),
        ("peri.author", "rel=author links", OBS, False, A),
        ("peri.author", "agreement", OBS, False, A),
        ("peri.content.served", "", OBS, False, A),
    ]
    assert summary(findings, "peri.jsonld.article", "headline") == (
        f'headline is present in {WP_ITEM}: "Notes on Synthetic Dates".'
    )
    assert summary(findings, "peri.jsonld.article", "author") == (
        f"author is present in {WP_ITEM}, naming Example Author (through its @id)."
    )
    assert summary(findings, "peri.jsonld.article", "datePublished") == (
        f"datePublished is present in {WP_ITEM}: 2026-10-20T12:00:00+00:00."
    )
    assert summary(findings, "peri.jsonld.article", "image") == (
        f"image is present in {WP_ITEM}: "
        "https://blog.example.com/wp-content/uploads/2026/10/dates.png."
    )
    assert summary(findings, "peri.jsonld.article", "publisher") == (
        f"publisher is present in {WP_ITEM}, naming Example Blog (through its @id)."
    )
    assert summary(findings, "peri.dates", "article:published_time") == (
        "article:published_time is 2026-10-20T12:00:00+00:00 (2026-10-20 in UTC)."
    )
    assert summary(findings, "peri.dates", "time elements in the article body") == (
        "The article body has 3 time elements with a datetime: "
        "2026-10-20T05:00:00-07:00 (published; 2026-10-20 in UTC), "
        "2026-10-25 (modified; 2026-10-25 as written, with no time zone), and "
        "2026-09-30 (neither a published nor an updated class, so not compared)."
    )
    assert summary(findings, "peri.dates", "agreement") == (
        "The published dates agree: 3 values give 2026-10-20 (JSON-LD datePublished, "
        "article:published_time, time element 1 in the article body). "
        "The modified dates agree: 3 values give 2026-10-25 (JSON-LD dateModified, "
        "article:modified_time, time element 2 in the article body). "
        "Dates are compared as days in UTC; a value with no time zone is taken as written."
    )
    assert summary(findings, "peri.author", "agreement") == (
        "The author names agree: 3 sources name Example Author (the author meta tag, "
        "JSON-LD author, rel=author links). Names are compared after Unicode NFC, "
        "whitespace, and case-folding; visible bylines are not read."
    )
    assert summary(findings, "peri.content.served", "") == (
        "The article body found by the wordpress.entry extractor has 36 words in the HTML "
        "as served, before any script runs."
    )
    assert recommend(findings, SiteType.WORDPRESS) == []


def test_the_dev_page_takes_its_json_ld_actor_from_the_control_file() -> None:
    """DEV's json-ld is UNKNOWN in head_fields.toml, so every JSON-LD fact is UNKNOWN.

    How the page is served stays PLATFORM; nothing is missing, so no recommendation.
    """
    findings = run("geo-dev", url=DEV_URL, site=SiteType.DEV)
    assert rows(findings) == [
        ("peri.jsonld.article", "headline", OBS, False, U),
        ("peri.jsonld.article", "author", OBS, False, U),
        ("peri.jsonld.article", "datePublished", OBS, False, U),
        ("peri.jsonld.article", "dateModified", OBS, False, U),
        ("peri.jsonld.article", "image", OBS, False, U),
        ("peri.jsonld.article", "publisher", OBS, False, U),
        ("peri.dates", "json-ld datePublished", OBS, False, U),
        ("peri.dates", "json-ld dateModified", OBS, False, U),
        ("peri.dates", "agreement", OBS, False, U),
        ("peri.author", "json-ld author", OBS, False, U),
        ("peri.author", "agreement", OBS, False, U),
        ("peri.content.served", "", OBS, False, P),
    ]
    assert summary(findings, "peri.jsonld.article", "image") == (
        "image is present in the Article item in JSON-LD block 1: "
        "https://media.dev.example/cover/1080.png, https://media.dev.example/cover/1280.png."
    )
    # The header's <time> is outside #article-body, so the body has none.
    assert summary(findings, "peri.dates", "agreement").startswith(
        "One source states a published date: JSON-LD datePublished (2026-10-21); "
        "there is nothing to compare it with."
    )
    assert recommend(findings, SiteType.DEV) == []


def test_a_generic_page_is_unknown_and_reads_its_main() -> None:
    """No site type: UNKNOWN actors and conditional recommendations.

    Session 11: the generic extractor's body rule finds the page's single <main>
    (57 words, counted independently from the fixture), so the body questions are
    answered; before, they were open.
    """
    findings = run("geo-generic", url=GENERIC_URL, site=None)
    assert rows(findings) == [
        ("peri.jsonld.article", "headline", OBS, False, U),
        ("peri.jsonld.article", "author", OBS, False, U),
        ("peri.jsonld.article", "datePublished", OBS, False, U),
        ("peri.jsonld.article", "dateModified", OBS, False, U),
        ("peri.jsonld.article", "image", OBS, False, U),
        ("peri.jsonld.article", "publisher", OBS, False, U),
        ("peri.dates", "json-ld datePublished", OBS, False, U),
        ("peri.dates", "agreement", OBS, False, U),
        ("peri.author", "meta author", OBS, False, U),
        ("peri.author", "json-ld author", OBS, False, U),
        ("peri.author", "agreement", OBS, False, U),
        ("peri.content.served", "", OBS, False, U),
    ]
    assert summary(findings, "peri.jsonld.article", "author") == (
        "author is present in the BlogPosting item in JSON-LD block 1 ([1]), naming "
        "Example Author (given as text, not as a Person or Organization)."
    )
    assert summary(findings, "peri.jsonld.article", "image") == (
        "image is absent from the BlogPosting item in JSON-LD block 1 ([1])."
    )
    served = next(f for f in findings if f.check_id == "peri.content.served")
    assert served.summary == (
        "The article body found by the generic extractor has 57 words in the HTML as "
        "served, before any script runs."
    )
    advice = recommend(findings, None)
    assert [(f.target, f.actor, f.based_on) for f in advice] == [
        ("peri.jsonld.article.add-property:dateModified", U, ("f-004",)),
        ("peri.jsonld.article.add-property:image", U, ("f-005",)),
    ]
    assert advice[1].summary.startswith("If you control the page's structured data, add image")


def test_a_page_with_no_structured_data() -> None:
    """No JSON-LD and no meta: one fact each, saying what was searched."""
    findings = run("geo-no-structured-data")
    assert rows(findings) == [
        ("peri.jsonld.article", "", OBS, False, A),
        ("peri.dates", "agreement", OBS, False, A),
        ("peri.author", "agreement", OBS, False, A),
        ("peri.content.served", "", OBS, False, A),
    ]
    assert summary(findings, "peri.jsonld.article", "") == (
        "The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or "
        "TechArticle item."
    )
    # The footer's <time class="published"> is outside .entry-content: not read.
    assert summary(findings, "peri.dates", "agreement") == (
        "The page states no published or modified date in any source Cernis reads: "
        "JSON-LD datePublished and dateModified, article:published_time, "
        "article:modified_time, and time elements in the article body."
    )
    assert summary(findings, "peri.author", "agreement") == (
        "The page names no author in any source Cernis reads: the author meta tag, "
        "article:author, JSON-LD author, and rel=author links. Visible bylines are not read."
    )
    searched = [e.searched_for for e in findings[1].evidence]
    assert all(searched)
    assert len(searched) == 5
    advice = recommend(findings, SiteType.WORDPRESS)
    assert [(f.target, f.actor, f.based_on) for f in advice] == [
        ("peri.jsonld.article.add-article", A, ("f-001",)),
        ("peri.author.add-author", A, ("f-003",)),
    ]
    assert advice[0].summary == (
        "Add Article or BlogPosting structured data to the page as a JSON-LD block, with "
        "headline, author (with a name), datePublished, dateModified, and image."
    )
    assert advice[0].rationale == (
        "Google Search Central's Article structured data documentation recommends Article, "
        "NewsArticle, or BlogPosting structured data for an article, with no required "
        "properties, and recommends author, dateModified, datePublished, headline, and image; "
        "the page's JSON-LD has no Article, BlogPosting, NewsArticle, or TechArticle item."
    )
    assert advice[1].summary == (
        "Add the article's author to its structured data, as author with a name (a Person or "
        "Organization) on its Article or BlogPosting item."
    )


@pytest.mark.parametrize(
    ("site", "actor", "conditional"),
    [(SiteType.OWNED, A, False), (SiteType.DEV, U, True), (None, U, True)],
)
def test_missing_structured_data_is_recommended_with_the_right_actor(
    site: SiteType | None, actor: Actor, conditional: bool
) -> None:
    """AUTHOR on owned pages; on DEV and with no site type, json-ld's UNKNOWN wording."""
    findings = run("geo-no-structured-data", site=site)
    advice = recommend(findings, site)
    assert [(f.target, f.actor) for f in advice] == [
        ("peri.jsonld.article.add-article", actor),
        ("peri.author.add-author", actor),
    ]
    assert all(f.summary.startswith("If ") is conditional for f in advice)


def test_malformed_dates_are_defects_only_in_the_structured_data() -> None:
    """A date that is not ISO 8601 is a peri.jsonld.article defect, never a peri.dates one."""
    findings = run("geo-bad-dates")
    assert rows(findings) == [
        ("peri.jsonld.article", "headline", OBS, False, A),
        ("peri.jsonld.article", "author", OBS, False, A),
        ("peri.jsonld.article", "datePublished", OBS, True, A),
        ("peri.jsonld.article", "dateModified", OBS, True, A),
        ("peri.jsonld.article", "image", OBS, False, A),
        ("peri.jsonld.article", "publisher", OBS, False, A),
        ("peri.dates", "json-ld datePublished", OBS, False, A),
        ("peri.dates", "json-ld dateModified", OBS, False, A),
        ("peri.dates", "article:published_time", OBS, False, A),
        ("peri.dates", "article:modified_time", OBS, False, A),
        ("peri.dates", "agreement", OBS, False, A),
        ("peri.author", "json-ld author", OBS, False, A),
        ("peri.author", "agreement", OBS, False, A),
        ("peri.content.served", "", OBS, False, A),
    ]
    assert summary(findings, "peri.jsonld.article", "datePublished") == (
        'datePublished is present in the NewsArticle item in JSON-LD block 1, but "20/10/2026" '
        "is not an ISO 8601 date or date-time, as schema.org's Date and DateTime types require."
    )
    assert summary(findings, "peri.jsonld.article", "headline") == (
        "headline is present in the NewsArticle item in JSON-LD block 1, but empty."
    )
    assert summary(findings, "peri.jsonld.article", "author") == (
        "author is present in the NewsArticle item in JSON-LD block 1, but gives no name."
    )
    assert summary(findings, "peri.dates", "agreement") == (
        "One source states a published date: article:published_time (2026-10-20); there is "
        "nothing to compare it with. No source states a modified date that can be compared. "
        "Not compared, as not ISO 8601: JSON-LD datePublished, JSON-LD dateModified, "
        "article:modified_time. Dates are compared as days in UTC; a value with no time zone "
        "is taken as written."
    )
    advice = recommend(findings, SiteType.WORDPRESS)
    # The author is nameless and named nowhere else, so peri.author's one
    # recommendation stands in for add-property:author (no duplicate).
    assert [f.target for f in advice] == [
        "peri.jsonld.article.add-property:headline",
        "peri.jsonld.article.fix-date:datePublished",
        "peri.jsonld.article.fix-date:dateModified",
        "peri.jsonld.article.add-property:image",
        "peri.author.add-author",
    ]
    assert all(f.actor is A for f in advice)


def test_dates_that_disagree_name_the_sources() -> None:
    """An offset moves a date to its UTC day; values on other days are named, with zones."""
    findings = run("geo-dates-disagree")
    assert summary(findings, "peri.dates", "article:published_time") == (
        "article:published_time is 2026-10-21T01:30:00+02:00 (2026-10-20 in UTC)."
    )
    assert summary(findings, "peri.dates", "agreement") == (
        "The published dates name different days: 2026-10-20 from JSON-LD datePublished and "
        "article:published_time; 2026-10-22 from time element 1 in the article body. At least "
        "one has no time zone, so they may name the same local day. "
        "The modified dates disagree: 2026-10-25 from JSON-LD dateModified; 2026-10-26 from "
        "article:modified_time. Dates are compared as days in UTC; a value with no time "
        "zone is taken as written."
    )
    agreement = next(f for f in findings if f.target == "agreement" and f.check_id == "peri.dates")
    assert agreement.defect is False
    # TechArticle counts as an article type.
    assert ("peri.jsonld.article", "headline", OBS, False, A) in rows(findings)


def test_authors_that_disagree_name_the_sources() -> None:
    """Normalization makes two spellings one name; a different set of names is a fact."""
    findings = run("geo-authors-disagree")
    assert [r for r in rows(findings) if r[0] == "peri.author"] == [
        ("peri.author", "meta author", OBS, False, A),
        ("peri.author", "article:author", OBS, False, A),
        ("peri.author", "json-ld author", OBS, False, A),
        ("peri.author", "rel=author links", OBS, False, A),
        ("peri.author", "agreement", OBS, False, A),
    ]
    assert summary(findings, "peri.author", "article:author") == (
        "article:author is https://blog.example.com/author/example/, a URL rather than a "
        "name, so it is not compared."
    )
    assert summary(findings, "peri.author", "rel=author links") == (
        "The page has 2 rel=author links: a link element to "
        "https://blog.example.com/humans.txt, which gives no name; an a element "
        "naming Someone Else (https://blog.example.com/author/someone/)."
    )
    assert summary(findings, "peri.author", "agreement") == (
        "The sources name different authors: the author meta tag names Example Author; "
        "JSON-LD author names example AUTHOR and Second Writer; rel=author links name "
        "Someone Else. Names are compared after Unicode NFC, whitespace, and case-folding; "
        "visible bylines are not read."
    )


def test_an_app_shell_requires_rendering() -> None:
    """No body, few words, and scripts: REQUIRES_RENDERING, with what was counted."""
    findings = run("app-shell", url=APP_URL, site=None)
    served = next(f for f in findings if f.check_id == "peri.content.served")
    assert (served.status, served.reason_code, served.actor) == (
        ND,
        ReasonCode.REQUIRES_RENDERING,
        U,
    )
    assert [e.observed for e in served.evidence] == [
        "0 words of visible text in <body>, and 2 script elements"
    ]


def test_a_shell_page_declared_wordpress_also_requires_rendering() -> None:
    """When the WordPress extractor finds no body on a shell page, REQUIRES_RENDERING wins."""
    findings = run("app-shell")
    served = next(f for f in findings if f.check_id == "peri.content.served")
    assert (served.reason_code, served.actor) == (ReasonCode.REQUIRES_RENDERING, A)


def test_no_body_on_a_page_that_is_not_a_shell_is_ambiguous() -> None:
    """A WordPress extractor that matches nothing on a full page gives its own reason."""
    findings = run("geo-generic")
    served = next(f for f in findings if f.check_id == "peri.content.served")
    assert served.reason_code is ReasonCode.AMBIGUOUS
    assert "no element matches" in served.summary


@pytest.mark.parametrize(
    ("text", "valid"),
    [
        ("2026-10-20", True),
        ("2026-10-20T12:00:00Z", True),
        ("2026-10-20T12:00:00+00:00", True),
        ("2026-10-20T12:00:00.123-07:00", True),
        ("2026-10-20T12:00", True),
        ("2026-10-20T12:00:00", True),
        ("20/10/2026", False),
        ("2026-13-01", False),
        ("2026-02-30", False),
        ("2026-10-20 12:00:00", False),
        ("2026-10-20T25:00:00Z", False),
        ("2026-10-20T12:00:00+25:00", False),
        ("last Tuesday", False),
        ("", False),
    ],
)
def test_iso_dates(text: str, valid: bool) -> None:
    """schema.org's Date and DateTime forms parse; anything else does not."""
    assert (iso_date(text) is not None) is valid


def test_an_offset_moves_the_utc_day() -> None:
    """A date-time with an offset is compared on its day in UTC."""
    parsed = iso_date("2026-10-21T01:30:00+02:00")
    assert parsed is not None
    assert (str(parsed.day), parsed.zoned) == ("2026-10-20", True)


@pytest.mark.parametrize(
    ("name", "url", "site"),
    [
        ("geo-wordpress", WORDPRESS_URL, SiteType.WORDPRESS),
        ("geo-dev", DEV_URL, SiteType.DEV),
        ("geo-generic", GENERIC_URL, None),
        ("geo-bad-dates", WORDPRESS_URL, SiteType.WORDPRESS),
        ("geo-bad-dates", WORDPRESS_URL, None),
        ("geo-no-structured-data", WORDPRESS_URL, SiteType.OWNED),
        ("geo-no-structured-data", DEV_URL, SiteType.DEV),
        ("geo-bad-dates", DEV_URL, SiteType.DEV),
        ("geo-generic", DEV_URL, SiteType.DEV),
    ],
)
def test_no_recommendation_makes_a_promise(name: str, url: str, site: SiteType | None) -> None:
    """Every recommendation the checks lead to passes the no-promise test, in both wordings."""
    findings = run(name, url=url, site=site)
    advice_list = recommend(findings, site)
    if site is SiteType.DEV and name != "geo-dev":
        assert advice_list, "these DEV cases lead to DEV-worded recommendations"
    for advice in advice_list:
        assert find_outcome_language(advice.summary) == ()
        assert find_outcome_language(advice.rationale or "") == ()
    for finding in findings:
        assert finding.check_id in GEO_CHECKS
        assert find_outcome_language(finding.summary) == ()


def test_a_run_with_the_new_recommendations_holds_c4(tmp_path: Path) -> None:
    """Recommendations resting on facts still rest on OBSERVED findings of their run (C-4)."""
    site = Site()
    site.add(WORDPRESS_URL, respond(200, fixture("geo-bad-dates"), HTML))
    run = audit(
        [Target(url=WORDPRESS_URL, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=lambda: datetime(2026, 12, 1, 12, 0, tzinfo=UTC),
    )
    advice = [f for f in run.findings if f.status is Status.RECOMMENDATION]
    assert len(advice) == 5
    records = json.loads(report_json(run))["findings"]
    result = evaluate_findings(run.id, records)
    assert result.held, [v for rule in result.rules for v in rule.violations]


# --- The Session 9 audit's accepted findings (aud_oFBFT7QtDC), each tested first. ---


def run_html(
    html: str, url: str = WORDPRESS_URL, site: SiteType | None = SiteType.WORDPRESS
) -> list[Finding]:
    """Run the four checks over a page given inline.

    :param html: The page.
    :param url: The page's URL.
    :param site: The page's site type.
    :return: The findings.
    """
    body = html.encode("utf-8")
    receipt = receipt_for(body, url)
    page = parse_page(receipt, body)
    tree, _ = parse_tree(body, receipt.header("content-type"))
    counter = itertools.count(1)
    return geo_findings(
        page,
        receipt,
        tree=tree,
        article=read_article(tree, url, site),
        subject_url=url,
        site=site,
        new_id=lambda: f"f-{next(counter):03d}",
    )


def jsonld_page(data: str, body: str = "<p>Text.</p>") -> str:
    """Write a WordPress-shaped page with one JSON-LD block.

    :param data: The block's JSON.
    :param body: The entry content.
    :return: The page.
    """
    return (
        f"<html><head><script type='application/ld+json'>{data}</script></head><body>"
        f"<div class='entry-content'>{body}</div></body></html>"
    )


def finding(findings: list[Finding], check_id: str, target: str) -> Finding:
    """Return one finding.

    :param findings: The findings.
    :param check_id: The check.
    :param target: The target.
    :return: The finding.
    """
    return next(f for f in findings if f.check_id == check_id and f.target == target)


@pytest.mark.parametrize("text", ["9999-12-31T23:00:00-05:00", "0001-01-01T00:00:00+01:00"])
def test_a_date_at_the_edge_of_the_calendar_does_not_crash(text: str) -> None:
    """An offset that moves a date past Python's range is valid ISO 8601, not comparable."""
    found = iso_date(text)
    assert found is not None
    assert found.day is None


@pytest.mark.parametrize(
    "text",
    [
        "2026",
        "2026-10",
        "2026-293",
        "2026-W43",
        "2026-W43-2",
        "20261020",
        "20261020T123000Z",
        "-0001-12-31",
        "+12026-10-20",
        "0000-01-01",
        "2026-10-20T24:00:00Z",
        "2026-12-31T23:59:60Z",
        "2026-10-20T12Z",
        "2026-10-20T12:00:00+0530",
    ],
)
def test_other_iso_8601_forms_are_not_defects(text: str) -> None:
    """Reduced, ordinal, week, basic, expanded, and edge forms are ISO 8601."""
    assert iso_date(text) is not None
    findings = run_html(jsonld_page('{"@type":"Article","datePublished":"' + text + '"}'))
    assert finding(findings, "peri.jsonld.article", "datePublished").defect is False


@pytest.mark.parametrize(
    "text",
    [
        FULLWIDTH_YEAR + "-10-20",
        "2026-1-5",
        "2026-02-29",
        "2026-W54",
        "2026-367",
        "2026-10-20T12:60",
        "2026-10-20T24:30:00Z",
    ],
)
def test_values_that_are_not_iso_8601_are_still_defects(text: str) -> None:
    """Non-ASCII digits, missing zeros, and impossible dates or times are not ISO 8601."""
    assert iso_date(text) is None


def test_a_json_ld_value_object_is_read_as_its_value() -> None:
    """{"@value": ...} is how JSON-LD writes a typed value."""
    data = '{"@type":"Article","datePublished":{"@value":"2026-10-20","@type":"Date"}}'
    findings = run_html(jsonld_page(data))
    published = finding(findings, "peri.jsonld.article", "datePublished")
    assert published.defect is False
    assert published.summary.endswith(": 2026-10-20.")
    assert finding(findings, "peri.dates", "json-ld datePublished").summary.startswith(
        "JSON-LD datePublished is 2026-10-20 (2026-10-20 as written"
    )


@pytest.mark.parametrize(
    ("declared", "found"),
    [
        ('"schema:BlogPosting"', True),
        ('"https://schema.org/NewsArticle"', True),
        ('"http://www.schema.org/Article"', True),
        ('"https://vocab.example.org/Article"', False),
        ('"ex:Article"', False),
    ],
)
def test_article_types_are_schema_org_types(declared: str, found: bool) -> None:
    """A compact schema: name or a schema.org IRI counts; another vocabulary's does not."""
    findings = run_html(jsonld_page('{"@type":' + declared + ',"headline":"H"}'))
    targets = {f.target for f in findings if f.check_id == "peri.jsonld.article"}
    assert ("headline" in targets) is found
    assert ("" in targets) is not found


def test_a_graph_given_as_one_object_is_read() -> None:
    """JSON-LD allows @graph to hold a single node object."""
    data = '{"@graph":{"@type":"BlogPosting","headline":"One node"}}'
    findings = run_html(jsonld_page(data))
    assert finding(findings, "peri.jsonld.article", "headline").summary == (
        'headline is present in the BlogPosting item in JSON-LD block 1 (@graph): "One node".'
    )


def test_an_id_is_named_from_any_node_that_names_it() -> None:
    """A first node with the @id but no name does not hide a later one with the name."""
    data = (
        '{"@graph":[{"@type":"BlogPosting","author":{"@id":"#p"}},'
        '{"@id":"#p","url":"https://blog.example.com/a"},{"@id":"#p","name":"Example Author"}]}'
    )
    findings = run_html(jsonld_page(data))
    summary_text = finding(findings, "peri.jsonld.article", "author").summary
    assert "naming Example Author (through its @id)" in summary_text


def test_unparsed_blocks_leave_the_article_question_to_the_parsed_ones() -> None:
    """With a block that did not parse, no add-article recommendation is made."""
    html = (
        "<html><head><script type='application/ld+json'>{not json</script>"
        '<script type=\'application/ld+json\'>{"@type":"WebPage"}</script></head>'
        "<body><div class='entry-content'><p>Text.</p></div></body></html>"
    )
    findings = run_html(html)
    assert finding(findings, "peri.jsonld.article", "").summary == (
        "None of the page's 1 parsed JSON-LD block has an Article, BlogPosting, NewsArticle, "
        "or TechArticle item; its items declare: WebPage. 1 block did not parse, so it was "
        "not searched."
    )
    targets = [f.target for f in recommend(findings, SiteType.WORDPRESS)]
    assert "peri.jsonld.article.add-article" not in targets


def test_each_article_items_authors_are_their_own_source() -> None:
    """Two items naming Alice and Bob do not agree with a page naming both."""
    html = (
        "<html><head><meta name='author' content='Alice and Bob'>"
        '<script type=\'application/ld+json\'>[{"@type":"Article","author":"Alice"},'
        '{"@type":"Article","author":"Bob"}]</script></head>'
        "<body><div class='entry-content'><p>Text.</p></div></body></html>"
    )
    agreement = finding(run_html(html), "peri.author", "agreement")
    assert agreement.summary.startswith(
        "The sources name different authors: the author meta tag names Alice and Bob; "
        "JSON-LD author names Alice; JSON-LD author (item 2) names Bob."
    )


def test_a_url_is_never_compared_as_a_name() -> None:
    """A URL as a JSON-LD author, meta author, or link text is reported, not compared."""
    html = (
        "<html><head><meta name='author' content='https://blog.example.com/about'>"
        '<script type=\'application/ld+json\'>{"@type":"Article","author":'
        '"https://blog.example.com/jane"}</script></head><body>'
        "<a rel='author' href='/x'>https://blog.example.com/x</a>"
        "<div class='entry-content'><p>Text.</p></div></body></html>"
    )
    assert finding(run_html(html), "peri.author", "agreement").summary.startswith(NO_AUTHOR)


def test_names_that_differ_only_in_case_and_normalization_agree() -> None:
    """NFC and case-folding make a composed and a decomposed spelling one name."""
    html = (
        "<html><head><meta name='author' content='Ren\u00e9 \u00d8'>"
        '<script type=\'application/ld+json\'>{"@type":"Article","author":'
        '{"name":"RENE\u0301 \u00f8"}}</script></head>'
        "<body><div class='entry-content'><p>Text.</p></div></body></html>"
    )
    assert finding(run_html(html), "peri.author", "agreement").summary.startswith(
        "The author names agree: 2 sources name"
    )


def test_a_time_element_with_both_roles_counts_for_both() -> None:
    """WordPress themes write class="entry-date published updated"."""
    body = "<time class='entry-date published updated' datetime='2026-10-20T12:00:00Z'>x</time>"
    html = (
        "<html><head><meta property='article:modified_time' content='2026-10-20T12:00:00Z'>"
        f"</head><body><div class='entry-content'>{body}</div></body></html>"
    )
    agreement = finding(run_html(html), "peri.dates", "agreement")
    assert "The modified dates agree: 2 values give 2026-10-20" in agreement.summary


def test_a_time_element_with_no_role_is_not_called_not_iso_8601() -> None:
    """A duration in a <time> with no role is reported, never listed as a bad date."""
    html = (
        "<html><head></head><body><div class='entry-content'>"
        "<time datetime='PT1H'>an hour</time></div></body></html>"
    )
    agreement = finding(run_html(html), "peri.dates", "agreement")
    assert "Not compared, as not ISO 8601" not in agreement.summary


def test_a_value_without_a_time_zone_is_not_said_to_disagree() -> None:
    """Different days with a zoneless value involved may name one local day."""
    html = (
        "<html><head>"
        "<meta property='article:published_time' content='2026-10-20T23:30:00-07:00'>"
        '<script type=\'application/ld+json\'>{"@type":"Article","datePublished":'
        "\"2026-10-20\"}</script></head><body><div class='entry-content'><p>x</p></div>"
        "</body></html>"
    )
    agreement = finding(run_html(html), "peri.dates", "agreement")
    assert agreement.summary.startswith(
        "The published dates name different days: 2026-10-20 from JSON-LD datePublished; "
        "2026-10-21 from article:published_time. At least one has no time zone, so they "
        "may name the same local day."
    )


def test_punctuation_is_not_counted_as_a_word() -> None:
    """Punctuation after an inline element is not a word."""
    findings = run("geo-wordpress")
    assert finding(findings, "peri.content.served", "").summary == (
        "The article body found by the wordpress.entry extractor has 36 words in the HTML "
        "as served, before any script runs."
    )


def test_data_scripts_do_not_make_an_app_shell() -> None:
    """A JSON data script is not one that builds content."""
    html = (
        "<html><head><script type='application/json'>{}</script></head>"
        "<body><div id='root'></div></body></html>"
    )
    served = finding(run_html(html, url=APP_URL, site=None), "peri.content.served", "")
    # Session 11: the generic extractor searches, so no body is AMBIGUOUS with its reason.
    assert served.reason_code is ReasonCode.AMBIGUOUS
    assert "no <article>, <main>, or h-entry" in served.summary


def test_the_app_shell_summary_states_counts_not_a_cause() -> None:
    """The finding says what was counted and that Cernis runs no scripts."""
    served = finding(run("app-shell", url=APP_URL, site=None), "peri.content.served", "")
    assert served.summary == (
        "How many words of the article are in the HTML as served is not determinable: no "
        "article body was found, and the page has 0 words of visible text in <body> and 2 "
        "scripts, as a JavaScript app shell has; Cernis does not run scripts."
    )


def test_the_author_recommendation_names_the_item_that_exists() -> None:
    """With a NewsArticle item and no author anywhere, the advice names that item."""
    advice = recommend(run("geo-bad-dates"), SiteType.WORDPRESS)
    author = next(f for f in advice if f.target == "peri.author.add-author")
    assert author.summary == (
        "Add the article's author to its structured data, as author with a name (a Person or "
        "Organization) on its NewsArticle item (JSON-LD block 1)."
    )


def test_a_fix_date_recommendation_does_not_repeat_the_page_value() -> None:
    """The bad value stays in the evidence; the advice never quotes page text."""
    advice = recommend(run("geo-bad-dates"), SiteType.WORDPRESS)
    fix = next(f for f in advice if f.target == "peri.jsonld.article.fix-date:datePublished")
    assert "20/10/2026" not in fix.summary
    assert "20/10/2026" not in (fix.rationale or "")


def test_a_name_ending_like_a_state_does_not_change_the_advice() -> None:
    """An author named "X, but empty" makes the summary end ", but empty.": still a name."""
    data = '{"@type":"Article","headline":"H","author":{"name":"X, but empty"}}'
    targets = [f.target for f in recommend(run_html(jsonld_page(data)), SiteType.WORDPRESS)]
    assert "peri.jsonld.article.add-property:author" not in targets
