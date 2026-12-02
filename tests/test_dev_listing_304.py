"""Tests for the DEV listing under a warm cache (Session 14b): a 304 is the cached listing.

A loopback server stands in for DEV's API in the source-level tests (on
127.0.0.1, as ``test_fetch_localhost.py`` does): it answers 200 with an
``ETag``, then 304 to a request that names it. The CLI test scripts the same
answers on the real fetcher, since ``pairs`` refuses ``--allow-loopback``
with a URL source. The article URLs are
on dev.to, as DEV's API gives them, and are never fetched by the listing.
"""

import json
import threading
from collections.abc import Iterator
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar

import httpx
import pytest
from fetch_support import FIXED_NOW, FakeResolver, Site, respond
from test_sources import answer, api, article, scripted

from cernis import cli, sources
from cernis.audit import RunFetches
from cernis.cli import main
from cernis.fetch import FetchConfig, Fetcher
from cernis.model import Receipt

USER = "example_author"
COPY = "https://dev.to/example-author/a-synthetic-post-1a2b"
ORIGINAL = "https://blog.example.com/2026/10/a-synthetic-post/"
LISTING = json.dumps(
    [
        {
            "type_of": "article",
            "title": "A synthetic post",
            "url": COPY,
            "canonical_url": ORIGINAL,
            "published_at": "2026-10-01T00:00:00Z",
        },
        {
            "type_of": "article",
            "title": "solo",
            "url": "https://dev.to/example-author/solo",
            "canonical_url": "https://dev.to/example-author/solo",
            "published_at": "2026-10-01T00:00:00Z",
        },
    ]
).encode()
ETAG = '"listing-v1"'


class _Api(BaseHTTPRequestHandler):
    """DEV's articles API for one user: 200 with an ETag, 304 when the request names it."""

    seen: ClassVar[list[tuple[str, str | None, int]]] = []

    def do_GET(self) -> None:
        """Answer one GET."""
        conditional = self.headers.get("If-None-Match")
        if not self.path.startswith("/api/articles"):
            _Api.seen.append((self.path, conditional, 404))
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
        elif conditional == ETAG:
            _Api.seen.append((self.path, conditional, 304))
            self.send_response(304)
            self.send_header("ETag", ETAG)
            self.end_headers()
        else:
            _Api.seen.append((self.path, conditional, 200))
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("ETag", ETAG)
            self.send_header("Content-Length", str(len(LISTING)))
            self.end_headers()
            self.wfile.write(LISTING)

    def log_message(self, format: str, *args: object) -> None:
        """Keep the test output quiet.

        :param format: The message format.
        :param *args: The message arguments.
        """


@pytest.fixture
def dev_api(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    """Serve the API on a free loopback port, and point Cernis's DEV source at it.

    :param monkeypatch: Used to replace the API's address.
    :yield: The API's address.
    """
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Api)
    httpd.daemon_threads = True
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    address = f"http://127.0.0.1:{httpd.server_address[1]}/api/articles"
    monkeypatch.setattr(sources, "DEV_API", address)
    _Api.seen.clear()
    yield address
    httpd.shutdown()
    httpd.server_close()


def listing_once(cache: Path) -> tuple[sources.Listing, list[Receipt]]:
    """List the user's articles once, through the real transport, with a cache.

    :param cache: The cache directory, shared between runs.
    :return: The listing, and the run's receipts.
    """
    config = replace(FetchConfig(cache_dir=cache, allow_loopback=True))
    with Fetcher(config, sleep=lambda seconds: None, now=lambda: FIXED_NOW) as fetcher:
        fetches = RunFetches(fetcher)
        return sources.from_dev_user(fetches, USER), list(fetches.receipts.values())


