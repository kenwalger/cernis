"""Command-line interface for Cernis."""

import argparse
import contextlib
import io
import json
import re
import sys
import textwrap
import traceback
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path

from cernis import REPOSITORY_URL, __version__
from cernis.audit import AuditLimits, PairTarget, RunFetches, Target, audit
from cernis.checks.links import LinkLimits
from cernis.checks.registry import CHECKS, CheckSpec
from cernis.evaluate import C4Error, evaluate_c4, format_c4_json, format_c4_markdown
from cernis.fetch import FetchConfig, Fetcher, FetchError, FetchResult, RobotsDecision
from cernis.fetch.cache import DEFAULT_CACHE_DIR
from cernis.history.classify import DiffError, diff_runs
from cernis.history.report import format_diff_json, format_diff_markdown
from cernis.model import Receipt, Run, RunSource
from cernis.pairs import EXAMPLE_MAP, PairMap, PairMapError, load_pair_map
from cernis.parse import SitePrefix, SiteType
from cernis.parse.extractors import longest_prefix
from cernis.report import report_html, report_json, report_markdown
from cernis.report.actionable import FAIL_ON, any_assumed, fail_on_met
from cernis.report.json_report import receipt_as_dict
from cernis.report.layout import Rendered
from cernis.report.summary import report_summary
from cernis.sample import SampleError, counts_json, sample_dev_crossposts, write_map
from cernis.sources import Listing, SourceError, from_dev_user, from_sitemap
from cernis.store import (
    DEFAULT_STORE_DIR,
    LedgerStatus,
    LedgerStore,
    Recorded,
    RunWriter,
    StoreAnchorError,
    StoredEntry,
    StoreError,
    StoreIntegrityError,
    StoreLockedError,
    StoreTip,
    Verification,
    VerificationStatus,
    run_history,
    stored_runs,
)
from cernis.store.read import (
    ANCHOR_GAPS,
    anchor_gap,
    format_history_json,
    format_history_markdown,
    format_runs_json,
    format_runs_markdown,
)
from cernis.store.rebuild import UnknownRunError, stored_report
from cernis.urls import normalize_url

STATUS_MESSAGE = (
    "Cernis is a content discoverability auditor for published articles. It "
    "fetches an article and the things around it, runs deterministic checks, "
    "and reports what it observed, what it recommends, and what it cannot "
    "determine, with no scores and no predicted outcomes. "
    "Run `cernis --help` to see the commands. "
    f"Source and documentation: {REPOSITORY_URL}."
)


EXIT_FAIL_ON = 4
EXIT_INTERNAL_ERROR = 70
"""The exit code of any command that hits an internal error (Session 14b): an
exception Cernis did not expect, such as a run that breaks the model's rules.
It is ``EX_SOFTWARE`` from BSD's ``sysexits.h``, "internal software error",
and collides with no code a command returns (0 to 4)."""

ISSUES_URL = f"{REPOSITORY_URL}/issues"
"""Where an internal error asks to be reported."""
"""The exit code of an audit whose ``--fail-on`` condition is met (Session 13).
It collides with no code any command returns: 0, 1, 2, and ``store verify``'s 3."""

EXIT_CODES = (
    "Exit codes: 0 the audit ran and was recorded (whatever it found); "
    "1 it ran but was not recorded, or the store failed; "
    "2 a usage error, nothing to audit, a URL Cernis will not request at all (not an "
    "absolute http or https URL, or one with user information), a source that cannot be "
    "listed, the store in use by another command, or a report that cannot be written; "
    f"{EXIT_FAIL_ON} the --fail-on condition was met (the report is still written in full); "
    f"{EXIT_INTERNAL_ERROR} an internal error (a bug in Cernis; --debug shows the traceback). "
    "A URL that times out or answers with an error is a NOT_DETERMINABLE finding, not an "
    "error code. An error code wins over --fail-on, and NOT_DETERMINABLE findings never "
    "meet it."
)
"""What ``audit``, ``pair``, and ``pairs`` exit with, for their ``--help``."""

MAP_POINTER = (
    "`cernis pairs --help` shows a complete example map "
    "(docs/examples/cernis-map.toml in the repository; docs/PAIR-MAP.md has every key)"
)
"""Where a map error points the reader."""

ASSUMED_MET = (
    "the --fail-on condition was met on sites Cernis only assumed to be yours; "
    "declare them to confirm"
)
"""Said on standard error when a run that meets ``--fail-on`` has an assumed site."""


def _add_run_options(parser: argparse.ArgumentParser) -> None:
    """Add the report and fetch options every auditing command shares.

    :param parser: The subcommand's parser.
    """
    parser.add_argument(
        "--format",
        choices=("md", "json", "html"),
        default="md",
        help="report format: md and html for people, json for programs (default: md)",
    )
    parser.add_argument(
        "--output", type=Path, help="write the report to this file instead of standard output"
    )
    parser.add_argument(
        "--expanded",
        action="store_true",
        help="html: render every finding open, for printing and reading without clicking",
    )
    parser.add_argument(
        "--fail-on",
        choices=FAIL_ON,
        default="never",
        help=(
            "exit with code "
            f"{EXIT_FAIL_ON} when the run has: an AUTHOR defect (author-defect), anything "
            "in What you can act on (author-actionable), or any defect (any-defect); "
            "never by default. The report is written either way. Pages on sites Cernis "
            "assumed to be yours count as yours; declare the site type to be sure"
        ),
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"cache directory for conditional requests (default: {DEFAULT_CACHE_DIR})",
    )
    parser.add_argument(
        "--allow-loopback",
        action="store_true",
        help="allow loopback addresses, for testing against a local server",
    )
    _add_view_options(parser)
    _add_store_option(parser)
    parser.add_argument(
        "--max-links-per-page",
        type=_count,
        default=LinkLimits().per_page,
        metavar="N",
        help=f"check at most N article-body links per page (default: {LinkLimits().per_page})",
    )
    parser.add_argument(
        "--max-links-per-host",
        type=_count,
        default=LinkLimits().per_external_host,
        metavar="N",
        help=(
            "check at most N links per external host in the run "
            f"(default: {LinkLimits().per_external_host})"
        ),
    )
    parser.add_argument(
        "--max-sitemap-documents",
        type=_positive,
        default=AuditLimits().sitemap_documents,
        metavar="N",
        help=(
            "read at most N sitemap documents per site "
            f"(default: {AuditLimits().sitemap_documents})"
        ),
    )


def _add_view_options(parser: argparse.ArgumentParser) -> None:
    """Add ``--full`` and ``--summary``, which choose what a Markdown report prints.

    :param parser: The command's parser.
    """
    view = parser.add_mutually_exclusive_group()
    view.add_argument(
        "--full",
        dest="view",
        action="store_const",
        const="full",
        default="auto",
        help="md: print the full report at a terminal, not the summary",
    )
    view.add_argument(
        "--summary",
        dest="view",
        action="store_const",
        const="summary",
        help=(
            "md: print the summary even when standard output is not a terminal, or to "
            "--output. Without either, a terminal gets the summary and anything else "
            "(a pipe, a file, --output) the full report"
        ),
    )


def _stdout_is_terminal() -> bool:
    """Tell whether standard output is a terminal.

    :return: Whether it is; ``False`` for a stream with no ``isatty``.
    """
    isatty = getattr(sys.stdout, "isatty", None)
    return bool(isatty()) if callable(isatty) else False


def _wants_summary(output_format: str, output: Path | None, view: str) -> bool:
    """Choose between the summary and the full Markdown report (Session 15).

    :param output_format: The report format.
    :param output: The output file, or ``None`` for standard output.
    :param view: ``auto``, ``full`` (``--full``), or ``summary`` (``--summary``).
    :return: Whether to print the summary: when asked, or for Markdown to a
        terminal with no ``--output`` unless ``--full`` was given.
    """
    if output_format != "md" or view == "full":
        return False
    return view == "summary" or (output is None and _stdout_is_terminal())


