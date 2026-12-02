"""The Markdown report, for people (DESIGN.md section 7).

The header names the run, the Cernis version, and the version of each check
used, then each subject and how it was read. After **Summary** and **Site**
comes **What you can act on** (Session 13, :mod:`cernis.report.actionable`):
the author's defects and recommendations, by page, with what each rests on and
its evidence; a plain sentence when there are none. Three sections follow,
each with a plain count and nothing else (principle 2): **Observed**,
**Recommendations**, and **Not determinable (non liquet)**. With more than
one subject, each section is split by subject.

- An observed finding shows ``DEFECT`` only when it is one, then the actor,
  the check id, and the target, then its summary and its evidence.
- A recommendation shows its action, ``Why:`` its rationale, and ``Based on:``
  each finding it rests on as that finding's check id and summary, never a
  bare id.
- Not-determinable findings that share a subject, a reason, and the same
  evidence (one page Cernis could not read) are shown together, listing
  each question.

Evidence values are shown in code spans, whitespace collapsed and cut at
:data:`MAX_VALUE` characters; the JSON report has them whole. Text taken
from a page is escaped so it cannot become Markdown or HTML.
"""

import re
from itertools import groupby
from typing import TYPE_CHECKING

from cernis.checks.registry import SITE_LEVEL
from cernis.model import ASSUMED_NOTE, Evidence, Finding, Run, SiteRecord, Snapshot, Status
from cernis.report.actionable import ASSUMED_PAGES, NOTHING, actionable, any_assumed
from cernis.report.json_report import author_defects, checks_in, section_counts
from cernis.report.layout import (
    ARTICLE_ONLY,
    MISSING_SOURCE_NOTES,
    MISSING_SOURCE_RECEIPTS,
    PAIR_CHECK,
    PAIR_HEADING,
    ActionItem,
    Rendered,
    TargetTable,
    action_items,
    ledger_gaps,
    not_recorded,
    page_groups,
    report_title,
    table_only,
    tables_for,
)

if TYPE_CHECKING:
    # The store imports the report's serializers; the status is only read here.
    from cernis.store.base import LedgerStatus

MAX_VALUE = 160
"""The most characters of an evidence value the Markdown report shows."""

_ESCAPE = re.compile(r"([\\`*<>\[\]])")


def escape(text: str) -> str:
    """Escape text so Markdown shows it as written.

    :param text: Text that may come from a page.
    :return: The text with Markdown and HTML punctuation backslash-escaped.
    """
    return _ESCAPE.sub(r"\\\1", text)


def code(text: str) -> str:
    """Put text in a code span that its own backticks cannot close.

    :param text: The text.
    :return: The code span.
    """
    if not text:
        return "` `"
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * (longest + 1)
    padded = f" {text} " if text.startswith("`") or text.endswith("`") else text
    return f"{fence}{padded}{fence}"


def _value(text: str) -> str:
    """Shorten an evidence value for reading.

    :param text: The value.
    :return: The value with whitespace collapsed, cut at :data:`MAX_VALUE`
        characters with a note of the full length.
    """
    flat = " ".join(text.split())
    if len(flat) <= MAX_VALUE:
        return code(flat)
    return f"{code(flat[:MAX_VALUE])}... ({len(flat)} characters)"


def _evidence_line(item: Evidence) -> str:
    """Render one piece of evidence.

    :param item: The evidence.
    :return: One line.
    """
    if item.observed is None:
        found = f"searched for {escape(item.searched_for or '')}, found none"
    else:
        found = _value(item.observed)
    return f"  Evidence: {code(item.location)}: {found} (receipt {item.receipt_id})"


def _observed(finding: Finding) -> list[str]:
    """Render an observed finding.

    :param finding: The finding.
    :return: Its lines.
    """
    label = " · ".join(
        part
        for part in (
            "DEFECT" if finding.defect else "",
            finding.actor.value,
            finding.check_id,
            escape(finding.target),
        )
        if part
    )
    return [f"- {label}", f"  {escape(finding.summary)}", *map(_evidence_line, finding.evidence)]


def _recommendation(finding: Finding, by_id: dict[str, Finding]) -> list[str]:
    """Render a recommendation.

    :param finding: The recommendation.
    :param by_id: Every finding in the run, by id.
    :return: Its lines.
    """
    based = "; ".join(
        f"{by_id[ref].check_id} ({escape(by_id[ref].summary)})" for ref in finding.based_on
    )
    return [
        f"- {escape(finding.summary)}",
        f"  Why: {escape(finding.rationale or '')}",
        f"  Based on: {based}",
    ]


