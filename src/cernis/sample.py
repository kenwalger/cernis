"""Sampling other authors' DEV cross-posts, for claims C-7 and C-1b (DESIGN.md section 8).

:func:`sample_dev_crossposts` reads DEV's latest-articles feed
(``https://dev.to/api/articles/latest``: "a list of articles ordered strictly
by descending publication date", Forem API v1 documentation, read
2026-12-01), page by page through the normal fetcher, so robots.txt is
respected and requests to dev.to are paced at the fetcher's
``min_interval`` (one second by default). It reads until a page holds an
article published before the sample day, or the feed ends. It never fetches
an article page.

- **C-7's counts:** every article the feed lists as published on the
  sample day (``published_at`` in UTC), split by its ``canonical_url``:
  off dev.to, on dev.to (the host, lowercased, is ``dev.to`` or ends in
  ``.dev.to``), or missing (absent, empty, or not an absolute http(s) URL).
- **C-1b's sample:** of those off dev.to, in feed order, one per author
  (the first the feed returns), the excluded users left out, up to the
  limit. Each is a pair: the canonical URL is the original, the DEV
  article the copy.

A page that fails, is not a JSON array, or lists an article whose date or
URL cannot be read stops the sample with :class:`SampleError`: a partial
count is never returned. So does a day that has not ended, and reading
``max_pages`` pages without reaching the day's start.
"""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

import httpx

from cernis.checks.epitext import unanswered
from cernis.fetch import FetchResult
from cernis.model import Actor
from cernis.urls import is_absolute_http_url

LATEST_API = "https://dev.to/api/articles/latest"
"""DEV's feed of published articles, newest first."""

PAGE_SIZE = 100
"""The articles asked for per feed page."""

MAX_PAGES = 200
"""The most feed pages one sample reads."""


class SampleError(RuntimeError):
    """Raised when the sample cannot be complete; nothing from it is usable."""


@dataclass(frozen=True, kw_only=True)
class SamplePair:
    """One sampled cross-post.

    :param original: The article's ``canonical_url``, off dev.to.
    :param copy: The DEV article's URL.
    """

    original: str
    copy: str


@dataclass(frozen=True, kw_only=True)
class SampleCounts:
    """What the feed held for the sample day.

    :param pages_read: Feed pages read.
    :param articles_listed: Distinct articles read, on any day.
    :param duplicates: Articles listed again on a later page (the feed
        shifts when an article is published during the read), counted once.
    :param out_of_order: Places where an article was published later than
        the one before it, against the feed's documented order.
    :param articles_on_day: Articles published on the sample day.
    :param canonical_off_dev: Of those, with a ``canonical_url`` off dev.to.
    :param canonical_on_dev: Of those, with a ``canonical_url`` on dev.to.
    :param canonical_missing: Of those, with none usable.
    :param excluded_user: Off-dev.to articles by an excluded user.
    :param no_username: Off-dev.to articles whose author's username is not given.
    :param repeat_author: Off-dev.to articles by an author already sampled
        or passed over by the limit.
    :param beyond_limit: Off-dev.to articles past the limit.
    :param pairs: The pairs sampled.
    """

    pages_read: int = 0
    articles_listed: int = 0
    duplicates: int = 0
    out_of_order: int = 0
    articles_on_day: int = 0
    canonical_off_dev: int = 0
    canonical_on_dev: int = 0
    canonical_missing: int = 0
    excluded_user: int = 0
    no_username: int = 0
    repeat_author: int = 0
    beyond_limit: int = 0
    pairs: int = 0


@dataclass(frozen=True, kw_only=True)
class Sample:
    """A complete sample of one day.

    :param day: The sample day (UTC).
    :param limit: The most pairs asked for.
    :param page_size: The articles asked for per page.
    :param excluded: How many usernames were excluded.
    :param pairs: The pairs, in feed order.
    :param counts: The counts.
    """

    day: date
    limit: int
    page_size: int
    excluded: int
    pairs: tuple[SamplePair, ...]
    counts: SampleCounts


