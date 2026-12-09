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

## Quickstart

```bash
uv tool install cernis        # or: pipx install cernis
cernis audit https://example.com/blog/your-post/
```

Or run it once without installing: `uvx cernis audit <your post's URL>`. At a
terminal, Cernis prints a short summary: the sites and how each was typed,
**What you can act on** (each recommendation to you with the observations it
rests on, and each defect of yours, by page), what other people (the platform)
have to fix, plain counts, and the command that shows everything. For a
synthetic page on a site Cernis did not recognize:

```text
Cernis audit: run 20261030T120000Z-0a1b2c · Cernis 0.2.0
Title: A Post With Two Canonicals

Sites
  https://blog.example.com: owned (assumed)
Some pages were assumed to be yours; declare them to confirm.

Cernis audits each URL as an article. On pages that aren't articles, such as a home page, article
recommendations may not apply.

What you can act on (4)

- Remove the extra canonical links so that the page declares one canonical URL, the page's preferred
  URL. (peri.canonical.single)
  Based on: The page declares 2 canonical links that name different URLs. (peri.canonical.single)
- Change the canonical URL https://dev.to/example-author/two-canonicals-5e6f to the URL of a page
  that exists. (epi.canonical.resolves)
  Based on: The canonical URL https://dev.to/example-author/two-canonicals-5e6f answers 404, so it
            names no page. (epi.canonical.resolves)
[two more items]

Observed findings: 37.
Not-determinable findings: 0.

To see everything, with the evidence for every finding:
  cernis report --run 20261030T120000Z-0a1b2c --format html --output report.html
  cernis report --run 20261030T120000Z-0a1b2c --output report.md
```

The full report has the run's header, Subjects, Sites, Summary (plain
counts), Site (findings about the set of articles), and **What you can act
on**, then every finding, in three sections: **Observed** (what Cernis
verified, with evidence), **Recommendations** (a change to consider, each
resting on an observation), and **Not determinable** (what it could not
answer, and why).

- **At a terminal**, with the Markdown format (the default) and no
  `--output`, you get the summary. `--full` prints the full Markdown report
  instead.
- **Anywhere else** (piped to another program or a file, or with
  `--output`), you get the full report, exactly as before. `--summary` prints
  the summary there too, for a log.
- `--full` and `--summary` together are a usage error, and `--summary` is for
  Markdown only. Both work on `audit`, `pair`, `pairs`, and `report --run`.