def _summary_refused(command: str, output_format: str, view: str) -> bool:
    """Refuse ``--summary`` with a format other than Markdown, a usage error.

    :param command: The command name, for the message.
    :param output_format: The report format.
    :param view: The view option.
    :return: Whether the command must stop (exit 2).
    """
    if view != "summary" or output_format == "md":
        return False
    print(f"cernis {command}: --summary is for --format md, not {output_format}", file=sys.stderr)
    return True


def _named_store(store: Path) -> Path | None:
    """Name a store in the summary's command only when it is not the default.

    :param store: The store directory.
    :return: The store, or ``None`` for the default.
    """
    return None if store == DEFAULT_STORE_DIR else store


def _add_output_option(parser: argparse.ArgumentParser) -> None:
    """Add ``--output``, for the commands that read the store.

    :param parser: The command's parser.
    """
    parser.add_argument(
        "--output", type=Path, help="write the output to this file instead of standard output"
    )


def _add_store_option(parser: argparse.ArgumentParser) -> None:
    """Add ``--store``, the receipt store directory.

    :param parser: The subcommand's parser.
    """
    parser.add_argument(
        "--store",
        type=Path,
        default=DEFAULT_STORE_DIR,
        metavar="DIR",
        help=f"the receipt store directory (default: {DEFAULT_STORE_DIR})",
    )


def _expected_tip(text: str) -> StoreTip:
    """Read ``SEQUENCE:HASH``, for ``--expected-tip``.

    :param text: The argument.
    :return: The tip.
    :raises argparse.ArgumentTypeError: If it is not a sequence number, a
        colon, and a hash.
    """
    sequence, colon, entry_hash = text.partition(":")
    if (
        not colon
        or not sequence.isdigit()
        or int(sequence) < 1
        or re.fullmatch(r"[0-9a-fA-F]{64}", entry_hash) is None
    ):
        raise argparse.ArgumentTypeError(
            f"must be SEQUENCE:HASH, a sequence of at least 1 and a SHA-256, got {text!r}"
        )
    return StoreTip(sequence=int(sequence), entry_hash=entry_hash.lower())


def _add_listing_options(parser: argparse.ArgumentParser) -> None:
    """Add ``--limit`` and ``--list-only``, for commands that list URLs from a source.

    :param parser: The subcommand's parser.
    """
    parser.add_argument(
        "--limit", type=_positive, metavar="N", help="list at most N URLs from the source"
    )
    parser.add_argument(
        "--list-only",
        action="store_true",
        help="print what the source lists and stop after the listing requests",
    )


def _count(text: str) -> int:
    """Read a whole number that may be zero, for argparse.

    :param text: The argument.
    :return: The number.
    :raises argparse.ArgumentTypeError: If it is not a whole number of zero or more.
    """
    if not text.isdigit():
        raise argparse.ArgumentTypeError(f"must be a whole number of zero or more, got {text!r}")
    return int(text)


