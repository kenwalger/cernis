"""Tests for the epitext checks: the pair check, canonical resolution, and og:image.

Every case runs end to end, through the real fetcher on a scripted web, so
reuse of fetches within a run is tested along with the checks.
"""

from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
from fetch_support import Reply, Site, make_fetcher, redirect, respond
from parse_support import DEV_URL, WORDPRESS_URL, fixture

from cernis.audit import PairTarget, Target, audit
from cernis.checks.epitext import title_key
from cernis.fetch.cache import Cache
from cernis.model import Actor, Finding, ReasonCode, Run, Status
from cernis.parse import SiteType
from cernis.report import report_markdown
from cernis.report.json_report import author_defects

HTML = {"content-type": "text/html; charset=utf-8"}
PNG = {"content-type": "image/png", "etag": '"img1"'}
WP_IMAGE = "https://blog.example.com/wp-content/uploads/2026/10/cover.png"
DEV_IMAGE = "https://media.dev.example/cover/synthetic-cover.png"
OWNED_COPY = "https://mirror.example.net/a-synthetic-post/"


def clock() -> Callable[[], datetime]:
    """Return a clock that reads one second later each time.

    :return: The clock.
    """
    moments = iter(datetime(2026, 11, 2, 12, 0, n, tzinfo=UTC) for n in range(60))
    return lambda: next(moments)


def web(copy_html: bytes | None = None, original_html: bytes | None = None) -> Site:
    """Script a web with the WordPress original, the DEV copy, and both images.

    :param copy_html: The copy's page; the dev-article fixture if ``None``.
    :param original_html: The original's page; the wordpress-entry fixture if ``None``.
    :return: The scripted web.
    """
    site = Site()
    site.add(WORDPRESS_URL, respond(200, original_html or fixture("wordpress-entry"), HTML))
    site.add(DEV_URL, respond(200, copy_html or fixture("dev-article"), HTML))
    site.add(WP_IMAGE, respond(200, b"\x89PNG fake", PNG))
    site.add(DEV_IMAGE, respond(200, b"\x89PNG fake", PNG))
    return site


def pair_run(
    site: Site,
    tmp_path: Path,
    original: str = WORDPRESS_URL,
    copy: str = DEV_URL,
    copy_site: SiteType | None = None,
) -> Run:
    """Audit one pair on a scripted web.

    :param site: The scripted web.
    :param tmp_path: The cache directory.
    :param original: The original's URL.
    :param copy: The copy's URL.
    :param copy_site: The copy's declared site type.
    :return: The run.
    """
    pair = PairTarget(
        original=Target(url=original, site=SiteType.WORDPRESS),
        copy=Target(url=copy, site=copy_site),
    )
    return audit([], make_fetcher(site, tmp_path, min_interval=0), now=clock(), pairs=[pair])


def pick(run: Run, check_id: str, target: str | None = None) -> list[Finding]:
    """Select a check's own findings (not recommendations), optionally for one target.

    :param run: The run.
    :param check_id: The check.
    :param target: The target, or ``None`` for all.
    :return: The findings.
    """
    return [
        f
        for f in run.findings
        if f.check_id == check_id
        and f.status is not Status.RECOMMENDATION
        and (target is None or f.target == target)
    ]


def edited(name: str, old: str, new: str) -> bytes:
    """Return a fixture with one exact edit.

    :param name: The fixture.
    :param old: Text that must occur in it.
    :param new: Its replacement.
    :return: The edited page.
    """
    text = fixture(name).decode("utf-8")
    assert old in text, old
    return text.replace(old, new).encode("utf-8")


# The pair check


def test_a_matching_pair_has_two_facts_and_no_defect(tmp_path: Path) -> None:
    """The copy names the original, and the original names itself."""
    run = pair_run(web(), tmp_path)

    copy_side, original_side = pick(run, "epi.pair.canonical")
    assert (copy_side.target, copy_side.defect, copy_side.actor) == ("copy", False, Actor.AUTHOR)
    assert copy_side.summary == f"The copy's canonical URL is the original's URL, {WORDPRESS_URL}."
    assert (original_side.target, original_side.defect) == ("original", False)
    assert original_side.summary == (
        f"The original's canonical URL is the original's own URL, {WORDPRESS_URL}."
    )
    assert {f.subject_url for f in (copy_side, original_side)} == {DEV_URL}
    assert [(p.original, p.copy) for p in run.pairs] == [(WORDPRESS_URL, DEV_URL)]
    assert not [
        f
        for f in run.findings
        if f.status is Status.RECOMMENDATION and f.check_id.startswith("epi.pair")
    ]


