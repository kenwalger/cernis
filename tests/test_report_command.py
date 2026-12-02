"""Tests for ``cernis report --run`` and the stored run it renders (Session 14).

Every page is synthetic. A run is audited into a temporary store by the CLI,
then rendered back from the store alone.
"""

import hashlib
import json
import sqlite3
from dataclasses import replace
from pathlib import Path

import pytest
from store_support import HTML, PAGE, make_run
from test_cli_store import _fixed, audit_args, serve
from test_sources import dev_site, scripted

from cernis import __version__, cli
from cernis.cli import EXIT_FAIL_ON, main
from cernis.store import LedgerStore
from cernis.store.base import StoreTip, _entry, canonical_json, run_entries
from cernis.store.rebuild import MISSING_SITES, stored_report


def first_run(tmp_path: Path) -> str:
    """Return the id of the one run in the test's store.

    :param tmp_path: The test's directory.
    :return: The run id.
    """
    entries = LedgerStore(tmp_path / "store").entries()
    (run,) = [entry for entry in entries if entry.kind == "run"]
    return run.run_id


def report(tmp_path: Path, run_id: str, *extra: str) -> int:
    """Run ``cernis report`` on the test's store.

    :param tmp_path: The test's directory.
    :param run_id: The run.
    :param *extra: More arguments.
    :return: The exit code.
    """
    return main(["report", "--run", run_id, "--store", str(tmp_path / "store"), *extra])


