"""The GEO/AEO peritext checks (Session 9, DESIGN.md section 4): what answer engines read.

Four checks about what a page tells search engines and AI answer engines in
its HTML as served, each reporting facts, with absence as evidence
(principle 5):

- ``peri.jsonld.article``: for each JSON-LD item whose ``@type`` is the
  schema.org type ``Article``, ``BlogPosting``, ``NewsArticle``, or
  ``TechArticle`` (a bare name, ``schema:`` and the name, or a schema.org
  IRI; at the top level, in a top-level array, or in an ``@graph``), one
  finding per property in :data:`ARTICLE_PROPERTIES`. A defect only when a
  date is present and is not an ISO 8601 date or date-time (:func:`iso_date`).
  An ``author`` or ``publisher`` given by ``@id`` alone is named from a node
  with that ``@id`` in the same block.
- ``peri.dates``: each source of a published or modified date (JSON-LD,
  ``article:published_time`` and ``article:modified_time``, and ``<time
  datetime>`` elements in the extracted article body), then one fact on
  whether they agree, compared as days in UTC. A ``<time>`` element's roles
  come from its classes: ``published`` or ``dt-published``, ``updated`` or
  ``dt-updated`` (microformats h-entry and its hAtom names); one with
  neither is reported, not compared. Never a defect.
- ``peri.author``: each source of an author name (the author ``meta`` tag,
  ``article:author``, each article item's JSON-LD ``author``, and
  ``rel="author"`` links), then one fact on whether they agree, after
  Unicode NFC, whitespace, and case-folding. A URL is never compared as a
  name. Visible bylines are not read: no extractor knows where a byline is.
  Never a defect.
- ``peri.content.served``: the extracted article body's word count (tokens
  with a letter or digit) in the HTML as served, before any script runs;
  with no body, ``REQUIRES_RENDERING`` for an app shell
  (:data:`APP_SHELL_WORDS`), else the extractor's reason. Never a defect.

**Actors** (DESIGN.md section 3): every JSON-LD source takes the ``json-ld``
field's control from ``head_fields.toml``, as a ``meta`` source takes its
field's: ``AUTHOR`` on WordPress and owned sites, ``UNKNOWN`` on DEV and with
no site type.
The article body is the author's on DEV, WordPress, and owned sites; how the
page is served is the platform's on DEV. An agreement fact's actor is its
sources' actor when they share one, else ``UNKNOWN``.
"""

import json
import re
import unicodedata
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from selectolax.lexbor import LexborHTMLParser, LexborNode

from cernis.checks.registry import check
from cernis.history.fields import head_field_control
from cernis.model import Actor, Evidence, Finding, ReasonCode, Receipt, Status
from cernis.parse.extractors import Article, SiteType
from cernis.parse.html import (
    JsonLdBlock,
    MetaTag,
    ParsedPage,
    is_json_ld,
    normalize_text,
    rel_tokens,
    visible_text,
)

NewId = Callable[[], str]
"""Returns the next finding id in the run."""

ARTICLE_TYPES: tuple[str, ...] = ("Article", "BlogPosting", "NewsArticle", "TechArticle")
"""The schema.org ``@type`` values ``peri.jsonld.article`` reads (``BlogPosting``,
``NewsArticle``, and ``TechArticle`` are subtypes of ``Article``)."""

ARTICLE_PROPERTIES: tuple[str, ...] = (
    "headline",
    "author",
    "datePublished",
    "dateModified",
    "image",
    "publisher",
)
"""The properties ``peri.jsonld.article`` reports on, in order."""

GOOGLE_RECOMMENDED: frozenset[str] = frozenset(
    {"headline", "author", "datePublished", "dateModified", "image"}
)
"""The properties Google Search Central's Article structured data documentation
recommends (read 2026-12-01; it requires none). ``publisher`` is not among them."""

DATE_PROPERTIES: frozenset[str] = frozenset({"datePublished", "dateModified"})
"""The properties whose values must be schema.org ``Date`` or ``DateTime``."""

SCHEMA_DATES = "schema.org's Date and DateTime types"
"""How a finding names the date standard."""

APP_SHELL_WORDS = 50
"""A page with no extracted body is an app shell when ``<body>`` has fewer
visible words than this and at least one script (:data:`SCRIPT_TYPES`)."""

SCRIPT_TYPES: frozenset[str] = frozenset(
    {
        "",
        "module",
        "text/javascript",
        "application/javascript",
        "text/ecmascript",
        "application/ecmascript",
    }
)
"""The ``script`` ``type`` values that mean a script a browser runs (an absent
``type`` is ``""``); data blocks such as ``application/json`` are not counted."""

WHOLE_DOCUMENT = "the whole document"
"""The location of a search that covered the page and found nothing."""

NO_AUTHOR = "The page names no author in any source Cernis reads"
"""How ``peri.author``'s agreement fact begins when no source names anyone."""

NOT_SEARCHED = "None of the page's "
"""How ``peri.jsonld.article``'s no-item fact begins when a block did not parse."""

NONE_PARSED = "None of the page's JSON-LD blocks parsed"
"""How ``peri.jsonld.article``'s no-item fact begins when no block parsed."""

BODY_TIMES = "time elements in the article body"
"""``peri.dates``'s target for the body's ``<time>`` elements."""

_YEAR = r"(?P<year>[+-][0-9]{4,}|[0-9]{4})"
_CALENDAR = (
    re.compile(_YEAR + r"-(?P<month>[0-9]{2})-(?P<day>[0-9]{2})"),
    re.compile(_YEAR + r"(?P<month>[0-9]{2})(?P<day>[0-9]{2})"),
)
_ORDINAL = (
    re.compile(_YEAR + r"-(?P<ordinal>[0-9]{3})"),
    re.compile(_YEAR + r"(?P<ordinal>[0-9]{3})"),
)
_WEEK = (
    re.compile(_YEAR + r"-W(?P<week>[0-9]{2})(?:-(?P<weekday>[1-7]))?"),
    re.compile(_YEAR + r"W(?P<week>[0-9]{2})(?P<weekday>[1-7])?"),
)
_MONTH = re.compile(_YEAR + r"-(?P<month>[0-9]{2})")
_YEAR_ONLY = re.compile(_YEAR)
_TIME = re.compile(
    r"(?P<hour>[0-9]{2})(?::?(?P<minute>[0-9]{2})(?::?(?P<second>[0-9]{2}))?)?"
    r"(?:[.,](?P<fraction>[0-9]+))?"
    r"(?P<zone>Z|(?P<sign>[+-])(?P<zh>[0-9]{2})(?::?(?P<zm>[0-9]{2}))?)?"
)
_MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
_PUBLISHED_CLASSES = frozenset({"published", "dt-published"})
_UPDATED_CLASSES = frozenset({"updated", "dt-updated"})
_SCHEMA_IRI = re.compile(r"https?://(?:www\.)?schema\.org/([A-Za-z]+)/?")