def test_a_copy_with_no_canonical_is_a_defect_with_a_dev_recommendation(tmp_path: Path) -> None:
    """On DEV, the fix is canonical_url in the front matter."""
    copy = edited("dev-article", f'  <link rel="canonical" href="{WORDPRESS_URL}">\n', "")

    run = pair_run(web(copy_html=copy), tmp_path)

    (copy_side,) = pick(run, "epi.pair.canonical", "copy")
    assert copy_side.defect
    assert copy_side.summary == (
        f"The copy declares no canonical URL, so it does not name the original, {WORDPRESS_URL}."
    )
    (advice,) = [f for f in run.findings if f.based_on == (copy_side.id,)]
    assert advice.summary == f"Set canonical_url in the copy's DEV front matter to {WORDPRESS_URL}."
    assert "the copy's canonical is missing" in (advice.rationale or "")


def test_a_copy_pointing_elsewhere_is_a_defect(tmp_path: Path) -> None:
    """A DEV copy whose canonical is itself contradicts the declared pairing."""
    copy = edited("dev-article", f'href="{WORDPRESS_URL}"', f'href="{DEV_URL}"')

    run = pair_run(web(copy_html=copy), tmp_path)

    (copy_side,) = pick(run, "epi.pair.canonical", "copy")
    assert copy_side.defect
    assert copy_side.summary == (
        f"The copy's canonical URL ({DEV_URL}) is different from the original's URL "
        f"({WORDPRESS_URL})."
    )
    (advice,) = [f for f in run.findings if f.based_on == (copy_side.id,)]
    assert f"the copy's canonical names {DEV_URL}" in (advice.rationale or "")


@pytest.mark.parametrize(
    ("canonical", "template"),
    [
        (None, "epi.pair.canonical.add-copy-canonical"),
        ("https://mirror.example.net/elsewhere/", "epi.pair.canonical.set-copy-canonical"),
    ],
)
def test_a_copy_off_dev_gets_a_plain_canonical_recommendation(
    tmp_path: Path, canonical: str | None, template: str
) -> None:
    """An owned copy elsewhere: add or set the canonical link itself."""
    page = edited(
        "wordpress-entry",
        f"<link rel='canonical' href='{WORDPRESS_URL}' />",
        f"<link rel='canonical' href='{canonical}' />" if canonical else "",
    )
    site = web()
    site.add(OWNED_COPY, respond(200, page, HTML))

    run = pair_run(site, tmp_path, copy=OWNED_COPY, copy_site=SiteType.OWNED)

    (copy_side,) = pick(run, "epi.pair.canonical", "copy")
    (advice,) = [f for f in run.findings if f.based_on == (copy_side.id,)]
    assert advice.target == f"{template}:copy"


def test_a_trailing_slash_is_equivalent_and_named(tmp_path: Path) -> None:
    """A cosmetic difference is a fact that names the normalization, never a defect."""
    without_slash = WORDPRESS_URL.rstrip("/")
    copy = edited("dev-article", f'href="{WORDPRESS_URL}"', f'href="{without_slash}"')

    run = pair_run(web(copy_html=copy), tmp_path)

    (copy_side,) = pick(run, "epi.pair.canonical", "copy")
    assert not copy_side.defect
    assert copy_side.summary == (
        f"The copy's canonical URL ({without_slash}) is equivalent to the original's URL "
        f"({WORDPRESS_URL}): trailing slash."
    )


def test_a_redirect_makes_the_pair_equivalent_citing_its_receipt(tmp_path: Path) -> None:
    """The original was declared by a short URL that redirects to the canonical one."""
    short = "https://blog.example.com/?p=42"
    site = web()
    site.add(short, redirect(WORDPRESS_URL))

    run = pair_run(site, tmp_path, original=short)

    copy_side, original_side = pick(run, "epi.pair.canonical")
    page_receipt = next(r for r in run.receipts if r.requested_url == short)
    for side in (copy_side, original_side):
        assert not side.defect
        assert side.summary.endswith(f": redirect, receipt {page_receipt.id}.")


def test_an_original_whose_canonical_names_another_page_is_a_defect(tmp_path: Path) -> None:
    """The original's own canonical must name the original."""
    other = "https://blog.example.com/2026/10/another-post/"
    original = edited("wordpress-entry", f"href='{WORDPRESS_URL}'", f"href='{other}'")
    site = web(original_html=original)
    site.add(other, respond(200, b"<html></html>", HTML))

    run = pair_run(site, tmp_path)

    (original_side,) = pick(run, "epi.pair.canonical", "original")
    assert original_side.defect
    (advice,) = [f for f in run.findings if f.based_on == (original_side.id,)]
    assert advice.summary == f"Set the original's canonical URL to its own URL, {WORDPRESS_URL}."


