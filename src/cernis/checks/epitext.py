"""Epitext checks: around the page (DESIGN.md section 4, "Epitext").

Three checks, each fed by the run's fetches (:mod:`cernis.audit` fetches
each distinct URL once):

- ``epi.canonical.resolves``: each canonical URL's status and redirect
  chain, one finding per canonical (the URL is the ``target``). Defect only
  for 404 or 410. A redirect is a fact naming the final URL.
- ``epi.og.image.resolves``: the ``og:image`` URL's status and content
  type (the URL is the ``target``). Defect for 404 or 410, or a 200 whose
  ``Content-Type`` is not ``image/*``. The image is never decoded or stored;
  only its receipt is kept.
- ``epi.og.image.shared`` (Session 5c): a site-level fact, when two or
  more audited articles on one site share an ``og:image`` URL.
- ``epi.pair.canonical``: the flagship check, for a declared original and
  copy. Two findings: target ``copy`` compares the copy's canonical with the
  original's URL, target ``original`` compares the original's canonical
  with its own URL, both with the shared URL comparison
  (:func:`cernis.urls.compare_urls`). ``DIFFERENT``, or a copy with no
  canonical, is a defect; ``EQUIVALENT`` is a fact naming each normalization
  that mattered. Both findings take the copy's URL as their subject, so an
  original with several copies still gives every finding its own key.
  Version 2 (Session 8), the same-article rule: when a side's answer rests on
  a redirect (``EQUIVALENT`` by redirect, or, for the copy, a declared
  original that itself redirected), the copy's title is compared with the
  title of the page the redirect lands on (:func:`title_key`). The same
  title keeps today's answer; a different one is a defect; a missing one
  leaves the question ``AMBIGUOUS``. This is a pair-check rule:
  :func:`cernis.urls.compare_urls` is unchanged for every other check.

A resource Cernis did not get an answer about is ``NOT_DETERMINABLE``, with
the same reason codes as an unread page (:mod:`cernis.checks.outcomes`):
``DISALLOWED_BY_ROBOTS``, ``ADDRESS_REFUSED``, ``RATE_LIMITED``,
``ACCESS_DENIED`` (401, 403), and ``FETCH_FAILED`` (no response, or 5xx).

When the original cannot be read whole, both pair findings are
``NOT_DETERMINABLE`` with the original's reason code: the copy's canonical
can only be judged against what the original is, including where it
redirects. When only the copy cannot be read, the copy finding is.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from urllib.parse import urljoin

import httpx

from cernis.checks.outcomes import Readable, Unreadable
from cernis.checks.peritext import actor_for
from cernis.checks.registry import check
from cernis.fetch import FetchResult
from cernis.model import (
    Actor,
    ErrorKind,
    Evidence,
    ExtractorSelection,
    Finding,
    PlatformRef,
    ReasonCode,
    Receipt,
    Status,
)
from cernis.parse.extractors import Article, SiteType
from cernis.parse.html import ParsedPage, normalize_text
from cernis.urls import (
    UrlComparison,
    UrlMatch,
    compare_urls,
    is_absolute_http_url,
    normalize_url,
)

NewId = Callable[[], str]
"""Returns the next finding id in the run."""

_DEV_PLATFORM_EPI = frozenset({"epi.robots.access"})

PLATFORM_TITLE_SUFFIXES: tuple[str, ...] = (" - DEV Community",)
"""Suffixes a platform adds to every page's ``<title>``, removed before two
titles are compared by the same-article rule (Session 8). A fixed list, so
nothing is guessed about a site's own title format."""

LANDING = "the page the redirect lands on"
"""How pair evidence names the page a redirect led to; a pair finding whose
evidence has this location came from the same-article rule."""


def epi_actor(site: SiteType | None, check_id: str) -> Actor:
    """Say who can change what an epitext resource check looks at.

    :param site: The page's site type.
    :param check_id: The check.
    :return: As for peritext: the ``og:image`` checks follow the control of
        ``og:image`` in ``head_fields.toml`` (``UNKNOWN`` on DEV, Session 6e);
        on DEV, robots.txt is the platform's, and the canonical and the
        article's links are the author's.
    """
    if site is SiteType.DEV and check_id in _DEV_PLATFORM_EPI:
        return Actor.PLATFORM
    return actor_for(site, check_id)


