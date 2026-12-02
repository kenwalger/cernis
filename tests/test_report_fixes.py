"""Tests for Session 14's report fixes, in both reports for people, and ``--expanded``.

Every page is synthetic.
"""

import re
from dataclasses import replace
from html.parser import HTMLParser
from pathlib import Path

import pytest
from fetch_support import Site, make_fetcher, respond
from test_fail_on import COPY, PAGE, two_canonicals
from test_html_report import PAGE as SINGLE
from test_html_report import clock
from test_reports import golden_run

from cernis.audit import Target, audit
from cernis.cli import main
from cernis.model import Run, Status
from cernis.report import report_html, report_markdown
from cernis.report.actionable import actionable, fail_on_met
from cernis.report.layout import TARGET_TABLES
from cernis.store import LedgerStatus, StoreTip

ARTICLE_ONLY = (
    "Cernis audits each URL as an article. On pages that aren't articles, such as a home "
    "page, article recommendations may not apply."
)


class Tags(HTMLParser):
    """Collect start tags, and the text outside evidence lists."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str | None]]] = []
        self.text: list[str] = []
        self._evidence_depth = 0
        self._stack: list[bool] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Record a start tag, and whether it opens an evidence list.

        :param tag: The tag.
        :param attrs: Its attributes.
        """
        found = dict(attrs)
        self.tags.append((tag, found))
        evidence = "evidence" in (found.get("class") or "").split()
        self._stack.append(evidence)
        self._evidence_depth += evidence

    def handle_endtag(self, tag: str) -> None:
        """Close the innermost element.

        :param tag: The tag.
        """
        if self._stack:
            self._evidence_depth -= self._stack.pop()

    def handle_data(self, data: str) -> None:
        """Keep text outside evidence lists.

        :param data: The text.
        """
        if not self._evidence_depth:
            self.text.append(data)


def tags(text: str) -> Tags:
    """Parse an HTML report.

    :param text: The report.
    :return: Its tags and text.
    """
    found = Tags()
    found.feed(text)
    return found


def one_problem(tmp_path: Path) -> Run:
    """Keep only one AUTHOR defect and the recommendation based on it.

    :param tmp_path: The cache directory.
    :return: The run.
    """
    run = golden_run(tmp_path)
    recommendation = next(
        f
        for f in run.findings
        if f.status is Status.RECOMMENDATION and f.check_id == "epi.links.resolve"
    )
    (ref,) = recommendation.based_on
    defect = next(f for f in run.findings if f.id == ref)
    return replace(run, findings=(defect, recommendation))


# 1. A recommendation and the observation behind it are one item


def test_a_defect_and_its_recommendation_are_one_item(tmp_path: Path) -> None:
    """The heading counts 1; the defect's summary is shown once, inside the recommendation."""
    run = one_problem(tmp_path)
    defect, recommendation = run.findings
    html = report_html(run)
    act_html = html[html.index('id="actionable"') : html.index('id="findings"')]
    markdown = report_markdown(run)
    act_md = markdown[markdown.index("## What you can act on") : markdown.index("## Observed")]

    assert "What you can act on (1)" in act_html
    assert act_html.count('class="act-item"') == 1
    assert act_html.count(defect.summary) == 1
    assert "## What you can act on (1)" in act_md
    assert act_md.count(defect.summary) == 1
    assert act_md.index(recommendation.summary) < act_md.index(defect.summary)


def test_author_actionable_keeps_its_meaning(tmp_path: Path) -> None:
    """--fail-on author-actionable reads the same set of findings, whatever the display."""
    run = one_problem(tmp_path)

    assert len(actionable(run)) == 2
    assert fail_on_met(run, "author-actionable")


def test_a_defect_with_no_recommendation_stays_its_own_item(tmp_path: Path) -> None:
    """With its recommendation gone, the defect alone is the one item."""
    run = one_problem(tmp_path)
    run = replace(run, findings=run.findings[:1])

    html = report_html(run)

    assert "What you can act on (1)" in html
    assert "## What you can act on (1)" in report_markdown(run)


# 2. No Markdown in HTML text


def test_no_backtick_reaches_the_html_text(tmp_path: Path) -> None:
    """The assumed note's --site-type is a <code>, not `--site-type`."""
    site = Site()
    body = b"<title>T</title><article>x</article>"
    site.add(SINGLE, respond(200, body, {"content-type": "text/html"}))
    run = audit([Target(url=SINGLE)], make_fetcher(site, tmp_path, min_interval=0), now=clock())
    assert any(s.assumed for s in run.sites)

    found = tags(report_html(run))

    assert "`" not in "".join(found.text)
    assert "<code>--site-type</code>" in report_html(run)


# 3. Per-target findings as tables


def test_robots_and_links_are_one_table_per_page(tmp_path: Path) -> None:
    """One table per check per page, a row per finding, each row keeping its anchor."""
    run = golden_run(tmp_path)
    html = report_html(run)
    found = tags(html)
    tables = [a for t, a in found.tags if t == "table" and a.get("data-check")]
    rows = [a for t, a in found.tags if t == "tr" and a.get("data-finding")]

    for table in TARGET_TABLES:
        rows_of = [f for f in run.findings if f.check_id == table.check_id and table.takes(f)]
        pages = {f.subject_url for f in rows_of}
        assert pages
        assert sum(1 for a in tables if a["data-check"] == table.check_id) == len(pages)
    tabled = {a["data-finding"] for a in rows}
    robots = {f.id for f in run.findings if f.check_id == "epi.robots.access"}
    assert robots <= tabled
    for finding in run.findings:
        if finding.id in tabled:
            row_ids = [
                a for t, a in found.tags if t == "tr" and a.get("data-finding") == finding.id
            ]
            listed = f'<details id="{finding.id}"' in html
            assert listed or row_ids[0].get("id") == finding.id