def _positive(text: str) -> int:
    """Read a whole number of at least 1, for argparse.

    :param text: The argument.
    :return: The number.
    :raises argparse.ArgumentTypeError: If it is not a whole number of at least 1.
    """
    if not text.isdigit() or int(text) < 1:
        raise argparse.ArgumentTypeError(f"must be a whole number of at least 1, got {text!r}")
    return int(text)


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the ``cernis`` command.

    :return: The configured argument parser.
    """
    parser = argparse.ArgumentParser(
        prog="cernis",
        description="A content discoverability auditor for published articles.",
        epilog=(
            f"Every command exits {EXIT_INTERNAL_ERROR} on an internal error: something "
            "Cernis did not expect, which is a bug. It prints one line saying what it was "
            f"and asks you to report it at {ISSUES_URL}, with the command and the output "
            "of cernis --version. --debug, anywhere on the command line, shows the full "
            "traceback."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help=f"on an internal error (exit {EXIT_INTERNAL_ERROR}), show the full traceback",
    )
    commands = parser.add_subparsers(dest="command", metavar="<command>")
    checks = commands.add_parser(
        "checks",
        help="list every check with its id, family, version, and status",
        description="List every registered check.",
    )
    checks.add_argument(
        "--format",
        choices=("table", "json"),
        default="table",
        help="output format (default: table)",
    )
    audit_parser = commands.add_parser(
        "audit",
        epilog=EXIT_CODES,
        help="audit published articles and report what was observed, recommended, and unknown",
        description=(
            "Fetch each URL politely, run the peritext checks on every page read whole, "
            "and report the findings."
        ),
    )
    audit_parser.add_argument(
        "urls", nargs="*", metavar="url", help="an absolute http or https URL"
    )
    audit_parser.add_argument(
        "--from-sitemap",
        metavar="URL",
        help="audit the pages a sitemap (or sitemap index) lists, instead of URLs",
    )
    audit_parser.add_argument(
        "--include-prefix",
        metavar="PREFIX",
        help="with --from-sitemap, only the pages at or under this URL prefix",
    )
    audit_parser.add_argument(
        "--from-dev-user",
        metavar="USERNAME",
        help="audit a DEV user's published articles (DEV's public API), instead of URLs",
    )
    audit_parser.add_argument(
        "--site-type",
        choices=[site.value for site in SiteType],
        help="declare the site type of every URL given (overrides host detection)",
    )
    audit_parser.add_argument(
        "--map",
        type=Path,
        metavar="FILE",
        help=(
            "a pair map (docs/PAIR-MAP.md) whose per-URL site types and [[site]] prefix "
            "rules apply; --site-type overrides both"
        ),
    )
    _add_listing_options(audit_parser)
    pair_parser = commands.add_parser(
        "pair",
        epilog=EXIT_CODES,
        help="audit an original and its copy, then check the copy names the original",
        description=(
            "Audit both pages (every peritext check), check each page's canonical and "
            "og:image, then run the pair check: the copy's canonical against the original, "
            "and the original's against itself."
        ),
    )
    pair_parser.add_argument("--original", required=True, metavar="URL", help="the original")
    pair_parser.add_argument("--copy", required=True, metavar="URL", help="the copy")
    site_choices = [site.value for site in SiteType]
    pair_parser.add_argument(
        "--original-site", choices=site_choices, help="declare the original's site type"
    )
    pair_parser.add_argument(
        "--copy-site", choices=site_choices, help="declare the copy's site type"
    )
    pair_parser.add_argument(
        "--map",
        type=Path,
        metavar="FILE",
        help="a pair map whose site types and [[site]] prefix rules apply",
    )
    pairs_parser = commands.add_parser(
        "pairs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            textwrap.fill(EXIT_CODES, 78)
            + "\n\nAn example map (also docs/examples/cernis-map.toml in the repository):\n\n"
            + textwrap.indent(EXAMPLE_MAP, "  ")
        ),
        help="audit every [[pair]] in a pair map, or a DEV user's cross-posts, in one run",
        description=textwrap.fill(
            "Audit every original and copy listed in a pair map (docs/PAIR-MAP.md), or every "
            "DEV article of a user whose canonical URL names a page off dev.to.",
            78,
        ),
    )
    pairs_parser.add_argument(
        "--map",
        type=Path,
        metavar="FILE",
        help="the pair map; with --from-dev-user, only its site types and prefix rules apply",
    )
    pairs_parser.add_argument(
        "--from-dev-user",
        metavar="USERNAME",
        help="pair each of this DEV user's cross-posted articles with its original",
    )
    _add_listing_options(pairs_parser)
    for sub in (audit_parser, pair_parser, pairs_parser):
        _add_run_options(sub)
    runs = commands.add_parser(
        "runs",
        help="list the runs in the receipt store",
        description="List every complete run in the receipt store, read back verified.",
    )
    history = commands.add_parser(
        "history",
        help="list every stored run that audited a URL, with its findings for it",
        description=(
            "List every complete run in the receipt store that audited the URL, each with "
            "its findings about it, by finding key."
        ),
    )
    history.add_argument("url", help="the URL, compared after Cernis's URL normalization")
    for sub in (runs, history):
        sub.add_argument(
            "--format", choices=("md", "json"), default="md", help="output format (default: md)"
        )
        _add_output_option(sub)
        _add_store_option(sub)
    runs.add_argument(
        "--limit", type=_positive, metavar="N", help="list only the most recent N runs"
    )
    report = commands.add_parser(
        "report",
        help="render a stored run's report again, from the store alone",
        description=(
            "Render the report of a run in the receipt store, with no request: the store is "
            "verified first, and every finding keeps the check version it was recorded with. "
            "JSON is the report the run wrote, byte for byte; Markdown and HTML add a line "
            "saying they were rendered from the store."
        ),
        epilog=(
            "Exit codes: 0 rendered; 1 the store failed verification, could not be read, or "
            "the run cannot be rebuilt from it; 2 a usage error, a run id the store does not "
            "hold (cernis runs lists them), or a report that cannot be written; "
            f"{EXIT_NOT_DETERMINABLE} --format json for a run whose stored records lack part "
            "of the JSON report (older runs; md and html say what is missing); "
            f"{EXIT_FAIL_ON} the --fail-on condition was met (the report is still written)."
        ),
    )
    report.add_argument("--run", required=True, metavar="RUN", help="the run's id")
    report.add_argument(
        "--format",
        choices=REPORT_FORMATS,
        default="md",
        help="md (or markdown) and html for people, json for programs (default: md)",
    )
    report.add_argument(
        "--expanded", action="store_true", help="html: render every finding open, for printing"
    )
    _add_view_options(report)
    report.add_argument(
        "--fail-on",
        choices=FAIL_ON,
        default="never",
        help=f"exit with code {EXIT_FAIL_ON} on this condition, as for audit (default: never)",
    )
    _add_output_option(report)
    _add_store_option(report)
    diff = commands.add_parser(
        "diff",
        help="compare two stored runs of a URL and classify what changed",
        description=(
            "Compare two stored runs that audited the URL (by default the two most "
            "recent): the page change, classified by who caused it, and each finding "
            "change, with its cause (DESIGN.md section 5)."
        ),
    )
    diff.add_argument("url", help="the URL, compared after Cernis's URL normalization")
    diff.add_argument("--from", dest="from_run", metavar="RUN", help="the earlier run's id")
    diff.add_argument("--to", dest="to_run", metavar="RUN", help="the later run's id")
    diff.add_argument(
        "--format", choices=("md", "json"), default="md", help="output format (default: md)"
    )
    _add_output_option(diff)
    _add_store_option(diff)
    store = commands.add_parser(
        "store", help="check the receipt store", description="Check the receipt store."
    )
    store_commands = store.add_subparsers(dest="store_command", metavar="<command>", required=True)
    verify = store_commands.add_parser(
        "verify",
        help="verify the whole ledger against its tip anchor",
        description=(
            "Verify every entry of the ledger, and check that the anchored tip is still "
            "there, so a ledger cut short is caught. Exit 0 when verified, 1 when "
            "verification fails, and 3 when it is not determinable (no anchor)."
        ),
    )
    verify.add_argument(
        "--expected-tip",
        type=_expected_tip,
        metavar="SEQUENCE:HASH",
        help="a tip kept elsewhere, checked instead of the anchor file",
    )
    _add_store_option(verify)
    evaluate = commands.add_parser(
        "evaluate",
        help="evaluate a claim mechanically over a stored run",
        description="Evaluate one of DESIGN.md section 8's claims over a stored run.",
    )
    claims = evaluate.add_subparsers(dest="claim", metavar="<claim>", required=True)
    c4 = claims.add_parser(
        "c4",
        help="claim C-4: the three statuses are used honestly",
        description=(
            "Read one run back from the store, verified, and check claim C-4's four rules "
            "over every finding: recommendations rest on observed findings of the run, "
            "pass the no-promise test, every not-determinable finding says why, what, and "
            "what was tried or needed, and no finding carries another status's field. "
            "Exit 0 when every rule holds, 1 on a violation or a store that fails "
            "verification, and 2 for a run that is not in the store."
        ),
    )
    c4.add_argument("--run", required=True, metavar="RUN", help="the run's id")
    c4.add_argument(
        "--format", choices=("md", "json"), default="md", help="output format (default: md)"
    )
    _add_output_option(c4)
    _add_store_option(c4)
    sample = commands.add_parser(
        "sample",
        help="list a sample of articles for a claim, from a public listing only",
        description="Build a claim's sample from a public listing, without fetching any article.",
    )
    samples = sample.add_subparsers(dest="sample", metavar="<sample>", required=True)
    crossposts = samples.add_parser(
        "dev-crossposts",
        help="claims C-7 and C-1b: one day of DEV's latest feed, and its cross-posts",
        description=(
            "Read DEV's latest-articles feed, paced at one request per second or slower, "
            "until it passes the day; count the day's articles by canonical URL (C-7), and "
            "write a pair map of its cross-posts, one per author, in feed order (C-1b). "
            "Never fetches an article. Exit 0 when the sample is complete, 1 when it is not "
            "(nothing is written), 2 for bad arguments."
        ),
    )
    crossposts.add_argument(
        "--date",
        required=True,
        type=date.fromisoformat,
        metavar="YYYY-MM-DD",
        help="the sample day, in UTC; it must have ended",
    )
    crossposts.add_argument(
        "--limit", type=_positive, default=25, metavar="N", help="the most pairs (default: 25)"
    )
    crossposts.add_argument(
        "--exclude-user",
        action="append",
        default=[],
        metavar="USERNAME",
        help="a DEV username never sampled (repeatable)",
    )
    crossposts.add_argument(
        "--output", required=True, type=Path, metavar="MAP", help="the pair map to write"
    )
    crossposts.add_argument(
        "--counts", required=True, type=Path, metavar="FILE", help="the counts file to write"
    )
    crossposts.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"cache directory for conditional requests (default: {DEFAULT_CACHE_DIR})",
    )
    fetch = commands.add_parser(
        "fetch",
        help="fetch one URL politely and print its receipts, for manual checking",
        description=(
            "Fetch one URL, checking robots.txt first, and print every receipt: "
            "robots.txt fetches, then one per attempt at the URL."
        ),
    )
    fetch.add_argument("url", help="an absolute http or https URL")
    fetch.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="output format (default: text)",
    )
    fetch.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"cache directory for conditional requests (default: {DEFAULT_CACHE_DIR})",
    )
    fetch.add_argument(
        "--allow-loopback",
        action="store_true",
        help=(
            "allow loopback addresses (127.0.0.0/8, ::1), for testing against a local "
            "server; every other non-public address is still refused"
        ),
    )
    return parser


def format_checks_table(checks: Sequence[CheckSpec]) -> str:
    """Render checks as a plain-text table.

    :param checks: The checks to list.
    :return: A header row and one row per check, columns aligned.
    """
    rows = [("ID", "FAMILY", "VERSION", "IMPLEMENTED")] + [
        (c.id, c.family.value, c.version, "yes" if c.implemented else "no") for c in checks
    ]
    widths = [max(len(row[i]) for row in rows) for i in range(3)]
    return "\n".join(
        "  ".join(cell.ljust(width) for cell, width in zip(row[:3], widths, strict=True))
        + "  "
        + row[3]
        for row in rows
    )


def format_checks_json(checks: Sequence[CheckSpec]) -> str:
    """Render checks as JSON.

    :param checks: The checks to list.
    :return: A JSON object with the Cernis version and one entry per check.
    """
    payload = {
        "cernis_version": __version__,
        "checks": [
            {
                "id": c.id,
                "family": c.family.value,
                "version": c.version,
                "implemented": c.implemented,
                "description": c.description,
            }
            for c in checks
        ],
    }
    return json.dumps(payload, indent=2)


def _decision_as_dict(decision: RobotsDecision) -> dict[str, object]:
    """Represent a robots decision as JSON-ready data.

    :param decision: The decision.
    :return: Its fields.
    """
    return {
        "url": decision.url,
        "robots_url": decision.robots_url,
        "allowed": decision.allowed,
        "basis": decision.basis.value,
        "receipt_id": decision.receipt_id,
        "rule": decision.rule,
        "matcher_version": decision.matcher_version,
    }


def format_fetch_json(result: FetchResult) -> str:
    """Render a fetch result as JSON.

    :param result: The result.
    :return: A JSON object with the robots decisions, every receipt, and the
        reason for each refused address.
    """
    payload = {
        "cernis_version": __version__,
        "requested_url": result.requested_url,
        "disallowed_url": result.disallowed_url,
        "robots": [_decision_as_dict(decision) for decision in result.robots],
        "robots_receipts": [receipt_as_dict(receipt) for receipt in result.robots_receipts],
        "receipts": [receipt_as_dict(receipt) for receipt in result.receipts],
        "refusals": [
            {"receipt_id": refusal.receipt_id, "url": refusal.url, "reason": refusal.reason}
            for refusal in result.refusals
        ],
    }
    return json.dumps(payload, indent=2)


def _format_receipt_text(receipt: Receipt, label: str) -> list[str]:
    """Render one receipt as indented lines.

    :param receipt: The receipt.
    :param label: What the receipt is for, shown after its id.
    :return: The lines.
    """
    lines = [f"receipt {receipt.id} ({label})"]
    for name, value in receipt_as_dict(receipt).items():
        if name == "id":
            continue
        if name == "redirect_chain":
            value = " -> ".join(receipt.redirect_chain) or "(none)"
        elif name == "headers":
            value = "; ".join(f"{key}: {text}" for key, text in receipt.headers) or "(none)"
        lines.append(f"  {name}: {value}")
    return lines


def format_fetch_text(result: FetchResult) -> str:
    """Render a fetch result as plain text.

    :param result: The result.
    :return: robots.txt receipts, robots decisions, then the URL's receipts.
    """
    lines: list[str] = []
    for receipt in result.robots_receipts:
        lines += _format_receipt_text(receipt, "robots.txt")
    for decision in result.robots:
        verdict = "allowed" if decision.allowed else "disallowed"
        line = f"robots: {decision.url} {verdict} ({decision.basis.value}, {decision.receipt_id})"
        if decision.rule is not None:
            line += f" by {decision.rule!r}"
        lines.append(line)
    for number, receipt in enumerate(result.receipts, start=1):
        lines += _format_receipt_text(receipt, f"attempt {number}")
    for refusal in result.refusals:
        lines.append(f"refused ({refusal.receipt_id}): {refusal.url}: {refusal.reason}")
    if result.disallowed_url is not None:
        lines.append(f"not fetched: robots.txt disallows {result.disallowed_url}")
    return "\n".join(lines)


def _utc_now() -> datetime:
    """Read the current time, in UTC.

    :return: Now.
    """
    return datetime.now(UTC)


def run_sample_crossposts(
    day: date, limit: int, exclude: Sequence[str], output: Path, counts: Path, cache_dir: Path
) -> int:
    """Sample one day of DEV's feed for claims C-7 and C-1b, and write the map and counts.

    :param day: The sample day, in UTC.
    :param limit: The most pairs.
    :param exclude: Usernames never sampled.
    :param output: The pair map to write.
    :param counts: The counts file to write.
    :param cache_dir: The cache directory.
    :return: 0 when the sample is complete and written, 1 when it is not.
    """
    try:
        with Fetcher(FetchConfig(cache_dir=cache_dir)) as fetcher:
            result = sample_dev_crossposts(
                fetcher.fetch, day=day, now=_utc_now(), limit=limit, exclude=tuple(exclude)
            )
    except (SampleError, FetchError) as exc:
        print(
            f"cernis sample: the sample is incomplete, so nothing was written: {exc}",
            file=sys.stderr,
        )
        return 1
    c = result.counts
    if result.pairs:
        write_map(result, output)
    counts.write_text(counts_json(result), encoding="utf-8", newline="\n")
    print(
        f"cernis sample: {day} (UTC), {c.pages_read} feed pages: {c.articles_on_day} articles "
        f"that day, {c.canonical_off_dev} with a canonical URL off dev.to, "
        f"{c.canonical_on_dev} on dev.to, {c.canonical_missing} with none; "
        f"{c.pairs} pairs (limit {limit})"
        + (f", map written to {output}" if result.pairs else ", so no map was written")
        + f"; counts written to {counts}."
    )
    return 0


def run_fetch(url: str, cache_dir: Path, output_format: str, allow_loopback: bool = False) -> int:
    """Fetch one URL and print the result.

    :param url: The URL.
    :param cache_dir: The cache directory.
    :param output_format: ``text`` or ``json``.
    :param allow_loopback: Whether loopback addresses are allowed.
    :return: The exit code: 0 when the fetch ran (whatever it found), 2 when
        the URL cannot be fetched at all.
    """
    try:
        config = FetchConfig(cache_dir=cache_dir, allow_loopback=allow_loopback)
        with Fetcher(config) as fetcher:
            result = fetcher.fetch(url)
    except FetchError as exc:
        print(f"cernis fetch: {exc}", file=sys.stderr)
        return 2
    print(format_fetch_json(result) if output_format == "json" else format_fetch_text(result))
    return 0


@dataclass(frozen=True, kw_only=True)
class RunOptions:
    """Report, fetch, and limit options shared by ``audit``, ``pair``, and ``pairs``.

    :param command: The command name, for messages.
    :param output_format: ``md`` or ``json``.
    :param output: The file to write, or ``None`` for standard output.
    :param cache_dir: The cache directory.
    :param allow_loopback: Whether loopback addresses are allowed.
    :param limits: The limits on fetches around each page.
    :param store: The receipt store directory.
    :param fail_on: The ``--fail-on`` condition.
    :param expanded: For HTML, render every finding open (``--expanded``).
    :param view: ``auto``, ``full``, or ``summary``: what Markdown prints
        (:func:`_wants_summary`).
    """

    command: str
    output_format: str
    output: Path | None
    cache_dir: Path
    allow_loopback: bool = False
    limits: AuditLimits = field(default_factory=AuditLimits)
    store: Path = DEFAULT_STORE_DIR
    fail_on: str = "never"
    expanded: bool = False
    view: str = "auto"


def _load_map(pair_map: Path | None, command: str) -> PairMap | None:
    """Load a pair map, printing the problem if it cannot be loaded.

    :param pair_map: The file, or ``None``.
    :param command: The command name, for the message.
    :return: The map, an empty map when none was given, or ``None`` if it
        failed to load.
    """
    if pair_map is None:
        return PairMap(pairs=())
    try:
        return load_pair_map(pair_map)
    except PairMapError as exc:
        message = str(exc)
        if str(pair_map) not in message:
            message = f"{pair_map}: {message}"
        print(f"cernis {command}: {message}", file=sys.stderr)
        print(f"cernis {command}: {MAP_POINTER}", file=sys.stderr)
        return None


def _site_for(url: str, declared: SiteType | None, pair_map: PairMap) -> SiteType | None:
    """Return a URL's declared site type: the command line's, else its own in the map.

    :param url: The URL.
    :param declared: The site type given on the command line, if any.
    :param pair_map: The pair map.
    :return: The site type, or ``None`` to use prefix rules and the host.
    """
    return declared or pair_map.site_types().get(normalize_url(url))


Work = Callable[[RunFetches, RunWriter], int]
"""What a command does with the run's fetches and the store's writer; returns the exit code."""


def _loopback_refused(options: RunOptions, source: "SourceOptions") -> bool:
    """Refuse loopback with a URL source, and warn about it otherwise.

    ``--allow-loopback`` opens the address screen for every fetch in the run,
    including the links, canonicals, and sitemaps the pages name. With a
    sitemap or a DEV user as the source, Cernis does not choose those pages,
    so the combination is refused.

    :param options: The shared options.
    :param source: The URL source options.
    :return: Whether the command must stop (exit 2).
    """
    if not options.allow_loopback:
        return False
    if source.from_sitemap is not None or source.from_dev_user is not None:
        print(
            f"cernis {options.command}: --allow-loopback cannot be combined with "
            "--from-sitemap or --from-dev-user",
            file=sys.stderr,
        )
        return True
    print(
        f"cernis {options.command}: warning: with --allow-loopback, links, canonicals, and "
        "sitemaps the pages name may reach services on this machine",
        file=sys.stderr,
    )
    return False


class _NoWriter:
    """Stands in for the store's writer when a command records nothing (``--list-only``)."""

    def record(self, run: Run, *, command: str | None = None) -> Recorded:
        """Refuse: a listing makes no run.

        :param run: The run.
        :param command: The command.
        :return: Never returns.
        :raises StoreError: Always.
        """
        raise StoreError(f"run {run.id}: this command records nothing")


