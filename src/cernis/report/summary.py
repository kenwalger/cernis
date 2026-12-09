"""The summary, for a person at a terminal (Session 15).

``cernis audit``, ``pair``, ``pairs``, and ``report --run`` print it in place
of the Markdown report when the format is Markdown, there is no ``--output``,
and standard output is a terminal (``--full`` and ``--summary`` override). It
is plain text, in this order: one header line, the sites, the article-only
sentence, **What you can act on** (the same items as the reports' section,
by page, each with its summary and check id and no evidence), **Other
people's to fix** (``PLATFORM`` defects, one line per check and platform),
the observed and not-determinable counts, and the command that shows
everything.

The summary is for people, not a contract: the JSON report is the contract.
It holds nothing the reports do not.

The summary goes to a terminal, not a Markdown renderer, so it is not
Markdown-escaped. Every control character and every Unicode bidirectional
control is removed from text taken from the run (summaries, URLs, titles;
:func:`clean`), so a hostile page cannot move the cursor, retitle the
window, rewrite what the terminal shows, or reorder a line. The Markdown and
HTML reports keep their own escaping.
"""

import re
import shutil
import textwrap
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from cernis.checks.registry import CHECKS, SITE_LEVEL
from cernis.model import Actor, Run, SiteRecord, Status
from cernis.platforms.builtin import BUILTINS, HostPlatform
from cernis.report.actionable import ASSUMED_PAGES, NOTHING, actionable, any_assumed
from cernis.report.layout import (
    ARTICLE_ONLY,
    PAIR_CHECK,
    PAIR_HEADING,
    ActionItem,
    Rendered,
    action_items,
    not_recorded,
    page_groups,
    report_title,
)

if TYPE_CHECKING:
    # The store imports the report's serializers; the status is only read here.
    from cernis.store.base import LedgerStatus

DEFAULT_WIDTH = 100
"""The width the summary wraps at when the terminal's cannot be read."""

OTHERS_HEADING = "Other people's to fix"
"""The heading of the ``PLATFORM`` defects: recorded, but not the author's to act on."""

_CONTROLS = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f؜‎‏‪-‮⁦-⁩]")
"""Every C0 control but newline, DEL, every C1 control (``\\x9b`` is a
one-byte CSI to some terminals), and every Unicode bidirectional control
(U+061C, U+200E, U+200F, U+202A to U+202E, U+2066 to U+2069)."""

_SITE_TYPE_NAMES = {"dev": "DEV", "wordpress": "WordPress"}
"""How a platform is named when its site type, not a platform match, says what it is."""


def clean(text: str) -> str:
    """Make text from a run safe and readable on a terminal.

    :param text: Text that may come from an audited page.
    :return: The text with every control character and bidirectional
        control removed, and whitespace collapsed to single spaces.
    """
    return " ".join(_CONTROLS.sub("", text).split())


def terminal_width() -> int:
    """Read the terminal's width.

    :return: Its columns, or :data:`DEFAULT_WIDTH` when they cannot be read.
    """
    return shutil.get_terminal_size((DEFAULT_WIDTH, 24)).columns


def _wrap(text: str, width: int, indent: str = "", hanging: str | None = None) -> list[str]:
    """Wrap a line at the width, never inside a word, so never inside a URL.

    :param text: The text, already clean.
    :param width: The width.
    :param indent: The first line's indent.
    :param hanging: Later lines' indent; ``indent`` and two spaces by default.
    :return: The lines; a word longer than the width runs past it.
    """
    wrapper = textwrap.TextWrapper(
        width=max(width, 20),
        initial_indent=indent,
        subsequent_indent=indent + "  " if hanging is None else hanging,
        break_long_words=False,
        break_on_hyphens=False,
    )
    return wrapper.wrap(text) or [indent.rstrip()]


def _site_line(site: SiteRecord) -> str:
    """Say how one site was typed, in a few words.

    :param site: The site record.
    :return: ``<origin>: <type> (<how it was selected>)``.
    """
    how = site.selection.value
    if site.platform is not None:
        how += f": {site.platform.id} {site.platform.version}"
    return f"{site.origin}: {site.site_type} ({how})"


def _origin(url: str) -> str:
    """Return a URL's origin, as a site record names it.

    :param url: The URL.
    :return: ``<scheme>://<host[:port]>``, lowercased.
    """
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}".lower()


def _platform_name(run: Run, url: str) -> str:
    """Name the platform a finding's page is on.

    :param run: The run.
    :param url: The finding's subject.
    :return: The matched platform's name, a known site type's name, the
        site type, or the host when the run has no record of the site.
    """
    site = next((s for s in run.sites if s.origin.lower() == _origin(url)), None)
    if site is None:
        return urlsplit(url).netloc or url
    if site.platform is not None:
        named = {p.id: p.name for p in BUILTINS if isinstance(p, HostPlatform)}
        found = site.platform.id
        return named.get(found) or _SITE_TYPE_NAMES.get(found, found)
    return _SITE_TYPE_NAMES.get(str(site.site_type), str(site.site_type))


def _others(run: Run) -> list[str]:
    """Say what the platforms have to fix: one line per check and platform.

    :param run: The run.
    :return: The lines, in run order of each line's first finding.
    """
    pages: dict[tuple[str, str], set[str]] = {}
    for finding in run.findings:
        if finding.status is Status.OBSERVED and finding.defect and finding.actor is Actor.PLATFORM:
            key = (_platform_name(run, finding.subject_url), finding.check_id)
            pages.setdefault(key, set()).add(finding.subject_url)
    described = {spec.id: spec.description.rstrip(".") for spec in CHECKS}
    lines = []
    for (platform, check_id), subjects in pages.items():
        what = described.get(check_id)
        noun = "site" if check_id in SITE_LEVEL else "page"
        count = len(subjects)
        has = f"{count} {noun} has" if count == 1 else f"{count} {noun}s have"
        check = f"the check '{what}' ({check_id})" if what else f"the check {check_id}"
        lines.append(f"{platform}: {has} a defect in {check}.")
    return lines