def test_an_unreachable_original_makes_the_pair_check_not_determinable(tmp_path: Path) -> None:
    """Without the original, neither side can be judged; the reason code is the original's."""
    site = web()
    site.add(WORDPRESS_URL, httpx.ConnectTimeout("slow"))

    run = pair_run(site, tmp_path)

    sides = pick(run, "epi.pair.canonical")
    assert [(f.target, f.status, f.reason_code) for f in sides] == [
        ("copy", Status.NOT_DETERMINABLE, ReasonCode.FETCH_FAILED),
        ("original", Status.NOT_DETERMINABLE, ReasonCode.FETCH_FAILED),
    ]
    assert sides[0].summary.startswith(
        f"Whether the copy's canonical URL names the original, {WORDPRESS_URL} is not "
        "determinable: the original could not be read whole: the request timed out"
    )
    assert pick(run, "peri.canonical.present")[1].status is Status.OBSERVED


@pytest.mark.parametrize(
    ("reply", "code"),
    [(respond(403), ReasonCode.ACCESS_DENIED), (respond(429), ReasonCode.RATE_LIMITED)],
)
def test_an_original_refusing_access_gives_its_reason_code(
    tmp_path: Path, reply: Reply, code: ReasonCode
) -> None:
    """The pair check carries the original's own reason code."""
    site = web()
    site.add(WORDPRESS_URL, reply)

    run = pair_run(site, tmp_path)

    assert {f.reason_code for f in pick(run, "epi.pair.canonical")} == {code}


def test_an_unreachable_copy_leaves_the_original_side_answered(tmp_path: Path) -> None:
    """The original can still be checked against itself."""
    site = web()
    site.add(DEV_URL, respond(404))

    run = pair_run(site, tmp_path)

    copy_side, original_side = pick(run, "epi.pair.canonical")
    assert (copy_side.status, copy_side.reason_code) == (
        Status.NOT_DETERMINABLE,
        ReasonCode.FETCH_FAILED,
    )
    assert original_side.status is Status.OBSERVED


def test_a_copy_with_two_disagreeing_canonicals_is_ambiguous(tmp_path: Path) -> None:
    """Which canonical names the copy's original cannot be told."""
    copy = edited(
        "dev-article",
        f'  <link rel="canonical" href="{WORDPRESS_URL}">\n',
        f'  <link rel="canonical" href="{WORDPRESS_URL}">\n'
        f'  <link rel="canonical" href="{DEV_URL}">\n',
    )

    run = pair_run(web(copy_html=copy), tmp_path)

    (copy_side,) = pick(run, "epi.pair.canonical", "copy")
    assert (copy_side.status, copy_side.reason_code) == (
        Status.NOT_DETERMINABLE,
        ReasonCode.AMBIGUOUS,
    )


# The same-article rule (Session 8): a redirect counts only to the same article

STRAY = f"{WORDPRESS_URL}A"
"""A canonical with a stray path segment, which the original's site redirects."""
OTHER_ARTICLE = "https://blog.example.com/2026/09/an-unrelated-announcement/"


def other_article(title: str | None = "An Unrelated Announcement") -> bytes:
    """Write a different article on the original's site, naming itself as canonical.

    :param title: Its og:title and <title>; ``None`` for a page with neither.
    :return: The page.
    """
    page = edited("wordpress-entry", f"href='{WORDPRESS_URL}'", f"href='{OTHER_ARTICLE}'")
    text = page.decode("utf-8")
    if title is None:
        text = text.replace(
            '<meta property="og:title" content="A Synthetic Post About Fixtures" />\n', ""
        ).replace("<title>A Synthetic Post About Fixtures &#8211; Example Blog</title>\n", "")
        assert "og:title" not in text
        assert "<title>" not in text
    else:
        text = text.replace("A Synthetic Post About Fixtures", title)
    return text.encode("utf-8")


def stray_web(landing: bytes, copy_html: bytes | None = None) -> Site:
    """Script a web where the stray canonical redirects to another page.

    :param landing: The page the redirect lands on.
    :param copy_html: The copy; the DEV fixture with the stray canonical if ``None``.
    :return: The scripted web.
    """
    copy = copy_html or edited("dev-article", f'href="{WORDPRESS_URL}"', f'href="{STRAY}"')
    site = web(copy_html=copy)
    site.add(STRAY, redirect(OTHER_ARTICLE))
    site.add(OTHER_ARTICLE, respond(200, landing, HTML))
    return site


