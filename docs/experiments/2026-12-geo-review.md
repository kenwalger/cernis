# Claim C-6: the review sheet

Claim C-6, fixed in `docs/DESIGN.md` section 8 on 2026-12-01 (Session 9) before any of its checks ran on a real page: **the GEO/AEO checks report accurately.** It is falsified if, on the Owner's review of every finding the five checks produce in this audit, fewer than 95% are correct.

## How to review

Each row is one finding of `peri.jsonld.article`, `peri.dates`, `peri.author`, `peri.content.served`, or `epi.llms_txt`, recommendations included. For each, open the page (or the llms.txt URL) and its HTML source as served (view-source, not the browser's inspector, which shows the page after scripts ran), and mark the last column:

- **Y** if all three hold:
  1. **The value** the row reports, or says is absent, is what the page or file actually contains. For an agreement fact, the comparison it states is right for the values it lists. For a recommendation, the property it names is in fact missing, empty, or nameless (or the date is in fact not ISO 8601).
  2. **The status and the defect flag** are right under DESIGN.md section 4's table: a defect only for a JSON-LD date that is not ISO 8601; everything else a fact (`OBSERVED`, no defect), a `RECOMMENDATION`, or `NOT_DETERMINABLE` with the reason the row gives.
  3. **The actor** is right under DESIGN.md section 3 and section 4's "Actors" paragraph: on WordPress, `AUTHOR`; on DEV, `UNKNOWN` for JSON-LD and for recommendations about structured data (DEV's `json-ld` field is `UNKNOWN` in `head_fields.toml`), `PLATFORM` for how the page is served and for dev.to's llms.txt, `UNKNOWN` for an origin's llms.txt outside a `[[site]]` prefix, `AUTHOR` for the article body.
- **N** if any one of them is wrong. Add a word on which one in the row, if you like.

Do not mark by what you would like the check to say: a row is correct if it reports the page accurately under the rules as fixed, even when the rule itself seems wrong to you (note those separately; a rule is changed in a later session, for its own reason, and never to rescue the claim, principle 10).

**Recording the result.** Count the Y rows and all rows (every row counts; none is skipped). The result is Y out of the total, and C-6 holds at 95% or more. Record the two numbers, the date of the review, and each N row's number and reason in DESIGN.md section 8, in the session that records it.

## The run

- **Run id:** `20261201T184701Z-750291`, started 2026-12-01T18:47:01.632118+00:00, finished 2026-12-01T18:49:25.230011+00:00, Cernis 0.1.0.dev0.
- **Command:** `cernis pairs --from-dev-user kenwalger --limit 25 --map reports\kenwalger-map.toml --cache-dir .cernis\cache-geo-2026-12-01c --store .cernis\store --format json --output reports\2026-12-01-geo-full-3.json`, with `reports\kenwalger-map.toml` declaring https://www.kenwalger.com/blog/ WordPress by a `[[site]]` prefix, a fresh cache directory, and the normal politeness settings.
- **Pages:** 44 subjects in 22 pairs; 171 receipts (163 answered 200, 8 answered 404).
- **Rows to review:** 443.

## For information, not part of the claim

### Counts by check and status

| Check | Observed | of which defects | Recommendations | Not determinable |
|---|---|---|---|---|
| `peri.jsonld.article` | 154 | 0 | 22 | 0 |
| `peri.dates` | 132 | 0 | 0 | 0 |
| `peri.author` | 66 | 0 | 22 | 0 |
| `peri.content.served` | 44 | 0 | 0 | 0 |
| `epi.llms_txt` | 3 | 0 | 0 | 0 |
| All five | 399 | 0 | 44 | 0 |

### Per page: the facts most likely to be worth acting on

Plain facts from the rows below, picked by kind (missing recommended properties, date defects, dates or authors that disagree, no structured data, no author named anywhere). Nothing here is a score or a prediction.

- https://www.kenwalger.com/blog/developer-relations/sealing-my-own-experiment/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/developer-relations/one-script-four-documents/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/developer-relations/a-word-list-tied-the-model/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/software-engineering/plan-stamping-for-software/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/software-engineering/rack-before-you-remember/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/ai/nothing-reported-it
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/uncategorized/world-series-pitching-predictions-2026/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/software-engineering/tuesday-isnt-a-valid-state-transition/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/ai-engineering/introducing-b-tap-token-attribution-provenance/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/ai/do-you-actually-need-an-llm/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/programming/data-types-across-programming-languages/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/ai/ai-cost-attribution-observability/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/software-engineering/metric-vs-system-state-observability/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/software-architecture/code-review-authority-boundary-capability-security/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/developer-relations/dev-to-api-author-analytics-python/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
- https://www.kenwalger.com/blog/ai-engineering/architecture/memory-is-a-system-not-a-prompt/
  - The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  - The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.

## The rows

Grouped by page, in the run's order (each pair's original, then its copy). The site-level `epi.llms_txt` rows come first, under the page that is their subject. "Value or summary" is the finding's own summary; for a recommendation, its action. Evidence is in the run's JSON report (`reports\2026-12-01-geo-full-3.json`, git-ignored), by the row's finding id.

### Site level: llms.txt

