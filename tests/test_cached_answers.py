"""Tests for cached answers (Session 14b): a 304 gives checks the cached status and headers.

The receipt records the ``304``; what a check reads is the answer the ``304``
validated, as the first run saw it. A local site on 127.0.0.1 (the network
guard allows loopback only, as ``test_fetch_localhost.py`` uses it) is
audited twice with one cache, and every check's findings must match.
"""

import hashlib
import json
import threading
from collections.abc import Iterator
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import ClassVar

import httpx
import pytest
from fetch_support import FIXED_NOW, FakeResolver, respond

from cernis.checks import epitext, llms_txt, peritext
from cernis.checks.registry import CheckSpec, check
from cernis.cli import main
from cernis.fetch import FetchConfig, Fetcher, FetchResult
from cernis.fetch.cache import Cache
from cernis.parse import snapshot


class _Site(BaseHTTPRequestHandler):
    """A small site that sends an ETag on every answer and 304 to a request naming it."""

    bodies: ClassVar[dict[str, tuple[dict[str, str], bytes]]] = {}
    seen: ClassVar[list[tuple[str, int]]] = []

    def do_GET(self) -> None:
        """Answer one GET."""
        found = _Site.bodies.get(self.path)
        if found is None:
            _Site.seen.append((self.path, 404))
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        headers, body = found
        tag = '"' + hashlib.sha256(body).hexdigest()[:16] + '"'
        if self.headers.get("If-None-Match") == tag:
            # A 304 repeats no Content-Type and no X-Robots-Tag, as servers commonly do.
            _Site.seen.append((self.path, 304))
            self.send_response(304)
            self.send_header("ETag", tag)
            self.end_headers()
            return
        _Site.seen.append((self.path, 200))
        self.send_response(200)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("ETag", tag)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        """Keep the test output quiet.

        :param format: The message format.
        :param *args: The message arguments.
        """


@pytest.fixture
def site() -> Iterator[str]:
    """Serve the site on a free loopback port.

    :yield: Its base URL.
    """
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Site)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    page = f"{base}/blog/a/"
    html = "text/html; charset=utf-8"
    _Site.seen.clear()
    _Site.bodies.clear()
    _Site.bodies.update(
        {
            "/robots.txt": (
                {"Content-Type": "text/plain"},
                f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n".encode(),
            ),
            "/sitemap.xml": (
                {"Content-Type": "application/xml"},
                (
                    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                    f"<url><loc>{page}</loc></url></urlset>"
                ).encode(),
            ),
            "/llms.txt": ({"Content-Type": "text/plain"}, b"# A site\n\nAbout it.\n"),
            # The charset is only in the header, and the page asks not to be archived
            # only in a header: both are lost if a 304's own headers are read.
            "/blog/a/": (
                {"Content-Type": "text/html; charset=iso-8859-1", "X-Robots-Tag": "noarchive"},
                (
                    "<!doctype html><html lang='en'><head><title>Caf\xe9 notes</title>"
                    f"<link rel='canonical' href='{page}'>"
                    f"<meta property='og:image' content='{base}/img.png'></head>"
                    "<body><article><p>Un caf\xe9.</p>"
                    f"<a href='{base}/blog/b/'>b</a></article></body></html>"
                ).encode("iso-8859-1"),
            ),
            "/blog/b/": ({"Content-Type": html}, b"<title>B</title>"),
            "/img.png": ({"Content-Type": "image/png"}, b"PNG"),
        }
    )
    yield base
    httpd.shutdown()
    httpd.server_close()


def run(base: str, tmp_path: Path, number: int) -> dict[str, object]:
    """Audit the site's page once, with the test's one cache and one store.

    :param base: The site's base URL.
    :param tmp_path: The test's directory.
    :param number: Which run, for the report's file name.
    :return: The JSON report.
    """
    out = tmp_path / f"run{number}.json"
    argv = ["audit", f"{base}/blog/a/", "--site-type", "owned", "--allow-loopback"]
    argv += ["--format", "json", "--cache-dir", str(tmp_path / "cache")]
    argv += ["--store", str(tmp_path / "store"), "--output", str(out)]
    assert main(argv) == 0
    report: dict[str, object] = json.loads(out.read_text(encoding="utf-8"))
    return report


