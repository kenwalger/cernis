"""Tests for platform plugins (cernis.platforms) and the site selection order (Session 11).

Every page here is a synthetic, hand-written snippet; every host is either a
platform's documented host pattern or an example host.
"""

import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fetch_support import Site, make_fetcher, respond
from selectolax.lexbor import LexborHTMLParser

from cernis.audit import Target, audit
from cernis.checks.peritext import actor_for
from cernis.model import Actor, ExtractorSelection
from cernis.parse import SitePrefix, SiteType
from cernis.parse.extractors import GENERIC, WORDPRESS_ENTRY
from cernis.platforms import (
    PageSignals,
    Platform,
    PlatformMatch,
    Platforms,
    Signal,
    load_platforms,
    page_signals,
)

HTML = {"content-type": "text/html; charset=utf-8"}


def signals(url: str, head: str = "", body: str = "") -> PageSignals:
    """Parse a synthetic page into the signals a platform sees.

    :param url: The page's URL.
    :param head: Markup for ``<head>``.
    :param body: Markup for ``<body>``.
    :return: The signals.
    """
    tree = LexborHTMLParser(f"<!doctype html><html><head>{head}</head><body>{body}</body></html>")
    return page_signals(url, tree)


def builtins() -> Platforms:
    """Load the built-in platforms only.

    :return: The platforms.
    """
    return load_platforms(entry_points=())


@pytest.mark.parametrize(
    ("url", "platform", "site"),
    [
        ("https://someone.github.io/post/", "github-pages", "owned"),
        ("https://group.gitlab.io/notes/a/", "gitlab-pages", "owned"),
        ("https://my-project.netlify.app/blog/a", "netlify", "owned"),
        ("https://my-project.vercel.app/posts/a", "vercel", "owned"),
        ("https://my-project.pages.dev/a/", "cloudflare-pages", "owned"),
        ("https://medium.com/@someone/a-post-123", "medium", "hosted"),
        ("https://someone.medium.com/a-post-123", "medium", "hosted"),
        ("https://someone.hashnode.dev/a-post", "hashnode", "hosted"),
        ("https://someone.substack.com/p/a-post", "substack", "hosted"),
        ("https://someone.ghost.io/a-post/", "ghost", "hosted"),
        ("https://someone.wordpress.com/2026/11/30/a-post/", "wordpress-com", "hosted"),
        ("https://someone.blogspot.com/2026/11/a-post.html", "blogger", "hosted"),
    ],
)
def test_each_host_platform_matches_its_hosts(url: str, platform: str, site: str) -> None:
    """A documented host pattern is detected before any fetch."""
    found = builtins().resolve(url)

    assert found.platform is not None
    assert (found.platform.id, found.site.value) == (platform, site)
    assert found.selection is ExtractorSelection.DETECTED
    assert found.signal is Signal.HOST


@pytest.mark.parametrize(
    "url",
    [
        "https://github.io/a/",
        "https://notgithub.io/a/",
        "https://github.io.example.com/a/",
        "https://example.netlify.app.example.com/a/",
        "https://vercel.app/a/",
        "https://mediumm.com/a/",
        "https://hashnode.dev/a/",
        "https://substack.com/a/",
        "https://blog.example.com/a/",
    ],
)
def test_a_lookalike_or_bare_platform_host_is_not_detected(url: str) -> None:
    """Only a user's subdomain of the documented host matches; medium.com itself is Medium's."""
    found = builtins().resolve(url)

    assert found.platform is None
    assert (found.site, found.selection) == (SiteType.OWNED, ExtractorSelection.ASSUMED)


def test_self_hosted_wordpress_is_detected_by_its_generator() -> None:
    """WordPress writes ``<meta name="generator" content="WordPress X.Y">``."""
    page = signals("https://blog.example.com/a/", '<meta name="generator" content="WordPress 6.9">')

    found = builtins().resolve("https://blog.example.com/a/", page=page)

    assert found.platform is not None
    assert (found.platform.id, found.site) == ("wordpress", SiteType.WORDPRESS)
    assert found.extractor is WORDPRESS_ENTRY
    assert found.signal is Signal.PAGE
    assert "WordPress 6.9" in found.platform.evidence