| # | Finding | Subject | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 1 | f-1979 | https://www.kenwalger.com/blog/developer-relations/sealing-my-own-experiment/ | https://www.kenwalger.com/blog/llms.txt | OBSERVED | no | AUTHOR | https://www.kenwalger.com/blog/llms.txt answered 404: there is no llms.txt there. llms.txt is a proposal (llmstxt.org), not a standard. |  |
| 2 | f-1980 | https://www.kenwalger.com/blog/developer-relations/sealing-my-own-experiment/ | https://www.kenwalger.com/llms.txt | OBSERVED | no | UNKNOWN | https://www.kenwalger.com/llms.txt answered 404: there is no llms.txt there. llms.txt is a proposal (llmstxt.org), not a standard. |  |
| 3 | f-1981 | https://dev.to/kenwalger/sealing-my-own-experiment-1674 | https://dev.to/llms.txt | OBSERVED | no | PLATFORM | https://dev.to/llms.txt answered 200 with Content-Type text/plain; charset=utf-8 and 2835 bytes, and its first line is an H1 heading (# DEV Community), the one section the proposal requires. llms.txt is a proposal (llmstxt.org), not a standard. |  |

### https://www.kenwalger.com/blog/developer-relations/sealing-my-own-experiment/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 4 | f-015 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 5 | f-016 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-12-01T15:03:00+00:00 (2026-12-01 in UTC). |  |
| 6 | f-017 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-11-30T17:31:44+00:00 (2026-11-30 in UTC). |  |
| 7 | f-018 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-12-01); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-11-30); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 8 | f-019 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 9 | f-020 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2058 words in the HTML as served, before any script runs. |  |
| 10 | f-021 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-015) |  |
| 11 | f-022 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-019) |  |

### https://dev.to/kenwalger/sealing-my-own-experiment-1674

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 12 | f-037 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Sealing My Own Experiment". |  |
| 13 | f-038 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 14 | f-039 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-12-01T15:36:00Z. |  |
| 15 | f-040 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-11-30T17:36:39Z. |  |
| 16 | f-041 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F12dpoz6jlvwskqecu2y5.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F12dpoz6jlvwskqecu2y5.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F12dpoz6jlvwskqecu2y5.png. |  |
| 17 | f-042 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 18 | f-043 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-12-01T15:36:00Z (2026-12-01 in UTC). |  |
| 19 | f-044 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-11-30T17:36:39Z (2026-11-30 in UTC). |  |
| 20 | f-045 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-12-01); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-11-30); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 21 | f-046 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 22 | f-047 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 23 | f-048 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2057 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/developer-relations/one-script-four-documents/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 24 | f-063 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 25 | f-064 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-11-24T13:30:00+00:00 (2026-11-24 in UTC). |  |
| 26 | f-065 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-11-17T18:39:05+00:00 (2026-11-17 in UTC). |  |
| 27 | f-066 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-11-24); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-11-17); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 28 | f-067 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 29 | f-068 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2685 words in the HTML as served, before any script runs. |  |
| 30 | f-069 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-063) |  |
| 31 | f-070 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-067) |  |

### https://dev.to/kenwalger/one-script-four-documents-2lb

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 32 | f-085 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "One Script, Four Documents". |  |
| 33 | f-086 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 34 | f-087 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-11-24T14:03:00Z. |  |
| 35 | f-088 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-11-17T18:44:32Z. |  |
| 36 | f-089 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fk1zboe1xqw3pyedh4u5r.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fk1zboe1xqw3pyedh4u5r.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fk1zboe1xqw3pyedh4u5r.png. |  |
| 37 | f-090 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 38 | f-091 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-11-24T14:03:00Z (2026-11-24 in UTC). |  |
| 39 | f-092 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-11-17T18:44:32Z (2026-11-17 in UTC). |  |
| 40 | f-093 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-11-24); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-11-17); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 41 | f-094 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 42 | f-095 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 43 | f-096 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2684 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 44 | f-111 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 45 | f-112 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-11-17T13:08:00+00:00 (2026-11-17 in UTC). |  |
| 46 | f-113 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-11-11T20:38:51+00:00 (2026-11-11 in UTC). |  |
| 47 | f-114 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-11-17); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-11-11); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 48 | f-115 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 49 | f-116 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2489 words in the HTML as served, before any script runs. |  |
| 50 | f-117 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-111) |  |
| 51 | f-118 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-115) |  |

### https://dev.to/kenwalger/do-you-need-an-ai-review-panel-151n

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 52 | f-133 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Do You Need an AI Review Panel?". |  |
| 53 | f-134 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 54 | f-135 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-11-17T14:11:00Z. |  |
| 55 | f-136 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-11-11T19:35:48Z. |  |
| 56 | f-137 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fah3zsqidr0kk9thlbldh.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fah3zsqidr0kk9thlbldh.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fah3zsqidr0kk9thlbldh.png. |  |
| 57 | f-138 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 58 | f-139 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-11-17T14:11:00Z (2026-11-17 in UTC). |  |
| 59 | f-140 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-11-11T19:35:48Z (2026-11-11 in UTC). |  |
| 60 | f-141 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-11-17); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-11-11); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 61 | f-142 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 62 | f-143 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 63 | f-144 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2488 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/developer-relations/a-word-list-tied-the-model/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 64 | f-159 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 65 | f-160 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-11-10T14:08:00+00:00 (2026-11-10 in UTC). |  |
| 66 | f-161 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-11-02T19:22:13+00:00 (2026-11-02 in UTC). |  |
| 67 | f-162 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-11-10); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-11-02); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 68 | f-163 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 69 | f-164 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 3028 words in the HTML as served, before any script runs. |  |
| 70 | f-165 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-159) |  |
| 71 | f-166 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-163) |  |

