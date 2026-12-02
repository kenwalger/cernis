"""The JSON report: the whole run, machine-readable, in a versioned format.

The report is one JSON object:

- ``format`` (``"cernis-report"``) and ``format_version`` (:data:`FORMAT_VERSION`);
- ``run``: ``id``, ``started_at``, ``finished_at`` (ISO 8601, UTC), and
  ``cernis_version``; and, when the run went to the receipt store
  (Session 6b), ``ledger``: ``status`` (``recorded`` or ``not_recorded``),
  ``tip`` (``sequence`` and ``entry_hash``, when recorded), ``reason`` (why
  not, when not), and ``checked_before`` (what verifying the ledger found
  before writing: ``VERIFIED`` or ``NOT_DETERMINABLE``);
- ``checks``: the ``id`` and ``version`` of every check with a finding in the
  run, in registry order;
- ``subjects``: the audited URLs;
- ``pairs``: each declared ``original`` and ``copy`` audited together
  (added in Session 5a, before any release);
- ``sources``: where the URLs came from when a sitemap or a DEV user listed
  them: ``kind``, ``query``, ``receipt_ids``, ``listed``, and ``notes``
  (each ``url`` and ``note``), such as articles not cross-posted (Session 5b);
- ``counts``: the number of findings of each status (``observed``,
  ``recommendations``, ``not_determinable``), and ``site``, how many of the
  observed are site-level (Session 5c);
- ``summary`` (Session 5c): ``author_defects``, each subject's count of
  ``AUTHOR`` defects; ``articles``, the number of subjects; and
  ``articles_with_author_defects``, how many have at least one. Plain counts
  for claim C-1, never a score (principle 2);
- ``findings``: every finding, with every field, its derived ``key``, and
  its evidence;
- ``receipts`` and ``snapshots``: every receipt and snapshot, with every field.
- ``sites`` (Session 11): how each site was typed: its ``origin``,
  ``site_type``, ``selection`` (``declared``, ``prefix``, ``host``,
  ``detected``, or ``assumed``), the ``platform`` that matched, ``assumed``,
  and for an assumed site the ``note`` the Markdown header gives;
- ``platform_skips`` (Session 11): each platform plugin that raised while
  loading or matching, by ``platform_id``, ``stage``, ``error_type``, and
  ``count``.

Field names are the model's. Version 1 is the format released in Cernis 0.1.0
(the fields above were added before any release, so none bumped it). From
0.1.0 on (Session 12, ``docs/REPORTS.md``), every change to the report bumps
:data:`FORMAT_VERSION` and is listed in ``CHANGELOG.md``: a field added,
removed, or renamed, or a value whose meaning changes.
"""

import json
from typing import TYPE_CHECKING

from cernis.checks.registry import CHECKS, SITE_LEVEL
from cernis.model import (
    ASSUMED_NOTE,
    Actor,
    Evidence,
    Finding,
    PlatformRef,
    PlatformSkip,
    Receipt,
    Run,
    SiteRecord,
    Snapshot,
    Status,
)

if TYPE_CHECKING:
    # The store imports this module's serializers; the status is only read here.
    from cernis.store.base import LedgerStatus

FORMAT = "cernis-report"
"""The report format's name."""

FORMAT_VERSION = 1
"""The report format's version."""


def receipt_as_dict(receipt: Receipt) -> dict[str, object]:
    """Represent a receipt as JSON-ready data.

    :param receipt: The receipt.
    :return: Its fields, with the time in ISO 8601 and headers as an object.
    """
    return {
        "id": receipt.id,
        "requested_url": receipt.requested_url,
        "final_url": receipt.final_url,
        "redirect_chain": list(receipt.redirect_chain),
        "status_code": receipt.status_code,
        "error_kind": receipt.error_kind.value,
        "fetched_at": receipt.fetched_at.isoformat(),
        "body_sha256": receipt.body_sha256,
        "body_truncated_at": receipt.body_truncated_at,
        "headers": dict(receipt.headers),
        "cernis_version": receipt.cernis_version,
        "user_agent": receipt.user_agent,
    }


def snapshot_as_dict(snapshot: Snapshot) -> dict[str, object]:
    """Represent a snapshot as JSON-ready data.

    :param snapshot: The snapshot.
    :return: Its fields.
    """
    return {
        "receipt_id": snapshot.receipt_id,
        "extractor_id": snapshot.extractor_id,
        "extractor_version": snapshot.extractor_version,
        "extractor_selection": snapshot.extractor_selection.value,
        "content_sha256": snapshot.content_sha256,
        "head_sha256": snapshot.head_sha256,
        "frame_sha256": snapshot.frame_sha256,
        "head_fields": None
        if snapshot.head_fields is None
        else [list(pair) for pair in snapshot.head_fields],
        "unhashed_head_fields": [list(pair) for pair in snapshot.unhashed_head_fields],
        "site_type": snapshot.site_type,
        "platform": platform_as_dict(snapshot.platform),
    }


def platform_as_dict(platform: PlatformRef | None) -> dict[str, object] | None:
    """Represent a matched platform as JSON-ready data.

    :param platform: The platform, or ``None``.
    :return: Its fields, or ``None``.
    """
    if platform is None:
        return None
    return {
        "id": platform.id,
        "version": platform.version,
        "signal": platform.signal,
        "evidence": platform.evidence,
        "others": list(platform.others),
    }


def site_as_dict(site: SiteRecord) -> dict[str, object]:
    """Represent how one site was typed as JSON-ready data.

    :param site: The site record.
    :return: Its fields, with ``assumed`` and, for an assumed site, the note.
    """
    return {
        "origin": site.origin,
        "site_type": site.site_type,
        "selection": site.selection.value,
        "platform": platform_as_dict(site.platform),
        "assumed": site.assumed,
        "note": ASSUMED_NOTE if site.assumed else None,
    }


