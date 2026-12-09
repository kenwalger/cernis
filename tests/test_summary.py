"""Tests for the summary a person sees at a terminal (Session 15).

Every page is synthetic; the CLI's fetcher is replaced with a scripted web.
The goldens are rewritten only with ``CERNIS_UPDATE_GOLDEN=1``.
"""

import re
import sys
from pathlib import Path

import httpx
import pytest
from fetch_support import Site, make_fetcher, respond
from parse_support import DEV_URL, fixture
from test_fail_on import COPY, LAST_SECTION, PAGE, two_canonicals
from test_reports import DEV_IMAGE, SYNTHETIC_POST, check_golden, fixed_clock, golden_run

from cernis import cli
from cernis.audit import PairTarget, Target, audit
from cernis.cli import main
from cernis.model import Actor, Run, Status
from cernis.parse import SiteType
from cernis.report import report_markdown
from cernis.report.actionable import ASSUMED_PAGES, NOTHING, actionable
from cernis.report.summary import OTHERS_HEADING, clean, report_summary
from cernis.store import LedgerStatus, StoreTip

HTML = {"content-type": "text/html; charset=utf-8"}
RECORDED = LedgerStatus(recorded=True, tip=StoreTip(sequence=42, entry_hash="a47ed" + "0" * 59))
UNRECORDED = LedgerStatus(recorded=False, reason="the store is read-only")
WIDTH = 100


def run_of(tmp_path: Path, targets: list[Target], pairs: list[PairTarget] | None = None) -> Run:
    """Audit synthetic pages on a scripted web, with a fixed clock and run id.

    :param tmp_path: The cache directory.
    :param targets: The single pages.
    :param pairs: The pairs.
    :return: The run.
    """
    site = Site()
    site.add(PAGE, respond(200, fixture("two-canonicals"), HTML))
    site.add(SYNTHETIC_POST, respond(200, fixture("wordpress-entry"), HTML))
    site.add(DEV_URL, respond(200, fixture("dev-article"), HTML))
    site.add(DEV_IMAGE, respond(200, b"PNG", {"content-type": "image/png"}))
    site.add("https://blog.example.com/gone/", httpx.ConnectTimeout("slow"))
    fetcher = make_fetcher(site, tmp_path, min_interval=0)
    return audit(
        targets,
        fetcher,
        now=fixed_clock(),  # type: ignore[arg-type]
        pairs=pairs or [],
        run_suffix=lambda: "0a1b2c",
    )


def pair_run(tmp_path: Path) -> Run:
    """Audit a WordPress original and its DEV copy.

    :param tmp_path: The cache directory.
    :return: The run.
    """
    pair = PairTarget(
        original=Target(url=SYNTHETIC_POST, site=SiteType.WORDPRESS), copy=Target(url=DEV_URL)
    )
    return run_of(tmp_path, [], [pair])


def summary(run: Run, ledger: LedgerStatus | None = RECORDED) -> str:
    """Render a summary at the golden width.

    :param run: The run.
    :param ledger: The ledger status.
    :return: The summary.
    """
    return report_summary(run, ledger, width=WIDTH)


# The goldens


def test_a_pair_with_items_matches_its_golden(tmp_path: Path) -> None:
    """The pair together, the original first, and items to act on."""
    run = pair_run(tmp_path)
    assert actionable(run)
    check_golden("summary-pair.txt", summary(run))


def test_an_empty_set_matches_its_golden(tmp_path: Path) -> None:
    """A page that times out: nothing to act on, and the counts."""
    run = run_of(tmp_path, [Target(url="https://blog.example.com/gone/", site=SiteType.WORDPRESS)])
    assert not actionable(run)
    text = summary(run)
    check_golden("summary-empty.txt", text)
    section = text[text.index("What you can act on") :]
    assert section.split("\n\n")[1].strip() == NOTHING


def test_an_assumed_site_matches_its_golden(tmp_path: Path) -> None:
    """An undeclared site is assumed owned, and the summary says so once."""
    text = summary(run_of(tmp_path, [Target(url=PAGE)]))
    check_golden("summary-assumed.txt", text)
    assert text.count(ASSUMED_PAGES) == 1
    assert "owned (assumed)" in text


def test_platform_defects_match_their_golden(tmp_path: Path) -> None:
    """DEV's defects are listed by check, with the platform and how many pages."""
    run = golden_run(tmp_path)
    assert any(f.actor is Actor.PLATFORM and f.defect for f in run.findings)
    text = summary(run)
    check_golden("summary-platform.txt", text)
    assert (
        "DEV: 1 page has a defect in the check 'og:url agrees with the canonical URL' "
        "(peri.og.url_matches_canonical)." in " ".join(text.split())
    )
    assert not any(line.startswith("-   ") for line in text.splitlines()), (
        "a wrapped platform line repeats its bullet"
    )
    assert "- DEV: 1 page has a defect" in text