### https://dev.to/kenwalger/a-word-list-tied-the-model-213o

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 72 | f-181 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "A Word List Tied the Model". |  |
| 73 | f-182 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 74 | f-183 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-11-10T14:16:00Z. |  |
| 75 | f-184 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-11-17T16:12:51Z. |  |
| 76 | f-185 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fobvw8mhqo570ibezqhhk.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fobvw8mhqo570ibezqhhk.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fobvw8mhqo570ibezqhhk.png. |  |
| 77 | f-186 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 78 | f-187 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-11-10T14:16:00Z (2026-11-10 in UTC). |  |
| 79 | f-188 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-11-17T16:12:51Z (2026-11-17 in UTC). |  |
| 80 | f-189 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-11-10); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-11-17); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 81 | f-190 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 82 | f-191 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 83 | f-192 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 3027 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/software-engineering/plan-stamping-for-software/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 84 | f-207 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 85 | f-208 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-11-05T14:49:31+00:00 (2026-11-05 in UTC). |  |
| 86 | f-209 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-11-05T14:53:41+00:00 (2026-11-05 in UTC). |  |
| 87 | f-210 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-11-05); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-11-05); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 88 | f-211 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 89 | f-212 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 1769 words in the HTML as served, before any script runs. |  |
| 90 | f-213 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-207) |  |
| 91 | f-214 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-211) |  |

### https://dev.to/kenwalger/plan-stamping-for-software-4ein

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 92 | f-229 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Plan Stamping, for Software". |  |
| 93 | f-230 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 94 | f-231 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-11-05T14:54:25Z. |  |
| 95 | f-232 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-11-05T14:54:25Z. |  |
| 96 | f-233 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F2zo9qu20538eija6ia4c.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F2zo9qu20538eija6ia4c.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F2zo9qu20538eija6ia4c.png. |  |
| 97 | f-234 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 98 | f-235 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-11-05T14:54:25Z (2026-11-05 in UTC). |  |
| 99 | f-236 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-11-05T14:54:25Z (2026-11-05 in UTC). |  |
| 100 | f-237 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-11-05); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-11-05); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 101 | f-238 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 102 | f-239 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 103 | f-240 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 1768 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/software-engineering/rack-before-you-remember/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 104 | f-255 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 105 | f-256 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-11-03T13:18:00+00:00 (2026-11-03 in UTC). |  |
| 106 | f-257 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-26T15:50:30+00:00 (2026-10-26 in UTC). |  |
| 107 | f-258 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-11-03); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-26); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 108 | f-259 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 109 | f-260 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2382 words in the HTML as served, before any script runs. |  |
| 110 | f-261 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-255) |  |
| 111 | f-262 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-259) |  |

### https://dev.to/kenwalger/rack-before-you-remember-2jl3

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 112 | f-277 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Rack Before You Remember". |  |
| 113 | f-278 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 114 | f-279 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-11-03T13:53:00Z. |  |
| 115 | f-280 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-11-03T13:53:00Z. |  |
| 116 | f-281 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjta595mrd2d2908smur0.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjta595mrd2d2908smur0.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjta595mrd2d2908smur0.png. |  |
| 117 | f-282 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 118 | f-283 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-11-03T13:53:00Z (2026-11-03 in UTC). |  |
| 119 | f-284 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-11-03T13:53:00Z (2026-11-03 in UTC). |  |
| 120 | f-285 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-11-03); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-11-03); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 121 | f-286 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 122 | f-287 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 123 | f-288 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2381 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 124 | f-303 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 125 | f-304 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-29T15:37:17+00:00 (2026-10-29 in UTC). |  |
| 126 | f-305 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-29T15:37:21+00:00 (2026-10-29 in UTC). |  |
| 127 | f-306 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-29); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-29); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 128 | f-307 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 129 | f-308 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 3368 words in the HTML as served, before any script runs. |  |
| 130 | f-309 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-303) |  |
| 131 | f-310 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-307) |  |

### https://dev.to/kenwalger/sixty-feet-six-inches-of-october-3e00

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 132 | f-325 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Sixty Feet, Six Inches of October". |  |
| 133 | f-326 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 134 | f-327 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-29T15:40:03Z. |  |
| 135 | f-328 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-29T15:40:03Z. |  |
| 136 | f-329 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjyct15ruvf58pm4ad5hg.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjyct15ruvf58pm4ad5hg.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjyct15ruvf58pm4ad5hg.png. |  |
| 137 | f-330 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 138 | f-331 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-29T15:40:03Z (2026-10-29 in UTC). |  |
| 139 | f-332 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-29T15:40:03Z (2026-10-29 in UTC). |  |
| 140 | f-333 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-29); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-29); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 141 | f-334 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 142 | f-335 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 143 | f-336 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 3367 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 144 | f-351 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 145 | f-352 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-29T12:57:00+00:00 (2026-10-29 in UTC). |  |
| 146 | f-353 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-26T15:46:44+00:00 (2026-10-26 in UTC). |  |
| 147 | f-354 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-29); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-26); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 148 | f-355 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 149 | f-356 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 964 words in the HTML as served, before any script runs. |  |
| 150 | f-357 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-351) |  |
| 151 | f-358 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-355) |  |

