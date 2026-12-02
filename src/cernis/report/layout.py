"""How the people-facing reports arrange a run (Session 13): shared by Markdown and HTML.

Both reports show each pair as one subject (the original, the copy, and the
pair check together), then every other page; a page in several pairs is
shown with the first. They take the report's title from the audited page.
Nothing here escapes text: each renderer escapes for its own format.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date

from cernis.model import Finding, Run, RunPair, Status

MISSING_SITES = "sites"
"""A stored run record has no site records (before Session 11)."""

MISSING_PLATFORM_SKIPS = "platform_skips"
"""A stored run record has no platform skips (before Session 11)."""

MISSING_SOURCE_RECEIPTS = "sources.receipt_ids"
"""A stored source's receipts were not kept (entry schema 1)."""

MISSING_SOURCE_NOTES = "sources.notes"
"""A stored source's notes were not kept (entry schema 1)."""

MISSING_SNAPSHOT_FIELDS = "snapshots"
"""Some stored snapshot fields predate the run (head fields, site type, platform)."""

MISSING_ANCHOR_CHECK = "anchor_status"
"""A stored run record does not say what the check before the run found."""

MISSING_ANCHOR_WRITTEN = "ledger.anchor"
"""Nothing in the store shows whether the anchor was written after the run."""


@dataclass(frozen=True, kw_only=True)
class Rendered:
    """How a report for people was rendered from the store (``cernis report``, Session 14).

    :param version: The Cernis version rendering it (the run keeps its own).
    :param on: The day it was rendered, in UTC.
    :param missing: What the stored run lacks (the ``MISSING_*`` names); each
        report states each where it would have been shown.
    """

    version: str
    on: date
    missing: tuple[str, ...] = ()

    def line(self) -> str:
        """Say how the report was made, for its header.

        :return: ``Rendered from the store by Cernis <version> on <date>.``
        """
        return f"Rendered from the store by Cernis {self.version} on {self.on.isoformat()}."

    def lacks(self, name: str) -> bool:
        """Tell whether the stored run lacks something.

        :param name: A ``MISSING_*`` name.
        :return: Whether it is missing.
        """
        return name in self.missing


def not_recorded(rendered: "Rendered | None", run: Run) -> list[str]:
    """Say what the Sites section would show but the stored run lacks.

    :param rendered: How the report was rendered, or ``None`` for a new run.
    :param run: The run.
    :return: One sentence per missing part the Sites section shows.
    """
    if rendered is None:
        return []
    when = f"this run was stored by Cernis {run.cernis_version}, before the store kept them"
    said: list[str] = []
    if rendered.lacks(MISSING_SITES):
        said.append(f"Site types: not recorded ({when}).")
    if rendered.lacks(MISSING_PLATFORM_SKIPS):
        said.append(f"Platform plugins skipped: not recorded ({when}).")
    return said


def ledger_gaps(rendered: "Rendered | None") -> str:
    """Say what the ledger line cannot, for a stored run that lacks it.

    :param rendered: How the report was rendered, or ``None`` for a new run.
    :return: Text to append to the ledger line, or ``""``.
    """
    if rendered is None:
        return ""
    gaps = []
    if rendered.lacks(MISSING_ANCHOR_CHECK):
        gaps.append("what the check before this run found is not recorded")
    if rendered.lacks(MISSING_ANCHOR_WRITTEN):
        gaps.append("whether the anchor was written after it is not recorded")
    return f" ({'; '.join(gaps)})" if gaps else ""


PAIR_CHECK = "epi.pair.canonical"
"""The pair check, whose findings are shown with their pair, not their page."""


@dataclass(frozen=True, kw_only=True)
class Part:
    """One part of a group: a page's findings, or a pair's pair-check findings.

    :param role: ``Original``, ``Copy``, or ``The pair`` in a pair; ``None``
        for a page on its own.
    :param subject: The subject whose findings the part shows.
    :param pair_check: Whether it shows that subject's pair-check findings
        rather than its page findings.
    """

    role: str | None
    subject: str
    pair_check: bool

    def holds(self, finding: Finding) -> bool:
        """Tell whether a finding belongs to this part.

        :param finding: The finding.
        :return: Whether it is about this part's subject and of its kind.
        """
        return (
            finding.subject_url == self.subject
            and (finding.check_id == PAIR_CHECK) is self.pair_check
        )


@dataclass(frozen=True, kw_only=True)
class Group:
    """A pair, or a page on its own.

    :param pair: The pair, or ``None`` for a page on its own.
    :param subject: The page, for a page on its own.
    :param parts: Its parts, in order.
    """

    pair: RunPair | None
    subject: str | None
    parts: tuple[Part, ...]


