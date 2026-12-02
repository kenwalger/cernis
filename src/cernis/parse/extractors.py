"""Site-aware article-body extractors (DESIGN.md section 3, "Snapshot fields").

An extractor finds the article body: the part of the page the author wrote.
Each has an id and a version, recorded on every snapshot, so a change to an
extractor shows in history as a ``CHECKER`` change, not a page change.

- ``dev.article``: DEV's ``#article-body``. Version 2 (Session 8) records
  DEV's render timestamps (:data:`DEV_RENDER_TIMESTAMPS`) without hashing
  them.
- ``wordpress.entry``: ``.entry-content`` (classic themes), else
  ``.wp-block-post-content`` (block themes). Version 2 (Session 5c) leaves
  out share-button containers that plugins insert into the body (Jetpack's
  ``.sharedaddy`` and the others in :data:`WORDPRESS_SHARE_CONTAINERS`), for
  the content hash and for links alike. Known gap (Sessions 5c and 5d): five
  newer posts on kenwalger.com use a share container this list does not yet
  name, so their Facebook, X, Reddit, and LinkedIn share links are still
  read as article links. Adding it waits for its class name, and will make
  this extractor version 3.
- ``generic``: for sites with no extractor of their own (owned, hosted, and
  unrecognized). Version 1 found no body, ever. Version 2 (Session 11) applies
  the body rule for unfamiliar sites (:func:`unfamiliar_body`): exactly one
  ``<article>``, else exactly one ``<main>`` (not ``hidden``), else exactly
  one ``h-entry`` with exactly one ``e-content``; the ``nav``, ``aside``,
  ``header``, and ``footer`` elements that are direct children of the chosen
  element are left out (DESIGN.md section 3).

Which extractor a page gets is decided by :mod:`cernis.platforms`: a
declaration, then the longest prefix rule, then a known host or a platform's
host match, then a platform's page signal, then ``owned``, assumed.
:func:`resolve_site` here is the part of that order that needs no platform:
a declaration, a prefix rule, and DEV's host.

An extractor never guesses: if its rule finds more than one candidate, the
body is ambiguous and none is returned, with the reason.
"""

import re
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from typing import ClassVar
from urllib.parse import urlsplit

from selectolax.lexbor import LexborHTMLParser, LexborNode

from cernis.model import ExtractorSelection
from cernis.parse.html import Link, TimeElement, links_in, times_in, visible_text
from cernis.urls import normalize_url


class _SiteTypes(type):
    """The metaclass of :class:`SiteType`: iterating it gives the built-in types."""

    def __iter__(cls) -> Iterator["SiteType"]:
        """Iterate the built-in site types, the ones a user can declare.

        :return: The types, in declaration order.
        """
        return iter(SiteType.BUILTIN)


_SITE_TYPE_NAME = re.compile(r"[a-z][a-z0-9-]{0,39}")


