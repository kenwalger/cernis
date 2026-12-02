"""The built-in platforms (Session 11; DESIGN.md section 3, "Platforms").

Each is registered through the same interface as a third-party plugin, in
this order, and each rule rests on a source read on 2026-12-01 (DESIGN.md
lists them):

- **Hosts the author deploys to**, site type ``owned``: GitHub Pages
  (``*.github.io``), GitLab Pages (``*.gitlab.io``), Netlify
  (``*.netlify.app``), Vercel (``*.vercel.app``), and Cloudflare Pages
  (``*.pages.dev``). Each serves what its user deploys.
- **Hosted platforms**, site type ``hosted`` (the platform controls the page
  template; actors ``UNKNOWN``): Medium (``medium.com`` and its
  subdomains), Hashnode (``*.hashnode.dev``), Substack (``*.substack.com``),
  Ghost (``*.ghost.io``, or a ``Ghost`` generator: self-hosted or Ghost(Pro),
  which Cernis cannot tell apart), WordPress.com (``*.wordpress.com``, or the
  generator ``WordPress.com``), itch.io (``*.itch.io``), and Blogger
  (``*.blogspot.com``, or the generator ``blogger``).
- **Self-hosted WordPress**, site type ``wordpress`` (its own extractor): a
  generator starting ``WordPress`` other than ``WordPress.com``, or a
  stylesheet or script under ``/wp-content/`` on the page's own host.

A user's subdomain matches; the bare platform domain does not, except
``medium.com``, where Medium serves posts itself.
"""

from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

from cernis.parse.extractors import SiteType
from cernis.platforms.base import PageSignals, Platform, PlatformMatch, Signal


def host_of(url: str) -> str:
    """Return a URL's host, lowercase.

    :param url: The URL.
    :return: The host, or ``""`` if the URL has none.
    """
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def under(host: str, domain: str) -> bool:
    """Tell whether a host is a subdomain of a domain (not the domain itself).

    :param host: The host, lowercase.
    :param domain: The domain, lowercase.
    :return: Whether ``host`` ends in ``.`` and the domain.
    """
    return host.endswith("." + domain) and len(host) > len(domain) + 1


@dataclass(frozen=True, kw_only=True)
class HostPlatform:
    """A platform recognized by its hosts alone, and optionally by a generator.

    :param id: The platform id.
    :param version: Its version.
    :param name: Its name, for the evidence.
    :param site: The site type a match gives.
    :param domains: Domains whose subdomains are this platform's.
    :param exact: Hosts that are this platform's themselves.
    :param generators: Lowercase prefixes of a ``generator`` meta tag that
        mean this platform, on any host.
    :param note: Added to the evidence of a generator match, or ``""``.
    """

    id: str
    version: str
    name: str
    site: SiteType
    domains: tuple[str, ...]
    exact: tuple[str, ...] = ()
    generators: tuple[str, ...] = ()
    note: str = ""

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Match the platform's hosts, then (with a page) its generator.

        :param url: The page's URL.
        :param page: The fetched page, or ``None``.
        :return: The match, or ``None``.
        """
        host = host_of(url)
        if host in self.exact or any(under(host, domain) for domain in self.domains):
            return PlatformMatch(
                site=self.site, signal=Signal.HOST, evidence=f"host {host} ({self.name})"
            )
        if page is None:
            return None
        for generator in page.generators:
            if any(generator.lower().startswith(prefix) for prefix in self.generators):
                evidence = f"generator meta: {generator}"
                return PlatformMatch(
                    site=self.site,
                    signal=Signal.PAGE,
                    evidence=f"{evidence}; {self.note}" if self.note else evidence,
                )
        return None


@dataclass(frozen=True, kw_only=True)
class SelfHostedWordPress:
    """Self-hosted WordPress, recognized by its generator or its ``/wp-content/`` paths.

    :param id: The platform id.
    :param version: Its version.
    """

    id: str = "wordpress"
    version: str = "1"

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Match a WordPress generator, else an asset under /wp-content/ on the page's host.

        :param url: The page's URL.
        :param page: The fetched page, or ``None`` (then never a match).
        :return: The match, or ``None``; never for a ``WordPress.com`` generator.
        """
        if page is None:
            return None
        if any(g.lower().startswith("wordpress.com") for g in page.generators):
            return None
        for generator in page.generators:
            if generator.lower().startswith("wordpress"):
                return PlatformMatch(
                    site=SiteType.WORDPRESS,
                    signal=Signal.PAGE,
                    evidence=f"generator meta: {generator}",
                )
        # Stylesheets and scripts only: a static site migrated from WordPress
        # keeps /wp-content/uploads images in its posts (the Session 11 audit).
        for node in page.tree.css("link[href], script[src]"):
            value = (node.attributes.get("href" if node.tag == "link" else "src") or "").strip()
            try:
                resource = urljoin(page.url, value)
                parts = urlsplit(resource)
                host = (parts.hostname or "").lower()
            except ValueError:
                continue
            if value and host == page.host and "/wp-content/" in parts.path:
                return PlatformMatch(
                    site=SiteType.WORDPRESS,
                    signal=Signal.PAGE,
                    evidence=f"an asset under /wp-content/ on the page's own host: {resource}",
                )
        return None