def test_a_canonical_that_redirects_to_a_different_article_is_a_defect(tmp_path: Path) -> None:
    """The November 17 false negative: the copy agreed with an original that led elsewhere.

    The defect is the copy's; the original's side records the same redirect as
    a fact that points to it, so one wrong canonical is one defect.
    """
    run = pair_run(stray_web(other_article()), tmp_path, original=STRAY)

    copy_side, original_side = pick(run, "epi.pair.canonical")
    redirect_receipt = next(r for r in run.receipts if r.requested_url == STRAY)
    assert (copy_side.status, copy_side.defect, copy_side.actor) == (
        Status.OBSERVED,
        True,
        Actor.AUTHOR,
    )
    assert (original_side.status, original_side.defect, original_side.actor) == (
        Status.OBSERVED,
        False,
        Actor.AUTHOR,
    )
    for side in (copy_side, original_side):
        assert "a different article" in side.summary
        assert '"A Synthetic Post About Fixtures"' in side.summary
        assert '"An Unrelated Announcement"' in side.summary
        observed = {(e.receipt_id, e.location, e.observed) for e in side.evidence}
        assert (
            redirect_receipt.id,
            "redirect chain",
            f"{STRAY} -> {OTHER_ARTICLE}",
        ) in observed
        titles = {e.observed for e in side.evidence if "og:title" in e.location}
        assert titles == {"A Synthetic Post About Fixtures", "An Unrelated Announcement"}
    assert copy_side.summary.startswith(
        f"The copy's canonical URL ({STRAY}) leads to the original's page only through a "
        f"redirect ({STRAY} -> {OTHER_ARTICLE}, receipt {redirect_receipt.id}), which lands on "
        f"{OTHER_ARTICLE}, a different article"
    )
    assert original_side.summary.startswith(
        f"The original's URL ({STRAY}) redirects (receipt {redirect_receipt.id}) to "
        f"{OTHER_ARTICLE}, a different article from the copy"
    )
    assert original_side.summary.endswith(
        f"The defect is reported once, on the copy's side (finding {copy_side.id})."
    )
    (advice,) = [f for f in run.findings if f.based_on == (copy_side.id,)]
    assert advice.target == "epi.pair.canonical.set-dev-canonical-url-same-article:copy"
    assert advice.summary == (
        "Set canonical_url in the copy's DEV front matter to the URL of the article titled "
        '"A Synthetic Post About Fixtures".'
    )
    assert not [f for f in run.findings if f.based_on == (original_side.id,)]


def test_the_november_17_case_is_one_author_defect_for_the_pair(tmp_path: Path) -> None:
    """One wrong canonical is counted once, in the pair check and in the run summary."""
    site = stray_web(other_article())
    # The copy's article links answer, so the summary counts the pair alone.
    for link in (
        "https://www.example.org/paper",
        "https://dev.to/example-author/another-post-3c4d",
    ):
        site.add(link, respond(200, b"<html></html>", HTML))

    run = pair_run(site, tmp_path, original=STRAY)

    pair_defects = [
        f for f in pick(run, "epi.pair.canonical") if f.defect and f.actor is Actor.AUTHOR
    ]
    assert [f.target for f in pair_defects] == ["copy"]
    assert author_defects(run)[DEV_URL] == 1


def test_the_original_side_keeps_the_defect_when_the_copy_side_has_none(tmp_path: Path) -> None:
    """The original's side is the one defect when the copy's side is none.

    The copy names its declared original exactly, with no redirect; only the
    original's own canonical reaches it through one, and the original is
    another article.
    """
    old_slug = "https://blog.example.com/2026/09/an-old-announcement-slug/"
    original = other_article().replace(
        f"href='{OTHER_ARTICLE}'".encode(), f"href='{old_slug}'".encode()
    )
    copy = edited("dev-article", f'href="{WORDPRESS_URL}"', f'href="{OTHER_ARTICLE}"')
    site = web(copy_html=copy)
    site.add(OTHER_ARTICLE, respond(200, original, HTML))
    site.add(old_slug, redirect(OTHER_ARTICLE))

    run = pair_run(site, tmp_path, original=OTHER_ARTICLE)

    copy_side, original_side = pick(run, "epi.pair.canonical")
    assert copy_side.defect is False
    assert original_side.defect is True
    assert "a different article from the copy" in original_side.summary
    (advice,) = [f for f in run.findings if f.based_on == (original_side.id,)]
    assert advice.target == "epi.pair.canonical.correct-original-url:original"