class SiteType(str, metaclass=_SiteTypes):
    """A kind of site, which decides the extractor and who controls what.

    The built-in types are ``dev``, ``wordpress``, ``owned`` (a site the author
    controls entirely: every actor ``AUTHOR``), and ``hosted`` (Session 11: a
    platform that controls the page template, such as Medium; head and
    template actors ``UNKNOWN`` unless a source shows otherwise, the article
    body's ``AUTHOR``). A platform plugin may define
    its own type (:meth:`define`, ``docs/PLATFORMS.md``). Each name has exactly
    one instance, so ``site is SiteType.DEV`` works; ``SiteType("dev")``
    returns it, and an unknown name raises ``ValueError``.
    """

    DEV: ClassVar["SiteType"]
    WORDPRESS: ClassVar["SiteType"]
    OWNED: ClassVar["SiteType"]
    HOSTED: ClassVar["SiteType"]
    BUILTIN: ClassVar[tuple["SiteType", ...]]
    _known: ClassVar[dict[str, "SiteType"]] = {}

    def __new__(cls, value: str) -> "SiteType":
        """Return the site type with this name.

        :param value: The name.
        :return: The one instance for it.
        :raises ValueError: If no site type has that name.
        """
        try:
            return cls._known[value]
        except (KeyError, TypeError):
            raise ValueError(f"{value!r} is not a site type") from None

    @classmethod
    def _make(cls, value: str) -> "SiteType":
        """Create and register a site type.

        :param value: The name.
        :return: The new instance.
        """
        made = str.__new__(cls, value)
        cls._known[value] = made
        return made

    @classmethod
    def check_name(cls, value: object) -> None:
        """Check that a name could be a plugin's site type, without defining it.

        :param value: The name.
        :raises ValueError: If it is malformed, a built-in type's, or ``generic``.
        """
        if not isinstance(value, str) or not _SITE_TYPE_NAME.fullmatch(value):
            raise ValueError(f"not a site type name: {value!r}")
        if value == "generic" or value in {str(site) for site in cls.BUILTIN}:
            raise ValueError(f"{value!r} is a built-in name; a plugin must use its own")

    @classmethod
    def define(cls, value: str) -> "SiteType":
        """Define a plugin's own site type, or return it if already defined.

        :param value: A lowercase name: a letter, then letters, digits, or
            hyphens, at most 40 characters.
        :return: The site type. :meth:`check_name` raises ``ValueError`` first
            if the name is malformed, is a built-in type's, or is ``generic``.
        """
        cls.check_name(value)
        return cls._known.get(value) or cls._make(value)

    @property
    def value(self) -> str:
        """The name, as a plain string."""
        return str.__str__(self)

    def __repr__(self) -> str:
        """Represent the site type.

        :return: ``SiteType('<name>')``.
        """
        return f"SiteType({self.value!r})"

    def __copy__(self) -> "SiteType":
        """Return the same instance, since each name has one.

        :return: This site type.
        """
        return self

    def __deepcopy__(self, memo: object) -> "SiteType":
        """Return the same instance, since each name has one.

        :param memo: The copy memo, unused.
        :return: This site type.
        """
        return self


SiteType.DEV = SiteType._make("dev")
SiteType.WORDPRESS = SiteType._make("wordpress")
SiteType.OWNED = SiteType._make("owned")
SiteType.HOSTED = SiteType._make("hosted")
SiteType.BUILTIN = (SiteType.DEV, SiteType.WORDPRESS, SiteType.OWNED, SiteType.HOSTED)


@dataclass(frozen=True, kw_only=True)
class BodyMatch:
    """What an extractor found.

    :param node: The article body element, or ``None`` if none was found.
    :param problem: Why there is no body, or ``None`` if there is one.
    """

    node: LexborNode | None
    problem: str | None


@dataclass(frozen=True, kw_only=True)
class Extractor:
    """A way to find the article body on one kind of site.

    :param id: The extractor id, recorded on snapshots.
    :param version: Its version; any change to what it selects bumps it.
    :param selectors: CSS selectors tried in order; the first that matches
        anything decides.
    :param exclude: CSS selectors for containers inside the body that are
        not the author's text (share buttons); left out of the text and the
        links.
    :param rule: A function that finds the body instead of ``selectors``
        (the generic extractor's body rule), or ``None``.
    :param exclude_children: Tag names of the body's direct children that are
        left out of the text and the links (site furniture).
    :param unhashed_head_fields: Head field names that say when the platform
        rendered the page, not what the page says or how it is built: the
        snapshot records them but leaves them out of ``head_sha256``, and
        their values out of ``frame_sha256`` (normalization version 4).
    """

    id: str
    version: str
    selectors: tuple[str, ...]
    exclude: tuple[str, ...] = ()
    unhashed_head_fields: frozenset[str] = frozenset()
    rule: Callable[[LexborHTMLParser], BodyMatch] | None = None
    exclude_children: frozenset[str] = frozenset()

    @property
    def searches(self) -> bool:
        """Whether the extractor looks for a body at all (by selectors or a rule)."""
        return bool(self.selectors) or self.rule is not None


WORDPRESS_SHARE_CONTAINERS: tuple[str, ...] = (
    ".sharedaddy",
    ".sd-sharing-enabled",
    ".wp-block-jetpack-sharing-buttons",
    ".addtoany_share_save_container",
    ".addtoany_content",
    ".heateor_sss_sharing_container",
    ".shared-counts-wrap",
    ".swp_social_panel",
    ".sharethis-inline-share-buttons",
    ".wp-block-outermost-social-sharing",
)
"""Share-button containers WordPress plugins put inside the post body: Jetpack
(classic and block), AddToAny, Sassy Social Share, Shared Counts, Social
Warfare, ShareThis, and the Social Sharing block."""

