"""Tests for the C-1b and C-7 sampler (cernis.sample) and ``cernis sample dev-crossposts``.

Every feed page here is synthetic: hand-written article records with only
the fields the sampler reads, on example hosts and made-up usernames.
"""

import json
from collections.abc import Callable
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import httpx
import pytest
from fetch_support import FakeTime, Site, make_fetcher, respond

from cernis import cli
from cernis.cli import main
from cernis.fetch import FetchConfig, Fetcher
from cernis.pairs import load_pair_map
from cernis.sample import LATEST_API, Sample, SampleError, sample_dev_crossposts, write_map

JSON = {"content-type": "application/json"}
Answer = Callable[[httpx.Request], httpx.Response]
DAY = date(2026, 11, 30)
AFTER = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
"""A moment after the sample day has ended."""


def feed(page: int, per_page: int = 3) -> str:
    """Name one page of DEV's latest-articles feed.

    :param page: The page number.
    :param per_page: The page size.
    :return: The URL.
    """
    return f"{LATEST_API}?page={page}&per_page={per_page}"


def item(
    slug: str,
    published: str,
    *,
    user: str | None = "writer",
    canonical: str | None = "https://blog.example.com/{slug}/",
    has_canonical: bool = True,
) -> dict[str, Any]:
    """Write one article as the feed lists it (the fields the sampler reads).

    :param slug: The article's slug.
    :param published: Its ``published_at``.
    :param user: Its author's username, or ``None`` for no ``user`` object.
    :param canonical: Its ``canonical_url`` (``{slug}`` is filled in), or ``None``.
    :param has_canonical: Whether the key is present at all.
    :return: The record.
    """
    url = f"https://dev.to/{user or 'someone'}/{slug}"
    record: dict[str, Any] = {"type_of": "article", "url": url, "published_at": published}
    if user is not None:
        record["user"] = {"username": user}
    if has_canonical:
        record["canonical_url"] = canonical.format(slug=slug) if canonical else canonical
    return record


def page(*items: dict[str, Any]) -> Answer:
    """Answer with a feed page.

    :param *items: The records.
    :return: The reply.
    """
    return respond(200, json.dumps(list(items)).encode(), JSON)


def older(slug: str = "old") -> dict[str, Any]:
    """Write an article from the day before the sample day, which ends the read.

    :param slug: The slug.
    :return: The record.
    """
    return item(slug, "2026-11-29T23:59:59Z", user="earlier")


def run(
    site: Site,
    tmp_path: Path,
    *,
    limit: int = 25,
    max_pages: int = 50,
    now: datetime = AFTER,
) -> Sample:
    """Sample a scripted feed with three articles per page, excluding the user "owner".

    :param site: The scripted web.
    :param tmp_path: The cache directory.
    :param limit: The most pairs.
    :param max_pages: The most pages.
    :param now: The current time.
    :return: The sample.
    """
    fetcher = make_fetcher(site, tmp_path, min_interval=0)
    with fetcher:
        return sample_dev_crossposts(
            fetcher.fetch,
            day=DAY,
            now=now,
            limit=limit,
            exclude=("owner",),
            page_size=3,
            max_pages=max_pages,
        )


def test_the_day_is_its_utc_day_and_the_read_stops_after_it(tmp_path: Path) -> None:
    """Only published_at on 2026-11-30 in UTC counts; the page past the day is read whole."""
    site = Site()
    site.add(
        feed(1),
        page(
            item("tomorrow", "2026-12-01T00:00:00Z", user="a"),
            item("last-second", "2026-11-30T23:59:59Z", user="b"),
            item("offset", "2026-12-01T01:00:00+02:00", user="c"),
        ),
    )
    site.add(
        feed(2),
        page(
            item("first-second", "2026-11-30T00:00:00Z", user="d"),
            older(),
            item("west", "2026-11-29T23:30:00-05:00", user="e"),
        ),
    )
    site.add(feed(3), page(older("never-read")))

    sample = run(site, tmp_path)

    assert sample.counts.articles_on_day == 4
    assert [p.copy.rsplit("/", 1)[1] for p in sample.pairs] == [
        "last-second",
        "offset",
        "first-second",
        "west",
    ]
    assert sample.counts.out_of_order == 1
    assert feed(3) not in site.urls()
    assert sample.counts.pages_read == 2