PLATFORMS_VERSION = "2"
"""The version of the built-in platforms and the selection rules, part of the
classifier's version (``+p``), so a change to either is a ``CHECKER`` change in
history. Version 1 (Session 11): the first twelve and the selection order,
never recorded. Version 2 (Session 11, the Owner's decisions): itch.io, and a
host match carried through a redirect."""

GHOST_NOTE = (
    "a Ghost site on its own domain may be self-hosted or Ghost(Pro), which Cernis "
    "cannot tell apart, so its control is UNKNOWN"
)

BUILTINS: tuple[Platform, ...] = (
    HostPlatform(
        id="github-pages",
        version="1",
        name="GitHub Pages",
        site=SiteType.OWNED,
        domains=("github.io",),
    ),
    HostPlatform(
        id="gitlab-pages",
        version="1",
        name="GitLab Pages",
        site=SiteType.OWNED,
        domains=("gitlab.io",),
    ),
    HostPlatform(
        id="netlify", version="1", name="Netlify", site=SiteType.OWNED, domains=("netlify.app",)
    ),
    HostPlatform(
        id="vercel", version="1", name="Vercel", site=SiteType.OWNED, domains=("vercel.app",)
    ),
    HostPlatform(
        id="cloudflare-pages",
        version="1",
        name="Cloudflare Pages",
        site=SiteType.OWNED,
        domains=("pages.dev",),
    ),
    HostPlatform(
        id="medium",
        version="1",
        name="Medium",
        site=SiteType.HOSTED,
        domains=("medium.com",),
        exact=("medium.com",),
    ),
    HostPlatform(
        id="hashnode", version="1", name="Hashnode", site=SiteType.HOSTED, domains=("hashnode.dev",)
    ),
    HostPlatform(
        id="substack",
        version="1",
        name="Substack",
        site=SiteType.HOSTED,
        domains=("substack.com",),
    ),
    HostPlatform(
        id="ghost",
        version="1",
        name="Ghost(Pro)",
        site=SiteType.HOSTED,
        domains=("ghost.io",),
        generators=("ghost ",),
        note=GHOST_NOTE,
    ),
    HostPlatform(
        id="wordpress-com",
        version="1",
        name="WordPress.com",
        site=SiteType.HOSTED,
        domains=("wordpress.com",),
        generators=("wordpress.com",),
    ),
    HostPlatform(
        id="itch-io",
        version="1",
        name="itch.io",
        site=SiteType.HOSTED,
        domains=("itch.io",),
    ),
    HostPlatform(
        id="blogger",
        version="1",
        name="Blogger",
        site=SiteType.HOSTED,
        domains=("blogspot.com",),
        generators=("blogger",),
    ),
    SelfHostedWordPress(),
)
"""The built-in platforms, in their matching order."""