### https://dev.to/kenwalger/a-message-from-our-founder-on-the-winding-down-of-laasy-467a

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 152 | f-373 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "A Message From Our Founder: On the Winding Down of LaaSy™". |  |
| 153 | f-374 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 154 | f-375 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-29T14:00:00Z. |  |
| 155 | f-376 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-11T00:34:44Z. |  |
| 156 | f-377 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fla1fru3777ol9bvsae55.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fla1fru3777ol9bvsae55.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fla1fru3777ol9bvsae55.png. |  |
| 157 | f-378 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 158 | f-379 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-29T14:00:00Z (2026-10-29 in UTC). |  |
| 159 | f-380 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-11T00:34:44Z (2026-10-11 in UTC). |  |
| 160 | f-381 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-29); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-11); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 161 | f-382 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 162 | f-383 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 163 | f-384 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 963 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 164 | f-399 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 165 | f-400 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-28T12:38:00+00:00 (2026-10-28 in UTC). |  |
| 166 | f-401 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-22T16:56:49+00:00 (2026-10-22 in UTC). |  |
| 167 | f-402 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-28); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-22); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 168 | f-403 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 169 | f-404 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2953 words in the HTML as served, before any script runs. |  |
| 170 | f-405 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-399) |  |
| 171 | f-406 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-403) |  |

### https://dev.to/kenwalger/four-ways-a-test-can-lie-to-you-2ibf

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 172 | f-421 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Four Ways a Test Can Lie to You". |  |
| 173 | f-422 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 174 | f-423 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-28T13:32:00Z. |  |
| 175 | f-424 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-22T16:04:46Z. |  |
| 176 | f-425 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjn2ygonhg2bm9uetvhqj.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjn2ygonhg2bm9uetvhqj.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fjn2ygonhg2bm9uetvhqj.png. |  |
| 177 | f-426 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 178 | f-427 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-28T13:32:00Z (2026-10-28 in UTC). |  |
| 179 | f-428 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-22T16:04:46Z (2026-10-22 in UTC). |  |
| 180 | f-429 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-28); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-22); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 181 | f-430 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 182 | f-431 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 183 | f-432 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2958 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 184 | f-447 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 185 | f-448 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-27T12:30:00+00:00 (2026-10-27 in UTC). |  |
| 186 | f-449 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-26T15:38:41+00:00 (2026-10-26 in UTC). |  |
| 187 | f-450 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-27); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-26); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 188 | f-451 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 189 | f-452 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2695 words in the HTML as served, before any script runs. |  |
| 190 | f-453 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-447) |  |
| 191 | f-454 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-451) |  |

### https://dev.to/kenwalger/your-website-changed-did-the-ai-get-the-memo-2jgc

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 192 | f-469 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Your Website Changed. Did the AI Get the Memo?". |  |
| 193 | f-470 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 194 | f-471 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-27T13:07:00Z. |  |
| 195 | f-472 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-27T13:07:00Z. |  |
| 196 | f-473 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F6cba4omhjxt0d5crpjg2.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F6cba4omhjxt0d5crpjg2.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F6cba4omhjxt0d5crpjg2.png. |  |
| 197 | f-474 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 198 | f-475 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-27T13:07:00Z (2026-10-27 in UTC). |  |
| 199 | f-476 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-27T13:07:00Z (2026-10-27 in UTC). |  |
| 200 | f-477 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-27); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-27); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 201 | f-478 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 202 | f-479 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 203 | f-480 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2694 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/ai/nothing-reported-it

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 204 | f-495 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 205 | f-496 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-22T12:49:00+00:00 (2026-10-22 in UTC). |  |
| 206 | f-497 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-30T15:44:24+00:00 (2026-10-30 in UTC). |  |
| 207 | f-498 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-22); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-30); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 208 | f-499 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 209 | f-500 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 3028 words in the HTML as served, before any script runs. |  |
| 210 | f-501 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-495) |  |
| 211 | f-502 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-499) |  |

### https://dev.to/kenwalger/nothing-reported-it-9ke

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 212 | f-517 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Nothing Reported It". |  |
| 213 | f-518 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 214 | f-519 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-22T13:34:00Z. |  |
| 215 | f-520 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-30T13:40:18Z. |  |
| 216 | f-521 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fp0waeaiv76zg8lygmjra.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fp0waeaiv76zg8lygmjra.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fp0waeaiv76zg8lygmjra.png. |  |
| 217 | f-522 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 218 | f-523 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-22T13:34:00Z (2026-10-22 in UTC). |  |
| 219 | f-524 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-30T13:40:18Z (2026-10-30 in UTC). |  |
| 220 | f-525 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-22); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-30); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 221 | f-526 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 222 | f-527 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 223 | f-528 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 3079 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/uncategorized/world-series-pitching-predictions-2026/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 224 | f-543 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 225 | f-544 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-20T18:19:20+00:00 (2026-10-20 in UTC). |  |
| 226 | f-545 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-20T18:32:59+00:00 (2026-10-20 in UTC). |  |
| 227 | f-546 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-20); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-20); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 228 | f-547 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 229 | f-548 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 345 words in the HTML as served, before any script runs. |  |
| 230 | f-549 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-543) |  |
| 231 | f-550 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-547) |  |

### https://dev.to/kenwalger/five-world-series-pitching-predictions-locked-before-game-1-ad7

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 232 | f-565 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Five World Series Pitching Predictions, Locked Before Game 1". |  |
| 233 | f-566 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 234 | f-567 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-20T18:20:49Z. |  |
| 235 | f-568 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-20T18:45:12Z. |  |
| 236 | f-569 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fiziwdhaq9wvjsuc64hn3.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fiziwdhaq9wvjsuc64hn3.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fiziwdhaq9wvjsuc64hn3.png. |  |
| 237 | f-570 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 238 | f-571 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-20T18:20:49Z (2026-10-20 in UTC). |  |
| 239 | f-572 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-20T18:45:12Z (2026-10-20 in UTC). |  |
| 240 | f-573 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-20); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-20); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 241 | f-574 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 242 | f-575 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 243 | f-576 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 344 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/software-engineering/tuesday-isnt-a-valid-state-transition/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 244 | f-591 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 245 | f-592 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-20T12:57:00+00:00 (2026-10-20 in UTC). |  |
| 246 | f-593 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-26T15:48:45+00:00 (2026-10-26 in UTC). |  |
| 247 | f-594 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-20); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-26); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 248 | f-595 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 249 | f-596 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2011 words in the HTML as served, before any script runs. |  |
| 250 | f-597 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-591) |  |
| 251 | f-598 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-595) |  |

