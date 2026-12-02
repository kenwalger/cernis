# Changelog

All notable changes to this project are documented in this file. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed

- **`epi.links.resolve` version 5: one finding per link target.** An article
  that linked to one URL twice, in forms differing only in a trailing slash
  or the percent-encoding of an unreserved character (`/a/` and `/a`, `~`
  and `%7E`), made two findings with one key, and `audit`, `pair`, and
  `pairs` crashed with a `RunError` after every fetch. The check now
  deduplicates links by the URL the finding key normalizes them to, and the
  finding's evidence lists every occurrence, each `href` as written, in page
  order. Cernis 0.1.0 has the same crash. History reads the version change
  as a `CHECKER` change.
- **`pairs --from-dev-user` listed nothing on any run after the first.**
  DEV's API answered the cached listing's conditional request with 304, and
  the listing treated 304 as its end. A 304 now means the cached copy, which
  the receipt records with the cached body's hash and the source's notes
  name. Cernis 0.1.0 has the same bug.
- **"Nothing to audit" says why** for `pairs --from-dev-user`: how many
  articles were listed, how many were not cross-posted, how many cross-posts
  name a canonical no `[[site]]` covers, where the listing stopped early, and
  that `--list-only` shows the listing.
- **A cached run reports what the first run reported.** With a warm cache,
  a request is conditional, and a server's 304 repeats neither the status nor
  headers such as Content-Type and X-Robots-Tag. The cache now keeps each
  response's status and recorded headers, and on a 304 the checks read them,
  while the receipt still records the 304. Before, `epi.canonical.resolves`
  said "answers 304", `epi.llms_txt` "answered 304 with no Content-Type",
  `peri.robots.directives` missed a directive given only in a header, and a
  page whose charset was only in its Content-Type header was decoded
  differently, so `cernis diff` showed changes on an unchanged site. A cache
  entry from before this release is not used (the next request is
  unconditional). Cernis 0.1.0 has the same behavior.
- **`epi.canonical.resolves` version 4**, **`epi.llms_txt` version 3**, and
  **`peri.robots.directives` version 4**, for the fix above: each now reports
  the cached answer a 304 validated. **Normalization version 5** (every
  extractor's version ends `+n5`): a cached page is decoded with its cached
  charset, which changes what every page check reads on a cached run, so
  history reads those changes as `CHECKER`.
- **No tracebacks.** An internal error (an exception Cernis did not expect)
  now ends in one line saying what it was and how to report it, and exit
  code 70. `--debug`, anywhere on the command line, shows the traceback.

### Added

- **An HTML report:** `--format html` on `audit`, `pair`, and `pairs`, to
  standard output or `--output`, always UTF-8. One self-contained file: no
  script, no external request of any kind, a strict Content-Security-Policy
  and `no-referrer` in `<meta>`, and the Cernis mark inline. Every value from
  an audited page is escaped as text; only `http` and `https` URLs become
  links. Each finding is a `<details>` element with a stable anchor, and
  recommendations link to the observations they rest on. Light and dark
  themes, phone width, and print. See `docs/REPORTS.md` and
  `docs/examples/report-after.html`.
- **What you can act on**, in the Markdown and HTML reports, after Summary
  and Site: every `AUTHOR` defect and `AUTHOR` recommendation, by page with
  pairs together, or "Nothing here for you to act on."
- **`--fail-on`** on `audit`, `pair`, and `pairs`: `never` (the default),
  `author-defect`, `author-actionable`, or `any-defect`. When the condition
  is met the report is still written in full and the command exits with the
  new code **4**. Not-determinable findings never meet it, and an existing
  error code wins. A met condition on a site Cernis only assumed is yours
  is named on standard error. Every exit code is listed in `--help` and the
  README; exit 2 is a URL Cernis will not request at all, while a page that
  times out is a not-determinable finding.

- **`cernis report --run <id>`** renders a stored run's report again from
  the receipt store alone, with no request, after verifying the store. JSON
  is the report the run wrote, byte for byte; Markdown and HTML add
  "Rendered from the store by Cernis <version> on <date>." and say "not
  recorded" where an older run's record lacks something. JSON from such a run
  is refused with exit 3, naming what is missing. `--fail-on` and
  `--expanded` work here too.
- **`cernis runs --limit N`**, and each run's command and page count.
- **`--expanded`** for HTML on `audit`, `pair`, `pairs`, and `report`: every
  `<details>` open, for printing and reading without clicking.
- **An example map**, `docs/examples/cernis-map.toml`, shown in full by
  `cernis pairs --help` and in the README. A missing, unreadable, or invalid
  map is named in words (the file, the line, or the key) and points to it.
- **Example reports before and after** a structured-data fix:
  `docs/examples/report-before.html` (rendered from the store) and
  `docs/examples/report-after.html` (renamed from `report-example.html`).

### Changed

- **Entry schema 2.** A new run record keeps the command that made it, and
  each source's `receipt_ids` and `notes`, so a run from `--from-sitemap` or
  `--from-dev-user` re-renders as its JSON report exactly. Schema 1 entries
  are still read and never rewritten. The JSON report itself is unchanged
  (`format_version` 1).
- **What you can act on counts things to do:** each item is a recommendation
  with the observations it rests on inside it, or a defect no recommendation
  covers. `--fail-on author-actionable` reads the same findings as before.
- **Per-target findings as tables:** on each page, `epi.robots.access` (per
  crawler) and `epi.links.resolve` (per link) are one table each, every row
  keeping its anchor; defects, blocked crawlers, and not-determinable rows
  are also listed in full. Counts are unchanged.
- **The ledger line** reads "Ledger: recorded, entry <n>, hash <hash>".
- **Every report says, in Sites,** that Cernis audits each URL as an
  article, and that article recommendations may not apply to a page that
  is not one.
- **A pair's heading leads with its original:** "Pair: <original> and its
  copy at <copy>".
- **The HTML report** shows code spans in Cernis's own prose (the assumed-site
  note) as `<code>`, not backticks, and lists a run's sources in Sites.
