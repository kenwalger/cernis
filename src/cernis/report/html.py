"""The HTML report, for people (Session 13; DESIGN.md section 7, ``docs/REPORTS.md``).

One self-contained file: the CSS is inline, there is no script, and nothing
is fetched from anywhere (no fonts, images, or scripts); the Cernis mark is
inline SVG. A strict Content-Security-Policy (:data:`CSP`) and
``referrer: no-referrer`` are set in ``<meta>`` elements.

**Safety.** Everything taken from an audited page (titles, meta values, JSON-LD,
URLs, link text, evidence, header values, error messages) is untrusted. This
module builds the document with :func:`el`, which escapes every string it is
given, in text and in attributes alike, so a string can never become markup.
:class:`Markup` is the one path that is not escaped, and this module builds it
only from markup it wrote itself (elements from :func:`el`, the constant head,
the stylesheet, and the mark), never from a string taken from a page. Only
absolute ``http`` and ``https`` URLs with no whitespace or control character
become links (:func:`link`), with ``rel="noopener noreferrer nofollow"``; any
other is shown as text. Page HTML is never embedded: evidence that is HTML is
escaped text. Evidence values longer than :data:`MAX_VALUE` are cut with their
full length stated, as in Markdown; other long text (a title, a summary that
quotes a URL) is shown whole and wraps.

**Structure:** a header (title, run, Cernis version, times, ledger), Sites,
Summary (plain counts), What you can act on (open), All findings (by page,
pairs together, then by status; each a ``<details>`` with a stable anchor),
and a footer with the receipts and the principles.

**Badges** follow DESIGN.md section 11's rule (and BRAND.md's), line before color:
solid (filled) for observed, outlined for a recommendation, dashed for not
determinable, so they stay distinct in grayscale, in print, and without color.
Light by default, dark through ``prefers-color-scheme``, with BRAND.md's
palettes. The brand blue is used for borders and outlines only, not for text:
it passes WCAG AA on white (4.58:1) but not on the report's card surface.
"""

import html as _html
from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from cernis.checks.registry import SITE_LEVEL
from cernis.model import ASSUMED_NOTE, Evidence, Finding, Receipt, Run, SiteRecord, Status
from cernis.report.actionable import ASSUMED_PAGES, NOTHING, actionable, any_assumed
from cernis.report.json_report import author_defects, section_counts
from cernis.report.layout import Group, Part, page_groups, report_title

if TYPE_CHECKING:
    # The store imports the report's serializers; the status is only read here.
    from cernis.store.base import LedgerStatus

MAX_VALUE = 160
"""The most characters of an evidence value shown, as in the Markdown report."""

CSP = (
    "default-src 'none'; style-src 'unsafe-inline'; img-src data:; "
    "base-uri 'none'; form-action 'none'"
)
"""The Content-Security-Policy: no scripts (``script-src`` falls back to
``default-src 'none'``), no external requests, inline styles only."""

PRINCIPLES = (
    "Observed, recommended, and not determinable are kept apart. No scores. No predicted outcomes."
)
"""The footer's line restating the principles."""

LIGHT = {
    "bg": "#FFFFFF",
    "surface": "#F6F8FA",
    "text": "#111111",
    "muted": "#4B5563",
    "blue": "#477AA3",
    "nd": "#C9D3DC",
}
"""The light theme: BRAND.md's Ink, Afterword Blue, and Mist, on white."""

DARK = {
    "bg": "#0D1117",
    "surface": "#161B22",
    "text": "#F2F2F2",
    "muted": "#B6C2CF",
    "blue": "#689BC3",
    "nd": "#34495A",
}
"""The dark theme: BRAND.md's Paper, light Afterword Blue, and Slate, on GitHub's dark."""