### https://dev.to/kenwalger/tuesday-isnt-a-valid-state-transition-16ln

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 252 | f-613 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Tuesday Isn't a Valid State Transition". |  |
| 253 | f-614 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 254 | f-615 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-20T13:46:00Z. |  |
| 255 | f-616 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-20T13:46:00Z. |  |
| 256 | f-617 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Flhlmlfevv0rnolpw8kf7.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Flhlmlfevv0rnolpw8kf7.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Flhlmlfevv0rnolpw8kf7.png. |  |
| 257 | f-618 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 258 | f-619 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-20T13:46:00Z (2026-10-20 in UTC). |  |
| 259 | f-620 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-20T13:46:00Z (2026-10-20 in UTC). |  |
| 260 | f-621 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-20); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-20); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 261 | f-622 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 262 | f-623 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 263 | f-624 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2016 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/ai-engineering/introducing-b-tap-token-attribution-provenance/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 264 | f-639 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 265 | f-640 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-15T11:42:00+00:00 (2026-10-15 in UTC). |  |
| 266 | f-641 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-26T15:45:56+00:00 (2026-10-26 in UTC). |  |
| 267 | f-642 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-15); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-26); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 268 | f-643 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 269 | f-644 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2056 words in the HTML as served, before any script runs. |  |
| 270 | f-645 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-639) |  |
| 271 | f-646 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-643) |  |

### https://dev.to/kenwalger/introducing-b-tap-because-your-ai-infrastructure-hasnt-attributed-its-fair-share-3od7

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 272 | f-661 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Introducing B-TAP: Because Your AI Infrastructure Hasn't Attributed Its Fair Share". |  |
| 273 | f-662 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 274 | f-663 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-15T13:39:00Z. |  |
| 275 | f-664 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-11T00:35:47Z. |  |
| 276 | f-665 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fs5ksz70dfgr8xe4z27zq.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fs5ksz70dfgr8xe4z27zq.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fs5ksz70dfgr8xe4z27zq.png. |  |
| 277 | f-666 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 278 | f-667 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-15T13:39:00Z (2026-10-15 in UTC). |  |
| 279 | f-668 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-11T00:35:47Z (2026-10-11 in UTC). |  |
| 280 | f-669 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-15); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-11); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 281 | f-670 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 282 | f-671 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 283 | f-672 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2067 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/ai/do-you-actually-need-an-llm/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 284 | f-687 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 285 | f-688 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-13T12:34:00+00:00 (2026-10-13 in UTC). |  |
| 286 | f-689 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-16T00:53:59+00:00 (2026-10-16 in UTC). |  |
| 287 | f-690 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-13); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-16); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 288 | f-691 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 289 | f-692 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 3570 words in the HTML as served, before any script runs. |  |
| 290 | f-693 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-687) |  |
| 291 | f-694 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-691) |  |

### https://dev.to/kenwalger/do-you-actually-need-an-llm-3n55

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 292 | f-709 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Do You Actually Need an LLM?". |  |
| 293 | f-710 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 294 | f-711 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-13T13:03:00Z. |  |
| 295 | f-712 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-16T00:49:36Z. |  |
| 296 | f-713 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fje8w043xjjh1zp7svgml.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fje8w043xjjh1zp7svgml.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fje8w043xjjh1zp7svgml.png. |  |
| 297 | f-714 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 298 | f-715 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-13T13:03:00Z (2026-10-13 in UTC). |  |
| 299 | f-716 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-16T00:49:36Z (2026-10-16 in UTC). |  |
| 300 | f-717 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-13); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-16); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 301 | f-718 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 302 | f-719 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 303 | f-720 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 3569 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/programming/data-types-across-programming-languages/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 304 | f-735 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 305 | f-736 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-06T12:04:00+00:00 (2026-10-06 in UTC). |  |
| 306 | f-737 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-05T03:19:10+00:00 (2026-10-05 in UTC). |  |
| 307 | f-738 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-06); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-05); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 308 | f-739 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 309 | f-740 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 3079 words in the HTML as served, before any script runs. |  |
| 310 | f-741 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-735) |  |
| 311 | f-742 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-739) |  |

### https://dev.to/kenwalger/data-types-across-programming-languages-what-you-actually-need-to-know-39eo

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 312 | f-757 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Data Types Across Programming Languages: What You Actually Need to Know". |  |
| 313 | f-758 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 314 | f-759 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-06T13:11:00Z. |  |
| 315 | f-760 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-06T13:11:00Z. |  |
| 316 | f-761 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fag9yrb7jo12sr23nu1pq.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fag9yrb7jo12sr23nu1pq.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fag9yrb7jo12sr23nu1pq.png. |  |
| 317 | f-762 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 318 | f-763 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-06T13:11:00Z (2026-10-06 in UTC). |  |
| 319 | f-764 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-06T13:11:00Z (2026-10-06 in UTC). |  |
| 320 | f-765 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-06); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-06); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 321 | f-766 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 322 | f-767 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 323 | f-768 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 3183 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 324 | f-783 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 325 | f-784 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-01T16:42:23+00:00 (2026-10-01 in UTC). |  |
| 326 | f-785 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-10-01T16:42:27+00:00 (2026-10-01 in UTC). |  |
| 327 | f-786 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-01); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-10-01); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 328 | f-787 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 329 | f-788 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 3026 words in the HTML as served, before any script runs. |  |
| 330 | f-789 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-783) |  |
| 331 | f-790 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-787) |  |