def _with_fetches(options: RunOptions, work: Work, *, records: bool = True) -> int:
    """Open one fetcher for the run, and do the work with it.

    :param options: The shared options.
    :param work: The work.
    :param records: Whether the work records a run; ``False`` for
        ``--list-only``, which then opens no store at all.
    :return: The work's exit code, or 2 when a URL cannot be fetched at all,
        a source cannot be listed, or another command is writing to the store.
        The store's writer is taken before anything is fetched, so a second
        writer is refused at once.
    """
    config = FetchConfig(cache_dir=options.cache_dir, allow_loopback=options.allow_loopback)
    try:
        store = (
            LedgerStore(options.store).writer() if records else contextlib.nullcontext(_NoWriter())
        )
        with store as writer, Fetcher(config) as fetcher:
            return work(RunFetches(fetcher), writer)
    except (FetchError, SourceError, StoreLockedError) as exc:
        print(f"cernis {options.command}: {exc}", file=sys.stderr)
        return 2
    except StoreError as exc:
        print(f"cernis {options.command}: {exc}", file=sys.stderr)
        return 1


def _write(options: RunOptions, text: str) -> int:
    """Write a report or listing to the output file or standard output.

    :param options: The shared options.
    :param text: The text.
    :return: 0, or 2 when the file cannot be written.
    """
    return _emit(options.command, options.output, text)