@dataclass(frozen=True, kw_only=True)
class FetchedPage:
    """One audited page: how it was fetched, and what was read from it.

    :param subject: The audited URL, as the fetcher requested it.
    :param site: The page's site type (Session 11: declared, by prefix, by
        host, detected by a platform, or assumed ``owned``).
    :param result: The fetch.
    :param outcome: Whether Cernis read it whole, and if not, why not.
    :param page: What was read, or ``None`` if it was not read whole.
    :param article: The article body as the extractor found it, or ``None``
        if the page was not read whole.
    :param selection: How the site type was chosen, or ``None`` when not
        recorded (a page built outside a run).
    :param platform: The platform that matched, when the selection is
        ``detected``.
    """

    subject: str
    site: SiteType | None
    result: FetchResult
    outcome: Readable | Unreadable
    page: ParsedPage | None
    article: Article | None = None
    selection: ExtractorSelection | None = None
    platform: PlatformRef | None = None

    @property
    def base(self) -> str:
        """The URL relative references on the page resolve against."""
        if isinstance(self.outcome, Readable):
            return self.outcome.receipt.final_url or self.subject
        return self.subject


def _resolve(base: str, href: str) -> str | None:
    """Resolve an ``href`` to an absolute http(s) URL, if it is one.

    :param base: The page's URL.
    :param href: The ``href`` as written.
    :return: The absolute URL, or ``None`` if it does not resolve to one.
    """
    try:
        url = urljoin(base, href.strip())
    except ValueError:
        return None
    return url if is_absolute_http_url(url) else None


def canonical_urls(page: FetchedPage) -> list[str]:
    """Return the page's canonical URLs, resolved and distinct after normalization.

    :param page: The page.
    :return: The URLs, in document order; empty if the page was not read or
        has no canonical that resolves to an http(s) URL.
    """
    if page.page is None:
        return []
    urls: list[str] = []
    seen: set[str] = set()
    for canonical in page.page.canonicals:
        if canonical.href is None or not canonical.href.strip():
            continue
        url = _resolve(page.base, canonical.href)
        if url is not None and normalize_url(url) not in seen:
            seen.add(normalize_url(url))
            urls.append(url)
    return urls


def og_image_url(page: FetchedPage) -> str | None:
    """Return the page's ``og:image`` URL, resolved.

    :param page: The page.
    :return: The first ``og:image`` with a value (``property=`` preferred), as
        an absolute http(s) URL, or ``None``.
    """
    if page.page is None:
        return None
    tags = sorted(page.page.og("og:image"), key=lambda tag: tag.attribute != "property")
    for tag in tags:
        if tag.content and tag.content.strip():
            return _resolve(page.base, tag.content)
    return None


def unanswered(result: FetchResult, actor: Actor) -> Unreadable | None:
    """Decide whether a resource fetch got no answer Cernis can report on.

    :param result: The fetch.
    :param actor: The actor for the not-determinable finding.
    :return: The reason, or ``None`` if a status was received that the check
        can report (2xx, 3xx, or a 4xx other than 401, 403, and 429).
    :raises ValueError: If the fetch has neither a receipt nor a robots
        decision, which the fetcher never returns.
    """
    final = result.final
    if result.disallowed_url is not None:
        decision = next(d for d in result.robots if d.url == result.disallowed_url)
        return Unreadable(
            reason_code=ReasonCode.DISALLOWED_BY_ROBOTS,
            why=f"robots.txt disallows {result.disallowed_url} for Cernis",
            evidence=(
                Evidence(
                    receipt_id=decision.receipt_id,
                    location=f"robots.txt for {decision.url} ({decision.basis})",
                    observed=decision.rule or f"no rule; robots.txt is {decision.basis.lower()}",
                ),
            ),
            actor=actor,
        )
    if final is None:
        raise ValueError(f"fetch of {result.requested_url} has no receipt and no robots decision")
    if final.error_kind is ErrorKind.ADDRESS_REFUSED:
        reason = next(
            (r.reason for r in result.refusals if r.receipt_id == final.id), "a non-public address"
        )
        return Unreadable(
            reason_code=ReasonCode.ADDRESS_REFUSED,
            why=f"Cernis refused to contact it: {reason}",
            evidence=(Evidence(receipt_id=final.id, location="address screen", observed=reason),),
            actor=actor,
        )
    if final.error_kind is not ErrorKind.NONE:
        return Unreadable(
            reason_code=ReasonCode.FETCH_FAILED,
            why=f"the fetch failed ({final.error_kind.value})",
            evidence=(
                Evidence(
                    receipt_id=final.id, location="error_kind", observed=final.error_kind.value
                ),
            ),
            actor=actor,
        )
    status = final.status_code or 0
    status_evidence = (Evidence(receipt_id=final.id, location="HTTP status", observed=str(status)),)
    if result.rate_limited:
        return Unreadable(
            reason_code=ReasonCode.RATE_LIMITED,
            why=f"the server answered 429 on all {len(result.receipts)} attempts",
            evidence=tuple(
                Evidence(receipt_id=r.id, location="HTTP status", observed=str(r.status_code))
                for r in result.receipts
            ),
            actor=actor,
        )
    if status in (401, 403):
        return Unreadable(
            reason_code=ReasonCode.ACCESS_DENIED,
            why=f"the server answered {status}",
            evidence=status_evidence,
            actor=actor,
        )
    if status >= 500:
        return Unreadable(
            reason_code=ReasonCode.FETCH_FAILED,
            why=f"the server answered {status}",
            evidence=status_evidence,
            actor=actor,
        )
    return None