### https://dev.to/kenwalger/views-measure-views-4co7

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 332 | f-805 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Views Measure Views". |  |
| 333 | f-806 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 334 | f-807 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-01T19:32:00Z. |  |
| 335 | f-808 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-10-01T19:32:00Z. |  |
| 336 | f-809 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fik61iuczdvne65ywaopp.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fik61iuczdvne65ywaopp.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fik61iuczdvne65ywaopp.png. |  |
| 337 | f-810 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 338 | f-811 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-01T19:32:00Z (2026-10-01 in UTC). |  |
| 339 | f-812 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-10-01T19:32:00Z (2026-10-01 in UTC). |  |
| 340 | f-813 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-01); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-10-01); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 341 | f-814 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 342 | f-815 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 343 | f-816 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 3130 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/ai/ai-cost-attribution-observability/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 344 | f-831 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 345 | f-832 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-10-01T12:08:00+00:00 (2026-10-01 in UTC). |  |
| 346 | f-833 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-09-27T19:17:04+00:00 (2026-09-27 in UTC). |  |
| 347 | f-834 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-10-01); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-09-27); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 348 | f-835 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 349 | f-836 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 1698 words in the HTML as served, before any script runs. |  |
| 350 | f-837 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-831) |  |
| 351 | f-838 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-835) |  |

### https://dev.to/kenwalger/the-most-useful-line-on-your-ai-cost-report-is-the-one-you-cant-explain-195f

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 352 | f-853 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "The Most Useful Line on Your AI Cost Report Is the One You Can't Explain". |  |
| 353 | f-854 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 354 | f-855 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-10-01T13:16:00Z. |  |
| 355 | f-856 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-09-27T19:17:06Z. |  |
| 356 | f-857 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Foj2pqxprg7n6cem9se8r.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Foj2pqxprg7n6cem9se8r.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Foj2pqxprg7n6cem9se8r.png. |  |
| 357 | f-858 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 358 | f-859 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-10-01T13:16:00Z (2026-10-01 in UTC). |  |
| 359 | f-860 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-09-27T19:17:06Z (2026-09-27 in UTC). |  |
| 360 | f-861 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-10-01); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-09-27); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 361 | f-862 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 362 | f-863 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 363 | f-864 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 1721 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/software-engineering/metric-vs-system-state-observability/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 364 | f-879 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 365 | f-880 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-09-29T12:13:00+00:00 (2026-09-29 in UTC). |  |
| 366 | f-881 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-09-27T19:44:08+00:00 (2026-09-27 in UTC). |  |
| 367 | f-882 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-09-29); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-09-27); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 368 | f-883 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 369 | f-884 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 1641 words in the HTML as served, before any script runs. |  |
| 370 | f-885 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-879) |  |
| 371 | f-886 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-883) |  |

### https://dev.to/kenwalger/your-metric-is-not-your-state-2lfl

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 372 | f-901 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Your Metric Is Not Your State". |  |
| 373 | f-902 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 374 | f-903 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-09-29T16:13:00Z. |  |
| 375 | f-904 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-09-29T16:05:20Z. |  |
| 376 | f-905 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fxqwmk6lfaidem7a2vqb5.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fxqwmk6lfaidem7a2vqb5.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fxqwmk6lfaidem7a2vqb5.png. |  |
| 377 | f-906 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 378 | f-907 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-09-29T16:13:00Z (2026-09-29 in UTC). |  |
| 379 | f-908 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-09-29T16:05:20Z (2026-09-29 in UTC). |  |
| 380 | f-909 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-09-29); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-09-29); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 381 | f-910 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 382 | f-911 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 383 | f-912 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 1640 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/software-architecture/code-review-authority-boundary-capability-security/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 384 | f-927 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 385 | f-928 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-09-29T14:27:49+00:00 (2026-09-29 in UTC). |  |
| 386 | f-929 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-09-29T14:27:52+00:00 (2026-09-29 in UTC). |  |
| 387 | f-930 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-09-29); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-09-29); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 388 | f-931 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 389 | f-932 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 2661 words in the HTML as served, before any script runs. |  |
| 390 | f-933 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-927) |  |
| 391 | f-934 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-931) |  |

### https://dev.to/kenwalger/code-review-is-not-an-authority-boundary-3dfc

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 392 | f-949 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Code Review Is Not an Authority Boundary". |  |
| 393 | f-950 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 394 | f-951 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-09-29T14:28:19Z. |  |
| 395 | f-952 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-09-29T14:28:19Z. |  |
| 396 | f-953 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fhvg9m7hs33gyx9zqzuug.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fhvg9m7hs33gyx9zqzuug.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fhvg9m7hs33gyx9zqzuug.png. |  |
| 397 | f-954 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 398 | f-955 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-09-29T14:28:19Z (2026-09-29 in UTC). |  |
| 399 | f-956 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-09-29T14:28:19Z (2026-09-29 in UTC). |  |
| 400 | f-957 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-09-29); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-09-29); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 401 | f-958 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 402 | f-959 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 403 | f-960 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 2660 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/developer-relations/dev-to-api-author-analytics-python/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 404 | f-975 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 405 | f-976 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-09-24T12:11:00+00:00 (2026-09-24 in UTC). |  |
| 406 | f-977 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-09-17T17:22:50+00:00 (2026-09-17 in UTC). |  |
| 407 | f-978 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-09-24); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-09-17); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 408 | f-979 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 409 | f-980 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 1556 words in the HTML as served, before any script runs. |  |
| 410 | f-981 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-975) |  |
| 411 | f-982 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-979) |  |