def page_groups(run: Run) -> list[Group]:
    """Arrange the subjects: each pair as one group, then the rest, one group each.

    :param run: The run.
    :return: The groups, in report order.
    """
    groups: list[Group] = []
    shown: set[str] = set()
    for pair in run.pairs:
        parts: list[Part] = []
        for role, url in (("Original", pair.original), ("Copy", pair.copy)):
            if url not in shown:
                parts.append(Part(role=role, subject=url, pair_check=False))
                shown.add(url)
        parts.append(Part(role="The pair", subject=pair.copy, pair_check=True))
        groups.append(Group(pair=pair, subject=None, parts=tuple(parts)))
    for subject in run.subjects:
        if subject not in shown:
            groups.append(
                Group(
                    pair=None,
                    subject=subject,
                    parts=(Part(role=None, subject=subject, pair_check=False),),
                )
            )
    return groups


def page_title(run: Run, subject: str) -> str | None:
    """Return a subject page's title, if it was read.

    :param run: The run.
    :param subject: The subject URL.
    :return: The title, whitespace collapsed, or ``None``.
    """
    for finding in run.findings:
        if (
            finding.check_id == "peri.title"
            and finding.status is Status.OBSERVED
            and finding.subject_url == subject
        ):
            observed = finding.evidence[0].observed
            if observed and observed.strip():
                return " ".join(observed.split())
    return None


def report_title(run: Run) -> str | None:
    """Return the audited page's title for the report's heading, if there is one.

    :param run: The run.
    :return: The title for one page, or one pair (the original's, else the
        copy's); else ``None``.
    """
    if len(run.subjects) == 1:
        return page_title(run, run.subjects[0])
    if len(run.pairs) == 1 and len(run.subjects) == 2:
        pair = run.pairs[0]
        return page_title(run, pair.original) or page_title(run, pair.copy)
    return None


PAIR_HEADING = "Pair: {original} and its copy at {copy}"
"""A pair's heading: the original first, since it is the article and the copy
points back to it (Session 14)."""

ARTICLE_ONLY = (
    "Cernis audits each URL as an article. On pages that aren't articles, such as a home "
    "page, article recommendations may not apply."
)
"""Said once in every report's Sites section: Cernis cannot tell which pages are
not articles, so it cannot say this only where it applies (Session 14)."""


@dataclass(frozen=True, kw_only=True)
class ActionItem:
    """One thing the author can act on: a recommendation with what it rests on, or a defect.

    :param lead: The recommendation, or an ``AUTHOR`` defect that no
        recommendation in the set rests on.
    :param basis: For a recommendation, the findings it is based on, in its
        order; empty for a defect.
    """

    lead: Finding
    basis: tuple[Finding, ...] = ()


def action_items(chosen: Sequence[Finding], by_id: Mapping[str, Finding]) -> list[ActionItem]:
    """Pair each recommendation with the observations behind it (Session 14).

    A defect a recommendation in the set rests on is shown inside that
    recommendation, not again on its own, so the count is the count of things
    to do. The set itself (:func:`cernis.report.actionable.actionable`, which
    ``--fail-on author-actionable`` reads) is unchanged.

    :param chosen: The findings the author can act on, in run order.
    :param by_id: Every finding in the run, by id.
    :return: The items, in the order of their leads.
    """
    covered = {
        ref
        for finding in chosen
        if finding.status is Status.RECOMMENDATION
        for ref in finding.based_on
    }
    items: list[ActionItem] = []
    for finding in chosen:
        if finding.status is Status.RECOMMENDATION:
            basis = tuple(by_id[ref] for ref in finding.based_on if ref in by_id)
            items.append(ActionItem(lead=finding, basis=basis))
        elif finding.id not in covered:
            items.append(ActionItem(lead=finding))
    return items


@dataclass(frozen=True, kw_only=True)
class TargetTable:
    """How one per-target check's findings are shown as a table, one row per target.

    Two checks emit one nearly identical finding per target and fill long
    reports (Session 14): a page's findings of such a check are shown as one
    table. A row that matters (a defect, not determinable, or what
    :attr:`matters` adds) is also listed in full in its status list.

    :param check_id: The check.
    :param title: What the table lists, for its caption.
    :param columns: The column headings, without the finding column.
    :param takes: Whether a finding of the check goes in the table.
    :param cells: A row's cells, from the finding as recorded.
    :param matters: Whether a row is also listed in full, beyond defects and
        not-determinable findings.
    """

    check_id: str
    title: str
    columns: tuple[str, ...]
    takes: Callable[[Finding], bool]
    cells: Callable[[Finding], tuple[str, ...]]
    matters: Callable[[Finding], bool]

    def is_listed(self, finding: Finding) -> bool:
        """Tell whether a tabled finding is also listed in full.

        :param finding: A finding in the table.
        :return: Whether it is a defect, not determinable, or otherwise matters.
        """
        return finding.defect or finding.status is Status.NOT_DETERMINABLE or self.matters(finding)