def on_dev(url: str) -> bool:
    """Tell whether a URL's host is DEV's.

    :param url: An absolute http(s) URL.
    :return: Whether its host, lowercased, is ``dev.to`` or ends in ``.dev.to``.
    """
    host = (httpx.URL(url).host or "").lower()
    return host == "dev.to" or host.endswith(".dev.to")


def _canonical(record: dict[str, object]) -> str | None:
    """Read an article's usable ``canonical_url``.

    :param record: The feed record.
    :return: The URL, or ``None`` if it is absent, empty, or not an absolute
        http(s) URL.
    """
    value = record.get("canonical_url")
    if not isinstance(value, str) or not is_absolute_http_url(value):
        return None
    try:
        httpx.URL(value)
    except httpx.InvalidURL:
        return None
    return value


def _published(record: dict[str, object], where: str) -> datetime:
    """Read an article's ``published_at``, in UTC.

    :param record: The feed record.
    :param where: The page's URL, for the message.
    :return: The moment.
    :raises SampleError: If it is missing, does not parse, or has no time zone.
    """
    value = record.get("published_at")
    try:
        moment = datetime.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        moment = None
    if moment is None or moment.tzinfo is None:
        raise SampleError(f"{where} lists an article whose published_at is {value!r}")
    return moment.astimezone(UTC)


def _username(record: dict[str, object]) -> str | None:
    """Read an article's author's username.

    :param record: The feed record.
    :return: The username, or ``None`` if it is not given.
    """
    user = record.get("user")
    name = user.get("username") if isinstance(user, dict) else None
    return name if isinstance(name, str) and name else None


def _page(fetch: Callable[[str], FetchResult], url: str) -> list[dict[str, object]]:
    """Read one feed page.

    :param fetch: Fetches a URL.
    :param url: The page's URL.
    :return: Its records.
    :raises SampleError: If it could not be read, is not a JSON array of
        objects, or lists an article with no usable URL.
    """
    result = fetch(url)
    reason = unanswered(result, Actor.UNKNOWN)
    final = result.final
    if reason is not None:
        raise SampleError(f"{url} could not be read: {reason.why}")
    if final is None or final.status_code != 200 or result.body is None:
        status = final.status_code if final is not None else None
        raise SampleError(f"{url} could not be read: it answered {status}")
    try:
        items = json.loads(result.body)
    except (json.JSONDecodeError, UnicodeDecodeError, RecursionError) as exc:
        raise SampleError(f"{url} is not valid JSON") from exc
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise SampleError(f"{url} is not a JSON array of articles")
    for record in items:
        link = record.get("url")
        if not isinstance(link, str) or not is_absolute_http_url(link):
            raise SampleError(f"{url} lists an article with no usable url ({link!r})")
    return items


