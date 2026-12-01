"""``epi.llms_txt`` (Session 9): whether a site has an llms.txt, through a whole audit.

The scripted web answers ``404`` for any URL a test does not route, so a
site's robots.txt is unavailable (everything allowed) unless routed.
"""

from datetime import UTC, datetime
from pathlib import Path

import pytest
from fetch_support import Site, make_fetcher, respond
from parse_support import FIXTURES, fixture

from cernis.audit import Target, audit
from cernis.checks.llms_txt import first_line, is_h1
from cernis.model import Actor, Finding, ReasonCode, Run, Status
from cernis.parse import SitePrefix, SiteType

HTML = {"content-type": "text/html; charset=utf-8"}
TEXT = {"content-type": "text/plain; charset=utf-8"}
PREFIX = "https://blog.example.com/blog/"
POST = "https://blog.example.com/blog/2026/10/notes-on-synthetic-dates/"
OTHER_POST = "https://blog.example.com/blog/2026/10/a-second-post/"
OUTSIDE = "https://blog.example.com/about/"
PREFIX_LLMS = "https://blog.example.com/blog/llms.txt"
ORIGIN_LLMS = "https://blog.example.com/llms.txt"
DEV_POST = "https://dev.to/example-author/notes-on-synthetic-dates-5e6f"
DEV_LLMS = "https://dev.to/llms.txt"
PROPOSAL = "llms.txt is a proposal (llmstxt.org), not a standard."


def text_fixture(name: str) -> bytes:
    """Read a text fixture's bytes.

    :param name: The file name.
    :return: The bytes.
    """
    return (FIXTURES / name).read_bytes()


def audited(site: Site, targets: list[Target], tmp_path: Path, **config: int) -> Run:
    """Audit targets on a scripted web, with kenwalger-style prefix rules.

    :param site: The scripted web.
    :param targets: The pages.
    :param tmp_path: The cache directory.
    :param **config: Fetcher settings to override.
    :return: The run.
    """
    fetcher = make_fetcher(site, tmp_path, min_interval=0, **config)  # type: ignore[arg-type]
    return audit(
        targets,
        fetcher,
        now=lambda: datetime(2026, 12, 1, 12, 0, tzinfo=UTC),
        prefixes=[SitePrefix(prefix=PREFIX, site=SiteType.WORDPRESS)],
    )


def llms(run: Run) -> list[Finding]:
    """Return the run's ``epi.llms_txt`` findings.

    :param run: The run.
    :return: The findings, in order.
    """
    return [f for f in run.findings if f.check_id == "epi.llms_txt"]


def wordpress_site() -> Site:
    """Build a web with one WordPress post under the prefix.

    :return: The scripted web.
    """
    site = Site()
    site.add(POST, respond(200, fixture("geo-wordpress"), HTML))
    return site


def test_the_prefix_root_and_the_origin_root_are_both_read(tmp_path: Path) -> None:
    """A shaped file at the origin, none under the prefix: two facts, AUTHOR, never defects."""
    site = wordpress_site()
    site.add(ORIGIN_LLMS, respond(200, text_fixture("llms-shaped.txt"), TEXT))
    found = llms(audited(site, [Target(url=POST)], tmp_path))
    # The origin's file is outside the /blog/ prefix, so who controls it is not
    # known (the Session 9 audit): UNKNOWN.
    assert [(f.target, f.status, f.defect, f.actor, f.subject_url) for f in found] == [
        (PREFIX_LLMS, Status.OBSERVED, False, Actor.AUTHOR, POST),
        (ORIGIN_LLMS, Status.OBSERVED, False, Actor.UNKNOWN, POST),
    ]
    size = len(text_fixture("llms-shaped.txt"))
    assert found[0].summary == (
        f"{PREFIX_LLMS} answered 404: there is no llms.txt there. {PROPOSAL}"
    )
    assert found[1].summary == (
        f"{ORIGIN_LLMS} answered 200 with Content-Type text/plain; charset=utf-8 and "
        f"{size} bytes, and its first line is an H1 heading (# Example Blog), the one "
        f"section the proposal requires. {PROPOSAL}"
    )


def test_a_file_without_the_shape_is_a_fact(tmp_path: Path) -> None:
    """A first line that is not an H1 is reported, not a defect."""
    site = wordpress_site()
    site.add(PREFIX_LLMS, respond(200, text_fixture("llms-unshaped.txt"), TEXT))
    found = llms(audited(site, [Target(url=POST)], tmp_path))
    first = found[0]
    assert (first.target, first.defect) == (PREFIX_LLMS, False)
    assert "its first line is not an H1 heading: Example Blog." in first.summary
    assert first.summary.endswith(PROPOSAL)