def test_self_hosted_wordpress_is_detected_by_its_own_wp_content_paths() -> None:
    """With the generator removed, asset paths under /wp-content/ on the page's own host count."""
    page = signals(
        "https://blog.example.com/a/",
        '<link rel="stylesheet" href="/wp-content/themes/t/style.css">',
    )

    found = builtins().resolve("https://blog.example.com/a/", page=page)

    assert found.platform is not None
    assert found.platform.id == "wordpress"
    assert "/wp-content/" in found.platform.evidence


def test_wp_content_on_another_host_is_not_self_hosted_wordpress() -> None:
    """WordPress.com serves theme files from its own hosts; a CDN path alone proves nothing."""
    page = signals(
        "https://blog.example.com/a/",
        '<link rel="stylesheet" href="https://cdn.example.net/wp-content/themes/t/style.css">',
    )

    found = builtins().resolve("https://blog.example.com/a/", page=page)

    assert found.platform is None
    assert found.selection is ExtractorSelection.ASSUMED


def test_wordpress_com_is_hosted_not_self_hosted() -> None:
    """The generator "WordPress.com" names the hosted service, even with /wp-content/ paths."""
    page = signals(
        "https://www.example.com/a/",
        '<meta name="generator" content="WordPress.com">'
        '<link rel="stylesheet" href="/wp-content/themes/t/style.css">',
    )

    found = builtins().resolve("https://www.example.com/a/", page=page)

    assert found.platform is not None
    assert (found.platform.id, found.site) == ("wordpress-com", SiteType.HOSTED)
    assert found.extractor is GENERIC
    assert found.platform.others == ()


@pytest.mark.parametrize(
    ("generator", "platform"),
    [("Ghost 5.115", "ghost"), ("blogger", "blogger")],
)
def test_hosted_platforms_are_detected_by_their_generator(generator: str, platform: str) -> None:
    """Ghost's and Blogger's generators on a custom domain mean hosted, control unknown."""
    page = signals("https://www.example.com/a/", f'<meta name="generator" content="{generator}">')

    found = builtins().resolve("https://www.example.com/a/", page=page)

    assert found.platform is not None
    assert (found.platform.id, found.site) == (platform, SiteType.HOSTED)


def test_a_ghost_generator_says_it_may_be_self_hosted() -> None:
    """Self-hosted Ghost and Ghost(Pro) write the same generator; the evidence says so."""
    page = signals("https://www.example.com/a/", '<meta name="generator" content="Ghost 5.115">')

    found = builtins().resolve("https://www.example.com/a/", page=page)

    assert found.platform is not None
    assert "self-hosted or Ghost(Pro)" in found.platform.evidence


def test_a_declaration_and_a_prefix_win_over_detection() -> None:
    """Declared, then prefix, then a host, then a page signal, then assumed."""
    page = signals(
        "https://someone.github.io/a/", '<meta name="generator" content="WordPress 6.9">'
    )
    rule = SitePrefix(prefix="https://someone.github.io/", site=SiteType.WORDPRESS)

    declared = builtins().resolve("https://someone.github.io/a/", declared=SiteType.DEV, page=page)
    by_prefix = builtins().resolve("https://someone.github.io/a/", prefixes=(rule,), page=page)
    by_host = builtins().resolve("https://someone.github.io/a/", page=page)

    assert (declared.site, declared.selection) == (SiteType.DEV, ExtractorSelection.DECLARED)
    assert (by_prefix.site, by_prefix.selection) == (SiteType.WORDPRESS, ExtractorSelection.PREFIX)
    assert by_host.platform is not None
    assert by_host.platform.id == "github-pages"
    assert by_host.platform.others == ()


def test_dev_is_still_a_known_host() -> None:
    """dev.to keeps its host rule and its extractor."""
    found = builtins().resolve("https://dev.to/someone/a-post-1a2b")

    assert (found.site, found.selection, found.platform) == (
        SiteType.DEV,
        ExtractorSelection.HOST,
        None,
    )


