"""Recommendations for the defects the peritext checks find (DESIGN.md sections 2 and 3).

Each recommendation comes from a template in
:data:`cernis.checks.recommendations.TEMPLATES`, so the no-promise test
covers its text. It rests on the ``OBSERVED`` defect it addresses
(``based_on``), says what to change as an action, and gives a rationale
citing a standard or the page's own evidence, never an outcome.

A recommendation is made only for a defect the author can act on, or might
(``AUTHOR`` or ``UNKNOWN``). A defect only the platform can change (on DEV,
``og:url`` against the author's canonical) is reported as observed, with no
recommendation: telling the author to change what they cannot would be
noise. A defect whose actor is ``UNKNOWN`` gets the template's conditional
wording (:func:`cernis.checks.recommendations.template_for`), which never
assumes the author controls what it names.

A recommendation's ``target`` is the template id, then ``:`` and what it is
about (the observed finding's target, or ``canonical N``), so every
recommendation in a run has its own key.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import urljoin

from cernis.checks.epitext import LANDING
from cernis.checks.geo import GOOGLE_RECOMMENDED, NO_AUTHOR, NONE_PARSED, NOT_SEARCHED
from cernis.checks.peritext import canonical_problem
from cernis.checks.recommendations import template_for
from cernis.checks.registry import check
from cernis.model import Actor, Finding, Receipt, Status
from cernis.parse.extractors import SiteType
from cernis.parse.html import ParsedPage

NewId = Callable[[], str]
"""Returns the next finding id in the run."""

_ACTIONABLE = frozenset({Actor.AUTHOR, Actor.UNKNOWN})
_OG_MEANING = {
    "og:title": "title",
    "og:type": "type, such as article",
    "og:image": "image URL",
    "og:url": "canonical URL",
}
_ABSOLUTE_TEMPLATES = {
    "relative": "peri.canonical.absolute.make-absolute",
    "no href": "peri.canonical.absolute.add-href",
    "not http": "peri.canonical.absolute.fix-url",
}


def _recommend(
    template_id: str,
    finding: Finding,
    about: str,
    new_id: NewId,
    site: SiteType | None,
    **values: str,
) -> Finding:
    """Fill a template into a recommendation resting on one observed defect.

    :param template_id: The base template.
    :param finding: The defect it rests on; an ``UNKNOWN`` actor chooses the
        template's conditional wording.
    :param about: What it is about, for the target (may be empty).
    :param new_id: The run's finding id source.
    :param site: The page's site type, for the conditional wording.
    :param **values: The template's placeholders. Page content is passed
        here, never used as a format string.
    :return: The recommendation.
    """
    template = template_for(template_id, finding.actor, site)
    return Finding(
        id=new_id(),
        check_id=template.check_id,
        check_version=check(template.check_id).version,
        status=Status.RECOMMENDATION,
        actor=finding.actor,
        subject_url=finding.subject_url,
        summary=template.action.format(**values),
        target=f"{template_id}:{about}" if about else template_id,
        rationale=template.rationale.format(**values),
        based_on=(finding.id,),
    )


def recommendations_for(
    findings: list[Finding],
    *,
    page: ParsedPage,
    receipt: Receipt,
    site: SiteType | None,
    new_id: NewId,
) -> list[Finding]:
    """Recommend a change for each defect the author can act on.

    :param findings: The page's observed findings.
    :param page: The parsed page, for the values the templates name.
    :param receipt: The page's receipt, for resolving relative URLs.
    :param site: The page's site type, for the wording of ``UNKNOWN`` defects.
    :param new_id: The run's finding id source.
    :return: The recommendations, in the order of the defects they address.
    """
    base = receipt.final_url or receipt.requested_url
    advice: list[Finding] = []
    for finding in findings:
        if not (
            finding.status is Status.OBSERVED and finding.defect and finding.actor in _ACTIONABLE
        ):
            continue
        if finding.check_id == "peri.canonical.single":
            hrefs = [c.href for c in page.canonicals if c.href is not None]
            advice.append(
                _recommend(
                    "peri.canonical.single.keep-one",
                    finding,
                    "",
                    new_id,
                    site,
                    count=str(len(page.canonicals)),
                    urls=", ".join(hrefs),
                )
            )
        elif finding.check_id == "peri.canonical.absolute":
            for position, link in enumerate(page.canonicals, start=1):
                problem = canonical_problem(link.href)
                if problem is None:
                    continue
                href = link.href or ""
                advice.append(
                    _recommend(
                        _ABSOLUTE_TEMPLATES[problem],
                        finding,
                        f"canonical {position}",
                        new_id,
                        site,
                        href=href,
                        resolved=urljoin(base, href.strip()) if problem == "relative" else "",
                    )
                )
        elif finding.check_id == "peri.og.url_matches_canonical":
            og = [e.observed for e in finding.evidence if e.location.endswith('og:url"] content')]
            named = [e.observed for e in finding.evidence if "canonical" in e.location]
            advice.append(
                _recommend(
                    "peri.og.url_matches_canonical.align",
                    finding,
                    "",
                    new_id,
                    site,
                    og_url=og[0] or "" if og else "",
                    canonical=named[0] or "" if named else "",
                )
            )
        elif finding.check_id == "peri.og.core":
            prop = finding.target
            tags = page.og(prop)
            if not tags:
                state = "is absent"
            elif all(tag.content is None for tag in tags):
                state = "has no content attribute"
            else:
                state = "is empty"
            # The DEV wording names cover_image, which is og:image's source on
            # DEV only; any other property takes the wording for any site.
            advice.append(
                _recommend(
                    "peri.og.core.add-required",
                    finding,
                    prop,
                    new_id,
                    site if prop == "og:image" else None,
                    prop=prop,
                    meaning=_OG_MEANING[prop],
                    state=state,
                )
            )
        elif finding.check_id == "peri.lang":
            state = "has no lang attribute" if page.lang is None else "has an empty lang attribute"
            advice.append(_recommend("peri.lang.add-lang", finding, "", new_id, site, state=state))
        elif finding.check_id == "peri.jsonld.parses":
            block_number = finding.target.removeprefix("block ")
            block = page.json_ld[int(block_number) - 1]
            advice.append(
                _recommend(
                    "peri.jsonld.parses.fix-json",
                    finding,
                    finding.target,
                    new_id,
                    site,
                    number=block_number,
                    error=block.error or "",
                )
            )
    return advice


def _evidence_value(finding: Finding, location: str) -> str | None:
    """Return the observed value at one location in a finding's evidence.

    :param finding: The finding.
    :param location: The evidence location.
    :return: The first observed value there, or ``None``.
    """
    return next((e.observed for e in finding.evidence if e.location == location), None)


def resource_recommendations(
    findings: list[Finding], *, site: SiteType | None, new_id: NewId
) -> list[Finding]:
    """Recommend a change for each canonical, og:image, or link defect the author can act on.

    :param findings: Observed ``epi.canonical.resolves``,
        ``epi.og.image.resolves``, and ``epi.links.resolve`` findings.
    :param site: The page's site type, for the wording of ``UNKNOWN`` defects.
    :param new_id: The run's finding id source.
    :return: The recommendations.
    """
    advice: list[Finding] = []
    for finding in findings:
        if not (
            finding.status is Status.OBSERVED and finding.defect and finding.actor in _ACTIONABLE
        ):
            continue
        status = _evidence_value(finding, "HTTP status") or ""
        if finding.check_id == "epi.canonical.resolves":
            advice.append(
                _recommend(
                    "epi.canonical.resolves.fix-canonical",
                    finding,
                    finding.target,
                    new_id,
                    site,
                    url=finding.target,
                    status=status,
                )
            )
        elif finding.check_id == "epi.links.resolve":
            advice.append(
                _recommend(
                    "epi.links.resolve.fix-link",
                    finding,
                    finding.target,
                    new_id,
                    site,
                    url=finding.target,
                    status=status,
                )
            )
        elif finding.check_id == "epi.og.image.resolves":
            content_type = _evidence_value(finding, "Content-Type")
            if status in ("404", "410"):
                problem = f"answers {status}"
            else:
                media = (content_type or "").split(";", 1)[0].strip()
                declared = f"Content-Type {media}" if media else "no Content-Type"
                problem = f"answers {status} with {declared}, not an image"
            advice.append(
                _recommend(
                    "epi.og.image.resolves.fix-image",
                    finding,
                    finding.target,
                    new_id,
                    site,
                    url=finding.target,
                    problem=problem,
                )
            )
    return advice


@dataclass(frozen=True, kw_only=True)
class Landing:
    """What the same-article rule compared, for its recommendations (Session 8).

    :param url: The page a redirect lands on (the page read as the original).
    :param title: Its title, as written.
    :param copy_title: The copy's title, as written.
    """

    url: str
    title: str
    copy_title: str


def pair_recommendations(
    findings: list[Finding],
    *,
    original_url: str,
    copy_canonical: str | None,
    original_canonical: str | None,
    copy_on_dev: bool,
    new_id: NewId,
    landing: Landing | None = None,
) -> list[Finding]:
    """Recommend a change for each ``epi.pair.canonical`` defect.

    The pair check's findings are always ``AUTHOR``, since the author
    declared the pair, so no conditional wording applies. A defect from the
    same-article rule (its evidence names :data:`~cernis.checks.epitext.LANDING`)
    asks for the URL of the copy's own article, since the canonical already
    names the declared original.

    :param findings: The pair's findings.
    :param original_url: The declared original's URL.
    :param copy_canonical: The copy's canonical URL, or ``None`` if it has none.
    :param original_canonical: The original's canonical URL, or ``None``.
    :param copy_on_dev: Whether the copy is on DEV, whose front matter sets
        the canonical.
    :param new_id: The run's finding id source.
    :param landing: The titles both pages have, when both have one.
    :return: The recommendations.
    """
    advice: list[Finding] = []
    for finding in findings:
        if not (
            finding.status is Status.OBSERVED and finding.defect and finding.actor in _ACTIONABLE
        ):
            continue
        if landing is not None and any(e.location.startswith(LANDING) for e in finding.evidence):
            titles = {
                "landing_url": landing.url,
                "landing_title": landing.title,
                "copy_title": landing.copy_title,
            }
            if finding.target == "copy":
                template = (
                    "epi.pair.canonical.set-dev-canonical-url-same-article"
                    if copy_on_dev
                    else "epi.pair.canonical.set-copy-canonical-same-article"
                )
                advice.append(
                    _recommend(
                        template,
                        finding,
                        "copy",
                        new_id,
                        None,
                        copy_canonical=copy_canonical or "",
                        **titles,
                    )
                )
            else:
                advice.append(
                    _recommend(
                        "epi.pair.canonical.correct-original-url",
                        finding,
                        "original",
                        new_id,
                        None,
                        original_url=original_url,
                        **titles,
                    )
                )
            continue
        if finding.target == "copy":
            if copy_on_dev:
                state = f"names {copy_canonical}" if copy_canonical else "is missing"
                advice.append(
                    _recommend(
                        "epi.pair.canonical.set-dev-canonical-url",
                        finding,
                        "copy",
                        new_id,
                        None,
                        original_url=original_url,
                        copy_state=state,
                    )
                )
            elif copy_canonical is None:
                advice.append(
                    _recommend(
                        "epi.pair.canonical.add-copy-canonical",
                        finding,
                        "copy",
                        new_id,
                        None,
                        original_url=original_url,
                    )
                )
            else:
                advice.append(
                    _recommend(
                        "epi.pair.canonical.set-copy-canonical",
                        finding,
                        "copy",
                        new_id,
                        None,
                        original_url=original_url,
                        copy_canonical=copy_canonical,
                    )
                )
        elif finding.target == "original":
            advice.append(
                _recommend(
                    "epi.pair.canonical.set-original-canonical",
                    finding,
                    "original",
                    new_id,
                    None,
                    original_url=original_url,
                    original_canonical=original_canonical or "",
                )
            )
    return advice


def sitemap_recommendation(
    finding: Finding,
    *,
    url: str,
    section: str,
    others: int,
    site: SiteType | None,
    new_id: NewId,
) -> list[Finding]:
    """Recommend adding a page to the sitemap, for an ``epi.sitemap.listed`` defect.

    :param finding: The ``epi.sitemap.listed`` finding.
    :param url: The page's URL.
    :param section: The section the sitemap lists other pages under.
    :param others: How many other pages it lists there.
    :param site: The page's site type, for the wording of an ``UNKNOWN`` defect.
    :param new_id: The run's finding id source.
    :return: One recommendation for an author-actionable defect, else none.
    """
    if not (finding.status is Status.OBSERVED and finding.defect and finding.actor in _ACTIONABLE):
        return []
    return [
        _recommend(
            "epi.sitemap.listed.add-page",
            finding,
            "",
            new_id,
            site,
            url=url,
            section=section,
            count=str(others),
        )
    ]


_ARTICLE_MEANING = {
    "headline": "the article's title",
    "author": "the author as a Person or Organization with a name",
    "datePublished": "the date and time the article was first published, with a time zone",
    "dateModified": "the date and time the article was last modified, with a time zone",
    "image": "the URL of an image representative of the article",
}
_ITEM = re.compile(
    r"^\w+ is (?:present in|absent from) the (\w+) item in JSON-LD block (\d+)"
    r"(?: \((?:\[\d+\])?@graph(?:\[\d+\])?\)| \(\[\d+\]\))?(.*)$",
    re.DOTALL,
)
"""A ``peri.jsonld.article`` property summary, as :mod:`cernis.checks.geo` writes it:
the item's kind, its block, and the rest, which is compared whole, never searched."""


