"""A stored run, rebuilt for its report: ``cernis report --run`` (Session 14).

Every entry of a run holds a record exactly as the JSON report writes it
(:mod:`cernis.report.json_report`), so the run is rebuilt by reading those
records back into the model, and the report is rendered from the store alone.
Nothing is fetched, and nothing is re-checked: each finding keeps the check
version it was recorded with, and the run keeps the Cernis version that made it.

**What a stored run may lack.** Records grew over time, and the store never
rewrites a past entry. :attr:`StoredReport.missing` names each thing a run's
entries do not hold, instead of guessing it:

- :data:`MISSING_SITES` and :data:`MISSING_PLATFORM_SKIPS`: run records
  written before Session 11 (Cernis 0.1.0.dev0) have no site records or
  platform skips;
- :data:`MISSING_SOURCE_RECEIPTS` and :data:`MISSING_SOURCE_NOTES`: run
  records in entry schema 1 keep each source's kind, query, and listed URLs,
  but not its receipts or notes (schema 2, Session 14, keeps them);
- :data:`MISSING_SNAPSHOT_FIELDS`: snapshots written before Sessions 6c, 8,
  and 11 lack some of ``head_fields``, ``unhashed_head_fields``,
  ``site_type``, and ``platform``;
- :data:`MISSING_ANCHOR_CHECK`: the two oldest runs do not say what the
  check before them found;
- :data:`MISSING_ANCHOR_WRITTEN`: whether the anchor was written after the
  run, when nothing later in the store shows it.

A run that lacks nothing re-renders as JSON byte for byte; one that lacks
something is rendered for people with each gap stated where it applies.

**The ledger status** is rebuilt from the store: the run is recorded; its tip
is the run record's own entry (written last, under the store's single
writer); what the check before it found comes from its ``anchor_status``; and
there was no failure to report when the anchor after it is known to have
been written.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

from cernis.model import (
    Actor,
    ErrorKind,
    Evidence,
    ExtractorSelection,
    Finding,
    ModelError,
    PlatformRef,
    PlatformSkip,
    ReasonCode,
    Receipt,
    Run,
    RunPair,
    RunSource,
    SiteRecord,
    Snapshot,
    SourceNote,
    Status,
)
from cernis.report.layout import (
    MISSING_ANCHOR_CHECK,
    MISSING_ANCHOR_WRITTEN,
    MISSING_PLATFORM_SKIPS,
    MISSING_SITES,
    MISSING_SNAPSHOT_FIELDS,
    MISSING_SOURCE_NOTES,
    MISSING_SOURCE_RECEIPTS,
)
from cernis.store.base import (
    LedgerStatus,
    StoredEntry,
    StoreError,
    StoreTip,
    VerificationStatus,
)

# The names of what a stored run may lack live with the renderers that state
# them (the store imports the report package, never the other way round).
__all__ = [
    "MISSING_ANCHOR_CHECK",
    "MISSING_ANCHOR_WRITTEN",
    "MISSING_PLATFORM_SKIPS",
    "MISSING_SITES",
    "MISSING_SNAPSHOT_FIELDS",
    "MISSING_SOURCE_NOTES",
    "MISSING_SOURCE_RECEIPTS",
    "StoredReport",
    "UnknownRunError",
    "stored_report",
]

_CHECKED = {
    "verified": VerificationStatus.VERIFIED,
    "empty": VerificationStatus.VERIFIED,
    "missing": VerificationStatus.NOT_DETERMINABLE,
    "unreadable": VerificationStatus.NOT_DETERMINABLE,
    "behind": VerificationStatus.NOT_DETERMINABLE,
}
"""What the check before a run found, by the run record's ``anchor_status``,
as the auditing commands put it in the report (``LedgerStatus.checked_before``)."""

_SNAPSHOT_FIELDS = ("head_fields", "unhashed_head_fields", "site_type", "platform")


class UnknownRunError(LookupError):
    """The store holds no complete run with this id."""


@dataclass(frozen=True, kw_only=True)
class StoredReport:
    """A stored run, rebuilt, with what its report needs about the store.

    :param run: The run, as recorded.
    :param ledger: Its ledger status, rebuilt from the store.
    :param command: The command that made it, or ``None`` when not recorded.
    :param schema_version: The entry schema its run record was written in.
    :param missing: What the stored run lacks (the ``MISSING_*`` names), in
        a fixed order; empty when nothing is missing.
    """

    run: Run
    ledger: LedgerStatus
    command: str | None
    schema_version: int
    missing: tuple[str, ...]


def _text(record: Mapping[str, object], name: str) -> str:
    """Read a required text field.

    :param record: The record.
    :param name: The field.
    :return: Its value.
    :raises StoreError: If it is not text.
    """
    value = record.get(name)
    if not isinstance(value, str):
        raise StoreError(f"stored field {name!r} is not text")
    return value


def _optional_text(record: Mapping[str, object], name: str) -> str | None:
    """Read an optional text field.

    :param record: The record.
    :param name: The field.
    :return: Its value, or ``None``.
    :raises StoreError: If it is present and not text.
    """
    value = record.get(name)
    if value is not None and not isinstance(value, str):
        raise StoreError(f"stored field {name!r} is not text")
    return value


def _list(record: Mapping[str, object], name: str) -> list[object]:
    """Read a list field.

    :param record: The record.
    :param name: The field.
    :return: Its items.
    :raises StoreError: If it is not a list.
    """
    value = record.get(name)
    if not isinstance(value, list):
        raise StoreError(f"stored field {name!r} is not a list")
    return value


def _optional_list(record: Mapping[str, object], name: str) -> list[object]:
    """Read a list field a record may predate.

    :param record: The record.
    :param name: The field.
    :return: Its items, or none when the record has no such field.
    """
    return _list(record, name) if name in record else []


def _texts(record: Mapping[str, object], name: str) -> tuple[str, ...]:
    """Read a list of text.

    :param record: The record.
    :param name: The field.
    :return: Its items.
    :raises StoreError: If it is not a list of text.
    """
    items = _list(record, name)
    if not all(isinstance(item, str) for item in items):
        raise StoreError(f"stored field {name!r} is not a list of text")
    return tuple(str(item) for item in items)


def _mapping(value: object, what: str) -> Mapping[str, object]:
    """Check that a stored value is an object.

    :param value: The value.
    :param what: What it is, for the message.
    :return: The value.
    :raises StoreError: If it is not an object.
    """
    if not isinstance(value, dict):
        raise StoreError(f"stored {what} is not an object")
    return value


def _pairs(value: object, name: str) -> tuple[tuple[str, str], ...]:
    """Read a list of two-item lists, such as head fields.

    :param value: The stored value.
    :param name: The field, for the message.
    :return: The pairs.
    :raises StoreError: If it is not a list of text pairs.
    """
    if not isinstance(value, list) or not all(
        isinstance(item, list) and len(item) == 2 and all(isinstance(x, str) for x in item)
        for item in value
    ):
        raise StoreError(f"stored field {name!r} is not a list of text pairs")
    return tuple((str(item[0]), str(item[1])) for item in value)


def _platform(value: object) -> PlatformRef | None:
    """Read a stored platform match.

    :param value: The stored value, or ``None``.
    :return: The platform, or ``None``.
    """
    if value is None:
        return None
    record = _mapping(value, "platform")
    return PlatformRef(
        id=_text(record, "id"),
        version=_text(record, "version"),
        signal=_text(record, "signal"),
        evidence=_text(record, "evidence"),
        others=_texts(record, "others"),
    )


def _receipt(record: Mapping[str, object]) -> Receipt:
    """Read a stored receipt.

    :param record: The record.
    :return: The receipt.
    :raises StoreError: If a field has the wrong type.
    """
    status, truncated = record.get("status_code"), record.get("body_truncated_at")
    headers = _mapping(record.get("headers"), "headers")
    if status is not None and not isinstance(status, int):
        raise StoreError("stored field 'status_code' is not a number")
    if truncated is not None and not isinstance(truncated, int):
        raise StoreError("stored field 'body_truncated_at' is not a number")
    if not all(isinstance(value, str) for value in headers.values()):
        raise StoreError("stored headers are not text")
    return Receipt(
        id=_text(record, "id"),
        requested_url=_text(record, "requested_url"),
        final_url=_optional_text(record, "final_url"),
        redirect_chain=_texts(record, "redirect_chain"),
        status_code=status,
        error_kind=ErrorKind(_text(record, "error_kind")),
        fetched_at=datetime.fromisoformat(_text(record, "fetched_at")),
        body_sha256=_optional_text(record, "body_sha256"),
        body_truncated_at=truncated,
        headers=tuple((name, str(value)) for name, value in headers.items()),
        cernis_version=_text(record, "cernis_version"),
        user_agent=_text(record, "user_agent"),
    )


def _snapshot(record: Mapping[str, object]) -> Snapshot:
    """Read a stored snapshot; a field it predates takes the model's default.

    :param record: The record.
    :return: The snapshot.
    """
    head_fields = record.get("head_fields")
    return Snapshot(
        receipt_id=_text(record, "receipt_id"),
        extractor_id=_text(record, "extractor_id"),
        extractor_version=_text(record, "extractor_version"),
        extractor_selection=ExtractorSelection(_text(record, "extractor_selection")),
        content_sha256=_optional_text(record, "content_sha256"),
        head_sha256=_text(record, "head_sha256"),
        frame_sha256=_text(record, "frame_sha256"),
        head_fields=None if head_fields is None else _pairs(head_fields, "head_fields"),
        unhashed_head_fields=_pairs(record.get("unhashed_head_fields", []), "unhashed_head_fields"),
        site_type=_optional_text(record, "site_type"),
        platform=_platform(record.get("platform")),
    )


def _evidence(value: object) -> Evidence:
    """Read one stored piece of evidence.

    :param value: The stored value.
    :return: The evidence.
    """
    record = _mapping(value, "evidence")
    return Evidence(
        receipt_id=_text(record, "receipt_id"),
        location=_text(record, "location"),
        observed=_optional_text(record, "observed"),
        searched_for=_optional_text(record, "searched_for"),
    )


def _finding(record: Mapping[str, object]) -> Finding:
    """Read a stored finding, and check its stored key against its derived one.

    :param record: The record.
    :return: The finding.
    :raises StoreError: If a field has the wrong type, or the key the store
        holds is not the key the finding derives.
    """
    defect, code = record.get("defect"), _optional_text(record, "reason_code")
    if not isinstance(defect, bool):
        raise StoreError("stored field 'defect' is not true or false")
    finding = Finding(
        id=_text(record, "id"),
        check_id=_text(record, "check_id"),
        check_version=_text(record, "check_version"),
        status=Status(_text(record, "status")),
        actor=Actor(_text(record, "actor")),
        subject_url=_text(record, "subject_url"),
        summary=_text(record, "summary"),
        target=_text(record, "target"),
        evidence=tuple(_evidence(item) for item in _list(record, "evidence")),
        defect=defect,
        rationale=_optional_text(record, "rationale"),
        based_on=_texts(record, "based_on"),
        reason_code=None if code is None else ReasonCode(code),
        question=_optional_text(record, "question"),
        would_require=_optional_text(record, "would_require"),
    )
    if finding.key != record.get("key"):
        raise StoreError(f"finding {finding.id}'s stored key is not the key it derives")
    return finding


def _site(value: object) -> SiteRecord:
    """Read a stored site record.

    :param value: The stored value.
    :return: The site record.
    """
    record = _mapping(value, "site record")
    return SiteRecord(
        origin=_text(record, "origin"),
        site_type=_text(record, "site_type"),
        selection=ExtractorSelection(_text(record, "selection")),
        platform=_platform(record.get("platform")),
    )


def _skip(value: object) -> PlatformSkip:
    """Read a stored platform skip.

    :param value: The stored value.
    :return: The skip.
    :raises StoreError: If its count is not a number.
    """
    record = _mapping(value, "platform skip")
    count = record.get("count")
    if not isinstance(count, int):
        raise StoreError("stored field 'count' is not a number")
    return PlatformSkip(
        platform_id=_text(record, "platform_id"),
        stage=_text(record, "stage"),
        error_type=_text(record, "error_type"),
        count=count,
    )


def _source(value: object, missing: set[str]) -> RunSource:
    """Read a stored source; receipts and notes it predates are recorded as missing.

    :param value: The stored value.
    :param missing: Where to add what the record lacks.
    :return: The source, with no receipts or notes where none were kept.
    """
    record = _mapping(value, "source")
    if "receipt_ids" not in record:
        missing.add(MISSING_SOURCE_RECEIPTS)
    if "notes" not in record:
        missing.add(MISSING_SOURCE_NOTES)
    notes = (
        [_mapping(n, "source note") for n in _list(record, "notes")] if "notes" in record else []
    )
    return RunSource(
        kind=_text(record, "kind"),
        query=_text(record, "query"),
        receipt_ids=_texts(record, "receipt_ids") if "receipt_ids" in record else (),
        listed=_texts(record, "listed"),
        notes=tuple(SourceNote(url=_text(n, "url"), note=_text(n, "note")) for n in notes),
    )


def _anchor_written(
    entries: Sequence[StoredEntry], run_entry: StoredEntry, anchor: StoreTip | None
) -> bool:
    """Tell whether the store shows that the anchor was written after a run.

    The next run's check found the anchor at the tip it started from only if
    this run's anchor was written (no other writer can come between). With no
    later run, the store's own anchor, verified, must be this run's tip.

    :param entries: Every entry, in sequence order.
    :param run_entry: The run's run record entry.
    :param anchor: The store's anchor, when verification found it at the tip.
    :return: Whether the anchor is known to have been written.
    """
    later = [e for e in entries if e.kind == "run" and e.sequence > run_entry.sequence]
    if later:
        return later[0].record.get("anchor_status") == "verified"
    return anchor is not None and (anchor.sequence, anchor.entry_hash) == (
        run_entry.sequence,
        run_entry.entry_hash,
    )


def stored_report(
    entries: Sequence[StoredEntry], run_id: str, *, anchor: StoreTip | None = None
) -> StoredReport:
    """Rebuild a stored run for its report.

    :param entries: Every entry of the store, verified, in sequence order.
    :param run_id: The run.
    :param anchor: The store's anchor, when verification found it at the
        store's tip; ``None`` otherwise.
    :return: The run, its ledger status, and what it lacks.
    :raises UnknownRunError: If the store holds no complete run with this id.
    :raises StoreError: If the stored records cannot be read back into a run.
    """
    mine = [entry for entry in entries if entry.run_id == run_id]
    runs = [entry for entry in mine if entry.kind == "run"]
    if not runs:
        raise UnknownRunError(run_id)
    run_entry = runs[-1]
    record = run_entry.record
    missing: set[str] = set()
    try:
        snapshots = [entry.record for entry in mine if entry.kind == "snapshot"]
        if any(field not in snap for snap in snapshots for field in _SNAPSHOT_FIELDS):
            missing.add(MISSING_SNAPSHOT_FIELDS)
        for name, flag in (("sites", MISSING_SITES), ("platform_skips", MISSING_PLATFORM_SKIPS)):
            if name not in record:
                missing.add(flag)
        run = Run(
            id=_text(record, "id"),
            started_at=datetime.fromisoformat(_text(record, "started_at")),
            finished_at=datetime.fromisoformat(_text(record, "finished_at")),
            cernis_version=_text(record, "cernis_version"),
            subjects=_texts(record, "subjects"),
            receipts=tuple(_receipt(e.record) for e in mine if e.kind == "receipt"),
            snapshots=tuple(_snapshot(snap) for snap in snapshots),
            findings=tuple(_finding(e.record) for e in mine if e.kind == "finding"),
            pairs=tuple(
                RunPair(original=_text(p, "original"), copy=_text(p, "copy"))
                for p in (_mapping(item, "pair") for item in _list(record, "pairs"))
            ),
            sources=tuple(_source(item, missing) for item in _list(record, "sources")),
            sites=tuple(_site(item) for item in _optional_list(record, "sites")),
            platform_skips=tuple(_skip(item) for item in _optional_list(record, "platform_skips")),
        )
    except (ModelError, ValueError) as exc:
        raise StoreError(f"run {run_id} cannot be rebuilt from the store: {exc}") from exc
    status = record.get("anchor_status")
    checked = _CHECKED.get(status) if isinstance(status, str) else None
    if checked is None:
        missing.add(MISSING_ANCHOR_CHECK)
    if not _anchor_written(entries, run_entry, anchor):
        missing.add(MISSING_ANCHOR_WRITTEN)
    command = record.get("command")
    order = (
        MISSING_SITES,
        MISSING_PLATFORM_SKIPS,
        MISSING_SOURCE_RECEIPTS,
        MISSING_SOURCE_NOTES,
        MISSING_SNAPSHOT_FIELDS,
        MISSING_ANCHOR_CHECK,
        MISSING_ANCHOR_WRITTEN,
    )
    return StoredReport(
        run=run,
        ledger=LedgerStatus(
            recorded=True,
            tip=StoreTip(sequence=run_entry.sequence, entry_hash=run_entry.entry_hash),
            checked_before=checked,
        ),
        command=command if isinstance(command, str) else None,
        schema_version=run_entry.schema_version,
        missing=tuple(name for name in order if name in missing),
    )