def chain_from(url: str, final: Receipt) -> tuple[str, ...]:
    """Return the redirects a URL itself went through, within a fetch.

    A run fetches each URL once, so a URL can be answered by a fetch that
    started elsewhere: a canonical that is the final URL of the page's own
    fetch answered directly, with no redirect of its own.

    :param url: The URL the finding is about.
    :param final: The fetch's last receipt.
    :return: The part of the redirect chain from ``url`` on; empty if ``url``
        is the final URL; the whole chain if ``url`` is in neither.
    """
    key = str(httpx.URL(url))
    chain = final.redirect_chain
    for index, hop in enumerate(chain):
        if str(httpx.URL(hop)) == key:
            return chain[index:]
    if final.final_url is not None and str(httpx.URL(final.final_url)) == key:
        return ()
    return chain


def _status_evidence(result: FetchResult, url: str) -> list[Evidence]:
    """Record a resource's status, redirect chain, and final URL.

    :param result: The fetch.
    :param url: The URL the finding is about.
    :return: The evidence: for a ``304``, the status of the cached answer it
        validated (:attr:`FetchResult.answer`), on the ``304``'s receipt.
    """
    final = result.answer
    assert final is not None
    evidence = [
        Evidence(receipt_id=final.id, location="HTTP status", observed=str(final.status_code))
    ]
    chain = chain_from(url, final)
    if chain:
        hops = " -> ".join((*chain, final.final_url or ""))
        evidence.append(Evidence(receipt_id=final.id, location="redirect chain", observed=hops))
    return evidence


def _finding(
    *,
    new_id: NewId,
    check_id: str,
    subject: str,
    target: str,
    actor: Actor,
    summary: str,
    evidence: Sequence[Evidence],
    defect: bool = False,
) -> Finding:
    """Build an OBSERVED epitext finding.

    :param new_id: The run's finding id source.
    :param check_id: The check.
    :param subject: The audited URL.
    :param target: The target.
    :param actor: The actor.
    :param summary: One sentence.
    :param evidence: The evidence.
    :param defect: Whether the table's defect condition holds.
    :return: The finding.
    """
    return Finding(
        id=new_id(),
        check_id=check_id,
        check_version=check(check_id).version,
        status=Status.OBSERVED,
        actor=actor,
        subject_url=subject,
        summary=summary,
        target=target,
        evidence=tuple(evidence),
        defect=defect,
    )


