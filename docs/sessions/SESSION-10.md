# Session 10: claims C-7 and C-1b, the cross-post sampler, and every Sitemap: line

**Date:** 2026-12-01
**Phase:** 6 (DESIGN.md section 10)
**Version:** 0.1.0.dev0 (unchanged; not built for release, not published)

This session tested `epi.sitemap.listed` against the reading Session 9b suggested, fixed claims C-7 and C-1b before any fetch, built `cernis sample dev-crossposts`, counted one day of DEV's feed, and made one polite audit of 25 other developers' cross-posts. **Other authors' data:** nothing committed names an author, an article URL, or an original's host; per-article results are in the git-ignored `reports/` only.

Real network requests, all named by the session prompt: DEV's API documentation (read once), DEV's latest-articles feed (134 pages, through the normal fetcher, one request per second), and the one audit run of the sample (436 receipts, normal limits, robots.txt respected).

## Step 1: every Sitemap: line

The prompt asked for `epi.sitemap.listed` to read every `Sitemap:` line, since Session 9b "found that [it] reads only the first working `Sitemap:` line and stops". Four tests were written first (`tests/test_sitemaps.py`): a page listed only in the second sitemap is found; a stale first sitemap does not hide the second; an unreadable second sitemap makes the finding `NOT_DETERMINABLE` with both documents in the evidence; the one document limit covers both lines. **All four passed on the existing code.** `discover_sitemaps` already passes every `Sitemap:` line to `read_sitemaps` as roots, read in order within one limit, and Session 9b's run had fetched both of kenwalger.com's lines. What stops is the fallback: when a line names a working sitemap, `sitemap.xml` under the site's prefix is not tried, which is why kenwalger.com's blog sitemap, named by no line, was not read. Session 9b's record said it "stops when one is a sitemap", which read as if one line were read; the misreading came from that wording.

Decided with the Owner: **no version bump** (the behavior did not change, and a bump would show as a `CHECKER` change in every later diff), and **the fallback stays as it is**. The tests stay as a regression net; the module docstring (`src/cernis/sitemaps.py`) and DESIGN.md section 4 now say plainly that every line is read and when the fallback is not tried.

## Step 2: the claims, before any fetch

DESIGN.md section 8, "C-7 and C-1b: the fixed claims", written at about 22:10 UTC on 2026-12-01, before the API documentation or the feed was read. **Sample day: 2026-11-30 (UTC)**, the last complete UTC day. Rules the prompt left open, written in then: a canonical is on dev.to when its host is `dev.to` or ends in `.dev.to`; a missing or unusable `canonical_url` counts as not off dev.to, separately; every sampled pair counts in C-1b's denominator, unread or not; the day must have ended. C-1b's Proposed row (Session 5d: 10% of articles, `AUTHOR` defects) was removed from the Proposed table and its paragraph now points to the fixed claim.

## Step 3: the sampler

**DEV's API documentation** (https://developers.forem.com/api/v1, read 2026-12-01): `GET /api/articles/latest` returns "a list of articles ordered strictly by descending publication date", and "bypasses all Forem/DEV feed personalization and popularity algorithms"; `page` (default 1) and `per_page` (default 30, 1 to 1000); each article has `canonical_url`, `published_at`, `published_timestamp`, and `user.username`. `GET /api/articles` returns featured articles "ordered by descending popularity". The documentation states no rate limit.

**`cernis sample dev-crossposts`** (`src/cernis/sample.py`, the command in `src/cernis/cli.py`): pages the feed at 100 per page through the normal `Fetcher` (robots.txt, the honest user agent, `min_interval` of one second per host), and stops after the page that holds an article from before the day, or at the end of the feed. It counts the day's articles by canonical (C-7), applies C-1b's rule, and writes the pair map (no site types) and a counts file with no URL or name in it. It never fetches an article. A failed page, a page that is not a JSON array of articles, an article whose `published_at` or `url` cannot be read, a day that has not ended, or 200 pages without reaching the day stops it with `SampleError` and exit 1, and **nothing is written**. Repeats across a page boundary (the feed shifts when an article is published during the read) are counted once and reported; so are places where the feed's order is broken (none was).

**Tests** (`tests/test_sample.py`, 24, synthetic feed pages): day boundaries in UTC (offsets on both sides), one per author, exclusion (case-insensitive), canonicals on dev.to by host (subdomains, case, look-alike hosts), a missing, null, empty, or non-URL canonical, fewer than the limit, the limit stopping the sample but not the count, a failed page, a non-array page, an undated article, the end of the feed, the page cap, a repeated article, a day not ended, pacing (at least one second between feed requests with the default fetcher), the map loading as a pair map with no site types, and the command (files written, no username in the output or counts; nothing written on a failed page). **All 24 failed first**, on behavior, against a stub with the real types that returned an empty sample. One expectation of mine was corrected before the code passed: the day-boundary test's last article (`-05:00`, inside the day in UTC) followed an older one on the same page; the sampler reads the whole page that passes the day, so it rightly counts that article, and the test now expects it and one out-of-order step.