def test_one_article_per_author_the_first_the_feed_returns(tmp_path: Path) -> None:
    """A second qualifying article by the same author is counted, not paired."""
    site = Site()
    site.add(
        feed(1),
        page(
            item("newer", "2026-11-30T20:00:00Z", user="same"),
            item("older-same", "2026-11-30T10:00:00Z", user="same"),
            older(),
        ),
    )

    sample = run(site, tmp_path)

    assert [p.copy for p in sample.pairs] == ["https://dev.to/same/newer"]
    assert sample.counts.repeat_author == 1


def test_an_excluded_user_is_left_out_of_the_sample_but_counted_for_c7(tmp_path: Path) -> None:
    """The Owner's articles count toward the day, never toward the sample."""
    site = Site()
    site.add(
        feed(1),
        page(
            item("mine", "2026-11-30T20:00:00Z", user="Owner"),
            item("theirs", "2026-11-30T10:00:00Z", user="other"),
            older(),
        ),
    )

    sample = run(site, tmp_path)

    assert [p.copy for p in sample.pairs] == ["https://dev.to/other/theirs"]
    assert sample.counts.excluded_user == 1
    assert (sample.counts.articles_on_day, sample.counts.canonical_off_dev) == (2, 2)


@pytest.mark.parametrize(
    ("canonical", "off"),
    [
        ("https://dev.to/writer/{slug}", False),
        ("https://www.dev.to/writer/{slug}", False),
        ("https://DEV.to/writer/{slug}", False),
        ("https://community.dev.to/{slug}", False),
        ("https://notdev.to/{slug}", True),
        ("https://dev.to.example.com/{slug}", True),
        ("https://blog.example.com/{slug}/", True),
    ],
)
def test_a_canonical_is_on_dev_by_its_host(tmp_path: Path, canonical: str, off: bool) -> None:
    """dev.to and its subdomains are DEV; anything else is off DEV."""
    site = Site()
    site.add(feed(1), page(item("post", "2026-11-30T12:00:00Z", canonical=canonical), older()))

    sample = run(site, tmp_path)

    assert sample.counts.canonical_off_dev == int(off)
    assert sample.counts.canonical_on_dev == int(not off)
    assert len(sample.pairs) == int(off)


def test_a_missing_or_unusable_canonical_is_counted_apart(tmp_path: Path) -> None:
    """No canonical_url, a null one, an empty one, or one that is not a URL: not off DEV."""
    site = Site()
    site.add(
        feed(1),
        page(
            item("absent", "2026-11-30T12:00:00Z", user="a", has_canonical=False),
            item("null", "2026-11-30T11:00:00Z", user="b", canonical=None),
            item("empty", "2026-11-30T10:00:00Z", user="c", canonical=""),
        ),
    )
    site.add(
        feed(2),
        page(item("words", "2026-11-30T09:00:00Z", user="d", canonical="see my blog"), older()),
    )

    sample = run(site, tmp_path)

    assert sample.counts.articles_on_day == 4
    assert sample.counts.canonical_missing == 4
    assert (sample.counts.canonical_off_dev, sample.counts.canonical_on_dev) == (0, 0)
    assert sample.pairs == ()


def test_fewer_than_the_limit_is_what_there_is(tmp_path: Path) -> None:
    """Three qualifying articles give three pairs, and the count says so."""
    site = Site()
    site.add(
        feed(1),
        page(*(item(f"p{n}", f"2026-11-30T1{n}:00:00Z", user=f"u{n}") for n in range(3))),
    )
    site.add(feed(2), page(older()))

    sample = run(site, tmp_path)

    assert len(sample.pairs) == sample.counts.pairs == 3
    assert sample.counts.beyond_limit == 0