def _item(item: ActionItem) -> list[tuple[str, str]]:
    """Lay out one thing to act on: its summary and check id, then what it rests on.

    :param item: A recommendation with its basis, or a defect.
    :return: ``(indent, text)`` pairs.
    """
    lead = item.lead
    lines = [("- ", f"{lead.summary} ({lead.check_id})")]
    lines += [("  Based on: ", f"{f.summary} ({f.check_id})") for f in item.basis]
    return lines


def _actionable(run: Run, width: int) -> list[str]:
    """Render What you can act on, by page, pairs together, the original first.

    :param run: The run.
    :param width: The width.
    :return: The section's lines.
    """
    by_id = {finding.id: finding for finding in run.findings}
    items = action_items(actionable(run), by_id)
    lines = [f"What you can act on ({len(items)})", ""]
    if not items:
        return [*lines, NOTHING]
    groups = page_groups(run)
    several = len(groups) > 1 or bool(run.pairs)
    for group in groups:
        body: list[str] = []
        for part in group.parts:
            mine = [
                i
                for i in items
                if i.lead.subject_url == part.subject
                and (i.lead.check_id == PAIR_CHECK) is part.pair_check
            ]
            if not mine:
                continue
            indent = "  " if several else ""
            if part.role is not None:
                heading = part.role if part.pair_check else f"{part.role}: {part.subject}"
                body += _wrap(clean(heading), width, "  ")
                indent = "    "
            for item in mine:
                for lead, text in _item(item):
                    pad = indent + " " * len(lead)
                    body += _wrap(clean(text), width, indent + lead, pad)
        if not body:
            continue
        if several:
            if group.pair is not None:
                heading = PAIR_HEADING.format(original=group.pair.original, copy=group.pair.copy)
            else:
                heading = group.subject or ""
            lines += _wrap(clean(heading), width)
        lines += [*body, ""]
    return lines[:-1] if lines[-1] == "" else lines


def _quoted(path: Path) -> str:
    """Write a path for a command line.

    :param path: The path.
    :return: The path, in double quotes when it has a space.
    """
    text = str(path)
    return f'"{text}"' if any(c.isspace() for c in text) else text


def _see_everything(
    run: Run, ledger: "LedgerStatus | None", store: Path | None, width: int
) -> list[str]:
    """Say how to see the full report, as commands that work.

    :param run: The run.
    :param ledger: Whether the run was recorded, or ``None`` with no store.
    :param store: A store other than the default, to name with ``--store``.
    :param width: The width; a command is never wrapped, so it can be copied.
    :return: The lines.
    """
    if ledger is not None and ledger.recorded:
        where = "" if store is None else f" --store {_quoted(store)}"
        command = f"cernis report --run {run.id}{where}"
        return [
            *_wrap("To see everything, with the evidence for every finding:", width, hanging=""),
            f"  {command} --format html --output report.html",
            f"  {command} --output report.md",
        ]
    reason = "there is no store" if ledger is None else (ledger.reason or "unknown reason")
    said = (
        f"This run was not recorded ({clean(reason)}), so it cannot be rendered again from "
        "the store. To see everything, run the same command again with one of these added:"
    )
    return [
        *_wrap(said, width, hanging=""),
        "  --format html --output report.html",
        "  --output report.md",
    ]


def report_summary(
    run: Run,
    ledger: "LedgerStatus | None" = None,
    *,
    width: int | None = None,
    store: Path | None = None,
    rendered: Rendered | None = None,
) -> str:
    """Render a run as the summary.

    :param run: The run.
    :param ledger: Whether the run went to the receipt store, or ``None``
        when there is no store.
    :param width: The width to wrap at; the terminal's when ``None``.
    :param store: The store, when it is not the default, for the command
        that shows everything.
    :param rendered: For a stored run, what its record lacks; ``None`` for a
        new run.
    :return: The summary, with a trailing newline.
    """
    width = terminal_width() if width is None else width
    title = report_title(run)
    lines = _wrap(f"Cernis audit: run {run.id} · Cernis {run.cernis_version}", width)
    if title:
        lines += _wrap(clean(f"Title: {title}"), width, hanging="  ")
    lines += ["", "Sites"]
    lines += [line for site in run.sites for line in _wrap(clean(_site_line(site)), width, "  ")]
    lines += [line for gap in not_recorded(rendered, run) for line in _wrap(gap, width, "  ")]
    if any_assumed(run):
        lines += _wrap(ASSUMED_PAGES, width, hanging="")
    lines += ["", *_wrap(ARTICLE_ONLY, width, hanging=""), "", *_actionable(run, width)]
    others = _others(run)
    if others:
        lines += ["", OTHERS_HEADING, ""]
        lines += [line for other in others for line in _wrap(clean(other), width, "- ", "  ")]
    observed = sum(1 for f in run.findings if f.status is Status.OBSERVED)
    open_ = sum(1 for f in run.findings if f.status is Status.NOT_DETERMINABLE)
    lines += ["", f"Observed findings: {observed}.", f"Not-determinable findings: {open_}."]
    lines += ["", *_see_everything(run, ledger, store, width)]
    return "\n".join(lines) + "\n"