def _non_liquet(
    *,
    new_id: NewId,
    check_id: str,
    subject: str,
    target: str,
    question: str,
    reason: Unreadable,
) -> Finding:
    """Build a NOT_DETERMINABLE epitext finding.

    :param new_id: The run's finding id source.
    :param check_id: The check.
    :param subject: The audited URL.
    :param target: The target.
    :param question: What could not be answered.
    :param reason: Why.
    :return: The finding.
    """
    return Finding(
        id=new_id(),
        check_id=check_id,
        check_version=check(check_id).version,
        status=Status.NOT_DETERMINABLE,
        actor=reason.actor,
        subject_url=subject,
        summary=f"{question} is not determinable: {reason.why}.",
        target=target,
        evidence=reason.evidence,
        reason_code=reason.reason_code,
        question=question,
    )


def canonical_resolves(
    page: FetchedPage, url: str, result: FetchResult, *, new_id: NewId
) -> Finding:
    """``epi.canonical.resolves``: one canonical URL's status and redirect chain.

    :param page: The page that declares the canonical.
    :param url: The canonical URL, resolved.
    :param result: Its fetch.
    :param new_id: The run's finding id source.
    :return: The finding.
    """
    check_id = "epi.canonical.resolves"
    actor = epi_actor(page.site, check_id)
    reason = unanswered(result, actor)
    if reason is not None:
        return _non_liquet(
            new_id=new_id,
            check_id=check_id,
            subject=page.subject,
            target=url,
            question=f"Whether the canonical URL {url} resolves",
            reason=reason,
        )
    # Version 4 (Session 14b): a 304 is the answer it validated, as the first run saw it.
    final = result.answer
    assert final is not None
    status = final.status_code
    chain = chain_from(url, final)
    if chain:
        hops = len(chain)
        summary = (
            f"The canonical URL {url} redirects ({hops} {'hop' if hops == 1 else 'hops'}) to "
            f"{final.final_url}, which answers {status}."
        )
    else:
        summary = f"The canonical URL {url} answers {status}."
    gone = status in (404, 410)
    if gone:
        summary = summary.removesuffix(".") + ", so it names no page."
    return _finding(
        new_id=new_id,
        check_id=check_id,
        subject=page.subject,
        target=url,
        actor=actor,
        summary=summary,
        evidence=_status_evidence(result, url),
        defect=gone,
    )


def og_image_resolves(
    page: FetchedPage, url: str, result: FetchResult, *, new_id: NewId
) -> Finding:
    """``epi.og.image.resolves``: the ``og:image`` URL's status and content type.

    :param page: The page that declares it.
    :param url: The ``og:image`` URL, resolved.
    :param result: Its fetch, made without storing the image.
    :param new_id: The run's finding id source.
    :return: The finding.
    """
    check_id = "epi.og.image.resolves"
    actor = epi_actor(page.site, check_id)
    reason = unanswered(result, actor)
    if reason is not None:
        return _non_liquet(
            new_id=new_id,
            check_id=check_id,
            subject=page.subject,
            target=url,
            question=f"Whether og:image {url} resolves to an image",
            reason=reason,
        )
    final = result.final
    assert final is not None
    status = final.status_code or 0
    evidence = _status_evidence(result, url)
    content_type = final.header("content-type")
    where = f" (after redirecting to {final.final_url})" if chain_from(url, final) else ""
    defect = False
    if status in (404, 410):
        defect = True
        summary = f"og:image {url} answers {status}{where}, so the page names no image."
    elif 200 <= status <= 299:
        evidence.append(
            Evidence(receipt_id=final.id, location="Content-Type", observed=content_type)
            if content_type is not None
            else Evidence(
                receipt_id=final.id,
                location="Content-Type",
                observed=None,
                searched_for="a Content-Type header",
            )
        )
        media = (content_type or "").split(";", 1)[0].strip().lower()
        if media.startswith("image/"):
            summary = f"og:image {url} answers {status}{where} with an image ({media})."
        else:
            defect = True
            declared = f"Content-Type {media}" if media else "no Content-Type"
            summary = f"og:image {url} answers {status}{where} with {declared}, not an image."
    else:
        summary = f"og:image {url} answers {status}{where}."
    return _finding(
        new_id=new_id,
        check_id=check_id,
        subject=page.subject,
        target=url,
        actor=actor,
        summary=summary,
        evidence=evidence,
        defect=defect,
    )