- **A map saved with a byte-order mark** (Windows PowerShell 5.1's
  `Set-Content -Encoding utf8`) is read.
- The Markdown report has the new "What you can act on" section. Its layout
  has no version (`docs/REPORTS.md`); the JSON report is unchanged and is
  still `format_version` 1.
- `--list-only` refuses `--format html` (exit 2): a listing is written as
  Markdown or JSON.

## [0.1.1] - 2026-12-02

A patch release of 0.1.0 with four fixes found in use. Nothing else from
0.2.0's development is in it.

### Fixed

- **`epi.links.resolve` version 5: one finding per link target.** An article
  that linked to one URL twice, in forms differing only in a trailing slash
  or the percent-encoding of an unreserved character (`/a/` and `/a`, `~`
  and `%7E`), made two findings with one key, and `audit`, `pair`, and
  `pairs` crashed with a `RunError` after every fetch. Links are now
  deduplicated by the URL the finding key normalizes them to, and the
  finding's evidence lists every occurrence, each `href` as written, in page
  order.
- **No tracebacks.** An internal error (an exception Cernis did not expect)
  now ends in one line saying what it was and how to report it, and exit
  code 70. `--debug`, anywhere on the command line, shows the traceback.
- **`pairs --from-dev-user` listed nothing on any run after the first.**
  DEV's API answered the cached listing's conditional request with 304, and
  the listing treated 304 as its end. A 304 now means the cached copy, which
  the receipt records with the cached body's hash and the source's notes
  name. When there is nothing to audit, the message says how many articles
  were listed, how many were not cross-posted, how many cross-posts name a
  canonical no `[[site]]` covers, where the listing stopped early, and how
  to see the listing (`--list-only`).
- **A cached run reports what the first run reported.** A server's 304
  repeats neither the status nor headers such as Content-Type and
  X-Robots-Tag. The cache now keeps each response's status and recorded
  headers, and on a 304 the checks read them, while the receipt still
  records the 304. Before, `epi.canonical.resolves` said "answers 304",
  `epi.llms_txt` "answered 304 with no Content-Type", `peri.robots.directives`
  missed a directive given only in a header, and a page whose charset was
  only in its Content-Type header was decoded differently, so `cernis diff`
  showed changes on an unchanged site. A cache entry written by 0.1.0 is not
  used (the next request is unconditional).
