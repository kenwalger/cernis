"""Loading platforms and choosing a page's site type (Session 11, DESIGN.md section 3).

**Loading.** The built-in platforms come first, in their own order, then
third-party plugins from the ``cernis.platforms`` entry-point group
(:func:`importlib.metadata.entry_points`). The entry points are read in order
of name (then value), so which of two plugins with one id wins does not depend
on the environment, and the plugins that load are sorted by id. An entry
point may name a platform instance or a class taking no arguments. Each
plugin's ``id`` and ``version`` are read once, at load, and used from then
on. A plugin is skipped, and the skip kept as a fact (:class:`PlatformSkip`),
when reading the entry points fails, or it raises while loading, is not a
platform (no text ``id`` or ``version``, or no ``match``), reuses an id,
claims a site type another plugin owns, or gives controls that do not load.
Everything is checked before anything is registered: never a crash, never a
silent change.

**Choosing.** :meth:`Platforms.resolve` applies the selection order:

1. a declared site type (``--site-type`` or the pair map);
2. the longest matching ``[[site]]`` prefix;
3. a known host (``dev.to``), or a platform's host match;
4. a platform's page-signal match (after the fetch);
5. ``owned``, assumed.

Within a step, the first platform in the order that matches is used, and
every other platform that matched in that step is recorded with it. A
platform that raises while matching, or answers with anything but a
well-formed :class:`PlatformMatch` (a page signal before the fetch counts as
malformed), counts as no match for that page, and each such call is counted
in the run's skips. After the fetch, the host step is not asked again when
the page answered at the URL it was requested at. When it answered at
another URL, the final URL's host and the final page's signals come first;
if neither matches, a host match on the requested URL is carried to the
final page, with the evidence "matched by host on the requested URL, then
redirected to the final host" (the Owner's decision).

**Site types plugins define** have one owner each, the plugin id that first
defined it in the process; a plugin that loads without controls leaves its
type ``UNKNOWN`` throughout, whatever an earlier load registered.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from importlib.metadata import entry_points
from typing import cast
from urllib.parse import urlsplit

from cernis.history.fields import parse_site_controls, set_site_controls
from cernis.model import ExtractorSelection, ModelError, PlatformRef, PlatformSkip
from cernis.parse.extractors import (
    GENERIC,
    Extractor,
    SitePrefix,
    SiteType,
    extractor_for,
    resolve_site,
)
from cernis.platforms.base import PageSignals, Platform, PlatformMatch, Signal
from cernis.platforms.builtin import BUILTINS

__all__ = ["GROUP", "Platforms", "Resolution", "entry_points", "load_platforms"]

GROUP = "cernis.platforms"
"""The entry-point group third-party platforms register in."""

_TYPE_OWNERS: dict[str, str] = {}
"""Which plugin id owns each site type a plugin defined, in this process."""


@dataclass(frozen=True, kw_only=True)
class Resolution:
    """How a page's site type and extractor were chosen.

    :param url: The URL it was resolved for.
    :param site: The site type.
    :param selection: Which step of the order chose it.
    :param extractor: The extractor to use.
    :param platform: The platform that matched, for ``detected``.
    :param signal: What it matched on, for ``detected``.
    """

    url: str
    site: SiteType
    selection: ExtractorSelection
    extractor: Extractor
    platform: PlatformRef | None = None
    signal: Signal | None = None


@dataclass(frozen=True, kw_only=True)
class _Entry:
    """A loaded platform with the id and version read once, at load.

    :param id: The id.
    :param version: The version.
    :param platform: The platform.
    """

    id: str
    version: str
    platform: Platform


class Platforms:
    """The platforms of one run, in order, with the skips the run records.

    :param entries: The platforms, in matching order, with their metadata.
    :param load_skips: The plugins skipped while loading.
    """

    def __init__(self, entries: Sequence[_Entry], load_skips: Sequence[PlatformSkip] = ()) -> None:
        self._entries = tuple(entries)
        self._load_skips = tuple(load_skips)
        self._errors: dict[tuple[str, str, str], int] = {}

    @property
    def loaded(self) -> tuple[Platform, ...]:
        """The platforms, in matching order."""
        return tuple(entry.platform for entry in self._entries)

    @property
    def ids(self) -> tuple[str, ...]:
        """The platforms' ids, as read at load, in matching order."""
        return tuple(entry.id for entry in self._entries)

    def skips(self) -> tuple[PlatformSkip, ...]:
        """List every skip so far: loading first, then the rest, in first-seen order.

        :return: The skips.
        """
        later = tuple(
            PlatformSkip(platform_id=pid, stage=stage, error_type=kind, count=count)
            for (pid, stage, kind), count in self._errors.items()
        )
        return self._load_skips + later

    def record(self, platform_id: str, stage: str, error_type: str) -> None:
        """Count one error of a loaded platform (``match``, or ``extract`` from the run).

        :param platform_id: The platform's id.
        :param stage: ``match`` or ``extract``.
        :param error_type: The exception's class name.
        """
        key = (platform_id, stage, error_type)
        self._errors[key] = self._errors.get(key, 0) + 1

    def _match(self, entry: _Entry, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Ask one platform, counting a raise or a malformed answer as a skip.

        :param entry: The platform.
        :param url: The page's URL.
        :param page: The page, or ``None``.
        :return: Its match, or ``None``.
        """
        try:
            found = entry.platform.match(url, page)
        except Exception as exc:  # aqg: top-level boundary
            # A plugin's bug must not stop the run or change it silently: the
            # page is resolved without it, and the skip is a fact in the run.
            self.record(entry.id, "match", type(exc).__name__)
            return None
        problem = _malformed(found, page)
        if problem is not None:
            self.record(entry.id, "match", problem)
            return None
        return found

    def resolve(
        self,
        url: str,
        *,
        declared: SiteType | None = None,
        prefixes: Sequence[SitePrefix] = (),
        page: PageSignals | None = None,
        before: "Resolution | None" = None,
    ) -> Resolution:
        """Choose a page's site type and extractor by the selection order.

        :param url: The page's URL (requested before the fetch; answered after).
        :param declared: The declared site type, if any.
        :param prefixes: Prefix rules from the pair map.
        :param page: The fetched page, or ``None`` before the fetch.
        :param before: The resolution made before the fetch; when it was for
            the same URL, its host step is used rather than asked again.
        :return: The resolution.
        """
        site, selection = resolve_site(url, declared, prefixes)
        if selection is not ExtractorSelection.ASSUMED:
            return Resolution(
                url=url, site=site, selection=selection, extractor=extractor_for(site)
            )
        steps: tuple[PageSignals | None, ...]
        if page is not None and before is not None and before.url == url:
            if before.selection is ExtractorSelection.DETECTED:
                return before
            steps = (page,)
        else:
            steps = (None,) if page is None else (None, page)
        for seen in steps:
            found = self._step(url, seen)
            if found is not None:
                return found
        carried = _carried(url, page, before)
        if carried is not None:
            return carried
        return Resolution(
            url=url, site=SiteType.OWNED, selection=ExtractorSelection.ASSUMED, extractor=GENERIC
        )

    def _step(self, url: str, page: PageSignals | None) -> Resolution | None:
        """Ask every platform once, for one step of the order.

        :param url: The page's URL.
        :param page: The page, or ``None`` for the host step.
        :return: The first match's resolution, or ``None``.
        """
        matches = [
            (entry, found)
            for entry in self._entries
            if (found := self._match(entry, url, page)) is not None
        ]
        for position, (entry, found) in enumerate(matches):
            try:
                ref = PlatformRef(
                    id=entry.id,
                    version=entry.version,
                    signal=found.signal.value,
                    evidence=found.evidence,
                    others=tuple(
                        f"{other.id} {other.version}: {also.evidence}"
                        for other, also in matches[position + 1 :]
                    ),
                )
            except ModelError:
                self.record(entry.id, "match", ModelError.__name__)
                continue
            return Resolution(
                url=url,
                site=found.site,
                selection=ExtractorSelection.DETECTED,
                extractor=found.extractor or extractor_for(found.site),
                platform=ref,
                signal=found.signal,
            )
        return None


CARRIED = "matched by host on the requested URL, then redirected to the final host"
"""The evidence of a host match carried through a redirect (the Owner's decision)."""


def _carried(url: str, page: PageSignals | None, before: Resolution | None) -> Resolution | None:
    """Carry a host match on the requested URL to the page it redirected to.

    Used only when the final page matched nothing itself (no host match on
    the final URL, no page signal). For an owned static host, the author set
    up the redirect; for a hosted platform, it is the custom domain the page
    cannot otherwise show (the Owner's decision, Session 11).

    :param url: The final URL.
    :param page: The final page, or ``None`` before the fetch.
    :param before: The resolution made before the fetch.
    :return: The carried resolution, or ``None``.
    """
    if page is None or before is None or before.url == url:
        return None
    ref = before.platform
    if before.selection is not ExtractorSelection.DETECTED or ref is None:
        return None
    if before.signal is not Signal.HOST:
        return None
    hosts = f"{_host(before.url)} to {_host(url)}"
    return Resolution(
        url=url,
        site=before.site,
        selection=ExtractorSelection.DETECTED,
        extractor=before.extractor,
        platform=PlatformRef(
            id=ref.id,
            version=ref.version,
            signal=ref.signal,
            evidence=f"{CARRIED} ({hosts}); {ref.evidence}",
        ),
        signal=Signal.HOST,
    )


def _host(url: str) -> str:
    """Return a URL's host, lowercase.

    :param url: The URL.
    :return: The host, or ``""``.
    """
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def _malformed(found: object, page: PageSignals | None) -> str | None:
    """Say what is wrong with a platform's answer, if anything.

    :param found: The answer.
    :param page: The page it was asked about, or ``None`` before the fetch.
    :return: ``None`` for ``None`` or a well-formed match; else ``TypeError``
        for a wrong type, ``ValueError`` for a wrong value (blank evidence, or
        a page signal before the fetch).
    """
    if found is None:
        return None
    if not isinstance(found, PlatformMatch):
        return TypeError.__name__
    if not isinstance(found.site, SiteType) or not isinstance(found.signal, Signal):
        return TypeError.__name__
    if not isinstance(found.evidence, str):
        return TypeError.__name__
    if found.extractor is not None and not isinstance(found.extractor, Extractor):
        return TypeError.__name__
    if not found.evidence.strip() or (page is None and found.signal is Signal.PAGE):
        return ValueError.__name__
    return None


def _check(candidate: object, taken: set[str]) -> _Entry:
    """Check a loaded object completely, then register its site type and controls.

    :param candidate: What the entry point gave (an instance).
    :param taken: The ids already loaded.
    :return: The platform, with its id and version as read now.
    :raises TypeError: If it lacks a text ``id`` or ``version``, or a ``match``,
        or gives ``head_fields`` without a ``site_type``.
    :raises ValueError: If its id is taken, its site type is malformed,
        built-in, or another plugin's, or its controls do not load.
    """
    pid, version = getattr(candidate, "id", None), getattr(candidate, "version", None)
    if not (isinstance(pid, str) and pid and isinstance(version, str) and version):
        raise TypeError("a platform needs a text id and version")
    if not callable(getattr(candidate, "match", None)):
        raise TypeError("a platform needs a match method")
    if pid in taken:
        raise ValueError(f"platform id {pid!r} is already loaded")
    site_type = getattr(candidate, "site_type", None)
    raw = getattr(candidate, "head_fields", None)
    if site_type is None:
        if raw is not None:
            raise TypeError("head_fields needs a site_type of the platform's own")
        return _Entry(id=pid, version=version, platform=cast("Platform", candidate))
    SiteType.check_name(site_type)
    owner = _TYPE_OWNERS.get(site_type)
    if owner is not None and owner != pid:
        raise ValueError(f"site type {site_type!r} belongs to platform {owner!r}")
    controls = None if raw is None else parse_site_controls(raw, where=f"platform {pid}")
    defined = SiteType.define(site_type)
    _TYPE_OWNERS[site_type] = pid
    set_site_controls(defined.value, controls)
    return _Entry(id=pid, version=version, platform=cast("Platform", candidate))


def load_platforms(entry_points: Iterable[object] | None = None) -> Platforms:
    """Load the built-in platforms, then the installed plugins.

    :param entry_points: The plugins' entry points (each with a ``name``, a
        ``value``, and a ``load()``); ``None`` reads the ``cernis.platforms``
        group.
    :return: The platforms, with every load skip recorded.
    """
    builtins = [_Entry(id=p.id, version=p.version, platform=p) for p in BUILTINS]
    skips: list[PlatformSkip] = []
    try:
        found = list(_installed() if entry_points is None else entry_points)
    except Exception as exc:  # aqg: top-level boundary
        # An unreadable installation is a fact; the built-ins still run.
        skips.append(PlatformSkip(platform_id=GROUP, stage="load", error_type=type(exc).__name__))
        found = []
    found.sort(
        key=lambda point: (str(getattr(point, "name", "")), str(getattr(point, "value", "")))
    )
    taken = {entry.id for entry in builtins}
    plugins: list[_Entry] = []
    for point in found:
        name = str(getattr(point, "name", "") or "unnamed")
        try:
            loaded = point.load()  # type: ignore[attr-defined]
            entry = _check(loaded() if isinstance(loaded, type) else loaded, taken)
        except Exception as exc:  # aqg: top-level boundary
            # Any failure to load a plugin is recorded and the plugin left out.
            skips.append(
                PlatformSkip(platform_id=name, stage="load", error_type=type(exc).__name__)
            )
            continue
        taken.add(entry.id)
        plugins.append(entry)
    plugins.sort(key=lambda entry: entry.id)
    return Platforms((*builtins, *plugins), skips)


def _installed() -> Iterable[object]:
    """Read the installed plugins' entry points.

    :return: The ``cernis.platforms`` group's entry points.
    """
    return entry_points(group=GROUP)
