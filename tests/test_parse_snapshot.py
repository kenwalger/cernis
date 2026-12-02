"""Tests for snapshots: what each hash covers, and what it ignores (DESIGN.md section 3).

The volatile-token fixtures are two captures of one page; every other test
edits one thing in a fixture and checks which hash moved.
"""

import dataclasses
import hashlib
import json

import pytest
from parse_support import DEV_URL, WORDPRESS_URL, fixture, receipt_for
from selectolax.lexbor import LexborHTMLParser

from cernis.model import ErrorKind, ExtractorSelection, ModelError, Snapshot, head_hash
from cernis.parse import (
    NORMALIZATION_VERSION,
    SiteType,
    SnapshotError,
    build_snapshot,
    read_article,
)
from cernis.parse.snapshot import _frame_tokens, defingerprint

VOLATILE_URL = "https://dev.to/example-author/volatile-tokens-7g8h"


def snap(body: bytes, url: str = VOLATILE_URL, site: SiteType | None = None) -> Snapshot:
    """Snapshot a body as the receipt of a 200 from ``url``.

    :param body: The body.
    :param url: The URL that answered.
    :param site: The declared site type.
    :return: The snapshot.
    """
    return build_snapshot(receipt_for(body, url), body, site=site)


def edited(name: str, old: str, new: str) -> bytes:
    """Return a fixture with one exact edit.

    :param name: The fixture name.
    :param old: Text that must occur in it.
    :param new: Its replacement.
    :return: The edited body.
    """
    text = fixture(name).decode("utf-8")
    assert old in text, old
    return text.replace(old, new).encode("utf-8")


def moved(a: Snapshot, b: Snapshot) -> set[str]:
    """Name the hashes that differ between two snapshots.

    :param a: One snapshot.
    :param b: The other.
    :return: A subset of ``{"content", "head", "frame"}``.
    """
    return {
        name
        for name in ("content", "head", "frame")
        if getattr(a, f"{name}_sha256") != getattr(b, f"{name}_sha256")
    }


# Volatile tokens


def test_two_captures_differing_only_in_volatile_tokens_hash_the_same() -> None:
    """The acceptance test: CSRF values, nonces, and asset hashes change nothing."""
    a, b = fixture("volatile-a"), fixture("volatile-b")
    assert a != b

    assert moved(snap(a), snap(b)) == set()
    assert snap(a).content_sha256 is not None


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('QUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQQ">\n  <link', 'changed">\n  <link'),
        ('nonce="bm9uY2UtYWFhYWFhYWE"></script>\n</head>', 'nonce="other"></script>\n</head>'),
        ('integrity="sha384-QUFB', 'integrity="sha384-CCCC'),
        (
            "crayons-1111111111111111111111111111111111111111111111111111111111111111.css",
            "crayons-ffffffff.css",
        ),
        ("application-a1b2c3d4e5f6a7b8.js", "application-0000000000000000.js"),
        ("?ver=6.6.1", "?ver=7.0"),
        ('data-csrf="QUFB', 'data-csrf="ZZZZ'),
        ('value="dG9rZW4tYWFhYWFhYWFhYWFhYWFh"', 'value="something-else"'),
        ('value="aaaaaaaaaa"', 'value="zzzzzzzzzz"'),
        ("logo.3f2a9c1b.png 1x", "logo.00000000.png 1x"),
        ('window.csrfToken = "QUFB', 'window.csrfToken = "ZZZZ'),
    ],
)
def test_each_volatile_token_rule_holds_on_its_own(old: str, new: str) -> None:
    """Each kind of volatile token can change without moving any hash."""
    base = fixture("volatile-a")

    assert moved(snap(base), snap(edited("volatile-a", old, new))) == set()


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("application-a1b2c3d4e5f6a7b8.js", "application-a1b2c3d.js"),
        ('name="q">', 'name="q" value="typed">'),
        ('alt="DEV"', 'alt="DEV Community"'),
        ('<form action="/search"', '<form action="/find"'),
        ('/images/logo.3f2a9c1b.png"', '/images/brand.3f2a9c1b.png"'),
    ],
)
def test_changes_that_are_not_volatile_move_the_frame(old: str, new: str) -> None:
    """Near misses are real changes: a short hex run, a visible input, alt text, a path."""
    base = fixture("volatile-a")

    assert moved(snap(base), snap(edited("volatile-a", old, new))) == {"frame"}


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("/assets/base-0f1e2d3c4b5a6978.js", "/assets/base-~.js"),
        ("/img/logo.3f2a9c1b.png", "/img/logo.~.png"),
        ("/a/b_deadbeef00/c", "/a/b_~/c"),
        ("/style.css?ver=6.6.2&x=1", "/style.css?ver=~&x=1"),
        ("/s.js?v=12&cb=99#f", "/s.js?v=~&cb=~#f"),
        ("a.1234abcd.png 1x, b.5678ef01.png 2x", "a.~.png 1x, b.~.png 2x"),
        ("/posts/2026/10/a-synthetic-post/", "/posts/2026/10/a-synthetic-post/"),
        ("/a-1a2b3c4/", "/a-1a2b3c4/"),
        ("/page?version-history=1", "/page?version-history=1"),
    ],
)
def test_defingerprint(url: str, expected: str) -> None:
    """Fingerprints of 8 or more hex digits and cache-busting values are replaced; nothing else."""
    assert defingerprint(url) == expected