- **Versions:** `epi.links.resolve` 5, `epi.canonical.resolves` 4,
  `epi.llms_txt` 3, `peri.robots.directives` 4, and normalization 5 (every
  extractor's version ends `+n5`), so history reads every changed finding
  as a `CHECKER` change.

## [0.1.0] - 2026-12-01

The first working release. Everything since 0.0.1, which only reserved the
name. Sessions are recorded in `docs/sessions/`; the pre-release review list
is `docs/RELEASE-AUDIT.md`.

### Highlights

- **Audit a published article.** `cernis audit <url>` fetches the page
  politely (robots.txt respected, one request per second per host, an honest
  user agent) and reports what search engines and AI answer engines can read
  there, as findings that are Observed, Recommendations, or Not determinable,
  each saying who can act on it (the author, the platform, or unknown) and
  carrying its evidence and receipt. No scores, no grades, no predictions.
- **What it checks:** canonical URLs, the meta description, Open Graph, the
  page language, JSON-LD and Article structured data, published and modified
  dates, authorship, how much of the article is in the HTML as served, robots
  directives and robots.txt access for AI crawlers, sitemaps, broken links in
  the article, social images, and `llms.txt`. Twenty-two checks in all;
  `cernis checks` lists them.
- **Cross-posts.** `cernis pair` and `cernis pairs` check that a copy (such as
  a DEV post) names its original as canonical and that the canonical leads
  to the same article; `cernis pairs --from-dev-user <name>` finds your
  cross-posts for you.
- **History and diffs.** Every run is recorded in a tamper-evident,
  hash-chained receipt store. `cernis runs`, `history`, and `diff` show what
  changed between runs and who caused it; `cernis store verify` checks the
  chain.
- **Platforms and plugins.** Cernis recognizes the site a page is on (DEV,
  self-hosted WordPress, GitHub Pages, GitLab Pages, Netlify, Vercel,
  Cloudflare Pages, Medium, Hashnode, Substack, Ghost, WordPress.com, itch.io,
  and Blogger), and other platforms can be added as plugins
  (`docs/PLATFORMS.md`).
- **The default.** A site Cernis does not recognize is assumed to be yours
  (`owned`), and the report says so once per site; `--site-type` confirms or
  corrects it. On unfamiliar sites the article body is found from the
  page's `<article>`, `<main>`, or h-entry.
- **Report formats.** Markdown for people and JSON for programs; the JSON
  report's `format_version` is 1, and its policy is in `docs/REPORTS.md`.

### Added

- Release packaging (Session 12): version 0.1.0, development status Alpha,
  Python 3.12 to 3.14 classifiers, the README as the PyPI description with a
  quickstart and an example report, project URLs for the changelog and the
  documentation, upper bounds on `idna` (`<4`) and `selectolax` (`<2`), and
  `docs/REPORTS.md`: before 1.0 a report format may change in a minor
  release, every change to the JSON report bumps `format_version` and is
  listed here, and scripts should check it. JSON report format version 1 is
  the format released in 0.1.0.

- Platform plugins (Session 11, `docs/PLATFORMS.md`): a `Platform` (`id`,
  `version`, `match(url, page)`) says which site type and extractor a page
  gets, by its host before the fetch or by a signal in the page after it,
  and may define its own site type with head-field controls. Third-party
  plugins load from the `cernis.platforms` entry-point group, after the
  built-ins, sorted by id; one that raises while loading or matching is
  skipped and recorded in the run (`platform_skips`), never a crash.
  Built-ins, each with its source in DESIGN.md section 3: GitHub Pages,
  GitLab Pages, Netlify, Vercel, and Cloudflare Pages (`owned`); Medium,
  Hashnode, Substack, Ghost (`ghost.io` or a Ghost generator, self-hosted or
  not), WordPress.com, and Blogger (the new `hosted` site type: head and
  template findings `UNKNOWN`, findings about the article body `AUTHOR`); and self-hosted WordPress by its generator or its
  `/wp-content/` assets (`wordpress`).
- The selection order: declared, prefix, a known host or a platform's host,
  a platform's page signal, then `owned`, **assumed**. The Markdown header
  states the assumption once per site, the JSON report carries `sites`
  (with `assumed` and the note), and snapshots record `site_type` and the
  matched `platform`. Findings on an assumed site are `AUTHOR`.
- The generic extractor's body rule for unfamiliar sites (version 2):
  exactly one `<article>`, else one `<main>`, else one h-entry's
  `e-content`, leaving out direct-child `nav`, `aside`, `header`, and
  `footer`; links, served content, and `<time>` dates are now read on such
  pages.

- `cernis sample dev-crossposts` (Session 10): reads one UTC day of DEV's
  latest-articles feed through the normal fetcher (robots.txt respected, one
  request per second), never fetching an article, and writes a pair map of
  the day's cross-posts (one per author, in feed order, excluded users left
  out, up to a limit) and a counts file of the day's articles by canonical
  URL. A failed page, an unreadable record, or a day not yet ended stops it
  with nothing written. Claims C-7 and C-1b are fixed in DESIGN.md section 8
  before any fetch, C-1b amended before its audit (originals on hosts the
  author deploys declared `owned`), with their results and
  `docs/experiments/2026-12-c1b.md` (aggregates only).