def skip_as_dict(skip: PlatformSkip) -> dict[str, object]:
    """Represent a skipped platform plugin as JSON-ready data.

    :param skip: The skip.
    :return: Its fields.
    """
    return {
        "platform_id": skip.platform_id,
        "stage": skip.stage,
        "error_type": skip.error_type,
        "count": skip.count,
    }


def _evidence_as_dict(evidence: Evidence) -> dict[str, object]:
    """Represent one piece of evidence as JSON-ready data.

    :param evidence: The evidence.
    :return: Its fields.
    """
    return {
        "receipt_id": evidence.receipt_id,
        "location": evidence.location,
        "observed": evidence.observed,
        "searched_for": evidence.searched_for,
    }


def finding_as_dict(finding: Finding) -> dict[str, object]:
    """Represent a finding as JSON-ready data.

    :param finding: The finding.
    :return: Every field, including the derived key.
    """
    return {
        "id": finding.id,
        "key": finding.key,
        "check_id": finding.check_id,
        "check_version": finding.check_version,
        "status": finding.status.value,
        "actor": finding.actor.value,
        "defect": finding.defect,
        "subject_url": finding.subject_url,
        "target": finding.target,
        "summary": finding.summary,
        "evidence": [_evidence_as_dict(item) for item in finding.evidence],
        "rationale": finding.rationale,
        "based_on": list(finding.based_on),
        "reason_code": finding.reason_code.value if finding.reason_code else None,
        "question": finding.question,
        "would_require": finding.would_require,
    }


def section_counts(run: Run) -> dict[str, int]:
    """Count the findings in each report section.

    :param run: The run.
    :return: ``observed``, ``recommendations``, and ``not_determinable``, over
        every finding; and ``site``, how many of the observed findings are
        site-level (:data:`~cernis.checks.registry.SITE_LEVEL`).
    """
    statuses = [f.status for f in run.findings]
    return {
        "site": sum(1 for f in run.findings if f.check_id in SITE_LEVEL),
        "observed": statuses.count(Status.OBSERVED),
        "recommendations": statuses.count(Status.RECOMMENDATION),
        "not_determinable": statuses.count(Status.NOT_DETERMINABLE),
    }


def author_defects(run: Run) -> dict[str, int]:
    """Count each article's ``AUTHOR`` defects: the measure claim C-1 is judged on.

    Plain counts, never weighted or combined into a score (DESIGN.md
    principle 2).

    :param run: The run.
    :return: The count for every subject, in run order (zero included).
    """
    counts = dict.fromkeys(run.subjects, 0)
    for finding in run.findings:
        if finding.defect and finding.actor is Actor.AUTHOR:
            counts[finding.subject_url] += 1
    return counts


def checks_in(run: Run) -> list[tuple[str, str]]:
    """List the checks with a finding in the run, with their versions, in registry order.

    :param run: The run.
    :return: ``(check id, version)`` pairs.
    """
    used = {(finding.check_id, finding.check_version) for finding in run.findings}
    return [
        (spec.id, version) for spec in CHECKS for (cid, version) in sorted(used) if cid == spec.id
    ]


def ledger_as_dict(ledger: "LedgerStatus") -> dict[str, object]:
    """Represent whether a run was recorded as JSON-ready data.

    :param ledger: The run's ledger status.
    :return: Its status, tip, reason, and what the check before writing found.
    """
    tip = ledger.tip
    return {
        "status": "recorded" if ledger.recorded else "not_recorded",
        "tip": None if tip is None else {"sequence": tip.sequence, "entry_hash": tip.entry_hash},
        "reason": ledger.reason,
        "checked_before": None if ledger.checked_before is None else ledger.checked_before.value,
    }


def report_json(run: Run, ledger: "LedgerStatus | None" = None) -> str:
    """Render a run as the JSON report.

    :param run: The run.
    :param ledger: Whether the run went to the receipt store, or ``None``
        when there is no store (the field is then left out).
    :return: The report, indented, with a trailing newline.
    """
    metadata: dict[str, object] = {
        "id": run.id,
        "started_at": run.started_at.isoformat(),
        "finished_at": run.finished_at.isoformat(),
        "cernis_version": run.cernis_version,
    }
    if ledger is not None:
        metadata["ledger"] = ledger_as_dict(ledger)
    payload = {
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "run": metadata,
        "checks": [{"id": cid, "version": version} for cid, version in checks_in(run)],
        "subjects": list(run.subjects),
        "pairs": [{"original": pair.original, "copy": pair.copy} for pair in run.pairs],
        "sources": [
            {
                "kind": source.kind,
                "query": source.query,
                "receipt_ids": list(source.receipt_ids),
                "listed": list(source.listed),
                "notes": [{"url": note.url, "note": note.note} for note in source.notes],
            }
            for source in run.sources
        ],
        "counts": section_counts(run),
        "summary": {
            "author_defects": [
                {"subject": subject, "count": count}
                for subject, count in author_defects(run).items()
            ],
            "articles": len(run.subjects),
            "articles_with_author_defects": sum(
                1 for count in author_defects(run).values() if count
            ),
        },
        "findings": [finding_as_dict(finding) for finding in run.findings],
        "receipts": [receipt_as_dict(receipt) for receipt in run.receipts],
        "snapshots": [snapshot_as_dict(snapshot) for snapshot in run.snapshots],
        "sites": [site_as_dict(site) for site in run.sites],
        "platform_skips": [skip_as_dict(skip) for skip in run.platform_skips],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
