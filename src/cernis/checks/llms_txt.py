"""``epi.llms_txt`` (Session 9, DESIGN.md section 4): whether a site has an llms.txt.

The llms.txt proposal (https://llmstxt.org/, read 2026-12-01) is "a proposal
to standardise on using an ``/llms.txt`` file", placed "at the site root, or
at any path within it, covering the pages under that path". It is a markdown
file whose one required section is "an H1 with the name of the project or
site", which comes first (after an optional byte-order mark).

For each site in a run (the ``[[site]]`` prefix covering a page, else its
origin), Cernis fetches ``llms.txt`` at the prefix's root, if there is a
prefix, and at the origin's root: once per URL per run, through the normal
fetcher (robots.txt, the address screen, pacing, retries, the body limit),
whether or not the site's pages were read. One site-level finding per URL,
whose subject is the site's first page in run order and whose target is the
URL:

- a ``404`` or ``410``: a fact, no llms.txt there;
- a whole response: a fact giving the status, the content type, the size in
  bytes, and whether the first line is an H1 heading with text
  (:func:`is_h1`, CommonMark's ATX heading);
- anything else (a failed fetch, ``429``, ``5xx``, ``401`` or ``403``,
  robots.txt, the address screen): ``NOT_DETERMINABLE`` with the reason code
  :func:`~cernis.checks.outcomes.classify` gives a page.

A URL two sites share (the origin's file, for a page under a prefix and one
outside it) is reported once, for the first site that names it. Never a
defect: every finding, not determinable ones included, says llms.txt is a
proposal, not a standard. The actor is ``PLATFORM`` on DEV, ``AUTHOR`` on
WordPress and owned sites, and ``UNKNOWN`` otherwise; the origin's file,
outside a narrower ``[[site]]`` prefix, is ``UNKNOWN``, since the prefix says
nothing about who controls the rest of the origin.
"""

import re
from collections.abc import Callable, Sequence

import httpx

from cernis.checks.epitext import FetchedPage
from cernis.checks.outcomes import Readable, classify
from cernis.checks.registry import check
from cernis.fetch import FetchError, FetchResult
from cernis.model import Actor, ErrorKind, Evidence, Finding, Status
from cernis.parse.extractors import SitePrefix, SiteType, longest_prefix

CHECK_ID = "epi.llms_txt"

PROPOSAL = "llms.txt is a proposal (llmstxt.org), not a standard."
"""The sentence every finding ends with."""

NewId = Callable[[], str]
"""Returns the next finding id in the run."""

Fetch = Callable[[str], FetchResult]
"""Fetches a URL for the run (once per URL), keeping its body."""

_CLOSING = re.compile(r"(?:^|[ \t])#+$")


def llms_actor(site: SiteType | None) -> Actor:
    """Say who controls a site's llms.txt.

    :param site: The site type.
    :return: ``PLATFORM`` on DEV, ``AUTHOR`` on WordPress and owned sites,
        else ``UNKNOWN``.
    """
    if site is SiteType.DEV:
        return Actor.PLATFORM
    if site in (SiteType.WORDPRESS, SiteType.OWNED):
        return Actor.AUTHOR
    return Actor.UNKNOWN


def llms_urls(url: str, prefixes: Sequence[SitePrefix]) -> tuple[str, list[tuple[str, bool]]]:
    """Name a page's site, and the llms.txt URLs to read for it.

    :param url: The page's URL.
    :param prefixes: Prefix rules from the pair map.
    :return: The site's key (its prefix, else its origin), and the URLs: the
        prefix root's ``llms.txt`` if there is a prefix, then the origin's,
        without repeats. Each URL comes with whether it is in the site's own
        scope; the origin's file is not, when a prefix narrower than the
        origin names the site.
    """
    origin = str(httpx.URL(url).copy_with(path="/", query=None, fragment=None))
    prefix = longest_prefix(url, prefixes)
    urls: list[tuple[str, bool]] = []
    if prefix is not None:
        root = prefix if prefix.endswith("/") else prefix + "/"
        urls.append((str(httpx.URL(root).join("llms.txt")), True))
    origin_file = str(httpx.URL(origin).join("/llms.txt"))
    if all(origin_file != u for u, _ in urls):
        urls.append((origin_file, prefix is None))
    return prefix or origin, urls


def first_line(body: bytes) -> str:
    """Return a body's first line, as text.

    :param body: The body.
    :return: The first line, decoded as UTF-8 (undecodable bytes replaced),
        without a byte-order mark or line ending.
    """
    text = body.decode("utf-8", errors="replace").removeprefix("\ufeff")
    return text.split("\n", 1)[0].rstrip("\r")


def is_h1(line: str) -> bool:
    """Tell whether a line is a Markdown H1 with text.

    CommonMark 0.31.2, "ATX headings": up to three spaces of indentation, one
    ``#``, then a space or a tab (or the end of the line); an optional
    closing run of ``#`` preceded by a space or a tab is not part of the
    text. The llms.txt proposal requires the H1 to give the site's name, so
    a heading with no text is not one.

    :param line: The line, without its line ending.
    :return: Whether it is an H1 with text.
    """
    stripped = line.lstrip(" ")
    if len(line) - len(stripped) > 3 or not stripped.startswith("#"):
        return False
    rest = stripped[1:]
    if rest.startswith("#") or (rest and rest[0] not in " \t"):
        return False
    text = _CLOSING.sub("", rest.strip(" \t")).strip(" \t")
    return bool(text)