@dataclass(frozen=True, kw_only=True)
class ParsedDate:
    """An ISO 8601 date or date-time, and the day it names when Cernis can place it.

    :param day: The day: in UTC when the value has a time zone, else as
        written; ``None`` when the value names no single day Cernis can
        place (a month, a year, a year outside 1 to 9999, or a moment the
        time zone moves out of that range).
    :param zoned: Whether the value had a time zone.
    """

    day: date | None
    zoned: bool


def _leap(year: int) -> bool:
    """Tell whether a year of the proleptic Gregorian calendar is a leap year.

    :param year: The year, any integer (ISO 8601 allows year 0 and negative years).
    :return: Whether it has a 29 February.
    """
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def _placeable(year: int) -> bool:
    """Tell whether Python's ``date`` can hold a year.

    :param year: The year.
    :return: Whether it is 1 to 9999.
    """
    return 1 <= year <= 9999


def _date_part(text: str) -> tuple[date | None, bool] | None:
    """Read the date part of an ISO 8601 value.

    :param text: The date part: calendar (complete, or reduced to a month or
        a year), ordinal, or week date, in the extended or basic format, with
        an optional expanded year.
    :return: The day (``None`` when it names no single placeable day) and
        whether the date is complete, or ``None`` if it is not ISO 8601.
    """
    for pattern in _CALENDAR:
        match = pattern.fullmatch(text)
        if match is not None:
            year, month, day = int(match["year"]), int(match["month"]), int(match["day"])
            if not 1 <= month <= 12:
                return None
            days = 29 if month == 2 and _leap(year) else _MONTH_DAYS[month - 1]
            if not 1 <= day <= days:
                return None
            return (date(year, month, day) if _placeable(year) else None), True
    for pattern in _ORDINAL:
        match = pattern.fullmatch(text)
        if match is not None:
            year, ordinal = int(match["year"]), int(match["ordinal"])
            if not 1 <= ordinal <= (366 if _leap(year) else 365):
                return None
            placed = date(year, 1, 1) + timedelta(days=ordinal - 1) if _placeable(year) else None
            return placed, True
    for pattern in _WEEK:
        match = pattern.fullmatch(text)
        if match is not None:
            year, week = int(match["year"]), int(match["week"])
            weekday = int(match["weekday"]) if match["weekday"] else None
            if not 1 <= week <= 53:
                return None
            if not _placeable(year):
                return None, weekday is not None
            try:
                placed = date.fromisocalendar(year, week, weekday or 1)
            except ValueError:
                return None
            return (placed if weekday else None), weekday is not None
    match = _MONTH.fullmatch(text)
    if match is not None:
        return (None, False) if 1 <= int(match["month"]) <= 12 else None
    if _YEAR_ONLY.fullmatch(text) is not None:
        return None, False
    return None


def iso_date(text: str) -> ParsedDate | None:
    """Read an ISO 8601 date or date-time, as schema.org's ``Date`` and ``DateTime`` use.

    schema.org's ``Date`` is "a date value in ISO 8601 date format", and its
    ``DateTime`` is ``[-]CCYY-MM-DDThh:mm:ss[Z|(+|-)hh:mm]``. Accepted here:
    calendar dates (complete, or reduced to a month or a year), ordinal and
    week dates, the extended and basic formats, an expanded year with a
    sign, and a complete date, ``T``, and a time of ``hh``, ``hh:mm``, or
    ``hh:mm:ss``, with an optional decimal fraction and an optional ``Z``,
    ``+hh``, ``+hhmm``, or ``+hh:mm``. Only ASCII digits. Values are checked
    (no thirteenth month or 30 February; ``24:00`` only as the end of a day;
    a 60th second for a leap second). Surrounding whitespace is ignored.

    :param text: The value.
    :return: The value's day, or ``None`` if it is not ISO 8601.
    """
    value = text.strip()
    date_text, separator, time_text = value.partition("T")
    read = _date_part(date_text)
    if read is None:
        return None
    day, complete = read
    if not separator:
        return ParsedDate(day=day if complete else None, zoned=False)
    match = _TIME.fullmatch(time_text) if complete else None
    if match is None:
        return None
    hour, minute = int(match["hour"]), int(match["minute"] or 0)
    second, fraction = int(match["second"] or 0), match["fraction"] or ""
    if hour > 24 or minute > 59 or second > 60:
        return None
    if hour == 24 and (minute or second or fraction.strip("0")):
        return None
    zoned = match["zone"] is not None
    offset = timedelta(0)
    if match["sign"]:
        zone_hours, zone_minutes = int(match["zh"]), int(match["zm"] or 0)
        if zone_hours > 23 or zone_minutes > 59:
            return None
        offset = timedelta(hours=zone_hours, minutes=zone_minutes)
        offset = offset if match["sign"] == "+" else -offset
    if day is None:
        return ParsedDate(day=None, zoned=zoned)
    try:
        moment = datetime.combine(day, time(0)) + timedelta(
            hours=hour, minutes=minute, seconds=min(second, 59)
        )
        return ParsedDate(day=(moment - offset).date(), zoned=zoned)
    except OverflowError:
        return ParsedDate(day=None, zoned=zoned)


def _date_text(value: object) -> str | None:
    """Return the text of a JSON-LD date value.

    :param value: A string, or a value object such as ``{"@value": "2026-10-20"}``.
    :return: The text, or ``None`` if the value is neither.
    """
    if isinstance(value, dict):
        value = value.get("@value")
    return value if isinstance(value, str) else None


def _iso_value(value: object) -> ParsedDate | None:
    """Read a JSON-LD date value.

    :param value: The value.
    :return: Its day, or ``None`` if it is not ISO 8601 text.
    """
    text = _date_text(value)
    return iso_date(text) if text is not None else None