**The run:** `cernis sample dev-crossposts --date 2026-11-30 --limit 25 --exclude-user kenwalger --output reports\c1b-map.toml --counts reports\c1b-counts.json --cache-dir .cernis\cache-c1b-sample`: 134 pages, 13,344 distinct articles listed, 56 repeats, none out of order. 6,741 articles that day; 2,156 with a canonical off dev.to, 4,585 on dev.to, none without. **C-7 holds** (32%). C-1b's candidates: 981 authors; 1,175 later articles of an author already counted; 956 authors past the limit; none excluded; 25 pairs.

**Shown to the Owner before Step 4** (no names): 25 pairs, the originals' hosts by kind (20 own domains, one each on Medium, GitHub Pages, Netlify, Vercel, and itch.io), C-7's counts, and that by Cernis's own rules every original would be generic.

## The amendment, before the audit

The Owner amended C-1b (amendment 1, DESIGN.md section 8, dated 2026-12-01, before any page of the sample was fetched): under Cernis's own rules every original is generic with `UNKNOWN` actors, so C-1b would measure Cernis's unfamiliarity with the hosts. Originals on hosts the author deploys (own domains, GitHub Pages, Netlify, Vercel) are declared `owned`; Medium and itch.io stay generic. "Own domain" is assumed author-controlled even when a hosted CMS sits behind it, a stated assumption. Applied as a per-pair `site = "owned"` on 23 originals in `reports\c1b-map.toml`, by the host kinds already shown; the map before it is kept as `reports\c1b-map-unamended.toml`.

**The stranger's view without a second run.** Read before the run: a site type changes only actors. `owned` uses the generic extractor (`src/cernis/parse/extractors.py`, `SiteType.OWNED: GENERIC`), and every site-dependent branch picks an actor (`checks/peritext.py` `actor_for`, `checks/outcomes.py`, `checks/geo.py` `body_actor`/`page_actor`/`served_actor`, `checks/llms_txt.py` `llms_actor`); recommendations are made alike for `AUTHOR` and `UNKNOWN` defects (`checks/recommend.py`, `_ACTIONABLE`); `epi.pair.canonical` findings are `AUTHOR` on any site. So the stranger's view is the same run with every finding about an amended original, except the pair check's, read as `UNKNOWN`.

## Step 4: the audit

**Run `20261201T222903Z-5ad8b9`**: `cernis pairs --map reports\c1b-map.toml --cache-dir .cernis\cache-c1b-2026-12-01 --store .cernis\c1b-store --format json --output reports\c1b-run.json`, 22:29:03 to 22:35:43 UTC, the normal limits, once. 436 receipts; 2,410 findings (2,264 `OBSERVED`, 37 of them defects; 29 recommendations; 117 `NOT_DETERMINABLE`). `cernis store verify --store .cernis\c1b-store`: 2,896 entries, `VERIFIED`. The per-pair details are in `reports\c1b-results.md` (git-ignored), written by a scratch script in the session's scratchpad, as are the aggregates in `reports\c1b-aggregates.json`.

**C-1b holds:** 13 of 25 pairs (52%) have an author-actionable finding, every one on the original. **The stranger's view:** 0 of 25. Defects alone: 5 of 25 (20%). The most common kinds: no article structured data (7 pairs), no author named (5), `og:url` missing (5), `og:image` missing (3). `NOT_DETERMINABLE` was 2% of the DEV copies' findings, 6 to 8% on own domains and static hosts (3 per page, all `REQUIRES_EXTERNAL_DATA`: no article body), and 60% on the Medium original (403 to Cernis). All of it, aggregates only, is in `docs/experiments/2026-12-c1b.md` and DESIGN.md section 8.

## Decisions

1. `epi.sitemap.listed` keeps its version and its fallback (with the Owner).
2. C-1b amendment 1 (the Owner's), before the audit.
3. No Decision Engine audit: I proposed a fast one for the sampler, and the Owner declined it (read-only, well tested). The sitemap work changed no behavior.

## Checks

Tests: **1,643 before, 1,671 after** (24 sampler, 4 sitemap). All six checks pass in Git Bash and in PowerShell, `--python 3.12` included.

## Deferred

- **An article body on unrecognized hosts:** 72 of the 117 `NOT_DETERMINABLE` findings are the three body-dependent checks on generic or owned originals. A generic rule (one `<article>`, `<main>`, or an h-entry `e-content`) would need its own sources and tests; for the Owner to choose.
- **Recognizing hosts:** with no declaration, Cernis reported 0 of 25 pairs actionable. Known-host rules for static hosts (`*.github.io`, `*.netlify.app`, `*.vercel.app`) and platforms (Medium, Hashnode) would change actors for strangers; for the Owner to choose.
- **Medium:** answered 403 to Cernis; nothing to do politely.
- **kenwalger.com's blog `Sitemap:` line** (Session 9b): the Owner's, on the site.

## Not touched

Every check's version and behavior; earlier session records; the C-6 review sheet; `docs/experiments/2026-12-c2d.md`.