TEXT_PAIRS: dict[str, tuple[tuple[str, str], ...]] = {
    theme: (
        (colors["text"], colors["bg"]),
        (colors["muted"], colors["bg"]),
        (colors["text"], colors["surface"]),
        (colors["muted"], colors["surface"]),
        (colors["bg"], colors["text"]),
        (colors["text"], colors["nd"]),
    )
    for theme, colors in (("light", LIGHT), ("dark", DARK))
}
"""Every text and background pair the report uses, by theme (checked for WCAG AA)."""

MARK_PATHS = (
    (
        "mark-nd",
        "M43.71,109.25v-28.67c0-7.75,1.04-14.5,3.11-20.23H6.76c-2.84,10.59-4.26,22.54-4.26,"
        "35.85,0,14.86,1.76,27.92,5.3,39.15h41.8c-3.93-6.86-5.89-15.56-5.89-26.1Z",
    ),
    (
        "mark-obs",
        "M148.93,144.58c-6.66,13.48-15.45,23.98-26.37,31.49s-24.57,11.26-40.96,11.26-30-3.41"
        "-41.85-10.24c-11.87-6.82-21.04-16.98-27.52-30.46-1.7-3.53-3.18-7.29-4.43-11.28h41.8c"
        "1.28,2.25,2.78,4.3,4.48,6.16,6.91,7.51,16.09,11.26,27.52,11.26,9.56,0,17.19-2.6,22.91"
        "-7.81,5.72-5.2,9.94-11.47,12.68-18.81l31.74,18.43Z",
    ),
    (
        "mark-rec",
        "M122.43,12.74c-10.84-6.82-24.44-10.24-40.83-10.24s-30,3.63-41.85,10.88c-11.87,7.26"
        "-21.04,17.84-27.52,31.74-2.2,4.72-4.03,9.79-5.47,15.23h40.06c1.71-4.74,4.14-8.79,"
        "7.26-12.15,6.91-7.43,16.09-11.14,27.52-11.14,9.56,0,16.94,2.26,22.15,6.78,5.2,4.53,"
        "8.91,10.54,11.13,18.05l33.54-17.41c-6.49-14.33-15.15-24.91-25.99-31.74Z",
    ),
)
"""The Cernis mark's three bands (``img/cernis-mark-light.svg``; the dark file has
the same paths), colored here by the theme's variables."""


class Markup:
    """HTML that this module built: the only thing inserted without escaping.

    :param text: The HTML.
    """

    __slots__ = ("_text",)

    def __init__(self, text: str) -> None:
        self._text = text

    def __str__(self) -> str:
        """Return the HTML.

        :return: The HTML.
        """
        return self._text


Child = Markup | str | None | Iterable["Child"]
"""What an element may hold: built markup, a string (always escaped), nothing,
or a sequence of them."""


_BLOCKS = frozenset(
    (
        "html",
        "head",
        "body",
        "header",
        "main",
        "section",
        "footer",
        "div",
        "p",
        "ul",
        "li",
        "dl",
        "dt",
        "dd",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "details",
        "summary",
        "table",
        "thead",
        "tbody",
        "tr",
        "title",
    )
)
"""Elements followed by a line break in the output, so the file reads (and diffs)
line by line; whitespace between them does not render."""


def _render(child: Child) -> str:
    """Render a child: markup as is, a string escaped, a sequence in order.

    :param child: The child.
    :return: Its HTML.
    """
    if child is None:
        return ""
    if isinstance(child, Markup):
        return str(child)
    if isinstance(child, str):
        return _html.escape(child, quote=True)
    return "".join(_render(item) for item in child)


def el(tag: str, attrs: Mapping[str, str | None] | None = None, *children: Child) -> Markup:
    """Build an element; every attribute value and every string child is escaped.

    :param tag: The tag name (always a constant in this module).
    :param attrs: Attributes; a value of ``None`` is left out, an empty string
        is a boolean attribute.
    :param *children: The children.
    :return: The element.
    """
    parts = [tag]
    for name, value in (attrs or {}).items():
        if value is None:
            continue
        parts.append(name if value == "" else f'{name}="{_html.escape(value, quote=True)}"')
    end = "\n" if tag in _BLOCKS else ""
    return Markup(f"<{' '.join(parts)}>{_render(list(children))}</{tag}>{end}")