### https://dev.to/kenwalger/i-pulled-nine-years-of-my-own-devto-data-the-numbers-were-not-what-i-expected-37ac

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 412 | f-997 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "I Pulled Nine Years of My Own Dev.to Data. The Numbers Were Not What I Expected.". |  |
| 413 | f-998 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 414 | f-999 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-09-24T13:38:00Z. |  |
| 415 | f-1000 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-09-24T13:38:00Z. |  |
| 416 | f-1001 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F7fbmudzx3podwa2jiz2l.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F7fbmudzx3podwa2jiz2l.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2F7fbmudzx3podwa2jiz2l.png. |  |
| 417 | f-1002 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 418 | f-1003 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-09-24T13:38:00Z (2026-09-24 in UTC). |  |
| 419 | f-1004 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-09-24T13:38:00Z (2026-09-24 in UTC). |  |
| 420 | f-1005 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-09-24); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-09-24); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 421 | f-1006 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 422 | f-1007 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 423 | f-1008 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 1663 words in the HTML as served, before any script runs. |  |

### https://www.kenwalger.com/blog/ai-engineering/architecture/memory-is-a-system-not-a-prompt/

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 424 | f-1023 | `peri.jsonld.article` | (none) | OBSERVED | no | AUTHOR | The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item. |  |
| 425 | f-1024 | `peri.dates` | article:published_time | OBSERVED | no | AUTHOR | article:published_time is 2026-09-22T12:18:00+00:00 (2026-09-22 in UTC). |  |
| 426 | f-1025 | `peri.dates` | article:modified_time | OBSERVED | no | AUTHOR | article:modified_time is 2026-09-05T22:16:10+00:00 (2026-09-05 in UTC). |  |
| 427 | f-1026 | `peri.dates` | agreement | OBSERVED | no | AUTHOR | One source states a published date: article:published_time (2026-09-22); there is nothing to compare it with. One source states a modified date: article:modified_time (2026-09-05); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 428 | f-1027 | `peri.author` | agreement | OBSERVED | no | AUTHOR | The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read. |  |
| 429 | f-1028 | `peri.content.served` | (none) | OBSERVED | no | AUTHOR | The article body found by the wordpress.entry extractor has 947 words in the HTML as served, before any script runs. |  |
| 430 | f-1029 | `peri.jsonld.article` | peri.jsonld.article.add-article | RECOMMENDATION | no | AUTHOR | Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image. (rests on f-1023) |  |
| 431 | f-1030 | `peri.author` | peri.author.add-author | RECOMMENDATION | no | AUTHOR | Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item. (rests on f-1027) |  |

### https://dev.to/kenwalger/memory-is-a-system-not-a-prompt-putting-the-stack-to-work-3mba

| # | Finding | Check | Target | Status | Defect | Actor | Value or summary | Correct? |
|---|---|---|---|---|---|---|---|---|
| 432 | f-1045 | `peri.jsonld.article` | headline | OBSERVED | no | UNKNOWN | headline is present in the Article item in JSON-LD block 1: "Memory Is a System, Not a Prompt: Putting the Stack to Work". |  |
| 433 | f-1046 | `peri.jsonld.article` | author | OBSERVED | no | UNKNOWN | author is present in the Article item in JSON-LD block 1, naming Ken W Alger. |  |
| 434 | f-1047 | `peri.jsonld.article` | datePublished | OBSERVED | no | UNKNOWN | datePublished is present in the Article item in JSON-LD block 1: 2026-09-22T13:54:00Z. |  |
| 435 | f-1048 | `peri.jsonld.article` | dateModified | OBSERVED | no | UNKNOWN | dateModified is present in the Article item in JSON-LD block 1: 2026-09-22T13:53:17Z. |  |
| 436 | f-1049 | `peri.jsonld.article` | image | OBSERVED | no | UNKNOWN | image is present in the Article item in JSON-LD block 1: https://media2.dev.to/dynamic/image/width=1080,height=1080,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fo3746nnty5y8wffokukv.png, https://media2.dev.to/dynamic/image/width=1280,height=720,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fo3746nnty5y8wffokukv.png, https://media2.dev.to/dynamic/image/width=1600,height=900,fit=cover,gravity=auto,format=auto/https%3A%2F%2Fdev-to-uploads.s3.us-east-2.amazonaws.com%2Fuploads%2Farticles%2Fo3746nnty5y8wffokukv.png. |  |
| 437 | f-1050 | `peri.jsonld.article` | publisher | OBSERVED | no | UNKNOWN | publisher is present in the Article item in JSON-LD block 1, naming DEV Community. |  |
| 438 | f-1051 | `peri.dates` | json-ld datePublished | OBSERVED | no | UNKNOWN | JSON-LD datePublished is 2026-09-22T13:54:00Z (2026-09-22 in UTC). |  |
| 439 | f-1052 | `peri.dates` | json-ld dateModified | OBSERVED | no | UNKNOWN | JSON-LD dateModified is 2026-09-22T13:53:17Z (2026-09-22 in UTC). |  |
| 440 | f-1053 | `peri.dates` | agreement | OBSERVED | no | UNKNOWN | One source states a published date: JSON-LD datePublished (2026-09-22); there is nothing to compare it with. One source states a modified date: JSON-LD dateModified (2026-09-22); there is nothing to compare it with. Dates are compared as days in UTC; a value with no time zone is taken as written. |  |
| 441 | f-1054 | `peri.author` | json-ld author | OBSERVED | no | UNKNOWN | JSON-LD author names Ken W Alger. |  |
| 442 | f-1055 | `peri.author` | agreement | OBSERVED | no | UNKNOWN | One source names the author: JSON-LD author, Ken W Alger; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read. |  |
| 443 | f-1056 | `peri.content.served` | (none) | OBSERVED | no | PLATFORM | The article body found by the dev.article extractor has 995 words in the HTML as served, before any script runs. |  |