def _canonical_evidence(page: FetchedPage, role: str) -> list[Evidence]:
    """Record a page's canonical links for the pair check, or the search that found none.

    :param page: The page, read whole.
    :param role: ``original`` or ``copy``, for the location.
    :return: The evidence.
    """
    assert page.page is not None
    assert isinstance(page.outcome, Readable)
    receipt_id = page.outcome.receipt.id
    hrefs = [c.href for c in page.page.canonicals if c.href is not None and c.href.strip()]
    if not hrefs:
        return [
            Evidence(
                receipt_id=receipt_id,
                location=f"the {role}'s document",
                observed=None,
                searched_for='a <link rel="canonical"> with an href',
            )
        ]
    return [
        Evidence(
            receipt_id=receipt_id, location=f'the {role}\'s link[rel="canonical"] href', observed=h
        )
        for h in hrefs
    ]


@dataclass(frozen=True, kw_only=True)
class Title:
    """A page's title, as the same-article rule reads it.

    :param text: The title, as written.
    :param tag: Where it was read: ``meta[property="og:title"]`` (or
        ``name=``), or ``<title>``.
    """

    text: str
    tag: str


def article_title(page: FetchedPage) -> Title | None:
    """Read a page's title for the same-article rule: ``og:title``, else ``<title>``.

    :param page: The page.
    :return: The first ``og:title`` (``property=`` preferred), else the first
        ``<title>`` in ``<head>``, that names something once normalized (a
        title that is only a platform suffix names nothing); ``None`` if the
        page was not read or has none.
    """
    if page.page is None:
        return None
    tags = sorted(page.page.og("og:title"), key=lambda tag: tag.attribute != "property")
    for tag in tags:
        if tag.content and title_key(tag.content):
            return Title(text=tag.content, tag=f'meta[{tag.attribute}="og:title"]')
    for text in page.page.titles:
        if title_key(text):
            return Title(text=text, tag="<title>")
    return None


def title_key(text: str) -> str:
    """Normalize a title for the same-article comparison.

    Unicode NFC and whitespace (:func:`~cernis.parse.html.normalize_text`),
    case-folding, then one known platform suffix
    (:data:`PLATFORM_TITLE_SUFFIXES`) removed from the end. A title that is
    only the suffix becomes empty.

    :param text: The title, as written.
    :return: The normalized title.
    """
    folded = normalize_text(text).casefold()
    for suffix in PLATFORM_TITLE_SUFFIXES:
        tail = normalize_text(suffix).casefold()
        if folded == tail:
            return ""
        if folded.endswith(f" {tail}"):
            return folded.removesuffix(f" {tail}").strip()
    return folded


def _compare_canonical(
    page: FetchedPage,
    role: str,
    against: str,
    redirects: Sequence[Receipt],
) -> tuple[str, bool, str | None, UrlComparison | None] | None:
    """Compare a page's canonical with a URL.

    :param page: The page, read whole.
    :param role: ``original`` or ``copy``.
    :param against: The URL its canonical is expected to name.
    :param redirects: Receipts whose redirects can make two URLs equivalent.
    :return: ``None`` if the page's canonicals disagree with each other (no
        single canonical to compare); otherwise ``(summary, defect,
        canonical, comparison)``, where ``canonical`` and ``comparison`` are
        ``None`` if there is no canonical.
    """
    canonicals = canonical_urls(page)
    if not canonicals:
        return ("", False, None, None)
    first = canonicals[0]
    for other in canonicals[1:]:
        if compare_urls(first, other, redirects=redirects).outcome is UrlMatch.DIFFERENT:
            return None
    result = compare_urls(first, against, redirects=redirects)
    whose = "copy's" if role == "copy" else "original's"
    target_name = "the original's URL" if role == "copy" else "the original's own URL"
    if result.outcome is UrlMatch.IDENTICAL:
        return (f"The {whose} canonical URL is {target_name}, {against}.", False, first, result)
    if result.outcome is UrlMatch.EQUIVALENT:
        reasons = ", ".join(result.reasons)
        if result.receipt_id is not None:
            reasons += f", receipt {result.receipt_id}"
        return (
            f"The {whose} canonical URL ({first}) is equivalent to {target_name} ({against}): "
            f"{reasons}.",
            False,
            first,
            result,
        )
    return (
        f"The {whose} canonical URL ({first}) is different from {target_name} ({against}).",
        True,
        first,
        result,
    )