DEV_RENDER_TIMESTAMPS = frozenset({"meta:name:head-cached-at", "meta:name:last-updated"})
"""DEV's render timestamps: they change whenever DEV refreshes its cached
rendering of a page, with nothing about the page changing (claim C-2c,
Session 8). The rule names these two fields only, and only on DEV."""

DEV_ARTICLE = Extractor(
    id="dev.article",
    version="2",
    selectors=("#article-body",),
    unhashed_head_fields=DEV_RENDER_TIMESTAMPS,
)
WORDPRESS_ENTRY = Extractor(
    id="wordpress.entry",
    version="2",
    selectors=(".entry-content", ".wp-block-post-content"),
    exclude=WORDPRESS_SHARE_CONTAINERS,
)
SITE_FURNITURE = frozenset({"nav", "aside", "header", "footer"})
"""Direct children of an unfamiliar site's body left out as site furniture:
navigation (``nav``: "a section with navigation links"), asides (``aside``:
"tangentially related" content, such as a sidebar), and the body's own header
and footer (``header``: "introductory or navigational aids", such as a byline
or a menu; ``footer``: author information, tags, related links), per the HTML
Living Standard, read 2026-12-01. Their text and links are not the article's."""


def _count(tree: LexborHTMLParser, selector: str, *, hidden: bool = True) -> list[LexborNode]:
    """Find the elements a selector matches.

    :param tree: The parsed document.
    :param selector: A CSS selector.
    :param hidden: Whether elements with the ``hidden`` attribute count.
    :return: The elements.
    """
    nodes = tree.css(selector)
    return nodes if hidden else [node for node in nodes if "hidden" not in node.attributes]


def unfamiliar_body(tree: LexborHTMLParser) -> BodyMatch:
    """Find the article body on a site Cernis has no extractor for (Session 11).

    The rule, from the HTML Living Standard and microformats h-entry (both
    read 2026-12-01; DESIGN.md section 3): exactly one ``<article>``, "a
    complete, or self-contained, composition"; else exactly one ``<main>``
    without ``hidden``, "the dominant contents of the document"; else exactly
    one ``h-entry`` with exactly one ``e-content``, "the full content of the
    entry". Each step needs exactly one candidate; more than one is never
    guessed between.

    :param tree: The parsed document.
    :return: The body, or the reason there is none.
    """
    articles = _count(tree, "article")
    if len(articles) == 1:
        return BodyMatch(node=articles[0], problem=None)
    mains = _count(tree, "main", hidden=False)
    if len(mains) == 1:
        return BodyMatch(node=mains[0], problem=None)
    entries = _count(tree, ".h-entry")
    contents = entries[0].css(".e-content") if len(entries) == 1 else []
    if len(contents) == 1:
        return BodyMatch(node=contents[0], problem=None)
    if not articles and not mains and not entries:
        return BodyMatch(
            node=None, problem="generic: no <article>, <main>, or h-entry with an e-content"
        )
    found = [
        f"{len(articles)} <article> elements",
        f"{len(mains)} <main> elements",
        f"{len(entries)} h-entry elements"
        + (f" (with {len(contents)} e-content elements)" if len(entries) == 1 else ""),
    ]
    return BodyMatch(
        node=None,
        problem="generic: no single candidate for the article body: " + ", ".join(found),
    )


GENERIC = Extractor(
    id="generic",
    version="2",
    selectors=(),
    rule=unfamiliar_body,
    exclude_children=SITE_FURNITURE,
)

EXTRACTORS: tuple[Extractor, ...] = (DEV_ARTICLE, WORDPRESS_ENTRY, GENERIC)
"""Every built-in extractor."""


def extractor_for(site: SiteType | None) -> Extractor:
    """Return the built-in extractor for a site type.

    :param site: The site type.
    :return: ``dev.article`` for DEV, ``wordpress.entry`` for WordPress, else
        ``generic`` (owned, hosted, a plugin's type, or none).
    """
    if site is SiteType.DEV:
        return DEV_ARTICLE
    if site is SiteType.WORDPRESS:
        return WORDPRESS_ENTRY
    return GENERIC