def sample_dev_crossposts(
    fetch: Callable[[str], FetchResult],
    *,
    day: date,
    now: datetime,
    limit: int = 25,
    exclude: tuple[str, ...] = (),
    page_size: int = PAGE_SIZE,
    max_pages: int = MAX_PAGES,
) -> Sample:
    """Count one day of DEV's feed and sample its cross-posts.

    :param fetch: Fetches a URL through the normal fetcher.
    :param day: The sample day, in UTC.
    :param now: The current time, to refuse a day that has not ended.
    :param limit: The most pairs.
    :param exclude: Usernames never sampled (compared case-insensitively).
    :param page_size: The articles asked for per page.
    :param max_pages: The most pages read.
    :return: The complete sample.
    :raises SampleError: If the day has not ended, or the read cannot be
        complete (a page failed, a record could not be read, or the page
        limit came before the day's start).
    """
    start = datetime.combine(day, time(), tzinfo=UTC)
    end = start + timedelta(days=1)
    if now < end:
        raise SampleError(f"{day} (UTC) has not ended, so it cannot be counted whole")
    excluded = {name.casefold() for name in exclude}
    seen_urls: set[str] = set()
    authors: set[str] = set()
    pairs: list[SamplePair] = []
    tally = {name: 0 for name in SampleCounts.__dataclass_fields__}
    previous: datetime | None = None
    passed = False
    for number in range(1, max_pages + 1):
        url = f"{LATEST_API}?page={number}&per_page={page_size}"
        items = _page(fetch, url)
        tally["pages_read"] += 1
        for record in items:
            published = _published(record, url)
            link = str(record["url"])
            if link in seen_urls:
                tally["duplicates"] += 1
                continue
            seen_urls.add(link)
            tally["articles_listed"] += 1
            if previous is not None and published > previous:
                tally["out_of_order"] += 1
            previous = published
            if published < start:
                passed = True
            if not start <= published < end:
                continue
            tally["articles_on_day"] += 1
            canonical = _canonical(record)
            if canonical is None:
                tally["canonical_missing"] += 1
                continue
            if on_dev(canonical):
                tally["canonical_on_dev"] += 1
                continue
            tally["canonical_off_dev"] += 1
            name = _username(record)
            if name is None:
                tally["no_username"] += 1
            elif name.casefold() in excluded:
                tally["excluded_user"] += 1
            elif name.casefold() in authors:
                tally["repeat_author"] += 1
            else:
                authors.add(name.casefold())
                if len(pairs) >= limit:
                    tally["beyond_limit"] += 1
                else:
                    pairs.append(SamplePair(original=canonical, copy=link))
        if passed or len(items) < page_size:
            break
    else:
        raise SampleError(
            f"Cernis read {max_pages} pages, its limit, without reaching the start of {day}"
        )
    tally["pairs"] = len(pairs)
    return Sample(
        day=day,
        limit=limit,
        page_size=page_size,
        excluded=len(excluded),
        pairs=tuple(pairs),
        counts=SampleCounts(**tally),
    )


def counts_json(sample: Sample) -> str:
    """Render a sample's counts, with no URL or name in them.

    :param sample: The sample.
    :return: The JSON text.
    """
    c = sample.counts
    data = {
        "format": 1,
        "feed": LATEST_API,
        "day": sample.day.isoformat(),
        "complete": True,
        "page_size": sample.page_size,
        "pages_read": c.pages_read,
        "articles_listed": c.articles_listed,
        "duplicates": c.duplicates,
        "out_of_order": c.out_of_order,
        "c7": {
            "articles_on_day": c.articles_on_day,
            "canonical_off_dev": c.canonical_off_dev,
            "canonical_on_dev": c.canonical_on_dev,
            "canonical_missing": c.canonical_missing,
        },
        "c1b": {
            "limit": sample.limit,
            "usernames_excluded": sample.excluded,
            "candidates_off_dev": c.canonical_off_dev,
            "excluded_user": c.excluded_user,
            "no_username": c.no_username,
            "repeat_author": c.repeat_author,
            "beyond_limit": c.beyond_limit,
            "pairs": c.pairs,
        },
    }
    return json.dumps(data, indent=2) + "\n"


def write_map(sample: Sample, path: Path) -> None:
    """Write the sample as a pair map (docs/PAIR-MAP.md), declaring no site types.

    :param sample: The sample, with at least one pair.
    :param path: The file to write.
    """
    lines = [
        "# The C-1b sample (DESIGN.md section 8), written by cernis sample dev-crossposts.",
        f"# Sample day {sample.day.isoformat()} (UTC). No site types are declared,",
        "# so Cernis's own rules (known hosts, then generic) choose them.",
        "format = 1",
    ]
    for pair in sample.pairs:
        lines += [
            "",
            "[[pair]]",
            f"original = {{ url = {json.dumps(pair.original)} }}",
            f"copy = {{ url = {json.dumps(pair.copy)} }}",
        ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