def findings(report: dict[str, object]) -> dict[str, tuple[object, ...]]:
    """Index a report's findings by key, everything but the receipt ids they cite.

    :param report: The JSON report.
    :return: Each finding's content, by key.
    """
    shown: dict[str, tuple[object, ...]] = {}
    for f in report["findings"]:  # type: ignore[attr-defined]
        evidence = tuple((e["location"], e["observed"], e["searched_for"]) for e in f["evidence"])
        shown[f["key"]] = (
            f["check_id"],
            f["check_version"],
            f["status"],
            f["actor"],
            f["defect"],
            f["target"],
            f["summary"],
            f["reason_code"],
            f["question"],
            evidence,
        )
    return shown


def test_every_check_reports_the_same_findings_on_a_cached_second_run(
    site: str, tmp_path: Path
) -> None:
    """The second run's conditional requests get 304s; no finding of any check differs."""
    first = run(site, tmp_path, 1)
    _Site.seen.clear()
    second = run(site, tmp_path, 2)

    revalidated = {path for path, status in _Site.seen if status == 304}
    assert {"/robots.txt", "/blog/a/", "/sitemap.xml", "/llms.txt"} <= revalidated
    one, two = findings(first), findings(second)
    assert sorted(one) == sorted(two)
    for key in one:
        assert one[key] == two[key], one[key][0]