def test_the_limit_stops_the_sample_but_not_the_count(tmp_path: Path) -> None:
    """Past the limit, articles are still counted for C-7."""
    site = Site()
    site.add(
        feed(1),
        page(*(item(f"p{n}", f"2026-11-30T1{n}:00:00Z", user=f"u{n}") for n in range(3))),
    )
    site.add(feed(2), page(older()))

    sample = run(site, tmp_path, limit=2)

    assert sample.counts.pairs == 2
    assert sample.counts.beyond_limit == 1
    assert sample.counts.articles_on_day == 3


def test_a_failed_page_stops_the_sample_with_no_result(tmp_path: Path) -> None:
    """A partial listing is never a count."""
    site = Site()
    site.add(
        feed(1), page(*(item(f"p{n}", "2026-11-30T12:00:00Z", user=f"u{n}") for n in range(3)))
    )
    site.add(feed(2), respond(500))

    with pytest.raises(SampleError, match=r"page=2&per_page=3.*500"):
        run(site, tmp_path)


def test_a_page_that_is_not_a_json_array_stops_the_sample(tmp_path: Path) -> None:
    """An error object is not an empty page."""
    site = Site()
    site.add(feed(1), respond(200, b'{"error": "rate limited"}', JSON))

    with pytest.raises(SampleError, match="not a JSON array"):
        run(site, tmp_path)


def test_an_article_with_no_readable_date_stops_the_sample(tmp_path: Path) -> None:
    """Whether it is on the day cannot be told, so the count cannot be complete."""
    site = Site()
    site.add(feed(1), page(item("undated", "yesterday-ish"), older()))

    with pytest.raises(SampleError, match="published_at"):
        run(site, tmp_path)


def test_the_end_of_the_feed_ends_the_read(tmp_path: Path) -> None:
    """A short page means there is nothing older to read."""
    site = Site()
    site.add(feed(1), page(item("only", "2026-11-30T12:00:00Z")))

    sample = run(site, tmp_path)

    assert (sample.counts.pages_read, sample.counts.articles_on_day) == (1, 1)


def test_the_page_cap_without_passing_the_day_is_an_error(tmp_path: Path) -> None:
    """Never a count from a read that did not reach the day's start."""
    site = Site()
    for number in (1, 2):
        site.add(
            feed(number),
            page(
                *(
                    item(f"p{number}{n}", "2026-11-30T12:00:00Z", user=f"u{number}{n}")
                    for n in range(3)
                )
            ),
        )

    with pytest.raises(SampleError, match="2 pages"):
        run(site, tmp_path, max_pages=2)


def test_a_repeated_article_is_counted_once(tmp_path: Path) -> None:
    """A new post shifts the feed, so the next page can repeat the last article."""
    site = Site()
    repeated = item("shifted", "2026-11-30T12:00:00Z", user="a")
    site.add(
        feed(1),
        page(
            item("x", "2026-11-30T14:00:00Z", user="b"),
            item("y", "2026-11-30T13:00:00Z", user="c"),
            repeated,
        ),
    )
    site.add(feed(2), page(repeated, older()))

    sample = run(site, tmp_path)

    assert sample.counts.articles_on_day == 3
    assert sample.counts.duplicates == 1


def test_a_day_that_has_not_ended_is_refused(tmp_path: Path) -> None:
    """A day still in progress cannot be counted whole."""
    with pytest.raises(SampleError, match="has not ended"):
        run(Site(), tmp_path, now=datetime(2026, 11, 30, 23, 0, tzinfo=UTC))


def test_feed_pages_are_paced_at_one_second_or_slower(tmp_path: Path) -> None:
    """The normal fetcher's pacing applies: at least a second between API requests."""
    time = FakeTime()
    stamps: list[float] = []

    def timed(reply: Answer) -> Answer:
        """Record when a feed page is requested.

        :param reply: The reply.
        :return: The reply, timed.
        """

        def answer(request: httpx.Request) -> httpx.Response:
            """Answer, noting the time.

            :param request: The request.
            :return: The response.
            """
            stamps.append(time.now)
            return reply(request)

        return answer

    site = Site()
    site.add(
        feed(1),
        timed(page(*(item(f"p{n}", "2026-11-30T12:00:00Z", user=f"u{n}") for n in range(3)))),
    )
    site.add(feed(2), timed(page(older())))
    fetcher = make_fetcher(site, tmp_path, time=time)

    with fetcher:
        sample_dev_crossposts(fetcher.fetch, day=DAY, page_size=3, now=AFTER)

    assert fetcher.config.min_interval >= 1.0
    assert len(stamps) == 2
    assert stamps[1] - stamps[0] >= 1.0