# What each hash covers


def test_an_article_edit_moves_only_the_content_hash() -> None:
    """The author changed the article text."""
    base = fixture("dev-article")
    changed = edited("dev-article", "written by hand", "written by a hand")

    assert moved(snap(base, DEV_URL), snap(changed, DEV_URL)) == {"content"}


def test_a_metadata_edit_moves_only_the_head_hash() -> None:
    """The author changed a description."""
    base = fixture("dev-article")
    changed = edited(
        "dev-article",
        'content="A hand-written page that imitates a DEV article."',
        'content="New."',
    )

    assert moved(snap(base, DEV_URL), snap(changed, DEV_URL)) == {"head"}


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('<html lang="en">', '<html lang="en-GB">'),
        (
            "<title>A Synthetic Post About Fixtures - DEV Community</title>",
            "<title>Renamed</title>",
        ),
        (
            'href="https://blog.example.com/2026/10/a-synthetic-post/"',
            'href="https://blog.example.com/other/"',
        ),
        ('"datePublished": "2026-10-20T12:00:00Z"', '"datePublished": "2026-10-21T12:00:00Z"'),
        ('<meta name="keywords" content="testing, fixtures, synthetic">', ""),
    ],
)
def test_each_kind_of_metadata_is_in_the_head_hash(old: str, new: str) -> None:
    """lang, title, canonical, JSON-LD, and meta all count."""
    base = fixture("dev-article")

    assert moved(snap(base, DEV_URL), snap(edited("dev-article", old, new), DEV_URL)) == {"head"}


def test_a_template_edit_moves_only_the_frame_hash() -> None:
    """The platform changed its footer."""
    base = fixture("dev-article")
    changed = edited("dev-article", "Privacy Policy", "Privacy")

    assert moved(snap(base, DEV_URL), snap(changed, DEV_URL)) == {"frame"}


def test_a_stylesheet_change_is_a_frame_change() -> None:
    """Non-metadata elements in <head> belong to the frame."""
    base = fixture("dev-article")
    changed = edited("dev-article", 'media="all"', 'media="print"')

    assert moved(snap(base, DEV_URL), snap(changed, DEV_URL)) == {"frame"}


def test_json_ld_in_the_body_counts_as_metadata() -> None:
    """A JSON-LD block outside <head> is in the head hash, not lost with the frame's scripts."""
    body = (
        b'<html><head></head><body><script type="application/ld+json">{"a": 1}</script>'
        b"</body></html>"
    )
    changed = body.replace(b'{"a": 1}', b'{"a": 2}')

    assert moved(snap(body), snap(changed)) == {"head"}


# Normalization


def test_whitespace_does_not_matter() -> None:
    """Reflowing the source changes no hash."""
    base = fixture("dev-article")
    reflowed = base.replace(b"\n  ", b"\n\t\t    ").replace(b"> <", b">\n<")

    assert moved(snap(base, DEV_URL), snap(reflowed, DEV_URL)) == set()


