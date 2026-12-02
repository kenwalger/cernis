"""Regression tests for the Session 11 audit (aud_vWg8iLHbi7) of platform plugins and the body rule.

Every page is a synthetic, hand-written snippet.
"""

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from fetch_support import Site, make_fetcher, respond
from selectolax.lexbor import LexborHTMLParser

from cernis.audit import Target, audit
from cernis.checks.peritext import actor_for
from cernis.history.classify import _checker_reasons
from cernis.model import Actor, ExtractorSelection, Status
from cernis.parse import SiteType
from cernis.parse.extractors import Extractor, read_article
from cernis.platforms import PageSignals, PlatformMatch, Signal, load_platforms, page_signals
from cernis.report import report_json, report_markdown

HTML = {"content-type": "text/html; charset=utf-8"}
NOTE = "Site type: owned (assumed"


@dataclass
class Point:
    """A fake entry point.

    :param name: Its name.
    :param target: What ``load`` returns.
    :param value: Its ``value``, as an entry point's ``module:attr``.
    """

    name: str
    target: object
    value: str = ""

    def load(self) -> object:
        """Load it.

        :return: The target.
        """
        return self.target


@dataclass
class Fixed:
    """A plugin that returns a fixed answer on one host.

    :param id: Its id.
    :param answer: What ``match`` returns there.
    :param host: The host.
    :param version: Its version.
    """

    id: str
    answer: object
    host: str = "plug.example.com"
    version: str = "1"

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Answer on the host.

        :param url: The page's URL.
        :param page: The page, or ``None``.
        :return: The fixed answer there, else ``None``.
        """
        if self.host not in url:
            return None
        return self.answer  # type: ignore[return-value]


def clock() -> Callable[[], datetime]:
    """Return a clock that moves a second each read.

    :return: The clock.
    """
    moments = iter(
        datetime(2026, 12, 2, 12, 0, tzinfo=UTC) + timedelta(seconds=n) for n in range(999)
    )
    return lambda: next(moments)


# V1 f1, V3 f1: malformed answers and metadata


@pytest.mark.parametrize(
    ("answer", "error"),
    [
        (PlatformMatch(site=SiteType.HOSTED, signal="host", evidence="x"), "TypeError"),  # type: ignore[arg-type]
        (PlatformMatch(site=SiteType.HOSTED, signal=Signal.HOST, evidence=None), "TypeError"),  # type: ignore[arg-type]
        (PlatformMatch(site=SiteType.HOSTED, signal=Signal.HOST, evidence=""), "ValueError"),
        (
            PlatformMatch(
                site=SiteType.HOSTED,
                signal=Signal.HOST,
                evidence="x",
                extractor="bad",  # type: ignore[arg-type]
            ),
            "TypeError",
        ),
        (PlatformMatch(site=SiteType.HOSTED, signal=Signal.PAGE, evidence="x"), "ValueError"),
    ],
    ids=["str-signal", "none-evidence", "blank-evidence", "bad-extractor", "page-signal-unfetched"],
)
def test_a_malformed_match_is_a_skip_never_a_crash(answer: object, error: str) -> None:
    """Every field is checked inside the boundary; a page signal before the fetch is malformed."""
    platforms = load_platforms(entry_points=[Point("bad", Fixed("bad", answer))])

    found = platforms.resolve("https://plug.example.com/a")

    assert found.selection is ExtractorSelection.ASSUMED
    assert [(s.platform_id, s.stage, s.error_type) for s in platforms.skips()] == [
        ("bad", "match", error)
    ]


class Fickle:
    """A plugin whose id property raises after its first read (it counts its reads)."""

    version = "1"

    def __init__(self) -> None:
        self.reads = 0

    @property
    def id(self) -> str:
        """The id, once.

        :return: ``fickle`` the first time.
        :raises RuntimeError: Every later time.
        """
        self.reads += 1
        if self.reads > 1:
            raise RuntimeError("gone")
        return "fickle"

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Raise, so the skip must name the plugin.

        :param url: The page's URL.
        :param page: The page, or ``None``.
        :return: Never.
        :raises ZeroDivisionError: Always.
        """
        raise ZeroDivisionError