def _redirect_relied_on(
    original: FetchedPage,
    role: str,
    comparison: UrlComparison,
    redirects: Sequence[Receipt],
) -> Receipt | None:
    """Find the redirect a side's answer rests on, if it rests on one.

    Either way, the redirect joins the canonical to the original's URL, so it
    lands on the page Cernis read as the original.

    :param original: The declared original, read whole.
    :param role: ``copy`` or ``original``.
    :param comparison: The side's URL comparison.
    :param redirects: The run's receipts.
    :return: The receipt that shows the redirect: the one the comparison
        cites for an ``EQUIVALENT`` by redirect, or, for the copy, the
        original's own receipt when the declared original redirected (the
        copy agrees with a URL that leads elsewhere); else ``None``.
    """
    if comparison.reasons == ("redirect",) and comparison.receipt_id is not None:
        return next(r for r in redirects if r.id == comparison.receipt_id)
    if role == "copy" and comparison.outcome is not UrlMatch.DIFFERENT:
        assert isinstance(original.outcome, Readable)
        if original.outcome.receipt.redirect_chain:
            return original.outcome.receipt
    return None


def _title_evidence(page: FetchedPage, location: str, title: Title | None) -> Evidence:
    """Record a page's title for the same-article rule, or the search that found none.

    :param page: The page, read whole.
    :param location: How to name the page in the location.
    :param title: Its title, or ``None``.
    :return: The evidence.
    """
    assert isinstance(page.outcome, Readable)
    receipt_id = page.outcome.receipt.id
    if title is None:
        return Evidence(
            receipt_id=receipt_id,
            location=f"{location} <head>",
            observed=None,
            searched_for='a meta[property="og:title"] or a <title> with text',
        )
    return Evidence(receipt_id=receipt_id, location=f"{location} {title.tag}", observed=title.text)


def pair_canonical(
    original: FetchedPage,
    copy: FetchedPage,
    *,
    redirects: Sequence[Receipt],
    new_id: NewId,
) -> list[Finding]:
    """``epi.pair.canonical``: whether the copy names the original, and the original itself.

    :param original: The declared original.
    :param copy: The declared copy.
    :param redirects: Every receipt in the run so far, for redirect equivalence.
    :param new_id: The run's finding id source.
    :return: Two findings: target ``copy``, then target ``original``.
    """
    check_id = "epi.pair.canonical"
    subject = copy.subject
    findings: list[Finding] = []
    copy_question = f"Whether the copy's canonical URL names the original, {original.subject}"
    original_question = (
        f"Whether the original's canonical URL names the original itself, {original.subject}"
    )
    if isinstance(original.outcome, Unreadable):
        reason = Unreadable(
            reason_code=original.outcome.reason_code,
            why=f"the original could not be read whole: {original.outcome.why}",
            evidence=original.outcome.evidence,
            actor=Actor.AUTHOR,
        )
        for target, question in (("copy", copy_question), ("original", original_question)):
            findings.append(
                _non_liquet(
                    new_id=new_id,
                    check_id=check_id,
                    subject=subject,
                    target=target,
                    question=question,
                    reason=reason,
                )
            )
        return findings
    if isinstance(copy.outcome, Unreadable):
        reason = Unreadable(
            reason_code=copy.outcome.reason_code,
            why=f"the copy could not be read whole: {copy.outcome.why}",
            evidence=copy.outcome.evidence,
            actor=Actor.AUTHOR,
        )
        findings.append(
            _non_liquet(
                new_id=new_id,
                check_id=check_id,
                subject=subject,
                target="copy",
                question=copy_question,
                reason=reason,
            )
        )
    else:
        findings.append(_pair_side(copy, "copy", original, copy, redirects, copy_question, new_id))
    same_article_defect = findings[0].defect and any(
        e.location.startswith(LANDING) for e in findings[0].evidence
    )
    copy_defect = findings[0] if same_article_defect else None
    findings.append(
        _pair_side(
            original,
            "original",
            original,
            copy,
            redirects,
            original_question,
            new_id,
            copy_defect=copy_defect,
        )
    )
    return findings


