# Session 9b: C-6 not evaluated, and the site after the review sheet

**Date:** 2026-12-01
**Phase:** 6 (DESIGN.md section 10)
**Version:** 0.1.0.dev0 (unchanged; not built for release, not published)

A docs-only session: no code, no claim fixed, no Decision Engine audit. After Session 9's full audit (run `20261201T184701Z-750291`, C-6's run) and before any review, the Owner changed kenwalger.com. This session records C-6 as not evaluated, records the changes as facts, confirms the final state with one single-page audit, and explains the "modified before published" dates Session 9 deferred.

One real audit was made, the one the session prompt names (step 3): one page, its robots.txt and sitemaps, its links, and the origin's llms.txt, at the normal politeness settings.

## Step 1: C-6 not evaluated

DESIGN.md section 8: the claims table's C-6 row ends "**Not evaluated** (2026-12-01, Session 9b)", the run bullet no longer says "awaiting the Owner's review", and a new bullet, "Result (2026-12-01, Session 9b): not evaluated", gives the reason. The Owner changed the audited pages (a `BlogPosting` JSON-LD block, an author `meta` tag, and the display name) before reviewing the sheet, so the run's findings about structured data and authors on the 22 originals can no longer be checked against what the pages contained at run time: the ledger keeps hashes, never bodies, and kenwalger.com's pages carry no validators, so they were not cached. C-6 neither held nor was falsified, and nothing was reclassified (principle 10). Testing the claim again would take a new claim, fixed before its own run. The review sheet's rows are unchanged.

## Step 2: the site changes, as facts

`docs/experiments/2026-12-geo-review.md` has a new section after the rows, "After the review sheet (2026-12-01, Session 9b)": the three changes (the Code Snippets PHP snippet and its date fix, the display name, the robots.txt `Sitemap:` lines), the Owner's earlier single-page run `20261201T201317Z-2cfa0b`, and how the changes bear on later runs: the first `cernis diff` across this date shows an `AUTHOR_METADATA` or `AUTHOR_FRAME` change on each original, with finding changes for the three JSON-LD-reading checks; C-2d is unaffected if its five runs all come after the changes.

## Step 3: the fresh audit

```text
cernis audit https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/ --site-type wordpress --cache-dir .cernis/cache-9b-2026-12-01 --format json --output reports/2026-12-01-9b-single.json
```

Run **`20261201T214551Z-5ad10f`**, ledger tip 16082 (checked `VERIFIED` before the write). The command is the prompt's, with a fresh cache and a JSON report (git-ignored) added.

- **Recommendations:** 0. 55 findings: 51 `OBSERVED`, no defect, 4 `NOT_DETERMINABLE` (four share links whose sites' robots.txt disallow Cernis).
- **Author sources agree:** the author meta tag and JSON-LD author both name Ken W. Alger. There is no `rel="author"` link.
- **Published dates agree** (JSON-LD and `article:published_time`, 2026-11-17), and **modified dates agree** (JSON-LD and `article:modified_time`, 2026-11-11). The date fix worked.
- **Sitemap:** `epi.sitemap.listed` read both `Sitemap:` lines. https://www.kenwalger.com/sitemap.xml was read and does not list the page; https://www.kenwalger.com/blog/wp-sitemap.xml answered 404.

**Not as expected, reported as found.** The page is in no sitemap Cernis read. The root `sitemap.xml` is a static file (`Last-Modified` 2017-05-21, 109 `http://` URLs, none of them a current post), and the blog's line names `wp-sitemap.xml`, which answers 404. Session 9's run, made before robots.txt had `Sitemap:` lines, read https://www.kenwalger.com/blog/sitemap.xml and found the page in its child `/blog/sitemap-1.xml`. Since Cernis reads robots.txt's `Sitemap:` lines first and stops when one is a sitemap (`src/cernis/sitemaps.py`, `discover_sitemaps`), a full run with the `/blog/` prefix map would now also stop at the root file and report every original as not listed. No code changed. Pointing the blog's `Sitemap:` line at https://www.kenwalger.com/blog/sitemap.xml is the Owner's call.

## Step 4: modified before published

DESIGN.md section 4, in "The GEO/AEO checks: sources and rules", has a new paragraph, "Modified before published": on WordPress a scheduled post's published date is its scheduled time, so its last edit before publication is earlier, a true fact about a scheduled post and not a data error. The step 3 page is the example (modified 2026-11-11, published 2026-11-17). `peri.dates` is unchanged (still version 1): it never compares published with modified dates. This settles the item Session 9 deferred, without a check change.

## Step 5: CLAUDE.md

A "C-6 not evaluated" stage paragraph, and the Next line: C-1b (fixing its sample and threshold, then a small, polite run on other authors' cross-posts); C-2d fixed, to run later in any quiet five days.

## Decisions

1. C-6 is not evaluated, by the Owner's direction, for the reason in step 1. The sheet is kept, not marked.

## Checks

No code or tests changed, so the six checks were not rerun. The new and changed prose was scanned for em-dashes.

## Deferred

- **C-1b:** fixing its sample and threshold (next session).
- **C-2d:** the Owner chooses its five quiet days.
- **The blog's `Sitemap:` line** (step 3): for the Owner, on the site.
- Session 9's other deferred items stand: `author.url`, reading `@context` for bare `@type` names, and the `rel="author"` link scope.

## Not touched

All code, tests, fixtures, and goldens; earlier session records; the rows of the review sheet.
