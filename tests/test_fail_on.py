"""Tests for ``--fail-on`` and ``--format html`` on the auditing commands (Session 13).

Every page is synthetic; the CLI's fetcher is replaced with a scripted web.
"""

from pathlib import Path

import httpx
import pytest
from fetch_support import Site, make_fetcher, respond
from parse_support import fixture
from test_reports import golden_run

from cernis import cli
from cernis.cli import ASSUMED_MET, EXIT_FAIL_ON, main
from cernis.fetch import FetchConfig, Fetcher
from cernis.report.actionable import fail_on_met
from cernis.store import StoreError

PAGE = "https://blog.example.com/two-canonicals/"
COPY = "https://blog.example.com/two-canonicals-copy/"
HTML = {"content-type": "text/html"}
LAST_SECTION = "## Not determinable (non liquet)"
"""The Markdown report's last heading: present only when the report was written in full."""


def scripted(monkeypatch: pytest.MonkeyPatch, site: Site) -> None:
    """Make the CLI's fetcher answer from a scripted web.

    :param monkeypatch: The patcher.
    :param site: The scripted web.
    """

    def build(config: FetchConfig) -> Fetcher:
        """Build the scripted fetcher in place of the real one.

        :param config: The CLI's configuration.
        :return: The fetcher.
        """
        return make_fetcher(site, config.cache_dir, min_interval=0)

    monkeypatch.setattr(cli, "Fetcher", build)


def two_canonicals(monkeypatch: pytest.MonkeyPatch) -> None:
    """Serve the two-canonicals page (an AUTHOR defect when declared WordPress).

    :param monkeypatch: The patcher.
    """
    site = Site()
    site.add(PAGE, respond(200, fixture("two-canonicals"), HTML))
    site.add(COPY, respond(200, fixture("two-canonicals"), HTML))
    scripted(monkeypatch, site)


def unreadable(monkeypatch: pytest.MonkeyPatch) -> None:
    """Serve a page that times out: only not-determinable findings.

    :param monkeypatch: The patcher.
    """
    site = Site()
    site.add(PAGE, httpx.ConnectTimeout("slow"))
    scripted(monkeypatch, site)


def args(tmp_path: Path, site_type: str, *extra: str) -> list[str]:
    """Build an ``audit`` command line writing the report to a file.

    :param tmp_path: The test's directory.
    :param site_type: The declared site type.
    :param *extra: More arguments.
    :return: The arguments.
    """
    return [
        "audit",
        PAGE,
        "--site-type",
        site_type,
        "--cache-dir",
        str(tmp_path / "cache"),
        "--store",
        str(tmp_path / "store"),
        "--output",
        str(tmp_path / "report.md"),
        *extra,
    ]


def test_the_new_exit_code_is_distinct() -> None:
    """It collides with no code any command already returns (0, 1, 2, and 3)."""
    assert EXIT_FAIL_ON == 4
    assert EXIT_FAIL_ON not in (0, 1, 2, 3)


def test_an_unknown_condition_is_refused(tmp_path: Path) -> None:
    """fail_on_met raises for a condition it does not know, rather than passing it."""
    with pytest.raises(ValueError, match="not a --fail-on condition"):
        fail_on_met(golden_run(tmp_path), "some-defect")


@pytest.mark.parametrize(
    ("site_type", "fail_on", "code"),
    [
        ("wordpress", None, 0),
        ("wordpress", "never", 0),
        ("wordpress", "author-defect", EXIT_FAIL_ON),
        ("wordpress", "author-actionable", EXIT_FAIL_ON),
        ("wordpress", "any-defect", EXIT_FAIL_ON),
        ("hosted", "author-defect", 0),
        ("hosted", "author-actionable", 0),
        ("hosted", "any-defect", EXIT_FAIL_ON),
    ],
)
def test_each_condition_sets_the_exit_code_and_the_report_is_written(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, site_type: str, fail_on: str | None, code: int
) -> None:
    """On a hosted page the canonical defects are UNKNOWN: any-defect only."""
    two_canonicals(monkeypatch)
    extra = ["--fail-on", fail_on] if fail_on else []

    assert main(args(tmp_path, site_type, *extra)) == code
    report = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert report.startswith("# Cernis audit")
    assert LAST_SECTION in report