def test_what_matters_is_also_a_full_finding(tmp_path: Path) -> None:
    """A tabled defect, blocked crawler, or not-determinable finding is listed in full too.

    Every other tabled finding is only its row, which then carries its anchor.
    """
    run = golden_run(tmp_path)
    html = report_html(run)
    found = tags(html)
    rows = {a["data-finding"]: a for t, a in found.tags if t == "tr" and a.get("data-finding")}

    assert rows
    for finding in run.findings:
        if finding.id not in rows:
            continue
        matters = (
            finding.defect
            or finding.status is Status.NOT_DETERMINABLE
            or " disallows " in finding.summary
        )
        listed = f'<details id="{finding.id}"' in html
        assert listed is bool(matters), finding.id
        assert (rows[finding.id].get("id") == finding.id) is not matters, finding.id


def test_markdown_has_the_same_tables(tmp_path: Path) -> None:
    """A Markdown table per check per page, headed by its columns."""
    run = golden_run(tmp_path)
    text = report_markdown(run)
    pages = {f.subject_url for f in run.findings if f.check_id == "epi.robots.access"}

    assert text.count("| Crawler | Operator | Access | Group | Rule | Finding |") == len(pages)
    assert "| Link | Outcome | Status | Finding |" in text


def test_the_counts_are_unchanged(tmp_path: Path) -> None:
    """Grouping changes how findings are shown, never how many each section counts."""
    run = golden_run(tmp_path)
    text = report_markdown(run)
    observed = sum(1 for f in run.findings if f.status is Status.OBSERVED) - 2

    assert f"## Observed ({observed})" in text


# 4. The ledger line names what its values are


def test_the_ledger_line_says_entry_and_hash(tmp_path: Path) -> None:
    """Entry 16129, hash a47ed...: the tip's sequence number and its entry hash."""
    run = golden_run(tmp_path)
    tip = StoreTip(sequence=16129, entry_hash="a47ed" + "0" * 59)
    ledger = LedgerStatus(recorded=True, tip=tip)
    line = f"Ledger: recorded, entry 16129, hash {tip.entry_hash}"

    assert line in report_markdown(run, ledger=ledger)
    assert line in report_html(run, ledger=ledger)


# 5. Every URL is audited as an article


def test_the_article_sentence_is_in_every_report(tmp_path: Path) -> None:
    """Once, in the Sites section, of both reports."""
    run = golden_run(tmp_path)
    html = report_html(run)
    sites = html[html.index('id="sites"') : html.index('id="summary"')]

    assert sites.count(ARTICLE_ONLY.replace("'", "&#x27;")) == 1
    assert report_markdown(run).count(ARTICLE_ONLY) == 1


# 6. A pair is headed by its original


def test_a_pair_heading_leads_with_the_original(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Pair: <original> and its copy at <copy>, in both sections of both reports."""
    two_canonicals(monkeypatch)
    common = ["--original", PAGE, "--copy", COPY, "--original-site", "wordpress"]
    common += ["--copy-site", "wordpress", "--cache-dir", str(tmp_path / "c")]
    common += ["--store", str(tmp_path / "s")]
    assert main(["pair", *common, "--output", str(tmp_path / "p.md")]) == 0
    assert main(["pair", *common, "--format", "html", "--output", str(tmp_path / "p.html")]) == 0
    markdown = (tmp_path / "p.md").read_text(encoding="utf-8")
    html = (tmp_path / "p.html").read_text(encoding="utf-8")

    heading = f"Pair: {PAGE} and its copy at {COPY}"
    assert markdown.count(f"### {heading}") >= 2
    headings = re.findall(r"<h3>Pair: (.*?)</h3>", html)
    assert len(headings) >= 2
    for found in headings:
        assert found.index(PAGE) < found.index(COPY)
        assert "and its copy at" in found


# --expanded


def test_expanded_opens_every_details(tmp_path: Path) -> None:
    """With the flag every <details> is open; without, only What you can act on is."""
    run = golden_run(tmp_path)
    plain = [a for t, a in tags(report_html(run)).tags if t == "details"]
    expanded = [a for t, a in tags(report_html(run, expanded=True)).tags if t == "details"]

    assert all("open" in a for a in expanded)
    assert [a.get("class") for a in plain if "open" in a] == ["actionable"]


def test_expanded_is_an_option_of_the_auditing_commands(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Audit --format html --expanded writes every finding open."""
    two_canonicals(monkeypatch)
    out = tmp_path / "r.html"
    argv = ["audit", PAGE, "--site-type", "wordpress", "--format", "html", "--expanded"]
    argv += ["--cache-dir", str(tmp_path / "c"), "--store", str(tmp_path / "s")]

    assert main([*argv, "--output", str(out)]) == 0
    details = [a for t, a in tags(out.read_text(encoding="utf-8")).tags if t == "details"]
    assert details
    assert all("open" in a for a in details)