def _lower_first(text: str) -> str:
    """Lowercase a sentence's first letter, to list it inside another sentence.

    :param text: The sentence, such as a question.
    :return: The text with its first character lowercased.
    """
    return text[:1].lower() + text[1:]


def _not_determinable(group: list[Finding]) -> list[str]:
    """Render not-determinable findings that share a subject, reason, and evidence.

    :param group: The findings.
    :return: Their lines.
    """
    first = group[0]
    reason = first.reason_code.value if first.reason_code else ""
    if len(group) == 1:
        lines = [
            f"- {escape(first.question or '')}.",
            f"  Reason: {reason}. {escape(first.summary)}",
        ]
    else:
        why = first.summary.split(" is not determinable: ", 1)[-1]
        questions = "; ".join(escape(_lower_first(f.question or "")) for f in group)
        lines = [
            f"- The page could not be read: {escape(why)}",
            f"  Reason: {reason}. Not determinable: {questions}.",
        ]
    return lines + [_evidence_line(item) for item in first.evidence]


def _snapshot_of(run: Run, subject: str) -> Snapshot | None:
    """Find the snapshot of a subject's page.

    :param run: The run.
    :param subject: The subject URL.
    :return: The snapshot whose receipt requested the subject, or ``None`` if
        the page was not read whole.
    """
    requested = {receipt.id: receipt.requested_url for receipt in run.receipts}
    for snap in run.snapshots:
        if requested.get(snap.receipt_id) == subject:
            return snap
    return None


def _how_read(run: Run, subject: str) -> str:
    """Say how a subject's page was read.

    :param run: The run.
    :param subject: The subject URL.
    :return: The extractor and its selection, or why the page was not read.
    """
    snap = _snapshot_of(run, subject)
    if snap is not None:
        return (
            f"read whole (receipt {snap.receipt_id}); extractor {snap.extractor_id} "
            f"{snap.extractor_version}, {snap.extractor_selection.value}"
        )
    codes = sorted(
        {
            f.reason_code.value
            for f in run.findings
            if f.subject_url == subject
            and f.reason_code is not None
            and f.status is Status.NOT_DETERMINABLE
            and not f.check_id.startswith("epi.")
        }
    )
    return f"not read ({', '.join(codes)})" if codes else "not read"


def _site_line(site: SiteRecord) -> str:
    """Say how one site was typed: the assumption in full, or what decided it.

    :param site: The site record.
    :return: The line.
    """
    if site.assumed:
        return f"- {escape(site.origin)}: {ASSUMED_NOTE}"
    how = site.selection.value
    if site.platform is not None:
        how += f": {site.platform.id} {site.platform.version}, {site.platform.evidence}"
        if site.platform.others:
            how += f"; also matched: {'; '.join(site.platform.others)}"
    return f"- {escape(site.origin)}: Site type: {site.site_type} ({escape(how)})."


def _subject_lines(run: Run) -> list[str]:
    """Describe each pair and each subject, and how each page was read.

    :param run: The run.
    :return: The lines.
    """
    lines: list[str] = []
    for number, pair in enumerate(run.pairs, start=1):
        lines.append(f"- Pair {number}: original {escape(pair.original)}; copy {escape(pair.copy)}")
    for subject in run.subjects:
        lines.append(f"- {escape(subject)}: {_how_read(run, subject)}")
    return lines


def _title(run: Run) -> str:
    """Choose the report's heading.

    :param run: The run.
    :return: ``Cernis audit: <title>`` for one page, or one pair (the
        original's title), with a title; else ``Cernis audit``.
    """
    found = report_title(run)
    return f"Cernis audit: {escape(found)}" if found else "Cernis audit"


_PAIR_CHECK = PAIR_CHECK


def _groups(run: Run) -> list[tuple[str | None, list[tuple[str | None, str, bool]]]]:
    """Arrange the subjects for the report (:func:`cernis.report.layout.page_groups`).

    :param run: The run.
    :return: ``(heading, parts)`` per group, each part ``(heading, subject,
        pair findings)``, with the headings escaped for Markdown.
    """
    arranged: list[tuple[str | None, list[tuple[str | None, str, bool]]]] = []
    for group in page_groups(run):
        parts: list[tuple[str | None, str, bool]] = [
            (
                None
                if part.role is None
                else part.role
                if part.pair_check
                else f"{part.role}: {escape(part.subject)}",
                part.subject,
                part.pair_check,
            )
            for part in group.parts
        ]
        if group.pair is not None:
            heading = PAIR_HEADING.format(
                original=escape(group.pair.original), copy=escape(group.pair.copy)
            )
        else:
            heading = escape(group.subject or "")
        arranged.append((heading, parts))
    return arranged


