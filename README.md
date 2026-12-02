<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/kenwalger/cernis/main/img/cernis-mark-dark.png">
  <img alt="Cernis" src="https://raw.githubusercontent.com/kenwalger/cernis/main/img/cernis-mark-light.png" width="96">
</picture>

---

# Cernis

**Cernis** is pronounced *KER-nis*, the classical Latin, with a hard C. It comes
from *cernere*, "to discern."

> *Primum cerne, deinde suade.* (First discern, then advise.)

Cernis is a content discoverability auditor for published articles. Give it the
URL of a published article, and it fetches the page politely, runs deterministic
checks on it, and reports what search engines and AI answer engines can read
there, in findings that keep three things apart:

- **Observed:** a condition verified directly, with evidence. "The page declares
  no `lang` attribute."
- **Recommendation:** a suggested change, always based on an observation, and
  never a predicted outcome. "Add a `lang` attribute to the `<html>` element."
  Never "this will improve your ranking."
- **Not determinable** (*non liquet*): a question Cernis cannot answer from what
  it can see, with the reason. "Whether AI assistants cite this article cannot
  be determined from the page."

Every finding also says who can act on it (the author, the platform, or unknown)
and carries a receipt: the URL fetched, when, a hash of what came back, and the
evidence. No scores, no grades, no predicted outcomes.

## Status

**Pre-release, under active development.** Working today:

- single-page audits;
- the cross-post pair check;
- recognizing the platform a page is on, with plugins for others;
- structured data, dates, and authorship;
- robots.txt access for AI crawlers;
- sitemaps, broken links, and `llms.txt`;
- a tamper-evident store of every run, with history and diffs across runs.

The version on PyPI (0.0.1) only reserves the name, so install from source for
now. Expect commands and report formats to change before 0.1.0.

## Install from source

Requires Python 3.12 or later and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/kenwalger/cernis.git
cd cernis
uv sync
uv run cernis --version
```

## Usage

Audit a page and print a Markdown report:

```bash
uv run cernis audit https://dev.to/<user>/<article-slug>
```

Cernis works out what kind of site a page is on, in this order:

1. a site type you declare (`--site-type`, or a map entry);
2. a `[[site]]` prefix in a map file;
3. a host it knows (`dev.to`) or a platform's host (GitHub Pages, GitLab
   Pages, Netlify, Vercel, Cloudflare Pages, Medium, Hashnode, Substack,
   Ghost(Pro), WordPress.com, itch.io, Blogger), kept through a redirect to
   a domain it does not recognize;
4. a platform's sign in the page, such as a self-hosted WordPress
   `generator` tag;
5. otherwise it assumes the site is yours (`owned`), and the report says so
   once per site: "Site type: owned (assumed: Cernis did not recognize this
   site; declare it with `--site-type` or a map entry to confirm)."

To confirm or correct it, declare the site type:

```bash
uv run cernis audit https://example.com/blog/my-post/ --site-type wordpress
```

The site types are `dev`, `wordpress`, `owned` (a site you fully control),
and `hosted` (a platform that controls the page template, such as Medium).
Other platforms can be added as plugins: see
[docs/PLATFORMS.md](docs/PLATFORMS.md).

Or declare site types once, in a map file, and reuse it
(see [docs/PAIR-MAP.md](docs/PAIR-MAP.md)):

```toml
[[site]]
prefix = "https://www.example.com/blog/"
type = "wordpress"
```

```bash
uv run cernis audit https://www.example.com/blog/my-post/ --map cernis-map.toml
```

Check a cross-post: audit the original and its copy, then check that the
copy's canonical URL names the original, and that it leads to the same article:

```bash
uv run cernis pair --original https://www.example.com/blog/my-post/ \
  --copy https://dev.to/<user>/<article-slug> --map cernis-map.toml