def test_attribute_order_does_not_matter() -> None:
    """Reordering attributes changes no hash."""
    base = fixture("dev-article")
    reordered = edited(
        "dev-article",
        '<a href="/" class="site-logo" aria-label="DEV Community Home">',
        '<a aria-label="DEV Community Home" class="site-logo" href="/">',
    )
    reordered = reordered.replace(
        b'<meta property="og:type" content="article">',
        b'<meta content="article" property="og:type">',
    )

    assert moved(snap(base, DEV_URL), snap(reordered, DEV_URL)) == set()


def test_metadata_order_does_not_matter() -> None:
    """The head hash is over a sorted list."""
    base = fixture("dev-article")
    title = b'  <meta property="og:title" content="A Synthetic Post About Fixtures">\n'
    swapped = base.replace(title, b"").replace(
        b'  <meta name="twitter:card"', title + b'  <meta name="twitter:card"'
    )

    assert moved(snap(base, DEV_URL), snap(swapped, DEV_URL)) == set()


def test_json_ld_key_order_does_not_matter() -> None:
    """JSON-LD is compared by value, not by spelling."""
    start = b'<html><head><script type="application/ld+json">'
    end = b"</script></head></html>"
    one = start + b'{"a": 1, "b": [2, 3]}' + end
    two = start + b'{ "b": [2,3],\n "a": 1 }' + end

    assert moved(snap(one), snap(two)) == set()


def test_unicode_nfc_does_not_matter() -> None:
    """Composed and decomposed accents are the same text."""
    base = edited("dev-article", "This page is written by hand.", "Caf\u00e9 page.")
    decomposed = edited("dev-article", "This page is written by hand.", "Cafe\u0301 page.")

    assert moved(snap(base, DEV_URL), snap(decomposed, DEV_URL)) == set()


def test_comments_do_not_matter() -> None:
    """HTML comments are not content, metadata, or frame."""
    base = fixture("dev-article")
    commented = base.replace(b"<footer", b"<!-- build 1234 --><footer")

    assert moved(snap(base, DEV_URL), snap(commented, DEV_URL)) == set()


# Extractors on the snapshot


def test_the_snapshot_records_the_extractor_and_normalization_versions() -> None:
    """A change to either shows in history as a CHECKER change."""
    snapshot = snap(fixture("dev-article"), DEV_URL)

    assert (snapshot.extractor_id, snapshot.extractor_version) == (
        "dev.article",
        f"2+n{NORMALIZATION_VERSION}",
    )
    assert snapshot.receipt_id == "r-001"
    assert snapshot.extractor_selection is ExtractorSelection.HOST
    declared = snap(fixture("wordpress-entry"), WORDPRESS_URL, SiteType.WORDPRESS)
    assert declared.extractor_selection is ExtractorSelection.DECLARED
    # Session 11: undeclared, the fixture's WordPress generator types it.
    detected = snap(fixture("wordpress-entry"), WORDPRESS_URL)
    assert detected.extractor_selection is ExtractorSelection.DETECTED
    assert detected.platform is not None
    assert (detected.platform.id, detected.site_type) == ("wordpress", "wordpress")


def test_a_page_with_no_body_candidate_has_no_content_hash() -> None:
    """No <article>, <main>, or h-entry: content_sha256 is None (UNCLASSIFIED in history)."""
    body = b"<!doctype html><html><head><title>T</title></head><body><div>Text</div></body></html>"
    snapshot = snap(body, "https://www.example.com/a/")

    assert (snapshot.extractor_id, snapshot.content_sha256) == ("generic", None)
    assert (snapshot.extractor_selection, snapshot.site_type) == (
        ExtractorSelection.ASSUMED,
        "owned",
    )


def test_a_declared_wordpress_page_has_a_content_hash() -> None:
    """Declaring the site type picks wordpress.entry."""
    snapshot = snap(fixture("wordpress-entry"), WORDPRESS_URL, SiteType.WORDPRESS)

    assert snapshot.extractor_id == "wordpress.entry"
    assert snapshot.content_sha256 is not None


