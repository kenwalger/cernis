"""Tests for one ``epi.links.resolve`` finding per link target (Session 14b).

A page that links to one URL twice, in forms the finding key's normalization
treats as one URL, produced two findings with one key, and the run refused
them (``RunError``). Every page is synthetic.
"""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fetch_support import Site, make_fetcher, respond

from cernis.audit import Target, audit
from cernis.checks.registry import check
from cernis.model import Finding, Run
from cernis.parse import SiteType

ORIGIN = "https://blog.example.com"
PAGE = f"{ORIGIN}/a-post/"
TARGET = f"{ORIGIN}/linked-post/"
HTML = {"content-type": "text/html; charset=utf-8"}

FORMS: dict[str, tuple[str, ...]] = {
    "identical href twice": (TARGET, TARGET),
    "fragment": (TARGET, TARGET + "#part"),
    "trailing slash": (TARGET, TARGET.rstrip("/")),
    "host case": (TARGET, TARGET.replace("blog.example.com", "Blog.Example.COM")),
    "relative against absolute": (TARGET, "/linked-post/"),
    "percent-encoded unreserved character": (f"{ORIGIN}/a~b/", f"{ORIGIN}/a%7Eb/"),
}
"""Two hrefs on one page that name one link target, by what differs between them."""


def clock() -> Callable[[], datetime]:
    """Return a clock that moves a second each read.

    :return: The clock.
    """
    moments = iter(
        datetime(2026, 12, 2, 12, 0, tzinfo=UTC) + timedelta(seconds=n) for n in range(999)
    )
    return lambda: next(moments)


def audit_links(tmp_path: Path, hrefs: tuple[str, ...]) -> Run:
    """Audit an owned article whose body links to each href, in order; every link answers 200.

    :param tmp_path: The cache directory.
    :param hrefs: The hrefs, as written.
    :return: The run.
    """
    links = "".join(f'<p><a href="{href}">link</a></p>' for href in hrefs)
    body = (
        "<!doctype html><html lang='en'><head><title>A post</title></head>"
        f"<body><article><p>Text.</p>{links}</article></body></html>"
    ).encode()
    site = Site()
    site.add(PAGE, respond(200, body, HTML))
    for url in {TARGET, TARGET.rstrip("/"), f"{ORIGIN}/a~b/", f"{ORIGIN}/a%7Eb/"}:
        site.add(url, respond(200, b"<title>x</title>", HTML))
    site.add(TARGET.replace("https:", "http:"), respond(200, b"<title>x</title>", HTML))
    fetcher = make_fetcher(site, tmp_path, min_interval=0)
    return audit([Target(url=PAGE, site=SiteType.OWNED)], fetcher, now=clock())


def link_findings(run: Run) -> list[Finding]:
    """Return the run's findings about single links.

    :param run: The run.
    :return: The ``epi.links.resolve`` findings whose target is a link.
    """
    return [
        f for f in run.findings if f.check_id == "epi.links.resolve" and f.target.startswith("http")
    ]


def occurrences(finding: Finding) -> list[str]:
    """Return the hrefs a link finding records, in page order.

    :param finding: The finding.
    :return: Each occurrence's href, as written.
    """
    return [
        item.observed or ""
        for item in finding.evidence
        if item.location.startswith("article body link ")
    ]


@pytest.mark.parametrize("hrefs", list(FORMS.values()), ids=list(FORMS))
def test_one_link_target_is_one_finding_with_every_occurrence(
    tmp_path: Path, hrefs: tuple[str, ...]
) -> None:
    """Two hrefs that name one target: one finding, each href in its evidence, in page order."""
    run = audit_links(tmp_path, hrefs)

    (finding,) = link_findings(run)
    assert occurrences(finding) == list(hrefs)
    assert [item.location for item in finding.evidence[-2:]] == [
        "article body link 1 of 2",
        "article body link 2 of 2",
    ]


def test_three_occurrences_are_one_finding(tmp_path: Path) -> None:
    """A link written three ways is one finding with three occurrences."""
    hrefs = (TARGET, TARGET.rstrip("/"), "/linked-post/#notes")

    (finding,) = link_findings(audit_links(tmp_path, hrefs))

    assert occurrences(finding) == list(hrefs)


def test_http_and_https_stay_two_targets(tmp_path: Path) -> None:
    """The scheme is kept by the key's normalization, so http and https are two links."""
    hrefs = (TARGET, TARGET.replace("https:", "http:"))

    found = link_findings(audit_links(tmp_path, hrefs))

    assert sorted(occurrences(f)[0] for f in found) == sorted(hrefs)
    assert len({f.key for f in found}) == 2


def test_a_page_with_every_colliding_form_makes_a_run(tmp_path: Path) -> None:
    """Each colliding form on one page: the run is built, one finding per link target."""
    hrefs = (
        TARGET,
        TARGET.rstrip("/"),
        TARGET + "#part",
        "/linked-post/",
        f"{ORIGIN}/a~b/",
        f"{ORIGIN}/a%7Eb/",
    )

    found = link_findings(audit_links(tmp_path, hrefs))

    assert len(found) == 2
    assert len({f.key for f in found}) == 2
    assert sum(len(occurrences(f)) for f in found) == len(hrefs)


def test_the_check_version_moved() -> None:
    """Session 14b changed what the check reports, so its version moved from 4 to 5."""
    assert check("epi.links.resolve").version == "5"