def test_the_report_is_the_same_whether_or_not_the_condition_is_met(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Exit 4 changes the exit code only: the report is written in full, identical in body."""
    two_canonicals(monkeypatch)
    first = args(tmp_path, "wordpress")
    second = args(tmp_path, "wordpress", "--fail-on", "any-defect")
    second[second.index("--output") + 1] = str(tmp_path / "met.md")

    assert main(first) == 0
    assert main(second) == EXIT_FAIL_ON

    def body(path: Path) -> list[str]:
        """Return a report's lines from its Summary on (the header names the run and times).

        :param path: The report.
        :return: The lines.
        """
        lines = path.read_text(encoding="utf-8").splitlines()
        return lines[lines.index("## Summary") :]

    assert body(tmp_path / "report.md") == body(tmp_path / "met.md")


def test_pair_and_pairs_exit_with_the_fail_on_code(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """--fail-on works through all three auditing commands, and each writes its report."""
    two_canonicals(monkeypatch)
    common = [
        "--cache-dir",
        str(tmp_path / "cache"),
        "--store",
        str(tmp_path / "store"),
        "--fail-on",
        "author-defect",
    ]
    pair_map = tmp_path / "map.toml"
    pair_map.write_text(
        f'format = 1\n[[pair]]\noriginal = {{ url = "{PAGE}", site = "wordpress" }}\n'
        f'copy = {{ url = "{COPY}", site = "wordpress" }}\n',
        encoding="utf-8",
    )

    pair = main(
        [
            "pair",
            "--original",
            PAGE,
            "--copy",
            COPY,
            "--original-site",
            "wordpress",
            "--copy-site",
            "wordpress",
            "--output",
            str(tmp_path / "pair.md"),
            *common,
        ]
    )
    pairs = main(["pairs", "--map", str(pair_map), "--output", str(tmp_path / "pairs.md"), *common])

    assert pair == EXIT_FAIL_ON
    assert pairs == EXIT_FAIL_ON
    for name in ("pair.md", "pairs.md"):
        assert LAST_SECTION in (tmp_path / name).read_text(encoding="utf-8")


def test_assumed_sites_are_named_when_they_meet_the_condition(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Exit 4 on a site Cernis only assumed is yours says so on standard error."""
    two_canonicals(monkeypatch)
    command = args(tmp_path, "wordpress", "--fail-on", "author-defect")
    del command[command.index("--site-type") : command.index("--site-type") + 2]

    assert main(command) == EXIT_FAIL_ON
    assert ASSUMED_MET in capsys.readouterr().err


def test_declared_sites_meet_the_condition_quietly(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """With every site declared, exit 4 adds nothing about assumptions."""
    two_canonicals(monkeypatch)

    assert main(args(tmp_path, "wordpress", "--fail-on", "author-defect")) == EXIT_FAIL_ON
    assert ASSUMED_MET not in capsys.readouterr().err


@pytest.mark.parametrize("fail_on", ["author-defect", "author-actionable", "any-defect"])
def test_not_determinable_never_triggers(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, fail_on: str
) -> None:
    """A page Cernis could not read has only open questions: exit 0."""
    unreadable(monkeypatch)

    assert main(args(tmp_path, "wordpress", "--fail-on", fail_on)) == 0
    assert LAST_SECTION in (tmp_path / "report.md").read_text(encoding="utf-8")


def test_an_existing_error_code_wins(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A report that cannot be written is 2, even when the condition is met."""
    two_canonicals(monkeypatch)
    command = args(tmp_path, "wordpress", "--fail-on", "any-defect")
    command[command.index("--output") + 1] = str(tmp_path)

    assert main(command) == 2
    assert "cannot write" in capsys.readouterr().err


def test_a_run_not_recorded_keeps_its_code(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A run the store refused is 1 whatever --fail-on says; the report is still written."""
    two_canonicals(monkeypatch)

    def refuse(writer: object, run: object, command: str) -> object:
        """Refuse to record.

        :param writer: The writer.
        :param run: The run.
        :param command: The command.
        :return: Never; it raises.
        :raises StoreError: Always.
        """
        raise StoreError("refused")

    monkeypatch.setattr(cli, "_record", refuse)

    assert main(args(tmp_path, "wordpress", "--fail-on", "any-defect")) == 1
    assert LAST_SECTION in (tmp_path / "report.md").read_text(encoding="utf-8")


def test_html_is_a_format_of_audit_pair_and_pairs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """--format html writes the HTML report, in UTF-8; all three commands take both options."""
    two_canonicals(monkeypatch)
    command = args(tmp_path, "wordpress", "--format", "html")

    assert main(command) == 0
    text = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert text.startswith("<!DOCTYPE html>")
    capsys.readouterr()
    for name in ("audit", "pair", "pairs"):
        with pytest.raises(SystemExit):
            main([name, "--help"])
        out = capsys.readouterr().out
        assert "{md,json,html}" in out, name
        assert "--fail-on" in out, name
        assert "Exit codes:" in out, name


def test_help_lists_every_exit_code(capsys: pytest.CaptureFixture[str]) -> None:
    """The audit command's help documents 0, 1, 2, and the --fail-on code."""
    with pytest.raises(SystemExit):
        main(["audit", "--help"])
    out = " ".join(capsys.readouterr().out.split())

    for phrase in ("Exit codes:", "0 ", "1 ", "2 ", f"{EXIT_FAIL_ON} "):
        assert phrase in out
    # A URL that fails is a not-determinable finding, not exit 2; only a URL Cernis
    # will not request at all is. And an assumed site counts toward --fail-on.
    assert "cannot be fetched at all" not in out
    assert "will not request" in out
    assert "assumed to be yours count" in out


@pytest.mark.parametrize("command", ["audit", "pairs"])
def test_list_only_refuses_html_before_any_request(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    command: str,
) -> None:
    """A listing is md or json: --format html with --list-only is a usage error, 2."""
    scripted(monkeypatch, Site())
    requested: list[str] = []
    monkeypatch.setattr(cli, "Fetcher", lambda config: requested.append("fetcher"))

    code = main(
        [
            command,
            "--from-dev-user",
            "someone",
            "--list-only",
            "--format",
            "html",
            "--cache-dir",
            str(tmp_path / "cache"),
            "--store",
            str(tmp_path / "store"),
        ]
    )

    assert code == 2
    assert "--list-only writes md or json" in capsys.readouterr().err
    assert requested == []