def test_an_ambiguous_body_has_no_content_hash() -> None:
    """Two candidate bodies: no guess."""
    snapshot = snap(fixture("malformed"), WORDPRESS_URL, SiteType.WORDPRESS)

    assert snapshot.content_sha256 is None


def test_the_hashes_of_a_fixture_are_pinned() -> None:
    """Any change to the normalization rules must bump NORMALIZATION_VERSION and these pins."""
    snapshot = snap(fixture("dev-article"), DEV_URL)

    # Version 2 (Session 6c): the head hash is of the per-field values.
    # Version 3 (Session 6e): the fixture's hidden search token loses its value.
    # Version 4 (Session 8): DEV's render timestamps leave the head hash; this
    # fixture has none, so its hashes are version 3's.
    # Version 5 (Session 14b): a 304's page is read with the cached headers; no
    # rule here changed, so the hashes are still version 3's.
    assert NORMALIZATION_VERSION == "5"
    # Pinning the head hash pins the exact head fields, since it is their hash.
    assert (snapshot.content_sha256, snapshot.head_sha256, snapshot.frame_sha256) == (
        "aee4cd69e2100ae79104d70f6d9a27d936266149ba2accabd8c5d20fd69a659e",
        "843c18eb7e0276f0a04d87b90066dcda8f94c3ebf39c42866318f83a9ad58e4d",
        "d5582d62f16146eef0a55bd833f2042c1f46f1834178c74add53f067149f6845",
    )
    assert snapshot.head_sha256 == head_hash(snapshot.head_fields or ())


def test_the_hashes_of_a_dev_render_are_pinned() -> None:
    """Version 4's rule, pinned on a fixture that has both render timestamps."""
    snapshot = dev_snap(fixture("dev-render-a"))

    assert (snapshot.head_sha256, snapshot.frame_sha256) == (
        "217784f4ad3625c07342c5f762a2bb0fa51b545e78ea7afe61b787d3e1fdfec4",
        "c85ce69b4f876afa526ab4234c9c429fe608ffea3e3539d68a79fea5a9b76ba2",
    )


# The head's fields (Session 6c)


def test_the_head_fields_are_kept_by_name_and_sorted() -> None:
    """Canonical, each meta and og:* property, lang, title, and each JSON-LD block's hash."""
    fields = snap(fixture("dev-article"), DEV_URL).head_fields

    assert fields is not None
    names = [name for name, _ in fields]
    assert names == sorted(names)
    assert {"canonical", "lang", "title", "meta:property:og:title", "json-ld"} <= set(names)
    assert all(isinstance(value, str) for _, value in fields)
    json_ld = [value for name, value in fields if name == "json-ld"]
    assert json_ld
    assert all(len(value) == 64 for value in json_ld)


def test_the_head_hash_is_computed_from_exactly_the_head_fields() -> None:
    """The two can never disagree: the hash is the fields' hash, for every fixture."""
    for name, url in (("dev-article", DEV_URL), ("wordpress-entry", WORDPRESS_URL)):
        snapshot = snap(fixture(name), url)
        assert snapshot.head_fields is not None
        assert snapshot.head_sha256 == head_hash(snapshot.head_fields)


def test_a_snapshot_whose_head_fields_disagree_with_its_hash_is_refused() -> None:
    """The model enforces the agreement, so a stored snapshot cannot hold both, differing."""
    snapshot = snap(fixture("dev-article"), DEV_URL)
    other = (("title", "something else"),)

    with pytest.raises(ModelError, match="head_fields"):
        dataclasses.replace(snapshot, head_fields=other)


@pytest.mark.parametrize(
    "fields",
    [
        (("title", "b"), ("lang", "a")),
        (("title",),),
        [("lang", "a")],
        (("lang", 1),),
    ],
    ids=["unsorted", "short-pair", "list", "not-text"],
)
def test_malformed_head_fields_are_refused(fields: object) -> None:
    """Sorted pairs of text in a tuple, or nothing."""
    snapshot = snap(fixture("dev-article"), DEV_URL)

    with pytest.raises(ModelError, match="head_fields"):
        dataclasses.replace(snapshot, head_fields=fields)  # type: ignore[arg-type]