If Cernis does not recognize your site, it assumes the site is yours ("owned,
assumed") and says so; declare `--site-type` to confirm or correct it. Audit
only what you are authorized to: your own pages, or a client's with their
permission.

## An example report

An excerpt of a real report: Cernis 0.1.0 auditing one of the author's own
posts on 2026-12-02. The full report has 50 observed findings; most are cut
here, and one long URL is shortened (`[...]`).

```markdown
Sites:

- https://www.kenwalger.com: Site type: wordpress (detected: wordpress 1, generator meta: WordPress 7.1.5).

## Summary

AUTHOR defects per article:

- https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/: 0

Articles with at least one AUTHOR defect: 0 of 1.

## Site (1)

- AUTHOR · epi.llms_txt · https://www.kenwalger.com/llms.txt
  https://www.kenwalger.com/llms.txt answered 404: there is no llms.txt there. llms.txt is a proposal (llmstxt.org), not a standard.
  Evidence: `HTTP status`: `404` (receipt r-015)

## Observed (50)

- AUTHOR · peri.meta.description
  The page has no meta description.
  Evidence: `the whole document`: searched for a \<meta name="description"\>, found none (receipt r-002)

- AUTHOR · peri.author · agreement
  The author names agree: 2 sources name Ken W. Alger (the author meta tag, JSON-LD author). Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read.

- AUTHOR · epi.sitemap.listed
  The sitemap https://www.kenwalger.com/blog/sitemap-1.xml lists the page.

## Recommendations (0)

None.

## Not determinable (non liquet) (4)

- Whether the link https://twitter.com/intent/tweet?url=[...] resolves.
  Reason: DISALLOWED_BY_ROBOTS. [...] robots.txt disallows https://twitter.com/intent/tweet?url=[...] for Cernis.
```

A missing meta description is a fact, not a defect: no published standard
requires one. An absent `llms.txt` is a fact too, since llms.txt is a
proposal. A page that needs nothing gets no recommendations, and the report
says so. This excerpt is from 0.1.0: since then, the full report also has
**What you can act on** between Site and Observed (here it would say
"Nothing here for you to act on."), and Sites says that Cernis audits each
URL as an article.

## Status

**0.2.0, alpha.** Working today:

- single-page audits;
- the cross-post pair check;
- recognizing the platform a page is on, with plugins for others;
- structured data, dates, and authorship;
- robots.txt access for AI crawlers;
- sitemaps, broken links, and `llms.txt`;
- a tamper-evident store of every run, with history and diffs across runs.

**Stable:** the finding model: the three statuses (Observed,
Recommendation, Not determinable), the actors (author, platform, unknown),
and every finding's evidence and receipt. **May change before 1.0:** command
options, and the report formats. The JSON report carries a `format_version`,
and every change to it is listed in the changelog; see
[docs/REPORTS.md](https://github.com/kenwalger/cernis/blob/main/docs/REPORTS.md).

## Install

Requires Python 3.12 or later. From PyPI:

```bash
uv tool install cernis     # with uv
pipx install cernis        # or with pipx
pip install cernis         # or into an environment you manage
```

## Install from source (for contributors)

Requires Python 3.12 or later and [uv](https://docs.astral.sh/uv/). Run
commands through `uv run` (for example `uv run cernis audit <url>`).

```bash
git clone https://github.com/kenwalger/cernis.git
cd cernis
uv sync
uv run cernis --version
```

## Usage

Audit a page and print a Markdown report:

```bash
cernis audit https://dev.to/<user>/<article-slug>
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
cernis audit https://example.com/blog/my-post/ --site-type wordpress
```

The site types are `dev`, `wordpress`, `owned` (a site you fully control),
and `hosted` (a platform that controls the page template, such as Medium).
Other platforms can be added as plugins: see
[docs/PLATFORMS.md](https://github.com/kenwalger/cernis/blob/main/docs/PLATFORMS.md).

Or declare site types once, in a map file, and reuse it
(see [docs/PAIR-MAP.md](https://github.com/kenwalger/cernis/blob/main/docs/PAIR-MAP.md)):

```toml
[[site]]
prefix = "https://www.example.com/blog/"
type = "wordpress"
```

```bash
cernis audit https://www.example.com/blog/my-post/ --map cernis-map.toml
```

Check a cross-post: audit the original and its copy, then check that the
copy's canonical URL names the original, and that it leads to the same article:

```bash
cernis pair --original https://www.example.com/blog/my-post/ \
  --copy https://dev.to/<user>/<article-slug> --map cernis-map.toml
cernis pairs --map cernis-map.toml    # every [[pair]] in the map
```

A complete map to copy and edit, with a WordPress blog under `/blog/` and a
static site at the root of its host. `cernis pairs --help` shows the same map,
and it is in the repository as
[docs/examples/cernis-map.toml](https://github.com/kenwalger/cernis/blob/main/docs/examples/cernis-map.toml):

```toml
# A Cernis map: say what kind of site each of your sites is, and list cross-posts.
# Copy this file, change the URLs to yours, and run:
#   cernis pairs --map cernis-map.toml
format = 1

# A WordPress blog under /blog/ on its host.
[[site]]
prefix = "https://www.example.com/blog/"
type = "wordpress"

# A static site you build and deploy yourself, at the root of its host.
[[site]]
prefix = "https://notes.example.org/"
type = "owned"

# One original and its copy elsewhere. Add a [[pair]] for each cross-post,
# or leave the pairs out and use: cernis pairs --from-dev-user <user> --map cernis-map.toml
[[pair]]
original = { url = "https://www.example.com/blog/my-post/" }
copy = { url = "https://dev.to/example/my-post-1a2b" }
```

If a map cannot be read, Cernis names the problem (the file, the line, or the
key) and points back to this example.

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
cernis pairs --from-dev-user <user> --list-only --limit 10
cernis pairs --from-dev-user <user> --map cernis-map.toml
cernis audit --from-sitemap https://www.example.com/sitemap.xml --include-prefix https://www.example.com/blog/
```

`cernis sample dev-crossposts` is a research tool, for measuring cross-posts
on DEV as a whole rather than auditing your own (claims C-7 and C-1b in
[docs/DESIGN.md](https://github.com/kenwalger/cernis/blob/main/docs/DESIGN.md)).
It reads one finished UTC day of DEV's public latest-articles feed, at one
request per second or slower, never fetches an article, and writes plain
counts and a pair map of at most `--limit` cross-posts (25 by default), one
per author. It exits 0 when the sample is complete, 1 when it is not
(nothing is written), and 2 for bad arguments. Auditing the map is auditing
other people's pages: keep it to a small, polite sample, and report it in
aggregate.

```bash
cernis sample dev-crossposts --date 2026-11-30 --output sample-map.toml --counts sample-counts.json
```

For a site you fully control that is neither DEV nor WordPress, `owned` is
what Cernis assumes; declaring it (`--site-type owned`, or `type = "owned"`
in the map) confirms it and removes the note from the report.

Other useful commands:

```bash
cernis audit <url> --format html --output report.html   # one self-contained page to read
cernis audit <url> --format json --output report.json   # machine-readable report
cernis checks                                            # list every check and its version
cernis fetch <url>                                       # fetch only, and print the receipts
```

### Reports

`audit`, `pair`, and `pairs` write one of three formats:

- `--format md` (the default) and `--format html` are for people. After the
  header, Sites, Summary, and Site sections, both have **What you can act on**,
  before the full findings: one item per thing to do, each a
  recommendation addressed to you with the observations it rests on (and
  their evidence) inside it, or a defect of yours that no recommendation
  covers, grouped by page with each pair together (the original first). If
  any site was assumed to be yours, the section says so once at its top. If
  there is nothing, it says only "Nothing here for you to act on." The full
  findings follow, with two checks that report one finding per target shown
  as one table per page: `epi.robots.access` (a row per crawler) and
  `epi.links.resolve` (a row per link). A defect, a blocked crawler, or
  anything not determinable in a table is also listed in full.
- The HTML report is one file with no script and nothing fetched from
  anywhere (its stylesheet and the Cernis mark are inline), light or dark
  with your system, readable on a phone, and printable. Each finding opens
  to show its evidence, receipt, and check version, and each recommendation
  links to the observations it rests on. Everything taken from an audited
  page is shown as text, never as markup. `--expanded` renders every
  finding open, for printing and for reading without clicking. See
  [a before-and-after pair of example reports](https://github.com/kenwalger/cernis/blob/main/docs/examples/README.md):
  [before](https://github.com/kenwalger/cernis/blob/main/docs/examples/report-before.html)
  and [after](https://github.com/kenwalger/cernis/blob/main/docs/examples/report-after.html)
  a home page gained a `lang` attribute and a sitemap listing it, both made
  by the same build, with every check at the same version.
- `--format json` is the contract for programs:
  [docs/REPORTS.md](https://github.com/kenwalger/cernis/blob/main/docs/REPORTS.md).
- The terminal summary (see the quickstart) is for people too, and is not a
  contract either: its layout may change in any release.

### Exit codes, for automation

`audit`, `pair`, and `pairs` exit with:

| Code | Meaning |
|---|---|
| 0 | The audit ran and was recorded, whatever it found. |
| 1 | It ran but was not recorded, or the receipt store failed. The report is still written. |
| 2 | A usage error, nothing to audit, a URL Cernis will not request at all (not an absolute http or https URL, or one with user information), a source that cannot be listed, the store in use by another command, or a report that cannot be written. |
| 4 | The `--fail-on` condition was met. The report is still written in full. |
| 70 | An internal error: a bug in Cernis. Any command says what it was in one line and asks you to report it at https://github.com/kenwalger/cernis/issues, with the command and `cernis --version`. Add `--debug` anywhere on the command line for the full traceback. |

`--fail-on` is `never` by default, so findings alone never change the exit
code. Set it to fail a CI step:

- `author-defect`: any observed defect whose actor is `AUTHOR`;
- `author-actionable`: anything in What you can act on (an `AUTHOR` defect,
  or a recommendation to you);
- `any-defect`: any observed defect, whoever's it is.

A not-determinable finding never meets a condition: an open question is not
a defect. A page that times out or answers with an error is such a finding,
not an error code. An error code (1 or 2) wins over 4. Pages on a site
Cernis only assumed to be yours count as yours; when they meet the
condition, Cernis says so on standard error. Declare the site type
(`--site-type` or a map) so a CI gate never rests on an assumption.

```bash
cernis audit <url> --site-type wordpress --fail-on author-defect --format html --output report.html
```

### The receipt store

Every audit is recorded in a tamper-evident receipt store, a hash-chained
ledger in `.cernis/store/` (git-ignored; `--store` changes it). After each run
Cernis prints the ledger's tip, and the report's header records it. Page
bodies are never stored there; they stay in the cache.

```bash
cernis runs                      # every stored run: id, times, command, pages, counts
cernis runs --limit 5            # the five most recent
cernis report --run <id> --format html --output report.html   # a stored run's report again
cernis history <url>             # every stored run that audited the URL, its findings by key
cernis store verify              # check the whole chain against the anchored tip (exit 0, 1, or 3)
cernis diff <url>                # what changed between its two most recent runs, and why
cernis evaluate c4 --run <id>    # claim C-4's rules over one stored run
```

`cernis report --run <id>` renders a stored run's report again from the
store alone, with no request: the store is verified first, and every finding
keeps the check version it was recorded with. As JSON it is the report the
run wrote, byte for byte. As Markdown or HTML it adds one line, "Rendered from
the store by Cernis <version> on <date>." Runs stored by older versions of
Cernis lack some of what reports show now; the Markdown and HTML reports say
"not recorded" where each would be, and JSON is refused for them (exit 3),
naming what is missing. It exits 0, 1 when the store fails verification,
cannot be read, or the run cannot be rebuilt from it, 2
for a run id the store does not hold, 3 for JSON from an incomplete run, and
4 for a met `--fail-on`, which means the same as for `audit`.

`cernis store verify` exits 0 when every entry verifies and the anchored tip
is still there, 1 when verification fails, and 3 when it is not determinable:
the store has no anchor to check against (`--expected-tip SEQUENCE:HASH`
checks a tip you kept elsewhere instead).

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

Cernis audits each URL as an article. On pages that aren't articles, such as
a home page, article recommendations may not apply. Every report says so
once, since Cernis cannot tell which pages are not articles.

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

Every full report has two sections before What you can act on and the
findings for each page:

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

- [docs/DESIGN.md](https://github.com/kenwalger/cernis/blob/main/docs/DESIGN.md): the design, principles, claims, and plan
- [docs/PAIR-MAP.md](https://github.com/kenwalger/cernis/blob/main/docs/PAIR-MAP.md): the map file format
- [docs/PLATFORMS.md](https://github.com/kenwalger/cernis/blob/main/docs/PLATFORMS.md): platform plugins, and how to write one
- [docs/REPORTS.md](https://github.com/kenwalger/cernis/blob/main/docs/REPORTS.md): the report formats and their version policy
- [docs/examples/](https://github.com/kenwalger/cernis/blob/main/docs/examples/README.md): example HTML reports, before and after a fix, and a map to copy
- [CHANGELOG.md](https://github.com/kenwalger/cernis/blob/main/CHANGELOG.md): what changed in each release
- [docs/adr/](https://github.com/kenwalger/cernis/tree/main/docs/adr/): architecture decisions
- [docs/RELEASING.md](https://github.com/kenwalger/cernis/blob/main/docs/RELEASING.md): how releases are made
- [BRAND.md](https://github.com/kenwalger/cernis/blob/main/BRAND.md): the name and logo

Cernis is a sibling project of [Afterword](https://github.com/kenwalger/Afterword).

## License

Apache-2.0. See [LICENSE](https://github.com/kenwalger/cernis/blob/main/LICENSE).