def _emit(command: str, output: Path | None, text: str) -> int:
    """Write a command's text to a file, in UTF-8, or to standard output.

    :param command: The command name, for messages.
    :param output: The file, or ``None`` for standard output.
    :param text: The text.
    :return: 0, or 2 when the file cannot be written.
    """
    if output is None:
        sys.stdout.write(text)
        return 0
    try:
        output.write_text(text, encoding="utf-8")
    except OSError as exc:
        print(f"cernis {command}: cannot write {output}: {exc}", file=sys.stderr)
        return 2
    return 0


def _use_utf8() -> None:
    """Make standard output and standard error write UTF-8, whatever the code page.

    A redirected stream on Windows takes the locale's code page (cp1252 on
    most machines), which garbles or refuses characters such as the middle
    dot in reports. A stream that is not a text wrapper (an embedding host's
    replacement) is left as it is. Each stream keeps its own error handler
    (standard error's is ``backslashreplace``), which ``reconfigure`` would
    otherwise reset to ``strict``.
    """
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors=stream.errors)


def _run_clock() -> datetime:
    """Read the time a run starts and finishes, in UTC.

    :return: The current time.
    """
    return datetime.now(UTC)


def _record(writer: RunWriter, run: Run, command: str) -> Recorded:
    """Record a completed run in the store.

    :param writer: The store's writer.
    :param run: The run.
    :param command: The command that made it, kept in the run record.
    :return: What was recorded.
    """
    return writer.record(run, command=command)


def _ledger_status(options: RunOptions, writer: RunWriter, run: Run) -> LedgerStatus:
    """Record a run, print the outcome, and say it for the report.

    A failure is never silent: it is printed here and stated in the report.

    :param options: The shared options.
    :param writer: The store's writer.
    :param run: The run.
    :return: Whether the run was recorded, with the tip or the reason.
    """
    try:
        recorded = _record(writer, run, options.command)
    except StoreAnchorError as exc:
        print(f"cernis {options.command}: {exc}", file=sys.stderr)
        return LedgerStatus(
            recorded=True, tip=exc.tip, reason=f"the anchor could not be written: {exc}"
        )
    except StoreError as exc:
        print(f"cernis {options.command}: run {run.id} was not recorded: {exc}", file=sys.stderr)
        return LedgerStatus(recorded=False, reason=str(exc))
    before = recorded.checked_before
    if before.status is VerificationStatus.NOT_DETERMINABLE:
        print(
            f"cernis {options.command}: before this run, the ledger was not determinable: "
            f"{before.note}",
            file=sys.stderr,
        )
    print(
        f"cernis {options.command}: recorded run {run.id} in {options.store}: tip {recorded.tip}",
        file=sys.stderr,
    )
    return LedgerStatus(recorded=True, tip=recorded.tip, checked_before=before.status)


def _audit_and_write(
    options: RunOptions,
    fetches: RunFetches,
    writer: RunWriter,
    targets: Sequence[Target],
    pairs: Sequence[PairTarget],
    prefixes: Sequence[SitePrefix],
    sources: Sequence[RunSource] = (),
) -> int:
    """Run an audit and write its report.

    :param options: The shared options.
    :param fetches: The run's fetches.
    :param writer: The store's writer; the run is recorded before the report
        is written, and the report says whether it was.
    :param targets: Single pages.
    :param pairs: Original and copy pairs.
    :param prefixes: Prefix rules.
    :param sources: Where the URLs came from.
    :return: The exit code: 0 when the audit ran (whatever it found) and was
        recorded, 1 when it ran but could not be recorded (or was recorded
        and its anchor could not be written), 2 when there is nothing to
        audit or the report cannot be written, and :data:`EXIT_FAIL_ON` when
        it would be 0 and the ``--fail-on`` condition is met.
    """
    if not targets and not pairs:
        print(f"cernis {options.command}: nothing to audit", file=sys.stderr)
        return 2
    run = audit(
        targets,
        fetches.fetcher,
        now=lambda: _run_clock(),
        prefixes=prefixes,
        pairs=pairs,
        limits=options.limits,
        fetches=fetches,
        sources=sources,
    )
    status = _ledger_status(options, writer, run)
    if options.output_format == "json":
        text = report_json(run, ledger=status)
    elif options.output_format == "html":
        text = report_html(run, ledger=status, expanded=options.expanded)
    elif _wants_summary(options.output_format, options.output, options.view):
        text = report_summary(run, ledger=status, store=_named_store(options.store))
    else:
        text = report_markdown(run, ledger=status)
    written = _write(options, text)
    code = written or (0 if status.recorded and status.reason is None else 1)
    # An error code wins; only a clean run can report the --fail-on condition.
    if code == 0 and fail_on_met(run, options.fail_on):
        if any_assumed(run):
            print(f"cernis {options.command}: {ASSUMED_MET}", file=sys.stderr)
        return EXIT_FAIL_ON
    return code


def _run_and_write(
    options: RunOptions,
    targets: Sequence[Target],
    pairs: Sequence[PairTarget],
    prefixes: Sequence[SitePrefix],
) -> int:
    """Run an audit of given URLs and write its report.

    :param options: The shared options.
    :param targets: Single pages.
    :param pairs: Original and copy pairs.
    :param prefixes: Prefix rules.
    :return: The exit code, as for :func:`_audit_and_write`; also 2 when a
        page URL cannot be fetched at all.
    """
    return _with_fetches(
        options,
        lambda fetches, writer: _audit_and_write(
            options, fetches, writer, targets, pairs, prefixes
        ),
    )


def format_listing(listing: Listing, fetches: RunFetches, *, pairs_only: bool = False) -> str:
    """Render what a source listed, for ``--list-only``.

    :param listing: The listing.
    :param fetches: The run's fetches, for the receipts.
    :param pairs_only: For ``pairs --from-dev-user``: show the pairs formed.
    :return: The text, with a trailing newline.
    """
    source = listing.source
    what = "DEV user" if source.kind == "dev-user" else "sitemap"
    lines = [f"Source: {what} {source.query}", "", "Requests:", ""]
    for rid in source.receipt_ids:
        receipt = fetches.receipts[rid]
        answer = receipt.status_code if receipt.status_code is not None else receipt.error_kind
        lines.append(f"- {rid}: {receipt.requested_url} ({answer})")
    if pairs_only:
        crossed = [a for a in listing.articles if a.original is not None]
        lines += ["", f"Pairs ({len(crossed)}):", ""]
        lines += [f"- original {a.original}; copy {a.url}" for a in crossed]
    else:
        lines += ["", f"URLs ({len(source.listed)}):", ""]
        lines += [f"- {url}" for url in source.listed]
    if source.notes:
        lines += ["", f"Notes ({len(source.notes)}):", ""]
        lines += [f"- {note.url}: {note.note}" for note in source.notes]
    return "\n".join(lines) + "\n"