def _void(tag: str, attrs: Mapping[str, str]) -> Markup:
    """Build an element with no content, such as ``<meta>``.

    :param tag: The tag name.
    :param attrs: Its attributes, each escaped.
    :return: The element.
    """
    rendered = " ".join(
        f'{name}="{_html.escape(value, quote=True)}"' for name, value in attrs.items()
    )
    return Markup(f"<{tag} {rendered}>")


def link(url: str, label: str | None = None) -> Markup:
    """Show a URL as a link if it is absolute ``http`` or ``https``, else as text.

    :param url: The URL, possibly from a page.
    :param label: The link's text; the URL itself if ``None``.
    :return: An ``<a>`` with ``rel="noopener noreferrer nofollow"``, or a
        ``<span>`` holding the text.
    """
    try:
        parts = urlsplit(url.strip())
        usable = (
            parts.scheme.lower() in ("http", "https")
            and bool(parts.netloc)
            # A browser drops some of these from a URL (``java<TAB>script:``), so a
            # URL with any is never linked.
            and not any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url)
        )
    except ValueError:
        usable = False
    if not usable:
        return el("span", {"class": "url"}, label if label is not None else url)
    return el(
        "a",
        {"href": url, "rel": "noopener noreferrer nofollow"},
        label if label is not None else url,
    )


def _value(text: str) -> Markup:
    """Show an evidence value: whitespace collapsed, cut with its full length stated.

    :param text: The value.
    :return: A ``<code>``, and the length note when cut.
    """
    flat = " ".join(text.split())
    if len(flat) <= MAX_VALUE:
        return el("code", None, flat)
    return Markup(
        str(el("code", None, flat[:MAX_VALUE]))
        + str(el("span", {"class": "cut"}, f"... ({len(flat)} characters)"))
    )