@dataclass(frozen=True, kw_only=True)
class ArticleItem:
    """One JSON-LD item whose ``@type`` is an article type.

    :param block: The block's number, from 1.
    :param path: Where the item is in the block: empty for the block
        itself, ``[N]`` in a top-level array, ``@graph[N]`` in a graph, or
        ``@graph`` for a graph of one node.
    :param kind: The first article type it declares.
    :param value: The item.
    :param nodes: Every item of the block, for ``@id`` references.
    """

    block: int
    path: str
    kind: str
    value: dict[str, object]
    nodes: tuple[dict[str, object], ...]

    @property
    def name(self) -> str:
        """The item, as a finding names it."""
        where = f" ({self.path})" if self.path else ""
        return f"the {self.kind} item in JSON-LD block {self.block}{where}"

    def location(self, prop: str) -> str:
        """Name where a property of this item is.

        :param prop: The property.
        :return: The location.
        """
        where = f" {self.path}" if self.path else ""
        return f'script[type="application/ld+json"] #{self.block}{where} {prop}'


def _type_name(declared: str) -> str | None:
    """Read a ``@type`` value as a schema.org type name.

    :param declared: The value: a bare name (schema.org, the vocabulary the
        page's ``@context`` is assumed to give), ``schema:`` and a name, or a
        schema.org IRI.
    :return: The name, or ``None`` for another vocabulary's term or IRI.
    """
    if declared.startswith("schema:"):
        return declared.removeprefix("schema:")
    match = _SCHEMA_IRI.fullmatch(declared)
    if match is not None:
        return match.group(1)
    if ":" in declared or "/" in declared:
        return None
    return declared


def _article_kind(node: dict[str, object]) -> str | None:
    """Return the first article type an item declares.

    :param node: The item.
    :return: The type's name, or ``None`` if it declares none.
    """
    declared = node.get("@type")
    for name in declared if isinstance(declared, list) else [declared]:
        if isinstance(name, str):
            short = _type_name(name)
            if short in ARTICLE_TYPES:
                return short
    return None


def article_items(blocks: Sequence[JsonLdBlock]) -> list[ArticleItem]:
    """Find every article-type item in the page's JSON-LD.

    :param blocks: The page's JSON-LD blocks; those that did not parse are skipped.
    :return: The items, in document order.
    """
    items: list[ArticleItem] = []
    for block in blocks:
        if not block.parsed:
            continue
        top = block.value
        roots = [(f"[{i}]", v) for i, v in enumerate(top)] if isinstance(top, list) else [("", top)]
        candidates: list[tuple[str, object]] = []
        for path, node in roots:
            candidates.append((path, node))
            graph = node.get("@graph") if isinstance(node, dict) else None
            if isinstance(graph, list):
                candidates.extend((f"{path}@graph[{i}]", g) for i, g in enumerate(graph))
            elif isinstance(graph, dict):
                candidates.append((f"{path}@graph", graph))
        nodes = tuple(n for _, n in candidates if isinstance(n, dict))
        for path, node in candidates:
            if not isinstance(node, dict):
                continue
            kind = _article_kind(node)
            if kind is not None:
                items.append(
                    ArticleItem(
                        block=block.index + 1, path=path, kind=kind, value=node, nodes=nodes
                    )
                )
    return items


def _values(value: object) -> list[object]:
    """Treat a JSON-LD value as a list of values.

    :param value: The value.
    :return: Its items if it is a list, else a list of it alone.
    """
    return list(value) if isinstance(value, list) else [value]


def _show(value: object) -> str:
    """Write a JSON value as a finding shows it.

    :param value: The value.
    :return: A string as itself; anything else as compact JSON.
    """
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _is_url(value: str) -> bool:
    """Tell whether a value is an http(s) URL rather than a name.

    :param value: The value.
    :return: Whether it starts with ``http://`` or ``https://``.
    """
    return value.strip().lower().startswith(("http://", "https://"))


@dataclass(frozen=True, kw_only=True)
class Named:
    """The names a JSON-LD ``author`` or ``publisher`` gives.

    :param names: Each name, whitespace-normalized, in order.
    :param by_id: Whether a name came from a node referenced by ``@id``.
    :param as_text: Whether a name was given as text, not as an object.
    """

    names: tuple[str, ...]
    by_id: bool
    as_text: bool


def named(value: object, nodes: Sequence[dict[str, object]]) -> Named:
    """Read the names of a JSON-LD person or organization value.

    A URL given as text, or as a ``name``, is not a name.

    :param value: The ``author`` or ``publisher`` value: text, an object, or a list.
    :param nodes: The block's items, for ``@id`` references; the first node
        with the ``@id`` that has a name gives it.
    :return: The names found.
    """
    names: list[str] = []
    by_id = as_text = False
    for item in _values(value):
        if isinstance(item, str):
            if item.strip() and not _is_url(item):
                names.append(normalize_text(item))
                as_text = True
            continue
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        if isinstance(name, str) and name.strip() and not _is_url(name):
            names.append(normalize_text(name))
            continue
        ref = item.get("@id")
        if ref is None:
            continue
        for node in nodes:
            found = node.get("name") if node.get("@id") == ref else None
            if isinstance(found, str) and found.strip() and not _is_url(found):
                names.append(normalize_text(found))
                by_id = True
                break
    return Named(names=tuple(names), by_id=by_id, as_text=as_text)


def _image_urls(value: object) -> list[str]:
    """Read the URLs of a JSON-LD ``image`` value.

    :param value: The value: a URL, an ``ImageObject``, or a list of either.
    :return: The URLs found, in order.
    """
    urls: list[str] = []
    for item in _values(value):
        if isinstance(item, str) and item.strip():
            urls.append(item.strip())
        elif isinstance(item, dict):
            for key in ("url", "contentUrl", "@id"):
                found = item.get(key)
                if isinstance(found, str) and found.strip():
                    urls.append(found.strip())
                    break
    return urls


def _blank(value: object) -> bool:
    """Tell whether a present JSON-LD value says nothing.

    :param value: The value.
    :return: Whether it is null, blank text, or an empty list or object.
    """
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, dict)):
        return not value
    return False


def jsonld_actor(site: SiteType | None) -> Actor:
    """Say who controls a page's JSON-LD, from ``head_fields.toml``.

    The control file is the one source for who controls a head field, and
    every JSON-LD block is its ``json-ld`` field: ``AUTHOR`` on WordPress and
    owned sites, ``UNKNOWN`` on DEV (the author's title and name mixed with
    DEV's dates and publisher) and with no site type.

    :param site: The page's site type.
    :return: The ``json-ld`` field's control.
    """
    return meta_actor(site, "json-ld")