def format_listing_json(listing: Listing, *, pairs_only: bool = False) -> str:
    """Render what a source listed as JSON, for ``--list-only --format json``.

    :param listing: The listing.
    :param pairs_only: For ``pairs --from-dev-user``: include the pairs formed.
    :return: The JSON, with a trailing newline.
    """
    source = listing.source
    payload: dict[str, object] = {
        "cernis_version": __version__,
        "source": {"kind": source.kind, "query": source.query},
        "receipt_ids": list(source.receipt_ids),
        "listed": list(source.listed),
        "notes": [{"url": note.url, "note": note.note} for note in source.notes],
    }
    if pairs_only:
        payload["pairs"] = [
            {"original": a.original, "copy": a.url}
            for a in listing.articles
            if a.original is not None
        ]
    return json.dumps(payload, indent=2) + "\n"


def _show_listing(
    options: RunOptions, listing: Listing, fetches: RunFetches, pairs_only: bool
) -> int:
    """Write a listing for ``--list-only``.

    :param options: The shared options.
    :param listing: The listing.
    :param fetches: The run's fetches.
    :param pairs_only: Whether the command forms pairs.
    :return: The exit code from writing it.
    """
    if options.output_format == "json":
        return _write(options, format_listing_json(listing, pairs_only=pairs_only))
    return _write(options, format_listing(listing, fetches, pairs_only=pairs_only))


@dataclass(frozen=True, kw_only=True)
class SourceOptions:
    """Where ``audit`` or ``pairs`` gets its URLs from, when not the command line.

    :param from_sitemap: A sitemap URL, or ``None``.
    :param include_prefix: With a sitemap, keep only pages under this prefix.
    :param from_dev_user: A DEV username, or ``None``.
    :param limit: The most URLs listed, or ``None``.
    :param list_only: Print the listing and stop.
    """

    from_sitemap: str | None = None
    include_prefix: str | None = None
    from_dev_user: str | None = None
    limit: int | None = None
    list_only: bool = False


def run_audit(
    urls: Sequence[str],
    site_type: str | None,
    options: RunOptions,
    pair_map: Path | None = None,
    source: SourceOptions | None = None,
) -> int:
    """Audit URLs, or the URLs a source lists, and write the report.

    :param urls: The URLs given on the command line.
    :param site_type: The declared site type for every URL, or ``None``.
    :param options: The shared options.
    :param pair_map: A pair map whose site types apply, or ``None``.
    :param source: Where else the URLs come from, or ``None``.
    :return: The exit code: 0 when the audit or listing ran (whatever it
        found), 2 when the arguments conflict, a URL cannot be fetched at
        all, the pair map cannot be read, there is nothing to audit, or the
        report cannot be written.
    """
    source = source or SourceOptions()
    given = [bool(urls), source.from_sitemap is not None, source.from_dev_user is not None]
    if sum(given) != 1:
        print(
            "cernis audit: give URLs, --from-sitemap, or --from-dev-user (exactly one)",
            file=sys.stderr,
        )
        return 2
    if source.include_prefix is not None and source.from_sitemap is None:
        print("cernis audit: --include-prefix needs --from-sitemap", file=sys.stderr)
        return 2
    if (source.limit is not None or source.list_only) and urls:
        print("cernis audit: --limit and --list-only need a source", file=sys.stderr)
        return 2
    if _loopback_refused(options, source):
        return 2
    loaded = _load_map(pair_map, "audit")
    if loaded is None:
        return 2
    site = SiteType(site_type) if site_type is not None else None

    def work(fetches: RunFetches, writer: RunWriter) -> int:
        sources: list[RunSource] = []
        listed: Sequence[str] = urls
        if source.from_sitemap is not None or source.from_dev_user is not None:
            listing = (
                from_sitemap(
                    fetches,
                    source.from_sitemap,
                    include_prefix=source.include_prefix,
                    limit=source.limit,
                    max_documents=options.limits.sitemap_documents,
                )
                if source.from_sitemap is not None
                else from_dev_user(fetches, source.from_dev_user or "", limit=source.limit)
            )
            if source.list_only:
                return _show_listing(options, listing, fetches, pairs_only=False)
            sources.append(listing.source)
            listed = listing.source.listed
        targets = [Target(url=url, site=_site_for(url, site, loaded)) for url in listed]
        return _audit_and_write(options, fetches, writer, targets, (), loaded.sites, sources)

    return _with_fetches(options, work, records=not source.list_only)


def run_pair(
    original: str,
    copy: str,
    original_site: str | None,
    copy_site: str | None,
    pair_map: Path | None,
    options: RunOptions,
) -> int:
    """Audit one original and copy, and write the report.

    :param original: The original's URL.
    :param copy: The copy's URL.
    :param original_site: The original's declared site type, or ``None``.
    :param copy_site: The copy's declared site type, or ``None``.
    :param pair_map: A pair map whose site types and prefixes apply, or ``None``.
    :param options: The shared options.
    :return: The exit code, as for ``audit``; also 2 when the copy is the
        original.
    """
    if _loopback_refused(options, SourceOptions()):
        return 2
    loaded = _load_map(pair_map, "pair")
    if loaded is None:
        return 2
    if normalize_url(original) == normalize_url(copy):
        print("cernis pair: the copy is the same URL as the original", file=sys.stderr)
        return 2
    pair = PairTarget(
        original=Target(
            url=original,
            site=_site_for(original, SiteType(original_site) if original_site else None, loaded),
        ),
        copy=Target(
            url=copy, site=_site_for(copy, SiteType(copy_site) if copy_site else None, loaded)
        ),
    )
    return _run_and_write(options, (), (pair,), loaded.sites)


def _nothing_from_dev(
    username: str, listing: Listing, loaded: PairMap, pair_map: Path | None
) -> str:
    """Say why a DEV user's listing gave nothing to audit (Session 14b).

    :param username: The DEV username.
    :param listing: The listing.
    :param loaded: The pair map, empty when none was given.
    :param pair_map: The map file, or ``None``.
    :return: The message: how many articles were listed, how many were not
        cross-posted, how many cross-posts name a canonical no ``[[site]]`` in
        the map covers, where the listing stopped early if it did, and
        ``--list-only``.
    """
    articles = listing.articles
    solo = sum(1 for article in articles if article.original is None)
    if pair_map is None:
        uncovered = "no map was given, so no canonical was matched against a [[site]]"
    else:
        count = sum(
            1
            for article in articles
            if article.original is not None
            and longest_prefix(article.original, loaded.sites) is None
        )
        uncovered = f"{count} cross-posted to a canonical no [[site]] in the map covers"
    stopped = [
        note.note.removeprefix("the listing stops here: ")
        for note in listing.source.notes
        if note.note.startswith("the listing stops here")
    ]
    early = f"; the listing stopped early: {'; '.join(stopped)}" if stopped else ""
    return (
        f"cernis pairs: nothing to audit: DEV user {username}: {len(articles)} articles "
        f"listed, {solo} not cross-posted, {uncovered}{early}. "
        f"`cernis pairs --from-dev-user {username} --list-only` shows the listing, with a "
        "note for each article not paired."
    )