def test_nothing_recognized_is_owned_assumed() -> None:
    """Option A: owned, assumed, with the generic extractor."""
    found = builtins().resolve(
        "https://www.example.com/a/", page=signals("https://www.example.com/a/")
    )

    assert (found.site, found.selection, found.extractor) == (
        SiteType.OWNED,
        ExtractorSelection.ASSUMED,
        GENERIC,
    )


# Third-party plugins


@dataclass
class FakeEntryPoint:
    """An entry point whose ``load`` returns an object or raises.

    :param name: The entry point's name.
    :param target: What ``load`` returns, or the exception it raises.
    """

    name: str
    target: object

    def load(self) -> object:
        """Load the entry point.

        :return: The target.
        :raises self.target: The target, when it is an exception.
        """
        if isinstance(self.target, BaseException):
            raise self.target
        return self.target


@dataclass
class HostPlatform:
    """A minimal third-party platform matching one host.

    :param id: Its id.
    :param host: The host it matches.
    :param version: Its version.
    """

    id: str
    host: str
    version: str = "1"

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Match the one host.

        :param url: The page's URL.
        :param page: The page, after the fetch, or ``None``.
        :return: The match, or ``None``.
        """
        if f"://{self.host}/" not in url:
            return None
        return PlatformMatch(site=SiteType.HOSTED, signal=Signal.HOST, evidence=f"host {self.host}")


@dataclass
class Exploding:
    """A platform whose match always raises.

    :param id: Its id.
    :param version: Its version.
    """

    id: str = "exploding"
    version: str = "1"

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Raise.

        :param url: The page's URL.
        :param page: The page, or ``None``.
        :return: Never; it raises.
        :raises ZeroDivisionError: Always.
        """
        raise ZeroDivisionError


def test_plugins_come_after_builtins_sorted_by_id() -> None:
    """The order is deterministic: built-ins, then plugins by id."""
    platforms = load_platforms(
        entry_points=[
            FakeEntryPoint("z", HostPlatform("zeta", "z.example.com")),
            FakeEntryPoint("a", HostPlatform("alpha", "a.example.com")),
        ]
    )

    ids = [p.id for p in platforms.loaded]

    assert ids[-2:] == ["alpha", "zeta"]
    assert ids.index("github-pages") < ids.index("alpha")


def test_a_plugin_class_is_instantiated() -> None:
    """An entry point may name a class with no arguments, or an instance."""

    class Shop:
        """A platform class.

        :param id: Its id.
        :param version: Its version.
        """

        id = "shop"
        version = "2"

        def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
            """Match one host.

            :param url: The page's URL.
            :param page: The page, or ``None``.
            :return: The match, or ``None``.
            """
            if "shop.example.com" not in url:
                return None
            return PlatformMatch(site=SiteType.HOSTED, signal=Signal.HOST, evidence="host")

    platforms = load_platforms(entry_points=[FakeEntryPoint("shop", Shop)])

    found = platforms.resolve("https://shop.example.com/a/")

    assert found.platform is not None
    assert (found.platform.id, found.platform.version) == ("shop", "2")


def test_a_plugin_that_fails_to_load_is_skipped_and_recorded() -> None:
    """Loading errors never crash; the skip is a fact with the id and the error type."""
    platforms = load_platforms(
        entry_points=[
            FakeEntryPoint("broken", ImportError("no module")),
            FakeEntryPoint("fine", HostPlatform("fine", "fine.example.com")),
        ]
    )

    assert "fine" in [p.id for p in platforms.loaded]
    assert [(s.platform_id, s.stage, s.error_type) for s in platforms.skips()] == [
        ("broken", "load", "ImportError")
    ]


def test_a_plugin_that_is_not_a_platform_is_skipped() -> None:
    """An object without id, version, and match is a load error, recorded."""
    platforms = load_platforms(entry_points=[FakeEntryPoint("odd", object())])

    assert [(s.platform_id, s.stage, s.error_type) for s in platforms.skips()] == [
        ("odd", "load", "TypeError")
    ]