def test_the_map_is_a_pair_map_with_no_site_types(tmp_path: Path) -> None:
    """The map loads, names each pair, and declares nothing, so Cernis's own rules apply."""
    site = Site()
    site.add(
        feed(1),
        page(
            item("one", "2026-11-30T12:00:00Z", user="a"),
            item(
                "two",
                "2026-11-30T11:00:00Z",
                user="b",
                canonical='https://blog.example.com/"q"/{slug}',
            ),
            older(),
        ),
    )
    sample = run(site, tmp_path)
    path = tmp_path / "map.toml"

    write_map(sample, path)

    loaded = load_pair_map(path)
    assert [(p.original.url, p.copy.url) for p in loaded.pairs] == [
        ("https://blog.example.com/one/", "https://dev.to/a/one"),
        ('https://blog.example.com/"q"/two', "https://dev.to/b/two"),
    ]
    assert all(p.original.site is None and p.copy.site is None for p in loaded.pairs)
    assert loaded.sites == ()


def test_the_command_writes_the_map_and_counts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """``cernis sample dev-crossposts`` writes both files and prints counts, never names."""
    site = Site()
    site.add(
        f"{LATEST_API}?page=1&per_page=100",
        page(item("one", "2026-11-30T12:00:00Z", user="secretname"), older()),
    )
    _patch_fetcher(monkeypatch, site)
    out, counts = tmp_path / "map.toml", tmp_path / "counts.json"

    code = main(_command(tmp_path, out, counts))

    assert code == 0
    assert load_pair_map(out).pairs
    data = json.loads(counts.read_text(encoding="utf-8"))
    assert data["day"] == "2026-11-30"
    assert data["complete"] is True
    assert data["c7"]["articles_on_day"] == 1
    assert data["c1b"]["pairs"] == 1
    printed = capsys.readouterr()
    assert "secretname" not in printed.out + printed.err
    assert "secretname" not in counts.read_text(encoding="utf-8")


def test_the_command_writes_nothing_when_a_page_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A failed page is an error exit and no files."""
    site = Site()
    site.add(f"{LATEST_API}?page=1&per_page=100", respond(503))
    _patch_fetcher(monkeypatch, site)
    out, counts = tmp_path / "map.toml", tmp_path / "counts.json"

    code = main(_command(tmp_path, out, counts))

    assert code == 1
    assert not out.exists()
    assert not counts.exists()
    assert "incomplete" in capsys.readouterr().err


def _command(tmp_path: Path, out: Path, counts: Path) -> list[str]:
    """Build the command line for the sampler.

    :param tmp_path: The test's directory, for the cache.
    :param out: The map file.
    :param counts: The counts file.
    :return: The arguments.
    """
    return [
        "sample",
        "dev-crossposts",
        "--date",
        "2026-11-30",
        "--limit",
        "25",
        "--exclude-user",
        "kenwalger",
        "--output",
        str(out),
        "--counts",
        str(counts),
        "--cache-dir",
        str(tmp_path / "cache"),
    ]


def _patch_fetcher(monkeypatch: pytest.MonkeyPatch, site: Site) -> None:
    """Make the command's fetcher answer from a scripted web, at once, after the day.

    :param monkeypatch: The patcher.
    :param site: The scripted web.
    """

    def scripted(config: FetchConfig) -> Fetcher:
        """Build the scripted fetcher in place of the real one.

        :param config: The command's fetch configuration.
        :return: The fetcher.
        """
        return make_fetcher(site, config.cache_dir, min_interval=config.min_interval)

    monkeypatch.setattr(cli, "Fetcher", scripted)
    monkeypatch.setattr(cli, "_utc_now", lambda: AFTER)