def test_each_file_is_fetched_once_per_run(tmp_path: Path) -> None:
    """Two posts on one site: one request per llms.txt URL, one finding per URL."""
    site = wordpress_site()
    site.add(OTHER_POST, respond(200, fixture("geo-no-structured-data"), HTML))
    run = audited(site, [Target(url=POST), Target(url=OTHER_POST)], tmp_path)
    assert site.urls().count(PREFIX_LLMS) == 1
    assert site.urls().count(ORIGIN_LLMS) == 1
    assert [f.target for f in llms(run)] == [PREFIX_LLMS, ORIGIN_LLMS]
    assert {f.subject_url for f in llms(run)} == {POST}


def test_dev_is_the_platforms(tmp_path: Path) -> None:
    """On DEV the file is the platform's; a 410 is also no file."""
    site = Site()
    site.add(DEV_POST, respond(200, fixture("geo-dev"), HTML))
    site.add(DEV_LLMS, respond(410))
    found = llms(audited(site, [Target(url=DEV_POST)], tmp_path))
    assert [(f.target, f.status, f.actor) for f in found] == [
        (DEV_LLMS, Status.OBSERVED, Actor.PLATFORM)
    ]
    assert found[0].summary.startswith(f"{DEV_LLMS} answered 410: there is no llms.txt there.")


def test_a_server_error_or_rate_limit_is_not_determinable(tmp_path: Path) -> None:
    """503 is FETCH_FAILED and 429 RATE_LIMITED, with the question asked."""
    site = wordpress_site()
    site.add(PREFIX_LLMS, respond(503))
    site.add(ORIGIN_LLMS, respond(429))
    found = llms(audited(site, [Target(url=POST)], tmp_path, max_attempts=1))
    assert [(f.status, f.reason_code) for f in found] == [
        (Status.NOT_DETERMINABLE, ReasonCode.FETCH_FAILED),
        (Status.NOT_DETERMINABLE, ReasonCode.RATE_LIMITED),
    ]
    assert found[0].question == f"Whether the site has an llms.txt at {PREFIX_LLMS}"
    assert [f.actor for f in found] == [Actor.AUTHOR, Actor.UNKNOWN]
    assert all(f.summary.endswith(PROPOSAL) for f in found)


def test_robots_txt_is_respected(tmp_path: Path) -> None:
    """A robots.txt that disallows the file means Cernis does not fetch it."""
    site = wordpress_site()
    site.add(
        "https://blog.example.com/robots.txt",
        respond(200, b"User-agent: *\nDisallow: /llms.txt\n", TEXT),
    )
    found = llms(audited(site, [Target(url=POST)], tmp_path))
    assert ORIGIN_LLMS not in site.urls()
    assert found[1].reason_code is ReasonCode.DISALLOWED_BY_ROBOTS


def test_an_unread_page_still_gets_its_sites_file(tmp_path: Path) -> None:
    """llms.txt is about the site, so a page that failed does not stop it."""
    site = Site()
    site.add(POST, respond(500))
    found = llms(audited(site, [Target(url=POST)], tmp_path, max_attempts=1))
    assert [f.target for f in found] == [PREFIX_LLMS, ORIGIN_LLMS]
    assert all(f.status is Status.OBSERVED for f in found)


def test_a_redirect_is_named(tmp_path: Path) -> None:
    """A file that redirects names where it landed."""
    site = wordpress_site()
    site.add(ORIGIN_LLMS, respond(301, headers={"location": "https://blog.example.com/"}))
    site.add("https://blog.example.com/", respond(200, b"<html><body>Home</body></html>", HTML))
    found = llms(audited(site, [Target(url=POST)], tmp_path))
    assert found[1].summary.startswith(
        f"{ORIGIN_LLMS} redirected to https://blog.example.com/, which answered 200 with "
        "Content-Type text/html; charset=utf-8"
    )
    assert "its first line is not an H1 heading" in found[1].summary


def test_a_byte_order_mark_is_not_part_of_the_first_line() -> None:
    """The proposal allows a byte-order mark before the H1."""
    assert first_line(b"\xef\xbb\xbf# Example Blog\r\n\r\n> Notes") == "# Example Blog"


def test_a_page_outside_the_prefix_does_not_repeat_the_origin_file(tmp_path: Path) -> None:
    """Two site keys on one origin: the origin's llms.txt is one finding."""
    site = wordpress_site()
    site.add(OUTSIDE, respond(200, fixture("geo-no-structured-data"), HTML))
    run = audited(site, [Target(url=POST), Target(url=OUTSIDE)], tmp_path)
    assert [f.target for f in llms(run)] == [PREFIX_LLMS, ORIGIN_LLMS]


@pytest.mark.parametrize(
    ("line", "heading"),
    [
        ("# Example Blog", True),
        ("#\tExample Blog", True),
        ("   # Example Blog #", True),
        ("# Example Blog ##", True),
        ("# ###", False),
        ("#", False),
        ("## Example Blog", False),
        ("#Example Blog", False),
        ("    # Example Blog", False),
        ("Example Blog", False),
    ],
)
def test_an_h1_is_a_commonmark_atx_heading_with_text(line: str, heading: bool) -> None:
    """CommonMark 0.31.2, ATX headings: # then a space or tab, closing #s ignored, text needed."""
    assert is_h1(line) is heading