def test_a_plugin_that_raises_while_matching_is_skipped_and_recorded() -> None:
    """The page resolves as if it had not matched; the skip is counted, never silent."""
    platforms = load_platforms(entry_points=[FakeEntryPoint("x", Exploding())])

    first = platforms.resolve("https://www.example.com/a/")
    platforms.resolve("https://www.example.com/b/")

    assert first.selection is ExtractorSelection.ASSUMED
    assert [(s.platform_id, s.stage, s.error_type, s.count) for s in platforms.skips()] == [
        ("exploding", "match", "ZeroDivisionError", 2)
    ]


def test_two_matching_platforms_use_the_first_and_record_the_other() -> None:
    """The later match is evidence, not a choice."""
    platforms = load_platforms(
        entry_points=[
            FakeEntryPoint("b", HostPlatform("beta", "both.example.com")),
            FakeEntryPoint("a", HostPlatform("alpha", "both.example.com")),
        ]
    )

    found = platforms.resolve("https://both.example.com/a/")

    assert found.platform is not None
    assert found.platform.id == "alpha"
    assert found.platform.others == ("beta 1: host both.example.com",)


def test_a_plugin_site_type_with_head_field_controls_sets_actors() -> None:
    """A plugin may define its own site type and say who controls its head fields."""

    @dataclass
    class Forum:
        """A platform with its own site type.

        :param id: Its id.
        :param version: Its version.
        :param site_type: The site type it defines.
        :param head_fields: Its controls, shaped like a head_fields.toml section.
        """

        id: str = "forum-test"
        version: str = "1"
        site_type: str = "forum-test"
        head_fields: dict[str, object] | None = None

        def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
            """Match one host.

            :param url: The page's URL.
            :param page: The page, or ``None``.
            :return: The match, or ``None``.
            """
            if "forum.example.com" not in url:
                return None
            return PlatformMatch(site=SiteType(self.site_type), signal=Signal.HOST, evidence="host")

    controls: dict[str, object] = {
        "default": "UNKNOWN",
        "source": "A synthetic forum.",
        "field": [{"name": "title", "control": "AUTHOR", "source": "The poster writes it."}],
    }
    platforms = load_platforms(entry_points=[FakeEntryPoint("forum", Forum(head_fields=controls))])

    found = platforms.resolve("https://forum.example.com/t/1")

    assert found.site.value == "forum-test"
    assert actor_for(found.site, "peri.title") is Actor.AUTHOR
    assert actor_for(found.site, "peri.meta.description") is Actor.UNKNOWN
    assert actor_for(found.site, "peri.canonical.present") is Actor.UNKNOWN


def test_a_plugin_may_not_redefine_a_builtin_site_type() -> None:
    """Claiming "owned" for a plugin type is a load error."""

    @dataclass
    class Thief:
        """A platform claiming a built-in type.

        :param id: Its id.
        :param version: Its version.
        :param site_type: The type it claims.
        """

        id: str = "thief"
        version: str = "1"
        site_type: str = "owned"

        def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
            """Never match.

            :param url: The page's URL.
            :param page: The page, or ``None``.
            :return: ``None``.
            """
            return None

    platforms = load_platforms(entry_points=[FakeEntryPoint("thief", Thief())])

    assert [(s.platform_id, s.stage, s.error_type) for s in platforms.skips()] == [
        ("thief", "load", "ValueError")
    ]


def test_platform_is_a_protocol_the_builtins_satisfy() -> None:
    """Every built-in is a Platform, registered the way a plugin is."""
    assert all(isinstance(p, Platform) for p in builtins().loaded)


# Through a run


def clock() -> Callable[[], datetime]:
    """Return a clock that moves a second each read.

    :return: The clock.
    """
    moments = iter(
        datetime(2026, 12, 1, 12, 0, tzinfo=UTC) + timedelta(seconds=n) for n in range(999)
    )
    return lambda: next(moments)