def _pair_side(
    page: FetchedPage,
    role: str,
    original: FetchedPage,
    copy: FetchedPage,
    redirects: Sequence[Receipt],
    question: str,
    new_id: NewId,
    *,
    copy_defect: Finding | None = None,
) -> Finding:
    """Build one side of the pair check.

    :param page: The page whose canonical is judged, read whole.
    :param role: ``copy`` or ``original``.
    :param original: The declared original, read whole.
    :param copy: The declared copy, whose title the same-article rule needs.
    :param redirects: Receipts for redirect equivalence.
    :param question: The question, if the answer is ambiguous.
    :param new_id: The run's finding id source.
    :param copy_defect: For the original's side, the copy's side when it is
        a defect from the same-article rule.
    :return: The finding.
    """
    check_id = "epi.pair.canonical"
    against = original.subject
    subject = copy.subject
    evidence = _canonical_evidence(page, role)
    compared = _compare_canonical(page, role, against, redirects)
    if compared is None:
        reason = Unreadable(
            reason_code=ReasonCode.AMBIGUOUS,
            why=f"the {role} declares canonical URLs that name different URLs",
            evidence=tuple(evidence),
            actor=Actor.AUTHOR,
        )
        return _non_liquet(
            new_id=new_id,
            check_id=check_id,
            subject=subject,
            target=role,
            question=question,
            reason=reason,
        )
    summary, defect, canonical, comparison = compared
    if canonical is None or comparison is None:
        if role == "copy":
            summary = (
                f"The copy declares no canonical URL, so it does not name the original, {against}."
            )
            defect = True
        else:
            summary = (
                "The original declares no canonical URL, so nothing on it contradicts the pairing."
            )
    else:
        via = _redirect_relied_on(original, role, comparison, redirects)
        if via is not None:
            return _same_article(
                role=role,
                canonical=canonical,
                original=original,
                copy=copy,
                via=via,
                evidence=evidence,
                summary=summary,
                new_id=new_id,
                copy_defect=copy_defect,
            )
    return _finding(
        new_id=new_id,
        check_id=check_id,
        subject=subject,
        target=role,
        actor=Actor.AUTHOR,
        summary=summary,
        evidence=evidence,
        defect=defect,
    )


def _same_article(
    *,
    role: str,
    canonical: str,
    original: FetchedPage,
    copy: FetchedPage,
    via: Receipt,
    evidence: list[Evidence],
    summary: str,
    new_id: NewId,
    copy_defect: Finding | None = None,
) -> Finding:
    """Apply the same-article rule to a side whose answer rests on a redirect.

    One wrong canonical is one defect: when the declared original itself
    redirected to a different article and the copy's side is already a
    defect from this rule (the same landing page and titles), the original's
    side records the same redirect as a fact that points to it.

    :param role: ``copy`` or ``original``.
    :param canonical: The side's canonical URL.
    :param original: The declared original, read whole: the page the redirect
        lands on.
    :param copy: The declared copy.
    :param via: The receipt that shows the redirect.
    :param evidence: The side's canonical evidence, extended here.
    :param summary: The side's summary as the URL comparison gives it, kept
        when the article is the same.
    :param new_id: The run's finding id source.
    :param copy_defect: For the original's side, the copy's side when it is
        a defect from the same-article rule.
    :return: The finding: the comparison's answer for the same title, a
        defect for a different one (or, on the original's side, a fact when
        the copy's side carries the defect), and ``NOT_DETERMINABLE`` when a
        title is missing or the copy could not be read.
    """
    check_id = "epi.pair.canonical"
    landing = original.base
    question = (
        "Whether the copy's canonical URL leads to the same article as the copy"
        if role == "copy"
        else "Whether the original's URL leads to the same article as the copy"
    )
    hops = " -> ".join((*via.redirect_chain, via.final_url or ""))
    chain = Evidence(receipt_id=via.id, location="redirect chain", observed=hops)
    landing_title = article_title(original)
    if isinstance(copy.outcome, Unreadable):
        reason = Unreadable(
            reason_code=copy.outcome.reason_code,
            why=f"the copy could not be read whole, so its title is unknown: {copy.outcome.why}",
            evidence=(*evidence, *copy.outcome.evidence, chain),
            actor=Actor.AUTHOR,
        )
        return _non_liquet(
            new_id=new_id,
            check_id=check_id,
            subject=copy.subject,
            target=role,
            question=question,
            reason=reason,
        )
    copy_title = article_title(copy)
    evidence = [
        *evidence,
        _title_evidence(copy, "the copy's", copy_title),
        _title_evidence(original, f"{LANDING} ({landing}):", landing_title),
        chain,
    ]
    if copy_title is None or landing_title is None:
        missing = "the copy" if copy_title is None else f"the page the redirect lands on, {landing}"
        reason = Unreadable(
            reason_code=ReasonCode.AMBIGUOUS,
            why=f"{missing} has no og:title or <title> to compare",
            evidence=tuple(evidence),
            actor=Actor.AUTHOR,
        )
        return _non_liquet(
            new_id=new_id,
            check_id=check_id,
            subject=copy.subject,
            target=role,
            question=question,
            reason=reason,
        )
    defect = title_key(copy_title.text) != title_key(landing_title.text)
    titles = (
        f'the copy is titled "{copy_title.text}", and {landing} is titled "{landing_title.text}".'
    )
    assert isinstance(original.outcome, Readable)
    if (
        defect
        and role == "original"
        and copy_defect is not None
        and original.outcome.receipt.redirect_chain
    ):
        defect = False
        summary = (
            f"The original's URL ({original.subject}) redirects (receipt {via.id}) to "
            f"{landing}, a different article from the copy: {titles} The defect is reported "
            f"once, on the copy's side (finding {copy_defect.id})."
        )
    elif defect:
        lead = (
            f"The copy's canonical URL ({canonical}) leads to the original's page only "
            f"through a redirect ({hops}, receipt {via.id}), which lands on {landing}"
            if role == "copy"
            else f"The original's canonical URL ({canonical}) matches the original's URL "
            f"({original.subject}) only through a redirect (receipt {via.id}) that lands on "
            f"{landing}"
        )
        summary = f"{lead}, a different article from the copy: {titles}"
    return _finding(
        new_id=new_id,
        check_id=check_id,
        subject=copy.subject,
        target=role,
        actor=Actor.AUTHOR,
        summary=summary,
        evidence=evidence,
        defect=defect,
    )


