"""Who controls each head field, by site type (DESIGN.md section 5, decision 2).

The control file is ``cernis/data/head_fields.toml``. For each site type
(``dev``, ``wordpress``, ``owned``, ``hosted``, ``generic``) it gives a default
control and
a list of fields, each by exact ``name`` or by an ``fnmatch`` ``pattern``, with
its control (``AUTHOR``, ``PLATFORM``, or ``UNKNOWN``) and its source. An exact
name wins over a pattern, a pattern over the default, and patterns are tried
in file order.

The file's ``version`` is part of the classifier's version
(:func:`classifier_version`), recorded in every run record and every diff, so
a change to the file is a ``CHECKER`` change.

A platform plugin that defines its own site type may give controls for it in
the same shape as one ``[site.<type>]`` section (:func:`set_site_controls`,
``docs/PLATFORMS.md``); a type with none is ``UNKNOWN`` throughout.
"""

import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from fnmatch import fnmatchcase
from functools import cache
from importlib.resources import files

from cernis.model import Actor

HISTORY_VERSION = "4"
"""The version of the history code: matching, classification, and causes.

Version 2 (Session 6c's audit): causes must be shown, the cited receipt is
compared, and ``--from`` must precede ``--to``.

Version 3 (Session 6e): a frame change on a WordPress page is
``AUTHOR_FRAME``, on DEV ``PLATFORM_RENDERING``, elsewhere ``UNCLASSIFIED``.
An owned page has no body, so its changes stay ``UNCLASSIFIED``; the rule
names ``owned`` for the day an owned extractor finds one.

Version 4 (Session 11): a snapshot's site type is read from its own
``site_type`` when it has one (:func:`site_of`), so a page Cernis assumed
``owned`` is classified as owned (a frame change ``AUTHOR_FRAME``), and a
``hosted`` page as hosted (``UNKNOWN`` fields, so ``UNCLASSIFIED``)."""

SITES = ("dev", "wordpress", "owned", "hosted", "generic")
"""The site types a snapshot can belong to, as the control file names them."""


class HeadFieldsError(ValueError):
    """Raised when the head field control file is malformed."""


@dataclass(frozen=True, kw_only=True)
class FieldRule:
    """One field's control.

    :param control: Who controls the field.
    :param source: Why: the documentation or observation it rests on.
    :param name: The exact field name, or ``None`` for a pattern.
    :param pattern: An ``fnmatch`` pattern, or ``None`` for an exact name.
    """

    control: Actor
    source: str
    name: str | None = None
    pattern: str | None = None


@dataclass(frozen=True, kw_only=True)
class SiteControl:
    """The controls for one site type.

    :param default: The control of any field no rule names.
    :param source: Why the default is what it is.
    :param rules: The rules, in file order.
    """

    default: Actor
    source: str
    rules: tuple[FieldRule, ...] = ()

    def control(self, field: str) -> tuple[Actor, str]:
        """Say who controls a field, and why.

        :param field: A head field name, such as ``meta:name:description``.
        :return: The control and its source.
        """
        for rule in self.rules:
            if rule.name == field:
                return rule.control, rule.source
        for rule in self.rules:
            if rule.pattern is not None and fnmatchcase(field, rule.pattern):
                return rule.control, rule.source
        return self.default, self.source


@dataclass(frozen=True, kw_only=True)
class HeadFieldControl:
    """The whole control file.

    :param version: The file's version.
    :param sites: The controls, by site type.
    """

    version: int
    sites: Mapping[str, SiteControl]

    def control(self, site: str, field: str) -> tuple[Actor, str]:
        """Say who controls a field on a site type, and why.

        :param site: The site type (:data:`SITES`).
        :param field: The field name.
        :return: The control and its source; ``UNKNOWN`` for a site type the
            file does not describe.
        """
        rules = self.sites.get(site) or _PLUGIN_SITES.get(site)
        if rules is None:
            return Actor.UNKNOWN, f"the control file does not describe site type {site!r}"
        return rules.control(field)


def _actor(value: object, where: str) -> Actor:
    """Read a control.

    :param value: The value from the file.
    :param where: Where it was, for the message.
    :return: The actor.
    :raises HeadFieldsError: If it is not ``AUTHOR``, ``PLATFORM``, or ``UNKNOWN``.
    """
    if not isinstance(value, str) or value not in Actor.__members__:
        raise HeadFieldsError(
            f"{where}: control must be AUTHOR, PLATFORM, or UNKNOWN, got {value!r}"
        )
    return Actor(value)


def _source(value: object, where: str) -> str:
    """Read a source.

    :param value: The value from the file.
    :param where: Where it was, for the message.
    :return: The source.
    :raises HeadFieldsError: If it is missing or blank.
    """
    if not isinstance(value, str) or not value.strip():
        raise HeadFieldsError(f"{where}: every entry needs a source")
    return value


