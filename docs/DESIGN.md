# Cernis: Design Note and Plan of Attack

**Status:** Draft 2.25 (2026-12-08). Draft 2.25 records Session 15: the summary a terminal gets in place of the Markdown report, `--full` and `--summary`, and its terminal safety (section 7); no check, extractor, or platform changed. Draft 2.24 records Session 14b: `epi.links.resolve` version 5, one finding per link target with every occurrence in its evidence (section 4), exit code 70 with `--debug` for internal errors (section 7), and the DEV listing under a warm cache: a `304` is the cached listing, and `pairs` says why it has nothing to audit (section 7), and cached answers: on a `304` every check reads the status and headers of the response it validated, kept in the cache, so a cached run's findings are the first run's (`epi.canonical.resolves` 4, `epi.llms_txt` 3, `peri.robots.directives` 4, normalization `+n5`; section 7). Draft 2.23 records Session 14: entry schema 2 (the run record keeps the command and each source's receipts and notes; section 5), `cernis report --run`, re-rendering a stored run from the store alone, and `cernis runs --limit` (section 7), the report fixes (action items paired with their basis, per-target tables, the ledger line's entry and hash, the article sentence, pairs headed by the original, `--expanded`; section 7), and two questions recorded for later (section 13). Draft 2.22 records Session 13: the HTML report, "What you can act on" in the reports for people, and `--fail-on` with exit code 4 (section 7, "Reports and exit codes"); no check, extractor, or platform changed. Draft 2.21 records Session 11: platform plugins (`cernis.platforms`, `docs/PLATFORMS.md`) and the built-in platforms with their sources, the new selection order ending in `owned`, assumed, and its reason, the `hosted` site type (the article body's findings `AUTHOR`, the Owner's decision), itch.io and a host match carried through a redirect (platforms version 2), and the generic extractor's body rule for unfamiliar sites, with every check but `epi.pair.canonical` at a new version (section 3, "Site types and platforms"); classifier `4+h2+p2` (section 5). Draft 2.20 records Session 10: claims C-7 and C-1b fixed before any fetch, C-1b amended before its audit, and their results (C-7 holds; C-1b holds under the amendment, and would be falsified as a stranger runs Cernis), and the plain statement that `epi.sitemap.listed` reads every robots.txt `Sitemap:` line (section 4; the behavior is unchanged). Draft 2.19 records Session 9b: claim C-6 not evaluated, since the Owner changed the audited pages before reviewing the sheet (section 8), and why a WordPress post's modified date can fall before its published date (section 4, `peri.dates`). Draft 2.18 records Session 9: the five GEO/AEO checks (`peri.jsonld.article`, `peri.dates`, `peri.author`, `peri.content.served`, and the site-level `epi.llms_txt`) with their sources and the dates they were read (section 4), and claim C-6, fixed before they ran on a real page (section 8). Draft 2.17 records Session 8b: what moves the WordPress frame between days, the sidebar's Calendar widget, a real visible change for which no normalization rule is added (section 3), and claim C-2d fixed before any run, with falsifiers (a) and (b), then amended before any run to allow publishing during the window (section 8). Draft 2.16 (2026-11-30) records Session 8: claim C-2c falsified (section 8), normalization version 4, which records DEV's render timestamps without hashing them (section 3), the same-article rule and `epi.pair.canonical` version 2 (sections 3 and 4), the November 17 false negative as a fact under C-3's notes, and claim C-2d proposed (section 8). Draft 2.15 records Session 7: every hidden value stays dropped from the frame (section 3, decision 1), recommendations on `UNKNOWN` defects worded on a condition (section 3), `--output` on `cernis runs`, `history`, and `diff`, and `cernis evaluate c4` (section 7), claim C-2c fixed on 2026-11-17 before its first run, and C-4's evaluation rules and result (section 8). Draft 2.14 records Session 6e: frame normalization version 3 (hidden input values left out; section 3), the `AUTHOR_FRAME` class and classifier version `3+h1` (section 5), DEV findings' actors read from the head field control file (section 3), and claim C-2b fixed and run, with C-2c proposed (section 8). Draft 2.13 records Session 6d, the Session 6c audit: a cause must be shown (the cited receipt compared, a resource fetched in only one run or several shown changes `UNKNOWN`, the Cernis version a `CHECKER` cause), `--from` before `--to`, and classifier version `2+h1` (section 5). Draft 2.12 records Session 6c: snapshots keep their head fields (normalization version 2), the head field control file, change classification and its causes (section 5), `cernis diff`, and claim C-2's fixed sample (section 8). Draft 2.11 records Session 6b: C-5 falsified and the gaps fixed in the SDK (sovereign-sdk-ledger 2.0.0), claim C-5b stated with its falsifiers, and the receipt ledger (section 5): what each run appends, the field mapping, idempotency keys, the tip anchor, and what a failed write does. Draft 2.10 records Session 6a: a time budget for a whole fetch (finding D33), and the finding that sovereign-sdk-ledger 1.3.0 has no public way to read entries back, which stopped the store (section 8, C-5, pending the Owner's decision). Draft 2.9 records Session 5e: the fixes from the tier comparison (`docs/experiments/2026-11-tier-comparison.md`): more refused address ranges and IPv6 translation forms, a bounded DNS lookup, robots.txt read to 500 KiB, and fragments never requested. Draft 2.8 records Session 5d: the results of claims C-1 and C-3 from the first full audit, C-1b proposed, principles 9 and 10, and Phases 2 to 4 marked done. Draft 2.7 recorded Session 5c: the claim numbers fixed in section 8, `wordpress.entry` version 2 (share widgets left out of the article body), a whole-origin `[[site]]` prefix as one sitemap section, site-level findings (`epi.og.image.shared`) and the report's Site section, and the run summary (counts of `AUTHOR` defects per article, for C-1). Draft 2.6 recorded Session 5b: `peri.robots.directives`, `epi.robots.access` with a versioned AI crawler list, `epi.sitemap.listed`, `epi.links.resolve` with its limits, the `LIMIT_REACHED` reason code (ADR-001 amendment 2), the sitemap and DEV user URL sources, `copies` in the pair map, and `cernis pairs --from-dev-user`. Draft 2.5 recorded Session 5a: the `owned` site type, the pair commands and the pair check, canonical and og:image resolution, one fetch per distinct URL per run, and the Open Graph citation for `peri.og.url_matches_canonical`. Draft 2.4 added dot-segment removal to URL equivalence, and declared site types for extractor selection (Session 4a). Draft 2.3 added the `ADDRESS_REFUSED` error kind and reason code from Session 3b, and corrects the stack list. Draft 2.2 recorded the Session 3 decisions: receipts on failure (ADR-004), one receipt per attempt, truncated bodies (ADR-003), a Cernis-owned RFC 9309 matcher, 429 on robots.txt, and refusing non-public addresses. Draft 2.1 added key normalization (Unicode NFC, URL targets). Draft 2 answered the seven issues raised in Session 1: what NOT_DETERMINABLE must record, `based_on` in reports, a Snapshot for history, stable finding keys, rate limiting and fetch errors, a URL comparison rule, and where fixtures belong.
**Owner:** Ken W. Alger
**Repository:** `kenwalger/cernis` (to be created)
**Package:** `cernis` on PyPI (to be reserved with v0.0.1)

*Primum cerne, deinde suade.* First discern, then advise.

---

## 1. What Cernis is

Cernis is a content discoverability auditor for published articles. Given the URL of a published article, it fetches the page and the things around it, evaluates them with deterministic checks, and produces findings backed by evidence.

It answers questions like:

- Does this DEV cross-post point its canonical URL at my WordPress original?
- Does each page carry the metadata that search engines, social cards, and feed readers read?
- Which crawlers does each site's robots.txt allow to read this page?
- Do the links in the article still resolve?
- What changed since the last audit, and who changed it?

Cernis is a separate project from Afterword, with its own repository and package. Afterword will become its first consumer, but Cernis takes URLs, not Afterword article IDs, so it works on any public article.

### The name

From Latin *cernere*: to separate, distinguish, discern, decide. It is the root of "discern" and shares an ancestor with "criterion" and "certain." *Cernis* is a real Latin form, "you discern," which suits a tool that lays out evidence and leaves the judgment to the author.

**Pronunciation:** KER-nis, the classical Latin, with a hard C. The README says so in its first lines. (Ecclesiastical Latin would give CHER-nis; English speakers will guess SER-nis. Both are forgivable, neither is the name.)

Using the Latin pronunciation makes room for Latin elsewhere in the brand: the motto above, the status vocabulary in section 3, and section epigraphs in the docs.

---

## 2. Principles

1. **Distinguish what was observed from what is recommended from what is unknown.** This is the defining characteristic of the tool. Section 3 makes it formal.
2. **No scores.** No "discoverability score," no grades, no percentages that pretend to summarize a page. A list of findings with evidence is the output. The run summary (Session 5c) gives plain counts only: each article's number of `AUTHOR` defects, and how many of the run's articles have at least one ("3 of 25"), the measure claim C-1 is judged on. Defects are never weighted, and no count is turned into a percentage or a rating.
3. **No predicted outcomes.** A recommendation may say what to change and why. It may never say what will happen as a result ("this will improve rankings," "this will increase AI citations").
4. **A defect is a violation of a published standard or of the author's own stated intent, never of a style convention.** Two canonical tags on one page is a defect (the HTML standard expects one). A DEV copy whose canonical does not point at the original the author declared is a defect (it contradicts the author's intent). A 74-character title is not a defect; it is a fact, and Cernis reports it as one.
5. **Absence is evidence.** "We looked for X in these places and found no X" is a finding in its own right. Every check records what it searched, not only what it found. This comes directly from the Discoverability Stack's "absence as a provenance category."
6. **Findings are receipts.** Every finding records the URL fetched, the time, the response hash, the evidence, and the check version, so anyone can see exactly what Cernis saw.
7. **Deterministic first.** The MVP has no model in the loop. Any judgment-based check, later, is a new experiment with stated claims and falsifiers, in the Afterword style.
8. **Polite by default.** Audit only what principle 9 allows, identify yourself, respect robots.txt, pace requests, cache.
9. **Audit content you are authorized to audit.** That means your own content, or a client's with their permission. Auditing someone else's public pages is limited to a small, polite sample (robots.txt respected, normal pacing, no limits raised), for example to test a claim such as C-1b in section 8.
10. **Facts are not defects after the fact.** A claim's result never reclassifies findings to rescue the claim. A fact stays a fact and a defect stays a defect, whatever a run's result turns out to be; a change to what counts as a defect is a new check version, made for its own reasons and recorded before the run it applies to.

---

## 3. The finding model

Every finding has two independent fields: **status** (how sure we are) and **actor** (whose job it is).

### Status

| Status | Meaning | Rules |
| --- | --- | --- |
| `OBSERVED` | A condition verified directly from fetched content | Must carry evidence: where Cernis looked and what it found, or exactly what it searched for and did not find. Has a `defect` flag, true only under principle 4. |
| `RECOMMENDATION` | A suggested change | Must reference at least one `OBSERVED` finding by ID. Phrased as an action. Must not predict an outcome. |
| `NOT_DETERMINABLE` | A question Cernis was asked, or would naturally be asked, but cannot answer from what it can see | Must state the question and a reason code. When Cernis attempted something (a fetch, a search of the page), it must carry evidence of the attempt. When no attempt was possible (`REQUIRES_EXTERNAL_DATA`, `PLATFORM_OPAQUE`), it must instead state, in `would_require`, what data would answer the question. |

Fields that belong to another status are rejected: a `rationale` on an `OBSERVED` finding is an error, not an extra.

In reports, the third status is shown as **Not determinable (*non liquet*)**. *Non liquet*, "it is not clear," was the verdict a Roman judge could give when a case could not be decided on the evidence. It is the most honest sentence a tool can say, and Cernis will say it often.

Reason codes for `NOT_DETERMINABLE`:

| Code | Example |
| --- | --- |
| `REQUIRES_EXTERNAL_DATA` | "Is this page cited by AI assistants?" cannot be answered from the page. |
| `PLATFORM_OPAQUE` | How DEV ranks posts in its own feed. |
| `FETCH_FAILED` | Timeout, connection error, TLS error, too many redirects, 5xx. The receipt's `error_kind` says which. |
| `ACCESS_DENIED` | 401 or 403. A 403 is not a broken link; it is an unanswered question. |
| `RATE_LIMITED` | 429, after retrying with backoff (honoring `Retry-After`) and still being refused. Temporary by nature, so a later run may answer it. |
| `DISALLOWED_BY_ROBOTS` | Cernis's own user agent is disallowed, so it did not look. |
| `ADDRESS_REFUSED` | The URL's host resolves to a non-public address (an internal network, loopback, or a cloud metadata service), so Cernis refused to contact it. A link to an internal address is a question Cernis declines to answer, not a broken link. |
| `REQUIRES_RENDERING` | The content only exists after JavaScript runs. The MVP has no headless browser. |
| `AMBIGUOUS` | The evidence supports more than one reading (for example, two different canonical URLs). |
| `LIMIT_REACHED` | Cernis did not fetch what would answer the question because a configured politeness limit stopped it (links per page, links per external host, sitemap documents). The finding says how many were left and which limit applied (ADR-001 amendment 2). |

### Actor

| Actor | Meaning | Examples |
| --- | --- | --- |
| `AUTHOR` | The author can change it | DEV front matter (canonical URL, description, title as `og:title`); anything on WordPress or on an `owned` site, declared, detected, or assumed |
| `PLATFORM` | Only the platform can change it | dev.to's robots.txt, DEV's page template (`og:url`, `og:type`, `lang`) |
| `UNKNOWN` | Cannot tell who controls it | A tag that could come from a theme or a plugin; on DEV, a field that mixes the author's text with DEV's, such as `<title>`; on a `hosted` platform, everything but the article body (Session 11) |

**For a finding about a head field, the actor is that field's control in `src/cernis/data/head_fields.toml`** (section 5), the one source for who controls a head field (Session 6e). Each check reports on one field: the canonical checks on `canonical`, `peri.og.core` on each `og:` property, `peri.og.url_matches_canonical` on `og:url` (measured against the canonical), `peri.lang` on `lang`, `peri.jsonld.parses` on `json-ld`, `peri.title` on `title`, `peri.robots.directives` on the robots meta and any crawler-named one it reports, and the `og:image` resource checks on `og:image`. A finding about fields with different controls is `UNKNOWN`. Where the checks' own DEV table disagreed with the control file, the control file won, since each of its entries names a source; the checks whose actor changed are at new versions (`peri.og.core` 3, `peri.title`, `peri.jsonld.parses`, `peri.robots.directives`, `epi.og.image.resolves`, and `epi.og.image.shared` 2). An `UNKNOWN` defect is actionable, as before, so it gets a recommendation.

**A recommendation on an `UNKNOWN` defect is worded on a condition (Session 7).** Cernis cannot tell who controls what such a defect names, so its text never assumes the author does. Each template an `UNKNOWN` defect can reach has a conditional wording (`cernis.checks.recommendations`, `variant_of`): "If you control the page's canonical link, change ...; if a theme, plugin, or platform writes it, the change is theirs to make." On DEV the condition names what the evidence cannot settle: "If this image is the post's cover image, replace cover_image in its DEV front matter ...; if DEV generated it, only DEV can change it." The recommendation keeps the base template's id in its target, so its key is the same whatever the wording. An `AUTHOR` defect keeps the direct instruction. A test renders every template reachable with `UNKNOWN` and fails on an imperative opening (from a fixed list: add, change, correct, delete, edit, fix, give, make, remove, replace, set, update, use) with no "if" before it in the sentence. The checks whose `UNKNOWN` recommendations a run can reach are at new versions: `peri.canonical.single` 2, `peri.canonical.absolute` 2, `peri.og.core` 4, `peri.og.url_matches_canonical` 3, `peri.lang` 3, `peri.jsonld.parses` 3, `epi.canonical.resolves` 2, `epi.og.image.resolves` 3, `epi.sitemap.listed` 2, and `epi.links.resolve` 2. No run reaches `epi.links.resolve` with `UNKNOWN` today (only an article extractor finds links, and a page with one is DEV or WordPress, where links are `AUTHOR`), but what it can produce changed, so it moved too (the Session 7 audit). On DEV the cover-image wording is used only for `og:image`; any other `og:` property with an `UNKNOWN` defect takes the wording for any site. A wording also has to say whose change it is otherwise ("the change is theirs to make", "only DEV can"), and the test checks each clause (split at a sentence end, `;`, or `:`) on its own.

The same check can produce different actors on different sites: robots.txt is `PLATFORM` on dev.to and `AUTHOR` on kenwalger.com. A page declared `owned` (below) is the author's throughout: every finding about it, including a fetch that failed, has actor `AUTHOR`.

### The no-promise rule, enforced

A test in the test suite scans every recommendation template for outcome language ("will improve," "will increase," "boost," "rank higher," "more traffic," "more citations," and so on) and fails if it finds any. Principle 3 is a build failure, not a style guideline.

### Finding fields (sketch)

```text
Finding
  id                 unique within a run
  key                stable across runs: hash of (check_id, normalized subject_url, target)
  check_id           e.g. "peri.canonical.present"
  check_version      e.g. "1"
  target             what specifically was checked, when a check covers several things
                     (e.g. "og:image", or a link URL); empty otherwise
  status             OBSERVED | RECOMMENDATION | NOT_DETERMINABLE
  defect             bool (OBSERVED only)
  actor              AUTHOR | PLATFORM | UNKNOWN
  subject_url        the article URL the finding is about
  evidence           list of Evidence (receipt id, location, and either the value found
                     or what was searched for and not found; an empty string is a value)
  summary            one sentence, plain English
  rationale          RECOMMENDATION only: why, citing the standard or the stated intent
  based_on           RECOMMENDATION only: OBSERVED finding ids, checked at run assembly
  reason_code        NOT_DETERMINABLE only
  question           NOT_DETERMINABLE only: what could not be answered
  would_require      NOT_DETERMINABLE only, when no attempt was possible: the data
                     that would answer the question
```

Before hashing, every string in the key is normalized to Unicode NFC. A `target` that is a URL (a link, an image) goes through the same URL normalization as `subject_url`; any other `target` is an identifier Cernis itself supplies (a property name such as `og:image`, a crawler name), drawn from a fixed vocabulary, so it needs no normalization. Key computation must be final before Phase 5 stores any runs, because changing it changes every key.

The `key` leaves out `check_version` on purpose. When a check's version changes, the same key appearing with a different version is how history recognizes a `CHECKER` change instead of a new problem.

### Receipt fields (sketch)

A receipt records the raw facts of one fetch attempt, and nothing parsed. Every attempt gets its own receipt, retries included, so a run of 429 responses and their `Retry-After` values stays on record as evidence.

```text
Receipt
  id
  requested_url
  final_url          the last URL reached; on failure, the URL that failed (ADR-004)
  redirect_chain
  status_code        the status received, kept even if the body then failed (ADR-004);
                     None only if no response arrived
  error_kind         NONE | TIMEOUT | CONNECTION | TLS | TOO_MANY_REDIRECTS |
                     ADDRESS_REFUSED (the host resolved to a non-public address and
                     was never contacted; ADR-005)
  fetched_at         UTC, taken when the request is actually sent (after any pacing wait)
  body_sha256        of the decoded response body (None if no complete body)
  body_truncated_at  the size limit, if reading stopped there (ADR-003); otherwise None
  headers            a fixed subset (content-type, etag, last-modified, retry-after,
                     x-robots-tag), stored as a sorted tuple of (name, value) pairs
  cernis_version
  user_agent
```