def no_fetcher(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Make any attempt to build a fetcher fail the test, and record it.

    :param monkeypatch: The patcher.
    :return: The list each attempt is recorded in.
    """
    attempts: list[str] = []

    def refuse(config: object) -> object:
        """Record the attempt and refuse.

        :param config: The fetch configuration.
        :return: Never; it raises.
        :raises AssertionError: Always.
        """
        attempts.append("fetcher")
        raise AssertionError("cernis report must not fetch")

    monkeypatch.setattr(cli, "Fetcher", refuse)
    return attempts


# The key test: JSON re-rendered from the store is the JSON the run wrote


def test_a_rerendered_json_report_is_byte_identical(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Audit into a temporary store keeping the JSON; render it back; compare bytes."""
    serve(monkeypatch)
    original = tmp_path / "original.json"
    assert main(audit_args(tmp_path, "--format", "json", "--output", str(original))) == 0
    no_fetcher(monkeypatch)

    again = tmp_path / "again.json"
    assert report(tmp_path, first_run(tmp_path), "--format", "json", "--output", str(again)) == 0

    assert again.read_bytes() == original.read_bytes()


def test_a_run_with_a_source_rerenders_byte_identical_too(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Pairs --from-dev-user: its source's receipts and notes are stored now, so it re-renders."""
    scripted(monkeypatch, dev_site())
    original = tmp_path / "original.json"
    argv = ["pairs", "--from-dev-user", "example_author", "--format", "json"]
    argv += ["--cache-dir", str(tmp_path / "cache"), "--store", str(tmp_path / "store")]
    assert main([*argv, "--output", str(original)]) == 0
    assert json.loads(original.read_text(encoding="utf-8"))["sources"][0]["notes"]
    no_fetcher(monkeypatch)

    again = tmp_path / "again.json"
    assert report(tmp_path, first_run(tmp_path), "--format", "json", "--output", str(again)) == 0

    assert again.read_bytes() == original.read_bytes()


# The store alone


def test_report_makes_no_request(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Every format renders with the fetcher replaced by one that fails the test."""
    serve(monkeypatch)
    assert main(audit_args(tmp_path, "--output", str(tmp_path / "first.md"))) == 0
    attempts = no_fetcher(monkeypatch)

    for fmt in ("json", "md", "markdown", "html"):
        assert report(tmp_path, first_run(tmp_path), "--format", fmt) == 0

    assert attempts == []


def test_an_unknown_run_is_a_usage_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A run id the store does not hold: exit 2, naming it and how to list runs."""
    serve(monkeypatch)
    assert main(audit_args(tmp_path, "--output", str(tmp_path / "first.md"))) == 0
    capsys.readouterr()

    code = report(tmp_path, "20260101T000000Z-ffffff")

    err = capsys.readouterr().err
    assert code == 2
    assert "20260101T000000Z-ffffff" in err
    assert "cernis runs" in err


def test_a_store_that_fails_verification_is_not_rendered(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A tampered entry: the failure is said, nothing is rendered, exit 1 as for runs."""
    serve(monkeypatch)
    assert main(audit_args(tmp_path, "--output", str(tmp_path / "first.md"))) == 0
    run_id = first_run(tmp_path)
    capsys.readouterr()
    connection = sqlite3.connect(LedgerStore(tmp_path / "store").ledger_path)
    try:
        connection.execute("DROP TRIGGER prevent_update_forensic_ledger")
        connection.execute(
            "UPDATE forensic_ledger SET sieved_content = sieved_content || ' ' WHERE id = 2"
        )
        connection.commit()
    finally:
        connection.close()

    code = report(tmp_path, run_id)

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err


def test_fail_on_gates_a_stored_run(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """--fail-on means the same here: a stored run with any defect exits 4 under any-defect."""
    canonical = b"<link rel='canonical' href='https://blog.example.com/a-post/'>"
    serve(monkeypatch, HTML.replace(canonical, canonical + canonical.replace(b"a-post", b"b-post")))
    assert main(audit_args(tmp_path, "--output", str(tmp_path / "first.md"))) == 0
    run_id = first_run(tmp_path)

    assert report(tmp_path, run_id, "--fail-on", "never") == 0
    assert report(tmp_path, run_id, "--fail-on", "any-defect") == EXIT_FAIL_ON


# What the reports for people say


def test_the_reports_for_people_say_they_were_rendered_from_the_store(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """One added line, with the rendering version and date; the run's own version as recorded."""
    serve(monkeypatch)
    assert main(audit_args(tmp_path, "--output", str(tmp_path / "first.md"))) == 0
    run_id = first_run(tmp_path)
    monkeypatch.setattr(cli, "_run_clock", _fixed(15))
    capsys.readouterr()

    for fmt in ("md", "html"):
        assert report(tmp_path, run_id, "--format", fmt) == 0
        out = capsys.readouterr().out
        assert f"Rendered from the store by Cernis {__version__} on 2026-11-04." in out


def test_a_run_shows_the_versions_it_recorded(tmp_path: Path) -> None:
    """A run recorded by another Cernis version keeps that version and its check versions."""
    store = LedgerStore(tmp_path / "store")
    old_run(store, tmp_path, version="0.0.9", check_version="7")

    rebuilt = stored_report(store.entries(), store_tip_run(store))

    assert rebuilt.run.cernis_version == "0.0.9"
    assert {f.check_version for f in rebuilt.run.findings} == {"7"}


# Older runs: what is missing is said where it is missing


def test_an_older_run_says_what_it_lacks_and_refuses_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Schema 1, before site records: md and html say so in Sites; JSON exits 3, naming it."""
    store = LedgerStore(tmp_path / "store")
    run_id = old_run(store, tmp_path)

    assert MISSING_SITES in stored_report(store.entries(), run_id).missing
    for fmt in ("md", "html"):
        assert report(tmp_path, run_id, "--format", fmt) == 0
        assert "Site types: not recorded" in capsys.readouterr().out
    code = report(tmp_path, run_id, "--format", "json")
    captured = capsys.readouterr()
    assert code == 3
    assert captured.out == ""
    assert "sites" in captured.err
    assert "--format md" in captured.err


def test_history_and_diff_see_no_change_from_the_new_keys(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """An old-schema run, then a new one of the same page: no change, nothing UNCLASSIFIED."""
    store = LedgerStore(tmp_path / "store")
    old_run(store, tmp_path, keep_sites=True)
    serve(monkeypatch)
    monkeypatch.setattr(cli, "_run_clock", _fixed(16))
    assert main(audit_args(tmp_path, "--output", str(tmp_path / "second.md"))) == 0
    capsys.readouterr()

    code = main(["diff", PAGE, "--store", str(tmp_path / "store"), "--format", "json"])

    out = capsys.readouterr().out
    assert code == 0
    assert "UNCLASSIFIED" not in out
    diff = json.loads(out)
    assert diff["finding_changes"] == []


# Listing runs


def test_runs_takes_a_limit_and_names_the_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The newest N runs, each with the command that made it when the store kept it."""
    store = LedgerStore(tmp_path / "store")
    old_run(store, tmp_path)
    serve(monkeypatch)
    monkeypatch.setattr(cli, "_run_clock", _fixed(16))
    assert main(audit_args(tmp_path, "--output", str(tmp_path / "second.md"))) == 0
    capsys.readouterr()

    assert main(["runs", "--store", str(tmp_path / "store"), "--limit", "1"]) == 0
    one = capsys.readouterr().out
    assert main(["runs", "--store", str(tmp_path / "store")]) == 0
    both = capsys.readouterr().out

    assert one.count("\n- `") == 1
    assert "command audit" in one
    assert both.count("\n- `") == 2
    assert "command not recorded" in both


# Helpers that write a run the way an earlier Cernis did


def store_tip_run(store: LedgerStore) -> str:
    """Return the id of the last run in a store.

    :param store: The store.
    :return: The run id.
    """
    return [entry for entry in store.entries() if entry.kind == "run"][-1].run_id


def old_run(
    store: LedgerStore,
    tmp_path: Path,
    *,
    version: str | None = None,
    check_version: str | None = None,
    keep_sites: bool = False,
) -> str:
    """Write one run in entry schema 1, as Cernis 0.1.0.dev0 did: no sites, no command.

    :param store: The store.
    :param tmp_path: A directory for the run's cache.
    :param version: A Cernis version to record instead of the running one.
    :param check_version: A check version to record on every finding.
    :param keep_sites: Keep the run record's sites and platform skips.
    :return: The run id.
    """
    run = make_run(tmp_path)
    if version is not None:
        run = replace(run, cernis_version=version)
    if check_version is not None:
        run = replace(
            run, findings=tuple(replace(f, check_version=check_version) for f in run.findings)
        )
    with store._ledger() as ledger:
        for entry in run_entries(run, anchor_status="empty"):
            value = json.loads(entry.content)
            record = value["record"]
            if entry.kind == "run":
                del record["command"]
                for source in record["sources"]:
                    del source["receipt_ids"], source["notes"]
                if not keep_sites:
                    del record["sites"], record["platform_skips"]
            old = _entry(run.id, entry.kind, entry.idempotency_key.rsplit("/", 1)[-1], record)
            content = old.content.replace('{"cernis_entry":2,', '{"cernis_entry":1,', 1)
            assert canonical_json(json.loads(content)) == content
            ledger.append_entry(
                {
                    "payload_hash": hashlib.sha256(content.encode()).hexdigest(),
                    "timestamp": run.finished_at.isoformat(),
                },
                content,
                idempotency_key=entry.idempotency_key,
            )
        tip = ledger.get_tip()
    assert tip is not None
    store.write_anchor(StoreTip(sequence=tip.sequence, entry_hash=tip.entry_hash))
    return run.id


# What a run record keeps from now on (entry schema 2)


def test_a_new_run_record_keeps_its_command_and_its_sources(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Schema 2: the command, and each source's receipts and notes, as the JSON report has them."""
    scripted(monkeypatch, dev_site())
    original = tmp_path / "original.json"
    argv = ["pairs", "--from-dev-user", "example_author", "--format", "json"]
    argv += ["--cache-dir", str(tmp_path / "cache"), "--store", str(tmp_path / "store")]
    assert main([*argv, "--output", str(original)]) == 0

    entries = LedgerStore(tmp_path / "store").entries()
    (run,) = [entry for entry in entries if entry.kind == "run"]
    written = json.loads(original.read_text(encoding="utf-8"))["sources"]

    assert {entry.schema_version for entry in entries} == {2}
    assert run.record["command"] == "pairs"
    assert run.record["sources"] == written


def test_each_entry_read_back_carries_its_chain_hash(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The last entry's hash is the anchored tip's: what the report's ledger line names."""
    serve(monkeypatch)
    assert main(audit_args(tmp_path, "--output", str(tmp_path / "first.md"))) == 0
    store = LedgerStore(tmp_path / "store")

    last = store.entries()[-1]
    tip, _ = store.read_anchor()

    assert tip is not None
    assert (last.sequence, last.entry_hash) == (tip.sequence, tip.entry_hash)