def test_a_snapshot_may_lack_head_fields() -> None:
    """Snapshots stored before Session 6c have only the hash; they are still valid."""
    snapshot = snap(fixture("dev-article"), DEV_URL)

    assert dataclasses.replace(snapshot, head_fields=None).head_fields is None


def test_a_missing_lang_and_an_empty_lang_are_different_fields() -> None:
    """No lang attribute leaves out the field; an empty one is a value."""
    absent = snap(b"<html><head><title>t</title></head><body></body></html>").head_fields
    empty = snap(b"<html lang=''><head><title>t</title></head><body></body></html>").head_fields

    assert absent is not None
    assert empty is not None
    assert "lang" not in dict(absent)
    assert dict(empty)["lang"] == ""


# What a snapshot is never made from


def test_a_body_cut_off_at_the_limit_is_never_snapshotted() -> None:
    """ADR-003: no snapshot from part of a page."""
    body = fixture("dev-article")
    receipt = dataclasses.replace(receipt_for(body), body_sha256=None, body_truncated_at=100)

    with pytest.raises(SnapshotError, match="no whole body"):
        build_snapshot(receipt, body[:100])


def test_a_failed_fetch_is_never_snapshotted() -> None:
    """A TIMEOUT receipt has no body to snapshot."""
    body = fixture("dev-article")
    receipt = dataclasses.replace(receipt_for(body), error_kind=ErrorKind.TIMEOUT, body_sha256=None)

    with pytest.raises(SnapshotError, match="no whole body"):
        build_snapshot(receipt, body)


def test_a_body_that_is_not_the_receipts_is_refused() -> None:
    """The body must hash to the receipt's body_sha256."""
    body = fixture("dev-article")

    with pytest.raises(SnapshotError, match="not the body"):
        build_snapshot(receipt_for(body), body + b" ")


def test_a_304_is_snapshotted_from_the_cached_body() -> None:
    """A 304's body_sha256 is the cached body's, so the cached body snapshots like a 200."""
    body = fixture("dev-article")
    not_modified = dataclasses.replace(receipt_for(body, DEV_URL), status_code=304)

    assert build_snapshot(not_modified, body) == snap(body, DEV_URL)
    assert hashlib.sha256(body).hexdigest() == not_modified.body_sha256


def test_the_content_hash_is_the_hash_of_the_article_text() -> None:
    """content_sha256 is SHA-256 over the JSON string of the normalized article text."""
    body = fixture("dev-article")
    article = read_article(LexborHTMLParser(body.decode("utf-8")), DEV_URL)
    assert article.text is not None

    expected = hashlib.sha256(json.dumps(article.text, ensure_ascii=False).encode("utf-8"))

    assert snap(body, DEV_URL).content_sha256 == expected.hexdigest()


def test_share_buttons_do_not_change_the_wordpress_content_hash() -> None:
    """Session 5c: adding or changing a share widget is not a content change."""
    plain = b'<html><body><div class="entry-content"><p>The post.</p></div></body></html>'
    shared = (
        b'<html><body><div class="entry-content"><p>The post.</p>'
        b'<div class="sharedaddy"><a href="https://www.facebook.com/sharer.php">Share</a></div>'
        b"</div></body></html>"
    )

    first = build_snapshot(receipt_for(plain), plain, site=SiteType.WORDPRESS)
    second = build_snapshot(receipt_for(shared), shared, site=SiteType.WORDPRESS)

    assert first.content_sha256 == second.content_sha256
    assert first.extractor_version == "2+n5"


# Frame normalization version 3 (Session 6e): hidden input values and comments

_FORM_PAGE = """<!doctype html>
<html lang="en">
<head><title>A synthetic post</title></head>
<body>
<header><a href="/">Example Blog</a></header>
<div class="entry-content"><p>The article text.</p></div>
<form id="commentform" action="/wp-comments-post.php" method="post">
<label for="comment">Comment</label>
<textarea id="comment" name="comment"></textarea>
<input type="hidden" name="comment_post_ID" value="42" id="comment_post_ID">
<input type="hidden" id="akismet_comment_nonce" name="akismet_comment_nonce" value="0a1b2c3d4e">
<input type="hidden" id="ak_js_1" name="ak_js" value="229">
<input type="submit" name="submit" value="Post Comment">
</form>
<form action="/accounts/login/" method="post">
<input type="hidden" name="csrfmiddlewaretoken" value="QUFBQUFBQUFBQUFBQUFBQQ">
<input type="text" name="username" value="">
</form>
<form action="/session" method="post">
<input type="HIDDEN" name="authenticity_token" value="cmFpbHMtdG9rZW4tYWFh">
<input type="Hidden" name="return_to" value="/posts/1?ref=aaaa">
</form>
<footer><p>Footer text.</p></footer>
</body>
</html>
"""
"""A synthetic page with a WordPress-shaped comment form, a Django-shaped login
form, and a Rails-shaped form, each with hidden inputs."""


