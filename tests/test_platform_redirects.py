"""Tests for the itch.io platform and for a host match carried through a redirect (Session 11).

Every page is a synthetic, hand-written snippet; every host is a platform's
documented host pattern or an example host.
"""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fetch_support import Site, make_fetcher, redirect, respond
from selectolax.lexbor import LexborHTMLParser

from cernis.audit import Target, audit
from cernis.history.fields import classifier_version
from cernis.model import Actor, ExtractorSelection
from cernis.parse import SiteType
from cernis.platforms import PageSignals, Platforms, Signal, load_platforms, page_signals

HTML = {"content-type": "text/html; charset=utf-8"}
CARRIED = "matched by host on the requested URL, then redirected to the final host"


def builtins() -> Platforms:
    """Load the built-in platforms only.

    :return: The platforms.
    """
    return load_platforms(entry_points=())


def signals(url: str, head: str = "") -> PageSignals:
    """Parse a synthetic page.

    :param url: The URL it answered at.
    :param head: Markup for ``<head>``.
    :return: The signals.
    """
    return page_signals(url, LexborHTMLParser(f"<html><head>{head}</head><body></body></html>"))


# itch.io


def test_an_itch_io_page_is_hosted() -> None:
    """A creator's page on itch.io is on itch.io's templates: hosted, by host."""
    found = builtins().resolve("https://someone.itch.io/a-game")

    assert found.platform is not None
    assert (found.platform.id, found.platform.version, found.site) == (
        "itch-io",
        "1",
        SiteType.HOSTED,
    )
    assert found.signal is Signal.HOST


@pytest.mark.parametrize(
    "url", ["https://itch.io/games", "https://notitch.io/a", "https://itch.io.example.com/a"]
)
def test_itch_io_itself_and_lookalikes_are_not_detected(url: str) -> None:
    """Only a creator's subdomain matches."""
    assert builtins().resolve(url).selection is ExtractorSelection.ASSUMED


# A host match carried through a redirect


def _after(requested: str, final: str, head: str = "") -> object:
    """Resolve before the fetch on the requested URL, then after it on the final page.

    :param requested: The URL requested.
    :param final: The URL the page answered at.
    :param head: The final page's ``<head>`` markup.
    :return: The resolution after the fetch.
    """
    platforms = builtins()
    before = platforms.resolve(requested)
    return platforms.resolve(final, page=signals(final, head), before=before)


@pytest.mark.parametrize(
    ("requested", "platform", "site"),
    [
        ("https://my-project.vercel.app/post", "vercel", SiteType.OWNED),
        ("https://someone.substack.com/p/post", "substack", SiteType.HOSTED),
    ],
    ids=["owned-static-host", "hosted-platform"],
)
def test_a_host_match_is_carried_to_the_final_page(
    requested: str, platform: str, site: SiteType
) -> None:
    """Owned: the author set up the redirect. Hosted: the custom-domain case."""
    found = _after(requested, "https://www.example.com/post")

    assert found.platform is not None  # type: ignore[attr-defined]
    assert (found.platform.id, found.site) == (platform, site)  # type: ignore[attr-defined]
    assert found.selection is ExtractorSelection.DETECTED  # type: ignore[attr-defined]
    assert found.platform.evidence.startswith(CARRIED)  # type: ignore[attr-defined]
    assert found.platform.signal == "host"  # type: ignore[attr-defined]


def test_a_page_signal_on_the_final_page_wins_over_the_carried_match() -> None:
    """What the final page says about itself comes first."""
    found = _after(
        "https://someone.substack.com/p/post",
        "https://www.example.com/post",
        '<meta name="generator" content="WordPress 6.9">',
    )

    assert found.platform is not None  # type: ignore[attr-defined]
    assert found.platform.id == "wordpress"  # type: ignore[attr-defined]


def test_a_host_match_on_the_final_url_wins_over_the_carried_match() -> None:
    """A redirect to another platform's host is that platform's page."""
    found = _after("https://my-project.vercel.app/post", "https://someone.github.io/post")

    assert found.platform is not None  # type: ignore[attr-defined]
    assert found.platform.id == "github-pages"  # type: ignore[attr-defined]
    assert not found.platform.evidence.startswith(CARRIED)  # type: ignore[attr-defined]


def test_no_host_match_on_the_requested_url_means_nothing_to_carry() -> None:
    """An unrecognized redirect stays assumed."""
    found = _after("https://www.example.org/post", "https://www.example.com/post")

    assert found.selection is ExtractorSelection.ASSUMED  # type: ignore[attr-defined]


def clock() -> Callable[[], datetime]:
    """Return a clock that moves a second each read.

    :return: The clock.
    """
    moments = iter(
        datetime(2026, 12, 2, 12, 0, tzinfo=UTC) + timedelta(seconds=n) for n in range(999)
    )
    return lambda: next(moments)


def test_a_redirected_hosted_page_is_hosted_through_a_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Through a real redirect: the snapshot names the carried platform; head findings UNKNOWN."""
    monkeypatch.setattr("cernis.platforms.registry.entry_points", lambda group: [])
    site = Site()
    site.add("https://someone.substack.com/p/post", redirect("https://www.example.com/p/post"))
    site.add(
        "https://www.example.com/p/post",
        respond(
            200,
            b"<html lang='en'><head><title>A post</title></head>"
            b"<body><article><p>Words.</p></article></body></html>",
            HTML,
        ),
    )

    result = audit(
        [Target(url="https://someone.substack.com/p/post")],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )

    (snapshot,) = result.snapshots
    assert snapshot.platform is not None
    assert (snapshot.platform.id, snapshot.site_type) == ("substack", "hosted")
    assert snapshot.platform.evidence.startswith(CARRIED)
    title = [f for f in result.findings if f.check_id == "peri.title"]
    assert {f.actor for f in title} == {Actor.UNKNOWN}


def test_the_classifier_version_names_the_platform_rules() -> None:
    """A change to the built-in platforms or the selection rules is a CHECKER change."""
    assert classifier_version().endswith("+p2")