- Tests that `epi.sitemap.listed` reads every robots.txt `Sitemap:` line, a
  page listed in any of them being listed, within one document limit
  (Session 10). The behavior was already so; the docstring and DESIGN.md
  section 4 now say it plainly, and the check's version is unchanged.
- Claim C-6 recorded as not evaluated (Session 9b, DESIGN.md section 8):
  the Owner changed the audited pages' structured data and author before
  reviewing the sheet. The review sheet stays as the run's record, with an
  "After the review sheet" entry listing the site changes and a fresh
  single-page audit (`20261201T214551Z-5ad10f`). DESIGN.md section 4 now
  explains why a scheduled WordPress post's modified date precedes its
  published date; `peri.dates` is unchanged.
- Five GEO/AEO checks, each at version 1 (Session 9, DESIGN.md section 4),
  whose sources were read on 2026-12-01 and are cited in DESIGN.md:
  `peri.jsonld.article` (each Article, BlogPosting, NewsArticle, or
  TechArticle item's headline, author, dates, image, and publisher; a defect
  only for a date that is not ISO 8601; recommendations, resting on the
  fact, for the properties Google's Article documentation recommends, and
  for adding Article or BlogPosting structured data when there is none),
  `peri.dates` (every published and modified date and whether they agree,
  as days in UTC), `peri.author` (every author name and whether they agree,
  after NFC, whitespace, and case-folding; a recommendation to add the author
  to the structured data when no source names one), `peri.content.served` (the
  article body's word count as served; `REQUIRES_RENDERING` for an app
  shell), and the site-level `epi.llms_txt` (each site's llms.txt, at the
  prefix root and the origin root, once per run; never a defect). Every
  audit now makes one or two more requests per site. Claim C-6 is fixed in
  DESIGN.md section 8, and `docs/experiments/2026-12-geo-review.md` is its
  review sheet. Every JSON-LD finding's actor is the `json-ld` field's control
  in `head_fields.toml` (`UNKNOWN` on DEV). Dates are read as ISO 8601's
  date and date-time forms (ASCII digits, value-checked); words are tokens with
  a letter or digit; llms.txt's H1 follows CommonMark's ATX heading (the
  Session 9 audit, `aud_oFBFT7QtDC`). No existing check's version changed.
- `Article.times`: the `<time datetime>` elements in the extracted
  article body (Session 9).
- Claim C-2d fixed before any run (Session 8b, DESIGN.md section 8), with
  falsifiers (a) a finding change with cause `UNKNOWN` and (b) a page change
  classified `UNCLASSIFIED`, and its daily procedure,
  `docs/experiments/2026-12-c2d.md`, whose summary prints each diff's page
  class, finding change count, and causes. Amended before any run:
  publishing is allowed during the window, each post is logged, and a page
  change in an interval with a post is reported with that note and still
  counts. No code changed: what moves the
  WordPress frame between days is the sidebar's Calendar widget, a real
  change, so no normalization rule was added and the normalization stays at
  version 4 (DESIGN.md section 3).