def site_control(raw: Mapping[str, object], where: str) -> SiteControl:
    """Read one site type's controls: a ``default``, a ``source``, and ``field`` rules.

    :param raw: The section, as TOML gives it.
    :param where: Where it is, for messages.
    :return: The controls.
    :raises HeadFieldsError: If a rule is malformed (see :func:`load_head_fields`).
    """
    rules: list[FieldRule] = []
    names: set[str] = set()
    entries = raw.get("field", [])
    if not isinstance(entries, list):
        raise HeadFieldsError(f"{where}.field: must be a list of tables")
    for number, entry in enumerate(entries, start=1):
        here = f"{where}.field {number}"
        if not isinstance(entry, dict):
            raise HeadFieldsError(f"{here}: must be a table")
        name, pattern = entry.get("name"), entry.get("pattern")
        if (name is None) == (pattern is None) or not all(
            part is None or (isinstance(part, str) and part) for part in (name, pattern)
        ):
            raise HeadFieldsError(f"{here}: give exactly one of name and pattern")
        if name is not None:
            if name in names:
                raise HeadFieldsError(f"{here}: field {name!r} is listed twice")
            names.add(name)
        rules.append(
            FieldRule(
                control=_actor(entry.get("control"), here),
                source=_source(entry.get("source"), here),
                name=name,
                pattern=pattern,
            )
        )
    return SiteControl(
        default=_actor(raw.get("default"), where),
        source=_source(raw.get("source"), where),
        rules=tuple(rules),
    )


_PLUGIN_SITES: dict[str, SiteControl] = {}
"""Controls for site types that platform plugins define, by name (Session 11)."""


def parse_site_controls(raw: object, *, where: str) -> SiteControl:
    """Read a plugin's controls for its own site type, registering nothing.

    :param raw: The controls, shaped like one ``[site.<type>]`` section.
    :param where: Who gives them, for messages.
    :return: The controls.
    :raises HeadFieldsError: If they are malformed.
    """
    if not isinstance(raw, Mapping):
        raise HeadFieldsError(f"{where}: head_fields must be a table")
    return site_control(raw, f"{where}: head_fields")


def set_site_controls(site: str, control: SiteControl | None) -> None:
    """Register a plugin's controls for its own site type, or clear them.

    :param site: The site type, already defined by the plugin; never a built-in.
    :param control: The controls, or ``None`` for none (``UNKNOWN`` throughout).
    :raises HeadFieldsError: If ``site`` is a type the control file describes.
    """
    if site in SITES:
        raise HeadFieldsError(f"site type {site!r} is described by the control file")
    if control is None:
        _PLUGIN_SITES.pop(site, None)
    else:
        _PLUGIN_SITES[site] = control


def load_head_fields(text: str) -> HeadFieldControl:
    """Parse a head field control file.

    :param text: The TOML.
    :return: The controls.
    :raises HeadFieldsError: If the file is malformed: a bad version, an
        unknown or missing site type, an unknown control, an entry with no
        source, a rule with neither or both of ``name`` and ``pattern``, or a
        name listed twice for one site type.
    """
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise HeadFieldsError(f"not TOML: {exc}") from exc
    version = data.get("version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise HeadFieldsError(f"version must be a positive integer, got {version!r}")
    raw_sites = data.get("site", {})
    if not isinstance(raw_sites, dict):
        raise HeadFieldsError("site must be a table")
    sites: dict[str, SiteControl] = {}
    for site, raw in raw_sites.items():
        where = f"site.{site}"
        if site not in SITES or not isinstance(raw, dict):
            raise HeadFieldsError(f"{where}: unknown site type")
        sites[site] = site_control(raw, where)
    missing = [site for site in SITES if site not in sites]
    if missing:
        raise HeadFieldsError(f"site types not described: {', '.join(missing)}")
    return HeadFieldControl(version=version, sites=sites)


@cache
def head_field_control() -> HeadFieldControl:
    """Load the control file shipped with Cernis, once.

    :return: The controls.
    """
    text = files("cernis.data").joinpath("head_fields.toml").read_text(encoding="utf-8")
    return load_head_fields(text)


def classifier_version() -> str:
    """Name the version of the change classifier.

    :return: ``<history version>+h<control file version>+p<platforms version>``,
        such as ``4+h2+p2``. The platforms version (Session 11) covers the
        built-in platforms and the selection rules, which decide a page's site
        type and so its actors.
    """
    return f"{HISTORY_VERSION}+h{head_field_control().version}+p{platforms_version()}"


def platforms_version() -> str:
    """Return the built-in platforms' and selection rules' version.

    :return: The version (``cernis.platforms.builtin.PLATFORMS_VERSION``).
    """
    from cernis.platforms.builtin import PLATFORMS_VERSION

    return PLATFORMS_VERSION


def site_of(extractor_id: str, selection: str, site_type: object = None) -> str:
    """Say which site type a snapshot belongs to.

    A snapshot from Session 11 on records its site type, which is used as it
    is. For an older one, the type is inferred from how it was extracted: an
    owned page used the generic extractor, chosen by a declaration or a
    prefix rule; a page with no site type used it by default.

    :param extractor_id: The snapshot's extractor id.
    :param selection: How the extractor was chosen.
    :param site_type: The snapshot's recorded ``site_type``, if any.
    :return: The site type's name: ``dev``, ``wordpress``, ``owned``,
        ``hosted``, a plugin's type, or ``generic``.
    """
    if isinstance(site_type, str) and site_type:
        return site_type
    if extractor_id == "dev.article":
        return "dev"
    if extractor_id == "wordpress.entry":
        return "wordpress"
    if selection in ("declared", "prefix"):
        return "owned"
    return "generic"