uv run cernis pairs --map cernis-map.toml    # every [[pair]] in the map
```

A pair in the map names one original and either one `copy` or several
`copies`, each audited as its own pair:

```toml
[[pair]]
original = { url = "https://www.example.com/blog/my-post/" }
copies = [
  { url = "https://dev.to/<user>/<article-slug>" },
  { url = "https://coderlegion.com/<id>/<article-slug>" },
]
```

Or let Cernis find your cross-posts: every DEV article whose canonical URL
names a page elsewhere is paired with that page. `--list-only` shows what it
would audit and stops:

```bash
uv run cernis pairs --from-dev-user <user> --list-only --limit 10
uv run cernis pairs --from-dev-user <user> --map cernis-map.toml
uv run cernis audit --from-sitemap https://www.example.com/sitemap.xml --include-prefix https://www.example.com/blog/
```

For a site you fully control that is neither DEV nor WordPress, `owned` is
what Cernis assumes; declaring it (`--site-type owned`, or `type = "owned"`
in the map) confirms it and removes the note from the report.

Other useful commands:

```bash
uv run cernis audit <url> --format json --output report.json   # machine-readable report
uv run cernis checks                                            # list every check and its version
uv run cernis fetch <url>                                       # fetch only, and print the receipts
```

Every audit is recorded in a tamper-evident receipt store, a hash-chained
ledger in `.cernis/store/` (git-ignored; `--store` changes it). After each run
Cernis prints the ledger's tip, and the report's header records it. Page
bodies are never stored there; they stay in the cache.

```bash
uv run cernis runs                      # every stored run: id, times, subjects, counts
uv run cernis history <url>             # every stored run that audited the URL, its findings by key
uv run cernis store verify              # check the whole chain against the anchored tip
uv run cernis diff <url>                # what changed between its two most recent runs, and why
uv run cernis evaluate c4 --run <id>    # claim C-4's rules over one stored run
```

Every command writes UTF-8. `runs`, `history`, `diff`, and `evaluate` take
`--output <file>` too, which is the reliable way to save their output from
Windows PowerShell 5.1, whose own `>` re-decodes a program's output.

`cernis diff` classifies the page change by who caused it (`CHECKER`,
`AUTHOR_CONTENT`, `AUTHOR_METADATA`, `AUTHOR_FRAME`, `PLATFORM_RENDERING`, or
`UNCLASSIFIED`) and gives each finding change a cause (`CHECKER`, `PAGE`,
`RESOURCE`, or `UNKNOWN`). No changes is a result, and it says so. Pages
change around their articles more often than you might expect: a sidebar
calendar, a platform's render timestamps, a CMS update. Cernis reports each of
those, and who controls it, rather than hiding it.

## What it checks today

Checks on the page itself (peritext):

| Check | What it reports |
| --- | --- |
| `peri.canonical.present` | Whether the page declares a canonical URL |
| `peri.canonical.single` | How many canonicals, and whether they conflict |
| `peri.canonical.absolute` | Whether the canonical is an absolute URL |
| `peri.meta.description` | The meta description and its length |
| `peri.og.core` | Each Open Graph property, and any required property missing from a page that uses Open Graph |
| `peri.og.url_matches_canonical` | Whether `og:url` agrees with the canonical URL |
| `peri.lang` | The page's declared language (a missing one fails WCAG 2 success criterion 3.1.1) |
| `peri.jsonld.parses` | Whether each JSON-LD block parses, and its types |
| `peri.title` | The title and its length |
| `peri.robots.directives` | Any robots meta tag and `X-Robots-Tag` header, as facts |
| `peri.jsonld.article` | What the article's structured data says: headline, author, dates, image, and publisher, and a date that is not ISO 8601 |
| `peri.dates` | Every published and modified date the page states, and whether they agree |
| `peri.author` | Every author name the page states, and whether they agree |
| `peri.content.served` | How many words of the article are in the HTML as served, before any script runs |

Checks around the page (epitext):

| Check | What it reports |
| --- | --- |
| `epi.pair.canonical` | Whether a copy's canonical URL names its original, the original's names itself, and a canonical that redirects leads to the same article |
| `epi.canonical.resolves` | What each canonical URL answers, and where it redirects |
| `epi.og.image.resolves` | Whether the social image answers with an image |
| `epi.og.image.shared` | Which audited articles on one site share a social image (a site-level fact) |
| `epi.robots.access` | What robots.txt says for general crawlers and for each AI crawler (GPTBot, ClaudeBot, and others), never judged |
| `epi.sitemap.listed` | Whether the site's sitemap lists the page |
| `epi.links.resolve` | Whether the links in the article body resolve (at most 100 per page and 5 per external host, configurable) |
| `epi.llms_txt` | Whether the site has an `llms.txt`, and whether it starts with the heading the proposal requires (a site-level fact; llms.txt is a proposal, not a standard) |

Every report starts with two sections before the findings for each page:

- **Summary**: plain counts, never a score. It gives each article's number of
  author defects (defects you can fix), and how many of the audited articles
  have at least one, such as "3 of 42".
- **Site**: findings about the set of articles rather than one page, such as
  several articles sharing one social image, or a site's `llms.txt`.

Then come Observed, Recommendations, and Not determinable, with each
original and copy shown together as one pair.

A defect is reported only for a violation of a published standard (such as WCAG
or the Open Graph protocol) or of the author's own stated intent, never for a
style convention. Lengths and counts are reported as facts, not judged. Where a
published guideline recommends something a page lacks, such as article
structured data, Cernis recommends it and cites the guideline, without
predicting what it will do for you.

## Polite by design

- Identifies itself: `Cernis/<version> (+https://github.com/kenwalger/cernis)`
- Respects robots.txt for its own user agent, using its own RFC 9309 matcher
- Paces requests (one per second per host by default) and backs off when rate
  limited
- Refuses to contact private, loopback, and cloud metadata addresses
- **Audit content you're authorized to audit:** your own, or a client's with
  their permission. Auditing anyone else's public pages should be limited to a
  small, polite sample, with robots.txt respected and normal pacing, and
  reported in aggregate, never as a list of named authors.

## Documentation

- [docs/DESIGN.md](docs/DESIGN.md): the design, principles, claims, and plan
- [docs/PAIR-MAP.md](docs/PAIR-MAP.md): the map file format
- [docs/PLATFORMS.md](docs/PLATFORMS.md): platform plugins, and how to write one
- [docs/adr/](docs/adr/): architecture decisions
- [docs/RELEASING.md](docs/RELEASING.md): how releases are made
- [BRAND.md](BRAND.md): the name and logo

Cernis is a sibling project of [Afterword](https://github.com/kenwalger/Afterword).

## License

Apache-2.0. See [LICENSE](LICENSE).