def llms_txt(
    pages: Sequence[FetchedPage],
    fetch: Fetch,
    *,
    prefixes: Sequence[SitePrefix],
    new_id: NewId,
) -> list[Finding]:
    """Read every site's llms.txt once, and report each as a site-level finding.

    :param pages: The run's pages, in run order, read or not.
    :param fetch: The run's fetch, which fetches each URL once.
    :param prefixes: Prefix rules from the pair map.
    :param new_id: The run's finding id source.
    :return: The findings, by site in order of each site's first page.
    """
    sites: dict[str, tuple[FetchedPage, list[tuple[str, bool]]]] = {}
    for page in pages:
        key, urls = llms_urls(page.base, prefixes)
        sites.setdefault(key, (page, urls))
    findings: list[Finding] = []
    reported: set[str] = set()
    for first, urls in sites.values():
        for url, in_scope in urls:
            if url in reported:
                continue
            reported.add(url)
            actor = llms_actor(first.site) if in_scope else Actor.UNKNOWN
            found = _one(first, url, actor, fetch, new_id)
            if found is not None:
                findings.append(found)
    return findings


def _one(page: FetchedPage, url: str, actor: Actor, fetch: Fetch, new_id: NewId) -> Finding | None:
    """Fetch one llms.txt URL and report it.

    :param page: The site's first page: the finding's subject.
    :param url: The llms.txt URL.
    :param actor: Who controls the file.
    :param fetch: The run's fetch.
    :param new_id: The run's finding id source.
    :return: The finding, or ``None`` for a URL the fetcher refuses outright.
    """
    question = f"Whether the site has an llms.txt at {url}"
    try:
        result = fetch(url)
    except FetchError:
        # The fetcher raises only for a URL that is not absolute http(s) or
        # that carries user information (url_problem); a URL built from a
        # page Cernis fetched is neither, so this is unreachable. Refusals
        # by robots.txt and the address screen come back as receipts.
        return None
    final = result.final
    if (
        final is not None
        and final.error_kind is ErrorKind.NONE
        and final.status_code in (404, 410)
        and result.disallowed_url is None
    ):
        evidence = Evidence(
            receipt_id=final.id, location="HTTP status", observed=str(final.status_code)
        )
        return _observed(
            page,
            url,
            f"{url}{_landed(url, final.final_url)} answered {final.status_code}: there is no "
            f"llms.txt there. {PROPOSAL}",
            [evidence],
            actor,
            new_id,
        )
    outcome = classify(result, page.site)
    if not isinstance(outcome, Readable):
        return Finding(
            id=new_id(),
            check_id=CHECK_ID,
            check_version=check(CHECK_ID).version,
            status=Status.NOT_DETERMINABLE,
            actor=actor,
            subject_url=page.subject,
            summary=f"{question} is not determinable: {outcome.why}. {PROPOSAL}",
            target=url,
            evidence=outcome.evidence,
            reason_code=outcome.reason_code,
            question=question,
        )
    receipt, body = outcome.receipt, outcome.body
    media = receipt.header("content-type")
    declared = f"Content-Type {media}" if media else "no Content-Type"
    line = first_line(body)
    if not body:
        shape = "its body is empty"
    elif is_h1(line):
        shape = (
            f"its first line is an H1 heading ({line.strip()}), the one section the "
            "proposal requires"
        )
    else:
        shown = line.strip() or "an empty line"
        shape = f"its first line is not an H1 heading: {shown}"
    facts = [
        Evidence(receipt_id=receipt.id, location="HTTP status", observed=str(receipt.status_code)),
        Evidence(receipt_id=receipt.id, location="Content-Type", observed=media or "(none)"),
        Evidence(receipt_id=receipt.id, location="body size in bytes", observed=str(len(body))),
        Evidence(receipt_id=receipt.id, location="first line", observed=line or "(empty)"),
    ]
    summary = (
        f"{url}{_landed(url, receipt.final_url)} answered {receipt.status_code} with {declared} "
        f"and {len(body)} bytes, and {shape}. {PROPOSAL}"
    )
    return _observed(page, url, summary, facts, actor, new_id)


def _landed(url: str, final_url: str | None) -> str:
    """Say where a fetch landed, if a redirect moved it.

    :param url: The URL asked for.
    :param final_url: The URL that answered.
    :return: ``" redirected to X, which"`` after a redirect, else empty.
    """
    if final_url and final_url != url:
        return f" redirected to {final_url}, which"
    return ""


def _observed(
    page: FetchedPage,
    url: str,
    summary: str,
    evidence: list[Evidence],
    actor: Actor,
    new_id: NewId,
) -> Finding:
    """Build an OBSERVED ``epi.llms_txt`` fact.

    :param page: The site's first page.
    :param url: The llms.txt URL (the target).
    :param summary: The summary.
    :param evidence: The evidence.
    :param actor: The actor.
    :param new_id: The run's finding id source.
    :return: The finding.
    """
    return Finding(
        id=new_id(),
        check_id=CHECK_ID,
        check_version=check(CHECK_ID).version,
        status=Status.OBSERVED,
        actor=actor,
        subject_url=page.subject,
        summary=summary,
        target=url,
        evidence=tuple(evidence),
    )