def test_an_unrecorded_run_matches_its_golden(tmp_path: Path) -> None:
    """With no store record, the summary says why and how to see everything."""
    text = summary(golden_run(tmp_path), UNRECORDED)
    check_golden("summary-unrecorded.txt", text)
    assert "not recorded (the store is read-only)" in text
    assert "cernis report --run" not in text
    assert "--output report.md" in text


# What it says


def test_the_order_of_the_sections(tmp_path: Path) -> None:
    """Header, sites, the article sentence, items, others, counts, then how to see everything."""
    text = summary(golden_run(tmp_path))
    marks = [
        "Cernis audit: run 20261030T120000Z-0a1b2c · Cernis ",
        "Sites",
        "Cernis audits each URL as an article.",
        "What you can act on (",
        OTHERS_HEADING,
        "Observed findings: ",
        "Not-determinable findings: ",
        "To see everything",
    ]
    assert [text.index(mark) for mark in marks] == sorted(text.index(mark) for mark in marks)


def test_items_are_the_reports_items_without_evidence(tmp_path: Path) -> None:
    """The same items as the report's section, each with its summary and check id."""
    run = golden_run(tmp_path)
    text = summary(run)
    full = report_markdown(run)
    assert "What you can act on (6)" in text
    assert "## What you can act on (6)" in full
    assert "Evidence" not in text
    assert "receipt r-" not in text


def test_no_platform_section_without_platform_defects(tmp_path: Path) -> None:
    """The section is left out when there are none."""
    run = run_of(tmp_path, [Target(url=PAGE, site=SiteType.WORDPRESS)])
    assert not any(f.actor is Actor.PLATFORM and f.defect for f in run.findings)
    assert OTHERS_HEADING not in summary(run)


def test_the_counts_are_the_runs(tmp_path: Path) -> None:
    """Observed and not-determinable findings, counted plainly."""
    run = golden_run(tmp_path)
    observed = sum(1 for f in run.findings if f.status is Status.OBSERVED)
    open_ = sum(1 for f in run.findings if f.status is Status.NOT_DETERMINABLE)
    text = summary(run)
    assert f"Observed findings: {observed}." in text
    assert f"Not-determinable findings: {open_}." in text


def test_a_recorded_run_names_commands_that_work(tmp_path: Path) -> None:
    """The HTML and Markdown forms of cernis report, for this run."""
    text = summary(golden_run(tmp_path))
    run_id = "20261030T120000Z-0a1b2c"
    assert f"  cernis report --run {run_id} --format html --output report.html" in text
    assert f"  cernis report --run {run_id} --output report.md" in text


def test_the_hint_names_a_non_default_store(tmp_path: Path) -> None:
    """A store given with --store is named, quoted when it has a space."""
    text = report_summary(golden_run(tmp_path), RECORDED, width=WIDTH, store=Path("my store"))
    assert '--store "my store" --format html' in text


# Width


def test_lines_wrap_at_the_width_and_a_url_is_never_cut(tmp_path: Path) -> None:
    """Every line fits, except a command or one holding a word longer than the width (a URL)."""
    run = golden_run(tmp_path)
    for width in (40, 60, 100):
        text = report_summary(run, RECORDED, width=width)
        for line in text.splitlines():
            if len(line) > width and not line.startswith(("  cernis ", "  --")):
                longest = max(line.split(), key=len)
                indent = len(line) - len(line.lstrip())
                assert indent + len(longest) > width - 12, line
        urls = re.findall(r"https?://\S+", report_summary(run, RECORDED, width=1000))
        joined = " ".join(text.split())
        for url in urls:
            assert url in joined


def test_the_width_falls_back_to_100(monkeypatch: pytest.MonkeyPatch) -> None:
    """When the terminal's size cannot be read, 100 columns."""
    monkeypatch.delenv("COLUMNS", raising=False)
    monkeypatch.setattr(sys, "__stdout__", None)
    from cernis.report import summary as module

    assert module.terminal_width() == 100


# Safety


