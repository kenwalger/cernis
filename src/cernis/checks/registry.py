"""The registry of every check Cernis runs or plans to run (DESIGN.md section 4).

A check's id and version travel with every finding it produces, so a change
to a check shows up as a ``CHECKER`` change rather than a change to the page.
Bump ``version`` whenever a check's behavior changes.
"""

from dataclasses import dataclass

from cernis.model import Family


@dataclass(frozen=True, kw_only=True)
class CheckSpec:
    """The registered identity of one check.

    :param id: Dotted id, prefixed ``peri.`` or ``epi.`` to match the family.
    :param version: The check's version, recorded on every finding.
    :param family: Peritext (on the page) or epitext (around it).
    :param description: What the check looks at, in one line.
    :param implemented: Whether the check can run yet.
    """

    id: str
    version: str
    family: Family
    description: str
    implemented: bool


def _peri(id: str, description: str, version: str = "1") -> CheckSpec:
    """Register a peritext check (implemented in Session 4b).

    :param id: The check id.
    :param description: The one-line description.
    :param version: The check's version.
    :return: The check spec.
    """
    return CheckSpec(
        id=id, version=version, family=Family.PERITEXT, description=description, implemented=True
    )


def _epi(id: str, description: str, implemented: bool = False, version: str = "1") -> CheckSpec:
    """Register an epitext check.

    :param id: The check id.
    :param description: The one-line description.
    :param implemented: Whether it can run yet (Sessions 5a and 5b implement them).
    :param version: The check's version.
    :return: The check spec.
    """
    return CheckSpec(
        id=id,
        version=version,
        family=Family.EPITEXT,
        description=description,
        implemented=implemented,
    )