def _relative(luminance_hex: str) -> float:
    """Return a color's relative luminance (WCAG 2.2).

    :param luminance_hex: The color, ``#RRGGBB``.
    :return: The relative luminance, 0 to 1.
    """
    channels = []
    for start in (1, 3, 5):
        value = int(luminance_hex[start : start + 2], 16) / 255
        channels.append(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4)
    red, green, blue = channels
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(foreground: str, background: str) -> float:
    """Return the WCAG 2.2 contrast ratio of two colors.

    :param foreground: ``#RRGGBB``.
    :param background: ``#RRGGBB``.
    :return: The ratio, 1 to 21.
    """
    lighter, darker = sorted((_relative(foreground), _relative(background)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def _variables(colors: Mapping[str, str]) -> str:
    """Write a theme's CSS custom properties.

    :param colors: The theme.
    :return: The declarations.
    """
    return "".join(f"--{name}:{value};" for name, value in colors.items())


CSS = (
    f":root{{{_variables(LIGHT)}color-scheme:light dark}}"
    f"@media (prefers-color-scheme: dark){{:root{{{_variables(DARK)}}}}}"
    "*{box-sizing:border-box}"
    "body{margin:0;background:var(--bg);color:var(--text);"
    "font:16px/1.5 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;"
    "overflow-wrap:anywhere}"
    ".page{max-width:60rem;margin:0 auto;padding:1rem}"
    "header{display:flex;gap:1rem;align-items:flex-start;border-bottom:2px solid var(--blue);"
    "padding-bottom:1rem}"
    "header svg{flex:none;width:2.5rem;height:auto}header>div{min-width:0}"
    "h1{font-size:1.5rem;margin:0 0 .5rem}h2{font-size:1.25rem;margin:2rem 0 .75rem}"
    "h3{font-size:1.1rem;margin:1.5rem 0 .5rem}h4,h5{font-size:1rem;margin:1rem 0 .5rem}"
    "a{color:var(--text);text-decoration:underline}"
    "a:focus-visible,summary:focus-visible{outline:3px solid var(--blue);outline-offset:2px}"
    ".meta,.muted{color:var(--muted)}.meta{margin:0}"
    "code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.9em;"
    "overflow-wrap:anywhere;word-break:break-word}"
    ".url,.cut{overflow-wrap:anywhere}"
    "ul{padding-left:1.25rem}"
    "dl.counts{display:grid;grid-template-columns:max-content max-content;gap:.25rem 1rem}"
    "dl.counts dd{margin:0}"
    "dl.detail{display:grid;grid-template-columns:max-content 1fr;gap:.25rem 1rem;margin:.5rem 0}"
    "dl.detail dt{color:var(--muted)}dl.detail dd{margin:0;min-width:0}"
    "details.finding,.act-item{background:var(--surface);border:1px solid var(--nd);"
    "border-radius:4px;margin:.5rem 0;padding:.5rem .75rem}"
    "details.finding>summary,details.actionable>summary{cursor:pointer}"
    "details.actionable>summary>h2{display:inline}"
    ".badge{display:inline-block;font-size:.8rem;font-weight:600;padding:0 .4rem;"
    "border-radius:3px;margin-right:.25rem}"
    ".badge-observed{border:2px solid var(--text);background:var(--text);color:var(--bg)}"
    ".badge-recommendation{border:2px solid var(--blue);background:transparent;color:var(--text)}"
    ".badge-not-determinable{border:2px dashed var(--blue);background:var(--nd);color:var(--text)}"
    ".defect{font-weight:700;text-transform:uppercase;font-size:.8rem;"
    "border-bottom:2px solid var(--text)}"
    ".actor{font-size:.8rem;font-weight:600;margin-right:.25rem}"
    ".assumed{font-weight:700;border-bottom:2px dashed var(--blue)}"
    "table{border-collapse:collapse;width:100%;font-size:.85rem}"
    "th,td{text-align:left;border-bottom:1px solid var(--nd);padding:.25rem .5rem;"
    "vertical-align:top;overflow-wrap:anywhere}"
    ".receipts{overflow-x:auto}"
    "footer{margin-top:2rem;border-top:2px solid var(--blue);padding-top:1rem}"
    ".mark-nd{fill:var(--nd);stroke:var(--blue);stroke-width:5;stroke-miterlimit:10}"
    ".mark-obs{fill:var(--text);stroke:var(--text);stroke-width:5;stroke-miterlimit:10}"
    ".mark-rec{fill:var(--blue);stroke:var(--blue);stroke-width:5;stroke-miterlimit:10}"
    "@media (max-width:40rem){.page{padding:.75rem}dl.detail{grid-template-columns:1fr}"
    "header{flex-direction:column}}"
    "@media print{:root{--bg:#FFFFFF;--surface:#FFFFFF;--text:#000000;--muted:#333333;"
    "--blue:#477AA3;--nd:#C9D3DC}body{font-size:11pt}.page{max-width:none}"
    "details.finding,.act-item{break-inside:avoid}a{text-decoration:underline}}"
)
"""The report's whole stylesheet, written here (no page data reaches it)."""

_BADGES = {
    Status.OBSERVED: ("badge-observed", "Observed"),
    Status.RECOMMENDATION: ("badge-recommendation", "Recommendation"),
    Status.NOT_DETERMINABLE: ("badge-not-determinable", "Not determinable"),
}

_SECTIONS = (
    (Status.OBSERVED, "Observed"),
    (Status.RECOMMENDATION, "Recommendations"),
    (Status.NOT_DETERMINABLE, "Not determinable (non liquet)"),
)


def _mark() -> Markup:
    """Draw the Cernis mark as inline SVG, colored by the theme.

    :return: The ``<svg>``.
    """
    paths = "".join(f'<path class="{cls}" d="{d}"></path>' for cls, d in MARK_PATHS)
    return Markup(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 152.21 189.83" '
        f'role="img" aria-label="Cernis">{paths}</svg>'
    )


def _badge(status: Status) -> Markup:
    """Show a status badge.

    :param status: The status.
    :return: The badge.
    """
    cls, label = _BADGES[status]
    return el("span", {"class": f"badge {cls}"}, label)


def _evidence(item: Evidence) -> Markup:
    """Show one piece of evidence: where, what was seen or searched for, and its receipt.

    :param item: The evidence.
    :return: A list item.
    """
    if item.observed is None:
        found: Child = ["searched for ", el("code", None, item.searched_for or ""), ", found none"]
    else:
        found = _value(item.observed)
    receipt = el("a", {"href": f"#{item.receipt_id}"}, f"receipt {item.receipt_id}")
    return el("li", None, el("code", None, item.location), ": ", found, " (", receipt, ")")


def _evidence_list(finding: Finding) -> Markup | None:
    """Show a finding's evidence, if it has any.

    :param finding: The finding.
    :return: A list, or ``None``.
    """
    if not finding.evidence:
        return None
    return el("ul", {"class": "evidence"}, [_evidence(item) for item in finding.evidence])


def _based_on(finding: Finding, by_id: Mapping[str, Finding]) -> Markup:
    """Link a recommendation to the observations it rests on, by their summaries.

    :param finding: The recommendation.
    :param by_id: Every finding in the run, by id.
    :return: A list of links.
    """
    return el(
        "ul",
        {"class": "based-on"},
        [
            el(
                "li",
                None,
                el("a", {"href": f"#{ref}"}, by_id[ref].summary),
                " ",
                el("span", {"class": "muted"}, f"({by_id[ref].check_id}, {ref})"),
            )
            for ref in finding.based_on
            if ref in by_id
        ],
    )


def _summary_line(finding: Finding) -> Markup:
    """Build the line a finding shows closed: badge, defect, actor, check, target, summary.

    :param finding: The finding.
    :return: The ``<summary>``.
    """
    return el(
        "summary",
        None,
        _badge(finding.status),
        el("span", {"class": "defect"}, "Defect") if finding.defect else None,
        " ",
        el("span", {"class": "actor"}, finding.actor.value),
        el("code", None, finding.check_id),
        [" ", el("code", None, finding.target)] if finding.target else None,
        " ",
        el("span", {"class": "summary-text"}, finding.summary),
    )


def _finding(finding: Finding, by_id: Mapping[str, Finding]) -> Markup:
    """Show one finding as a ``<details>`` with a stable anchor (its id).

    :param finding: The finding.
    :param by_id: Every finding in the run, by id.
    :return: The element.
    """
    rows: list[Markup] = [
        el("dt", None, "Finding"),
        el("dd", None, el("code", None, finding.id)),
        el("dt", None, "Check version"),
        el("dd", None, el("code", None, f"{finding.check_id} {finding.check_version}")),
    ]
    if finding.status is Status.RECOMMENDATION:
        rows += [
            el("dt", None, "Why"),
            el("dd", None, finding.rationale or ""),
            el("dt", None, "Based on"),
            el("dd", None, _based_on(finding, by_id)),
        ]
    if finding.status is Status.NOT_DETERMINABLE:
        rows += [
            el("dt", None, "Question"),
            el("dd", None, finding.question or ""),
            el("dt", None, "Reason"),
            el(
                "dd",
                None,
                el("code", None, finding.reason_code.value if finding.reason_code else ""),
            ),
        ]
        if finding.would_require:
            rows += [el("dt", None, "Would need"), el("dd", None, finding.would_require)]
    evidence = _evidence_list(finding)
    if evidence is not None:
        rows += [el("dt", None, "Evidence"), el("dd", None, evidence)]
    classes = f"finding finding-{_BADGES[finding.status][0].removeprefix('badge-')}"
    if finding.defect:
        classes += " is-defect"
    return el(
        "details",
        {"id": finding.id, "class": classes},
        _summary_line(finding),
        el("dl", {"class": "detail"}, rows),
    )


def _part_heading(group: Group, part: Part, level: str) -> Markup | None:
    """Head one part of a group: Original, Copy, or The pair, with its URL.

    :param group: The group.
    :param part: The part.
    :param level: The heading's tag.
    :return: The heading, or ``None`` for a page on its own.
    """
    if part.role is None:
        return None
    if part.pair_check:
        return el(level, None, part.role)
    return el(level, None, f"{part.role}: ", link(part.subject))


def _group_heading(group: Group, level: str) -> Markup:
    """Head a group: a pair, or a page.

    :param group: The group.
    :param level: The heading's tag.
    :return: The heading.
    """
    if group.pair is not None:
        return el(
            level,
            None,
            "Pair: ",
            link(group.pair.copy),
            " (copy of ",
            link(group.pair.original),
            ")",
        )
    return el(level, None, link(group.subject or ""))


def _ledger_text(ledger: "LedgerStatus | None") -> str:
    """Say whether the run was recorded, with the tip or the reason.

    :param ledger: The run's ledger status, or ``None`` without a store.
    :return: The sentence.
    """
    if ledger is None:
        return "Ledger: not recorded: no receipt store was used for this report."
    if not ledger.recorded:
        return f"Ledger: not recorded: {ledger.reason or 'unknown reason'}"
    text = f"Ledger: recorded, tip {ledger.tip}"
    if ledger.reason is not None:
        text += f"; but {ledger.reason}"
    if ledger.checked_before is not None and ledger.checked_before.value == "NOT_DETERMINABLE":
        text += " (before this run, the ledger had no anchor to check against: not determinable)"
    return text


def _header(run: Run, title: str, ledger: "LedgerStatus | None") -> Markup:
    """Build the header: the mark, the title, the run, the times, and the ledger.

    :param run: The run.
    :param title: The report's title.
    :param ledger: The ledger status.
    :return: The ``<header>``.
    """
    return el(
        "header",
        None,
        _mark(),
        el(
            "div",
            None,
            el("h1", None, title),
            el(
                "p",
                {"class": "meta"},
                "Run ",
                el("code", None, run.id),
                f" · Cernis {run.cernis_version}",
            ),
            el(
                "p",
                {"class": "meta"},
                f"Started {run.started_at.isoformat()} · Finished {run.finished_at.isoformat()}",
            ),
            el("p", {"class": "meta"}, _ledger_text(ledger)),
        ),
    )


def _site(site: SiteRecord) -> Markup:
    """Show how one site was typed; an assumed site is labeled visibly.

    :param site: The site record.
    :return: A list item.
    """
    if site.assumed:
        return el(
            "li",
            None,
            link(site.origin),
            ": ",
            el("span", {"class": "assumed"}, "Assumed"),
            " ",
            ASSUMED_NOTE,
        )
    how: list[Child] = [f"Site type: {site.site_type} (", site.selection.value]
    if site.platform is not None:
        how += [f": {site.platform.id} {site.platform.version}, {site.platform.evidence}"]
        if site.platform.others:
            how += [f"; also matched: {'; '.join(site.platform.others)}"]
    how.append(")")
    return el("li", None, link(site.origin), ": ", how)


def _sites(run: Run) -> Markup:
    """Build the Sites section.

    :param run: The run.
    :return: The section.
    """
    body: Child = (
        el("ul", None, [_site(site) for site in run.sites])
        if run.sites
        else el("p", None, "This run recorded no sites.")
    )
    skips: Child = None
    if run.platform_skips:
        skips = [
            el("h3", None, "Platform plugins skipped"),
            el(
                "ul",
                None,
                [
                    el(
                        "li",
                        None,
                        f"{skip.platform_id}: raised {skip.error_type} while {skip.stage}"
                        + (f" ({skip.count} times)" if skip.count > 1 else ""),
                    )
                    for skip in run.platform_skips
                ],
            ),
        ]
    return el(
        "section",
        {"id": "sites", "aria-labelledby": "sites-h"},
        el("h2", {"id": "sites-h"}, "Sites"),
        body,
        skips,
    )


def _summary(run: Run) -> Markup:
    """Build the Summary: plain counts by status, and AUTHOR defects per article.

    :param run: The run.
    :return: The section.
    """
    counts = section_counts(run)
    defects = author_defects(run)
    flagged = sum(1 for count in defects.values() if count)
    rows = [
        ("Observed", counts["observed"]),
        ("of which site-level", counts["site"]),
        ("Recommendations", counts["recommendations"]),
        ("Not determinable", counts["not_determinable"]),
    ]
    return el(
        "section",
        {"id": "summary", "aria-labelledby": "summary-h"},
        el("h2", {"id": "summary-h"}, "Summary"),
        el(
            "dl",
            {"class": "counts"},
            [[el("dt", None, name), el("dd", None, str(n))] for name, n in rows],
        ),
        el("h3", None, "AUTHOR defects per article"),
        el(
            "ul",
            None,
            [el("li", None, link(subject), f": {count}") for subject, count in defects.items()],
        ),
        el(
            "p",
            None,
            f"Articles with at least one AUTHOR defect: {flagged} of {len(run.subjects)}.",
        ),
    )


def _act_item(finding: Finding, by_id: Mapping[str, Finding]) -> Markup:
    """Show one thing the author can act on: summary, check, what it rests on, evidence.

    :param finding: An AUTHOR defect or recommendation.
    :param by_id: Every finding in the run, by id.
    :return: The item.
    """
    evidence = _evidence_list(finding)
    return el(
        "div",
        {"class": "act-item"},
        el(
            "p",
            None,
            _badge(finding.status),
            el("span", {"class": "defect"}, "Defect") if finding.defect else None,
            " ",
            el("a", {"href": f"#{finding.id}"}, finding.summary),
            " ",
            el("code", None, finding.check_id),
        ),
        [el("p", {"class": "muted"}, "Based on:"), _based_on(finding, by_id)]
        if finding.status is Status.RECOMMENDATION
        else None,
        el("details", None, el("summary", None, "Evidence"), evidence)
        if evidence is not None
        else None,
    )


def _actionable(run: Run, by_id: Mapping[str, Finding]) -> Markup:
    """Build What you can act on: open, by page; a plain sentence when empty.

    :param run: The run.
    :param by_id: Every finding in the run, by id.
    :return: The section.
    """
    chosen = actionable(run)
    heading = el("h2", {"id": "actionable-h"}, f"What you can act on ({len(chosen)})")
    if not chosen:
        return el(
            "section",
            {"id": "actionable", "aria-labelledby": "actionable-h"},
            heading,
            el("p", None, NOTHING),
        )
    ids = {finding.id for finding in chosen}
    body: list[Child] = [el("p", None, ASSUMED_PAGES) if any_assumed(run) else None]
    for group in page_groups(run):
        parts: list[Child] = []
        for part in group.parts:
            mine = [f for f in run.findings if f.id in ids and part.holds(f)]
            if mine:
                parts += [_part_heading(group, part, "h4"), [_act_item(f, by_id) for f in mine]]
        if parts:
            body += [_group_heading(group, "h3"), parts]
    return el(
        "section",
        {"id": "actionable", "aria-labelledby": "actionable-h"},
        el("details", {"class": "actionable", "open": ""}, el("summary", None, heading), body),
    )


def _findings(run: Run, by_id: Mapping[str, Finding]) -> Markup:
    """Build All findings: site-level first, then by page (pairs together), then by status.

    :param run: The run.
    :param by_id: Every finding in the run, by id.
    :return: The section.
    """
    body: list[Child] = []
    site = [f for f in run.findings if f.check_id in SITE_LEVEL]
    if site:
        body += [el("h3", None, "Site"), [_finding(f, by_id) for f in site]]
    for group in page_groups(run):
        parts: list[Child] = []
        for part in group.parts:
            statuses: list[Child] = []
            # One level below the part's heading, or the page's when the part has none.
            level = "h4" if part.role is None else "h5"
            for status, label in _SECTIONS:
                mine = [
                    f
                    for f in run.findings
                    if f.status is status and f.check_id not in SITE_LEVEL and part.holds(f)
                ]
                if mine:
                    statuses += [
                        el(level, None, f"{label} ({len(mine)})"),
                        [_finding(f, by_id) for f in mine],
                    ]
            if statuses:
                parts += [_part_heading(group, part, "h4"), statuses]
        if parts:
            body += [_group_heading(group, "h3"), parts]
    return el(
        "section",
        {"id": "findings", "aria-labelledby": "findings-h"},
        el("h2", {"id": "findings-h"}, f"All findings ({len(run.findings)})"),
        body,
    )


def _receipt_row(receipt: Receipt) -> Markup:
    """Show one receipt: id, URL, status, time, and body hash.

    :param receipt: The receipt.
    :return: A table row.
    """
    status = (
        str(receipt.status_code) if receipt.status_code is not None else receipt.error_kind.value
    )
    return el(
        "tr",
        {"id": receipt.id},
        el("td", None, el("code", None, receipt.id)),
        el("td", None, link(receipt.requested_url)),
        el("td", None, status),
        el("td", None, receipt.fetched_at.isoformat()),
        el("td", None, el("code", None, receipt.body_sha256 or "none")),
    )


def _footer(run: Run) -> Markup:
    """Build the footer: the run's receipts, and the principles.

    :param run: The run.
    :return: The ``<footer>``.
    """
    head = el(
        "tr",
        None,
        [
            el("th", {"scope": "col"}, name)
            for name in ("Receipt", "URL", "Status", "Fetched", "Body SHA-256")
        ],
    )
    return el(
        "footer",
        None,
        el("h2", None, f"Receipts ({len(run.receipts)})"),
        el(
            "div",
            {"class": "receipts"},
            el(
                "table",
                None,
                el("thead", None, head),
                el("tbody", None, [_receipt_row(r) for r in run.receipts]),
            ),
        ),
        el("p", {"class": "principles"}, PRINCIPLES),
    )


def report_html(run: Run, ledger: "LedgerStatus | None" = None) -> str:
    """Render a run as the HTML report.

    :param run: The run.
    :param ledger: Whether the run went to the receipt store, or ``None``
        when there is no store (the header then says it was not recorded).
    :return: The document, with a trailing newline.
    """
    found = report_title(run)
    title = f"Cernis audit: {found}" if found else "Cernis audit"
    by_id = {finding.id: finding for finding in run.findings}
    head = Markup(
        '<meta charset="utf-8">'
        + str(_void("meta", {"name": "viewport", "content": "width=device-width, initial-scale=1"}))
        # The policy is a constant with no double quote, so it is written as is.
        + f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'
        + '<meta name="referrer" content="no-referrer">'
        + '<meta name="color-scheme" content="light dark">'
        + str(el("title", None, title))
        + f"<style>{CSS}</style>"
    )
    body = el(
        "body",
        None,
        el(
            "div",
            {"class": "page"},
            _header(run, title, ledger),
            el(
                "main",
                None,
                _sites(run),
                _summary(run),
                _actionable(run, by_id),
                _findings(run, by_id),
            ),
            _footer(run),
        ),
    )
    document = el("html", {"lang": "en"}, el("head", None, head), body)
    return f"<!DOCTYPE html>\n{document}\n"