def test_the_cli_lists_the_pairs_again_when_the_listing_answers_304(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The reported bug, through the CLI: the second run's listing is a 304, and still lists.

    ``pairs`` refuses ``--allow-loopback`` with a URL source (a safety rule), so
    this test scripts DEV's API on the real fetcher and cache instead of a
    socket: 200 with an ``ETag``, then 304 to a request that names it.
    """
    seen: list[int] = []
    url = api(1, 100, USER)

    def handler(request: httpx.Request) -> httpx.Response:
        """Answer the API as the loopback server does, and robots.txt with 404.

        :param request: The request.
        :return: The response.
        """
        if str(request.url) != url:
            return respond(404)(request)
        if request.headers.get("if-none-match") == ETAG:
            seen.append(304)
            return respond(304, b"", {"etag": ETAG})(request)
        seen.append(200)
        return respond(200, LISTING, {"etag": ETAG, "content-type": "application/json"})(request)

    def build(config: FetchConfig) -> Fetcher:
        """Build the real fetcher on the scripted transport.

        :param config: The CLI's configuration.
        :return: The fetcher.
        """
        return Fetcher(
            config,
            transport=httpx.MockTransport(handler),
            sleep=lambda seconds: None,
            now=lambda: FIXED_NOW,
            resolver=FakeResolver(),
        )

    monkeypatch.setattr(cli, "Fetcher", build)
    argv = ["pairs", "--from-dev-user", USER, "--list-only", "--cache-dir", str(tmp_path / "c")]

    assert main(argv) == 0
    first = capsys.readouterr().out
    assert main(argv) == 0
    second = capsys.readouterr().out

    assert seen == [200, 304]
    assert f"original {ORIGINAL}; copy {COPY}" in first
    assert f"original {ORIGINAL}; copy {COPY}" in second
    assert "the listing stops here" not in second


def test_a_304_listing_is_the_cached_body_and_its_receipt_says_so(
    dev_api: str, tmp_path: Path
) -> None:
    """Same articles; the receipt records the 304 and the cached body's hash; a note says why."""
    first, before = listing_once(tmp_path / "cache")
    second, after = listing_once(tmp_path / "cache")

    assert second.articles == first.articles
    (one,) = [r for r in before if r.requested_url.startswith(dev_api)]
    (two,) = [r for r in after if r.requested_url.startswith(dev_api)]
    assert (one.status_code, two.status_code) == (200, 304)
    assert two.body_sha256 == one.body_sha256
    notes = [n.note for n in second.source.notes if n.url.startswith(dev_api)]
    assert notes == [
        f"answered 304: Cernis used its cached copy of this page (SHA-256 {one.body_sha256})"
    ]


def test_validators_without_a_body_mean_an_unconditional_request(
    dev_api: str, tmp_path: Path
) -> None:
    """A cache entry whose body is gone is not used: the request names no ETag, and gets 200."""
    cache = tmp_path / "cache"
    first, _ = listing_once(cache)
    for body in (cache / "bodies").iterdir():
        body.unlink()

    second, _ = listing_once(cache)

    api_requests = [(c, s) for path, c, s in _Api.seen if path.startswith("/api/articles")]
    assert api_requests == [(None, 200), (None, 200)]
    assert second.articles == first.articles


# Nothing to audit, said with why


def test_nothing_to_audit_says_what_the_listing_held(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Articles listed, not cross-posted, canonicals no [[site]] covers, and --list-only."""
    site = Site()
    site.add(api(1, 100, USER), answer([article("one"), article("two")]))
    scripted(monkeypatch, site)
    pair_map = tmp_path / "map.toml"
    pair_map.write_text(
        'format = 1\n[[site]]\nprefix = "https://blog.example.com/"\ntype = "wordpress"\n',
        encoding="utf-8",
    )

    code = main(
        [
            "pairs",
            "--from-dev-user",
            USER,
            "--map",
            str(pair_map),
            "--cache-dir",
            str(tmp_path / "c"),
            "--store",
            str(tmp_path / "s"),
        ]
    )

    err = " ".join(capsys.readouterr().err.split())
    assert code == 2
    assert "nothing to audit" in err
    assert "2 articles listed" in err
    assert "2 not cross-posted" in err
    assert "0 cross-posted to a canonical no [[site]] in the map covers" in err
    assert f"cernis pairs --from-dev-user {USER} --list-only" in err


def test_nothing_to_audit_says_where_the_listing_stopped(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A listing cut short names why, the way the 304 bug's would have."""
    site = Site()
    site.add(api(1, 100, USER), respond(500, b"", {"content-type": "text/plain"}))
    scripted(monkeypatch, site)

    code = main(
        [
            "pairs",
            "--from-dev-user",
            USER,
            "--cache-dir",
            str(tmp_path / "c"),
            "--store",
            str(tmp_path / "s"),
        ]
    )

    err = " ".join(capsys.readouterr().err.split())
    assert code == 2
    assert "0 articles listed" in err
    assert "the listing stopped early" in err
    assert "500" in err
    assert "no map was given" in err