def form_snap(page: str) -> Snapshot:
    """Snapshot a form page, declared WordPress, so the forms are in the frame.

    :param page: The page.
    :return: The snapshot.
    """
    return snap(page.encode("utf-8"), WORDPRESS_URL, SiteType.WORDPRESS)


def form_edit(old: str, new: str) -> Snapshot:
    """Snapshot the form page with one exact edit.

    :param old: Text that occurs exactly once.
    :param new: Its replacement.
    :return: The snapshot.
    """
    assert _FORM_PAGE.count(old) == 1, old
    return form_snap(_FORM_PAGE.replace(old, new))


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('name="ak_js" value="229"', 'name="ak_js" value="169"'),
        ('value="0a1b2c3d4e"', 'value="9f8e7d6c5b"'),
        ('name="comment_post_ID" value="42"', 'name="comment_post_ID" value="43"'),
        ('value="QUFBQUFBQUFBQUFBQUFBQQ"', 'value="WldaWldaWldaWldaWlda"'),
        ('value="cmFpbHMtdG9rZW4tYWFh"', 'value="b3RoZXI"'),
        ('value="/posts/1?ref=aaaa"', 'value="/posts/1?ref=bbbb"'),
    ],
    ids=[
        "wordpress-anti-spam",
        "wordpress-nonce",
        "wordpress-post-id",
        "django-csrf",
        "rails-token",
        "uppercase-type",
    ],
)
def test_a_hidden_inputs_value_does_not_move_the_frame(old: str, new: str) -> None:
    """Hidden input values are per-request tokens on most sites; the name is kept."""
    assert moved(form_snap(_FORM_PAGE), form_edit(old, new)) == set()


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("<footer>", "<!-- Page cached on 2026-11-05 08:31:12 --><footer>"),
        ("<footer>", "<!--[if lt IE 9]><p>Old browser</p><![endif]--><footer>"),
        ("</html>", "</html>\n<!-- generated in 0.31 seconds -->"),
    ],
    ids=["comment", "conditional-comment", "after-html"],
)
def test_an_html_comment_does_not_move_the_frame(old: str, new: str) -> None:
    """Comments are never rendered, wherever they are."""
    assert moved(form_snap(_FORM_PAGE), form_edit(old, new)) == set()


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('name="ak_js"', 'name="ak_js_v2"'),
        ('name="username" value=""', 'name="username" value="someone"'),
        ("<p>Footer text.</p>", "<p>New footer text.</p>"),
        (
            '<input type="hidden" name="comment_post_ID"',
            '<input type="text" name="comment_post_ID"',
        ),
    ],
    ids=["hidden-name", "visible-value", "frame-text", "hidden-becomes-visible"],
)
def test_what_is_still_a_frame_change(old: str, new: str) -> None:
    """A hidden input's name, a visible input's value, and rendered text still count."""
    assert moved(form_snap(_FORM_PAGE), form_edit(old, new)) == {"frame"}


# Normalization version 4 (Session 8): DEV's render timestamps

DEV_RENDER_URL = "https://dev.to/example-author/a-synthetic-post-1a2b"
RENDER_FIELDS = ("meta:name:head-cached-at", "meta:name:last-updated")


def dev_snap(body: bytes) -> Snapshot:
    """Snapshot a DEV render, chosen by host.

    :param body: The body.
    :return: The snapshot.
    """
    return snap(body, DEV_RENDER_URL)