CHECKS: tuple[CheckSpec, ...] = (
    # Session 11 moved every implemented check but epi.pair.canonical up one
    # version: a page Cernis does not recognize is now owned, assumed (actors
    # AUTHOR, were UNKNOWN), a platform may type it (hosted: UNKNOWN), and the
    # generic extractor finds a body (links, served content, <time> dates).
    # epi.pair.canonical's findings are AUTHOR on any site and read no body.
    _peri("peri.canonical.present", 'A <link rel="canonical"> exists on the page.', version="2"),
    # Session 7 moved each check below whose recommendation an UNKNOWN defect
    # reaches in a run up one version: that recommendation is now worded on a
    # condition (If you control X, ...), never as an unconditional instruction.
    _peri(
        "peri.canonical.single",
        "The page declares exactly one canonical URL.",
        version="3",
    ),
    _peri(
        "peri.canonical.absolute",
        "The canonical URL is absolute and well formed.",
        version="3",
    ),
    _peri(
        "peri.meta.description", "A meta description exists; its length is reported.", version="2"
    ),
    # Version 2 (Session 4d): reports og:type; a missing required property is a
    # defect on a page that uses Open Graph. Version 3 (Session 6e): actors from
    # head_fields.toml, so og:image on DEV is UNKNOWN (was AUTHOR). Version 4
    # (Session 7): conditional wording for UNKNOWN defects.
    _peri(
        "peri.og.core",
        "og:title, og:type, og:description, og:image, and og:url are present.",
        version="5",
    ),
    # Version 2 (Session 5a): a DIFFERENT defect cites the Open Graph protocol.
    # Version 3 (Session 7): conditional wording for UNKNOWN defects.
    _peri("peri.og.url_matches_canonical", "og:url agrees with the canonical URL.", version="4"),
    # Version 2 (Session 4d): a missing or empty lang is a defect (WCAG 2 SC 3.1.1).
    # Version 3 (Session 7): conditional wording for UNKNOWN defects.
    _peri("peri.lang", "The <html> element sets a lang attribute.", version="4"),
    # Version 2 (Session 6e) of the next three: actors from head_fields.toml. On
    # DEV, json-ld and title are UNKNOWN (were PLATFORM), and a robots directive
    # under a crawler's name makes peri.robots.directives UNKNOWN.
    # peri.jsonld.parses version 3 (Session 7): conditional wording for UNKNOWN defects.
    _peri(
        "peri.jsonld.parses",
        "JSON-LD blocks parse as JSON; their @type is reported.",
        version="4",
    ),
    _peri("peri.title", "The <title> and its length are reported.", version="3"),
    _peri(
        "peri.robots.directives",
        "Robots meta tags and the X-Robots-Tag header, reported as facts.",
        # Version 4 (Session 14b): on a cached page's 304, the X-Robots-Tag is the
        # cached response's, which a 304 does not repeat.
        version="4",
    ),
    # Session 9: the GEO/AEO checks, what search and AI answer engines read (claim C-6).
    _peri(
        "peri.jsonld.article",
        "What each Article-type JSON-LD item says: headline, author, dates, image, publisher.",
        version="2",
    ),
    _peri(
        "peri.dates",
        "Every published and modified date the page states, and whether they agree.",
        # Version 3 (Session 11, the Owner's decision): body <time> on hosted pages is AUTHOR.
        version="3",
    ),
    _peri("peri.author", "Every author name the page states, and whether they agree.", version="2"),
    _peri(
        "peri.content.served",
        "The article body's word count in the HTML as served, before any script runs.",
        # Version 3 (Session 11, the Owner's decision): AUTHOR on hosted pages.
        version="3",
    ),
    _epi(
        "epi.pair.canonical",
        "A copy's canonical points at its original; the original's, at itself.",
        implemented=True,
        # Version 2 (Session 8): a redirect counts only when it lands on the same
        # article as the copy, by title; the November 17 false negative.
        version="2",
    ),
    _epi(
        "epi.canonical.resolves",
        "Each canonical URL's status and redirect chain; a defect only for 404 or 410.",
        implemented=True,
        # Version 2 (Session 7): conditional wording for UNKNOWN defects.
        # Version 4 (Session 14b): a cached canonical's 304 is reported as the answer it
        # validated (the cached status), not as 304.
        version="4",
    ),
    _epi(
        "epi.og.image.resolves",
        "The og:image URL's status and content type; a defect for 404, 410, or not an image.",
        implemented=True,
        # Version 2 (Session 6e): the actor is og:image's control (UNKNOWN on DEV, was PLATFORM).
        # Version 3 (Session 7): conditional wording for UNKNOWN defects.
        version="4",
    ),
    _epi(
        "epi.og.image.shared",
        "Audited articles on one site that share an og:image URL; a site fact, never a defect.",
        implemented=True,
        # Version 2 (Session 6e): the actor is og:image's control (UNKNOWN on DEV, was PLATFORM).
        version="3",
    ),
    _epi(
        "epi.robots.access",
        "What robots.txt says for this URL, for * and each AI crawler; never a defect.",
        implemented=True,
        version="2",
    ),
    _epi(
        "epi.sitemap.listed",
        "Whether the site's sitemap lists the URL; a defect only if it lists others nearby.",
        implemented=True,
        # Version 2 (Session 7): conditional wording for UNKNOWN defects.
        version="3",
    ),
    _epi(
        "epi.links.resolve",
        "Each article-body link's status; a defect only for 404 or 410.",
        implemented=True,
        # Version 2 (Session 7): conditional wording for UNKNOWN defects. No run
        # reaches it today (links are AUTHOR wherever an extractor finds them), but
        # what the check can produce changed (the Session 7 audit, aud_BzbIG6RavZ).
        # Version 4 (Session 11, the Owner's decision): AUTHOR on hosted pages.
        # Version 5 (Session 14b): one finding per link target, deduplicated by
        # the finding key's URL normalization, each occurrence in its evidence.
        # Links differing only in a trailing slash or percent-encoding had made
        # two findings with one key, and the run was refused (a RunError).
        version="5",
    ),
    _epi(
        "epi.llms_txt",
        "Whether the site has an llms.txt (a proposal, not a standard); never a defect.",
        implemented=True,
        # Version 3 (Session 14b): a cached llms.txt's 304 is reported with the cached
        # status and Content-Type, not as 304 with no Content-Type.
        version="3",
    ),
)
"""Every registered check, peritext first, in DESIGN.md order."""


SITE_LEVEL: frozenset[str] = frozenset({"epi.og.image.shared", "epi.llms_txt"})
"""Checks whose findings are about a set of audited articles, not one page.

Reports show them in their own "Site" section. Each finding still names one
subject (the first article of the set, in run order) so its key is stable."""

_BY_ID = {spec.id: spec for spec in CHECKS}


def check(check_id: str) -> CheckSpec:
    """Look up a registered check.

    :param check_id: The check id.
    :return: Its spec.
    :raises KeyError: If no check has that id.
    """
    try:
        return _BY_ID[check_id]
    except KeyError:
        raise KeyError(f"no registered check {check_id!r}") from None