_SITE_BY_HOST = {"dev.to": SiteType.DEV, "www.dev.to": SiteType.DEV}


@dataclass(frozen=True, kw_only=True)
class SitePrefix:
    """A rule that every URL under a prefix is on one kind of site.

    :param prefix: An absolute http(s) URL naming a site or a part of one,
        such as ``https://www.kenwalger.com/blog/``.
    :param site: The site type of every URL under it.
    """

    prefix: str
    site: SiteType


def under_prefix(url: str, prefix: str) -> bool:
    """Tell whether a normalized URL is at or under a normalized prefix.

    Matching is by whole path segments, so ``/blog`` covers ``/blog`` and
    ``/blog/a`` but not ``/blogger``.

    :param url: The URL, normalized.
    :param prefix: The prefix, normalized.
    :return: Whether the URL is under the prefix.
    """
    if url == prefix:
        return True
    head = prefix if prefix.endswith("/") else prefix + "/"
    return url.startswith(head) or url.startswith(prefix + "?")


def longest_prefix(url: str, prefixes: Sequence[SitePrefix]) -> str | None:
    """Find the longest prefix rule a URL is under.

    :param url: The URL.
    :param prefixes: The prefix rules.
    :return: That rule's prefix, normalized, or ``None`` if none covers the URL.
    """
    target = normalize_url(url)
    best: str | None = None
    for rule in prefixes:
        prefix = normalize_url(rule.prefix)
        if under_prefix(target, prefix) and (best is None or len(prefix) > len(best)):
            best = prefix
    return best


def prefix_site(url: str, prefixes: Sequence[SitePrefix]) -> SiteType | None:
    """Find the site type the longest matching prefix gives a URL.

    Both sides are compared after URL normalization
    (:func:`cernis.urls.normalize_url`), so scheme and host case, default
    ports, and a trailing slash do not matter, while ``http`` and ``https``,
    or ``www`` and no ``www``, do.

    :param url: The URL.
    :param prefixes: The prefix rules.
    :return: The site type of the longest prefix the URL is under, or ``None``.
    """
    target = normalize_url(url)
    best: tuple[int, SiteType] | None = None
    for rule in prefixes:
        prefix = normalize_url(rule.prefix)
        if under_prefix(target, prefix) and (best is None or len(prefix) > best[0]):
            best = (len(prefix), rule.site)
    return best[1] if best else None


def resolve_site(
    url: str, declared: SiteType | None = None, prefixes: Sequence[SitePrefix] = ()
) -> tuple[SiteType, ExtractorSelection]:
    """Decide a page's site type without any platform: the first steps of the order.

    The order is: a declaration (``--site-type``, or the URL's own entry in
    the pair map), then the longest matching prefix rule, then a known host
    (``dev.to``), then ``owned``, assumed. :mod:`cernis.platforms` puts the
    platforms' host and page matches before the assumption.

    :param url: The page's URL.
    :param declared: The declared site type, if any.
    :param prefixes: Prefix rules from the pair map.
    :return: The site type and the rule.
    """
    if declared is not None:
        return declared, ExtractorSelection.DECLARED
    by_prefix = prefix_site(url, prefixes)
    if by_prefix is not None:
        return by_prefix, ExtractorSelection.PREFIX
    try:
        host = urlsplit(url).hostname or ""
    except ValueError:
        host = ""
    if host in _SITE_BY_HOST:
        return _SITE_BY_HOST[host], ExtractorSelection.HOST
    return SiteType.OWNED, ExtractorSelection.ASSUMED


def select_extractor(
    url: str, site: SiteType | None = None, prefixes: Sequence[SitePrefix] = ()
) -> tuple[Extractor, ExtractorSelection]:
    """Choose the extractor for a page, and say how it was chosen.

    :param url: The page's URL (the receipt's ``final_url``).
    :param site: The site type the author declared, if any; it wins over
        prefixes and the host.
    :param prefixes: Prefix rules from the pair map.
    :return: The extractor, and whether it came from the declaration, a
        prefix rule, the host, or none of them.
    """
    found, selection = resolve_site(url, site, prefixes)
    return extractor_for(found), selection