def test_a_hostile_title_cannot_reach_the_terminal(tmp_path: Path) -> None:
    """An ANSI escape in a page's title is removed; no control character is printed."""
    hostile = "\x1b[2J\x1b]0;owned\x07Evil\x9b31m Title"
    page = fixture("two-canonicals").replace(b"A Post With Two Canonicals", hostile.encode("utf-8"))
    site = Site()
    site.add(PAGE, respond(200, page, HTML))
    run = audit(
        [Target(url=PAGE, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=fixed_clock(),  # type: ignore[arg-type]
    )
    text = summary(run)
    assert "Evil" in text.splitlines()[1]
    assert not re.search(r"[\x00-\x09\x0b-\x1f\x7f-\x9f]", text)
    assert "\x1b" not in text


def test_clean_removes_controls_and_leaves_markdown_punctuation() -> None:
    """C0 (but newline), DEL, and C1 controls go; plain text is not Markdown-escaped."""
    assert clean("a\x1b[31mb\x07c\x9bd\x7fe") == "a[31mbcde"
    assert clean("<b>x</b>\n  y @graph[0] `code`") == "<b>x</b> y @graph[0] `code`"


BIDI_CONTROLS = [
    "؜",
    "‎",
    "‏",
    *map(chr, range(0x202A, 0x202F)),
    *map(chr, range(0x2066, 0x206A)),
]
"""Every Unicode bidirectional control: ALM, LRM, RLM, LRE to RLO, and LRI to PDI."""


@pytest.mark.parametrize("control", BIDI_CONTROLS)
def test_clean_removes_every_bidirectional_control(control: str) -> None:
    """Each bidirectional control is removed, so a line shows in its real order."""
    assert clean(f"abc{control}def") == "abcdef"


def test_a_right_to_left_override_in_a_title_is_removed(tmp_path: Path) -> None:
    """A title with U+202E prints without it; the Markdown report is unchanged."""
    page = fixture("two-canonicals").replace(
        b"A Post With Two Canonicals", "Invoice ‮gnp.exe".encode()
    )
    site = Site()
    site.add(PAGE, respond(200, page, HTML))
    run = audit(
        [Target(url=PAGE, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=fixed_clock(),  # type: ignore[arg-type]
    )
    text = summary(run)
    assert "Title: Invoice gnp.exe" in text
    assert "‮" not in text
    assert "‮" in report_markdown(run)


# When it applies


def stub_renderers(monkeypatch: pytest.MonkeyPatch, terminal: bool) -> None:
    """Replace both renderers with markers, and say whether standard output is a terminal.

    :param monkeypatch: The patcher.
    :param terminal: Whether standard output is a terminal.
    """
    monkeypatch.setattr(cli, "report_markdown", lambda *a, **k: "FULL\n")
    monkeypatch.setattr(cli, "report_summary", lambda *a, **k: "SUMMARY\n")
    monkeypatch.setattr(cli, "_stdout_is_terminal", lambda: terminal)


def audit_args(tmp_path: Path, *extra: str) -> list[str]:
    """Build an ``audit`` command line for the two-canonicals page.

    :param tmp_path: The test's directory.
    :param *extra: More arguments.
    :return: The arguments.
    """
    return [
        "audit",
        PAGE,
        "--site-type",
        "wordpress",
        "--cache-dir",
        str(tmp_path / "c"),
        "--store",
        str(tmp_path / "s"),
        *extra,
    ]


@pytest.mark.parametrize(
    ("terminal", "extra", "expected"),
    [
        (True, [], "SUMMARY\n"),
        (False, [], "FULL\n"),
        (True, ["--full"], "FULL\n"),
        (False, ["--summary"], "SUMMARY\n"),
        (True, ["--summary"], "SUMMARY\n"),
        (False, ["--full"], "FULL\n"),
    ],
)
def test_the_summary_applies_only_at_a_terminal_unless_overridden(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    terminal: bool,
    extra: list[str],
    expected: str,
) -> None:
    """Markdown, no --output, and a terminal; --full and --summary override."""
    two_canonicals(monkeypatch)
    stub_renderers(monkeypatch, terminal)
    assert main(audit_args(tmp_path, *extra)) == 0
    assert capsys.readouterr().out == expected


def test_output_to_a_file_is_the_full_report_at_a_terminal(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """With --output the file holds the full report, even when standard output is a terminal."""
    two_canonicals(monkeypatch)
    stub_renderers(monkeypatch, True)
    out = tmp_path / "r.md"
    assert main(audit_args(tmp_path, "--output", str(out))) == 0
    assert out.read_text(encoding="utf-8") == "FULL\n"
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("fmt", ["json", "html"])
def test_other_formats_are_unchanged_at_a_terminal(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path, fmt: str
) -> None:
    """JSON and HTML are printed whole at a terminal."""
    two_canonicals(monkeypatch)
    stub_renderers(monkeypatch, True)
    assert main(audit_args(tmp_path, "--format", fmt)) == 0
    assert capsys.readouterr().out not in ("SUMMARY\n", "FULL\n")


def test_both_flags_are_a_usage_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """--full and --summary together are refused by the parser, exit 2."""
    two_canonicals(monkeypatch)
    with pytest.raises(SystemExit) as raised:
        main(audit_args(tmp_path, "--full", "--summary"))
    assert raised.value.code == 2
    assert "not allowed with argument" in capsys.readouterr().err


@pytest.mark.parametrize("fmt", ["json", "html"])
def test_summary_with_another_format_is_a_usage_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path, fmt: str
) -> None:
    """--summary is Markdown's; with json or html it is refused before any request."""
    two_canonicals(monkeypatch)
    assert main(audit_args(tmp_path, "--summary", "--format", fmt)) == 2
    assert "--summary" in capsys.readouterr().err
    assert not (tmp_path / "s").exists()


def test_piped_output_is_the_full_report_byte_for_byte(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """Not a terminal: standard output is today's Markdown report of the same run."""
    two_canonicals(monkeypatch)
    seen: list[tuple[Run, LedgerStatus]] = []
    real = report_markdown

    def keep(run: Run, ledger: LedgerStatus | None = None, **kwargs: object) -> str:
        """Render the real report, keeping what it was given.

        :param run: The run.
        :param ledger: The ledger status.
        :param **kwargs: Other arguments.
        :return: The report.
        """
        assert ledger is not None
        seen.append((run, ledger))
        return real(run, ledger=ledger)

    monkeypatch.setattr(cli, "report_markdown", keep)
    assert main(audit_args(tmp_path)) == 0
    out = capsys.readouterr().out
    ((run, ledger),) = seen
    assert out == report_markdown(run, ledger=ledger)
    assert LAST_SECTION in out


@pytest.mark.parametrize("command", ["pair", "pairs"])
def test_pair_and_pairs_print_the_summary_at_a_terminal(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    command: str,
) -> None:
    """The same rule on the other auditing commands."""
    two_canonicals(monkeypatch)
    monkeypatch.setattr(cli, "_stdout_is_terminal", lambda: True)
    common = ["--cache-dir", str(tmp_path / "c"), "--store", str(tmp_path / "s")]
    if command == "pair":
        argv = ["pair", "--original", PAGE, "--copy", COPY, "--original-site", "wordpress"]
        argv += ["--copy-site", "wordpress", *common]
    else:
        pair_map = tmp_path / "map.toml"
        pair_map.write_text(
            'format = 1\n\n[[site]]\nprefix = "https://blog.example.com/"\ntype = "wordpress"\n'
            f'\n[[pair]]\noriginal = {{ url = "{PAGE}" }}\ncopy = {{ url = "{COPY}" }}\n',
            encoding="utf-8",
        )
        argv = ["pairs", "--map", str(pair_map), *common]
    assert main(argv) == 0
    out = capsys.readouterr().out
    assert out.startswith("Cernis audit")
    assert "What you can act on (" in out
    assert f"--store {tmp_path / 's'}" in out or f'--store "{tmp_path / "s"}"' in out
    assert "## " not in out


def test_report_run_prints_the_summary_at_a_terminal(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """The report command follows the same rule, and --full prints the stored report."""
    two_canonicals(monkeypatch)
    out = tmp_path / "r.json"
    assert main(audit_args(tmp_path, "--format", "json", "--output", str(out))) == 0
    run_id = re.search(r'"id": "([^"]+)"', out.read_text(encoding="utf-8"))
    assert run_id is not None
    capsys.readouterr()
    monkeypatch.setattr(cli, "_stdout_is_terminal", lambda: True)
    store = ["--store", str(tmp_path / "s")]

    assert main(["report", "--run", run_id.group(1), *store]) == 0
    brief = capsys.readouterr().out
    assert brief.startswith("Cernis audit")
    assert f"cernis report --run {run_id.group(1)} --store" in brief

    assert main(["report", "--run", run_id.group(1), *store, "--full"]) == 0
    assert capsys.readouterr().out.startswith("# Cernis audit")


def test_the_default_store_is_not_named(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    """With the default store the command needs no --store."""
    two_canonicals(monkeypatch)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "_stdout_is_terminal", lambda: True)
    argv = ["audit", PAGE, "--site-type", "wordpress", "--cache-dir", str(tmp_path / "c")]
    assert main(argv) == 0
    out = capsys.readouterr().out
    assert "cernis report --run " in out
    assert "--store" not in out