def meta_actor(site: SiteType | None, field: str) -> Actor:
    """Say who controls a head field, from ``head_fields.toml``.

    :param site: The page's site type.
    :param field: The head field's name, such as ``meta:name:author``.
    :return: The field's control.
    """
    return head_field_control().control("generic" if site is None else site.value, field)[0]


def body_actor(site: SiteType | None) -> Actor:
    """Say who controls what is in the article body.

    :param site: The page's site type.
    :return: ``AUTHOR`` on DEV, WordPress, and owned sites, else ``UNKNOWN``.
    """
    if site in (SiteType.DEV, SiteType.WORDPRESS, SiteType.OWNED):
        return Actor.AUTHOR
    return Actor.UNKNOWN


def page_actor(site: SiteType | None) -> Actor:
    """Say who controls the page's template, outside the body and the head fields.

    :param site: The page's site type.
    :return: ``AUTHOR`` on WordPress and owned sites, else ``UNKNOWN``.
    """
    if site in (SiteType.WORDPRESS, SiteType.OWNED):
        return Actor.AUTHOR
    return Actor.UNKNOWN


def served_actor(site: SiteType | None) -> Actor:
    """Say who controls how a page is served.

    :param site: The page's site type.
    :return: ``PLATFORM`` on DEV, ``AUTHOR`` on WordPress and owned sites,
        else ``UNKNOWN``.
    """
    if site is SiteType.DEV:
        return Actor.PLATFORM
    if site in (SiteType.WORDPRESS, SiteType.OWNED):
        return Actor.AUTHOR
    return Actor.UNKNOWN


def _shared(actors: Sequence[Actor], fallback: Actor) -> Actor:
    """Combine the actors of the sources a fact rests on.

    :param actors: The sources' actors.
    :param fallback: The actor when there are no sources.
    :return: Their one actor, ``UNKNOWN`` if they differ, else ``fallback``.
    """
    distinct = set(actors)
    if not distinct:
        return fallback
    return distinct.pop() if len(distinct) == 1 else Actor.UNKNOWN


def _series(parts: Sequence[str]) -> str:
    """Join parts as English does: ``a``, ``a and b``, ``a, b, and c``.

    :param parts: The parts.
    :return: The joined text.
    """
    if len(parts) <= 2:
        return " and ".join(parts)
    return ", ".join(parts[:-1]) + ", and " + parts[-1]


def _plural(count: int, noun: str) -> str:
    """Write a count and a noun.

    :param count: The count.
    :param noun: The noun, singular.
    :return: ``1 block`` or ``2 blocks``.
    """
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


@dataclass(frozen=True, kw_only=True)
class ServedPage:
    """What the page's ``<body>`` holds before any script runs.

    :param words: Words of visible text in ``<body>``.
    :param scripts: Scripts in the document a browser runs (:data:`SCRIPT_TYPES`).
    """

    words: int
    scripts: int


def _words(text: str) -> int:
    """Count words: whitespace-separated tokens with at least one letter or digit.

    :param text: The text.
    :return: The count; punctuation alone, such as a comma after a link, is not a word.
    """
    return sum(1 for token in text.split() if any(c.isalnum() for c in token))


def _runs(node: LexborNode) -> bool:
    """Tell whether a ``script`` element is one a browser runs.

    :param node: The element.
    :return: Whether its ``type`` is absent or a JavaScript type, and it is not JSON-LD.
    """
    kind = (node.attributes.get("type") or "").split(";", 1)[0].strip().lower()
    return kind in SCRIPT_TYPES and not is_json_ld(node)


def served_page(tree: LexborHTMLParser) -> ServedPage:
    """Count what an app shell would lack: body text, and the scripts that would add it.

    :param tree: The parsed document.
    :return: The counts.
    """
    body = tree.body
    words = _words(visible_text(body)) if body is not None else 0
    scripts = sum(1 for node in tree.css("script") if _runs(node))
    return ServedPage(words=words, scripts=scripts)


@dataclass(frozen=True, kw_only=True)
class AuthorLink:
    """One element whose ``rel`` includes ``author``.

    :param tag: ``a`` or ``link``.
    :param href: Its ``href``, or empty.
    :param text: Its text, normalized; empty for a ``link``.
    """

    tag: str
    href: str
    text: str


def author_links(tree: LexborHTMLParser) -> tuple[AuthorLink, ...]:
    """Collect the ``a`` and ``link`` elements whose ``rel`` includes ``author``.

    :param tree: The parsed document.
    :return: The links, in document order, from the whole document.
    """
    return tuple(
        AuthorLink(
            tag=node.tag or "",
            href=(node.attributes.get("href") or "").strip(),
            text=normalize_text(node.text(deep=True)) if node.tag == "a" else "",
        )
        for node in tree.css("a[rel], link[rel]")
        if "author" in rel_tokens(node)
    )