Cernis decodes gzip and deflate itself, with the same size limit applied to the decoded body, so a small compressed response cannot expand without bound.

### Snapshot fields (sketch)

A snapshot is what the parser derived from one receipt. History compares snapshots, not raw bodies, because a raw body changes whenever a platform rotates an asset hash or a CSRF token.

```text
Snapshot
  receipt_id
  extractor_id       e.g. "dev.article" or "wordpress.entry"
  extractor_version
  content_sha256     normalized text of the article body only (None if not found)
  head_sha256        the hash of head_fields, so the two can never disagree
  head_fields        normalized metadata from <head>, as sorted (name, value) pairs:
                     lang, title, canonical, meta:<attribute>:<key> (meta:name:description,
                     meta:property:og:title), meta:charset, and json-ld (each block's
                     hash); absent from snapshots stored before Session 6c
  unhashed_head_fields  head fields recorded but left out of head_sha256, as
                     sorted (name, value) pairs: DEV's render timestamps
                     (normalization version 4, Session 8); empty otherwise
  frame_sha256       the rest of the page, normalized (navigation, footer, template)
```

**What the frame leaves out (normalization version 3, Session 6e).** Every hidden `input` keeps its element and its `name` in the frame, but not its `value`; and every HTML comment is left out, conditional comments included, wherever it is. Hidden input values are per-request tokens on most sites (nonces, CSRF tokens, anti-spam fields), and comments are never rendered, so neither describes the page's design. Claim C-2 is what exposed the need: two captures of one original, 17 seconds apart, differed only in a hidden anti-spam field's value and in a comment ending in a timestamp. The rule is general and names no site, plugin, or cache. The trade-off is deliberate (the Session 6e audit): a hidden value that is not a token, such as a comment form's post id or a redirect target, can change without moving the frame; adding, removing, or renaming a hidden input still moves it. Comments were already left out before version 3; version 3 added the hidden values, which version 2 had replaced only for names containing `csrf`, `token`, or `nonce`. The article body (`content_sha256`) and the head (`head_sha256`) are unchanged: what is inside the body is the body's business. Every extractor's version records the normalization (`+n3`), so a diff across the change is `CHECKER`.

**Decision (2026-11-17, Session 7): every hidden value stays dropped.** Narrowing the rule by input name would mean guessing, site by site, which names are tokens, and guessing by name is what version 2 did and how it missed WordPress's `ak_js`. A hidden value that matters, such as a post id, rarely changes without the URL, the article text, or the head changing too, and each of those is tracked. This is revisited only if a real case shows a hidden value changing alone when it mattered. It closes the item Session 6e deferred (the 6e audit's findings G1 and C2).

**DEV's render timestamps (normalization version 4, Session 8).** On a page read with the `dev.article` extractor, two head fields, `meta:name:head-cached-at` and `meta:name:last-updated`, are recorded in the snapshot's `unhashed_head_fields` and left out of `head_fields` and `head_sha256`. In the frame, an attribute value that is exactly one of their values becomes `~`: DEV repeats `last-updated` as the `data-updated-at` attribute of the comments section, so the same field would otherwise move the frame.