def test_an_unrelated_copy_defect_does_not_hide_the_originals(tmp_path: Path) -> None:
    """Audit aud_uimSrrNKFR: the original's side defers only to a same-article copy defect.

    The copy declares no canonical (its own defect); the declared original
    redirects to another article. That is a second, separate problem.
    """
    copy = edited("dev-article", f'  <link rel="canonical" href="{WORDPRESS_URL}">\n', "")

    run = pair_run(stray_web(other_article(), copy_html=copy), tmp_path, original=STRAY)

    copy_side, original_side = pick(run, "epi.pair.canonical")
    assert copy_side.defect is True
    assert "declares no canonical URL" in copy_side.summary
    assert original_side.defect is True
    assert "reported once" not in original_side.summary


def test_the_copy_summary_names_the_redirect_it_relied_on(tmp_path: Path) -> None:
    """Audit aud_uimSrrNKFR: the copy names the landing URL, the declared original redirects.

    The summary must not say the copy's canonical redirects to itself.
    """
    copy = edited("dev-article", f'href="{WORDPRESS_URL}"', f'href="{OTHER_ARTICLE}"')

    run = pair_run(stray_web(other_article(), copy_html=copy), tmp_path, original=STRAY)

    copy_side = pick(run, "epi.pair.canonical", "copy")[0]
    assert copy_side.defect is True
    assert f"({OTHER_ARTICLE}) leads through a redirect" not in copy_side.summary
    assert f"{STRAY} -> {OTHER_ARTICLE}" in copy_side.summary


def test_a_trailing_slash_redirect_of_the_same_article_is_no_defect(tmp_path: Path) -> None:
    """The common real case: the declared original only gains a slash."""
    without_slash = WORDPRESS_URL.rstrip("/")
    copy = edited("dev-article", f'href="{WORDPRESS_URL}"', f'href="{without_slash}"')
    site = web(copy_html=copy)
    site.add(without_slash, redirect(WORDPRESS_URL))

    run = pair_run(site, tmp_path, original=without_slash)

    sides = pick(run, "epi.pair.canonical")
    assert [(f.status, f.defect) for f in sides] == [(Status.OBSERVED, False)] * 2
    # The copy agrees with a URL that redirected, so its side ran the title rule;
    # the original's canonical matches its URL by the trailing slash alone.
    assert any("og:title" in e.location for e in sides[0].evidence)


def test_an_unreadable_copy_gives_the_original_side_its_reason(tmp_path: Path) -> None:
    """The title rule needs the copy's title; an unreadable copy's reason code carries over."""
    site = stray_web(other_article())
    site.add(DEV_URL, respond(403))

    run = pair_run(site, tmp_path, original=STRAY)

    copy_side, original_side = pick(run, "epi.pair.canonical")
    assert (copy_side.status, copy_side.reason_code) == (
        Status.NOT_DETERMINABLE,
        ReasonCode.ACCESS_DENIED,
    )
    assert (original_side.status, original_side.reason_code) == (
        Status.NOT_DETERMINABLE,
        ReasonCode.ACCESS_DENIED,
    )
    assert original_side.question == (
        "Whether the original's URL leads to the same article as the copy"
    )


@pytest.mark.parametrize(
    ("title", "key"),
    [
        ("A Post - DEV Community", "a post"),
        ("  A   Post  ", "a post"),
        ("Stra\u00dfe", "strasse"),
        (" - DEV Community", ""),
        ("- DEV Community", ""),
        ("Cafe\u0301", "caf\u00e9"),
    ],
    ids=["suffix", "whitespace", "casefold", "suffix-only", "suffix-only-unspaced", "nfc"],
)
def test_title_key(title: str, key: str) -> None:
    """NFC, whitespace, case-folding, and DEV's suffix; a title that is only the suffix is empty."""
    assert title_key(title) == key


def test_a_title_that_is_only_the_platform_suffix_is_no_title(tmp_path: Path) -> None:
    """Audit aud_uimSrrNKFR: " - DEV Community" alone names no article, so it is not compared."""
    copy = (
        edited(
            "dev-article",
            '  <meta property="og:title" content="A Synthetic Post About Fixtures">\n',
            "",
        )
        .replace(
            b"<title>A Synthetic Post About Fixtures - DEV Community</title>",
            b"<title> - DEV Community</title>",
        )
        .replace(f'href="{WORDPRESS_URL}"'.encode(), f'href="{STRAY}"'.encode())
    )

    run = pair_run(stray_web(other_article(), copy_html=copy), tmp_path, original=STRAY)

    copy_side = pick(run, "epi.pair.canonical", "copy")[0]
    assert (copy_side.status, copy_side.reason_code) == (
        Status.NOT_DETERMINABLE,
        ReasonCode.AMBIGUOUS,
    )