class _Geo:
    """What the four checks need from one page.

    :param page: The parsed page.
    :param receipt: Its receipt.
    :param article: The article body, as the extractor found it.
    :param served: The ``<body>`` counts.
    :param links: The ``rel="author"`` links.
    :param subject_url: The audited URL.
    :param site: The page's site type.
    :param new_id: The run's finding id source.
    """

    def __init__(
        self,
        *,
        page: ParsedPage,
        receipt: Receipt,
        article: Article,
        served: ServedPage,
        links: tuple[AuthorLink, ...],
        subject_url: str,
        site: SiteType | None,
        new_id: NewId,
    ) -> None:
        self.page = page
        self.receipt = receipt
        self.article = article
        self.served = served
        self.links = links
        self.subject_url = subject_url
        self.site = site
        self.new_id = new_id
        self.items = article_items(page.json_ld)

    def evidence(
        self, location: str, observed: str | None, searched_for: str | None = None
    ) -> Evidence:
        """Record what was seen, or searched for, on this page.

        :param location: Where Cernis looked.
        :param observed: The value found, or ``None``.
        :param searched_for: What Cernis looked for, when nothing was found.
        :return: The evidence.
        """
        return Evidence(
            receipt_id=self.receipt.id,
            location=location,
            observed=observed,
            searched_for=searched_for,
        )

    def observed(
        self,
        check_id: str,
        target: str,
        summary: str,
        evidence: Sequence[Evidence],
        actor: Actor,
        *,
        defect: bool = False,
    ) -> Finding:
        """Build an OBSERVED finding.

        :param check_id: The check.
        :param target: The target.
        :param summary: One sentence or a few.
        :param evidence: What was seen or searched for.
        :param actor: The actor.
        :param defect: Whether the table's defect condition holds.
        :return: The finding.
        """
        return Finding(
            id=self.new_id(),
            check_id=check_id,
            check_version=check(check_id).version,
            status=Status.OBSERVED,
            actor=actor,
            subject_url=self.subject_url,
            summary=summary,
            target=target,
            evidence=tuple(evidence),
            defect=defect,
        )

    def no_body(self, check_id: str, target: str, question: str, actor: Actor) -> Finding:
        """Build the NOT_DETERMINABLE finding for a question that needs the article body.

        :param check_id: The check.
        :param target: The target.
        :param question: What cannot be answered.
        :param actor: The actor.
        :return: ``REQUIRES_RENDERING`` for an app shell (``peri.content.served``
            only), ``REQUIRES_EXTERNAL_DATA`` for the generic extractor, else
            ``AMBIGUOUS`` with the extractor's reason.
        """
        extractor = self.article.extractor
        served = self.served
        evidence: tuple[Evidence, ...] = ()
        would_require = None
        if check_id == "peri.content.served" and app_shell(served):
            code = ReasonCode.REQUIRES_RENDERING
            why = (
                f"no article body was found, and the page has {served.words} words of visible "
                f"text in <body> and {_plural(served.scripts, 'script')}, as a JavaScript app "
                "shell has; Cernis does not run scripts"
            )
            counted = (
                f"{served.words} words of visible text in <body>, and "
                f"{served.scripts} script elements"
            )
            evidence = (self.evidence("<body>", counted),)
        elif not extractor.selectors:
            code = ReasonCode.REQUIRES_EXTERNAL_DATA
            why = f"the {extractor.id} extractor finds no article body"
            would_require = "a site type whose extractor finds the article body (dev or wordpress)"
        else:
            code = ReasonCode.AMBIGUOUS
            why = self.article.problem or "no article body was found"
            evidence = (self.evidence("article body", why),)
        return Finding(
            id=self.new_id(),
            check_id=check_id,
            check_version=check(check_id).version,
            status=Status.NOT_DETERMINABLE,
            actor=actor,
            subject_url=self.subject_url,
            summary=f"{question} is not determinable: {why}.",
            target=target,
            evidence=evidence,
            reason_code=code,
            question=question,
            would_require=would_require,
        )


def app_shell(served: ServedPage) -> bool:
    """Tell whether a page with no extracted body looks like a JavaScript app shell.

    :param served: The ``<body>`` counts.
    :return: Whether ``<body>`` has fewer than :data:`APP_SHELL_WORDS` visible
        words and the document has a script a browser runs.
    """
    return served.words < APP_SHELL_WORDS and served.scripts > 0


def _no_item_summary(blocks: Sequence[JsonLdBlock]) -> str:
    """Say that no article item was found, and in what.

    :param blocks: The page's JSON-LD blocks.
    :return: The summary. With a block that did not parse, it says the search
        covered only the parsed blocks (:data:`NOT_SEARCHED`, :data:`NONE_PARSED`).
    """
    kinds = "an Article, BlogPosting, NewsArticle, or TechArticle item"
    if not blocks:
        return (
            "The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or "
            "TechArticle item."
        )
    parsed = [block for block in blocks if block.parsed]
    unparsed = len(blocks) - len(parsed)
    types = ", ".join(dict.fromkeys(t for block in parsed for t in block.types))
    if not unparsed:
        summary = (
            "The page's JSON-LD has no Article, BlogPosting, NewsArticle, or TechArticle item."
        )
        return summary + (f" Its items declare: {types}." if types else "")
    if not parsed:
        return (
            f"{NONE_PARSED}, so Cernis could not search them for {kinds}: "
            f"{_plural(unparsed, 'block')} did not parse."
        )
    has = "has" if len(parsed) == 1 else "have"
    summary = (
        f"{NOT_SEARCHED}{len(parsed)} parsed JSON-LD "
        f"{'block' if len(parsed) == 1 else 'blocks'} {has} {kinds}"
    )
    summary += f"; its items declare: {types}." if types else "."
    pronoun = "it was" if unparsed == 1 else "they were"
    return summary + f" {_plural(unparsed, 'block')} did not parse, so {pronoun} not searched."


def jsonld_article(ctx: _Geo) -> list[Finding]:
    """``peri.jsonld.article``: each article item's properties, one finding each.

    :param ctx: The page.
    :return: Six findings per article item (the first item's targets are the
        property names; a later item's are ``item N <property>``), or one
        fact that there is none.
    """
    check_id = "peri.jsonld.article"
    actor = jsonld_actor(ctx.site)
    if not ctx.items:
        searched = (
            "a JSON-LD item whose @type is Article, BlogPosting, NewsArticle, or TechArticle "
            "(top level, in a top-level array, or in an @graph)"
        )
        summary = _no_item_summary(ctx.page.json_ld)
        return [
            ctx.observed(
                check_id, "", summary, [ctx.evidence(WHOLE_DOCUMENT, None, searched)], actor
            )
        ]
    findings: list[Finding] = []
    for number, item in enumerate(ctx.items, start=1):
        for prop in ARTICLE_PROPERTIES:
            target = prop if number == 1 else f"item {number} {prop}"
            summary, observed, defect = _property(item, prop)
            evidence = (
                ctx.evidence(item.location(prop), observed)
                if observed is not None
                else ctx.evidence(item.location(prop), None, f'the "{prop}" property')
            )
            findings.append(
                ctx.observed(check_id, target, summary, [evidence], actor, defect=defect)
            )
    return findings