def _evidence_at(finding: Finding, location: str) -> str | None:
    """Find the value observed at an evidence location.

    :param finding: The finding.
    :param location: The location.
    :return: The observed value, or ``None``.
    """
    for item in finding.evidence:
        if item.location == location:
            return item.observed
    return None


def _robots_cells(finding: Finding) -> tuple[str, ...]:
    """Lay out one ``epi.robots.access`` finding: crawler, operator, access, group, rule.

    :param finding: The finding.
    :return: The cells.
    """
    token = finding.target
    named = re.search(rf"{re.escape(token)} \(([^)]*)\)", finding.summary)
    operator = "general crawlers" if token == "*" else (named.group(1) if named else "")
    if finding.status is Status.NOT_DETERMINABLE:
        code = finding.reason_code.value if finding.reason_code else ""
        return (token, operator, f"not determinable ({code})", "", "")
    access = "blocked" if " disallows " in finding.summary else "allowed"
    group, rule = "", ""
    for item in finding.evidence:
        if ", group for " in item.location:
            group = item.location.rsplit(", group for ", 1)[1]
            rule = item.observed if item.observed is not None else "no rule matches"
    if not group:
        answered = re.search(r"robots\.txt answered (\d+)", finding.summary)
        group = f"none (robots.txt answered {answered.group(1)})" if answered else ""
    return (token, operator, access, group, rule)


def _link_cells(finding: Finding) -> tuple[str, ...]:
    """Lay out one ``epi.links.resolve`` finding: the link, its outcome, its status.

    :param finding: The finding.
    :return: The cells.
    """
    if finding.status is Status.NOT_DETERMINABLE:
        code = finding.reason_code.value if finding.reason_code else ""
        return (finding.target, f"not answered ({code})", "not determinable")
    status = _evidence_at(finding, "HTTP status") or ""
    chain = _evidence_at(finding, "redirect chain")
    outcome = status if chain is None else f"{status}, after redirects to {chain.split(' -> ')[-1]}"
    if finding.defect:
        outcome += " (leads to no page)"
    return (finding.target, outcome, "observed")


def _robots_takes(finding: Finding) -> bool:
    """Tell whether an ``epi.robots.access`` finding is a crawler's row.

    :param finding: A finding of the check.
    :return: Whether it names a crawler.
    """
    return finding.status is not Status.RECOMMENDATION and bool(finding.target)


def _robots_matters(finding: Finding) -> bool:
    """Tell whether a crawler's row is also listed: when the crawler is blocked.

    :param finding: A crawler's finding.
    :return: Whether robots.txt disallows it.
    """
    return " disallows " in finding.summary


def _links_takes(finding: Finding) -> bool:
    """Tell whether an ``epi.links.resolve`` finding is one link's row.

    :param finding: A finding of the check.
    :return: Whether it is about one link (its target is the link).
    """
    return finding.status is not Status.RECOMMENDATION and finding.target.startswith(
        ("http://", "https://")
    )


def _never(finding: Finding) -> bool:
    """Add nothing to what is listed.

    :param finding: A finding.
    :return: ``False``.
    """
    return False


ROBOTS_TABLE = TargetTable(
    check_id="epi.robots.access",
    title="robots.txt, per crawler",
    columns=("Crawler", "Operator", "Access", "Group", "Rule"),
    takes=_robots_takes,
    cells=_robots_cells,
    matters=_robots_matters,
)
"""``epi.robots.access``: one row per crawler; a blocked crawler is also listed."""

LINKS_TABLE = TargetTable(
    check_id="epi.links.resolve",
    title="Links in the article, per link",
    columns=("Link", "Outcome", "Status"),
    takes=_links_takes,
    cells=_link_cells,
    matters=_never,
)
"""``epi.links.resolve``: one row per link checked; page-level findings stay listed."""

TARGET_TABLES: tuple[TargetTable, ...] = (ROBOTS_TABLE, LINKS_TABLE)
"""The per-target checks shown as tables, in report order. Another per-target
check joins by adding its :class:`TargetTable` here."""


def tables_for(findings: Sequence[Finding]) -> list[tuple[TargetTable, list[Finding]]]:
    """Gather one part's tabled findings, by table.

    :param findings: One part's findings, in run order.
    :return: Each table with at least one row, and its rows.
    """
    found: list[tuple[TargetTable, list[Finding]]] = []
    for table in TARGET_TABLES:
        rows = [f for f in findings if f.check_id == table.check_id and table.takes(f)]
        if rows:
            found.append((table, rows))
    return found


def table_only(findings: Sequence[Finding]) -> set[str]:
    """Name the findings shown only in a table, not also listed in full.

    :param findings: One part's findings.
    :return: Their ids.
    """
    return {f.id for table, rows in tables_for(findings) for f in rows if not table.is_listed(f)}
