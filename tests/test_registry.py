"""Tests for the check registry in :mod:`cernis.checks.registry`."""

import pytest

from cernis.checks.registry import CHECKS, check
from cernis.model import Family

DESIGN_CHECK_IDS = {
    "peri.canonical.present",
    "peri.canonical.single",
    "peri.canonical.absolute",
    "peri.meta.description",
    "peri.og.core",
    "peri.og.url_matches_canonical",
    "peri.lang",
    "peri.jsonld.parses",
    "peri.title",
    "peri.robots.directives",
    "peri.jsonld.article",
    "peri.dates",
    "peri.author",
    "peri.content.served",
    "epi.pair.canonical",
    "epi.canonical.resolves",
    "epi.og.image.resolves",
    "epi.og.image.shared",
    "epi.robots.access",
    "epi.sitemap.listed",
    "epi.links.resolve",
    "epi.llms_txt",
}

PREFIXES = {Family.PERITEXT: "peri.", Family.EPITEXT: "epi."}
EPITEXT_IMPLEMENTED = {
    "epi.pair.canonical",
    "epi.canonical.resolves",
    "epi.og.image.resolves",
    "epi.og.image.shared",
    "epi.robots.access",
    "epi.sitemap.listed",
    "epi.links.resolve",
    "epi.llms_txt",
}


def test_check_ids_are_unique() -> None:
    """No two checks share an id."""
    ids = [check.id for check in CHECKS]
    assert len(ids) == len(set(ids))


def test_check_ids_match_their_family() -> None:
    """Every id starts with the prefix of its family."""
    for spec in CHECKS:
        assert spec.id.startswith(PREFIXES[spec.family]), spec.id


def test_registry_lists_every_check_in_the_design() -> None:
    """The registry holds exactly the checks planned in DESIGN.md section 4."""
    assert {check.id for check in CHECKS} == DESIGN_CHECK_IDS


def test_every_check_is_implemented() -> None:
    """The ten peritext checks (Sessions 4b and 5b) and six epitext checks (5a and 5b) run.

    Session 4d bumped peri.lang and peri.og.core to version 2, and Session 5a
    peri.og.url_matches_canonical. Session 6e's actors from the head field
    control file bumped peri.og.core to 3, and peri.title, peri.jsonld.parses,
    peri.robots.directives, epi.og.image.resolves, and epi.og.image.shared to
    2. Session 7's conditional wording for UNKNOWN defects moved each check
    whose recommendation an UNKNOWN defect reaches in a run up by one.
    Session 8's same-article rule moved epi.pair.canonical to 2. Session 9
    added peri.jsonld.article, peri.dates, peri.author, peri.content.served,
    and epi.llms_txt at version 1. Session 11 (sites typed owned, assumed, or by
    platform, and the generic body rule) moved every check but epi.pair.canonical
    up by one, and the Owner's decision that a hosted page's body is the author's
    moved peri.dates, peri.content.served, and epi.links.resolve up once more.
    """
    versions = {
        "peri.canonical.present": "2",
        "peri.canonical.single": "3",
        "peri.canonical.absolute": "3",
        "peri.meta.description": "2",
        "peri.og.core": "5",
        "peri.og.url_matches_canonical": "4",
        "peri.lang": "4",
        "peri.jsonld.parses": "4",
        "peri.title": "3",
        "peri.robots.directives": "4",  # Session 14b: a 304 reads the cached X-Robots-Tag
        "peri.jsonld.article": "2",
        "peri.dates": "3",
        "peri.author": "2",
        "peri.content.served": "3",
        "epi.pair.canonical": "2",
        "epi.canonical.resolves": "4",  # Session 14b: a 304 is the answer it validated
        "epi.og.image.resolves": "4",
        "epi.og.image.shared": "3",
        "epi.robots.access": "2",
        "epi.sitemap.listed": "3",
        "epi.links.resolve": "5",  # Session 14b: one finding per link target
        "epi.llms_txt": "3",  # Session 14b: a 304 is the answer it validated
    }
    for spec in CHECKS:
        assert spec.version == versions.get(spec.id, "1"), spec.id
        implemented = spec.family is Family.PERITEXT or spec.id in EPITEXT_IMPLEMENTED
        assert spec.implemented is implemented, spec.id


def test_check_looks_up_by_id() -> None:
    """check() returns the registered spec, and refuses an unknown id."""
    assert check("peri.title").id == "peri.title"
    with pytest.raises(KeyError):
        check("peri.nonexistent")


def test_descriptions_are_one_line() -> None:
    """Every check has a non-blank, single-line description."""
    for spec in CHECKS:
        assert spec.description.strip(), spec.id
        assert "\n" not in spec.description, spec.id