def effective_site(
    url: str, declared: SiteType | None = None, prefixes: Sequence[SitePrefix] = ()
) -> SiteType:
    """Return a page's site type by :func:`resolve_site`'s rules.

    :param url: The page's URL.
    :param declared: The declared site type, if any.
    :param prefixes: Prefix rules from the pair map.
    :return: The site type.
    """
    return resolve_site(url, declared, prefixes)[0]


def choose_extractor(url: str, site: SiteType | None = None) -> Extractor:
    """Choose the extractor for a page.

    :param url: The page's URL (the receipt's ``final_url``).
    :param site: The site type the author declared, if any; it wins over the
        host.
    :return: The extractor.
    """
    return select_extractor(url, site)[0]


def excluded(node: LexborNode, extractor: Extractor, *, children: bool = True) -> frozenset[int]:
    """Find the containers inside a body that an extractor leaves out.

    :param node: The article body.
    :param extractor: The extractor.
    :param children: Whether to include its direct children named in
        ``exclude_children`` (site furniture). ``<time>`` elements are read
        without that exclusion, since a post's own header carries its date
        (the Session 11 audit, finding V3 f10).
    :return: The ``mem_id`` of each excluded element: those its ``exclude``
        selectors match, and, with ``children``, its direct children named in
        ``exclude_children``. ``LexborNode.iter`` yields direct children only.
    """
    inside = {found.mem_id for selector in extractor.exclude for found in node.css(selector)}
    if children:
        inside |= {
            child.mem_id
            for child in node.iter(include_text=False)
            if child.tag in extractor.exclude_children
        }
    return frozenset(inside)


def find_body(tree: LexborHTMLParser, extractor: Extractor) -> BodyMatch:
    """Find the article body with an extractor.

    :param tree: The parsed document.
    :param extractor: The extractor.
    :return: The body element, or the reason there is none.
    """
    if extractor.rule is not None:
        return extractor.rule(tree)
    for selector in extractor.selectors:
        nodes = tree.css(selector)
        if len(nodes) == 1:
            return BodyMatch(node=nodes[0], problem=None)
        if len(nodes) > 1:
            return BodyMatch(
                node=None,
                problem=(
                    f"{extractor.id}: {len(nodes)} elements match {selector!r}, "
                    "so the article body is ambiguous"
                ),
            )
    if not extractor.selectors:
        return BodyMatch(node=None, problem=None)
    tried = ", ".join(repr(selector) for selector in extractor.selectors)
    return BodyMatch(node=None, problem=f"{extractor.id}: no element matches {tried}")


@dataclass(frozen=True, kw_only=True)
class Article:
    """The article body, as an extractor found it.

    :param extractor: The extractor used.
    :param found: Whether a body was found.
    :param text: The body's visible text, normalized, or ``None`` if not found.
    :param links: The ``<a href>`` links in the body, in order; empty if not
        found.
    :param problem: Why no body was found, or ``None``.
    :param times: The ``<time datetime>`` elements in the body, in order
        (Session 9, for ``peri.dates``); empty if not found.
    """

    extractor: Extractor
    found: bool
    text: str | None
    links: tuple[Link, ...]
    problem: str | None
    times: tuple[TimeElement, ...] = ()


def read_article(
    tree: LexborHTMLParser,
    url: str,
    site: SiteType | None = None,
    prefixes: Sequence[SitePrefix] = (),
) -> Article:
    """Find and read a page's article body.

    :param tree: The parsed document.
    :param url: The page's URL, for choosing the extractor.
    :param site: The site type the author declared, if any.
    :param prefixes: Prefix rules from the pair map.
    :return: The article body, or the reason there is none.
    """
    return read_with(tree, select_extractor(url, site, prefixes)[0])


def read_with(tree: LexborHTMLParser, extractor: Extractor) -> Article:
    """Find and read a page's article body with a given extractor.

    :param tree: The parsed document.
    :param extractor: The extractor.
    :return: The article body, or the reason there is none.
    """
    match = find_body(tree, extractor)
    if match.node is None:
        return Article(extractor=extractor, found=False, text=None, links=(), problem=match.problem)
    skip = excluded(match.node, extractor)
    return Article(
        extractor=extractor,
        found=True,
        text=visible_text(match.node, skip),
        links=links_in(match.node, skip),
        problem=None,
        times=times_in(match.node, excluded(match.node, extractor, children=False)),
    )