def _property(item: ArticleItem, prop: str) -> tuple[str, str | None, bool]:
    """Describe one property of an article item.

    :param item: The item.
    :param prop: The property.
    :return: The summary, the value shown as evidence (``None`` if absent),
        and whether it is a defect (a date that is not ISO 8601).
    """
    if prop not in item.value:
        return f"{prop} is absent from {item.name}.", None, False
    value = item.value[prop]
    shown = _show(value)
    if _blank(value):
        return f"{prop} is present in {item.name}, but empty.", shown, False
    if prop in ("author", "publisher"):
        found = named(value, item.nodes)
        if not found.names:
            return f"{prop} is present in {item.name}, but gives no name.", shown, False
        how = ""
        if found.by_id:
            how = " (through its @id)"
        elif found.as_text:
            how = " (given as text, not as a Person or Organization)"
        return (
            f"{prop} is present in {item.name}, naming {_series(found.names)}{how}.",
            shown,
            False,
        )
    if prop == "image":
        urls = _image_urls(value)
        return f"{prop} is present in {item.name}: {', '.join(urls) or shown}.", shown, False
    if prop in DATE_PROPERTIES:
        values = _values(value)
        bad = [v for v in values if _iso_value(v) is None]
        if bad:
            written = _series([f'"{_show(v)}"' for v in bad])
            verb = "is" if len(bad) == 1 else "are"
            return (
                f"{prop} is present in {item.name}, but {written} {verb} not an ISO 8601 date or "
                f"date-time, as {SCHEMA_DATES} require.",
                shown,
                True,
            )
        written = ", ".join(_date_text(v) or _show(v) for v in values)
        return f"{prop} is present in {item.name}: {written}.", shown, False
    return f'{prop} is present in {item.name}: "{shown}".', shown, False


@dataclass(frozen=True, kw_only=True)
class _DateValue:
    """One date value from one source, in one role.

    :param label: The source, as the agreement fact names it.
    :param role: ``published``, ``modified``, or ``None`` when its role is unknown.
    :param value: The value as written.
    :param parsed: Its day, or ``None`` if it is not ISO 8601.
    :param location: Where it was.
    """

    label: str
    role: str | None
    value: str
    parsed: ParsedDate | None
    location: str


def _describe_day(parsed: ParsedDate | None) -> str:
    """Say which day a value names.

    :param parsed: The parsed value.
    :return: ``YYYY-MM-DD in UTC``, ``... as written, with no time zone``, or
        why it is not compared.
    """
    if parsed is None:
        return "not an ISO 8601 date or date-time, so it is not compared"
    if parsed.day is None:
        return "ISO 8601, but not a single day Cernis can place, so it is not compared"
    if parsed.zoned:
        return f"{parsed.day} in UTC"
    return f"{parsed.day} as written, with no time zone"


def _meta(page: ParsedPage, key: str) -> list[MetaTag]:
    """Find the ``meta`` tags with one key, in either attribute.

    :param page: The parsed page.
    :param key: The key, lowercase.
    :return: The tags with a ``content``, in order.
    """
    return [t for t in page.meta if t.key.strip().lower() == key and t.content is not None]


def _meta_location(tag: MetaTag) -> str:
    """Name where a ``meta`` tag's content was.

    :param tag: The tag.
    :return: The location.
    """
    return f'{"head" if tag.in_head else "body"} > meta[{tag.attribute}="{tag.key}"] content'


def _roles(classes: Sequence[str]) -> tuple[str, ...]:
    """Read a ``<time>`` element's roles from its classes.

    :param classes: Its class tokens, lowercased.
    :return: ``published`` and ``modified`` as the classes name them, in that
        order; empty for neither.
    """
    found = set(classes)
    roles = []
    if found & _PUBLISHED_CLASSES:
        roles.append("published")
    if found & _UPDATED_CLASSES:
        roles.append("modified")
    return tuple(roles)


def _comparable(value: _DateValue) -> bool:
    """Tell whether a value takes part in the comparison.

    :param value: The value.
    :return: Whether it has a role and names a day Cernis can place.
    """
    return value.role is not None and value.parsed is not None and value.parsed.day is not None


def dates(ctx: _Geo) -> list[Finding]:
    """``peri.dates``: every published and modified date, then whether they agree.

    :param ctx: The page.
    :return: One finding per source found, the body's ``NOT_DETERMINABLE``
        finding when there is no body, and the agreement fact.
    """
    check_id = "peri.dates"
    findings: list[Finding] = []
    values: list[_DateValue] = []
    compared_actors: list[Actor] = []
    searched: list[Evidence] = []
    json_actor = jsonld_actor(ctx.site)
    for prop, role in (("datePublished", "published"), ("dateModified", "modified")):
        found = [
            _DateValue(
                label=f"JSON-LD {prop}",
                role=role,
                value=_date_text(v) or _show(v),
                parsed=_iso_value(v),
                location=item.location(prop),
            )
            for item in ctx.items
            if prop in item.value
            for v in _values(item.value[prop])
        ]
        if found:
            described = _series([f"{d.value} ({_describe_day(d.parsed)})" for d in found])
            findings.append(
                ctx.observed(
                    check_id,
                    f"json-ld {prop}",
                    f"JSON-LD {prop} is {described}.",
                    [ctx.evidence(d.location, d.value) for d in found],
                    json_actor,
                )
            )
            values += found
            compared_actors += [json_actor] if any(_comparable(d) for d in found) else []
        else:
            searched.append(
                ctx.evidence(WHOLE_DOCUMENT, None, f"{prop} in an article-type JSON-LD item")
            )
    for key, role in (
        ("article:published_time", "published"),
        ("article:modified_time", "modified"),
    ):
        tags = _meta(ctx.page, key)
        actor = meta_actor(ctx.site, f"meta:property:{key}")
        if tags:
            found = [
                _DateValue(
                    label=key,
                    role=role,
                    value=t.content or "",
                    parsed=iso_date(t.content or ""),
                    location=_meta_location(t),
                )
                for t in tags
            ]
            described = _series([f"{d.value} ({_describe_day(d.parsed)})" for d in found])
            findings.append(
                ctx.observed(
                    check_id,
                    key,
                    f"{key} is {described}.",
                    [ctx.evidence(d.location, d.value) for d in found],
                    actor,
                )
            )
            values += found
            compared_actors += [actor] if any(_comparable(d) for d in found) else []
        else:
            searched.append(ctx.evidence(WHOLE_DOCUMENT, None, f'a <meta property="{key}">'))
    question = "Which dates the time elements in the article body give"
    if not ctx.article.found:
        findings.append(ctx.no_body(check_id, BODY_TIMES, question, body_actor(ctx.site)))
    elif ctx.article.times:
        found = []
        parts = []
        evidence = []
        for number, element in enumerate(ctx.article.times, start=1):
            roles = _roles(element.classes)
            parsed = iso_date(element.datetime)
            label = f"time element {number} in the article body"
            location = f"article body > time #{number} datetime"
            evidence.append(ctx.evidence(location, element.datetime))
            if not roles:
                parts.append(
                    f"{element.datetime} (neither a published nor an updated class, so not "
                    "compared)"
                )
                found.append(
                    _DateValue(
                        label=label,
                        role=None,
                        value=element.datetime,
                        parsed=parsed,
                        location=location,
                    )
                )
                continue
            parts.append(f"{element.datetime} ({' and '.join(roles)}; {_describe_day(parsed)})")
            found += [
                _DateValue(
                    label=label, role=r, value=element.datetime, parsed=parsed, location=location
                )
                for r in roles
            ]
        count = len(ctx.article.times)
        noun = "time element" if count == 1 else "time elements"
        findings.append(
            ctx.observed(
                check_id,
                BODY_TIMES,
                f"The article body has {count} {noun} with a datetime: {_series(parts)}.",
                evidence,
                body_actor(ctx.site),
            )
        )
        values += found
        if any(_comparable(d) for d in found):
            compared_actors.append(body_actor(ctx.site))
    else:
        searched.append(ctx.evidence("article body", None, "a <time> element with a datetime"))
    findings.append(_dates_agreement(ctx, values, compared_actors, searched))
    return findings