def test_diff_of_two_cached_runs_of_an_unchanged_site_shows_no_change(
    site: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Cernis diff: no page change and no finding change between the two runs."""
    run(site, tmp_path, 1)
    run(site, tmp_path, 2)
    capsys.readouterr()

    code = main(["diff", f"{site}/blog/a/", "--store", str(tmp_path / "store"), "--format", "json"])

    diff = json.loads(capsys.readouterr().out)
    assert code == 0
    assert diff["page_change"] is None
    assert diff["finding_changes"] == []


# The cache and the fetcher


def test_the_cache_keeps_the_status_and_the_recorded_headers(tmp_path: Path) -> None:
    """An entry holds the original status and headers beside its body and validators."""
    cache = Cache(tmp_path)
    url = "https://blog.example.com/a/"
    headers = (("content-type", "text/html; charset=iso-8859-1"), ("x-robots-tag", "noarchive"))

    cache.store(url, etag='"v1"', last_modified=None, body=b"<p>x</p>", status=200, headers=headers)

    entry = cache.lookup(url)
    assert entry is not None
    assert (entry.status, entry.headers) == (200, headers)


def test_an_entry_from_before_is_no_cache(tmp_path: Path) -> None:
    """An entry without a status and headers (written before Session 14b) is never used."""
    cache = Cache(tmp_path)
    url = "https://blog.example.com/a/"
    cache.store(url, etag='"v1"', last_modified=None, body=b"<p>x</p>", status=200, headers=())
    (entry_file,) = [p for p in tmp_path.rglob("*.json") if p.parent.name != "bodies"]
    record = json.loads(entry_file.read_text(encoding="utf-8"))
    del record["status"], record["headers"]
    entry_file.write_text(json.dumps(record), encoding="utf-8")

    assert cache.lookup(url) is None


def scripted_fetcher(tmp_path: Path, seen: list[str | None]) -> Fetcher:
    """Build a fetcher whose page answers 200 with an ETag, then 304 to a request naming it.

    :param tmp_path: The cache directory.
    :param seen: Where each page request's If-None-Match is recorded.
    :return: The fetcher.
    """
    page = "https://blog.example.com/a/"

    def handler(request: httpx.Request) -> httpx.Response:
        """Answer robots.txt with 404, and the page.

        :param request: The request.
        :return: The response.
        """
        if str(request.url) != page:
            return respond(404)(request)
        seen.append(request.headers.get("if-none-match"))
        if request.headers.get("if-none-match") == '"v1"':
            return respond(304, b"", {"etag": '"v1"'})(request)
        headers = {"etag": '"v1"', "content-type": "text/html", "x-robots-tag": "noarchive"}
        return respond(200, b"<title>A</title>", headers)(request)

    return Fetcher(
        FetchConfig(cache_dir=tmp_path),
        transport=httpx.MockTransport(handler),
        sleep=lambda seconds: None,
        now=lambda: FIXED_NOW,
        resolver=FakeResolver(),
    )


def test_a_304_answer_is_the_cached_status_and_headers_while_the_receipt_says_304(
    tmp_path: Path,
) -> None:
    """The receipt keeps the 304; the answer checks read is the 200 it validated."""
    seen: list[str | None] = []
    page = "https://blog.example.com/a/"
    with scripted_fetcher(tmp_path, seen) as fetcher:
        first = fetcher.fetch(page)
    with scripted_fetcher(tmp_path, seen) as fetcher:
        second = fetcher.fetch(page)

    assert seen == [None, '"v1"']
    assert second.final is not None
    assert second.answer is not None
    assert second.final.status_code == 304
    assert second.final.header("x-robots-tag") is None
    assert second.answer.status_code == 200
    assert second.answer.header("x-robots-tag") == "noarchive"
    assert second.answer.header("content-type") == "text/html"
    assert second.answer.id == second.final.id
    assert second.body == first.body
    assert first.answer == first.final


def test_an_old_entry_means_an_unconditional_request(tmp_path: Path) -> None:
    """With an entry from before, the next request names no ETag and gets 200. No migration."""
    seen: list[str | None] = []
    page = "https://blog.example.com/a/"
    with scripted_fetcher(tmp_path, seen) as fetcher:
        fetcher.fetch(page)
    for entry_file in tmp_path.rglob("*.json"):
        record = json.loads(entry_file.read_text(encoding="utf-8"))
        if record.get("url") == page:
            del record["status"], record["headers"]
            entry_file.write_text(json.dumps(record), encoding="utf-8")
    with scripted_fetcher(tmp_path, seen) as fetcher:
        again = fetcher.fetch(page)

    assert seen == [None, None]
    assert again.final is not None
    assert again.final.status_code == 200


def test_the_checks_that_read_a_304_moved_versions() -> None:
    """epi.canonical.resolves 3 to 4, epi.llms_txt 2 to 3, peri.robots.directives 3 to 4."""
    assert check("epi.canonical.resolves").version == "4"
    assert check("epi.llms_txt").version == "3"
    assert check("peri.robots.directives").version == "4"


def test_history_calls_the_charset_change_a_checker_change(
    site: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """An old cached run (the 304's headers, normalization 4) against a new one: CHECKER.

    The charset fix changes what every page check reads on a cached run, so the
    normalization version moved, and with it every extractor's recorded version.
    """
    run(site, tmp_path, 1)
    with monkeypatch.context() as old:
        # The build before the fix: the 304's own headers, normalization 4, and
        # the three checks at their earlier versions.
        old.setattr(FetchResult, "answer", property(lambda self: self.final))
        old.setattr(snapshot, "NORMALIZATION_VERSION", "4")
        for module in (llms_txt, epitext, peritext):
            old.setattr(module, "check", earlier)
        before = run(site, tmp_path, 2)
    after = run(site, tmp_path, 3)
    capsys.readouterr()
    ids = [report["run"]["id"] for report in (before, after)]  # type: ignore[index]

    argv = ["diff", f"{site}/blog/a/", "--store", str(tmp_path / "store"), "--format", "json"]
    assert main([*argv, "--from", ids[0], "--to", ids[1]]) == 0
    diff = json.loads(capsys.readouterr().out)

    assert diff["page_change"]["class"] == "CHECKER"
    title = [c for c in diff["finding_changes"] if c["check_id"] == "peri.title"]
    assert title
    assert {c["cause"] for c in diff["finding_changes"]} == {"CHECKER"}


EARLIER = {"epi.canonical.resolves": "3", "epi.llms_txt": "2", "peri.robots.directives": "3"}
"""The three checks' versions before Session 14b's cached-answer fix."""


def earlier(check_id: str) -> CheckSpec:
    """Look up a check as the build before the fix registered it.

    :param check_id: The check.
    :return: Its spec, at its earlier version for the three that moved.
    """
    spec = check(check_id)
    return replace(spec, version=EARLIER.get(check_id, spec.version))


def test_the_normalization_version_moved() -> None:
    """Session 14b: a page answered 304 is decoded with the cached Content-Type's charset."""
    assert snapshot.NORMALIZATION_VERSION == "5"