- **Why.** These fields state when DEV rendered the page, not what the page says or how it is built. They change on every cache refresh, with nothing about the page changing. Claim C-2c is what exposed them: every DEV pair in its four diffs changed them (section 8).
- **The scope.** The rule names only these two fields, and only on DEV (`DEV_RENDER_TIMESTAMPS` in `cernis.parse.extractors`). The same `meta` tags on any other page are ordinary head fields, and every other DEV head field, `comment-textarea-script` included, still moves `head_sha256`. In the frame, only these two fields' own values are replaced, never a value that merely looks like a timestamp.
- **Kept, not dropped.** Keeping the values on the snapshot costs one optional field on `Snapshot` (validated like `head_fields`, and never naming a field that is also hashed) and one in the JSON report and the ledger entry, where adding a field needs no format version. A diff does not report them, since they are not hashed.
- **Versions.** The normalization version is 4, and `dev.article` is at version 2, so a DEV snapshot's `extractor_version` is `2+n4` (`wordpress.entry` is `2+n4`, `generic` `1+n4`). A diff across the change is `CHECKER`.
- **What still moves the DEV frame** (Session 8, from the five C-2c runs' cached DEV bodies, which Cernis keeps in the git-ignored cache; nothing from them is copied into the repository). Besides `data-updated-at`, every pair of renders differed in the random ids DEV gives inline SVG icons (`aria-labelledby` and the matching `<title id>`, new on every render), and in `<body>`'s deploy markers (`data-deployed-at`, `data-latest-commit-id`, `data-style-fingerprint`; DEV deployed between every two runs). Some pairs also differed in DEV's sidebars: "more from" lists, tags, and another reader's profile text. None of these is normalized: this session's rule names only the two fields above. So two renders of an unchanged DEV page still differ in `frame_sha256` (`PLATFORM_RENDERING`), and C-2d (section 8) must say what that means for its falsifiers.

**What moves the WordPress frame between days (Session 8b, 2026-12-01).** The Owner captured one original, https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/, twice, with no post published between: at 07:32 on 2026-11-30 and at 06:43 on 2026-12-01, Pacific time (LiteSpeed's footer comment in each capture and the files' own times agree). That is 23 hours and 11 minutes apart, not the 24 or more intended; the comparison does not depend on it, since the difference found follows the date. The captures are the Owner's, git-ignored, and were used only for this comparison; nothing from them is in `tests/`. Under normalization version 4 with `wordpress.entry`, `content_sha256` and `head_sha256` were equal; `frame_sha256` differed.

- **The only frame difference is the sidebar's Calendar widget** (`section#calendar-2.widget_calendar`, titled "Calendar of Posts", WordPress's own Calendar widget in the theme's sidebar). It draws the current month and marks today's cell `id="today"`. Between the captures, its caption went from "November 2026" to "December 2026", the grid was redrawn for December (its leading and trailing `pad` cells, its rows, and the four "Posts published on November 3, 5, 10, 17, 24" links, gone since December has no posts yet), `id="today"` moved from 30 to 1, and the "previous month" link went from "« Oct" to "« Nov". With that one `section` removed from both captures, all three hashes are equal.
- **It is a real change, not per-request noise.** The page shows something different: another month, and another day marked. Within a month, `id="today"` still moves every day, so every page with this sidebar has a different frame each day, which is consistent with every WordPress original changing its frame alone in C-2c's daily diffs (that could not be shown then, since no body was kept). It is also one named widget's output, with no general pattern a rule could describe without naming its markup.
- **So no rule is added.** A frame rule must describe a per-request or per-day pattern generally and name no site, plugin, or theme (as the hidden-input rule does). The calendar is neither, so its change stays in the frame and is reported as `AUTHOR_FRAME`: the author chose the widget and can remove it. Whether to keep it is the author's decision, not Cernis's. The normalization version stays 4.
- **What the existing rules already absorbed** in the same two captures, none of which reached a hash:
  - two hidden values, Akismet's `akismet_comment_nonce` and `ak_js` (normalization version 3);
  - two plugin updates: Paid Memberships Pro 3.9.2 to 3.9.3 (its stylesheets' `?ver=`, a cache-busting value, and an HTML comment) and LiteSpeed Cache 7.9.3 to 7.9.4 (the footer comment, with its timestamp). These are real changes that the frame does not show, by the rules' design;
  - Jetpack's sharing `data-email-share-nonce`, a nonce in an ordinary attribute, which is inside the article body. The body counts only as text (`content_sha256`), so it moved nothing. It would move the frame on a page that put it outside the body; no case of that has been seen, so no rule is added for it;
  - one whitespace text node that changed place among the stylesheet links (empty after normalization).

Finding the article body needs a site-aware extractor (DEV's article container, WordPress's entry content). The site type, and with it the extractor, is chosen by the selection order in "Site types and platforms" below (Session 11): a declaration, a prefix rule, a known host or a platform's host match, a platform's page signal, else `owned`, assumed. An extractor may also name containers inside the body that are not the author's text: `wordpress.entry` version 2 (Session 5c) leaves out share-button containers that plugins put in the post body (Jetpack's `.sharedaddy` and its sharing block, AddToAny, Sassy Social Share, Shared Counts, Social Warfare, ShareThis, and the Social Sharing block), for both the content hash and the links `epi.links.resolve` checks. If the extractor finds no body, or finds more than one candidate, `content_sha256` is None, and any change involving that snapshot is `UNCLASSIFIED`. The snapshot records which rule selected its extractor (`declared`, `prefix`, `host`, `detected`, or `assumed`; `generic` in snapshots stored before Session 11), its site type, and the platform that matched, if any.

*Until Session 11 this paragraph also said: "Cernis does not guess a site type from page content." It still does not guess: a page signal counts only when a platform's own documentation or source code, cited below, says the platform writes it, and a site type nothing recognizes is labeled assumed wherever it is reported.*

### Site types and platforms (Session 11)

**The site types** are `dev`, `wordpress`, `owned` (the author controls the whole site: every actor `AUTHOR`, the generic extractor's body rule), and `hosted` (a platform controls the page template: every head field and every template finding `UNKNOWN`, unless a source shows otherwise, and the body rule). **Decision (2026-12-01, the Owner, Session 11): on a `hosted` page, findings about the extracted article body are `AUTHOR`, as on DEV, because the words are the author's**: the body's links (`epi.links.resolve`), its word count as served (`peri.content.served`), and `<time>` dates inside it (`peri.dates`, target `time elements in the article body`). Head and template findings stay `UNKNOWN`. On DEV, `peri.content.served` stays `PLATFORM` (how DEV serves the page); on a hosted page it counts the body, the author's. A platform plugin may define its own (`docs/PLATFORMS.md`).

**The selection order**, for every page (`cernis.platforms.registry`):

1. **declared**: `--site-type`, or the URL's entry in the pair map;
2. **prefix**: the longest matching `[[site]]` rule;
3. **host**: a known host (`dev.to`, selection `host`), or a platform's host match (selection `detected`), which works before the fetch;
4. **detected**: a platform's page-signal match, after the fetch;
5. **carried** (platforms version 2, the Owner's decision): when the requested URL matched a platform by host and the page redirected to another host that steps 3 and 4 do not recognize, that platform is kept for the final page (selection `detected`), with the evidence "matched by host on the requested URL, then redirected to the final host". For an owned static host, the author set up the redirect; for a hosted platform, it is the custom-domain case no page signal shows;
6. **assumed**: `owned`.

A page that cannot be read keeps what steps 1 to 3 gave before the fetch, or `owned`, assumed. Within steps 3 and 4 the platforms are asked in order, the built-ins first and then plugins sorted by id; the first match is used, and each other platform that matched the same page in the same step is recorded with it (`others`), never chosen.

**Platforms are plugins.** A platform (`cernis.platforms.Platform`) has an `id`, a `version`, and `match(url, page)`, which returns the site type, the signal (host or page), the evidence, and optionally its own extractor; it may define a site type and give head-field controls for it, in the shape of a `head_fields.toml` section (without them, that type is `UNKNOWN` throughout). Built-ins are registered through the same interface. Third-party plugins are found through the `cernis.platforms` entry-point group (`importlib.metadata`). A plugin is skipped, and the skip is a fact in the run (`platform_skips`: the id, the stage `load`, `match`, or `extract`, the error's type, and a count), in the report's header and the JSON, when reading the entry points fails, or it raises while loading, is not a platform, repeats an id, claims a site type another plugin owns, or gives controls that do not load; when its `match` raises or answers with anything but a well-formed match (each field's type, non-blank evidence, and no page signal before the fetch); or when its own extractor raises, after which the site type's built-in extractor is used. It never crashes a run or changes a result silently. Hardened by the Session 11 audit (`aud_vWg8iLHbi7`): entry points are loaded in order of name, so which of two plugins with one id wins does not depend on the environment; each plugin's id and version are read once, at load; everything is checked before a site type or controls are registered; a site type has one owner, and a plugin that loads without controls leaves its type `UNKNOWN` whatever an earlier load registered; matchers see their own parse of the page, so none can change what is extracted (they can still see each other's changes to that parse); and after the fetch, the host step is not asked again when the page answered at the URL requested. The snapshot records the platform's id and version, and history treats the same platform at a different version as a `CHECKER` change (section 5); a different platform, or none, follows from the page (a generator removed, a migration) and is not a `CHECKER` reason. How to write and install one: `docs/PLATFORMS.md`.

**Decision (2026-12-01, Session 11): an unrecognized site is `owned`, assumed (Option A).** Before Session 11 such a page had no site type: the generic extractor found no body, and every actor was `UNKNOWN`. Claim C-1b's stranger's view showed the cost: run as a stranger would run it, Cernis reported nothing actionable on 25 of 25 other authors' originals (section 8), and someone auditing their own blog without declaring it got almost nothing actionable either. Principle 9 limits audits to the author's own content, a client's with permission, or a small polite sample, so an unrecognized site is most often the auditor's own. So the assumption is the owned one, with what `owned` means: every actor `AUTHOR`. **It is stated once per site, not on every finding**: the report's header says, for each such site, "Site type: owned (assumed: Cernis did not recognize this site; declare it with `--site-type` or a map entry to confirm)."; the JSON report's `sites` carries `"selection": "assumed"`, `"assumed": true`, and the same note; and every snapshot records `assumed`. Repeating it on each of a page's dozens of findings would bury the findings without adding anything a reader of the header does not have. A declaration confirms it and removes the note; a platform's match, or a prefix rule, replaces it. **What it costs:** a hosted platform on a custom domain that no platform recognizes (a Medium, Hashnode, or Substack publication on its own domain, which their documentation gives no page signal for) is assumed `owned`, so its template's findings say `AUTHOR` when the platform controls them; the header says assumed, and a declaration (`hosted`) corrects it. A page that could not be fetched on an assumed site is the author's too, as on a declared owned site.

**The body rule for unfamiliar sites** (the generic extractor, version 2): used for `owned` and `hosted` pages, for a plugin's site type without its own extractor, and for a page with no site type. Each step needs exactly one candidate; more than one is never guessed between:

1. exactly one `<article>`: the HTML Living Standard (https://html.spec.whatwg.org/multipage/sections.html#the-article-element, "Last Updated 1 December 2026", read 2026-12-01): "The `article` element represents a complete, or self-contained, composition in a document, page, application, or site", with "a blog entry" among its examples, and nested `article` elements for comments within a post;
2. else exactly one `<main>` without the `hidden` attribute: the same standard (https://html.spec.whatwg.org/multipage/grouping-content.html#the-main-element): "The `main` element represents the dominant contents of the document", and "A document must not have more than one `main` element that does not have the `hidden` attribute specified";
3. else exactly one `h-entry` with exactly one `e-content`: microformats h-entry (https://microformats.org/wiki/h-entry, last edited 2025-07-02, read 2026-12-01): "h-entry is a simple, open format for content on the web ... often used with content intended to be syndicated, e.g. blog posts", and `e-content` is the "full content of the entry";
4. else no body, with the reason recorded: "no `<article>`, `<main>`, or h-entry with an e-content", or "no single candidate", with the counts. The body questions are then `NOT_DETERMINABLE`, `AMBIGUOUS`, with that reason (before Session 11, `REQUIRES_EXTERNAL_DATA`).

Inside the chosen element, its **direct children** that are `nav`, `aside`, `header`, or `footer` elements are left out of the text and the links, as site furniture, by the same standard's definitions: `nav` is "a section with navigation links", `aside` is "tangentially related" content such as a sidebar, `header` is "a group of introductory or navigational aids" (a byline, a menu), and `footer` holds "author information, copyright data, related document links". Deeper ones stay: a quotation's own `footer` is part of the text (`LexborNode.iter` yields direct children only; the Session 11 audit's finding to the contrary was checked and rejected). The title and byline the header holds are in the page's head fields anyway. **`<time>` elements are read from the whole chosen element**, its header and footer included, because a post's own header carries its date (h-entry's `dt-published` is commonly there; the Session 11 audit).

**The built-in platforms**, in their order, each read 2026-12-01. "Read secondhand" marks a source whose page could not be fetched (an error or a refusal) and whose words were read in a search engine's summary of it; it is a weaker source, stated as such.

| Platform (`id`) | Detects | Site type | Source |
| --- | --- | --- | --- |
| GitHub Pages (`github-pages`) | a subdomain of `github.io` | `owned` | GitHub Docs, "About GitHub Pages" (https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages): "GitHub Pages is a static site hosting service that takes HTML, CSS, and JavaScript files straight from a repository on GitHub ... and publishes a website", at `<owner>.github.io` |
| GitLab Pages (`gitlab-pages`) | a subdomain of `gitlab.io` | `owned` | GitLab Docs, "GitLab Pages" (https://docs.gitlab.com/user/project/pages/): "GitLab Pages publishes static websites directly from a repository in GitLab", at `example.gitlab.io` |
| Netlify (`netlify`) | a subdomain of `netlify.app` | `owned` | Netlify Docs, "Get started with domains" (https://docs.netlify.com/manage/domains/get-started-with-domains/): "your default `.netlify.app` URL. For example, if your site URL is `https://my-project.netlify.app`" |
| Vercel (`vercel`) | a subdomain of `vercel.app` | `owned` | Vercel Docs, "Working with domains" (https://vercel.com/docs/domains/working-with-domains, last updated 2026-09-16): "When you create a deployment on Vercel, we automatically assign it a domain based on your project name and ending in `.vercel.app`" |
| Cloudflare Pages (`cloudflare-pages`) | a subdomain of `pages.dev` | `owned` | Cloudflare Docs, "Custom domains" (https://developers.cloudflare.com/pages/configuration/custom-domains/): "your Pages project will only be accessible through the `*.pages.dev` subdomain you chose when creating your project" |
| Medium (`medium`) | `medium.com` and its subdomains | `hosted` | Medium Help, "Your profile page URL" (https://help.medium.com/hc/en-us/articles/115004746707), read secondhand (the page answered 403): profile URLs at `medium.com/@yourname`, `yourname.medium.com`, or a custom domain. A custom domain is not detected: no page signal is documented |
| Hashnode (`hashnode`) | a subdomain of `hashnode.dev` | `hosted` | Hashnode's help center (https://docs.hashnode.com/help-center/blog-domain), read secondhand (the host did not resolve): every blog gets a free `yourdomain.hashnode.dev` subdomain. A custom domain is not detected |
| Substack (`substack`) | a subdomain of `substack.com` | `hosted` | Substack's help center (https://support.substack.com/hc/en-us), read secondhand (the page answered 403): a publication's default address is `user.substack.com`. A custom domain is not detected |
| Ghost (`ghost`) | a subdomain of `ghost.io`; or a `generator` starting `Ghost ` | `hosted` | Ghost(Pro) help, "Change your ghost.io subdomain" (https://ghost.org/help/change-ghost-io-subdomain/): "The ghost.io subdomain (e.g. `yoursite.ghost.io`) can be changed within Ghost Admin". The generator, from Ghost's own source, `ghost/core/frontend/helpers/ghost_head.js` (https://github.com/TryGhost/Ghost, commit `3021209`, 2026-11-19): `head.push('<meta name="generator" content="Ghost ' + escapeExpression(safeVersion) + '">');` |
| WordPress.com (`wordpress-com`) | a subdomain of `wordpress.com`; or a `generator` starting `WordPress.com` | `hosted` | WordPress.com Support, "Domains" (https://wordpress.com/support/domains/): "your site includes a `.wordpress.com` address (or `.wpcomstaging.com` on plugin-enabled sites)". The generator `WordPress.com`: no WordPress.com documentation was found; it is in WordPress.com pages' published markup, as captured by third parties (OONI Explorer measurements, seen in search results), a secondary source |
| itch.io (`itch-io`) | a subdomain of `itch.io` | `hosted` | itch.io, "Designing your page" (https://itch.io/docs/creators/design): a creator customizes a page inside itch.io's theme editor ("Background, text, button colors, Header image, Background images, Fonts", and a "Layout section of the theme editor"), so itch.io writes the template. The address: itch.io's update "Change your username/URL" (https://itch.io/updates/change-your-username-url, 2016-09-07) ties a creator's username to their URL; that the URL is `username.itch.io` was read secondhand (a search engine's summary of itch.io's pages). Added at the Owner's direction (platforms version 2) |
| Blogger (`blogger`) | a subdomain of `blogspot.com`; or a `generator` starting `blogger` | `hosted` | Blogger Help (https://support.google.com/blogger/), read secondhand: a blog's address is `https://<your-blog>.blogspot.com`. The generator `blogger`, written by Blogger's `all-head-content` template include: no Google documentation was found; seen in published templates and in the WhatWeb fingerprinting tool's Blogger rule (in search results), a secondary source |
| Self-hosted WordPress (`wordpress`) | a `generator` starting `WordPress` but not `WordPress.com`; else a stylesheet or script (`<link href>`, `<script src>`; not an image, since a static site migrated from WordPress keeps `/wp-content/uploads` images in its posts) under `/wp-content/` on the page's own host | `wordpress` (its own extractor) | WordPress Developer Resources, `get_the_generator()` (https://developer.wordpress.org/reference/functions/get_the_generator/): `<meta name="generator" content="WordPress ' . esc_attr( get_bloginfo( 'version' ) ) . '">`. `wp-content` is the default directory for "themes, plugins, and uploads", which a site may move (https://developer.wordpress.org/advanced-administration/wordpress/wp-config/), so its absence proves nothing; only the page's own host counts, since WordPress.com serves theme files from its own hosts |

A user's subdomain matches; the bare platform domain does not (`github.io` itself is GitHub's), except `medium.com`, where Medium serves posts itself. Every site type above except `wordpress` uses the body rule.

**Self-hosted Ghost.** A `Ghost` generator on a custom domain is written by Ghost(Pro) and by self-hosted Ghost alike ("Ghost is open source software, and can be installed and maintained relatively easily on just about any VPS hosting provider": https://docs.ghost.org/hosting/), and nothing in the page tells them apart. Cernis does not guess: it is `hosted`, every head field `UNKNOWN`, and the evidence says "a Ghost site on its own domain may be self-hosted or Ghost(Pro), which Cernis cannot tell apart". An author who self-hosts declares it `owned`.

**Versions (Session 11).** The generic extractor is version 2 (snapshots `2+n4`). Every implemented check but `epi.pair.canonical` moved up one version, since its actors on an unrecognized page change (`UNKNOWN` to `AUTHOR`), a platform may type the page, and the body rule answers the body questions: `peri.canonical.present` 2, `peri.canonical.single` 3, `peri.canonical.absolute` 3, `peri.meta.description` 2, `peri.og.core` 5, `peri.og.url_matches_canonical` 4, `peri.lang` 4, `peri.jsonld.parses` 4, `peri.title` 3, `peri.robots.directives` 3, `peri.jsonld.article` 2, `peri.dates` 2, `peri.author` 2, `peri.content.served` 2, `epi.canonical.resolves` 3, `epi.og.image.resolves` 4, `epi.og.image.shared` 3, `epi.robots.access` 2 (`2+c1+m2`), `epi.sitemap.listed` 3, `epi.links.resolve` 3, and `epi.llms_txt` 2. The Owner's hosted-body decision then moved the three whose actors it changes once more: `peri.dates` 3, `peri.content.served` 3, and `epi.links.resolve` 4. `epi.pair.canonical` stays at 2: its findings are `AUTHOR` on any site and read no body. The head-field control file is version 2 (the `hosted` section), the history code version 4, and the platforms version 2 (itch.io and the redirect carry-over, at the Owner's direction), so the classifier is `4+h2+p2`. Those two additions moved no check's version: no check's logic changed, and the platforms version records them in every run.

### URL comparison

Checks that compare URLs (`peri.og.url_matches_canonical`, `epi.pair.canonical`) use one shared function with three outcomes, so that cosmetic differences never become false defects (claim C-3 depends on this):

| Outcome | When | Result |
| --- | --- | --- |
| `IDENTICAL` | The strings match exactly | No defect |
| `EQUIVALENT` | They match after normalizing: scheme and host lowercased, default port removed, fragment removed, trailing slash on the path ignored, percent-encoding normalized, dot segments removed (`/a/../b` is `/b`, per RFC 3986, as every HTTP client sends it); or one redirects to the other (recorded with the redirect receipt) | No defect; the difference is reported as a fact, naming each normalization that mattered |
| `DIFFERENT` | Anything else, including a different scheme (http versus https), a different host, a different path, or a different query string | Defect, where the check says so |

Query strings are compared exactly. Cernis does not guess which parameters are "only tracking."

**The pair check adds one rule of its own (Session 8).** For `epi.pair.canonical` only, a redirect counts toward `EQUIVALENT` only when the page it lands on is the same article as the copy (section 4). `compare_urls` itself is unchanged, and every other check that compares URLs (`peri.canonical.single`, `peri.og.url_matches_canonical`, `epi.sitemap.listed`, and the expected-absence test) uses it as before.

**The same-article rule.** Two pages are the same article when their titles match after these steps, in order:

1. Each title is read as `og:title` where the page has a non-empty one (`property=` before `name=`), else the first non-empty `<title>` in `<head>`.
2. Unicode NFC, and every run of whitespace collapsed to one space.
3. Case-folding.
4. One known platform suffix removed from the end, from a fixed list in `cernis.checks.epitext.PLATFORM_TITLE_SUFFIXES`: today only DEV's " - DEV Community". A title that is only the suffix names nothing and is skipped, like an empty one. Nothing is guessed about a site's own title format, which is why `og:title` comes first: on the real pages, WordPress's `<title>` adds the blog's name, and both sites' `og:title` is the article's title alone.

A copy retitled on purpose, whose canonical reaches the original through a redirect, fails this rule, and is reported as a defect. That is the price of comparing by title; it applies only where a redirect is relied on.

---

## 4. What Cernis checks: peritext and epitext

Gérard Genette split a book's *paratext*, everything that surrounds a text and shapes how it reaches readers, into two parts. **Peritext** is on or in the work itself: title, preface, notes. **Epitext** is outside it: interviews, reviews, correspondence. Cernis uses the same split for its two families of checks.

### Peritext: on the page

Checks against the fetched HTML of the article itself.

"Reports" is what every run records. "Defect when" is the only condition that sets `defect`; "never" means the check reports facts only.

| ID | Reports | Defect when |
| --- | --- | --- |
| `peri.canonical.present` | Whether a `<link rel="canonical">` exists | Never (the pair check decides whether a missing canonical contradicts intent) |
| `peri.canonical.single` | How many canonicals, and their values | More than one with values that are not `IDENTICAL` or `EQUIVALENT` |
| `peri.canonical.absolute` | Whether the canonical is an absolute URL | Relative or malformed |
| `peri.meta.description` | Presence, and length in characters | Never (absence and length are facts) |
| `peri.og.core` | Presence of `og:title`, `og:type`, `og:description`, `og:image`, `og:url`, one finding per property (the property is the `target`) | The page declares at least one `og:` property and a property the Open Graph protocol requires (`og:title`, `og:type`, `og:image`, `og:url`) is absent or empty. A page with no `og:` properties at all is a fact, never a defect; `og:description` is optional |
| `peri.og.url_matches_canonical` | The URL comparison outcome | `DIFFERENT`. The Open Graph protocol defines `og:url` as the object's canonical URL, so an `og:url` that names a different page than the canonical link contradicts that standard. DEV cross-posts always show this defect, as `PLATFORM` with no recommendation: DEV sets `og:url` to the DEV page whatever the front matter's `canonical_url` says, and the author cannot change it |
| `peri.lang` | The `<html lang>` value, or its absence | The attribute is missing or empty (WCAG 2 success criterion 3.1.1, Language of Page, Level A) |
| `peri.jsonld.parses` | Each JSON-LD block's `@type`, one finding per block | A block fails to parse as JSON |
| `peri.title` | The `<title>` and its length | Never |
| `peri.robots.directives` | Every robots `meta` tag (`robots`, `googlebot`, `googlebot-news`, `bingbot`, and each AI crawler token) and the response's `X-Robots-Tag` header, as written, or that there are none | Never: excluding a page from indexing may be the author's intent. On DEV the actor is `PLATFORM` |
| `peri.jsonld.article` | Session 9. For each JSON-LD item whose `@type` is the schema.org type `Article`, `BlogPosting`, `NewsArticle`, or `TechArticle` (a bare name, `schema:` and the name, or a schema.org IRI; another vocabulary's term or IRI does not count; at the top level, in a top-level array, or in an `@graph`, a list or a single node, as SEO plugins write it), one finding per property, the property being the `target` (a second item's are `item 2 headline`, and so on): `headline`, `author` (with a name; an `author` or `publisher` given only by `@id` is named from the first node with that `@id` in the same block that has a name; a URL is never a name), `datePublished`, `dateModified`, `image`, and `publisher`, each present with its value, present but empty or nameless, or absent. A page with no such item is one fact, saying what was searched and which types the page's items declare; when a block did not parse, the fact covers the parsed blocks only and says so. Recommendations, each resting on its finding: for a page with no such item and no block that failed to parse (the item may be in that block), to add Article or BlogPosting structured data with the properties Google Search Central's Article documentation recommends; for each of those properties (`headline`, `author`, `datePublished`, `dateModified`, `image`; not `publisher`) that an item lacks; and for each date defect, without quoting the page's value (it is in the evidence). The actor is the `json-ld` field's control in `head_fields.toml` (`UNKNOWN` on DEV, so DEV gets the conditional wordings) | A date (`datePublished`, `dateModified`, as text or a JSON-LD `@value` object) is present but is not an ISO 8601 date or date-time, as schema.org's `Date` and `DateTime` require |
| `peri.dates` | Session 9. Each source of a published or modified date, one finding per source found, with each value and the day it names: JSON-LD `datePublished` and `dateModified` (from the article items), `article:published_time` and `article:modified_time` `meta`, and `<time datetime>` elements in the extracted article body (target `time elements in the article body`; an element whose classes name both roles counts for both, and one with neither is reported, not compared). Then one fact (target `agreement`) on whether the published dates agree and whether the modified dates agree, naming the sources that differ ("disagree" when every value involved has a time zone; otherwise "name different days", since a value with no time zone may name the same local day), with every source searched and not found as evidence. With no article body, the `<time>` part is `NOT_DETERMINABLE`, `AMBIGUOUS` with the extractor's reason (the generic extractor's body rule found none or several candidates; before Session 11, `REQUIRES_EXTERNAL_DATA` for the generic extractor, which never looked) | Never: a disagreement is a fact. A value that is not ISO 8601 is reported and not compared |
| `peri.author` | Session 9. Each source of an author name, one finding per source found: the `author` `meta` tag, `article:author` (a value that is an http(s) URL, as the Open Graph article type allows, is reported and not compared), JSON-LD `author` names (each article item its own source, so two items' authors are never merged), and `a` or `link` elements whose `rel` includes `author`, from the whole document (an `a` element's text is a name; a `link` gives none). A URL is never compared as a name, in any source. Then one fact (target `agreement`) on whether the sources name the same authors, as sets of names after Unicode NFC, whitespace normalization, and case-folding. Visible bylines are not read: no extractor knows where a byline is, and Cernis does not guess. When no source names anyone, a recommendation resting on that fact: add the author, with a name, to the structured data, citing Google's Article documentation; it stands in for an article item's missing `author`, which then gets no recommendation of its own. Its actor is the `json-ld` field's control | Never: a disagreement is a fact |
| `peri.content.served` | Session 9. With an extracted article body, its word count (whitespace-separated tokens of its visible text with at least one letter or digit, so a comma after a link is not a word) in the HTML as served, before any script runs. With none: `NOT_DETERMINABLE`, `REQUIRES_RENDERING` when the page looks like a JavaScript app shell (fewer than 50 words of visible text in `<body>`, and at least one script a browser runs: a `script` with no `type` or a JavaScript `type`, so not JSON-LD or other data blocks); the finding states the counts, not a cause, else the extractor's reason (`AMBIGUOUS`; `REQUIRES_EXTERNAL_DATA` only for an extractor that does not look for a body, which no built-in is since Session 11). The actor is who controls how the page is served: `PLATFORM` on DEV, `AUTHOR` on WordPress and owned sites, and `AUTHOR` on hosted ones (the Owner's decision, Session 11: the count is of the author's words) | Never |

### Epitext: around the page

Checks against things outside the article's HTML.

| ID | Reports | Defect when |
| --- | --- | --- |
| `epi.pair.canonical` | **The flagship check.** Given a declared original and copy: the URL comparison outcome for the copy's canonical against the original, and for the original's canonical against itself. Two findings, targets `copy` and `original`, both about the copy's URL and both `AUTHOR`. `EQUIVALENT` is a fact that names each normalization that mattered (or the redirect, with its receipt). An original with no canonical is a fact. If the original cannot be read whole, both findings are `NOT_DETERMINABLE` with the original's reason code; if only the copy cannot, the copy's finding is. A page whose canonicals disagree makes its side `AMBIGUOUS`. **Version 2 (Session 8), the same-article rule** (section 3): when a side's answer rests on a redirect (`EQUIVALENT` by redirect, or, for the copy, a declared original that itself redirected, as when `--from-dev-user` takes the DEV canonical as the original), the copy's title is compared with the title of the page the redirect lands on, which is the page Cernis read as the original. The same title keeps the answer, and the titles and the redirect join the evidence. A missing title on either side is `NOT_DETERMINABLE` (`AMBIGUOUS`), asking whether the canonical leads to the same article; an unreadable copy gives the original's side the copy's reason code. One wrong canonical is one defect: when the declared original itself redirected to a different article and the copy's side is already a defect from this same rule (an unrelated copy defect, such as a missing canonical, does not count), the original's side is an `OBSERVED` fact with the same evidence, naming the redirect and both titles and the copy's finding; otherwise a different article on the original's side is its own defect. This is a pair-check rule: `compare_urls` is unchanged for every other check. Reason: a redirect proves the two URLs reach one page, not that the page is the copy's article (the November 17 false negative, section 8) | Either comparison is `DIFFERENT`; the copy has no canonical at all; or (version 2) a side's redirect lands on a different article from the copy, counted once per pair as above: the summary names both titles, the evidence is both pages' title tags and the redirect receipt, and the recommendation asks for the URL of the copy's own article |
| `epi.canonical.resolves` | Each canonical URL's status and full redirect chain, fetched through the normal fetcher (robots.txt, the address screen, pacing, retries); one finding per distinct canonical, the URL is the `target`. A redirect is a fact that names the final URL | 404 or 410 (401 and 403 are `ACCESS_DENIED`; 429 is `RATE_LIMITED`; a failed fetch or 5xx is `FETCH_FAILED`) |
| `epi.og.image.resolves` | The `og:image` URL's status and content type, fetched with the normal size limit. The image is never decoded or stored, and never cached; only the receipt is kept. On DEV, which generates the image, the actor is `PLATFORM` and a defect has no recommendation | 404 or 410, or a 2xx whose content type is not `image/*` (or is missing) |
| `epi.og.image.shared` | **Site-level** (Session 5c). When two or more audited articles on one site (origin) share an `og:image` URL (compared after normalization), one finding listing them, with each article's `og:image` tag as evidence. Its subject is the first of them in run order and its target is the image URL. Reports show it in the Site section, not under a page. Actor as for `epi.og.image.resolves` | Never; a shared default image is a fact |
| `epi.robots.access` | What the site's robots.txt says about this URL for `*` and for each AI crawler or product token in `src/cernis/data/ai_crawlers.toml` (one finding per name; the name is the `target`), from the robots.txt receipt already fetched for the page and Cernis's own RFC 9309 matcher. Each finding says whether a group names the crawler or the `*` group applies, and which rule decided. A 4xx robots.txt allows every crawler (a fact); a 5xx, 429, or failed robots.txt, or one never fetched because the address screen refused the host, is `NOT_DETERMINABLE`. The check version is `1+c<list version>+m<matcher version>`, so a change to the list or the matcher is a `CHECKER` change. Each list entry names its operator and the operator's page documenting the token; Bytespider is left out because no ByteDance documentation could be confirmed. Actor: `PLATFORM` on DEV, `AUTHOR` on WordPress and owned sites | Never; whether to allow AI crawlers is the author's or platform's choice |
| `epi.sitemap.listed` | Whether the site's sitemap lists the URL, by the shared URL comparison (an equivalent `<loc>` names the normalization). Discovery: every robots.txt `Sitemap:` line, read together in file order within the one document limit, a page listed in any of them being listed (tests of Session 10 confirm a stale first sitemap does not hide a later one); only when none of them is a sitemap, `sitemap.xml`, then `wp-sitemap.xml`, first at the site's root (the `[[site]]` prefix covering the page) and then at the origin's, until one is a sitemap. A sitemap at the site's root that no `Sitemap:` line names is not read when a line names any sitemap. Indexes are followed, children on the index's own host only (at most 50 documents per site, configurable, two index levels, 50,000 entries per document and 200,000 per site); a `.xml.gz` body is decompressed, every member, within the body limit; expat refuses any `DOCTYPE` or entity declaration, in any encoding. A `<loc>` matches when it is equivalent to the page's URL, the URL it answered at, or a hop of its redirect chain. Read once per site per run. No sitemap found (404 or 410 everywhere searched) is a fact; a place that could not be read, a child the fetcher refuses, or a read stopped by a limit is `NOT_DETERMINABLE`; so is an omission when a Google News sitemap was read. A page expected to be absent (its canonical names another URL, or it declares `noindex`) is a fact. Skipped on DEV; an unread page gets one `NOT_DETERMINABLE` with its own reason | The sitemap was read completely, lists other pages in the same section (the page's `[[site]]` prefix, else its parent path; a prefix that covers a whole origin makes the whole site one section, audit finding D4 decided in Session 5c), does not list this one, and the page is not expected to be absent |
| `epi.links.resolve` | Each link target in the extracted article body (never navigation or footers), fetched without storing its body. Since version 5 (Session 14b), links are deduplicated by the URL the finding key normalizes them to (`normalize_url`: fragment, host case, one trailing slash, and the percent-encoding of unreserved characters), so one target is one finding, fetched once at its first link's URL, and its evidence lists every occurrence, each `href` as written, in page order (`article body link <n> of <total>`); until then links were deduplicated by the URL as requested, and two links differing only in a trailing slash or percent-encoding made two findings with one key, which the run refused. For each: its status, and a redirect as a fact naming the final URL (the link is the `target`). `mailto:`, `tel:`, `javascript:`, other schemes, and fragment-only links are counted in one fact (`skipped links`). At most 100 links per page and 5 per external host per run, both configurable; the host budget is charged once per distinct URL and also for each external host a link redirects to; links over a limit get one `NOT_DETERMINABLE` finding per page (`unchecked links`, `LIMIT_REACHED`) naming how many and why. 401 and 403 are `ACCESS_DENIED`, 429 `RATE_LIMITED`, robots.txt `DISALLOWED_BY_ROBOTS`, a non-public address `ADDRESS_REFUSED`, a failure or 5xx `FETCH_FAILED`. With no article body (the body rule found none or several candidates: `AMBIGUOUS`, with the reason), or an unread page, the question is `NOT_DETERMINABLE` | 404 or 410 only |
| `epi.llms_txt` | Session 9. **Site-level**, like `epi.og.image.shared`: for each site in the run (the `[[site]]` prefix covering a page, else its origin), `llms.txt` at the prefix's root, if there is one, and at the origin's root, each fetched once per run through the normal fetcher (robots.txt, the address screen, pacing, retries, the body limit), whether or not the site's pages were read. One finding per URL, the URL being the `target` and the first page of the first site that names it the subject (so an origin's file shared by two sites is reported once): the status, the content type, the size in bytes, and whether the first line is an H1 heading with text (CommonMark 0.31.2's ATX heading: up to three spaces, one `#`, a space or tab, the closing `#`s not counted), the one section the proposal requires. A 404 or 410 is a fact (no file there); a failed fetch, 429, 5xx, 401 or 403, or robots.txt is `NOT_DETERMINABLE` with the usual reason code. Every finding, not determinable ones included, says llms.txt is a proposal, not a standard. The actor is `PLATFORM` on DEV, `AUTHOR` on WordPress and owned sites; the origin's file, outside a narrower `[[site]]` prefix, is `UNKNOWN`, since the prefix says nothing about who controls the rest of the origin | Never |

### The GEO/AEO checks: sources and rules (Session 9)

The five checks of Session 9 answer the Owner's original question most directly: whether a published article is missing what search engines and AI answer engines read. Each reports facts and its searches (principle 5); none scores, predicts, or calls a style a defect (principles 2 to 4). Claim C-6 (section 8) was fixed before any of them ran on a real page. Every rule below rests on a source read on **2026-12-01**:

- **schema.org** (version 30.1, released 2026-09-16): `Article` ("an article, such as a news article or piece of investigative report"), whose more specific types include `NewsArticle`, `TechArticle`, and `SocialMediaPosting`; `BlogPosting` (Thing > CreativeWork > Article > SocialMediaPosting > BlogPosting); `headline` (Text, on Article); `author` and `publisher` (Person or Organization, on CreativeWork); `datePublished` and `dateModified` (Date or DateTime, on CreativeWork); `image` (ImageObject or URL, on Thing). `Date` is "a date value in ISO 8601 date format"; `DateTime` is "a combination of date and time of day in the form [-]CCYY-MM-DDThh:mm:ss[Z|(+|-)hh:mm] (see Chapter 5.4 of ISO 8601)". Cernis accepts ISO 8601's date forms (calendar dates, complete or reduced to a month or a year; ordinal and week dates; the extended and basic formats; an expanded year with a sign, as schema.org's `[-]CCYY` allows) and a complete date, `T`, and a time (`hh`, `hh:mm`, or `hh:mm:ss`, an optional decimal fraction, and an optional `Z`, `+hh`, `+hhmm`, or `+hh:mm`), in ASCII digits only. It checks values: no thirteenth month or 30 February, `24:00` only as the end of a day, a 60th second for a leap second. Anything else is not ISO 8601: a defect for `peri.jsonld.article`, and not compared by `peri.dates`. A valid value that names no single day Python can place (a month, a year, a year outside 1 to 9999, or one a time zone moves out of that range) is not a defect and is not compared. (Before the Session 9 audit, `aud_oFBFT7QtDC`, the rule accepted only full dates and date-times and could crash at the edge of the calendar; no run had produced a date defect.)
- **Google Search Central, "Article (Article, NewsArticle, BlogPosting) structured data"** (https://developers.google.com/search/docs/appearance/structured-data/article): "There are no required properties"; the recommended properties are `author` (with `author.name` and `author.url`), `dateModified`, `datePublished`, `headline`, and `image`, and dates are ISO 8601, with a time zone recommended. `peri.jsonld.article`'s recommendations name exactly these properties (`author.url` is not checked). A missing recommended property is a fact, never a defect: the documentation requires none, and principle 4 keeps defects for published standards and the author's stated intent.
- **The llms.txt proposal** (https://llmstxt.org/): "A proposal to standardise on using an `/llms.txt` file to provide information to help agents use a website", placed "at the site root, or at any path within it, covering the pages under that path". Its sections, in order: an optional byte-order mark, then "An H1 with the name of the project or site. This is the only required section", then optional parts. `epi.llms_txt` reports whether the first line is an H1 with text, by **CommonMark 0.31.2**, section 4.2, "ATX headings" (https://spec.commonmark.org/0.31.2/#atx-headings, read 2026-12-01: "The opening sequence of `#` characters must be followed by spaces or tabs, or by the end of line", up to three spaces of indentation, an optional closing sequence; an empty heading is valid Markdown, but the proposal's H1 gives a name, so an empty one does not count), and never calls the file's absence or shape a defect, since it is a proposal.
- **microformats h-entry** (https://microformats.org/wiki/h-entry, last edited 2025-07-02): `dt-published` ("when the entry was published") and `dt-updated` ("when the entry was updated"), with the hAtom class names `published` and `updated` parsed the same way. `peri.dates` gives a `<time>` element in the article body the role its class names, and reports any other `<time>` without comparing it, since a date in an article's text may be about anything.

**Modified before published** (`peri.dates`, Session 9b). Session 9's run found the modified date on an earlier day than the published date on 20 of 44 pages, and no check reports it. On WordPress, a scheduled post's published date is the time it was scheduled for, so its last edit before publication is earlier: for example, https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/ was last modified 2026-11-11 and published 2026-11-17 (run `20261201T214551Z-5ad10f`). That is a true fact about a scheduled post, not a data error, so `peri.dates` is unchanged: it compares published dates with published dates and modified with modified, never with each other, and calls neither order a defect.

**How dates are compared.** As days: a value with a time zone is moved to UTC first (`2026-10-21T01:30:00+02:00` is 2026-10-20), and a value with no time zone, a date alone included, is taken as written. Two values on the same UTC day agree even at different times; each value is in the evidence in full. Published dates are compared with published dates and modified with modified, never with each other.

**Actors.** Every JSON-LD source, and every recommendation to add or change structured data, takes the `json-ld` field's control from `head_fields.toml`, the one source for who controls a head field: `AUTHOR` on WordPress and owned sites, `UNKNOWN` on DEV, on hosted sites, and with no site type. The file shows no JSON-LD property that DEV alone controls, so none is `PLATFORM`. A `meta` source (`author`, `article:author`, `article:published_time`, `article:modified_time`) takes its own field's control from the same file: `AUTHOR` on WordPress and owned sites, `UNKNOWN` on DEV (the real DEV pages read in Session 9 carry none of them, so none was added to the file) and with no site type. The article body is the author's on DEV, WordPress, owned, and (Session 11) hosted sites. How a page is served (`peri.content.served`) is `PLATFORM` on DEV. A `rel="author"` link is in the page's template, so it is `AUTHOR` on WordPress and owned sites and `UNKNOWN` elsewhere. Known limits (the Session 9 audit): a `rel="author"` link's text is taken as a name wherever it is on the page, so a label such as "About the author", or another article's byline on the same page, would be compared; and a bare `@type` name is taken as schema.org's without reading the block's `@context`. An agreement fact takes its sources' actor when they share one, else `UNKNOWN`.

### Explicitly out of scope for the MVP

- Any score, grade, or summary number
- Any outcome prediction
- Any model or LLM in the loop
- Keyword density, readability scores, "AI citation readiness," heading-count advice
- Title-length and description-length judgments (lengths are reported as facts)
- Headless rendering
- Any platform beyond DEV and WordPress (the engine is platform-neutral; the fixtures and pair check target these two first)

---

## 5. History and change classification

Each audit run is appended to a tamper-evident ledger. Comparing two runs of the same URL produces **change events** at two levels.

**Finding changes**, matched by finding `key`: a key that appears, disappears, or changes status, defect, or evidence value between runs.

**Page changes**, from the two runs' snapshots, classified by who caused them:

| Class | How Cernis decides |
| --- | --- |
| `CHECKER` | The Cernis version, an extractor version, or a check version differs between the runs. Checked first. |
| `AUTHOR_CONTENT` | `content_sha256` changed |
| `AUTHOR_METADATA` | `head_sha256` changed in fields the author controls on that site (DEV front matter fields; anything on WordPress) |
| `AUTHOR_FRAME` | `content_sha256` is unchanged, and `frame_sha256` changed, alone or with author-controlled head fields, on a site whose frame is the author's (WordPress, `owned`) (Session 6e) |
| `PLATFORM_RENDERING` | `content_sha256` is unchanged, and platform-controlled head fields changed, or `frame_sha256` changed on DEV |
| `UNCLASSIFIED` | More than one of the above at once, a missing `content_sha256`, or evidence that does not separate them |

A finding change is attributed to the page change of the same run pair, so a report can say "this defect appeared after a `PLATFORM_RENDERING` change," which tells the author it is not their doing.

**Matching (Session 6c).** Runs are compared by normalized subject URL, and findings by `key`, never by finding id or receipt id, which differ in every run. A page's snapshot in a run is the one taken from its last successful receipt in that run. A page with no snapshot in one run, or in both, is `UNCLASSIFIED`, with the reason naming each run without one. `--from` must name a run stored before `--to`'s; the same run twice, or the two in reverse order, is a usage error.

**Who controls each head field** is in `src/cernis/data/head_fields.toml` (decision 2 of Session 6c), by site type:

- `wordpress` and `owned`: every field `AUTHOR`.
- `hosted` (Session 11): every field `UNKNOWN`; no source read shows which fields a hosted platform lets the author set.
- `generic`: every field `UNKNOWN`.
- A plugin's own site type: the controls it gives (section 3, "Site types and platforms"), else `UNKNOWN`.
- `dev`: the fields the front matter sets are `AUTHOR`; the fields DEV generates are `PLATFORM`; a field that combines the two, or that nothing settles, is `UNKNOWN`. Each entry names its source: DEV's editor guide, or the real page.

The file's version is part of the classifier's version, `<history version>+h<file version>` (`4+h2+p2` since Session 11, where `+p` is the version of the built-in platforms and the selection rules, `cernis.platforms.builtin.PLATFORMS_VERSION`, so adding a platform or changing the order is a `CHECKER` change without moving every check; `3+h1` since Session 6e; `2+h1` after the Session 6c audit; the C-2 runs record `1+h1`). That version is recorded in every run record and every diff, so a change to the file is a `CHECKER` change. A snapshot's site type is its own `site_type` (Session 11), so an assumed `owned` page is classified as owned and a `hosted` one as hosted. For a snapshot stored before Session 11 it comes from its extractor: `dev.article` is `dev`, `wordpress.entry` is `wordpress`, and the generic extractor is `owned` when a declaration or a prefix chose it, else `generic`. The same platform at a different version between the two snapshots is a `CHECKER` reason; a different platform, or none, is the page's (Session 11 and its audit).

**The classes, as applied:**

- `CHECKER`: the Cernis version, the classifier version, or the extractor id or version differs. It is checked first.
- `AUTHOR_CONTENT`: `content_sha256` changed.
- `AUTHOR_METADATA`: only `AUTHOR` head fields changed.
- `AUTHOR_FRAME` (Session 6e): content unchanged, and `frame_sha256` changed on a `wordpress` or `owned` page, alone or with `AUTHOR` head fields. The two together are one class, not two, because one actor controls both; the head fields are listed as evidence. `AUTHOR_FRAME` names who controls the frame (section 3), not who made the change: on WordPress the frame includes readers' comments and the site's widgets, so a new comment or a recent-posts list is an `AUTHOR_FRAME` change too. Content changed with the frame is still more than one class, so that an edit to the article is never hidden in a frame change. An `owned` page has no body (`content_sha256` is None), so its changes stay `UNCLASSIFIED` by the rule above; in practice `AUTHOR_FRAME` is a WordPress class.
- `PLATFORM_RENDERING`: content unchanged, and only `PLATFORM` head fields changed, or `frame_sha256` changed on a `dev` page (DEV's template).
- `UNCLASSIFIED`: anything else, including any `UNKNOWN` field, a missing `content_sha256`, a frame change on a `generic` page (who controls its frame is unknown), more than one class at once, or a head change involving a snapshot without head fields.

Each page change lists its evidence: the hashes that changed, and the head fields that changed, by name, with their control.

**Finding changes** are a key that appears, disappears, or changes `status`, `defect`, `reason_code`, or evidence values. Evidence is compared on its locations and values only, never on receipt ids or fetch times; otherwise every run would differ from every other. A key whose `check_version` differs is a `CHECKER` change, whatever else changed.

**The cause of a finding change** extends the attribution rule above (decision 3 of Session 6c). The five page classes are unchanged.

- `CHECKER`: the check version, the classifier version, or the Cernis version differs; or the evidence comes from the page's own receipt and the page change is `CHECKER` (its extractor changed).
- `PAGE`: the finding's evidence comes from the page's own receipt. It is attributed to the page's change for the run pair, and carries its class. If the page did not change, or neither run has a snapshot of it, the cause is `UNKNOWN`.
- `RESOURCE`: the evidence comes from another receipt: robots.txt, a sitemap, a linked URL, an image, or a canonical. The resource's URL is named, with what changed between the runs in the receipt the finding cites (in a run where the finding is absent, the run's last receipt of that URL): status code, final URL, body hash, or error kind. A `304` that validated a cached `200` is compared as that `200`. If the resource's receipts are identical in both runs, or it was fetched in only one run (so there is nothing to compare), the cause is `UNKNOWN`, not `RESOURCE`, and the detail says which.
- `UNKNOWN`: none of the above can be shown, or more than one is: a page change and a resource change, or two resources, are candidates, not a cause, and the detail names them.

A recommendation has no evidence of its own, only `based_on`. If its cause would be `UNKNOWN`, it takes the cause of the changed findings it is based on when they all share one cause; if their causes differ, it stays `UNKNOWN` and names them.

`UNCLASSIFIED` is the change-tracking equivalent of *non liquet*, and it is a legitimate answer. When the checker changed between runs, Cernis says so first, because otherwise a new check looks like a new problem with the page.

### The receipt ledger (Session 6b)

Every completed run is appended to a ledger in the store directory (`.cernis/store/` by default, git-ignored; `--store` changes it), on sovereign-sdk-ledger 2.0.0 behind the `ReceiptStore` protocol (ADR-002, `src/cernis/store/`). Cernis uses only the ledger's public API (claim C-5b). An in-memory store implements the same protocol for tests.

**What a run appends.**

- One entry per receipt, snapshot, and finding, then one entry for the run record. The run record comes last and marks the run complete.
- A reader ignores the entries of a run with no run record (a write that stopped partway); a retry completes it.
- Raw page bodies are never stored in the ledger; they stay in the git-ignored cache.
- A run that failed or is invalid never reaches the store, because a `Run` that breaks a rule cannot be built.

**The content of an entry** (`sieved_content`) is canonical JSON: sorted keys, no insignificant whitespace, UTF-8 with non-ASCII characters kept as they are. It is one object:

| Field | Value |
|---|---|
| `cernis_entry` | The entry schema version: `2` since Session 14, `1` before. Bumped when a field is removed or renamed, or a value's meaning changes, and for Session 14's additions at the Owner's request, so a record that lacks them is known to predate them. Both versions are read; past entries are never rewritten. |
| `kind` | `receipt`, `snapshot`, `finding`, or `run` |
| `run_id` | The run's id |
| `record` | The record, with the same fields as the JSON report (a receipt, a snapshot, or a finding with its `key`). For `run`: the run's `id`, `started_at`, `finished_at`, `cernis_version`, `subjects`, `pairs`, `sources`, `counts` (findings per status), `anchor_status`, and `entries` (how many of each kind come before it); since Session 11, `sites`, `platform_skips`, and `classifier_version`; and since Session 14 (schema 2), `command` (`audit`, `pair`, or `pairs`) and, in each source, `receipt_ids` and `notes` beside `kind`, `query`, and `listed`, which is everything the JSON report says about a source. A schema 1 source keeps only `kind`, `query`, and `listed`. `anchor_status` is what the check before the run found about the store's anchor: `verified`, `missing` (no anchor file beside a non-empty ledger), `unreadable`, `behind` (entries followed the anchored tip that no anchor covered), or `empty` (nothing recorded yet) |

**The ledger's fields**, as Cernis fills them for `append_entry`:

| Ledger field | Cernis's value |
|---|---|
| `payload_hash` | SHA-256 of the entry's content (the canonical JSON above, as UTF-8), in lowercase hex: the hash of what is stored, as the SDK intends |
| `timestamp` | The run's `finished_at`, ISO 8601 in UTC, the same for every entry of a run |
| `signature` | Absent, so the entry is `UNSIGNED` (decision 2 below) |
| `signer_key_id` | Not passed |
| `idempotency_key` | See below |
| `sieved_content` | The entry's content |

**Idempotency keys identify the event, not the content.**

- The key is `cernis/<run id>/<kind>/<local id>`. The local id is:
  - a receipt's id (`r-001`);
  - for a snapshot, the id of the receipt it was taken of;
  - a finding's id (`f-001`);
  - `run`, for the run record.
- Retrying the write of one run gives the same keys, so nothing is recorded twice. A later run that observes identical content has a different run id, so it is recorded again, as a new observation. A content hash would do the opposite of both.
- Before appending, Cernis reads the run's keys already in the ledger:
  - A key present with the same `payload_hash` is already recorded, and is skipped (logged at debug level).
  - A key present with a different `payload_hash` means another run reused the run id. The whole run is refused before anything is appended, with an error naming the key.
  - A run record already present means the run is complete; it is not compared again, since its `anchor_status` is the first write's, and a retry made after that write anchored the store would see `verified`. Every other entry must then be recorded already, with the same content: nothing is ever added under a completed run's id.
  - A write that fails partway leaves the entries already written in the chain, with no run record, so readers ignore them and the report says the run was not recorded. Recording the same `Run` again completes it (the store's API); a new command makes a new run, with a new id, so the orphaned entries stay as a record of the failed attempt.
- **Run ids are unique within a second.** A run id is the start time to the second, a hyphen, and six random hex digits (`20261104T234017Z-a1b2c3`), so two runs that start in the same second get different ids and keys.
- An `IdempotencyKeyConflictError` during an append is treated as already recorded.

**Decisions:**

1. **The tip anchor lives next to the ledger**, in `<ledger file>.tip.json`, with the sequence number, the entry hash, and the UTC time it was written.
   - It is written after each run's appends, atomically (a temporary file, then `os.replace`), and the same tip goes in the run's report.
   - Reason: the ledger alone cannot reveal that its last entries were removed; only a tip kept outside it can. Next to the ledger is where every Cernis command can find it without configuration.
   - Limit: an anchor beside the file protects against an accidental or careless truncation, not against someone who can rewrite both files. The tip is also in every report, which covers that case when a report is kept elsewhere.
2. **Entries are unsigned for now.** Cernis passes no signature and never fakes one, so the ledger records each entry as `UNSIGNED`, a marker that is part of the hashed entry. Reason: Cernis has no signing key or identity yet, and an empty or placeholder signature would claim something untrue. Signing with sovereign-core is a possible future claim, C-5c (section 8).

**Verification.**

- Before a run is appended, and in `cernis store verify`, the ledger is verified against the anchor (`verify_ledger(expected_tip=...)`).
- A failure is reported plainly, with the SDK's reason code (`BROKEN_LINK`, `SEQUENCE_GAP`, `UNSUPPORTED_FORMAT_VERSION`, `MALFORMED_ENTRY`, or `TIP_MISMATCH`) and its sequence number. It is a finding about the ledger, and the ledger is never repaired. A ledger that fails verification takes no new entries.
- A non-empty ledger with no anchor file is **not determinable**, since there is nothing to check its tail against. It is reported so, never as passing.
- **Entries after the anchor file's tip are not determinable either.** Cernis rewrites the anchor after every run, so entries beyond it were written by something else, or by a run whose anchor write failed. A tip given with `--expected-tip` is an earlier anchor kept elsewhere, so later entries are expected there.
- **A run that starts that way is still recorded**, and its run record keeps `anchor_status: missing` (or `unreadable`, or `behind`). The new anchor written after the run lets later verifies pass, so the gap must be in the chain itself, not only in one report: `cernis runs` and `cernis store verify` show it for every such run.
- **Recovery from a failed verification is deliberate, not automatic.** A ledger that fails verification takes no new entries, and Cernis offers no command that re-anchors it, since accepting a broken ledger is a decision. Move the store directory aside (it is the evidence), and the next run starts a new store. The ledger commits with SQLite `synchronous = NORMAL` (the SDK's setting), so after a power loss the last transactions can be lost while the fsynced anchor names them; that shows as `TIP_MISMATCH` and is handled the same way.
- Reading back (`cernis runs`, `cernis history`) uses `iter_entries()` with verification on. A read that raises `LedgerIntegrityError` reports the sequence number and the reason, and uses none of the data it read.

**A failed write is never silent.**

- Every ledger error, from any ledger call, is turned into a store error, so a failure is reported, never a traceback that loses the report.
- If the run is appended but its anchor cannot be written, the report says `Ledger: recorded, tip ...; but the anchor could not be written`, and the command exits 1.
- `--list-only` records nothing, so it opens no store.
- If the run cannot be appended (the ledger fails verification, refuses the run, or a write fails), the report still goes out. Its header says the run was **not recorded**, and why. The reason is printed, and the command exits with status 1.
- One writer at a time: an auditing command takes the store's lock before it fetches anything. A second writer is refused at once, with a clear error, instead of fetching and then failing to record.

---

## 6. Architecture

```mermaid
flowchart LR
    A[URLs<br/>list, sitemap, or DEV username] --> B[Fetcher<br/>robots, pacing, cache]
    B --> C[Receipts]
    C --> D[Parser]
    D --> E[Peritext checks]
    C --> F[Epitext checks]
    E --> G[Findings]
    F --> G
    G --> H[(Receipt store<br/>sovereign-ledger)]
    G --> I[Reports<br/>Markdown and JSON]
    H --> J[History and diff]
```

### Package layout (sketch)

```text
src/cernis/
  __init__.py
  cli.py              argparse entry point
  model.py            Finding, Evidence, Receipt, enums
  fetch/              httpx client, robots.txt, pacing, cache
  parse/              HTML extraction
  checks/
    peritext/
    epitext/
    registry.py       check ids and versions
  store/
    base.py           ReceiptStore protocol
    ledger.py         sovereign-ledger implementation
    memory.py         in-memory implementation for tests
  history/            diff and change classification
  report/             markdown.py, json.py
tests/
  fixtures/           synthetic HTML pages, robots.txt files, sitemaps
```

### Stack

- **Python 3.12+**, managed with **uv**
- Afterword's standards: strict mypy, ruff, pydoclint, Sphinx-style docstrings, type hints throughout
- **httpx** for fetching
- **selectolax** for HTML parsing (lxml as the fallback if selectolax misses something)
- **Cernis's own RFC 9309 robots.txt matcher** (`rfc9309.py`, versioned), replacing `urllib.robotparser`, whose results differ between Python versions
- **httpcore** as a declared dependency, for the address-pinned network backend (ADR-005)
- **argparse** for the CLI
- **sovereign-ledger** for the receipt store, behind the `ReceiptStore` protocol
- Apache-2.0

### Sovereign Systems SDK

Cernis is a deliberate real-world test of the SDK, its first consumer outside the SDK's own repositories.

- **sovereign-ledger** stores every receipt and finding as an append-only, hash-chained entry. "Findings are receipts" stops being a metaphor: the audit history is tamper-evident, and truncation is detectable through the expected tip hash.
- **sovereign-sieve** is *evaluated*, not assumed, for the extraction step. If it fits HTML and metadata extraction, use it; if not, use selectolax and record why.
- **The protocol boundary matters.** Cernis defines its own small `ReceiptStore` interface and adapts the ledger to it. A ledger limitation must never block the audit engine, and two experimental projects must not share each other's failure modes.
- **Friction is a deliverable.** Every rough edge in the SDK goes into `docs/SDK-FRICTION.md` in the Cernis repository, then into issues on the SDK. That log is good SDK work and good content.

### Polite fetching

- Only URLs the author lists, or that come from the author's own sitemap or DEV username, and the URLs those pages name: canonicals, `og:image`, sitemaps, and article-body links (Session 5b). Every one goes through the same fetcher (robots.txt, the address screen, pacing, retries, the deadline, the body limit) and is a receipt in the run.
- **The DEV listing under a warm cache** (Session 14b). Each page of DEV's articles API is cached like any other response, so a later run's request for it is conditional; a `304` validates the cached copy, which the fetcher hands back with the `304` recorded on the receipt and the cached body's hash. The listing reads that copy, and the source's notes say so for each page ("answered 304: Cernis used its cached copy of this page (SHA-256 ...)"). Until Session 14b a `304` ended the listing, so every run after the first listed nothing. A cache entry whose body is missing or does not match its hash is never used, so the request is then made without conditional headers. When `pairs --from-dev-user` has nothing to audit, it says how many articles were listed, how many were not cross-posted, how many cross-posts name a canonical no `[[site]]` in the map covers, where the listing stopped early if it did, and that `--list-only` shows the listing.
- **A `304` is the answer it validated** (Session 14b). The cache keeps, beside each body and its validators, the original response's status and recorded headers (the subset a receipt keeps, `Content-Type` and `X-Robots-Tag` among them), which a `304` does not repeat. On a `304` the receipt records the `304`, and the checks read `FetchResult.answer`: that receipt with the cached status and headers, the same id, and the cached body's hash. So a run with a warm cache reports what the first run reported: the page is decoded with the cached `Content-Type`'s charset, `peri.robots.directives` reads the cached `X-Robots-Tag`, `epi.canonical.resolves` reports the cached status, and `epi.llms_txt` the cached status and `Content-Type`. Until then, `epi.canonical.resolves` said "answers 304", `epi.llms_txt` "answered 304 with no Content-Type", `peri.robots.directives` lost a header-only directive, and a page whose charset was only in the header was decoded differently; `cernis diff` showed each as a finding change with an `UNKNOWN` or `PAGE` cause, and the charset as an `UNCLASSIFIED` page change. Because what every page check and snapshot reads from a cached page changed (its charset), the normalization version moved from 4 to 5 (`+n5`), which every extractor's recorded version carries, so history calls those changes `CHECKER`, not changes in the page; the rules themselves are unchanged, and so are the hashes of a page that was fetched whole. A cache entry written before Session 14b has no status or headers and is treated as no cache: the request is made without conditional headers and the entry rewritten; there is no migration. C-2d's runs each use a fresh cache, so none of this reached them.
- `--allow-loopback` opens the address screen for every fetch in a run, including the links, canonicals, and sitemaps pages name, so it is refused together with `--from-sitemap` or `--from-dev-user`, and warns otherwise. `--from-sitemap` lists only pages on the sitemap's own host.
- The DEV user source reads DEV's public articles API (`https://dev.to/api/articles?username=...`), page by page, at most 50 pages; a username must be letters, digits, and underscores. A failed page stops the listing with a note, so a short listing is never taken for a complete one.
- User agent: `Cernis/<version> (+https://github.com/kenwalger/cernis)`
- Cernis checks robots.txt for its own user agent before fetching, and records a `DISALLOWED_BY_ROBOTS` finding instead of fetching when disallowed. Matching uses Cernis's own RFC 9309 matcher, with its own version, not `urllib.robotparser`, whose behavior differs between Python versions. Rules are matched against the URL exactly as it will be sent, after normalization.
- A robots.txt that returns 4xx allows everything, per RFC 9309, **except 429**, which Cernis treats like a server error: disallow everything for now, and record it. This deliberately departs from the RFC, in favor of politeness (an ADR records why). The 4xx status decides even if reading its body then fails. Only the first 500 KiB of a robots.txt are parsed (RFC 9309 section 2.5), so a large one cannot hold memory for the rest of a run.
- Cernis refuses to fetch non-public addresses by default (loopback, private, link-local including cloud metadata addresses, carrier-grade NAT, the other IANA special-purpose ranges that are not globally reachable except the documentation ranges, and the IPv6 equivalents, including IPv4 addresses carried in IPv6 translation forms), checked on every hop including redirects. An explicit opt-in allows localhost, for testing. ADR-005 lists the ranges.
- Every request has an overall deadline, not only per-read timeouts, so a server that trickles its headers cannot hold a fetch open indefinitely. Resolving the host is bounded too, by the connect timeout. A whole fetch has a time budget as well (120 seconds by default), covering every attempt, retry wait, and redirect of the requested URL; each robots.txt fetch has its own budget and is never charged to the page's, so a slow page cannot get an origin disallowed (ADR-005 amendment 2).
- At most one request per second per host, with a configurable delay
- Conditional requests (ETag, Last-Modified) and a local cache in a git-ignored directory
- Within a run, each distinct URL is fetched once and its receipt reused: a canonical that is the page itself, a page that redirected to its canonical, or an original shared by two pairs costs one request. Images are fetched without a stored body, so the cache never holds them.
- No credentials in the MVP. DEV article pages and the public DEV articles listing need no API key.

### Data and privacy

Cernis reads public pages of the author's own articles. It never touches comments, so none of Afterword's comment-data rules come into play. The cache holds public HTML of the author's own pages; it is git-ignored anyway, so fixtures stay synthetic and the repository stays clean.

---

## 7. The CLI (sketch)

```text
cernis audit <url> [<url> ...] [--site-type dev|wordpress|owned|hosted] [--map <file>] [--format md|json|html]
cernis audit --from-sitemap <sitemap-url> [--include-prefix <prefix>] [--limit N] [--list-only]
cernis audit --from-dev-user <username> [--limit N] [--list-only]
cernis pair --original <url> --copy <url> [--original-site TYPE] [--copy-site TYPE] [--map <file>]
cernis pairs --map <file>            every [[pair]] in a pair map (docs/PAIR-MAP.md)
cernis pairs --from-dev-user <username> [--map <file>] [--limit N] [--list-only]
                                     each DEV article whose canonical_url is off dev.to
  every auditing command also takes --max-links-per-page N, --max-links-per-host N,
  and --max-sitemap-documents N
  and --store <dir> (the receipt store, default .cernis/store/)
  and --format md|json|html, --output <file>, and
  --fail-on never|author-defect|author-actionable|any-defect (Session 13)
  every auditing command reads each site's llms.txt once per run (epi.llms_txt,
  Session 9), at the [[site]] prefix's root and at the origin's; the report shows
  it in the Site section, with epi.og.image.shared
cernis runs [--format md|json] [--output <file>]
                                     the stored runs: id, times, subjects, counts
cernis history <url> [--format md|json] [--output <file>]
                                     every stored run that audited the URL, its findings
cernis diff <url> [--from <run-id>] [--to <run-id>] [--format md|json] [--output <file>]
                                     the page change and finding changes between two runs
                                     (by default the two most recent with the URL); exit 1
                                     with fewer than two runs or a ledger that fails
                                     verification, 2 for a run that did not audit the URL
cernis store verify [--expected-tip SEQUENCE:HASH]
cernis evaluate c4 --run <run-id> [--format md|json] [--output <file>]
                                     claim C-4's four rules over one stored run, read back
                                     verified; exit 0 when every rule holds, 1 on a
                                     violation or a store that fails verification, 2 for
                                     a run not in the store
  every command writes UTF-8, to standard output or --output, whatever the
  console's code page (Session 7)
cernis checks                        list every check with its id, version, and family
                                     (22 since Session 9: 14 peritext, 8 epitext)
cernis --version
```

### Reports and exit codes (Session 13, 2026-12-02)

**Three formats, two audiences.** Markdown (the default) and HTML are for people; JSON is the contract (`docs/REPORTS.md`). The reports for people present the run the JSON report holds and nothing more, in one order: header (run, Cernis version, start and finish, the ledger tip or "not recorded" with the reason), Sites (assumed sites labeled), Summary (plain counts, principle 2), **What you can act on**, every finding by page (each pair together: original, copy, then the pair check) and then by status, and, in HTML, a footer with every receipt and the line "Observed, recommended, and not determinable are kept apart. No scores. No predicted outcomes." The arrangement is shared code (`src/cernis/report/layout.py`), so the two cannot drift.

**What you can act on** is the set `OBSERVED` with `defect` and actor `AUTHOR`, plus `RECOMMENDATION` with actor `AUTHOR` (`src/cernis/report/actionable.py`). It is a view: it creates, removes, and reclassifies no finding (principles 1 and 10). A finding whose actor is `PLATFORM` or `UNKNOWN` is not in it, even when it is a defect, and a not-determinable finding never is. With any site assumed `owned`, the section says once: "Some pages were assumed to be yours; declare them to confirm." Empty, it says only "Nothing here for you to act on."

**The HTML report** treats every value from an audited page as untrusted. It is built by an escape-by-default builder (`el()` in `src/cernis/report/html.py`): every string is escaped, in text and attributes, and there is no way to mark one safe; only markup the module itself built is inserted. Cernis uses no template engine: the report is a few element kinds, and the builder's one rule is easier to audit than an engine's autoescape settings and safe filters, and adds no dependency. Only absolute `http`/`https` URLs become links (`rel="noopener noreferrer nofollow"`); no script, no external request, a CSP of `default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'`, and `no-referrer`. Badges follow the line rule of section 11: solid for observed, outlined for a recommendation, dashed for not determinable, color second. BRAND.md's paragraph on the reports, which had sketched otherwise, was corrected to match in this session. Every text color passes WCAG 2.2 AA on every surface it is used on in both themes, checked by a test; the brand blue fails as text on the light card surface and is used for borders only.

**Exit codes** of `audit`, `pair`, and `pairs`:

| Code | Meaning |
|---|---|
| 0 | Ran and recorded, whatever it found |
| 1 | Ran but not recorded, or recorded with its anchor unwritten, or the store failed |
| 2 | Usage, nothing to audit, a URL Cernis will not request at all (not an absolute http or https URL, or one with user information), a source that cannot be listed, the store in use, the report unwritable, or `--list-only` with `--format html` |
| 4 | The `--fail-on` condition was met; the report is written in full |
| 70 | An internal error (Session 14b): an exception Cernis did not expect, which is a bug. Every command says it in one line (what it was, and to report it with the command and `cernis --version` at the issues page) and exits 70, `EX_SOFTWARE` from `sysexits.h`; `--debug`, anywhere on the command line, prints the traceback first. Never a bare traceback |

`--fail-on never` is the default, so findings alone never fail a command (a finding is a fact, not an error). `author-defect` is any `AUTHOR` defect; `author-actionable` is anything in What you can act on; `any-defect` is any observed defect. `NOT_DETERMINABLE` never meets a condition (a page that times out is one, not an exit 2), and 1 or 2 wins over 4. A site assumed `owned` counts as the author's, as everywhere else; when a met condition involves one, the command says so on standard error, since a CI gate should not rest on an assumption unawares. Code 4 collides with no code any command returns: `store verify` exits 0, 1, or 3; `evaluate c4`, `sample`, and `diff` 0, 1, or 2; `fetch` 0 or 2.

### Re-rendering a stored run (Session 14, 2026-12-02)

```text
cernis report --run <run id> [--store <dir>] [--format md|markdown|html|json] [--output <file>]
              [--expanded] [--fail-on never|author-defect|author-actionable|any-defect]
cernis runs [--store <dir>] [--limit N] [--format md|json] [--output <file>]
```

`cernis report` renders a run from the receipt store alone, with no request (`src/cernis/store/rebuild.py`). The store is verified first, as by `runs`, `history`, and `diff`. Each entry's record is exactly what the JSON report writes, so the run is read back into the model, each finding with the check version it was recorded with, and the run with the Cernis version that made it; nothing is re-checked. The ledger status is rebuilt: the tip after the run is its run record's entry (written last under the single writer), what the check before it found comes from `anchor_status`, and the anchor is known to have been written when the next run's check found it at the tip (or, for the last run, the verified anchor is its entry).

- **JSON** is the report the run wrote, byte for byte (a test audits into a store, keeping the JSON, and compares). A stored run that lacks part of the JSON report is refused as JSON with exit 3, naming what is missing: not a usage error (2) and not a failed store (1), but not determinable from the store, as `store verify` uses 3.
- **Markdown and HTML** add "Rendered from the store by Cernis <version> on <date>." to the header, and state each missing part where it would be shown: "Site types: not recorded", "Platform plugins skipped: not recorded", a source's "receipts not recorded" and "Notes: not recorded", and on the ledger line, when the check before the run or the anchor after it is not recorded.
- **What older runs lack**, by entry schema and Cernis version: runs stored before Session 11 (all 0.1.0.dev0) have no `sites` or `platform_skips` and snapshots without `site_type` and `platform` (and, before Sessions 6c and 8, `head_fields` and `unhashed_head_fields`); the first two runs have no `anchor_status`; every schema 1 run with a source lacks the source's `receipt_ids` and `notes`. Findings and receipts are complete in every stored run.
- **Exit codes:** 0 rendered; 1 the store failed verification, could not be read, or the run cannot be rebuilt; 2 usage, a run id the store does not hold (the message points to `cernis runs`), or an unwritable report; 3 JSON from a run that lacks part of it; 4 the `--fail-on` condition, with the auditing commands' meanings.

`cernis runs` already listed every stored run (Session 6b); Session 14 added `--limit N` (the most recent N) and the command and page count on each line, "command not recorded" for schema 1 runs.

### The report fixes (Session 14)

Both reports for people, from three real reports the Owner read:

1. **What you can act on counts things to do.** Each item is one recommendation with the findings it is based on (and their evidence) inside it; an `AUTHOR` defect no recommendation in the set rests on is its own item (`action_items` in `src/cernis/report/layout.py`). The set `--fail-on author-actionable` reads is unchanged.
2. **No Markdown in HTML text.** Cernis's prose written for both reports (the assumed-site note) shows its code spans as `<code>` in HTML.
3. **Per-target checks as tables.** On each page, `epi.robots.access` (crawler, operator, access, group, rule) and `epi.links.resolve` (link, outcome, status) are one table each; every row keeps its finding's anchor. A defect, a blocked crawler, or a not-determinable row is also listed in full in its status list. Section counts are unchanged; a page's status list says how many of its findings are shown only in the tables. Another per-target check joins by adding a `TargetTable` to `TARGET_TABLES`.
4. **The ledger line says what its values are:** "Ledger: recorded, entry <sequence>, hash <entry hash>", the store's tip after the run.
5. **Every report says, in Sites,** "Cernis audits each URL as an article. On pages that aren't articles, such as a home page, article recommendations may not apply." Cernis cannot tell which pages are not articles, so it says this on every report.
6. **A pair is headed by its original:** "Pair: <original> and its copy at <copy>".

`--expanded` (HTML, on `audit`, `pair`, `pairs`, and `report`) renders every `<details>` open, for printing and for reading without clicking.

### The summary at a terminal (Session 15, 2026-12-08)

A long report hides the few things an author can do: one pair report had 111 findings and one thing to act on. So `audit`, `pair`, `pairs`, and `report --run` print a plain-text summary (`src/cernis/report/summary.py`) **only when** the format is Markdown, there is no `--output`, and standard output is a terminal. Everywhere else (a pipe, a file, `--output`, html, json) the output is the full report, byte for byte as before. `--full` prints the full report at a terminal; `--summary` prints the summary anywhere; both at once, or `--summary` with html or json, is a usage error (exit 2). Exit codes do not change.

The summary is a view of the run, like What you can act on: one header line (run id, the Cernis version of the run; then the page's title when the reports would show one), the sites with type and selection (and the assumed-site sentence once), the article-only sentence, What you can act on (the same items, by page, pairs together with the original first; each item's summary and check id and the summaries it rests on, no evidence), Other people's to fix (`PLATFORM` defects, one line per check and platform, naming the check by its registry description, which says what it expects: "DEV: 1 page has a defect in the check 'og:url agrees with the canonical URL' (peri.og.url_matches_canonical)."), the observed and not-determinable counts (principle 2: plain counts), and a command that shows everything (`cernis report --run`, with `--store` when it is not the default; for a run not recorded, why, and `--output`). It wraps at the terminal's width (100 columns when unknown) and never inside a word, so a URL is never cut, and a command is never wrapped. It is plain text for a terminal, not Markdown, so it is not Markdown-escaped; every value from the run loses every C0 control but newline, DEL, every C1 control, and every Unicode bidirectional control (U+061C, U+200E, U+200F, U+202A to U+202E, U+2066 to U+2069), so a page cannot write terminal escape sequences or reorder a line. The Markdown and HTML reports keep their own escaping. It is for people, not a contract (`docs/REPORTS.md`).

### Example report (Markdown)

```markdown
# Cernis audit: A Word List Tied the Model

Copy:     https://dev.to/kenwalger/a-word-list-tied-the-model-xxxx
Original: https://kenwalger.com/blog/a-word-list-tied-the-model/
Run:      20261117T180000Z · Cernis 0.1.0

## Summary

AUTHOR defects per article:

- https://dev.to/kenwalger/a-word-list-tied-the-model-xxxx: 1
- https://kenwalger.com/blog/a-word-list-tied-the-model/: 0

Articles with at least one AUTHOR defect: 1 of 2.

## Site (0)

None.

## Observed

- DEFECT · AUTHOR · epi.pair.canonical
  The DEV copy's canonical points at the DEV copy itself, not the original.
  Evidence: <link rel="canonical" href="https://dev.to/kenwalger/..."> (receipt r-002)

- AUTHOR · peri.meta.description
  Meta description present, 151 characters. (receipt r-002)

- PLATFORM · epi.robots.access
  dev.to robots.txt allows general crawlers for this path; GPTBot: allowed;
  ClaudeBot: allowed. (receipt r-004)

## Recommendations

- Set `canonical_url` in the DEV front matter to the original URL.
  Why: you declared kenwalger.com as the original; the copy's canonical contradicts it.
  Based on: epi.pair.canonical (the DEV copy's canonical points at itself)

## Not determinable (non liquet)

- Whether AI assistants cite this article.
  Reason: REQUIRES_EXTERNAL_DATA. The page cannot answer this.

- Whether https://example.org/paper resolves.
  Reason: ACCESS_DENIED (403). Not reported as a broken link.
```

`based_on` stores finding ids. Reports render each one as the check id plus that finding's summary, never a bare id.

Every report has a Summary section (plain counts, principle 2) and a Site section (site-level findings, such as `epi.og.image.shared`) before the page sections. The JSON report carries the same counts in `summary` and `counts.site`.

---

## 8. Claims and falsifiers

Written before building, in the Afterword style. The numbers were fixed on 2026-11-02 (Session 5c), before the first full audit of the real articles.

| ID | Claim | Falsified if |
| --- | --- | --- |
| C-1 | Deterministic checks find at least one author-actionable defect on a meaningful share of my published articles | Fewer than 10% (fixed 2026-11-02) of audited articles have any `AUTHOR` defect |
| C-2 | Repeat audits of unchanged pages are stable | Any change event appears across 5 (fixed 2026-11-02) back-to-back runs on pages known not to have changed, other than `CHECKER` |
| C-2b | Repeat audits of unchanged pages are stable under frame normalization version 3 and classifier version `3+h1` (fixed 2026-11-05, Session 6e, before any run) | As C-2: any change event other than `CHECKER` across the four consecutive diffs of 5 back-to-back runs, each with a new cache, of C-2's ten pages; `AUTHOR_FRAME` counts as a change event |
| C-3 | Observed defects are real | On my own review of every defect from the first full audit, fewer than 95% (fixed 2026-11-02) are genuine |
| C-2c | Repeat audits of unchanged pages are stable across days, under frame normalization version 3 and classifier version `3+h1` (fixed 2026-11-17, Session 7, before any run) | Any page change or finding change with a class or cause other than `CHECKER` across the four consecutive diffs of five C-2c runs, each at least 24 hours after the previous one; a `RESOURCE` cause counts. See "C-2c: the fixed claim" below |
| C-4 | The three statuses are used honestly | Any `RECOMMENDATION` lacks a `based_on` link, or any recommendation text fails the no-promise test (a hard rule; zero tolerance). Evaluated by four rules, fixed 2026-11-17 before the run they were applied to; a violation of any of them falsifies (see "C-4: the evaluation" below) |
| C-2d | Across days, on pages the author did not edit, Cernis's findings stay stable, and every page change it reports has a shown cause (fixed 2026-12-01, Session 8b, before any run) | (a) any finding change with cause `UNKNOWN`, or (b) any page change classified `UNCLASSIFIED`, across the four consecutive diffs of five C-2d runs, each at least 24 hours after the previous one. Other page classes and shown causes are reported, not falsifiers. See "C-2d: the fixed claim" below |
| C-5 | sovereign-ledger works as a store for a real consumer without changes to its public API | Cernis needs a ledger API change to function (any friction short of that is logged, not a falsification) |
| C-6 | The GEO/AEO checks report accurately (fixed 2026-12-01, Session 9, before any of them ran on a real page) | On the Owner's review of every finding the five checks of Session 9 (`peri.jsonld.article`, `peri.dates`, `peri.author`, `epi.llms_txt`, `peri.content.served`) produce in the first full audit after they are built, fewer than 95% are correct. See "C-6: the fixed claim" below. **Not evaluated** (2026-12-01, Session 9b) |
| C-7 | Most DEV articles are published only on DEV: fewer than half of a day's DEV articles have a canonical URL pointing off dev.to (the Owner's hunch; fixed 2026-12-01, Session 10, before any fetch) | On the sample day, 2026-11-30 (UTC), at least 50% of the articles DEV's latest-articles feed lists as published that day have a `canonical_url` whose host is not dev.to. See "C-7 and C-1b: the fixed claims" below. **Held** (2026-12-01, Session 10): 2,156 of 6,741 (32%) |
| C-1b | Deterministic checks find at least one author-actionable finding on a meaningful share of other developers' cross-posts (fixed 2026-12-01, Session 10, before any fetch) | Fewer than 25% of the sampled pairs have any author-actionable finding. See "C-7 and C-1b: the fixed claims" below. Amended before its audit (2026-12-01). **Held** (2026-12-01, Session 10): 13 of 25 pairs (52%); 0 of 25 with every original generic |
| C-5b | Cernis can use `sovereign-sdk-ledger` 2.0.0 for its receipt ledger using only the package's public API (stated 2026-11-04, before the store was built) | Cernis imports any underscore-prefixed name from `sovereign_ledger`; or Cernis opens the ledger's SQLite file directly, for any purpose; or completing Session 6a requires another SDK change |

C-3 is the important one. A tool that claims to report only observed defects has to show that its observed defects are actually defects.

### Results (2026-11-02)

The first full audit is run `20261102T204509Z` (Session 5c): `cernis pairs --from-dev-user kenwalger --limit 25`, with kenwalger.com/blog/ declared WordPress by a prefix rule. It gave 21 cross-post pairs from the 25 most recent DEV articles, so 42 audited articles, all read whole. The claims' wording and numbers above are unchanged.

| ID | Result | Notes |
| --- | --- | --- |
| C-1 | **Falsified** | 0 of 42 audited articles had any `AUTHOR` defect, against a threshold of 10%. Interpretation: the author's cross-posting was correct throughout (every copy names its original, every original names itself, every original is in its sitemap); the defect rule is strict by design (principle 4); and the actionable findings appeared as facts, which C-1 does not count, for example 15 of the 21 originals sharing one `og:image` (`epi.og.image.shared`). No fact was reclassified as a defect after the result (principle 10). |
| C-2 | **Falsified** (2026-11-05, Session 6c) | 20 change events, all page changes; no finding change in any diff. In each of the four consecutive diffs (`20261105T150122Z-62d993` to `20261105T150247Z-80232d`, to `20261105T150409Z-34a37c`, to `20261105T150543Z-7c42ef`, to `20261105T150709Z-bdca80`), each of the five WordPress originals reported, exactly: "Page change: PLATFORM_RENDERING; frame_sha256 changed: the page around the article; Hashes changed: frame_sha256". The five DEV copies reported "No changes between these runs" in every diff. See the notes below. |
| C-2b | **Holds** (2026-11-05, Session 6e) | 0 change events. In each of the four consecutive diffs (`20261105T170100Z-29c027` to `20261105T170208Z-06e5c5`, to `20261105T170314Z-f4d6cc`, to `20261105T170428Z-b351c5`, to `20261105T170537Z-c82466`), all ten pages reported "No changes between these runs", under classifier `3+h1` and extractor versions `+n3`. See the notes below. |
| C-3 | **Holds, weakly** | 21 of 21 defects are genuine on the Owner's review. All 21 are one type: `peri.og.url_matches_canonical` on DEV copies, where DEV sets `og:url` (`PLATFORM`). A run with more varied defects is needed before this means much. |
| C-2c | **Falsified** (2026-11-21; recorded in Session 8) | 40 of the 40 page diffs had a change event, every one a page change; 0 finding changes; 0 reader-comment exclusions. The five counted runs are `20261117T154815Z-407563`, `20261118T154837Z-260b19`, `20261119T155620Z-3a1157`, `20261120T155851Z-58df45`, and `20261121T232623Z-385139`, each at least 24 hours after the one before, under classifier `3+h1` and extractor versions `+n3`. The procedure and the run records are `docs/experiments/2026-11-c2c.md`. See the events and notes below. |
| C-4 | **Holds** (2026-11-17, Session 7) | `cernis evaluate c4` over the full audit `20261117T155809Z-2105cd`, read back from the store with verification on: 1580 findings (1519 `OBSERVED`, 3 `RECOMMENDATION`, 58 `NOT_DETERMINABLE`). Rule 1 (`based_on`): 3 checked, 0 violations. Rule 2 (no promise): 3 checked, 0. Rule 3 (not determinable): 58 checked, 0. Rule 4 (fields of another status): 1580 checked, 0. With no violation, nothing points to a gap in model validation. The run has 3 recommendations, all on `AUTHOR` defects, so the conditional wording for `UNKNOWN` defects was not exercised by it. |
| C-5 | **Falsified** (2026-11-04, Session 6a) | The public API of sovereign-sdk-ledger 1.3.0 was `append_receipt`, `verify_ledger_integrity` (a boolean only), and `close`. There was no way to read an entry back; `payload_hash` was `UNIQUE`, so identical content was refused; and the only way to write an unsigned entry was an empty-string signature. A store that can be written but not read cannot serve history (section 5), so Cernis could not function without an API change. Outcome: the gaps were fixed in the SDK, not worked around in Cernis, and released as sovereign-sdk-ledger 2.0.0 (`docs/SDK-FRICTION.md`, 2026-11-04). |
| C-5b | **Holds** (2026-11-04, Session 6b) | Every Session 6a item was built on 2.0.0 with no SDK change. Cernis imports only names in `sovereign_ledger.__all__` and never calls `sqlite3.connect` (two tests scan `src/cernis` for both). The package ships no `py.typed`, so Cernis types it with its own stub of the public names; that is type information, not an import of private code. The friction found is logged (`docs/SDK-FRICTION.md`, 2026-11-04, Session 6b). |

### C-2c: the result (falsified 2026-11-21, recorded 2026-11-30, Session 8)

Recorded exactly as observed. Nothing here is reclassified, by these notes or by any later change (principle 10); normalization version 4 and `epi.pair.canonical` version 2, both from Session 8, came after the runs and apply to none of them.

**What was tested.** Five runs, each with a fresh cache directory, 73 receipts each (71 answered 200, 1 answered 403, 1 answered 404, none 304), every page read whole in every run, and `cernis store verify` reporting `VERIFIED` after each (tips 5535, 7806, 8291, 8776, and 9261). Run 5 was planned for Monday November 23 and made on Saturday November 21, under the claim's rule (at least 24 hours after run 4, and no earlier in the day than run 1). The procedure file records no excluded run, no edit or post in the window, and no reader comment.

**The events, by page group, pair of runs, and class.** Each cell is the five pages of that group in that diff.

| Pages | Runs 1 to 2 | Runs 2 to 3 | Runs 3 to 4 | Runs 4 to 5 |
|---|---|---|---|---|
| DEV copies (5) | `PLATFORM_RENDERING`: `head-cached-at`, `last-updated`, and the frame | `PLATFORM_RENDERING`: the same | `PLATFORM_RENDERING`: the same | `PLATFORM_RENDERING`: the same, and `comment-textarea-script` (DEV shipped a new comment script) |
| WordPress originals (5) | `AUTHOR_FRAME`: the frame alone | `AUTHOR_FRAME`: the frame, and `generator` (WordPress 7.1.4 to 7.1.5) | `AUTHOR_FRAME`: the frame alone | `AUTHOR_FRAME`: the frame alone |

Every head field named above is `PLATFORM` on DEV and `AUTHOR` on WordPress in `head_fields.toml`. Every one of the 40 diffs reported "No finding changed."

**Interpretation** (notes only; the result above is the record):

- **Some changes were real, and Cernis attributed them correctly.** WordPress updated itself between runs 2 and 3 (`generator` 7.1.4 to 7.1.5, `AUTHOR_FRAME` with the head field as evidence), and DEV shipped a new comment script between runs 4 and 5 (`comment-textarea-script`, `PLATFORM_RENDERING`).
- **Some were render noise.** DEV's `head-cached-at` and `last-updated` changed in every DEV diff, since they record when DEV rendered the page. Normalization version 4 (section 3) is the response. The WordPress frame also changed in every diff, alone in three of the four, for a reason not identified: kenwalger.com's responses carry no validators, so their bodies were never cached, and the ledger keeps hashes, not bodies.
- **"Unchanged pages" cannot be held constant across days.** No one edited the pages, yet both platforms updated themselves inside the window: a WordPress release and DEV deploys (section 3 lists what DEV's bodies show). A claim across days has to be about what Cernis reports, not about pages staying still. C-2d (proposed, below) is drafted that way.
- **The findings were completely stable.** Not one finding appeared, disappeared, or changed status, defect, reason, or evidence value in 40 diffs, across a WordPress release, a DEV comment-script change, and daily DEV deploys.

### C-3: notes (2026-11-30, Session 8)

- **A real defect the check missed: the November 17 false negative.** In the second full audit (`20261117T155809Z-2105cd`), the DEV copy of "A Word List Tied the Model" had the canonical https://www.kenwalger.com/blog/developer-relations/a-word-list-tied-the-model/A, with a stray `/A`, and WordPress redirected it to a different article, https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/ ("A Message From Our Founder"). `epi.pair.canonical` version 1 reported no defect, for two reasons: `--from-dev-user` takes the DEV canonical as the original, so the copy's canonical was identical to the original by construction; and the original's own canonical matched its URL through the redirect, which the URL comparison counts as `EQUIVALENT`. The check did not find it; a person reading the facts in the report did.
- It does not change C-3's result. C-3 asks whether the defects Cernis reports are genuine, and this is a defect it did not report. It is recorded as a fact (principle 10): the run's findings stand as they were.
- The response is `epi.pair.canonical` version 2, the same-article rule (section 4), decided for its own reason: a redirect proves that two URLs reach one page, not that the page is the copy's article. The canonical has since been fixed on DEV, so the rule is tested with synthetic fixtures only.

### C-2b: the result's notes (2026-11-05, Session 6e)

These notes interpret the result; nothing above is reclassified by them (principle 10), and C-2's result stands as recorded.

- **What was tested.** Each of the five runs fetched 73 receipts: 71 answered 200, 1 answered 403, and 1 answered 404, and none answered 304, since each run had a new, empty cache directory. Every page was read whole in every run. The runs were recorded at tips 3110, 3595, 4080, 4565, and 5050, and `cernis store verify` reported the 5050 entries verified against the anchor.
- **The 403.** One article's outside link (https://weareroast.com/news/google-search-central-live-deep-dive-barcelona-day-3-recap/) answered 403 in all five runs; it answered 200 in all of C-2's. It is the same in every C-2b run, so it is no change event; it is a difference between C-2's runs and C-2b's, which a diff across the two would report as `CHECKER` first (the classifier and extractor versions differ).
- **What it shows.** Back to back, the per-request part of the WordPress originals' frames was the hidden inputs' values, and normalization version 3 removes it. What it does not show: tokens that rotate over hours, such as a WordPress nonce, which C-2c is for.

### C-4: the evaluation (fixed 2026-11-17, Session 7, before the run it was applied to)

- **The run:** Session 7's full audit, run after C-2c's first run with the same command as Session 5c: `cernis pairs --from-dev-user kenwalger --limit 25`, with kenwalger.com/blog/ declared WordPress by a prefix rule, a fresh cache, and the normal politeness settings. It is not one of C-2c's runs.
- **How:** `cernis evaluate c4 --run <id>` (`src/cernis/evaluate/c4.py`) reads the run back from the store with verification on, and checks the stored finding records themselves, not findings rebuilt through the model (which would refuse to build a violating one).
- **The rules**, each over every finding it applies to; a violation of any of them falsifies C-4:
  1. Every `RECOMMENDATION` has a non-empty `based_on`, and every id in it names an `OBSERVED` finding in the same run.
  2. Every recommendation's text (its action and its rationale) passes the no-promise test, with the patterns the test suite uses (`cernis.promises`, imported, never copied).
  3. Every `NOT_DETERMINABLE` has a reason code and a question, plus either evidence of an attempt or `would_require`.
  4. No finding carries a field that belongs to another status, and every status is one of the three.
- **Rules 1 and 2 are the falsifier as stated in 2026-11-02's table;** rules 3 and 4 are what "the three statuses are used honestly" also requires of the other two statuses, added before the run. Model validation should make every violation impossible, so a violation found is recorded as a validation bug as well as a falsification.

### The second full audit (2026-11-17, Session 7): for information, not a claim

Run `20261117T155809Z-2105cd`, with Session 5c's command (`cernis pairs --from-dev-user kenwalger --limit 25`, kenwalger.com/blog/ declared WordPress by a prefix rule), a fresh cache, and the normal politeness settings. It is not one of C-2c's runs. DEV's listing gave 22 cross-post pairs from the 25 most recent articles, so 44 subjects; 162 receipts (155 answered 200, 1 answered 403, 6 answered 404). C-1 and C-3 are not evaluated again, and their results above stand (principle 10).

| Check | Actor | Defects, run `20261102T204509Z` (Session 5c) | Defects, run `20261117T155809Z-2105cd` |
|---|---|---|---|
| `peri.og.url_matches_canonical` | `PLATFORM` | 21 | 22 |
| `epi.links.resolve` | `AUTHOR` | 0 | 2 |
| `epi.sitemap.listed` | `AUTHOR` | 0 | 1 |
| Any check | `UNKNOWN` | 0 | 0 |

- The `PLATFORM` count follows the number of DEV copies (21 pairs then, 22 now): every copy shows DEV's `og:url`, as before.
- The three `AUTHOR` defects are on 3 of the 44 articles. Two are one outside link, in one article and its DEV copy (https://cca.hawaii.gov/pvl/files/2025/03/Notice-Regarding-Plan-Stamping-Consumer-Resources.pdf, which redirects to a page that answers 404). The third is the post published on the morning of November 17, which the site's sitemap did not list yet. Both articles are newer than November 2, so neither run could be compared on them.
- Session 6e's actor changes moved no defect into `UNKNOWN` here: no DEV `og:image` or JSON-LD defect appeared, so no `UNKNOWN` recommendation was made.
- **A false negative, recorded as a fact.** One DEV copy's canonical is https://www.kenwalger.com/blog/developer-relations/a-word-list-tied-the-model/A, with a stray `/A`. WordPress answered it with a redirect to a different article (https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/, by guessing a post from the last path segment). `epi.pair.canonical` counts a redirect as `EQUIVALENT` (section 3), so both comparisons were facts and no defect was reported, though the copy names the wrong article. Nothing is reclassified here (principle 10); whether a redirect to a page with another canonical should stay equivalent is a question for a new check version, decided for its own reasons.
- The same redirect exposed a run-assembly bug, fixed before the run was made: the declared original that redirected to another pair's original was read from the same receipt, which gave that receipt two snapshots and one subject twice, and `Run` validation refused the first attempt (`20261117T155012Z-d7bf76`, never recorded). A run now keeps one snapshot per receipt, and each target keeps its own URL as its subject.

### C-6: the fixed claim (2026-12-01, Session 9, before any of its checks ran on a real page)

- **Claim:** The GEO/AEO checks report accurately.
- **The checks:** `peri.jsonld.article`, `peri.dates`, `peri.author`, `epi.llms_txt`, and `peri.content.served`, each at version 1 (section 4).
- **Falsified if:** on the Owner's review of every finding these five checks produce in the first full audit after they are built, fewer than 95% are correct.
- **Correct** means all three of: the value the finding reports (or says is absent) is what the page, or the fetched file, actually contains; the status (`OBSERVED`, `RECOMMENDATION`, `NOT_DETERMINABLE`) and the defect flag are right under section 4's rules; and the actor is right under section 3's rules. A finding wrong in any one of them is incorrect.
- **The audit:** `cernis pairs --from-dev-user kenwalger --limit 25`, kenwalger.com/blog/ declared WordPress by a prefix rule, a fresh cache, the normal politeness settings, made in Session 9 after the checks are built.
- **How it is judged:** the review sheet `docs/experiments/2026-12-geo-review.md`, one row per finding of the five checks (recommendations included), grouped by page, with a "Correct?" column the Owner marks. The result is the number marked correct out of the number of rows, recorded here with the date of the review. Nothing is reclassified to change the count (principle 10).
- **The run** (Session 9): `20261201T184701Z-750291`, 44 subjects in 22 pairs, 171 receipts (163 answered 200, 8 answered 404), ledger tip 15941 verified. The five checks produced 443 findings: 396 `OBSERVED` page facts, 3 site-level `epi.llms_txt` facts, and 44 recommendations (22 to add article structured data, 22 to add an author), no defect and no `NOT_DETERMINABLE`.
- **Two superseded runs**, both the same day and before any review; neither's findings were reviewed or reclassified (principle 10), and both stay in the store:
  - `20261201T170309Z-a86484` ran after the checks were first built. The Owner then asked for two changes (recommendations when the structured data or the author is missing entirely, and DEV's JSON-LD actor read from `head_fields.toml`), so its findings were not the checks' findings as built.
  - `20261201T180328Z-99b917` ran after those changes. The Decision Engine audit `aud_oFBFT7QtDC` then led to fixes that change findings (word counts without punctuation, and the actor of an origin's llms.txt outside a prefix: 45 of its 443 findings differ), so it too was superseded.

  The "first full audit after they are built" is therefore `20261201T184701Z-750291`.
- **Result (2026-12-01, Session 9b): not evaluated.** The same day, after run `20261201T184701Z-750291` and before any review, the Owner changed the audited pages: every kenwalger.com post now carries a `BlogPosting` JSON-LD block and an author `meta` tag, and the WordPress display name changed from "admin" to "Ken W. Alger". The run's findings about structured data and authors on the 22 originals can therefore no longer be checked against what the pages contained when the run read them (Cernis keeps hashes, never bodies, and kenwalger.com's pages were not cached). C-6 neither held nor was falsified, and no finding was reclassified (principle 10). The review sheet, `docs/experiments/2026-12-geo-review.md`, stays as it is, as a record of what the run reported; its section "After the review sheet" lists the changes. Testing the claim would take a new claim, fixed before its own run.

### C-7 and C-1b: the fixed claims (2026-12-01, Session 10, before any fetch)

Both were written here before any request to DEV's API and before any page of the sample was fetched. Both use one sample day, **2026-11-30 (UTC)**: the last complete UTC day when they were fixed (2026-12-01 at about 22:10 UTC). "Published on the sample day" means the article's `published_at`, moved to UTC, falls on 2026-11-30. A canonical's host "is dev.to" when, lowercased, it is `dev.to` or ends in `.dev.to`; an article with no `canonical_url`, or one that does not parse as an absolute http(s) URL, counts as not pointing off dev.to, and is counted separately.

**C-7 (the Owner's hunch).**

- **Claim:** Most DEV articles are published only on DEV: fewer than half of a day's DEV articles have a canonical URL pointing off dev.to.
- **Falsified if:** at least 50% of the articles DEV's latest-articles feed lists as published on the sample day have a `canonical_url` whose host is not dev.to.
- **Method:** every article in the feed published on the sample day, not only the ones audited, the Owner's own included. The API listing only: no article page is fetched. The feed is paged at one request per second or slower until it has passed the sample day; a page that fails stops the count, and a partial count is never recorded as the result.
- **Result (2026-12-01, Session 10): holds.** `cernis sample dev-crossposts --date 2026-11-30` read 134 pages of 100 (13,344 distinct articles; 56 repeated across a page boundary, counted once; none out of the documented order) and stopped after the page that passed the day. Of the **6,741** articles published on 2026-11-30 (UTC), **2,156** have a `canonical_url` off dev.to, 4,585 one on dev.to, and none lacks one: 2,156 is 32% of 6,741, below the 50% that would falsify it.

**C-1b (fixed from Proposed).**

- **Claim:** Deterministic checks find at least one author-actionable finding on a meaningful share of other developers' cross-posts.
- **Author-actionable:** an `AUTHOR` defect (`OBSERVED`, defect flag set) or an `AUTHOR` `RECOMMENDATION`, on the pair: the original, the DEV copy, or the pair check.
- **Falsified if:** fewer than 25% of the sampled pairs have any author-actionable finding. Every pair in the sample counts in the denominator, including a pair whose pages could not be read.
- **Sample rule**, applied by `cernis sample dev-crossposts` to the same feed listing as C-7:
  - articles published on the sample day;
  - only those whose `canonical_url` host is not dev.to;
  - one article per author, the first one the feed returns;
  - the Owner's account (`kenwalger`) excluded;
  - at most 25 pairs, in feed order. If fewer than 25 qualify, the sample is what there is, and the number is recorded.
- **The originals' site types** come from Cernis's existing rules only (known hosts, then generic). No per-site declaration is added for the sample, so the result shows Cernis as a stranger would use it. *Superseded by amendment 1 below, before any audit fetch; this line is kept as it was fixed.*
- **The audit:** one run of `cernis pairs --map` over the sample's map, with a fresh cache, a separate store (`.cernis/c1b-store`), and the normal limits; no repeat.
- **Reporting:** committed documents give aggregates only: counts per check, status, and actor, and per kind of host of the original; the share of `NOT_DETERMINABLE` findings per kind of host; the most common author-actionable findings. Never an author's name or an article's URL. Per-article results stay in the git-ignored `reports/`.

**C-1b amendment 1 (2026-12-01, Session 10). Amended before any audit fetch:** after the sample was drawn (the feed listing only) and before any page of it was fetched.

- **The problem:** under Cernis's own rules all 25 originals are generic pages, whose actors are `UNKNOWN` (no known host, no declaration). C-1b counts only `AUTHOR` findings, so it would measure Cernis's unfamiliarity with these hosts, not the authors' pages.
- **The amendment:** an original on a host the author deploys is declared `owned` (author-controlled): the author's own domain, GitHub Pages (`*.github.io`), Netlify (`*.netlify.app`), and Vercel (`*.vercel.app`). An original on a platform that controls the page template (Medium, itch.io) stays generic. It is applied by host kind, as the sample's hosts were classified before the amendment, with a per-pair `site = "owned"` on those originals in the sample's map; the DEV copies keep their host rule.
- **A stated assumption, not an observation:** "own domain" is taken as author-controlled even when a hosted CMS (Ghost(Pro), Hashnode on a custom domain, WordPress.com, and so on) sits behind it, since Cernis does not identify CMSs. Where one does, some `AUTHOR` findings are the platform's to change, so the amended share may be too high by that much.
- **Result, both ways:** the claim's result is the share under the amendment. The stranger's view (every original generic) is reported beside it for information, so the cost of Cernis not recognizing these hosts is visible. It is derived from the same run, not a second one: a site type changes only actors (`owned` uses the generic extractor, and every check's site-dependent branch picks an actor), recommendations are made alike for `AUTHOR` and `UNKNOWN` defects, and `epi.pair.canonical` findings are `AUTHOR` on any site; so in the stranger's view every finding about an amended original, other than the pair check's, is `UNKNOWN`.

**C-1b result (2026-12-01, Session 10): holds.** Run `20261201T222903Z-5ad8b9` (25 pairs, 436 receipts, 2,410 findings, its own store, verified), the details in `docs/experiments/2026-12-c1b.md` (aggregates only):

- **With amendment 1 (the result):** 13 of 25 pairs (52%) have an author-actionable finding, all of them on the original. 25% would falsify it.
- **The stranger's view (for information):** 0 of 25. With every original generic, none of those findings is `AUTHOR`.
- **Defects alone (for information):** 5 of 25 (20%) have an `AUTHOR` defect; the other 8 pairs have `AUTHOR` recommendations only.
- **Most common:** no Article or BlogPosting structured data (7 pairs), no author named (5), `og:url` missing (5), `og:image` missing (3).

### C-2d: the fixed claim (2026-12-01, Session 8b, before any run)

- **Claim:** Across days, on pages the author did not edit, Cernis's findings stay stable, and every page change it reports has a shown cause.
- **Falsifiers** (the Owner's choice from the Session 8 draft below; (c) is not chosen, so no page bodies are kept for it). Each counts over every page and every one of the four consecutive diffs (run 1 to 2, 2 to 3, 3 to 4, 4 to 5):
  - **(a)** any finding change with cause `UNKNOWN`;
  - **(b)** any page change classified `UNCLASSIFIED`.
- **Not falsifiers,** stated so that no result can be argued either way after the runs:
  - page changes with any class other than `UNCLASSIFIED`, such as `PLATFORM_RENDERING` from DEV (its SVG ids, deploy markers, and sidebars, section 3) or `AUTHOR_FRAME` from WordPress (the sidebar's Calendar widget changes every day, section 3; a WordPress update shows the same way);
  - finding changes with a shown cause: `CHECKER`, `PAGE`, or `RESOURCE`.

  Every one of them is still reported in the result, with its class or cause.
- **Sample:** C-2's ten pages, the same URLs:
  1. https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october and https://dev.to/kenwalger/sixty-feet-six-inches-of-october-3e00
  2. https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/ and https://dev.to/kenwalger/a-message-from-our-founder-on-the-winding-down-of-laasy-467a
  3. https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/ and https://dev.to/kenwalger/four-ways-a-test-can-lie-to-you-2ibf
  4. https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/ and https://dev.to/kenwalger/your-website-changed-did-the-ai-get-the-memo-2jgc
  5. https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing and https://dev.to/kenwalger/views-measure-views-4co7
- **Method:** C-2c's. Five counted runs of `cernis pairs --map` over those five pairs, kenwalger.com/blog/ declared WordPress by a prefix rule, each with a fresh, empty cache directory, at the normal politeness settings; each run at least 24 hours after the previous counted run (by the runs' `started_at` in the store) and at the same time of day (UTC) as run 1 or later; diffs between C-2d's own runs only, with explicit `--from` and `--to`. The procedure is `docs/experiments/2026-12-c2d.md`.
- **Versions:** the normalization and classifier versions current at the time of run 1. They are named in the claim's result, from run 1's report, not now; they must be the same in all five runs, and a change during the window makes C-2d incomplete.
- **Conditions:** C-2c's, except that publishing is allowed (amendment below), plus one:
  - The Owner edits none of the ten pages between run 1 and run 5. If one has to be edited, C-2d stops there and is recorded as **incomplete**, not falsified, with the runs made so far.
  - **Publishing is allowed during the window, and logged.** A new post changes what surrounds the ten pages (recent and related posts, next and previous links, the calendar's links, DEV's "more from this author"), which Cernis classifies as `AUTHOR_FRAME` or `PLATFORM_RENDERING`. That trips neither (a) nor (b), so publishing is part of what C-2d tests, not something that spoils it. Each post published during the window is logged with its date, time in UTC, title, and site. A page change in a pair of runs whose interval contains a publication is reported with that note, and still counts under (a) and (b) like any other change: publishing can explain a change, but never excuses an `UNCLASSIFIED` one.
  - **Reader comments.** For each diff with an `UNCLASSIFIED` page change or an `UNKNOWN` cause, the Owner checks the page's comments. If a comment was posted between the two runs, that page's diff for that pair is **excluded** from (a) and (b), and reported as "changed by a reader comment" with the comment's timestamp (never its text or author). The page's other diffs still count. If more than two of the ten pages are excluded this way, C-2d is **incomplete**. (C-2c applied the check to every page change; C-2d applies it only where it could change the result, since every WordPress page now changes daily.)
  - **A run whose 24-hour check fails does not count.** It is recorded as excluded, with its run id and the reason, and the next run is measured from the previous counted run.
- **Window:** not chosen yet. Any five days at least 24 hours apart, with no publishing restriction.
- **Result:** **holds** if (a) and (b) are both 0, **falsified** otherwise, and **incomplete** under the conditions above.
- **What it would have said about C-2c** (for information; C-2c's result stands): holds. C-2c had no finding change, and all 40 of its page changes were classified (`PLATFORM_RENDERING` or `AUTHOR_FRAME`).
- **Amendment (2026-12-01, Session 8b): Amended before any run: publishing allowed during the window.** As first fixed, the conditions forbade publishing between run 1 and run 5, and the window was chosen around the Owner's Tuesday posts. The Owner publishes on Tuesdays and sometimes Thursdays, and a post's effect on the ten pages is a page change that (a) and (b) already judge, so the no-publishing condition is removed, each post is logged, and the window has no publishing restriction. The claim, the falsifiers, the sample, and the method are unchanged.

### C-2c: the fixed claim (2026-11-17, Session 7, before any run)

- **Claim:** Repeat audits of unchanged pages are stable across days, under frame normalization version 3 and classifier version `3+h1`.
- **Sample:** C-2's ten pages, the same URLs:
  1. https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october and https://dev.to/kenwalger/sixty-feet-six-inches-of-october-3e00
  2. https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/ and https://dev.to/kenwalger/a-message-from-our-founder-on-the-winding-down-of-laasy-467a
  3. https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/ and https://dev.to/kenwalger/four-ways-a-test-can-lie-to-you-2ibf
  4. https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/ and https://dev.to/kenwalger/your-website-changed-did-the-ai-get-the-memo-2jgc
  5. https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing and https://dev.to/kenwalger/views-measure-views-4co7
- **Method:**
  - Five runs of `cernis pairs --map` over those five pairs, kenwalger.com/blog/ declared WordPress by a prefix rule, each with a fresh, empty cache directory, at the normal politeness settings. The procedure is `docs/experiments/2026-11-c2c.md`.
  - Each run at least 24 hours after the previous counted run, measured between the two runs' `started_at` times as the store records them (`cernis runs`).
  - Planned dates: Tuesday November 17, Wednesday 18, Thursday 19, Friday 20, and Monday 23, 2026.
  - Each later run starts at the same time of day (UTC) as run 1 or later.
  - A run that starts less than 24 hours after the previous counted run does not count. It is recorded as excluded, with its run id and the reason, and the next run is measured from the previous counted run.
  - The diffs compare C-2c's own runs only, with explicit `--from` and `--to` run ids. Any other run of these pages (Session 7's full audit, for one) is never a side of a C-2c diff.
- **Falsifier:** any page change or finding change, in any of the four consecutive diffs (run 1 to 2, 2 to 3, 3 to 4, 4 to 5) for any of the ten pages, whose class or cause is anything other than `CHECKER`.
- **Scope note:** a finding change caused by an outside resource counts. A cause of `RESOURCE` (for example, a site an article links to starting to refuse requests, or an `og:image` host changing its answer) is a change event under this falsifier, exactly like a page change. The claim is about the audits being stable, not only the pages.
- **Conditions:**
  - The Owner edits none of the ten pages until the fifth run is done.
  - No new post is published on kenwalger.com or DEV between the first and fifth runs. Publishing changes the pages around existing articles (recent and related posts, next and previous links, DEV's "more from this author"), so it counts as changing the pages.
  - If the Owner has to edit a page or publish during the window, the claim stops at that point and is recorded as **incomplete**, not falsified, with the runs completed so far.
  - **Reader comments.** A new comment on one of the ten pages between two runs changes that page. For each page change in the diffs, the Owner checks the page's comments. If a comment was posted between the two runs, that page's diff for that pair is **excluded**: reported as "changed by a reader comment", with the comment's timestamp (never its text or author), and not counted as a change event. The page's other diffs still count. If more than two of the ten pages are excluded this way, C-2c is recorded as **incomplete**.
  - The post published on the morning of November 17, before run 1, is outside the window: C-2c compares only its own runs.
- **Result:** **holds** if no change event appears, **falsified** otherwise, and **incomplete** under the conditions above.

### C-2b: the fixed claim (2026-11-05, Session 6e, before any run)

- **Claim:** Repeat audits of unchanged pages are stable under frame normalization version 3 and classifier version `3+h1`.
- **Sample:** C-2's ten pages, the same URLs (the fixed sample below):
  1. https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october and https://dev.to/kenwalger/sixty-feet-six-inches-of-october-3e00
  2. https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/ and https://dev.to/kenwalger/a-message-from-our-founder-on-the-winding-down-of-laasy-467a
  3. https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/ and https://dev.to/kenwalger/four-ways-a-test-can-lie-to-you-2ibf
  4. https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/ and https://dev.to/kenwalger/your-website-changed-did-the-ai-get-the-memo-2jgc
  5. https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing and https://dev.to/kenwalger/views-measure-views-4co7
- **Method:** as C-2: five back-to-back runs of `cernis pairs --map` over those five pairs, kenwalger.com/blog/ declared WordPress by a prefix rule, each run with a new, empty cache directory, after the Owner confirms the pages have not changed and will not be edited during the runs. The 200 and 304 counts of each run are reported.
- **Falsifier:** any page change or finding change, in any of the four consecutive diffs for any of the ten pages, whose class or cause is anything other than `CHECKER`.
- **Note:** a change classified `AUTHOR_FRAME` counts as a change event. Renaming the class does not rescue the claim; only the normalization can.

### C-2: the result's notes (2026-11-05, Session 6c)

These notes interpret the result; nothing above is reclassified by them (principle 10).

- **What was tested.** Each of the five runs fetched 73 receipts: 72 answered 200 and 1 answered 404, and none answered 304, since each run had a new, empty cache directory. Every page was read whole in every run. The runs were recorded at tips 685, 1170, 1655, 2140, and 2625, and `cernis store verify` reported the 2625 entries verified against the anchor.
- **Where the changes are.** Only the WordPress originals' `frame_sha256` moved: their article text and head fields were identical in all five runs, and so was every finding. Something in kenwalger.com's page around the article differs from request to request, outside Cernis's volatile-token rules.
- **What it is cannot be determined from what was kept.** kenwalger.com's responses carry no `ETag` or `Last-Modified`, so Cernis did not cache their bodies, and the ledger keeps hashes, never bodies. Which token changed is therefore not on record.
- **The DEV copies were stable** across all five runs, including the head fields DEV writes at render time (`head-cached-at`, `last-updated`): DEV served the same rendering throughout the runs.

### C-2: the fixed sample (2026-11-05, Session 6c, before any run)

- **The pages:** five cross-post pairs from the full audit's 21 (run `20261102T204509Z`), ten pages: the Session 6b pair, Views Measure Views (pair 11), and the four most recent others (pairs 1 to 4, newest first in DEV's listing):
  1. https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october and https://dev.to/kenwalger/sixty-feet-six-inches-of-october-3e00
  2. https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/ and https://dev.to/kenwalger/a-message-from-our-founder-on-the-winding-down-of-laasy-467a
  3. https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/ and https://dev.to/kenwalger/four-ways-a-test-can-lie-to-you-2ibf
  4. https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/ and https://dev.to/kenwalger/your-website-changed-did-the-ai-get-the-memo-2jgc
  5. https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing and https://dev.to/kenwalger/views-measure-views-4co7
- **The runs:** five, back to back, with `cernis pairs --map <a map of those five pairs>` and kenwalger.com/blog/ declared WordPress by a prefix rule, at the normal politeness settings. Each run uses a new, empty cache directory (`--cache-dir`, a supported option), so every page is fetched whole rather than revalidated; the 200 and 304 counts of each run are reported, so the result says what it tested.
- **A change event** is any page change or finding change, in any of the four consecutive diffs (1 to 2, 2 to 3, 3 to 4, and 4 to 5) for any of the ten pages, whose class or cause is anything other than `CHECKER`.
- **C-2 holds** if no change event appears, and is **falsified** otherwise.

### Proposed

| ID | Claim | Falsified if |
| --- | --- | --- |
| C-5c | Cernis can sign its ledger entries with sovereign-core keys and verify them later, using only the SDK's public API | *To be written before signing is built* |

### C-2d: the draft (2026-11-30, Session 8)

*Fixed on 2026-12-01 (Session 8b) with falsifiers (a) and (b): see "C-2d: the fixed claim" above. The draft is kept as it was written; where it differs, the fixed claim governs. Falsifier (c) was not chosen, so the body keeping it describes is not built, and Session 8b added no WordPress frame rule (section 3).*

C-2c showed that "unchanged pages" cannot be held constant across days: platforms update themselves. C-2d is therefore about what Cernis reports to someone using it, not about the pages: their findings should not move unless something real changed, and every change Cernis reports should say why.

- **Claim:** Across days, on pages the author did not edit, Cernis's findings stay stable, and every page change it reports has a shown cause.
- **Falsifiers to choose from** (the Owner picks one or more; each counts over every page and every consecutive diff):
  - **(a)** any finding change whose cause is `UNKNOWN`;
  - **(b)** any page change classified `UNCLASSIFIED`;
  - **(c)** any page change on a page whose two captures show no rendered difference other than fields Cernis normalizes.
- **Method:** C-2c's (`docs/experiments/2026-11-c2c.md`: C-2's ten pages, five runs at least 24 hours apart, a fresh cache each, explicit `--from` and `--to` in every diff), under normalization version 4 and whatever WordPress frame rule Session 8b produces, in a five-day window with no publishing and no edits to the ten pages. Reader comments are excluded as in C-2c.
- **What each would have said about C-2c** (for information; C-2c's result stands): (a) holds, since C-2c had no finding change; (b) holds, since all 40 changes were classified; (c) cannot be evaluated, since no WordPress body was kept.
- **What (c) needs.** Each change event has to be checked against the pages themselves, so the C-2d runs must keep their page bodies:
  - Every subject page's whole body, written to a git-ignored folder (for example `.cernis/bodies-c2d/`) named by its `body_sha256`, whatever the response's validators. Today the fetch cache keeps a body only when the response has an `ETag` or `Last-Modified`: DEV's do, kenwalger.com's do not, which is why C-2 and C-2c could not say what moved the WordPress frame. Pages only: never images, link targets, or robots.txt bodies.
  - No change to the ledger or the receipt: `body_sha256` already names each body, and re-hashing a kept file proves it is the body the receipt describes. About 10 pages a run at a few hundred KiB each, so tens of MiB over five runs.
  - A way to show what differs between two kept bodies after normalization (the frame tokens, the head fields, and the article text), so a person can judge each event. Session 8 did this by hand, with a scratch script over the C-2c caches' DEV bodies (section 3).
  - **A fixed meaning of "rendered difference"**, written before the first run. DEV's random SVG icon ids and `<body>` deploy markers still move the DEV frame under version 4 (section 3), and are not shown to a reader; if they count as rendered, (c) is falsified by DEV's own markup every day, whatever the WordPress rule does. The definition decides that, not the result.
  - None of this is built; Session 8 only drafts it.

C-5c is a possible future claim. Cernis's entries are unsigned for now (section 5, "The receipt ledger", decision 2), so nothing tests it yet.

C-2c was proposed here in Session 6e and is fixed above (2026-11-17, Session 7), before its first run.

C-1b was proposed here in Session 5d ("Fewer than 10% (*proposed*) of audited articles have any `AUTHOR` defect") and is fixed above (2026-12-01, Session 10), before any fetch for it: author-actionable now includes an `AUTHOR` recommendation, the unit is the pair, and the threshold is 25%. Its run follows principle 9: a small, polite sample of public cross-posts, robots.txt respected, normal pacing.

---

## 9. Relationship to Afterword

- **No Afterword code changes during the Afterword test period.** Afterword's application version is frozen at 0.2.0 by the preregistration. Integration (Afterword calling Cernis, or showing Cernis findings next to a post's comments) waits until after Afterword's reveal.
- **Cernis can be built during the test period**, because it is a separate repository and never touches Afterword's frozen code, data, or ledger.
- **Fixing your posts is fine.** If Cernis finds a bad canonical on a test-period post, fix it. Afterword measures comments, not post metadata.
- **Shared look.** Same palette and typeface family (section 11), so the two read as siblings.
- **A shared idea.** Afterword's design rule is "the model classifies, the policy decides." Cernis's is "the checks observe, the author decides." Both keep a hard line between evidence and judgment.

---

## 10. Plan of attack

Each phase is one or more numbered Claude Code sessions, with the usual CLAUDE.md, friction log, and `commit-message.txt` (no attribution lines; you commit).

| Phase | What | Done when |
| --- | --- | --- |
| 0 | Reserve the name: v0.0.1 on PyPI (prompt in section 12). Logo and BRAND.md. | `pip index versions cernis` shows 0.0.1 |
| 1 | Scaffold: repo, CLAUDE.md, tooling, `model.py` with the finding and receipt types, status rules as validators, the no-promise test, `cernis checks` | Done in Session 1. Session 1b aligns the model with draft 2. |
| 1.5 | CI on Python 3.12 to 3.14, and Trusted Publishing to PyPI | CI green on a pull request; `docs/RELEASING.md` written |
| 2 | Fetcher: httpx client, robots.txt for its own user agent, pacing, retry with backoff for 429, cache, receipts with `error_kind` | Done in Session 3. Session 3b adds the SSRF guard, the RFC 9309 matcher, and the overall request deadline. |
| 3 | Parser and snapshots, the URL comparison function, peritext checks, run assembly (including the `based_on` check), Markdown/JSON reports, synthetic HTML fixtures; evaluate sovereign-sieve | Done in Sessions 4a (parser, snapshots, URL comparison, sovereign-sieve evaluated), 4b (peritext checks, run, reports, `cernis audit`), and 4d (prefix site types, standards defects). |
| 4 | Epitext checks, including the flagship pair check; URL sources (sitemap, DEV username) | Done in Sessions 5a, 5b, and 5c: `cernis pairs` ran over the 21 most recent cross-posted articles in Session 5c. Session 5a adds the pair check, canonical and og:image resolution, `owned`, `cernis pair`, and `cernis pairs`. Session 5b adds robots access and directives, sitemaps, links, the sitemap and DEV user sources, `copies`, and `cernis pairs --from-dev-user`. |
| 5 | Ledger store, history, finding keys across runs, diff, change classification | C-2 stability runs pass. Session 6a added the whole-fetch budget and stopped at the store (C-5); Session 6b built the ledger store, `cernis runs`, `cernis history`, and `cernis store verify` on sovereign-sdk-ledger 2.0.0 (C-5b holds). Session 6c built change classification and `cernis diff`, and ran C-2: falsified (WordPress frames differ per request). Session 6e made frame normalization version 3 and `AUTHOR_FRAME`, and C-2b holds; C-2c (across days) was falsified (Session 8). |
| 6 | Fix the *proposed* numbers, run the first full audit, review every defect, evaluate C-1 to C-5 | An evaluation note, and material for an article. Session 5c fixed the numbers (section 8) and ran the first site-wide audit; Session 5d records the results of C-1 (falsified) and C-3 (holds, weakly). C-2 (falsified), C-2b (holds), and C-5 (falsified) and C-5b (holds) are recorded in Phase 5's sessions. Session 7 ran a second full audit and C-4 holds over it. Session 8 recorded C-2c (falsified), made normalization version 4 and `epi.pair.canonical` version 2, and drafted C-2d. Session 8b identified the WordPress frame's daily change (the sidebar's Calendar widget, no rule added) and fixed C-2d before any run. |

A natural first article: *Non Liquet: Building an Auditor That Admits What It Can't See.*

---

## 11. Brand

### Relationship to Afterword

Cernis uses Afterword's palette and typeface family so the two read as siblings, but its own concept, so neither copies the other's logo.

| Role | Name | Hex |
| --- | --- | --- |
| Observed, on light backgrounds | Ink | `#111111` |
| Recommendation and not determinable, on light backgrounds | Afterword Blue | `#477AA3` |
| Observed, on dark backgrounds | Paper | `#F2F2F2` |
| Recommendation and not determinable, on dark backgrounds | Afterword Blue, light | `#6B9BC3` |

Typeface: **IBM Plex Sans**, as in Afterword.

### Concept: three treatments, one shape

*Cernere* means to separate. The mark is a single shape divided into three parts, one for each status:

- **Solid** (Ink): observed. Evidence you can hold.
- **Outlined** (blue): recommendation. A shape drawn but not filled; a suggestion, not a fact.
- **Dashed** (blue): not determinable. An outline Cernis could only partly trace.

As in Afterword, where meaning is carried by posture first and color second, in Cernis **meaning is carried by line treatment first and color second.** The mark still reads in monochrome, in print, and for viewers who do not distinguish the two colors.

The same three treatments mark findings in the reports: a solid, outlined, or dashed badge beside each finding. The logo explains the tool.

### The wordmark

"Cernis" in IBM Plex Sans SemiBold, Ink (Paper on dark), set by hand in a design tool, not generated. The mark sits to its left. Unlike Afterword, the wordmark is not split into two styles; the mark carries the concept.

### Logo prompt (mark only)

Image generators garble letters and drift on precise geometry, so generate the **mark** only and set the wordmark yourself. Two directions:

**Direction A: the divided circle**

> A minimalist geometric logo mark, flat vector, centered on a pure white background. A single circle divided into three equal wedges, like a pie cut into thirds, with small, even gaps between the wedges. The top-left wedge is solid, filled in near-black (#111111). The top-right wedge is drawn as an outline only, a clean medium-weight stroke in muted steel blue (#477AA3), with an empty white interior. The bottom wedge is drawn as a dashed outline of the same weight in the same steel blue (#477AA3), with an empty white interior and evenly spaced dashes. All three wedges are the same size, with crisp edges and consistent stroke width. No gradients, no shadows, no texture, no text, no letters, no numbers. Precise, calm, scholarly, like a mark on a scientific instrument or an archival stamp. Must remain legible as a small app icon.

**Direction B: the letter C, in three arcs**

> A minimalist geometric logo mark, flat vector, centered on a pure white background. A bold, open, geometric capital letter C formed by three arc segments of equal length, separated by small, even gaps. The first arc is solid, filled in near-black (#111111). The second arc is drawn as an outline only, a clean medium-weight stroke in muted steel blue (#477AA3), with an empty white interior. The third arc is drawn as a dashed outline of the same weight in the same steel blue (#477AA3), with evenly spaced dashes. Thick, even arc width, crisp edges, generous negative space. No gradients, no shadows, no texture, no other letters, no numbers, no words. Precise, calm, scholarly, in the spirit of a mid-century typographic emblem. Must remain legible as a small app icon.

Direction B echoes Afterword's "Aw" mark, a letter carrying the concept. Direction A is simpler and survives small sizes better.

Notes:

- **A hand-drawn SVG may beat the generator.** Both directions are simple geometry. Generate a few for the feel, then have the final mark drawn as an SVG (by hand, or in a Claude Code session) so the wedges are exactly equal and the strokes exactly even.
- **Check the favicon by eye**, as BRAND.md requires for Afterword's mark. Dashes may blur at 16 pixels. If they do, the 16- and 32-pixel versions can swap the dashed part for a lighter tint or a dotted line, and BRAND.md records the exception.
- **Dark variant:** Paper (`#F2F2F2`) for the solid part, `#6B9BC3` for the other two.

Cernis gets its own BRAND.md, modeled on Afterword's: concept, colors, the line-treatment rule, variants, usage rules, and the name in prose (**Cernis**, capital C only).

### Latin, on brand

Candidates, to be checked by someone with better Latin than either of us before they go on anything permanent:

| Latin | English | Use |
| --- | --- | --- |
| *Primum cerne, deinde suade.* | First discern, then advise. | Motto: observation comes before recommendation |
| *Non liquet.* | It is not clear. | The not-determinable status, in reports |
| *Quod vidi, scripsi.* | What I saw, I wrote. | README epigraph; a play on *quod scripsi, scripsi* |
| *Absentia quoque testis.* | Absence, too, is a witness. | Epigraph for the "absence is evidence" principle |

Use them sparingly: a motto, a status name, an epigraph or two. Reports stay in plain English, with *non liquet* as the one Latin term readers will actually meet.

---

## 12. Claude Code prompt: reserve the name with v0.0.1

PyPI discourages empty placeholder packages, so this is a tiny but real package: a working CLI that reports its version and says what the project is. It does not touch Afterword and can run before the seal.

Start a fresh Claude Code session in an **empty folder** named `cernis`, and paste:

```text
Create the minimum real Python package needed to publish `cernis` v0.0.1 to
PyPI and reserve the name. This is a new, standalone project; do not touch
any other repository. Do not commit; write commit-message.txt instead, with
no AI attribution lines of any kind.

Project facts:
- Name: cernis (pronounced KER-nis, classical Latin, from cernere, "to
  discern")
- What it will be: a content discoverability auditor for published
  articles. It fetches a published article and the things around it, runs
  deterministic checks, and reports findings that distinguish what was
  observed, what is recommended, and what cannot be determined. No scores,
  no predicted outcomes.
- Author: Ken W. Alger
- License: Apache-2.0
- Repository: https://github.com/kenwalger/cernis
- Python 3.12+, managed with uv

Build:
1. Check https://pypi.org/pypi/cernis/json first. If it does not return
   404, stop and tell me; the name is no longer free.
2. git init. A src layout: src/cernis/__init__.py (with __version__ =
   "0.0.1"), src/cernis/__main__.py, src/cernis/cli.py.
3. pyproject.toml with uv's build backend (or hatchling if uv's is not
   available), name, version, description, readme, requires-python >=3.12,
   license Apache-2.0, authors, project URLs (Homepage, Repository,
   Issues), classifiers including "Development Status :: 1 - Planning",
   and a console script `cernis = cernis.cli:main`. No runtime
   dependencies.
4. The CLI uses argparse. `cernis --version` prints "cernis 0.0.1".
   `cernis` with no arguments prints one paragraph saying Cernis is in
   early development, what it will do, and the repository URL, then exits
   0.
5. README.md: the name, the pronunciation in the first lines, the motto
   "Primum cerne, deinde suade. (First discern, then advise.)", a short
   description, a "Status: early development, nothing usable yet" line,
   and the license.
6. LICENSE (full Apache-2.0 text, copyright 2026 Ken W. Alger), a Python
   .gitignore (include dist/ and .env), and a minimal CHANGELOG.md with a
   0.0.1 entry.
7. Dev tooling, matching my other projects: ruff, mypy --strict, pytest,
   pydoclint, Sphinx-style docstrings, type hints throughout. Two or three
   tests for the CLI (version output, the no-argument message, exit code).
8. Run the full check list (ruff, mypy, pytest), then `uv build`, and
   confirm dist/ contains one sdist and one wheel. Inspect the wheel's
   METADATA and confirm the name, version, license, and URLs.
9. Do NOT publish. Print the publishing steps for me (below) and stop.

Never read or print any .env file or token.
```

### Publishing it yourself (PowerShell)

1. **Create a PyPI API token.** Log in to pypi.org, then Account settings, API tokens, Add API token. For a first upload the scope must be **"Entire account"**, because a project-scoped token can only be created once the project exists.
2. **Optional rehearsal on TestPyPI** (needs a separate account and token at test.pypi.org):

   ```powershell
   $env:UV_PUBLISH_TOKEN = "<your TestPyPI token>"
   uv publish --publish-url https://test.pypi.org/legacy/
   ```

3. **Publish for real:**

   ```powershell
   $env:UV_PUBLISH_TOKEN = "<your PyPI token>"
   uv publish
   Remove-Item Env:UV_PUBLISH_TOKEN
   ```

4. **Check it:** open https://pypi.org/project/cernis/ and confirm 0.0.1 is there.
5. **Tighten up afterward:** delete the account-wide token, and for future releases either create a token scoped to `cernis` only or set up Trusted Publishing from a GitHub Actions workflow, which needs no stored token at all.
6. Create the `kenwalger/cernis` repository on GitHub, review `git status`, commit with `commit-message.txt`, and push.

---

## 13. Open questions

1. **sovereign-sieve's fit** for HTML and metadata extraction. Decided in Phase 3.
2. **Which named AI crawlers** `epi.robots.access` reports on, and how that list is versioned as new crawlers appear. Probably a data file with its own version, so a list update shows up as a `CHECKER` change.
3. **Where the original/copy pairing comes from.** A hand-written map file for the MVP; later, perhaps derived from each DEV post's declared canonical and the WordPress sitemap.
4. **Whether to read DEV's public API** for the list of articles, or only the HTML pages. The public listing needs no key, but it is another dependency on DEV's behavior.
5. **The *proposed* numbers in section 8**, fixed and dated before the first full audit.
6. **A Latin check** on the motto and epigraphs before they go on anything permanent.
7. **The reason code for "no article body found"** (recorded 2026-12-02, Session 14; for 0.3.0). `peri.dates`, `peri.content.served`, and `epi.links.resolve` report `AMBIGUOUS` when a page has no `<article>`, `<main>`, or h-entry at all. Nothing is ambiguous there: no body was found. A better code, or a new one, is a check change and needs version bumps (and, for a new code, an ADR-001 amendment).
8. **Pages that aren't articles** (recorded 2026-12-02, Session 14). Whether Cernis should ever decide that a page is not an article, and on what published basis. Not before there is a standard to rest it on; until then every report says once that each URL is audited as an article (section 7, "The report fixes").