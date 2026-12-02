"""The platform plugin interface (Session 11, ``docs/PLATFORMS.md``).

A platform says whether a page belongs to it, from the URL and, after the
fetch, from the parsed page; and if so, which site type and which extractor
to use. Built-in platforms (:mod:`cernis.platforms.builtin`) use the same
interface as third-party plugins, which are found through the
``cernis.platforms`` entry-point group (:mod:`cernis.platforms.registry`).
"""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol, runtime_checkable
from urllib.parse import urljoin, urlsplit

from selectolax.lexbor import LexborHTMLParser

from cernis.parse.extractors import Extractor, SiteType


class Signal(StrEnum):
    """What a platform matched on."""

    HOST = "host"
    """The URL alone, so the match works before the fetch."""
    PAGE = "page"
    """Something in the fetched page, such as a ``generator`` meta tag."""


@dataclass(frozen=True, kw_only=True)
class PageSignals:
    """What a platform sees of a fetched page.

    :param url: The URL the page answered at.
    :param host: That URL's host, lowercase.
    :param generators: The ``content`` of every ``<meta name="generator">``,
        stripped, in document order.
    :param resources: The absolute URL of every ``<link href>``,
        ``<script src>``, and ``<img src>``, resolved against the page, in
        document order.
    :param tree: The parsed document (selectolax's Lexbor parser), for a
        plugin that needs more. Read it; never change it.
    """

    url: str
    host: str
    generators: tuple[str, ...]
    resources: tuple[str, ...]
    tree: LexborHTMLParser


@dataclass(frozen=True, kw_only=True)
class PlatformMatch:
    """A platform's claim on a page.

    :param site: The site type to use: a built-in one, or one the plugin
        defines (:meth:`cernis.parse.SiteType.define`, through its
        ``site_type`` attribute).
    :param signal: What matched: the host, or the page.
    :param evidence: What was seen, in a phrase, such as
        ``generator meta: Ghost 5.115``; it is recorded with the snapshot.
    :param extractor: The extractor to use, or ``None`` for the site type's
        built-in one (``wordpress.entry`` for WordPress, ``dev.article`` for
        DEV, else ``generic``).
    """

    site: SiteType
    signal: Signal
    evidence: str
    extractor: Extractor | None = None


@runtime_checkable
class Platform(Protocol):
    """A platform: an id, a version, and a ``match``.

    Optional attributes, read with ``getattr`` when the platform loads:

    - ``site_type`` (``str``): a site type the plugin defines; it is
      registered before any page is matched.
    - ``head_fields`` (``dict``): who controls each head field on that site
      type, shaped like one ``[site.<type>]`` section of
      ``src/cernis/data/head_fields.toml`` (``default``, ``source``, and a
      list of ``field`` tables). Without it, every field is ``UNKNOWN``.
    """

    @property
    def id(self) -> str:
        """A short, stable, lowercase name, such as ``ghost``."""
        ...

    @property
    def version(self) -> str:
        """The platform's version; bump it whenever ``match`` changes."""
        ...

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Say whether a page belongs to this platform.

        :param url: The page's URL (before the fetch, the URL requested;
            after it, the URL it answered at).
        :param page: The fetched page, or ``None`` before the fetch, when
            only a host match can work.
        :return: The match, or ``None``.
        """
        ...


_RESOURCE_ATTRIBUTE = {"link": "href", "script": "src", "img": "src"}


def page_signals(url: str, tree: LexborHTMLParser) -> PageSignals:
    """Collect the signals a platform sees from a parsed page.

    :param url: The URL the page answered at.
    :param tree: The parsed document.
    :return: The signals.
    """
    generators = tuple(
        (node.attributes.get("content") or "").strip()
        for node in tree.css("meta[name]")
        if (node.attributes.get("name") or "").strip().lower() == "generator"
    )
    resources: list[str] = []
    # One traversal, so the order is the document's (the Session 11 audit).
    for node in tree.css("link[href], script[src], img[src]"):
        value = (node.attributes.get(_RESOURCE_ATTRIBUTE[node.tag or ""]) or "").strip()
        if value:
            try:
                resources.append(urljoin(url, value))
            except ValueError:
                continue
    try:
        host = (urlsplit(url).hostname or "").lower()
    except ValueError:
        host = ""
    return PageSignals(
        url=url, host=host, generators=generators, resources=tuple(resources), tree=tree
    )