def test_a_canonical_that_redirects_to_the_same_article_stays_equivalent(tmp_path: Path) -> None:
    """An old slug that redirects to the original, the same article by title: no defect."""
    old_slug = "https://blog.example.com/2026/10/an-old-slug/"
    copy = edited("dev-article", f'href="{WORDPRESS_URL}"', f'href="{old_slug}"')
    site = web(copy_html=copy)
    site.add(old_slug, redirect(WORDPRESS_URL))

    run = pair_run(site, tmp_path)

    (copy_side,) = pick(run, "epi.pair.canonical", "copy")
    redirect_receipt = next(r for r in run.receipts if r.requested_url == old_slug)
    assert (copy_side.status, copy_side.defect) == (Status.OBSERVED, False)
    assert copy_side.summary == (
        f"The copy's canonical URL ({old_slug}) is equivalent to the original's URL "
        f"({WORDPRESS_URL}): redirect, receipt {redirect_receipt.id}."
    )
    titles = [e for e in copy_side.evidence if "og:title" in e.location]
    assert [e.observed for e in titles] == ["A Synthetic Post About Fixtures"] * 2


def test_a_missing_title_leaves_the_same_article_question_open(tmp_path: Path) -> None:
    """Without a title on the page the redirect lands on, Cernis cannot tell the articles apart."""
    run = pair_run(stray_web(other_article(title=None)), tmp_path, original=STRAY)

    copy_side, original_side = pick(run, "epi.pair.canonical")
    for side in (copy_side, original_side):
        assert (side.status, side.reason_code) == (Status.NOT_DETERMINABLE, ReasonCode.AMBIGUOUS)
    assert copy_side.question == (
        "Whether the copy's canonical URL leads to the same article as the copy"
    )
    searched = [e for e in copy_side.evidence if e.searched_for is not None]
    assert searched
    assert "og:title" in (searched[0].searched_for or "")


def test_the_dev_suffix_and_case_do_not_make_a_different_article(tmp_path: Path) -> None:
    """A DEV <title> with " - DEV Community" matches an og:title in other case."""
    copy = edited(
        "dev-article",
        '  <meta property="og:title" content="A Synthetic Post About Fixtures">\n',
        "",
    ).replace(f'href="{WORDPRESS_URL}"'.encode(), f'href="{STRAY}"'.encode())

    run = pair_run(
        stray_web(other_article(title="a synthetic post about FIXTURES"), copy_html=copy),
        tmp_path,
        original=STRAY,
    )

    copy_side, original_side = pick(run, "epi.pair.canonical")
    assert (copy_side.status, copy_side.defect) == (Status.OBSERVED, False)
    assert (original_side.status, original_side.defect) == (Status.OBSERVED, False)
    copy_title = next(e for e in copy_side.evidence if e.location == "the copy's <title>")
    assert copy_title.observed == "A Synthetic Post About Fixtures - DEV Community"


# epi.canonical.resolves


def test_a_canonical_that_is_the_page_itself_reuses_the_page_fetch(tmp_path: Path) -> None:
    """Item 7: each distinct URL is fetched once per run."""
    site = web()

    run = pair_run(site, tmp_path)

    assert site.urls().count(WORDPRESS_URL) == 1
    (original_resolves,) = [
        f for f in pick(run, "epi.canonical.resolves") if f.subject_url == WORDPRESS_URL
    ]
    page_receipt = next(r for r in run.receipts if r.requested_url == WORDPRESS_URL)
    assert original_resolves.evidence[0].receipt_id == page_receipt.id
    assert original_resolves.summary == f"The canonical URL {WORDPRESS_URL} answers 200."
    assert len(run.receipts) == len({r.id for r in run.receipts})