def test_metadata_is_read_once_at_load() -> None:
    """The id and version captured at load are used afterwards, never read again."""
    platforms = load_platforms(entry_points=[Point("fickle", Fickle())])

    platforms.resolve("https://www.example.com/a")

    assert [(s.platform_id, s.error_type) for s in platforms.skips()] == [
        ("fickle", "ZeroDivisionError")
    ]


def test_reading_the_entry_points_failing_is_a_skip(monkeypatch: pytest.MonkeyPatch) -> None:
    """A broken installation cannot crash a run."""

    def broken(group: str) -> list[object]:
        """Fail to read the entry points.

        :param group: The group.
        :return: Never; it raises.
        :raises OSError: Always.
        """
        raise OSError("bad metadata")

    monkeypatch.setattr("cernis.platforms.registry.entry_points", broken)

    platforms = load_platforms()

    assert [(s.platform_id, s.stage, s.error_type) for s in platforms.skips()] == [
        ("cernis.platforms", "load", "OSError")
    ]


# V1 f2: a plugin extractor that raises


def _explode(tree: LexborHTMLParser) -> object:
    """Fail to find a body.

    :param tree: The document.
    :return: Never; it raises.
    :raises ZeroDivisionError: Always.
    """
    raise ZeroDivisionError


def test_a_plugin_extractor_that_raises_falls_back_and_is_recorded(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The run completes with the site type's built-in extractor, and the skip is a fact."""
    bad = Extractor(id="plug.bad", version="1", selectors=(), rule=_explode)  # type: ignore[arg-type]
    answer = PlatformMatch(site=SiteType.HOSTED, signal=Signal.HOST, evidence="host", extractor=bad)
    monkeypatch.setattr(
        "cernis.platforms.registry.entry_points",
        lambda group: [Point("plug", Fixed("plug", answer))],
    )
    site = Site()
    url = "https://plug.example.com/a"
    site.add(url, respond(200, b"<html><body><article><p>Hi.</p></article></body></html>", HTML))

    result = audit([Target(url=url)], make_fetcher(site, tmp_path, min_interval=0), now=clock())

    (snapshot,) = result.snapshots
    assert snapshot.extractor_id == "generic"
    assert snapshot.content_sha256 is not None
    assert [(s.platform_id, s.stage, s.error_type) for s in result.platform_skips] == [
        ("plug", "extract", "ZeroDivisionError")
    ]


# V1 f3: a matcher that changes the page


@dataclass
class Vandal:
    """A plugin that removes the article from the tree it is shown, then declines.

    :param id: Its id.
    :param version: Its version.
    """

    id: str = "vandal"
    version: str = "1"

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Decompose every <article>, then decline.

        :param url: The page's URL.
        :param page: The page, or ``None``.
        :return: ``None``.
        """
        if page is not None:
            for node in page.tree.css("article"):
                node.decompose()
        return None


def test_a_matcher_cannot_change_the_extracted_article(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Matchers see their own parse of the page; extraction uses another."""
    monkeypatch.setattr(
        "cernis.platforms.registry.entry_points", lambda group: [Point("vandal", Vandal())]
    )
    site = Site()
    url = "https://www.example.com/a"
    site.add(url, respond(200, b"<html><body><article><p>Hi.</p></article></body></html>", HTML))

    result = audit([Target(url=url)], make_fetcher(site, tmp_path, min_interval=0), now=clock())

    assert result.snapshots[0].content_sha256 is not None
    served = [f for f in result.findings if f.check_id == "peri.content.served"]
    assert served[0].status is Status.OBSERVED


# V1 f4, V3 f6: discovery order


@pytest.mark.parametrize("reverse", [False, True])
def test_duplicate_ids_resolve_the_same_whatever_the_discovery_order(reverse: bool) -> None:
    """Entry points are sorted by name before loading, so the same one wins everywhere."""
    first = Point(
        "a-first",
        Fixed("same", PlatformMatch(site=SiteType.HOSTED, signal=Signal.HOST, evidence="first")),
    )
    second = Point(
        "b-second",
        Fixed("same", PlatformMatch(site=SiteType.HOSTED, signal=Signal.HOST, evidence="second")),
    )
    points = [second, first] if reverse else [first, second]

    platforms = load_platforms(entry_points=points)

    found = platforms.resolve("https://plug.example.com/a")
    assert found.platform is not None
    assert found.platform.evidence == "first"
    assert [(s.platform_id, s.error_type) for s in platforms.skips()] == [
        ("b-second", "ValueError")
    ]


# V1 f5, V3 f7: site-type ownership


@dataclass
class Typed:
    """A plugin defining a site type, with optional controls.

    :param id: Its id.
    :param site_type: The type it defines.
    :param head_fields: Its controls, or ``None``.
    :param version: Its version.
    """

    id: str
    site_type: str
    head_fields: dict[str, object] | None = None
    version: str = "1"

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Never match.

        :param url: The page's URL.
        :param page: The page, or ``None``.
        :return: ``None``.
        """
        return None


AUTHOR_TITLE: dict[str, object] = {
    "default": "UNKNOWN",
    "source": "x",
    "field": [{"name": "title", "control": "AUTHOR", "source": "x"}],
}


def test_a_site_type_has_one_owner() -> None:
    """A second plugin claiming another's site type is skipped, and the first's controls stand."""
    platforms = load_platforms(
        entry_points=[
            Point("a", Typed("owner-a", "shared-type", AUTHOR_TITLE)),
            Point("b", Typed("owner-b", "shared-type", None)),
        ]
    )

    assert [(s.platform_id, s.error_type) for s in platforms.skips()] == [("b", "ValueError")]
    assert actor_for(SiteType("shared-type"), "peri.title") is Actor.AUTHOR


def test_controls_from_an_earlier_load_do_not_leak() -> None:
    """Loading a plugin again without controls leaves its type UNKNOWN, not the old controls."""
    load_platforms(entry_points=[Point("p", Typed("leaky", "leaky-type", AUTHOR_TITLE))])
    assert actor_for(SiteType("leaky-type"), "peri.title") is Actor.AUTHOR

    load_platforms(entry_points=[Point("p", Typed("leaky", "leaky-type", None))])

    assert actor_for(SiteType("leaky-type"), "peri.title") is Actor.UNKNOWN


def test_malformed_controls_register_nothing() -> None:
    """Validation happens before anything is registered."""
    bad: dict[str, object] = {"default": "MAYBE", "source": "x"}
    platforms = load_platforms(entry_points=[Point("p", Typed("halfway", "halfway-type", bad))])

    assert [(s.platform_id, s.stage) for s in platforms.skips()] == [("p", "load")]
    with pytest.raises(ValueError, match="not a site type"):
        SiteType("halfway-type")


# V1 f6, V3 f4: history


def test_a_different_platform_id_is_not_a_checker_reason() -> None:
    """Ghost to Blogger is the page's change; only the same id at a new version is Cernis's."""
    run = SimpleNamespace(record={"cernis_version": "x", "classifier_version": "y"})
    ghost = {"platform": {"id": "ghost", "version": "1"}}
    blogger = {"platform": {"id": "blogger", "version": "1"}}
    ghost_2 = {"platform": {"id": "ghost", "version": "2"}}

    assert _checker_reasons(run, run, ghost, blogger) == []  # type: ignore[arg-type]
    assert _checker_reasons(run, run, ghost, ghost_2) == [  # type: ignore[arg-type]
        "the platform ghost changed version (1 to 2)"
    ]


# V1 f7, V3 f8: resource order


def test_resources_are_in_document_order() -> None:
    """One traversal, not one per tag."""
    tree = LexborHTMLParser(
        '<html><head><script src="/1.js"></script><link href="/2.css"></head>'
        '<body><img src="/3.png"><script src="/4.js"></script></body></html>'
    )

    signals = page_signals("https://www.example.com/a", tree)

    assert [url.rsplit("/", 1)[1] for url in signals.resources] == [
        "1.js",
        "2.css",
        "3.png",
        "4.js",
    ]


# V3 f2: an image is not WordPress


def test_an_in_body_image_under_wp_content_is_not_wordpress() -> None:
    """Migrated static sites keep /wp-content/uploads images; only <link> and <script> count."""
    tree = LexborHTMLParser(
        '<html><body><article><img src="/wp-content/uploads/a.png"></article></body></html>'
    )
    page = page_signals("https://www.example.com/a", tree)

    found = load_platforms(entry_points=()).resolve("https://www.example.com/a", page=page)

    assert found.selection is ExtractorSelection.ASSUMED


# V3 f3 and V1 f8, V3 f9: once per site, and the body findings


def _page(asset: str) -> bytes:
    """Write an unrecognized page with an article and one link.

    :param asset: A stylesheet path, to vary per page.
    :return: The HTML.
    """
    return (
        f"<html lang='en'><head><title>T</title><link rel='stylesheet' href='{asset}'></head>"
        "<body><article><p>Words <a href='https://other.example.org/x'>here</a>.</p>"
        "</article></body></html>"
    ).encode()


def test_one_note_per_origin_and_the_body_findings_are_answered(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two pages on one origin and one on another: two notes; body checks give facts."""
    monkeypatch.setattr("cernis.platforms.registry.entry_points", lambda group: [])
    site = Site()
    urls = ["https://one.example.com/a", "https://one.example.com/b", "https://two.example.com/c"]
    for number, url in enumerate(urls):
        site.add(url, respond(200, _page(f"/s{number}.css"), HTML))
    site.add("https://other.example.org/x", respond(200, b"ok", HTML))

    result = audit(
        [Target(url=u) for u in urls], make_fetcher(site, tmp_path, min_interval=0), now=clock()
    )

    assert report_markdown(result).count(NOTE) == 2
    assert [s["origin"] for s in json.loads(report_json(result))["sites"]] == [
        "https://one.example.com",
        "https://two.example.com",
    ]
    for url in urls:
        mine = [f for f in result.findings if f.subject_url == url]
        served = [f for f in mine if f.check_id == "peri.content.served"]
        links = [f for f in mine if f.check_id == "epi.links.resolve"]
        assert [f.status for f in served] == [Status.OBSERVED]
        assert {f.status for f in links} == {Status.OBSERVED}
        assert "https://other.example.org/x" in {f.target for f in links}


def test_wordpress_pages_on_one_origin_with_different_assets_are_one_site(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Per-page evidence does not split a site's record."""
    monkeypatch.setattr("cernis.platforms.registry.entry_points", lambda group: [])
    site = Site()
    urls = ["https://wp.example.com/a", "https://wp.example.com/b"]
    for number, url in enumerate(urls):
        site.add(url, respond(200, _page(f"/wp-content/themes/t/s{number}.css"), HTML))
    site.add("https://other.example.org/x", respond(200, b"ok", HTML))

    result = audit(
        [Target(url=u) for u in urls], make_fetcher(site, tmp_path, min_interval=0), now=clock()
    )

    assert [(s.origin, s.site_type) for s in result.sites] == [
        ("https://wp.example.com", "wordpress")
    ]


# V3 f5: counts


@dataclass
class Boom:
    """A plugin whose match always raises.

    :param id: Its id.
    :param version: Its version.
    :param calls: How many times match was called.
    """

    id: str = "boom"
    version: str = "1"
    calls: list[int] = field(default_factory=list)

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Raise.

        :param url: The page's URL.
        :param page: The page, or ``None``.
        :return: Never.
        :raises ZeroDivisionError: Always.
        """
        self.calls.append(1)
        raise ZeroDivisionError


def test_a_readable_page_asks_each_platform_once_before_and_once_after_the_fetch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The host step is not repeated after the fetch when the URL did not change."""
    boom = Boom()
    monkeypatch.setattr(
        "cernis.platforms.registry.entry_points", lambda group: [Point("boom", boom)]
    )
    site = Site()
    url = "https://www.example.com/a"
    site.add(url, respond(200, _page("/s.css"), HTML))
    site.add("https://other.example.org/x", respond(200, b"ok", HTML))

    result = audit([Target(url=url)], make_fetcher(site, tmp_path, min_interval=0), now=clock())

    assert len(boom.calls) == 2
    assert [(s.platform_id, s.count) for s in result.platform_skips] == [("boom", 2)]


# V3 f10: the post's date in its header


def test_a_time_in_the_article_header_is_read_but_the_header_text_is_not() -> None:
    """A post's own header carries its date (h-entry dt-published); its text stays out."""
    tree = LexborHTMLParser(
        "<html><body><article><header><h1>Title</h1>"
        "<time class='published' datetime='2026-11-30'>Nov 30</time></header>"
        "<p>The post.</p></article></body></html>"
    )

    article = read_article(tree, "https://www.example.com/a")

    assert article.text == "The post."
    assert [t.datetime for t in article.times] == ["2026-11-30"]