def run_pairs(
    pair_map: Path | None, options: RunOptions, source: SourceOptions | None = None
) -> int:
    """Audit every pair in a pair map, or a DEV user's cross-posts, and write the report.

    :param pair_map: The pair map, or ``None``.
    :param options: The shared options.
    :param source: ``--from-dev-user``, ``--limit``, and ``--list-only``, or ``None``.
    :return: The exit code, as for ``audit``; also 2 when neither or both
        sources of pairs are given, or the map has no pairs.
    """
    source = source or SourceOptions()
    if source.from_dev_user is None:
        if pair_map is None:
            print("cernis pairs: give --map or --from-dev-user", file=sys.stderr)
            return 2
        if source.limit is not None or source.list_only:
            print("cernis pairs: --limit and --list-only need --from-dev-user", file=sys.stderr)
            return 2
    if _loopback_refused(options, source):
        return 2
    loaded = _load_map(pair_map, "pairs")
    if loaded is None:
        return 2
    if source.from_dev_user is not None:
        username = source.from_dev_user

        def work(fetches: RunFetches, writer: RunWriter) -> int:
            listing = from_dev_user(fetches, username, limit=source.limit)
            if source.list_only:
                return _show_listing(options, listing, fetches, pairs_only=True)
            pairs = [
                PairTarget(
                    original=Target(
                        url=article.original, site=_site_for(article.original, None, loaded)
                    ),
                    copy=Target(url=article.url, site=_site_for(article.url, None, loaded)),
                )
                for article in listing.articles
                if article.original is not None
            ]
            if not pairs:
                print(_nothing_from_dev(username, listing, loaded, pair_map), file=sys.stderr)
                return 2
            return _audit_and_write(
                options, fetches, writer, (), pairs, loaded.sites, [listing.source]
            )

        return _with_fetches(options, work, records=not source.list_only)
    if not loaded.pairs:
        print(f"cernis pairs: {pair_map} has no [[pair]]", file=sys.stderr)
        return 2
    declared = loaded.site_types()
    pairs = [
        PairTarget(
            original=Target(
                url=p.original.url,
                site=p.original.site or declared.get(normalize_url(p.original.url)),
            ),
            copy=Target(
                url=p.copy.url, site=p.copy.site or declared.get(normalize_url(p.copy.url))
            ),
        )
        for p in loaded.pairs
    ]
    return _run_and_write(options, (), pairs, loaded.sites)


def _read_store(command: str, store: Path) -> list[StoredEntry] | None:
    """Verify the store against its anchor and read its entries back.

    :param command: The command name, for messages.
    :param store: The store directory.
    :return: Every entry, verified, or ``None`` when the store failed
        verification or could not be read (the reason is printed, and none
        of what was read is used).
    """
    read = _read_verified(command, store)
    return None if read is None else read[0]


def _read_verified(command: str, store: Path) -> tuple[list[StoredEntry], StoreTip | None] | None:
    """Verify the store against its anchor, and read its entries and the anchor back.

    :param command: The command name, for messages.
    :param store: The store directory.
    :return: Every entry, verified, and the anchor when verification found it
        at the tip (``None`` when there was none to check); or ``None`` when
        the store failed verification or could not be read (the reason is
        printed, and none of what was read is used).
    """
    ledger = LedgerStore(store)
    try:
        verification = ledger.verify()
        if verification.status is VerificationStatus.FAILED:
            failure = StoreIntegrityError(
                verification.failure_sequence,
                verification.failure_reason or "FAILED",
                f"reading {ledger.ledger_path}",
            )
            print(f"cernis {command}: {failure}", file=sys.stderr)
            return None
        if verification.status is VerificationStatus.NOT_DETERMINABLE:
            print(f"cernis {command}: not determinable: {verification.note}", file=sys.stderr)
            return ledger.entries(), None
        return ledger.entries(), verification.anchor
    except StoreError as exc:
        print(f"cernis {command}: {exc}", file=sys.stderr)
        return None


def run_runs(
    store: Path, output_format: str, output: Path | None = None, limit: int | None = None
) -> int:
    """List the runs in the store.

    :param store: The store directory.
    :param output_format: ``md`` or ``json``.
    :param output: A file to write to, or ``None`` for standard output.
    :param limit: List only the most recent this many runs, or all with ``None``.
    :return: 0; 1 when the store failed verification or could not be read;
        2 when the output file cannot be written.
    """
    entries = _read_store("runs", store)
    if entries is None:
        return 1
    runs = stored_runs(entries)
    if limit is not None:
        runs = runs[-limit:] if limit else []
    render = format_runs_json if output_format == "json" else format_runs_markdown
    return _emit("runs", output, render(runs, str(store)))


REPORT_FORMATS = ("md", "markdown", "html", "json")
"""The formats ``cernis report`` writes; ``markdown`` is another name for ``md``."""

EXIT_NOT_DETERMINABLE = 3
"""The exit code when what was asked cannot be determined from the store.

``store verify`` uses it for a chain with no anchor to check it against;
``report --format json`` uses it for a stored run that lacks part of what
the JSON report holds. Neither is a usage error (2) or a failed store (1)."""


def run_report(
    run_id: str,
    store: Path,
    output_format: str,
    output: Path | None,
    *,
    fail_on: str = "never",
    expanded: bool = False,
    view: str = "auto",
) -> int:
    """Render a stored run's report from the store alone, with no request.

    The store is verified first, as by the other readers. JSON is the report
    the run wrote, byte for byte, so a run that lacks part of it is refused
    as JSON; Markdown and HTML say where each part is missing.

    :param run_id: The run.
    :param store: The store directory.
    :param output_format: One of :data:`REPORT_FORMATS`.
    :param output: A file to write to, or ``None`` for standard output.
    :param fail_on: The ``--fail-on`` condition, with the auditing commands'
        meanings.
    :param expanded: For HTML, render every ``<details>`` open.
    :param view: ``auto``, ``full``, or ``summary``, as for the auditing commands.
    :return: 0; 1 when the store failed verification or could not be read,
        or the run cannot be rebuilt; 2 for a run the store does not hold or
        an output file that cannot be written; :data:`EXIT_NOT_DETERMINABLE`
        for JSON from a run that lacks part of it; :data:`EXIT_FAIL_ON` when
        it would be 0 and the condition is met.
    """
    read = _read_verified("report", store)
    if read is None:
        return 1
    entries, anchor = read
    try:
        stored = stored_report(entries, run_id, anchor=anchor)
    except UnknownRunError:
        print(
            f"cernis report: the store {store} holds no run {run_id}; "
            f"`cernis runs --store {store}` lists the stored runs",
            file=sys.stderr,
        )
        return 2
    except StoreError as exc:
        print(f"cernis report: {exc}", file=sys.stderr)
        return 1
    run = stored.run
    if output_format == "json":
        if stored.missing:
            print(
                f"cernis report: run {run_id} cannot be written as JSON: the store lacks "
                f"{', '.join(stored.missing)} (recorded by Cernis {run.cernis_version}, "
                f"entry schema {stored.schema_version}). Use --format md or --format html, "
                "which say where each is missing.",
                file=sys.stderr,
            )
            return EXIT_NOT_DETERMINABLE
        text = report_json(run, ledger=stored.ledger)
    else:
        rendered = Rendered(version=__version__, on=_run_clock().date(), missing=stored.missing)
        if output_format == "html":
            text = report_html(run, ledger=stored.ledger, rendered=rendered, expanded=expanded)
        elif _wants_summary(output_format, output, view):
            text = report_summary(
                run, ledger=stored.ledger, store=_named_store(store), rendered=rendered
            )
        else:
            text = report_markdown(run, ledger=stored.ledger, rendered=rendered)
    code = _emit("report", output, text)
    if code == 0 and fail_on_met(run, fail_on):
        if any_assumed(run):
            print(f"cernis report: {ASSUMED_MET}", file=sys.stderr)
        return EXIT_FAIL_ON
    return code


def run_history_command(
    url: str, store: Path, output_format: str, output: Path | None = None
) -> int:
    """List every stored run that audited a URL, with its findings for it.

    :param url: The URL.
    :param store: The store directory.
    :param output_format: ``md`` or ``json``.
    :param output: A file to write to, or ``None`` for standard output.
    :return: 0; 1 when the store failed verification or could not be read;
        2 when the output file cannot be written.
    """
    entries = _read_store("history", store)
    if entries is None:
        return 1
    history = run_history(entries, url)
    render = format_history_json if output_format == "json" else format_history_markdown
    return _emit("history", output, render(url, history, str(store)))