- The same-article rule in `epi.pair.canonical` (version 2, Session 8): when a
  side's answer rests on a redirect (an `EQUIVALENT` by redirect, or a
  declared original that itself redirects, as with `--from-dev-user`), the
  copy's title is compared with the title of the page the redirect lands on
  (`og:title` first, else `<title>`; NFC, whitespace, case-folding, and
  DEV's " - DEV Community" removed). A different article is an `AUTHOR`
  defect naming both titles, with a recommendation to name the copy's own
  article; a missing title is `NOT_DETERMINABLE` (`AMBIGUOUS`). One wrong
  canonical is one defect: when the declared original itself redirected and
  the copy's side is already the defect, the original's side is an
  `OBSERVED` fact with the same evidence that points to it.
  `compare_urls` is unchanged for every other check.
- `unhashed_head_fields` on snapshots (JSON report and ledger entries): head
  fields recorded but left out of `head_sha256` (Session 8).
- `cernis evaluate c4 --run RUN [--format md|json] [--output FILE]` (Session 7,
  `cernis.evaluate`): claim C-4's four rules over one stored run's finding
  records, read back verified, with counts per rule and every violation by
  finding id and key. Exit 0 when every rule holds, 1 on a violation or a
  store that fails verification, 2 for a run not in the store.
- `--output FILE` on `cernis runs`, `cernis history`, and `cernis diff`, as on
  the auditing commands (Session 7).

- The receipt store (Session 6b, DESIGN.md section 5): every completed run is
  appended to a hash-chained ledger in `.cernis/store/` (`--store` changes
  it), on sovereign-sdk-ledger 2.0.0, as canonical JSON entries keyed by the
  event. The tip is printed after each run, recorded in the report header
  (`Ledger:` in Markdown, `run.ledger` in JSON), and anchored beside the
  ledger. One writer at a time; a run that cannot be recorded is still
  reported, says so, and exits with status 1.
- `cernis runs`, `cernis history <url>`, and `cernis store verify
  [--expected-tip SEQUENCE:HASH]`.
- `cernis diff <url> [--from RUN] [--to RUN] [--format md|json]` (Session 6c):
  the page change between two stored runs, classified as `CHECKER`,
  `AUTHOR_CONTENT`, `AUTHOR_METADATA`, `PLATFORM_RENDERING`, or `UNCLASSIFIED`,
  with its evidence, and each finding change by key, with a cause
  (`CHECKER`, `PAGE`, `RESOURCE`, or `UNKNOWN`). After the Session 6c audit
  (Session 6d, classifier version `2+h1`): a cause is named only when one
  change is shown, the receipt a finding cites is compared, and `--from` must
  name a run stored before `--to`'s.
- The change class `AUTHOR_FRAME` (Session 6e, classifier version `3+h1`): a
  frame change, alone or with author-controlled head fields, on a WordPress or
  owned page. On DEV a frame change is still `PLATFORM_RENDERING`, and on a
  generic page it is `UNCLASSIFIED`.
- Snapshots keep their head fields as sorted (name, value) pairs, and
  `head_sha256` is their hash (normalization version 2, so extractor versions
  read `+n2`).
- `src/cernis/data/head_fields.toml`: who controls each head field, by site
  type, with sources; its version is part of the classifier version, which
  every run record now carries.
- Each run record keeps `anchor_status` (`verified`, `missing`, `unreadable`,
  `behind`, or `empty`), so a run that started without a usable anchor stays
  on record in the chain; `cernis runs` and `cernis store verify` show it.
- Dependency: `sovereign-sdk-ledger>=2.0.0,<3.0.0`, which brings no others.
- CI (`.github/workflows/ci.yml`): the full check list on Python 3.12, 3.13,
  and 3.14 for every push and pull request.
- Trusted Publishing to PyPI (`.github/workflows/publish.yml`), bound to the
  release tag, with the wheel checked before upload; `docs/RELEASING.md`.
- The brand: `BRAND.md`, the mark in light and dark variants, favicons, and
  the README logo.
- The finding and receipt model (`cernis.model`): `Status`, `Actor`,
  `ReasonCode`, and `Family` enums, and frozen `Evidence`, `Finding`, and
  `Receipt` dataclasses that enforce the status rules at construction
  (ADR-001).
- The no-promise checker (`cernis.promises`) and a test that fails if any
  recommendation template contains outcome language.
- The check registry (`cernis.checks.registry`) listing every planned check at
  version 1, none implemented yet.
- `cernis checks [--format table|json]`.
- DESIGN.md draft 2 model changes: `would_require` on NOT_DETERMINABLE
  findings with no possible attempt, and required evidence for the rest;
  `ReasonCode.RATE_LIMITED`; `ErrorKind` and `Receipt.error_kind`, with
  `retry-after` in the recorded headers; `Finding.target` and the derived
  cross-run `Finding.key`; `Snapshot`; `ChangeClass`.
- The fetcher (`cernis.fetch`, DESIGN.md Phase 2): robots.txt for Cernis's own
  user agent (RFC 9309 status rules), per-host pacing, manual redirects with
  every hop recorded, retries for 429 and 503 honoring `Retry-After`, a body
  size limit, timeouts, and a conditional-request cache in `.cernis-cache/`.
  Each attempt produces a receipt.
- `Receipt.body_truncated_at`: the limit at which an oversized body was cut
  off, which then has no `body_sha256` (ADR-003).
- A `TIMEOUT`, `CONNECTION`, or `TLS` receipt names the URL that failed in
  `final_url`, and keeps the status and headers when they arrived before the
  body failed (ADR-004).
- `cernis fetch <url> [--format text|json] [--cache-dir PATH]`.
- httpx is the first runtime dependency.
- An address screen (ADR-005): before every hop, Cernis refuses hosts that
  resolve to loopback, private, link-local (cloud metadata), carrier-grade
  NAT, or other non-public addresses, and connects only to the addresses it
  screened. A refusal is an `ADDRESS_REFUSED` receipt with a reason.
  `cernis fetch --allow-loopback` allows loopback only, for testing.
- Cernis's own RFC 9309 matcher (`cernis.fetch.rfc9309`, version 1)
  replaces `urllib.robotparser`: group selection by product token, longest
  match, Allow winning ties, `*` and `$`, and percent-encoding
  normalization, the same on every supported Python. Robots decisions record
  the deciding rule and the matcher version.
- An overall deadline per request (`total_timeout`), headers included.
- A 429 robots.txt disallows everything, a deliberate departure from
  RFC 9309 (ADR-006).
- httpcore is a declared dependency, and httpx is held below 0.29.
- The parser (`cernis.parse`, Phase 3 part one), on selectolax: `parse_page`
  reads titles, `html lang`, every canonical, every `meta` (including
  `og:*`), every JSON-LD block (raw text and parse result), and body links,
  and never raises on malformed HTML; article-body extractors `dev.article`,
  `wordpress.entry`, and `generic`, each versioned; and `build_snapshot`,
  with documented normalization and volatile-token handling.
- `cernis.urls`: the one URL normalization (`normalize_url`,
  `normalize_percent_encoding`, also used by the robots matcher) and
  `compare_urls` (IDENTICAL, EQUIVALENT with the reason, or DIFFERENT).
- Finding keys are final: NFC on every string, and URL targets normalized.
- `ReasonCode.ADDRESS_REFUSED`.
- selectolax and idna are declared dependencies.
- The nine peritext checks (`cernis.checks.peritext`), exactly per DESIGN.md
  section 4, with recommendations for author-actionable defects from six new
  templates.
- Fetch outcomes as `NOT_DETERMINABLE` findings (`cernis.checks.outcomes`):
  robots.txt, refused addresses, rate limiting, access denied, failed and
  truncated fetches; no check runs against a page not seen whole.
- `Run`, validated as a whole at construction, and `cernis.audit.audit`.
- Reports: JSON (`cernis-report`, format version 1) and Markdown.
- `cernis audit <url> ... [--site-type dev|wordpress] [--format md|json]
  [--output FILE]`.
- The pair map format (`docs/PAIR-MAP.md`) and its loader (`cernis.pairs`).
- `Snapshot.extractor_selection`: declared, prefix, host, or generic.
- Path-prefix site types: `[[site]]` entries in the pair map, the longest
  matching prefix winning, and `cernis audit --map FILE`.
- `peri.lang` 2: a missing or empty `lang` is a defect (WCAG 2 SC 3.1.1).
- `peri.og.core` 2: reports `og:type`; on a page that uses Open Graph, a
  missing required property (`og:title`, `og:type`, `og:image`, `og:url`)
  is a defect. Two new recommendation templates.
- The README logo uses absolute PNG URLs, so it renders on PyPI.
- The `owned` site type, for pages the author fully controls with no specific
  extractor: the generic extractor, and actor `AUTHOR` on every finding. It
  works in the pair map, `[[site]]` prefix rules, and `--site-type`.
- `cernis pair --original URL --copy URL` and `cernis pairs --map FILE`: both
  pages audited, then the pair checks; the report presents each pair as one
  subject with both pages, and the JSON report gains `pairs`.
- `epi.pair.canonical`, the flagship check: the copy's canonical against the
  original's URL, and the original's against its own.
- `epi.canonical.resolves`: each canonical URL's status and redirect chain,
  through the normal fetcher; a defect only for 404 or 410.
- `epi.og.image.resolves`: the og:image URL's status and content type; a
  defect for 404, 410, or a response that is not an image. The image is never
  stored.
- Each distinct URL is fetched once per run, and its receipt reused.
- `Fetcher.fetch(url, store_body=False)`, which neither reads nor writes the
  cache.
- `peri.og.url_matches_canonical` 2: a `DIFFERENT` defect cites the Open
  Graph protocol, which defines `og:url` as the object's canonical URL.
- Five recommendation templates for the epitext checks.
- `peri.robots.directives`: robots meta tags and the `X-Robots-Tag` header,
  as facts.
- `epi.robots.access`: what robots.txt says for `*` and each AI crawler in the
  versioned list `src/cernis/data/ai_crawlers.toml` (13 tokens, each with
  its operator's documentation), never a defect.
- `epi.sitemap.listed`: sitemap discovery (robots.txt, `sitemap.xml`,
  `wp-sitemap.xml`), indexes, and gzip; a defect only when the sitemap lists
  other pages in the section but not this one.
- `epi.links.resolve`: article-body links, deduplicated and fetched without
  storing bodies, limited to 100 per page and 5 per external host per run.
- `ReasonCode.LIMIT_REACHED` (ADR-001 amendment 2).
- `cernis audit --from-sitemap URL [--include-prefix P]` and
  `--from-dev-user NAME`, with `--limit` and `--list-only`; the run records
  its source (`Run.sources`, and `sources` in the JSON report).
- Pair maps accept `copies = [...]`; `cernis pairs --from-dev-user NAME`.
- `--max-links-per-page`, `--max-links-per-host`, `--max-sitemap-documents`.
- Claims C-1 to C-3 have their numbers fixed (DESIGN.md section 8).
- `wordpress.entry` 2: share-button containers (Jetpack and other common
  plugins) are left out of the article body, for links and the content hash.
- A `[[site]]` prefix covering a whole origin makes the whole site one
  section for `epi.sitemap.listed`.
- `epi.og.image.shared`: a site-level fact when audited articles on one site
  share an og:image; reports gain a Site section.
- A run summary: each article's count of AUTHOR defects, and how many
  articles have any, in the Markdown and JSON reports (`summary`,
  `counts.site`).

### Changed

- Every implemented check but `epi.pair.canonical` moved up one version
  (Session 11), since actors and body findings change on unrecognized pages;
  the history code is version 4 and the head-field control file version 2
  (the `hosted` section), so the classifier is `4+h2+p2` (with the platforms version below). The same platform at a new
  version between two runs is a `CHECKER` change in `cernis diff`.
  The Owner's decision that a hosted page's body is the author's moved
  `peri.dates` to 3, `peri.content.served` to 3, and `epi.links.resolve` to 4.
  The Session 11 audit (`aud_vWg8iLHbi7`) hardened the plugin boundary
  (malformed answers, a raising extractor, a failing entry-point read, id
  ownership of site types, load order by name), limited the WordPress
  `/wp-content/` rule to stylesheets and scripts, gave matchers their own
  parse, reads `<time>` from the whole article element, counts a platform
  change as `CHECKER` only for the same platform at a new version, and keeps
  one site record per origin and way of typing it.
- At the Owner's direction (Session 11): itch.io is a built-in `hosted`
  platform (`itch-io`, version 1), and a host match on the requested URL is
  carried to a page that redirected to a host nothing recognizes, unless the
  final page's own host or signals match. These are platforms version 2, now
  part of the classifier version (`4+h2+p2`), so no check's version moved.
- Normalization version 4 (Session 8): on DEV pages, `head-cached-at` and
  `last-updated` (when DEV rendered the page) are recorded in
  `unhashed_head_fields` and left out of `head_sha256`, and their values out
  of `frame_sha256` (DEV repeats `last-updated` as the comments section's
  `data-updated-at`). Every other head field, on DEV or elsewhere, is hashed
  as before. `dev.article` is at version 2; extractor versions read `+n4`.
- Every command writes UTF-8 to standard output and standard error, whatever
  the console's code page, keeping each stream's error handler (Session 7).
  Windows PowerShell 5.1's own `>` still re-decodes a program's output with
  the console's code page; `--output` avoids that.
- A recommendation on a defect whose actor is `UNKNOWN` is worded on a
  condition ("If you control X, ...; if a theme, plugin, or platform writes
  it, the change is theirs to make"), with DEV wordings that name the front
  matter (Session 7). The recommendation's key is unchanged. Check versions:
  `peri.canonical.single` 2, `peri.canonical.absolute` 2, `peri.og.core` 4,
  `peri.og.url_matches_canonical` 3, `peri.lang` 3, `peri.jsonld.parses` 3,
  `epi.canonical.resolves` 2, `epi.og.image.resolves` 3,
  `epi.sitemap.listed` 2, and `epi.links.resolve` 2.

### Fixed

- A declared page that redirects to another declared page no longer stops
  the run (Session 7): the shared receipt has one snapshot, and each page
  keeps its own URL as its subject.

- Frame normalization version 3 (Session 6e): every hidden input keeps its
  name but not its value in `frame_sha256`, whatever the name (version 2 did
  so only for names with `csrf`, `token`, or `nonce`). Extractor versions read
  `+n3`.
- A finding about a head field takes its actor from `head_fields.toml`
  (Session 6e). On DEV, `peri.title`, `peri.jsonld.parses`, the `og:image`
  row of `peri.og.core`, `epi.og.image.resolves`, and `epi.og.image.shared`
  are `UNKNOWN`, and a robots directive under a crawler's name makes
  `peri.robots.directives` `UNKNOWN`. Those checks are at new versions
  (`peri.og.core` 3, the others 2).
- robots.txt matching moved from `urllib.robotparser`, whose answers differ
  between Python versions, to Cernis's own RFC 9309 matcher.
- The version is read from the package metadata.
- DESIGN.md went from draft 2 to draft 2.14; claims C-1, C-2, C-3, C-5, and
  C-5b have results (section 8), C-2b is fixed, and C-1b and C-2c are proposed.
- robots.txt reading is version 2 (`epi.robots.access` 1+c1+m2): only the
  first 500 KiB are parsed, a cut-off body keeps lines ended by CR, and a
  4xx answer allows everything even when its body then fails to decode.
- A fetch records and requests URLs without their fragment, and the run
  reuses one fetch for URLs that differ only by fragment.
- Every gzip member is decoded; raw deflate is recognized however the first
  bytes are split; a compressed body that ends early is `CONNECTION`.
- `store_body=False` no longer keeps the resource's robots.txt out of the
  cache.
- A trailing dot in a host no longer escapes pacing.
- Run ids carry a random suffix (`20261104T234017Z-a1b2c3`), so two runs that
  start in the same second get different ids.
- A whole fetch has a time budget (`FetchConfig.fetch_timeout`, 120 s by
  default): every attempt, retry wait, and redirect of the requested URL.
  robots.txt has its own budget and is never charged to the page's.
- The bare `cernis` command describes what Cernis does and points to
  `cernis --help`, instead of saying nothing is usable yet.

### Security

- Non-public addresses are refused on every hop, and connections go only to
  the screened addresses (ADR-005). Session 5e (ADR-005 amendment 1) added
  benchmarking, protocol-assignment, and 6to4 relay ranges, Azure's host
  address, every IPv6 address outside global unicast that carries no IPv4,
  and the IPv4 inside IPv4-translated and Teredo addresses.
- Resolving a host is bounded by `connect_timeout`, and a name the resolver
  cannot encode is `CONNECTION`, not a crash.
- Bodies are decoded with bounded output, so a small compressed body cannot
  expand past the size limit.
- Sitemaps are parsed by expat with handlers that refuse any DOCTYPE or
  entity declaration, in any encoding; entries per document and per site
  are capped; index children on other hosts are not followed.
- `--allow-loopback` is refused together with `--from-sitemap` or
  `--from-dev-user`, and warns otherwise.
- A DEV username must be letters, digits, and underscores before it is put
  in a URL.

## [0.0.1] - 2026-10-28

### Added

- Initial package to reserve the `cernis` name on PyPI.
- `cernis` command that prints a project status message, and `cernis --version`.