def _dates_agreement(
    ctx: _Geo, values: list[_DateValue], actors: list[Actor], searched: list[Evidence]
) -> Finding:
    """Build ``peri.dates``'s agreement fact.

    :param ctx: The page.
    :param values: Every date value found, one per role.
    :param actors: The actors of the sources compared.
    :param searched: Evidence of the sources searched and not found.
    :return: The fact.
    """
    check_id = "peri.dates"
    seen: set[tuple[str, str]] = set()
    evidence = []
    for v in values:
        if (v.location, v.value) not in seen:
            seen.add((v.location, v.value))
            evidence.append(ctx.evidence(v.location, v.value))
    evidence += searched
    fallback = jsonld_actor(ctx.site)
    if not values:
        summary = (
            "The page states no published or modified date in any source Cernis reads: "
            "JSON-LD datePublished and dateModified, article:published_time, "
            "article:modified_time, and time elements in the article body."
        )
        if not ctx.article.found:
            summary = summary.removesuffix(", and time elements in the article body.") + (
                "; the article body was not read."
            )
        return ctx.observed(check_id, "agreement", summary, evidence, _shared([], fallback))
    sentences: list[str] = []
    for role in ("published", "modified"):
        group = [v for v in values if v.role == role and _comparable(v)]
        if not group:
            sentences.append(f"No source states a {role} date that can be compared.")
            continue
        days: dict[date, list[str]] = {}
        for v in group:
            assert v.parsed is not None
            assert v.parsed.day is not None
            days.setdefault(v.parsed.day, []).append(v.label)
        if len(group) == 1:
            only = group[0]
            assert only.parsed is not None
            sentences.append(
                f"One source states a {role} date: {only.label} ({only.parsed.day}); there is "
                "nothing to compare it with."
            )
        elif len(days) == 1:
            day, labels = next(iter(days.items()))
            sentences.append(
                f"The {role} dates agree: {len(group)} values give {day} ({', '.join(labels)})."
            )
        else:
            spread = "; ".join(
                f"{day} from {_series(labels)}" for day, labels in sorted(days.items())
            )
            if all(v.parsed is not None and v.parsed.zoned for v in group):
                sentences.append(f"The {role} dates disagree: {spread}.")
            else:
                sentences.append(
                    f"The {role} dates name different days: {spread}. At least one has no time "
                    "zone, so they may name the same local day."
                )
    with_roles = [v for v in values if v.role is not None]
    invalid = list(dict.fromkeys(v.label for v in with_roles if v.parsed is None))
    if invalid:
        sentences.append(f"Not compared, as not ISO 8601: {', '.join(invalid)}.")
    unplaced = list(
        dict.fromkeys(v.label for v in with_roles if v.parsed is not None and v.parsed.day is None)
    )
    if unplaced:
        sentences.append(
            f"Not compared, as ISO 8601 but not a single day Cernis can place: "
            f"{', '.join(unplaced)}."
        )
    sentences.append(
        "Dates are compared as days in UTC; a value with no time zone is taken as written."
    )
    return ctx.observed(
        check_id, "agreement", " ".join(sentences), evidence, _shared(actors, fallback)
    )


@dataclass(frozen=True, kw_only=True)
class _AuthorSource:
    """One source of author names.

    :param label: The source, as the agreement fact names it.
    :param names: The names it gives, whitespace-normalized.
    :param actor: Who controls it.
    """

    label: str
    names: tuple[str, ...]
    actor: Actor


def _name_key(name: str) -> str:
    """Normalize a name for comparison.

    :param name: The name.
    :return: NFC, whitespace collapsed, case-folded.
    """
    return normalize_text(unicodedata.normalize("NFC", name)).casefold()


AUTHOR_NOTE = (
    "Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines "
    "are not read."
)
"""The rule every ``peri.author`` agreement fact ends with."""


def _text_source(values: Sequence[str], what: str) -> tuple[tuple[str, ...], str]:
    """Split text values into names and URLs, and describe them.

    :param values: The values, normalized.
    :param what: The source, as the sentence's subject (``The author meta tag``).
    :return: The names, and the summary.
    """
    names = tuple(v for v in values if v and not _is_url(v))
    urls = [v for v in values if _is_url(v)]
    parts = [f"names {_series(names)}"] if names else []
    if urls:
        noun = "a URL rather than a name" if len(urls) == 1 else "URLs rather than names"
        parts.append(f"is {_series(urls)}, {noun}, so it is not compared")
    return names, f"{what} {' and '.join(parts) or 'is empty'}."