## After the review sheet (2026-12-01, Session 9b)

Recorded after the rows above, which are unchanged. On 2026-12-01, after run `20261201T184701Z-750291` and before any row was marked, the Owner changed kenwalger.com. C-6 is therefore recorded as not evaluated (DESIGN.md section 8): the rows about structured data and authors on the 22 originals can no longer be checked against what the pages contained when the run read them. This sheet stays a record of what the run reported.

### The three changes

1. **Structured data and an author tag.** A Code Snippets PHP snippet writes a `BlogPosting` JSON-LD block (`headline`, `datePublished`, `dateModified`, `author`, `publisher`, and the featured image) and `<meta name="author">` on every single post. Its first version moved `dateModified` up to `datePublished` when it was earlier, which made it disagree with the page's `article:modified_time`; that move was removed, so `dateModified` is WordPress's own modified date.
2. **The WordPress display name** changed from "admin" to "Ken W. Alger". The author archive link still uses the username: `/blog/author/admin/`.
3. **robots.txt** gained two `Sitemap:` lines: https://www.kenwalger.com/sitemap.xml and https://www.kenwalger.com/blog/wp-sitemap.xml.

A single-page audit made after changes 1 and 2, and before the date fix and change 3 (run `20261201T201317Z-2cfa0b`), showed no recommendations, the author sources agreeing, and the modified dates disagreeing; the date fix addressed the last.

### How they bear on later runs

- Each original's head changed (a JSON-LD block and an author `meta` tag), so the first `cernis diff` across this date shows an `AUTHOR_METADATA` or `AUTHOR_FRAME` change on each of the 22 originals, and finding changes for `peri.jsonld.article`, `peri.dates`, and `peri.author`: the two recommendations per original go, and JSON-LD facts come. These are real edits by the author, not instability.
- C-2d has not started, so its window (which allows publishing but no edits) is not affected, provided its five runs all come after these changes.
- **The sitemap a run reads changed (found in the run below, not expected).** Cernis reads a page's sitemaps from robots.txt's `Sitemap:` lines first, and tries `sitemap.xml` under the site's prefix only when none of them is a sitemap (`src/cernis/sitemaps.py`). Run `20261201T184701Z-750291`, before change 3, found no `Sitemap:` line and read https://www.kenwalger.com/blog/sitemap.xml, whose child `/blog/sitemap-1.xml` lists the originals. Now https://www.kenwalger.com/blog/wp-sitemap.xml answers 404, and https://www.kenwalger.com/sitemap.xml is a sitemap (109 `http://` URLs, `Last-Modified` 2017-05-21) that lists none of the current posts. So `epi.sitemap.listed` now reports the originals as not listed, and by the same rule a run with the `/blog/` prefix map would stop at the root sitemap too. The check is unchanged; this is what the site's robots.txt now says.

### The audit after the changes

Run **`20261201T214551Z-5ad10f`**, 2026-12-01 21:45:51 to 21:46:03 UTC, ledger tip 16082:

```text
cernis audit https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/ --site-type wordpress --cache-dir .cernis/cache-9b-2026-12-01 --format json --output reports/2026-12-01-9b-single.json
```

14 receipts; 55 findings: 51 `OBSERVED` (no defect), 0 recommendations, 4 `NOT_DETERMINABLE` (share links whose sites' robots.txt disallow Cernis, as before).

- **Recommendations:** 0.
- **Structured data:** one `BlogPosting` item with all six properties: `headline` "Do You Need an AI Review Panel?", `author` Ken W. Alger, `datePublished` 2026-11-17T13:08:00+00:00, `dateModified` 2026-11-11T20:38:51+00:00, the featured image, and `publisher` "Blog of Ken W. Alger".
- **Authors agree:** the author meta tag and JSON-LD author both name Ken W. Alger. No `rel="author"` link was found (the archive link carries no such `rel`).
- **Published dates agree:** JSON-LD `datePublished` and `article:published_time`, both 2026-11-17. **Modified dates agree:** JSON-LD `dateModified` and `article:modified_time`, both 2026-11-11. The modified date is six days before the published date; the post was scheduled (DESIGN.md section 4, `peri.dates`).
- **Sitemap:** `epi.sitemap.listed` read the two `Sitemap:` lines; https://www.kenwalger.com/sitemap.xml does not list the page (nor any page under `/blog/ai-engineering/`), and https://www.kenwalger.com/blog/wp-sitemap.xml answered 404. The page is in no sitemap Cernis read.
- **llms.txt:** with `--site-type wordpress` and no map, the site is the whole origin, so only https://www.kenwalger.com/llms.txt was read: 404, actor `AUTHOR`.
