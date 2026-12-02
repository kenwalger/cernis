"""Tests for "What you can act on" (Session 13): the set, and its Markdown section.

Every page is synthetic.
"""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from fetch_support import Site, make_fetcher, respond
from parse_support import fixture
from test_reports import golden_run

from cernis.audit import Target, audit
from cernis.model import Actor, Run, Status
from cernis.parse import SiteType
from cernis.report import report_markdown
from cernis.report.actionable import ASSUMED_PAGES, NOTHING, actionable

HTML = {"content-type": "text/html; charset=utf-8"}
PAGE = "https://blog.example.com/two-canonicals/"


def clock() -> Callable[[], datetime]:
    """Return a clock that moves a second each read.

    :return: The clock.
    """
    moments = iter(
        datetime(2026, 12, 2, 12, 0, tzinfo=UTC) + timedelta(seconds=n) for n in range(999)
    )
    return lambda: next(moments)


def run_on(tmp_path: Path, site_type: SiteType | None, body: bytes | None = None) -> Run:
    """Audit the two-canonicals page (or a timeout) with a site type.

    :param tmp_path: The cache directory.
    :param site_type: The declared site type, or ``None``.
    :param body: The page's body; the two-canonicals fixture if ``None``.
    :return: The run.
    """
    site = Site()
    site.add(PAGE, respond(200, body or fixture("two-canonicals"), HTML))
    fetcher = make_fetcher(site, tmp_path, min_interval=0)
    return audit([Target(url=PAGE, site=site_type)], fetcher, now=clock())


def section(text: str) -> str:
    """Return the Markdown report's "What you can act on" section.

    :param text: The report.
    :return: The section, from its heading to the next ``## `` heading.
    """
    start = text.index("## What you can act on")
    end = text.index("\n## ", start + 1)
    return text[start:end]


def test_the_set_is_author_defects_and_author_recommendations(tmp_path: Path) -> None:
    """OBSERVED with defect and AUTHOR, and RECOMMENDATION with AUTHOR; nothing else."""
    result = golden_run(tmp_path)

    chosen = actionable(result)

    assert chosen
    for finding in chosen:
        assert finding.actor is Actor.AUTHOR
        assert (finding.status is Status.OBSERVED and finding.defect) or (
            finding.status is Status.RECOMMENDATION
        )
    expected = {
        f.id
        for f in result.findings
        if f.actor is Actor.AUTHOR
        and (f.status is Status.RECOMMENDATION or (f.status is Status.OBSERVED and f.defect))
    }
    assert {f.id for f in chosen} == expected


def test_unknown_and_platform_defects_are_not_in_the_set(tmp_path: Path) -> None:
    """A hosted page's template defects are UNKNOWN: not the author's to act on."""
    result = run_on(tmp_path, SiteType.HOSTED)

    assert any(f.defect for f in result.findings)
    assert not [
        f
        for f in actionable(result)
        if f.subject_url == PAGE and f.check_id.startswith("peri.canonical")
    ]


def test_the_markdown_section_comes_after_summary_and_site(tmp_path: Path) -> None:
    """Summary, Site, then What you can act on, then the full findings."""
    text = report_markdown(golden_run(tmp_path))

    order = [
        text.index(h) for h in ("## Summary", "## Site", "## What you can act on", "## Observed")
    ]
    assert order == sorted(order)


def test_each_item_shows_summary_check_evidence_and_what_a_recommendation_rests_on(
    tmp_path: Path,
) -> None:
    """A defect with its evidence; a recommendation with the observation it is based on."""
    result = golden_run(tmp_path)
    text = section(report_markdown(result))
    recommendation = next(f for f in actionable(result) if f.status is Status.RECOMMENDATION)
    base = next(f for f in result.findings if f.id == recommendation.based_on[0])
    defect = next(f for f in actionable(result) if f.status is Status.OBSERVED)

    assert recommendation.check_id in text
    assert "Based on:" in text
    assert base.summary.split(":")[0] in text
    assert defect.check_id in text
    assert "Evidence:" in text


def test_an_empty_set_says_so_and_nothing_more(tmp_path: Path) -> None:
    """A page Cernis could not read gives nothing to act on: one plain sentence."""
    site = Site()
    site.add(PAGE, httpx.ConnectTimeout("slow"))
    fetcher = make_fetcher(site, tmp_path, min_interval=0)
    result = audit([Target(url=PAGE, site=SiteType.WORDPRESS)], fetcher, now=clock())

    text = section(report_markdown(result))

    assert actionable(result) == ()
    assert text.strip() == f"## What you can act on (0)\n\n{NOTHING}"
    assert NOTHING == "Nothing here for you to act on."


@pytest.mark.parametrize("site_type", [None, SiteType.WORDPRESS])
def test_assumed_pages_are_said_once_at_the_top(tmp_path: Path, site_type: SiteType | None) -> None:
    """Pages assumed owned: one sentence at the top; declared: none."""
    text = section(report_markdown(run_on(tmp_path, site_type)))

    assert text.count(ASSUMED_PAGES) == (1 if site_type is None else 0)
    if site_type is None:
        assert text.split("\n\n")[1] == ASSUMED_PAGES
    assert ASSUMED_PAGES == "Some pages were assumed to be yours; declare them to confirm."