def ledger_line(ledger: "LedgerStatus", rendered: Rendered | None = None) -> str:
    """Say in the report header whether the run went to the receipt store.

    :param ledger: The run's ledger status.
    :param rendered: How a stored run's report was rendered, for what its
        record lacks, or ``None``.
    :return: ``Ledger: recorded, entry <sequence>, hash <entry hash>`` (the
        store's tip after the run) or ``Ledger: not recorded: <why>``.
    """
    if not ledger.recorded:
        return f"Ledger: not recorded: {escape(ledger.reason or 'unknown reason')}"
    tip = ledger.tip
    where = "" if tip is None else f", entry {tip.sequence}, hash {tip.entry_hash}"
    line = f"Ledger: recorded{where}" + ledger_gaps(rendered)
    if ledger.reason is not None:
        line += f"; but {escape(ledger.reason)}"
    if ledger.checked_before is not None and ledger.checked_before.value == "NOT_DETERMINABLE":
        line += " (before this run, the ledger had no anchor to check against: not determinable)"
    return line


def report_markdown(
    run: Run, ledger: "LedgerStatus | None" = None, *, rendered: Rendered | None = None
) -> str:
    """Render a run as the Markdown report.

    :param run: The run.
    :param ledger: Whether the run went to the receipt store, or ``None``
        when there is no store (the header then has no ledger line).
    :param rendered: For a stored run (``cernis report``): how it was
        rendered, and what its record lacks; ``None`` for a new run.
    :return: The report, with a trailing newline.
    """
    counts = section_counts(run)
    by_id = {finding.id: finding for finding in run.findings}
    checks = " · ".join(f"{cid} {version}" for cid, version in checks_in(run))
    lines = [f"# {_title(run)}", ""]
    if len(run.pairs) == 1:
        lines += [
            f"Copy: {escape(run.pairs[0].copy)}",
            f"Original: {escape(run.pairs[0].original)}",
        ]
    lines += [
        f"Run: {run.id} · Cernis {run.cernis_version}",
        f"Started: {run.started_at.isoformat()} · Finished: {run.finished_at.isoformat()}",
        f"Checks: {checks or 'none'}",
        *([ledger_line(ledger, rendered)] if ledger is not None else []),
        *([rendered.line()] if rendered is not None else []),
        "",
        "Subjects:",
        "",
        *_subject_lines(run),
    ]
    lines += ["", "Sites:", "", ARTICLE_ONLY]
    if run.sites:
        lines += ["", *(_site_line(site) for site in run.sites)]
    gaps = not_recorded(rendered, run)
    if gaps:
        lines += ["", *gaps]
    if run.platform_skips:
        lines += ["", "Platform plugins skipped:", ""]
        lines += [
            f"- {escape(skip.platform_id)}: raised {skip.error_type} while "
            f"{'loading' if skip.stage == 'load' else 'matching'}"
            + (f" ({skip.count} times)" if skip.count > 1 else "")
            for skip in run.platform_skips
        ]
    for source in run.sources:
        what = "DEV user" if source.kind == "dev-user" else "sitemap"
        if rendered is not None and rendered.lacks(MISSING_SOURCE_RECEIPTS):
            receipts = "receipts not recorded"
        else:
            receipts = f"receipts {', '.join(source.receipt_ids) or 'none'}"
        lines += [
            "",
            f"Source: {what} {escape(source.query)}: {len(source.listed)} listed ({receipts})",
        ]
        if rendered is not None and rendered.lacks(MISSING_SOURCE_NOTES):
            lines += ["", "Notes: not recorded."]
        elif source.notes:
            lines.append("")
            lines += [f"- {escape(note.url)}: {escape(note.note)}" for note in source.notes]
    defects = author_defects(run)
    flagged = sum(1 for count in defects.values() if count)
    lines += ["", "## Summary", "", "AUTHOR defects per article:", ""]
    lines += [f"- {escape(subject)}: {count}" for subject, count in defects.items()]
    lines += [
        "",
        f"Articles with at least one AUTHOR defect: {flagged} of {len(run.subjects)}.",
    ]
    site = [f for f in run.findings if f.check_id in SITE_LEVEL]
    lines += ["", f"## Site ({len(site)})"]
    if site:
        for finding in site:
            lines += ["", *_observed(finding)]
    else:
        lines += ["", "None."]
    lines += _actionable_section(run, by_id)
    sections = (
        ("Observed", Status.OBSERVED, counts["observed"] - counts["site"]),
        ("Recommendations", Status.RECOMMENDATION, counts["recommendations"]),
        ("Not determinable (non liquet)", Status.NOT_DETERMINABLE, counts["not_determinable"]),
    )
    groups = _groups(run)
    several = len(groups) > 1 or bool(run.pairs)
    for heading, status, count in sections:
        lines += ["", f"## {heading} ({count})"]
        if count == 0:
            lines += ["", "None."]
            continue
        for group_heading, parts in groups:
            rendered_parts: list[list[str]] = []
            for part_heading, subject, pair_part in parts:
                here = [
                    f
                    for f in run.findings
                    if f.check_id not in SITE_LEVEL
                    and f.subject_url == subject
                    and (f.check_id == _PAIR_CHECK) is pair_part
                ]
                hidden = table_only(here)
                mine = [f for f in here if f.status is status]
                chosen = [f for f in mine if f.id not in hidden]
                tables = tables_for(here) if status is Status.OBSERVED else []
                if not mine and not tables:
                    continue
                body: list[str] = []
                if part_heading is not None:
                    body += ["", f"#### {part_heading}"]
                for table, rows in tables:
                    body += _table(table, rows)
                only = len(mine) - len(chosen)
                if only:
                    body += ["", f"{only} of these are shown only in the tables above."]
                body += _render(chosen, status, by_id)
                rendered_parts.append(body)
            if not rendered_parts:
                continue
            if several and group_heading is not None:
                lines += ["", f"### {group_heading}"]
            for body in rendered_parts:
                lines += body
    return "\n".join(lines) + "\n"