def run_diff_command(
    url: str,
    store: Path,
    before: str | None,
    after: str | None,
    output_format: str,
    output: Path | None = None,
) -> int:
    """Compare two stored runs of a URL and print what changed.

    :param url: The URL.
    :param store: The store directory.
    :param before: The earlier run's id, or ``None`` for the default.
    :param after: The later run's id, or ``None`` for the default.
    :param output_format: ``md`` or ``json``.
    :param output: A file to write to, or ``None`` for standard output.
    :return: 0 when the diff was made (whatever it found); 1 when fewer than
        two runs audited the URL, or the store failed verification or could
        not be read; 2 when a run given did not audit the URL, or the output
        file cannot be written.
    """
    entries = _read_store("diff", store)
    if entries is None:
        return 1
    try:
        result = diff_runs(entries, url, before=before, after=after)
    except DiffError as exc:
        print(f"cernis diff: {exc}", file=sys.stderr)
        return 2 if exc.usage else 1
    render = format_diff_json if output_format == "json" else format_diff_markdown
    return _emit("diff", output, render(result))


def run_evaluate_c4(run_id: str, store: Path, output_format: str, output: Path | None) -> int:
    """Evaluate claim C-4 over one stored run.

    :param run_id: The run.
    :param store: The store directory.
    :param output_format: ``md`` or ``json``.
    :param output: A file to write to, or ``None`` for standard output.
    :return: 0 when every rule holds; 1 on a violation, or when the store
        failed verification or could not be read; 2 when the run is not a
        complete run in the store, or the output file cannot be written.
    """
    entries = _read_store("evaluate c4", store)
    if entries is None:
        return 1
    try:
        result = evaluate_c4(entries, run_id)
    except C4Error as exc:
        print(f"cernis evaluate c4: {exc}", file=sys.stderr)
        return 2
    render = format_c4_json if output_format == "json" else format_c4_markdown
    written = _emit("evaluate c4", output, render(result))
    if written:
        return written
    return 0 if result.held else 1


def format_verification(verification: Verification, store: Path, gaps: Sequence[str] = ()) -> str:
    """Render ``cernis store verify``.

    :param verification: What verification found.
    :param store: The store directory.
    :param gaps: One sentence per stored run that started with no usable anchor.
    :return: The text, with a trailing newline.
    """
    ledger = LedgerStore(store)
    lines = [
        f"Store: {store}",
        f"Ledger: {ledger.ledger_path}",
        f"Entries checked: {verification.entries_checked}",
        f"Tip: {verification.tip if verification.tip is not None else 'none'}",
        f"Anchor: {verification.anchor if verification.anchor is not None else 'none'}",
    ]
    if verification.status is VerificationStatus.VERIFIED:
        lines.append("Result: VERIFIED")
    elif verification.status is VerificationStatus.FAILED:
        lines.append(
            f"Result: FAILED: {verification.failure_reason} at sequence "
            f"{verification.failure_sequence}"
        )
    else:
        lines.append(f"Result: NOT DETERMINABLE: {verification.note}")
    lines.append(f"Note: {verification.note}")
    lines += [f"Anchor gap: {gap[0].lower()}{gap[1:]}" for gap in gaps]
    return "\n".join(lines) + "\n"


def run_store_verify(store: Path, expected: StoreTip | None) -> int:
    """Verify the whole ledger against its anchor, or an expected tip.

    :param store: The store directory.
    :param expected: A tip kept elsewhere, or ``None`` for the anchor file.
    :return: 0 when verified, 1 when verification fails or the store cannot
        be read, 3 when it is not determinable.
    """
    ledger = LedgerStore(store)
    gaps: list[str] = []
    try:
        verification = ledger.verify(expected)
        if verification.status is not VerificationStatus.FAILED:
            gaps = [
                anchor_gap(run)
                for run in stored_runs(ledger.entries())
                if run.anchor_status in ANCHOR_GAPS
            ]
    except StoreError as exc:
        print(f"cernis store verify: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(format_verification(verification, store, gaps))
    return {
        VerificationStatus.VERIFIED: 0,
        VerificationStatus.FAILED: 1,
        VerificationStatus.NOT_DETERMINABLE: 3,
    }[verification.status]


def main(argv: Sequence[str] | None = None) -> int:
    """Run the ``cernis`` command; an internal error ends in one line, never a traceback.

    An exception Cernis did not expect (a :class:`~cernis.model.RunError`, or
    any other) is a bug. It is said in one line, with how to report it, and
    the command exits :data:`EXIT_INTERNAL_ERROR`. ``--debug``, anywhere on
    the command line, prints the full traceback first (Session 14b).

    :param argv: Command-line arguments, excluding the program name. Defaults
        to ``sys.argv[1:]`` when ``None``.
    :return: The process exit code.
    """
    given = list(sys.argv[1:] if argv is None else argv)
    debug = "--debug" in given
    # Accepted anywhere, so it can be added to the end of a command that failed.
    rest = [arg for arg in given if arg != "--debug"]
    try:
        return _main(rest)
    except Exception as exc:  # aqg: top-level boundary
        # The one place an unexpected error is caught: said plainly, never silently.
        _use_utf8()
        if debug:
            traceback.print_exc(file=sys.stderr)
        detail = " ".join(str(exc).split()) or "no message"
        print(
            f"cernis: internal error: {type(exc).__name__}: {detail}. This is a bug in Cernis; "
            f"please report it at {ISSUES_URL} with the command you ran and the output of "
            "`cernis --version`"
            + ("." if debug else " (run it again with --debug for the full traceback)."),
            file=sys.stderr,
        )
        return EXIT_INTERNAL_ERROR


def _main(argv: Sequence[str]) -> int:
    """Run the ``cernis`` command.

    :param argv: Command-line arguments, excluding the program name and ``--debug``.
    :return: The process exit code.
    """
    _use_utf8()
    args = build_parser().parse_args(argv)
    if args.command == "checks":
        if args.format == "json":
            print(format_checks_json(CHECKS))
        else:
            print(format_checks_table(CHECKS))
        return 0
    if args.command in ("audit", "pair", "pairs"):
        options = RunOptions(
            command=args.command,
            output_format=args.format,
            output=args.output,
            cache_dir=args.cache_dir,
            allow_loopback=args.allow_loopback,
            limits=AuditLimits(
                links=LinkLimits(
                    per_page=args.max_links_per_page,
                    per_external_host=args.max_links_per_host,
                ),
                sitemap_documents=args.max_sitemap_documents,
            ),
            store=args.store,
            fail_on=args.fail_on,
            expanded=args.expanded,
            view=args.view,
        )
        if _summary_refused(args.command, options.output_format, options.view):
            return 2
        if args.command == "pair":
            return run_pair(
                args.original, args.copy, args.original_site, args.copy_site, args.map, options
            )
        source = SourceOptions(
            from_sitemap=getattr(args, "from_sitemap", None),
            include_prefix=getattr(args, "include_prefix", None),
            from_dev_user=args.from_dev_user,
            limit=args.limit,
            list_only=args.list_only,
        )
        if source.list_only and options.output_format == "html":
            # A usage error, refused before any request: a listing is md or json.
            print(
                f"cernis {args.command}: --list-only writes md or json, not html", file=sys.stderr
            )
            return 2
        if args.command == "audit":
            return run_audit(args.urls, args.site_type, options, args.map, source)
        return run_pairs(args.map, options, source)
    if args.command == "sample":
        return run_sample_crossposts(
            args.date, args.limit, args.exclude_user, args.output, args.counts, args.cache_dir
        )
    if args.command == "fetch":
        return run_fetch(args.url, args.cache_dir, args.format, args.allow_loopback)
    if args.command == "runs":
        return run_runs(args.store, args.format, args.output, args.limit)
    if args.command == "report":
        output_format = "md" if args.format == "markdown" else args.format
        if _summary_refused("report", output_format, args.view):
            return 2
        return run_report(
            args.run,
            args.store,
            output_format,
            args.output,
            fail_on=args.fail_on,
            expanded=args.expanded,
            view=args.view,
        )
    if args.command == "history":
        return run_history_command(args.url, args.store, args.format, args.output)
    if args.command == "diff":
        return run_diff_command(
            args.url, args.store, args.from_run, args.to_run, args.format, args.output
        )
    if args.command == "evaluate":
        return run_evaluate_c4(args.run, args.store, args.format, args.output)
    if args.command == "store":
        if args.store_command == "verify":
            return run_store_verify(args.store, args.expected_tip)
        build_parser().parse_args(["store", "--help"])
    print(STATUS_MESSAGE)
    return 0