def geo_recommendations(
    findings: list[Finding], *, site: SiteType | None, new_id: NewId
) -> list[Finding]:
    """Recommend changes for GEO/AEO findings the author can act on, or might.

    Each rests on one ``OBSERVED`` finding (``based_on``), and each fact it
    rests on is a fact, not a defect, except a date:

    - a page with no article item: add Article or BlogPosting structured data
      (``peri.jsonld.article.add-article``), unless a JSON-LD block did not
      parse, since the item may be in it (``peri.jsonld.parses`` asks for
      the fix);
    - a property Google Search Central's Article documentation recommends
      (:data:`~cernis.checks.geo.GOOGLE_RECOMMENDED`) that an article item
      lacks (absent, empty, or an author with no name);
    - a date that is not ISO 8601 (a defect);
    - a page that names no author in any source: add the author to the
      structured data (``peri.author.add-author``), on the article item when
      there is one. It stands in for an item's missing ``author``, which then
      gets no recommendation of its own.

    A property finding's summary is read with an anchored pattern (:data:`_ITEM`)
    and its remainder compared whole, so a value on the page cannot change
    which recommendation is made. A date recommendation does not quote the
    page's value; it is in the finding's evidence.

    ``publisher`` is reported but never recommended, since that documentation
    does not recommend it. ``peri.dates`` and ``peri.content.served`` never
    lead to a recommendation.

    :param findings: The page's findings from :func:`cernis.checks.geo.geo_findings`.
    :param site: The page's site type, for the wording of ``UNKNOWN`` findings.
    :param new_id: The run's finding id source.
    :return: The recommendations, in the order of the findings they rest on.
    """
    advice: list[Finding] = []
    no_author = any(
        f.check_id == "peri.author" and f.target == "agreement" and f.summary.startswith(NO_AUTHOR)
        for f in findings
    )
    first_item = next(
        (
            match
            for f in findings
            if f.check_id == "peri.jsonld.article" and f.target == "headline"
            for match in [_ITEM.match(f.summary)]
            if match is not None
        ),
        None,
    )
    item_text = (
        f"its {first_item.group(1)} item (JSON-LD block {first_item.group(2)})"
        if first_item is not None
        else "its Article or BlogPosting item"
    )
    for finding in findings:
        if not (finding.status is Status.OBSERVED and finding.actor in _ACTIONABLE):
            continue
        if finding.check_id == "peri.author":
            if finding.target == "agreement" and finding.summary.startswith(NO_AUTHOR):
                advice.append(
                    _recommend("peri.author.add-author", finding, "", new_id, site, item=item_text)
                )
            continue
        if finding.check_id != "peri.jsonld.article":
            continue
        if not finding.target:
            if not finding.summary.startswith((NOT_SEARCHED, NONE_PARSED)):
                advice.append(
                    _recommend("peri.jsonld.article.add-article", finding, "", new_id, site)
                )
            continue
        prop = finding.target.rsplit(" ", 1)[-1]
        item = _ITEM.match(finding.summary)
        assert item is not None, finding.summary
        kind, block, rest = item.group(1), item.group(2), item.group(3)
        if finding.defect:
            advice.append(
                _recommend(
                    "peri.jsonld.article.fix-date",
                    finding,
                    finding.target,
                    new_id,
                    site,
                    prop=prop,
                    kind=kind,
                    block=block,
                )
            )
            continue
        if prop not in GOOGLE_RECOMMENDED or (prop == "author" and no_author):
            continue
        if rest == ".":
            state = f"has no {prop}"
        elif rest == ", but empty.":
            state = f"has an empty {prop}"
        elif rest == ", but gives no name.":
            state = f"has an {prop} with no name"
        else:
            continue
        advice.append(
            _recommend(
                "peri.jsonld.article.add-property",
                finding,
                finding.target,
                new_id,
                site,
                prop=prop,
                kind=kind,
                block=block,
                meaning=_ARTICLE_MEANING[prop],
                state=state,
            )
        )
    return advice