def _cell(text: str) -> str:
    """Escape text for a Markdown table cell.

    :param text: The text.
    :return: The text, escaped, with its pipes escaped too.
    """
    return escape(" ".join(text.split())).replace("|", "\\|")


def _table(table: TargetTable, rows: list[Finding]) -> list[str]:
    """Render one per-target check's findings on a page as one Markdown table.

    :param table: The check's table.
    :param rows: Its findings on the page.
    :return: The caption and the table.
    """
    columns = (*table.columns, "Finding")
    lines = [
        "",
        f"{table.title} ({table.check_id}, {len(rows)}):",
        "",
        "| " + " | ".join(columns) + " |",
        "|" + "---|" * len(columns),
    ]
    for finding in rows:
        cells = [*map(_cell, table.cells(finding)), finding.id]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def _act_item(item: ActionItem) -> list[str]:
    """Render one thing the author can act on: the recommendation, then what it rests on.

    :param item: A recommendation with the findings it is based on, or a defect.
    :return: Its lines: the recommendation and its check, then each finding it
        is based on, with its evidence; or the defect, with its evidence.
    """
    lead = item.lead
    if lead.status is Status.OBSERVED:
        return _observed(lead)
    lines = [f"- {escape(lead.summary)} ({lead.check_id})"]
    if item.basis:
        lines.append("  Based on:")
        for finding in item.basis:
            lines += ["  " + line for line in _observed(finding)]
    return lines + list(map(_evidence_line, lead.evidence))


def _actionable_section(run: Run, by_id: dict[str, Finding]) -> list[str]:
    """Render "What you can act on": one item per thing to do, by page.

    :param run: The run.
    :param by_id: Every finding in the run, by id.
    :return: The section's lines.
    """
    items = action_items(actionable(run), by_id)
    lines = ["", f"## What you can act on ({len(items)})"]
    if not items:
        return [*lines, "", NOTHING]
    if any_assumed(run):
        lines += ["", ASSUMED_PAGES]
    groups = _groups(run)
    several = len(groups) > 1 or bool(run.pairs)
    for group_heading, parts in groups:
        body: list[str] = []
        for part_heading, subject, pair_part in parts:
            mine = [
                item
                for item in items
                if item.lead.subject_url == subject
                and (item.lead.check_id == _PAIR_CHECK) is pair_part
            ]
            if not mine:
                continue
            if part_heading is not None:
                body += ["", f"#### {part_heading}"]
            for item in mine:
                body += ["", *_act_item(item)]
        if not body:
            continue
        if several and group_heading is not None:
            lines += ["", f"### {group_heading}"]
        lines += body
    return lines


def _render(chosen: list[Finding], status: Status, by_id: dict[str, Finding]) -> list[str]:
    """Render one part's findings in one section.

    :param chosen: The findings, all with ``status``.
    :param status: The section's status.
    :param by_id: Every finding in the run, by id.
    :return: The lines.
    """
    lines: list[str] = []
    if status is Status.NOT_DETERMINABLE:
        groups = [
            list(group) for _, group in groupby(chosen, key=lambda f: (f.reason_code, f.evidence))
        ]
        for group in groups:
            lines += ["", *_not_determinable(group)]
        return lines
    for finding in chosen:
        rendered = (
            _observed(finding) if status is Status.OBSERVED else _recommendation(finding, by_id)
        )
        lines += ["", *rendered]
    return lines