def test_a_canonical_reached_by_a_redirect_reuses_that_fetch(tmp_path: Path) -> None:
    """A page that redirected to its canonical has already shown what the canonical answers."""
    short = "https://blog.example.com/2026/10/a-synthetic-post"
    site = web()
    site.add(short, redirect(WORDPRESS_URL))

    run = audit(
        [Target(url=short, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )

    assert site.urls().count(WORDPRESS_URL) == 1
    # The canonical answered directly; the redirect was the page URL's, not its.
    (finding,) = pick(run, "epi.canonical.resolves")
    assert finding.summary == f"The canonical URL {WORDPRESS_URL} answers 200."
    assert [e.location for e in finding.evidence] == ["HTTP status"]


@pytest.mark.parametrize(
    ("reply", "status", "defect", "summary"),
    [
        (
            respond(404),
            Status.OBSERVED,
            True,
            "The canonical URL {url} answers 404, so it names no page.",
        ),
        (
            respond(410),
            Status.OBSERVED,
            True,
            "The canonical URL {url} answers 410, so it names no page.",
        ),
        (respond(200, b"x", HTML), Status.OBSERVED, False, "The canonical URL {url} answers 200."),
        (
            redirect(WORDPRESS_URL),
            Status.OBSERVED,
            False,
            "The canonical URL {url} redirects (1 hop) to "
            + WORDPRESS_URL
            + ", which answers 200.",
        ),
        (respond(401), Status.NOT_DETERMINABLE, False, ""),
        (respond(403), Status.NOT_DETERMINABLE, False, ""),
        (respond(429), Status.NOT_DETERMINABLE, False, ""),
        (respond(500), Status.NOT_DETERMINABLE, False, ""),
    ],
)
def test_canonical_resolution_by_status(
    tmp_path: Path, reply: Reply, status: Status, defect: bool, summary: str
) -> None:
    """Defect only for 404 and 410; 401 and 403 are ACCESS_DENIED, 429 RATE_LIMITED."""
    elsewhere = "https://blog.example.com/canonical-target/"
    page = edited("wordpress-entry", f"href='{WORDPRESS_URL}'", f"href='{elsewhere}'")
    site = web(original_html=page)
    site.add(elsewhere, reply)

    run = audit(
        [Target(url=WORDPRESS_URL, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )

    (finding,) = pick(run, "epi.canonical.resolves")
    assert (finding.target, finding.status, finding.defect) == (elsewhere, status, defect)
    if summary:
        assert finding.summary == summary.format(url=elsewhere)
    expected_code = {
        401: ReasonCode.ACCESS_DENIED,
        403: ReasonCode.ACCESS_DENIED,
        429: ReasonCode.RATE_LIMITED,
        500: ReasonCode.FETCH_FAILED,
    }
    if status is Status.NOT_DETERMINABLE:
        code = int(finding.evidence[0].observed or 0)
        assert finding.reason_code is expected_code[code]
    advice = [f for f in run.findings if f.based_on == (finding.id,)]
    assert bool(advice) is defect
    if defect:
        assert (
            advice[0].summary
            == f"Change the canonical URL {elsewhere} to the URL of a page that exists."
        )


def test_a_canonical_redirect_records_the_whole_chain(tmp_path: Path) -> None:
    """The redirect chain is evidence, hop by hop."""
    first = "https://blog.example.com/c1/"
    page = edited("wordpress-entry", f"href='{WORDPRESS_URL}'", f"href='{first}'")
    site = web(original_html=page)
    site.add(first, redirect("https://blog.example.com/c2/"))
    site.add("https://blog.example.com/c2/", redirect("https://blog.example.com/c3/"))
    site.add("https://blog.example.com/c3/", respond(200, b"x", HTML))

    run = audit(
        [Target(url=WORDPRESS_URL, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )

    (finding,) = pick(run, "epi.canonical.resolves")
    chain = next(e.observed for e in finding.evidence if e.location == "redirect chain")
    assert (
        chain
        == "https://blog.example.com/c1/ -> https://blog.example.com/c2/ -> https://blog.example.com/c3/"
    )
    assert "redirects (2 hops) to https://blog.example.com/c3/" in finding.summary


def test_a_canonical_on_a_private_address_is_refused(tmp_path: Path) -> None:
    """The canonical fetch goes through the address screen like any other."""
    page = edited("wordpress-entry", f"href='{WORDPRESS_URL}'", "href='http://10.0.0.5/admin'")

    run = audit(
        [Target(url=WORDPRESS_URL, site=SiteType.WORDPRESS)],
        make_fetcher(web(original_html=page), tmp_path, min_interval=0),
        now=clock(),
    )

    (finding,) = pick(run, "epi.canonical.resolves")
    assert finding.reason_code is ReasonCode.ADDRESS_REFUSED


# epi.og.image.resolves


def test_an_image_is_a_fact_and_is_never_stored(tmp_path: Path) -> None:
    """An image answers with image/*; the cache never holds its body."""
    run = pair_run(web(), tmp_path)

    images = pick(run, "epi.og.image.resolves")
    assert {(f.target, f.defect) for f in images} == {(WP_IMAGE, False), (DEV_IMAGE, False)}
    assert any(
        f.summary == f"og:image {WP_IMAGE} answers 200 with an image (image/png)." for f in images
    )
    assert Cache(tmp_path).lookup(WP_IMAGE) is None


@pytest.mark.parametrize(
    ("reply", "summary"),
    [
        (
            respond(200, b"<html></html>", HTML),
            "og:image {url} answers 200 with Content-Type text/html, not an image.",
        ),
        (respond(200, b"x"), "og:image {url} answers 200 with no Content-Type, not an image."),
        (respond(404), "og:image {url} answers 404, so the page names no image."),
        (respond(410), "og:image {url} answers 410, so the page names no image."),
    ],
)
def test_an_og_image_that_is_not_an_image_is_a_defect(
    tmp_path: Path, reply: Reply, summary: str
) -> None:
    """HTML where an image should be, no content type, or a missing image."""
    site = web()
    site.add(WP_IMAGE, reply)

    run = audit(
        [Target(url=WORDPRESS_URL, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )

    (finding,) = pick(run, "epi.og.image.resolves")
    assert (finding.defect, finding.summary) == (True, summary.format(url=WP_IMAGE))
    (advice,) = [f for f in run.findings if f.based_on == (finding.id,)]
    assert advice.summary == "Set og:image to the URL of an image that exists."


def test_a_dev_og_image_defect_has_an_unknown_actor(tmp_path: Path) -> None:
    """DEV's og:image is the cover image when set, else one DEV generates (Session 6e).

    The head field control file does not settle which, so the actor is
    UNKNOWN, and an UNKNOWN defect gets a recommendation.
    """
    site = web()
    site.add(DEV_IMAGE, respond(404))

    run = audit([Target(url=DEV_URL)], make_fetcher(site, tmp_path, min_interval=0), now=clock())

    (finding,) = pick(run, "epi.og.image.resolves")
    assert (finding.defect, finding.actor) == (True, Actor.UNKNOWN)
    assert [f for f in run.findings if f.based_on == (finding.id,)]


def test_an_image_redirect_is_followed_and_named(tmp_path: Path) -> None:
    """A redirecting image is a fact naming where it went."""
    site = web()
    site.add(WP_IMAGE, redirect("https://cdn.example/cover.png"))
    site.add("https://cdn.example/cover.png", respond(200, b"x", PNG))

    run = audit(
        [Target(url=WORDPRESS_URL, site=SiteType.WORDPRESS)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )

    (finding,) = pick(run, "epi.og.image.resolves")
    assert finding.summary == (
        f"og:image {WP_IMAGE} answers 200 (after redirecting to https://cdn.example/cover.png) "
        "with an image (image/png)."
    )


# The owned site type


def test_an_owned_page_has_author_actors_throughout(tmp_path: Path) -> None:
    """Owned: generic extractor, and every finding is the author's."""
    site = web()
    site.add(OWNED_COPY, respond(200, fixture("wordpress-entry"), HTML))

    run = audit(
        [Target(url=OWNED_COPY, site=SiteType.OWNED)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )

    assert {f.actor for f in run.findings if f.subject_url == OWNED_COPY} == {Actor.AUTHOR}
    (snapshot,) = run.snapshots
    # Session 11: the generic extractor finds the page's single <article>.
    assert snapshot.extractor_id == "generic"
    assert snapshot.content_sha256 is not None


def test_an_unreadable_owned_page_is_still_the_authors(tmp_path: Path) -> None:
    """Even a failed fetch of an owned page names the author."""
    site = Site()
    site.add(OWNED_COPY, respond(500))

    run = audit(
        [Target(url=OWNED_COPY, site=SiteType.OWNED)],
        make_fetcher(site, tmp_path, min_interval=0),
        now=clock(),
    )

    assert {f.actor for f in run.findings} == {Actor.AUTHOR}


# The report


def test_the_report_presents_the_pair_as_one_subject_with_both_pages(tmp_path: Path) -> None:
    """One pair heading, then the original, the copy, and the pair check."""
    text = report_markdown(pair_run(web(), tmp_path))

    assert text.startswith("# Cernis audit: A Synthetic Post About Fixtures \u2013 Example Blog\n")
    assert f"Copy: {DEV_URL}\nOriginal: {WORDPRESS_URL}\n" in text
    assert f"- Pair 1: original {WORDPRESS_URL}; copy {DEV_URL}" in text
    observed = text.split("## Observed", 1)[1].split("## Recommendations", 1)[0]
    headings = [line for line in observed.splitlines() if line.startswith("###")]
    assert headings == [
        f"### Pair: {WORDPRESS_URL} and its copy at {DEV_URL}",
        f"#### Original: {WORDPRESS_URL}",
        f"#### Copy: {DEV_URL}",
        "#### The pair",
    ]