def test_a_run_records_platform_skips_and_the_matched_platform(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An entry point that raises is a fact in the run; the snapshot names the platform."""
    url = "https://someone.github.io/a/"
    site = Site()
    site.add(
        url,
        respond(
            200,
            b"<!doctype html><html><head><title>A</title></head>"
            b"<body><article><p>Hi.</p></article></body></html>",
            HTML,
        ),
    )
    monkeypatch.setattr(
        "cernis.platforms.registry.entry_points",
        lambda group: [FakeEntryPoint("broken", RuntimeError("boom"))],
    )

    result = audit([Target(url=url)], make_fetcher(site, tmp_path, min_interval=0), now=clock())

    assert [(s.platform_id, s.stage, s.error_type) for s in result.platform_skips] == [
        ("broken", "load", "RuntimeError")
    ]
    (snapshot,) = result.snapshots
    assert snapshot.extractor_selection is ExtractorSelection.DETECTED
    assert snapshot.site_type == "owned"
    assert snapshot.platform is not None
    assert (snapshot.platform.id, snapshot.platform.version) == ("github-pages", "1")
    assert snapshot.content_sha256 is not None


@dataclass
class Odd:
    """A platform whose match returns something that is not a PlatformMatch.

    :param id: Its id.
    :param version: Its version.
    """

    id: str = "odd-answer"
    version: str = "1"

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Answer with the wrong type.

        :param url: The page's URL.
        :param page: The page, or ``None``.
        :return: Not a PlatformMatch, against its own signature.
        """
        answer: object = "hosted"
        return answer  # type: ignore[return-value]


def test_a_match_that_is_not_a_platform_match_is_a_skip() -> None:
    """A malformed answer counts as a TypeError skip, and the page is resolved without it."""
    platforms = load_platforms(entry_points=[FakeEntryPoint("odd", Odd())])

    found = platforms.resolve("https://www.example.com/a/")

    assert found.selection is ExtractorSelection.ASSUMED
    assert [(s.platform_id, s.stage, s.error_type) for s in platforms.skips()] == [
        ("odd-answer", "match", "TypeError")
    ]


def test_head_fields_without_a_site_type_is_a_load_error() -> None:
    """Controls belong to a type the plugin defines; without one they cannot apply."""

    @dataclass
    class Loose:
        """A platform giving controls but no site type.

        :param id: Its id.
        :param version: Its version.
        :param head_fields: Its controls.
        """

        id: str = "loose"
        version: str = "1"
        head_fields: object = None

        def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
            """Never match.

            :param url: The page's URL.
            :param page: The page, or ``None``.
            :return: ``None``.
            """
            return None

    loose = Loose(head_fields={"default": "AUTHOR", "source": "x"})
    platforms = load_platforms(entry_points=[FakeEntryPoint("loose", loose)])

    assert [(s.platform_id, s.error_type) for s in platforms.skips()] == [("loose", "TypeError")]


def _doc_block(language: str) -> str:
    """Return the first code block of a language in docs/PLATFORMS.md.

    :param language: The fence's language, such as ``python``.
    :return: The block's text.
    """
    text = (Path(__file__).parent.parent / "docs" / "PLATFORMS.md").read_text(encoding="utf-8")
    start = text.index(f"```{language}\n") + len(f"```{language}\n")
    return text[start : text.index("```", start)]


def test_the_documented_example_plugin_loads_and_works() -> None:
    """docs/PLATFORMS.md's example is complete: its entry point and its class, run as written."""
    project = tomllib.loads(_doc_block("toml"))
    (name, target), *_ = project["project"]["entry-points"]["cernis.platforms"].items()
    assert target == "cernis_exampleblog:ExampleBlog"
    namespace: dict[str, object] = {}
    exec(compile(_doc_block("python"), "cernis_exampleblog.py", "exec"), namespace)
    platforms = load_platforms(entry_points=[FakeEntryPoint(name, namespace["ExampleBlog"])])

    by_host = platforms.resolve("https://someone.exampleblog.net/p/1")
    by_page = platforms.resolve(
        "https://www.example.com/p/1",
        page=signals(
            "https://www.example.com/p/1", '<meta name="generator" content="ExampleBlog 3">'
        ),
    )

    assert platforms.skips() == ()
    for found in (by_host, by_page):
        assert found.platform is not None
        assert (found.platform.id, found.site.value, found.extractor.id) == (
            "exampleblog",
            "exampleblog",
            "exampleblog.post",
        )
    assert actor_for(by_host.site, "peri.title") is Actor.AUTHOR
    assert actor_for(by_host.site, "peri.meta.description") is Actor.UNKNOWN