def authors(ctx: _Geo) -> list[Finding]:
    """``peri.author``: every author name, then whether they agree.

    :param ctx: The page.
    :return: One finding per source found, then the agreement fact.
    """
    check_id = "peri.author"
    findings: list[Finding] = []
    sources: list[_AuthorSource] = []
    evidence_all: list[Evidence] = []
    searched: list[Evidence] = []

    for key, target, field, what, label in (
        ("author", "meta author", "meta:name:author", "The author meta tag", "the author meta tag"),
        (
            "article:author",
            "article:author",
            "meta:property:article:author",
            "article:author",
            "article:author",
        ),
    ):
        tags = _meta(ctx.page, key)
        if key == "author":
            tags = [t for t in tags if t.attribute == "name"]
        if not tags:
            where = (
                '<meta name="author">' if key == "author" else '<meta property="article:author">'
            )
            searched.append(ctx.evidence(WHOLE_DOCUMENT, None, where))
            continue
        actor = meta_actor(ctx.site, field)
        evidence = [ctx.evidence(_meta_location(t), t.content) for t in tags]
        names, summary = _text_source([normalize_text(t.content or "") for t in tags], what)
        findings.append(ctx.observed(check_id, target, summary, evidence, actor))
        evidence_all += evidence
        if names:
            sources.append(_AuthorSource(label=label, names=names, actor=actor))

    with_author = [(n, item) for n, item in enumerate(ctx.items, start=1) if "author" in item.value]
    if with_author:
        actor = jsonld_actor(ctx.site)
        evidence = []
        parts = []
        for number, item in with_author:
            evidence.append(ctx.evidence(item.location("author"), _show(item.value["author"])))
            names = named(item.value["author"], item.nodes).names
            label = "JSON-LD author" if number == 1 else f"JSON-LD author (item {number})"
            said = f"names {_series(names)}" if names else "gives no name"
            parts.append(f"{label} {said}")
            if names:
                sources.append(_AuthorSource(label=label, names=names, actor=actor))
        findings.append(
            ctx.observed(check_id, "json-ld author", f"{'; '.join(parts)}.", evidence, actor)
        )
        evidence_all += evidence
    else:
        searched.append(
            ctx.evidence(WHOLE_DOCUMENT, None, "author in an article-type JSON-LD item")
        )

    if ctx.links:
        actor = page_actor(ctx.site)
        parts = []
        evidence = []
        for link in ctx.links:
            if link.text and not _is_url(link.text):
                where = f" ({link.href})" if link.href else ""
                parts.append(f"an {link.tag} element naming {link.text}{where}")
            elif link.text:
                parts.append(
                    f"an {link.tag} element whose text is a URL, {link.text}, so it is not compared"
                )
            else:
                parts.append(
                    f"a {link.tag} element to {link.href or 'no URL'}, which gives no name"
                )
            evidence.append(
                ctx.evidence(f'{link.tag}[rel~="author"]', link.text or link.href or "(empty)")
            )
        count = len(ctx.links)
        noun = "rel=author link" if count == 1 else "rel=author links"
        summary = f"The page has {count} {noun}: {'; '.join(parts)}."
        findings.append(ctx.observed(check_id, "rel=author links", summary, evidence, actor))
        evidence_all += evidence
        names = tuple(link.text for link in ctx.links if link.text and not _is_url(link.text))
        if names:
            sources.append(_AuthorSource(label="rel=author links", names=names, actor=actor))
    else:
        searched.append(ctx.evidence(WHOLE_DOCUMENT, None, 'an <a> or <link> with rel="author"'))

    findings.append(_authors_agreement(ctx, sources, evidence_all + searched))
    return findings


def _authors_agreement(
    ctx: _Geo, sources: list[_AuthorSource], evidence: list[Evidence]
) -> Finding:
    """Build ``peri.author``'s agreement fact.

    :param ctx: The page.
    :param sources: The sources that give a name.
    :param evidence: Every source found and every source searched.
    :return: The fact.
    """
    check_id = "peri.author"
    fallback = jsonld_actor(ctx.site)
    actor = _shared([s.actor for s in sources], fallback)
    if not sources:
        summary = (
            f"{NO_AUTHOR}: the author meta tag, article:author, JSON-LD author, and rel=author "
            "links. Visible bylines are not read."
        )
        return ctx.observed(check_id, "agreement", summary, evidence, actor)
    if len(sources) == 1:
        only = sources[0]
        summary = (
            f"One source names the author: {only.label}, {_series(only.names)}; there is "
            f"nothing to compare it with. {AUTHOR_NOTE}"
        )
        return ctx.observed(check_id, "agreement", summary, evidence, actor)
    sets = {frozenset(_name_key(n) for n in s.names) for s in sources}
    if len(sets) == 1:
        names = sources[0].names
        summary = (
            f"The author names agree: {len(sources)} sources name {_series(names)} "
            f"({', '.join(s.label for s in sources)}). {AUTHOR_NOTE}"
        )
    else:
        parts = [
            f"{s.label} {'names' if not s.label.endswith('links') else 'name'} {_series(s.names)}"
            for s in sources
        ]
        summary = f"The sources name different authors: {'; '.join(parts)}. {AUTHOR_NOTE}"
    return ctx.observed(check_id, "agreement", summary, evidence, actor)


def content_served(ctx: _Geo) -> list[Finding]:
    """``peri.content.served``: the article body's word count as served. Never a defect.

    :param ctx: The page.
    :return: One finding.
    """
    check_id = "peri.content.served"
    actor = served_actor(ctx.site)
    if not ctx.article.found or ctx.article.text is None:
        question = "How many words of the article are in the HTML as served"
        return [ctx.no_body(check_id, "", question, actor)]
    words = _words(ctx.article.text)
    extractor = ctx.article.extractor.id
    summary = (
        f"The article body found by the {extractor} extractor has {words} words in the HTML "
        "as served, before any script runs."
    )
    evidence = [ctx.evidence(f"article body ({extractor})", f"{words} words")]
    return [ctx.observed(check_id, "", summary, evidence, actor)]


def geo_findings(
    page: ParsedPage,
    receipt: Receipt,
    *,
    tree: LexborHTMLParser,
    article: Article,
    subject_url: str,
    site: SiteType | None,
    new_id: NewId,
) -> list[Finding]:
    """Run the four GEO/AEO peritext checks over a page Cernis read whole.

    :param page: The parsed page.
    :param receipt: The receipt it was read from.
    :param tree: The parsed document, for ``rel="author"`` links and the app
        shell counts.
    :param article: The article body, as the extractor found it.
    :param subject_url: The audited URL.
    :param site: The page's site type, for actors.
    :param new_id: The run's finding id source.
    :return: The findings, in DESIGN.md order.
    """
    ctx = _Geo(
        page=page,
        receipt=receipt,
        article=article,
        served=served_page(tree),
        links=author_links(tree),
        subject_url=subject_url,
        site=site,
        new_id=new_id,
    )
    return [*jsonld_article(ctx), *dates(ctx), *authors(ctx), *content_served(ctx)]