__all__ = [
    "LANDING",
    "PLATFORM_TITLE_SUFFIXES",
    "FetchedPage",
    "Title",
    "article_title",
    "canonical_resolves",
    "canonical_urls",
    "epi_actor",
    "og_image_resolves",
    "og_image_url",
    "pair_canonical",
    "title_key",
    "unanswered",
]


def og_image_shared(pages: Sequence[FetchedPage], *, new_id: NewId) -> list[Finding]:
    """``epi.og.image.shared``: audited articles on one site that share an ``og:image``.

    A site-level fact, never a defect: one finding per site (origin) and
    image URL used by two or more of the run's articles read whole, listing
    them. The subject is the first of them in run order, and the image URL is
    the target, so the key is stable while the set's first article is. Each
    article's ``og:image`` tag is the evidence.

    :param pages: The run's pages, in run order.
    :param new_id: The run's finding id source.
    :return: The findings, in order of each image's first use.
    """
    check_id = "epi.og.image.shared"
    groups: dict[tuple[str, str], list[tuple[FetchedPage, str]]] = {}
    for page in pages:
        image = og_image_url(page)
        if image is None or page.page is None:
            continue
        origin = str(httpx.URL(page.base).copy_with(path="/", query=None, fragment=None))
        groups.setdefault((origin, normalize_url(image)), []).append((page, image))
    findings: list[Finding] = []
    for (origin, _), members in groups.items():
        if len(members) < 2:
            continue
        first, image = members[0]
        subjects = ", ".join(page.subject for page, _ in members)
        evidence = []
        for page, url in members:
            assert page.page is not None
            evidence.append(
                Evidence(
                    receipt_id=page.page.receipt_id,
                    location=f'{page.subject} meta[property="og:image"]',
                    observed=url,
                )
            )
        findings.append(
            _finding(
                new_id=new_id,
                check_id=check_id,
                subject=first.subject,
                target=image,
                actor=epi_actor(first.site, check_id),
                summary=(
                    f"{len(members)} audited articles on {origin} share the og:image {image}: "
                    f"{subjects}."
                ),
                evidence=evidence,
            )
        )
    return findings
