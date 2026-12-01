# Session 9: the GEO/AEO checks, and claim C-6

**Date:** 2026-12-01
**Phase:** 6 (DESIGN.md section 10)
**Version:** 0.1.0.dev0 (unchanged; not built for release, not published)

This session added five checks that answer the Owner's original question most directly, whether a published article is missing what search engines and AI answer engines read: `peri.jsonld.article`, `peri.dates`, `peri.author`, `peri.content.served`, and the site-level `epi.llms_txt`, each at version 1. Claim C-6 was fixed in DESIGN.md section 8 first, before any of them existed. Then the first full audit after them was run, and its findings were written into a review sheet for the Owner.

Real network requests: the four source pages read for the rules (schema.org, Google Search Central, llmstxt.org, microformats.org), and the one full audit the session prompt names. The session also read local, git-ignored files only: a cached DEV body from C-2c's run 5 and the Owner's WordPress capture `reports/wp-capture-day2.html`, to see what real pages carry before writing the rules. Nothing from them was copied into the repository; every fixture is hand-written.

## Step 1: C-6, fixed before building

DESIGN.md section 8 has C-6 in the claims table and "C-6: the fixed claim", dated 2026-12-01, written before any check code: the claim ("The GEO/AEO checks report accurately"), the five checks, the falsifier (fewer than 95% correct on the Owner's review of every finding they produce in the first full audit after they are built), what "correct" means (the value, the status and defect flag, and the actor, all three), the audit's command, and how it is judged (the review sheet, Y out of the total, recorded with the review's date).

## Step 2: the five checks

`src/cernis/checks/geo.py` (the four peritext checks) and `src/cernis/checks/llms_txt.py` (`epi.llms_txt`). Each is in the registry at version 1, in DESIGN.md section 4's tables, in `cernis checks`, and in README's list. The peritext checks run after the existing ten on every page read whole (`geo_findings`, with `geo_recommendations`); on a page not read, each has one `NOT_DETERMINABLE` question with the page's reason (`QUESTIONS` in `outcomes.py`), with the same key the readable page's no-data fact has. `epi.llms_txt` runs once per run over all pages, read or not, like `epi.og.image.shared`, and the report puts it in the Site section.

**What each can and cannot say:**

| Check | Can say | Cannot say |
|---|---|---|
| `peri.jsonld.article` | For each Article, BlogPosting, NewsArticle, or TechArticle item (top level, top-level array, or `@graph`): whether `headline`, `author` (with a name, through `@id` in the same block), `datePublished`, `dateModified`, `image`, and `publisher` are present, and their values; a date that is not ISO 8601 (a defect); which Google-recommended properties are missing (a recommendation, on the fact) | Whether the values are true of the article; items nested inside other items (`mainEntity`); an `@id` that points outside the block; `author.url` |
| `peri.dates` | Every date from JSON-LD, `article:published_time` and `article:modified_time`, and `<time datetime>` in the article body (by class: `published`/`dt-published`, `updated`/`dt-updated`), and whether the published dates agree and the modified dates agree, as days in UTC | Dates outside the extracted body (a theme's footer `<time>`); a body `<time>` with no role class (reported, not compared); which date is the true one |
| `peri.author` | Every name from the author meta tag, `article:author` (URLs reported, not compared), JSON-LD `author`, and `rel="author"` links, and whether they name the same authors after NFC, whitespace, and case-folding | Visible bylines (no extractor knows where one is, and Cernis does not guess); whether two different spellings are one person |
| `peri.content.served` | The extracted body's word count as served, before scripts; `REQUIRES_RENDERING` for an app shell (no body, fewer than 50 words in `<body>`, a script that is not JSON-LD) | What a browser shows after scripts run; any page without an article extractor (generic: `REQUIRES_EXTERNAL_DATA`) |
| `epi.llms_txt` | For each site, at the prefix root and the origin root: the status, content type, size, and whether the first line is an H1; a 404 or 410 as no file | Whether the file's content is useful or current; anything as a defect (it is a proposal) |

**Sources**, each read on 2026-12-01 and cited in DESIGN.md section 4, "The GEO/AEO checks: sources and rules": schema.org version 30.1 (2026-09-16) for `Article`, `BlogPosting`, `Date`, and `DateTime`; Google Search Central's Article structured data documentation (no required properties; recommended `author`, `author.name`, `author.url`, `dateModified`, `datePublished`, `headline`, `image`); the llms.txt proposal at llmstxt.org (the H1 is the only required section, and comes first); and microformats h-entry (last edited 2025-07-02) for the `published` and `updated` class names, which the session added when the `<time>` rule needed a source for a date's role.

**What the real pages showed before the rules were written** (local files only): DEV writes one `Article` block with `headline`, `author`, both dates, an image list, and `publisher`, and its page has no author or `article:*` meta; DEV's header `<time>` is outside `#article-body`. kenwalger.com's article page has no JSON-LD at all, `article:published_time` and `article:modified_time` meta, no author meta, no `rel="author"` link, and its `<time>` elements are in the entry footer, outside `.entry-content`.

## Step 3: tests and docs

**Fixtures** (synthetic, `tests/fixtures/README.md`): `geo-wordpress.html` (an SEO plugin's `@graph`), `geo-dev.html`, `geo-generic.html`, `geo-no-structured-data.html`, `geo-bad-dates.html`, `geo-dates-disagree.html`, `geo-authors-disagree.html`, `app-shell.html`, and `llms-shaped.txt` and `llms-unshaped.txt` (the 404 is the scripted web's default).

**Tests:** `tests/test_checks_geo.py` (every fixture's findings, row by row, with status, defect, and actor, and the key summaries; ISO 8601 parsing; the UTC day; the no-promise test over every recommendation and summary, in both wordings; a run whose recommendations rest on facts passes C-4's four rules) and `tests/test_llms_txt.py` (through `audit()`: both roots, the shape, once per run, DEV, 503 and 429, robots.txt, an unread page, a redirect).

**Docs:** DESIGN.md sections 4 (five rows, and "The GEO/AEO checks: sources and rules"), 7 (every auditing command reads each site's llms.txt; `cernis checks` lists 22), and 8 (C-6); README's check list; CHANGELOG (unreleased); CLAUDE.md's current stage. DESIGN.md is at draft 2.18.

**Existing checks' versions did not change.** No existing check behaves differently. `Article` gained `times` (the body's `<time datetime>` elements), which no snapshot hash reads, so no extractor or normalization version moved either.

### Tests seen failing first

- `tests/test_llms_txt.py`: all 8 failed on behavior before the module existed (the audit gave no `epi.llms_txt` finding: `IndexError` or an empty list).
- `tests/test_checks_geo.py`: written before `geo.py`, so its first run failed at import, not on behavior. With the checks built and `geo_recommendations` an empty stub, 3 failed on behavior: the generic page's two recommendations and the bad-dates page's five (both `[] == [...]`), and one wording (below). The other rows passed on their first run against real code, so they are a pinned description rather than tests seen failing on behavior; that is said here plainly.
- Passed at once, as guards: `test_a_run_with_the_new_recommendations_holds_c4` (C-4's four rules over a run whose recommendations rest on facts).
- **One expected wording was changed after it failed:** the test expected the `rel=author` parts joined with ", and"; the code joined two parts with " and", which read ambiguously after "which gives no name". The code now joins them with "; " and the test says so.

### Existing tests changed on purpose

Each because a run now has more findings or requests, not because a rule changed:

| Test | Change |
|---|---|
| `test_audit.py`: the read-whole page | One more receipt (the site's `llms.txt`), 37 observed findings instead of 32, ids to `f-038` |
| `test_audit.py`: `_not_determinable` | An unread page still gets its site's one `epi.llms_txt` finding; the four new peritext questions come from `QUESTIONS` |
| `test_links.py`: skipped links | 5 requests instead of 4 (llms.txt) |
| `test_site_findings.py` | The Site section holds 2 findings (the shared image and llms.txt) |
| `test_cli.py` | `## Observed (36)` instead of 32 |
| `test_reports.py` | Site count 2; the Observed heading leaves out the 2 site facts; the empty-section test uses `geo-no-structured-data.html`, since `wordpress-entry.html`'s Article item now gets recommendations for its missing properties |
| `test_registry.py` | The five checks in the design list, `epi.llms_txt` implemented |
| `test_unknown_recommendations.py` | "write" added to the imperative list (`fix-date` opens with it); the two `peri.jsonld.article` templates reachable on generic pages, rendered through the real functions; `peri.jsonld.article` exempt from "moved its version", since it was born with its conditional wordings (`BORN_CONDITIONAL`) |
| Golden reports | Regenerated with `CERNIS_UPDATE_GOLDEN=1`, and the diff read: the five checks in the header, two `epi.llms_txt` facts in Site (dev.to `PLATFORM`, blog.example.com `AUTHOR`), the four peritext checks' findings on each page read, and four more questions on the page that timed out. Nothing else moved |

## The Owner's two changes, after the first run

The first full audit, `20261201T170309Z-a86484`, ran at 17:03 UTC, after the checks were first built. Before any review, and before the Decision Engine audit, the Owner asked for two changes:

1. **Recommendations when the structured data is missing entirely.** `peri.jsonld.article` with no article item now leads to `peri.jsonld.article.add-article` (add Article or BlogPosting structured data, naming the properties Google's Article documentation recommends, citing that page), and `peri.author` with no author in any source leads to `peri.author.add-author` (add the author, with a name, to the structured data, citing the same page). Both rest on the fact, are phrased as what to add and why, and pass the no-promise test; each has an `if-unknown` wording and an `if-unknown-dev` wording. When an article item lacks `author` and no source names anyone, `add-author` stands in for that item's `add-property:author`, so the page gets one recommendation about its author, not two.
2. **One source for DEV's JSON-LD control.** Every JSON-LD source in the new checks, and every recommendation about structured data, now takes the `json-ld` field's control from `head_fields.toml`: `UNKNOWN` on DEV (the file shows no JSON-LD property DEV alone controls, so none is `PLATFORM`), `AUTHOR` on WordPress and owned sites. `peri.content.served` stays `PLATFORM` on DEV, since it is about how the page is served, not JSON-LD. The DESIGN.md note that explained why these checks differed from the file is removed, and decision 1 below is superseded. Since DEV's JSON-LD is now `UNKNOWN`, a DEV page missing a recommended property gets the DEV wording ("If a key in the post's DEV front matter sets ...; if DEV writes it, only DEV can change it").

All checks are still at version 1: neither change was ever committed.

**Tests:** written first and seen failing on behavior, 6 of them: the DEV page's actors (`PLATFORM` where `UNKNOWN` was expected), the page with no structured data (no recommendation where two were expected), the three site types of the new actor test, and the bad-dates page's list (`add-property:author` where `add-author` was expected). One expectation of my own new test was then corrected: it required DEV's wording to open "If you control", but DEV's wording opens "If a key in the post's DEV front matter"; the test now requires a conditional "If ". Changed on purpose: `test_unknown_recommendations.py` (the four `peri.jsonld.article` and `peri.author` templates are reachable with `UNKNOWN` on generic pages and on DEV, rendered on DEV through a new synthetic DEV page with an Article item; `peri.author` joins `BORN_CONDITIONAL`), `test_audit.py` and `test_cli.py` (the two-canonicals page now has 3 recommendations: the canonical defect's, `add-article`, and `add-author`), `test_reports.py` (the empty-section test now uses `geo-wordpress.html`, whose structured data is complete), and the golden reports, regenerated and read: DEV's JSON-LD facts `UNKNOWN`, the DEV fixture's missing `dateModified` and `image` recommended in the DEV wording, and the WordPress page's `add-article` and `add-author`.

**The first run is superseded**, recorded here and in DESIGN.md section 8 under C-6: its findings were not the checks' findings as built, since both changes alter what the checks produce (44 more recommendations, and every DEV JSON-LD actor). No row of it was reviewed. It stays in the store. C-6 uses the run below. Its numbers, for the record: 399 findings (154, 132, 66, 44, and 3 by check), all `OBSERVED`, no defect, no recommendation; ledger tip 11459.

## Step 4: the full audit and the review sheet

- **Run** `20261201T184701Z-750291`: `cernis pairs --from-dev-user kenwalger --limit 25 --map reports\kenwalger-map.toml`, a fresh cache (`.cernis\cache-geo-2026-12-01c`), the normal settings; 44 subjects in 22 pairs, 171 receipts (163 answered 200, 8 answered 404), every page read whole. `cernis store verify`: tip 15941, `VERIFIED`. Report: `reports\2026-12-01-geo-full-3.json` (git-ignored). It is C-6's run: it was made after the audit's fixes (below), and two earlier runs are superseded.
- **Counts by check and status** (for information, not the claim):

  | Check | Observed | Defects | Recommendations | Not determinable |
  |---|---|---|---|---|
  | `peri.jsonld.article` | 154 | 0 | 22 | 0 |
  | `peri.dates` | 132 | 0 | 0 | 0 |
  | `peri.author` | 66 | 0 | 22 | 0 |
  | `peri.content.served` | 44 | 0 | 0 | 0 |
  | `epi.llms_txt` | 3 | 0 | 0 | 0 |

- **Actors:** on the 22 WordPress originals every page finding is `AUTHOR`; on the 22 DEV copies every JSON-LD fact is `UNKNOWN` and `peri.content.served` is `PLATFORM`; `epi.llms_txt` is `AUTHOR` for https://www.kenwalger.com/blog/llms.txt, `UNKNOWN` for https://www.kenwalger.com/llms.txt (outside the `/blog/` prefix), and `PLATFORM` for https://dev.to/llms.txt.
- **The review sheet** is `docs/experiments/2026-12-geo-review.md`: C-6's instructions at the top, the run, the counts and per-page notes (for information), then 443 rows grouped by page, the three `epi.llms_txt` rows first, each with an empty "Correct?" column.
- **What the run shows** (facts, for information):
  - All 22 WordPress originals have **no JSON-LD** and **name no author** in any source Cernis reads; each has `article:published_time` and `article:modified_time`, and that is all. Their visible byline is not read. Each gets the two recommendations to add article structured data and an author.
  - All 22 DEV copies have DEV's `Article` item with all six properties, so none gets a recommendation.
  - kenwalger.com has no `llms.txt` at `/blog/` or at the root (404 both); dev.to has one, opening with "# DEV Community".
  - Every page has exactly one published and one modified date source, so no page exercised the comparison: every agreement fact says there is nothing to compare.
  - In 12 of the 22 pairs the original has exactly one word more than its copy; in the other 10 the copy has more, by 5 to 107 words. Which words differ is not something these checks report.
  - Two facts no check reports (counted in the first run; the pages did not change): on 20 of the 44 pages the modified date falls on an earlier day than the published date (consistent with posts scheduled ahead), and in 12 of the 22 pairs the DEV copy's two dates equal the original's.
- **What C-6's review can and cannot test, from this run:** it can test the facts, the site-level llms.txt facts, the actors, and two kinds of recommendation. It cannot test defects, `NOT_DETERMINABLE`, a single missing property, or a real disagreement, since the run produced none; the synthetic tests cover those. That is a fact about the sample, stated before the review.
- **The second superseded run**, `20261201T180328Z-99b917` (tip 13700): made after the Owner's two changes, then superseded the same day, before any review, because the audit's fixes change 45 of its 443 findings (44 word counts, now without punctuation tokens, and the actor of https://www.kenwalger.com/llms.txt, now `UNKNOWN`). It stays in the store. DESIGN.md section 8 records both superseded runs under C-6.

## Decisions

1. *(Superseded the same session by the Owner's second change above: JSON-LD's actor now comes from `head_fields.toml`.)* As first built, JSON-LD was `PLATFORM` on DEV for these checks, as the session prompt directed for DEV-generated structured data, though `head_fields.toml` lists DEV's `json-ld` field as `UNKNOWN`.
2. **Only the sources found are findings**; the agreement fact carries every source searched and not found as evidence. One finding per absent source would have added about 290 rows saying "absent" to the review with nothing more in them.
3. **Dates are compared as days**, in UTC when the value has a time zone and as written when it has none.
4. **A body `<time>` element's role comes from its class** (h-entry and hAtom), and one with no role class is reported, not compared. The prompt's `<time>` source needed a role to be compared at all; the class is the only published way to state one.
5. **Authors are compared as sets of names per source**, so a JSON-LD list of two co-authors differs from a meta tag naming one. A URL in `article:author` is reported and not compared, since the Open Graph article type allows a profile URL there.
6. **`epi.llms_txt` is site-level**, one finding per URL per run, subject the site's first page, in the Site section; a URL the fetcher refuses outright gets no finding (as for a canonical).
7. **Recommendations rest on facts** for missing Google-recommended properties, never for `publisher`, and with conditional wordings for `UNKNOWN`; and (the Owner's first change) for a page with no article item or no author anywhere. C-4's rule 1 accepts them (an `OBSERVED` finding of the run).
8. **An unread page asks one `peri.jsonld.article` question** (target empty), matching the key of the no-item fact, not one per property.
9. **App shell threshold:** no extracted body, fewer than 50 words of visible text in `<body>`, and at least one script a browser runs (no `type`, or a JavaScript `type`; after the audit, data blocks are not counted).

## Checks

Test count: **1541 before, 1643 after** (102 new, counting parametrized cases: 82 in `test_checks_geo.py` and 20 in `test_llms_txt.py`; 43 before the audit, 59 from its fixes).

**All six checks pass in both shells**, after the audit's fixes:

- Git Bash (Claude Code's): `ruff check`, `ruff format --check`, `mypy --strict` (93 source files), `pydoclint src tests`, `pytest` (1643 passed), and `uv run --isolated --python 3.12 pytest` (1643 passed).
- Windows PowerShell 5.1, with `C:\Windows\System32` first on `PATH`: the same six (`pytest` 1643 passed; `--python 3.12` 1643 passed).
- An earlier PowerShell run, before the Owner's changes, was stopped by Claude Code because the machine was low on memory, after its first five checks passed (1581 tests) and before the 3.12 run finished; that was not a test result. Every run since was made one at a time, in the foreground.

The AQG construction checker could not run, for the reason recorded since Session 8 (no symbolic links on this machine); the ledger `.aqg/code-construction/session-09.md` (git-ignored) records it as a skipped check.

## Deferred

- **C-6's result:** the Owner's review of the 443 rows of run `20261201T184701Z-750291`, then recording the count in DESIGN.md section 8.
- **`author.url`** (audit V1 f12), and reading a block's `@context` for bare `@type` names (V1 f3).
- **`rel="author"` link scope** (V1 f6): their text is taken as a name anywhere on the page.
- **Visible bylines:** only when an extractor learns where a byline is (WordPress themes put it in `.byline`, but that is the theme's, not WordPress's).
- **Dates outside the article body** (a theme's `<time class="entry-date published">` in the entry footer): not read, by the prompt's scope.
- **Items nested inside other items** (DEV's `mainEntity`), and `@id` references across blocks.
- **Modified before published:** reported by no check; a later session could decide whether it belongs in `peri.dates`.

## Audit

**`aud_oFBFT7QtDC`, mode `standard`**, approved by the Owner after the two changes. The artifact was real code only, 124 KB: `geo.py` and `llms_txt.py` whole (with the byte-order-mark fix below), the diffs of `audit.py`, `outcomes.py`, `recommend.py`, `recommendations.py`, `registry.py`, `parse/html.py`, and `parse/extractors.py` against HEAD, `tests/test_checks_geo.py` and `tests/test_llms_txt.py` whole, and the eight HTML and two text fixtures whole. `head_fields.toml` was left out for size; the context quoted its relevant entries exactly. Three voices: Voice 1 (OpenAI gpt-6.2-sol) 17 findings, Voice 2 (Claude sonnet-5-5) 12, Voice 3 (Kimi k2.7-code) 3; all three `has-serious-issues`. A "billing skipped" note for Kimi concerned cost accounting only.

**Before submitting**, reading the artifact showed one defect of my own: `llms_txt.py` held a literal, invisible byte-order mark where `"﻿"` was meant. It is now the escape, with a guard test (`test_a_byte_order_mark_is_not_part_of_the_first_line`).

**Facts checked before deciding:** `parse_iso_date("9999-12-31T23:00:00-05:00")` and `"0001-01-01T00:00:00+01:00"` raised `OverflowError`; the WordPress fixture's body split into 39 tokens, three of them a comma and two periods; the fetcher raises `FetchError` only from `url_problem` (not an absolute http(s) URL, or user information), so an llms.txt URL built from a fetched page cannot raise it, and robots.txt and the address screen return receipts.

| Finding(s) | Decision | Why, and what changed |
|---|---|---|
| V1 f1, V2 f1: a date at the edge of the calendar crashes the audit | **Accepted** | `iso_date` catches the overflow: such a value is ISO 8601 and not comparable. Tests failed first (`OverflowError`) |
| V1 f2, V3 f3, V2 f4: the date rule is narrower than ISO 8601 (signed or expanded years, reduced dates, ordinal and week dates, basic format, year 0, value objects) and accepts non-ASCII digits | **Accepted** | `iso_date` recognizes ISO 8601's date forms and the time forms schema.org's `DateTime` allows, ASCII digits only, with value checks; `{"@value": ...}` is unwrapped. A valid value that names no placeable day is not compared. DESIGN.md section 4 states the rule. 14 cases that were false defects, and 7 that must stay defects, failed first where the rule changed |
| V1 f3, V2 f7: any IRI ending `/Article` counted; `schema:` names did not | **Accepted in part** | `schema:` names and schema.org IRIs count; another vocabulary's does not. A bare name is still taken as schema.org's without reading `@context` (stated as a known limit) |
| V1 f4, V2 f7: a single-node `@graph`, and an `@id` whose first node has no name | **Accepted** | Both read. Tests failed first |
| V1 f5, V2 f7: a block that did not parse still led to "add Article structured data" | **Accepted** | The fact covers the parsed blocks and says so; no `add-article` then, since `peri.jsonld.parses` already asks for the JSON fix |
| V1 f6, V2 f5: rel=author labels and URLs taken as names; links read from the whole page | **Accepted in part** | A URL is never compared as a name, in any source. The whole-page scope stays: the prompt names `rel="author"` links without a scope, and on WordPress themes the byline is outside `.entry-content`. "About the author" labels and other articles' bylines are stated as a known limit |
| V1 f7: two items' authors merged into one source | **Accepted** | Each item is its own source (`JSON-LD author (item 2)`) |
| V1 f8, V2 f6: a `<time>` with both roles lost one; a role-less duration was called "not ISO 8601" | **Accepted** | Both roles count; role-less values are never in that list |
| V2 f10 (dates): a date-only value and a zoned one on different UTC days were called a disagreement | **Accepted** | "name different days ... may name the same local day" unless every value has a time zone. The `geo-dates-disagree` expectation changed accordingly |
| V1 f9, V2 f9, V3 f2: `FetchError` is dropped silently | **Rejected** | Unreachable (facts above). The comment now says why, and what does produce a not-determinable finding |
| V1 f9, V3 f1: not-determinable llms.txt findings omit "a proposal, not a standard" | **Accepted** | Added; the 503/429 test checks it |
| V1 f10: tab after `#` rejected, `# ###` accepted | **Accepted** | `is_h1` follows CommonMark 0.31.2's ATX heading (read 2026-12-01, cited in DESIGN.md) and requires text. Tests failed first |
| V1 f11, V2 f12: the origin's llms.txt took the `/blog/` page's actor | **Accepted** | `UNKNOWN` outside a narrower prefix. V2's other point, that the actor bypasses `head_fields.toml`, is rejected: llms.txt is not a head field |
| V2 f2: the origin's file reported once per site key | **Accepted** | Reported once, for the first site that names it. Test failed first |
| V1 f12: `author.url` not checked | **Rejected** | The session prompt's list is "author (with a name)", and DESIGN.md says `author.url` is not checked; adding it would be a check nobody asked for. A later session may |
| V1 f13: `add-author` names "Article or BlogPosting" on a `NewsArticle` page, and overlaps `add-article` | **Accepted in part** | It names the item that exists ("its NewsArticle item (JSON-LD block 1)"). Both recommendations on a page with no item stay, as the Owner asked for both |
| V1 f14: `fix-date` quotes the page's value, which could carry outcome words into the text C-4 checks | **Accepted** | The value stays in the evidence only |
| V1 f15, V2 f10 (app shell): the heuristic is stated as a cause; data scripts counted | **Accepted in part** | Only scripts a browser runs count; the summary gives the counts "as a JavaScript app shell has", not a cause. `REQUIRES_RENDERING` stays, as the prompt specifies |
| V1 f16, V2 f11: tests that do not test what they say | **Accepted** | An NFC and case-folding agreement test; DEV wordings exercised, with a check that advice exists; the WordPress shell test renamed; the header now says one count was first pinned wrong. Not added: llms.txt 401/403 (the same `classify` path the page tests cover) and a non-UTF-8 llms.txt |
| V1 f17, V2 f3: 39 words counts three punctuation marks | **Accepted** | A word has a letter or digit; the expectation is 36. My own independent count before the code had the same flaw (tags replaced by spaces). The DEV golden fixture moved from 47 to 44 |
| V2 f8: recommendations re-parse summaries with `endswith` | **Accepted in part** | An anchored pattern reads the module's own item name, and the rest is compared whole, so a value cannot change the advice; test `test_a_name_ending_like_a_state_does_not_change_the_advice` failed first. Structured fields on `Finding` were not added (a model change for one check) |

**Count:** 32 findings; **29 accepted** (10 in part), **3 rejected** (V1 f12; V2 f9; V3 f2; and the `FetchError` halves of V1 f9 and V2 f12's control-file point, which are inside accepted findings). No version moved: every check is still at version 1, never committed.

**Tests seen failing first, for the fixes:** 35 in `test_checks_geo.py` and 6 in `test_llms_txt.py` failed on behavior against a stub that kept the old rules (`iso_date` delegating to the old parser, `is_h1` the old pattern), before the code changed. Two of my new tests needed their setup corrected before they showed the bug: the promise test's DEV case on `geo-dev` (which rightly has no advice), and the "X, but empty" name, whose first version ended in a period and so never matched.

## Not touched

- Every existing check's behavior and version; the normalization, extractors' versions, and classifier.
- C-2d's procedure and fixed claim, which will run under whatever versions are current at its run 1.