def test_two_dev_renders_differing_only_in_their_timestamps_hash_the_same() -> None:
    """C-2c: head-cached-at and last-updated say when DEV rendered the page, not what it says."""
    a, b = fixture("dev-render-a"), fixture("dev-render-b")
    assert a != b

    assert moved(dev_snap(a), dev_snap(b)) == set()


def test_the_render_timestamps_are_recorded_but_not_hashed() -> None:
    """They stay on the snapshot, marked as left out of head_sha256."""
    snapshot = dev_snap(fixture("dev-render-a"))

    assert snapshot.unhashed_head_fields == (
        ("meta:name:head-cached-at", "1793000000"),
        ("meta:name:last-updated", "2026-10-27 12:00:00 UTC"),
    )
    assert snapshot.head_fields is not None
    names = {name for name, _ in snapshot.head_fields}
    assert not names & set(RENDER_FIELDS)
    assert "meta:name:comment-textarea-script" in names
    assert snapshot.head_sha256 == head_hash(snapshot.head_fields)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        (
            'content="A hand-written page that imitates a DEV article, for Cernis\'s tests."',
            'content="Another description."',
        ),
        (
            '<meta property="og:title" content="A Synthetic Post About Fixtures">',
            '<meta property="og:title" content="A Renamed Post">',
        ),
        (
            '<link rel="canonical" href="https://blog.example.com/',
            '<link rel="canonical" href="https://blog.example.org/',
        ),
        ("CommentTextArea-5a6b7c8d9e0f1a2b.js", "CommentTextArea-0f1e2d3c4b5a6978.js"),
    ],
    ids=["description", "og-title", "canonical", "comment-textarea-script"],
)
def test_every_other_dev_head_field_still_moves_the_head_hash(old: str, new: str) -> None:
    """The rule names two fields; a new comment script, for one, is still a change."""
    base = fixture("dev-render-a")

    assert moved(dev_snap(base), dev_snap(edited("dev-render-a", old, new))) == {"head"}


def test_a_comments_timestamp_that_is_not_the_render_time_still_moves_the_frame() -> None:
    """Only the render timestamps' own values are normalized in the frame, nowhere else."""
    base = fixture("dev-render-a")
    changed = edited(
        "dev-render-a",
        'data-updated-at="2026-10-27 12:00:00 UTC"',
        'data-updated-at="2026-10-26 09:00:00 UTC"',
    )

    assert moved(dev_snap(base), dev_snap(changed)) == {"frame"}


def test_the_render_timestamps_are_hashed_on_a_page_that_is_not_dev() -> None:
    """The rule is DEV's only: on a WordPress page these meta tags are ordinary head fields."""
    page = fixture("dev-render-a")
    other = fixture("dev-render-b")

    first = snap(page, WORDPRESS_URL, SiteType.WORDPRESS)
    second = snap(other, WORDPRESS_URL, SiteType.WORDPRESS)

    assert first.unhashed_head_fields == ()
    assert {"head", "frame"} <= moved(first, second)


@pytest.mark.parametrize(
    "fields",
    [
        (("meta:name:last-updated", "b"), ("meta:name:head-cached-at", "a")),
        (("meta:name:last-updated",),),
        [("meta:name:last-updated", "a")],
        (("title", "A Synthetic Post About Fixtures - DEV Community"),),
    ],
    ids=["unsorted", "short-pair", "list", "also-hashed"],
)
def test_malformed_unhashed_head_fields_are_refused(fields: object) -> None:
    """Sorted pairs of text in a tuple, none of them also a hashed head field."""
    snapshot = dev_snap(fixture("dev-render-a"))

    with pytest.raises(ModelError, match="unhashed_head_fields"):
        dataclasses.replace(snapshot, unhashed_head_fields=fields)  # type: ignore[arg-type]


def test_a_hidden_input_keeps_its_name_and_loses_its_value() -> None:
    """The token itself: the element and its name, no value attribute."""
    tree = LexborHTMLParser(_FORM_PAGE)
    tokens = _frame_tokens(tree, None)

    (ak_js,) = [
        t for t in tokens if t[0] == "open" and isinstance(t[2], list) and ["name", "ak_js"] in t[2]
    ]
    assert ak_js == ["open", "input", [["id", "ak_js_1"], ["name", "ak_js"], ["type", "hidden"]]]
