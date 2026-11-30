# Session 8: C-2c recorded, normalization version 4, the same-article rule, C-2d drafted

**Date:** 2026-11-30
**Phase:** 6 (DESIGN.md section 10)
**Version:** 0.1.0.dev0 (unchanged; not built for release, not published)

This session recorded claim C-2c's result, **falsified**, exactly as the Owner's runs observed it, then made the two changes C-2c and the second full audit called for: normalization version 4 (DEV's render timestamps, decision 1) and `epi.pair.canonical` version 2 (the same-article rule, decision 2). It drafted claim C-2d (decision 3) without fixing it.

No real network request was made. The session read local, git-ignored files only: the C-2c diff reports and the Session 7 full audit report in `reports/`, and the C-2c runs' fetch caches in `.cernis/`. Nothing from them was copied into the repository; every new fixture is hand-written.

## Done

### Step 1: C-2c's result (DESIGN.md section 8)

- The results table's C-2c row now says **Falsified** (2026-11-21, recorded in Session 8): 40 of 40 page diffs changed, 0 finding changes, 0 reader-comment exclusions, with the five counted run ids and a link to `docs/experiments/2026-11-c2c.md`.
- A new subsection, "C-2c: the result", has what was tested, the events by page group and pair of runs, and the interpretation, in notes only.
- The counts were checked against the 40 diff files in `reports/` before they were written: every DEV diff is `PLATFORM_RENDERING` with `head-cached-at` and `last-updated` (and, in runs 4 to 5, `comment-textarea-script`); every WordPress diff is `AUTHOR_FRAME`, with `generator` 7.1.4 to 7.1.5 in runs 2 to 3 and the frame alone otherwise; each diff has "Finding changes (0)".
- Nothing is reclassified. The section says so, and that Session 8's two version changes apply to none of C-2c's runs.

### Step 2: normalization version 4 (decision 1)

**What changed.**

- `Extractor` has `unhashed_head_fields`, a set of head field names. Only `dev.article` names any: `meta:name:head-cached-at` and `meta:name:last-updated` (`DEV_RENDER_TIMESTAMPS`, `src/cernis/parse/extractors.py`).
- `build_snapshot` splits the page's head fields: those names go to the snapshot's new `unhashed_head_fields`, every other field to `head_fields`, which `head_sha256` is still the hash of.
- **Kept, not dropped.** It was simple: one optional field on `Snapshot` (default empty), validated like `head_fields` (sorted string pairs), with one extra rule, that no name in it is also a hashed head field. It appears in the JSON report's snapshots and so in ledger entries. Adding a field needs no report format or entry schema version (both modules say so). The diff ignores it, since history compares `head_fields`.
- **The frame needed it too.** The two fields are `meta` tags, which the frame always left out. But DEV repeats `last-updated` as the `data-updated-at` attribute of `section#comments`, which the C-2c caches show in every DEV render. So, on DEV only, an attribute value in the frame that is exactly one of the two fields' values becomes `~`. The rule matches the fields' own values, not an attribute name, so it names nothing beyond these two fields.
- **The reason is in DESIGN.md section 3**: the fields state when DEV rendered the page, not what it says or how it is built; they change on every cache refresh with nothing about the page changing; C-2c exposed them; the rule names only these two fields, and only on DEV.
- **Versions.** `NORMALIZATION_VERSION` 4; `dev.article` version 2. Snapshots read `dev.article 2+n4`, `wordpress.entry 2+n4`, `generic 1+n4`. The pinned hashes of `dev-article.html` are unchanged (it has neither field) and now say so; a new pin covers `dev-render-a.html`. The golden reports were regenerated with `CERNIS_UPDATE_GOLDEN=1`; their diff was read: extractor versions and the new empty `unhashed_head_fields`, nothing else.

**What still moves the DEV frame.** The prompt asked for what synthetic fixtures can show. The fixtures can show only what they are written to contain, so the session also compared the real DEV renders in the five C-2c caches (DEV's responses carry an `ETag`, so their bodies were cached), with a scratch script that diffs `_frame_tokens` between consecutive runs. Over all 20 DEV page pairs, under version 3:

| Difference | Where | In how many of the 20 pairs |
|---|---|---|
| `data-updated-at` on `section#comments`, equal to `last-updated` | the comments section | 20 (normalized by version 4) |
| Random ids on inline SVG icons: `aria-labelledby` and the matching `<title id>`, new on every render | icons throughout | 20 |
| `<body>`'s deploy markers: `data-deployed-at`, `data-latest-commit-id`, `data-style-fingerprint` | `<body>` | 20 (DEV deployed between every two runs) |
| Sidebar content: a "more from" list, tag links, another member's profile text | sidebars | some pairs |

No rule was added for the last three: the step names two fields only. So under version 4, two renders of an unchanged DEV page still differ in `frame_sha256`. That matters for C-2d's falsifier (c), and DESIGN.md says so.

One sidebar change (runs 1 to 2, DEV) added "Do You Need an AI Review Panel?" to the "more from" list. That post is already in Session 7's full audit, which started ten minutes after run 1, so it is consistent with the post published on the morning of November 17, before run 1, which C-2c's conditions put outside the window. It is noted here, not counted or reclassified.

**Tests** (`tests/test_parse_snapshot.py`, fixtures `tests/fixtures/dev-render-a.html` and `dev-render-b.html`):

- two DEV renders differing only in the two fields (in the head and in `data-updated-at`) have the same content, head, and frame hashes; **failed first** (`{'frame', 'head'} != set()`);
- the two fields are on the snapshot as `unhashed_head_fields`, not in `head_fields`;
- a change to the description, `og:title`, the canonical, or `comment-textarea-script` still moves `head_sha256`;
- a `data-updated-at` that is not a render timestamp's value still moves the frame;
- on a page declared WordPress, the same two `meta` tags are ordinary head fields and move both hashes;
- malformed `unhashed_head_fields` (unsorted, a short pair, a list, a name also hashed) are refused.

### Step 3: the same-article rule (decision 2)

**The rule** (`src/cernis/checks/epitext.py`; DESIGN.md sections 3 and 4). A side of the pair check whose answer rests on a redirect gets one more test before it counts:

- **When a side rests on a redirect:** its comparison is `EQUIVALENT` by redirect; or, for the copy, its canonical matched the declared original and the declared original itself redirected. The second case is the November 17 false negative: `--from-dev-user` takes the DEV canonical as the original, so the copy's canonical is identical to the original by construction, and only the original's own fetch shows the redirect. Covering it inside the pair check covers every path that builds pairs (`--from-dev-user`, `pairs --map`, `cernis pair`).
- **The landing page** is always the page Cernis read as the original: the redirect joins the canonical to the original's URL in either direction, and the original is fetched following redirects.
- **Titles:** `og:title` first (`property=` before `name=`), else `<title>`; Unicode NFC and whitespace; case-folding; DEV's " - DEV Community" removed (`PLATFORM_TITLE_SUFFIXES`, a fixed list of one).
- **Same title:** the answer is unchanged, with the two titles and the redirect chain added to the evidence. **Different:** a defect, actor `AUTHOR`, whose summary names both titles; evidence is both pages' title tags and the redirect receipt. **A missing title:** `NOT_DETERMINABLE` (`AMBIGUOUS`), with the question "Whether the copy's canonical URL leads to the same article as the copy" (for the original's side, "Whether the original's URL leads to the same article as the copy"). An unreadable copy gives the original's side the copy's own reason code, since its title is unknown rather than ambiguous.
- `compare_urls` is unchanged. DESIGN.md section 3 lists the other checks that use it, as before.

**Recommendations.** The old copy templates would have told the author to set the canonical to the very URL it already names. Three templates were added, all pair-only (`AUTHOR`), all through the no-promise test: `set-copy-canonical-same-article` and `set-dev-canonical-url-same-article` ("Set canonical_url in the copy's DEV front matter to the URL of the article titled ..."), and `correct-original-url` for the original's side. A pair finding from the rule is recognized by its evidence location (`LANDING`, "the page the redirect lands on"); `audit` passes the two titles and the landing URL (`Landing`).

**Version.** `epi.pair.canonical` 2, with the reason in the registry and in DESIGN.md section 4.

**Why og:title first, checked against the real data.** The Session 7 report shows WordPress's `<title>` adds " – Blog of Ken W. Alger" while both sites' `og:title` is the article title alone, and five of its six WordPress redirects only add a trailing slash. The rule will run on those pairs, so a `<title>`-only comparison would have reported false defects there.

**Tests** (`tests/test_checks_epitext.py`, `tests/test_sources.py`), each written before the code:

| Test | Failed first with |
|---|---|
| `test_a_canonical_that_redirects_to_a_different_article_is_a_defect` (map path: the declared original has a stray `/A` and redirects to another article) | the copy side: `defect` `False`, expected `True` |
| `test_pairs_from_dev_user_catches_a_canonical_leading_to_another_article` (end to end through `cernis pairs --from-dev-user`) | `assert False is True` on the copy's `defect` |
| `test_a_canonical_that_redirects_to_the_same_article_stays_equivalent` (an old slug redirecting to the original) | no title evidence (the summary was already right) |
| `test_a_missing_title_leaves_the_same_article_question_open` | `OBSERVED`, expected `NOT_DETERMINABLE` (`AMBIGUOUS`) |
| `test_the_dev_suffix_and_case_do_not_make_a_different_article` | no `<title>` evidence |

Two guard tests were updated on purpose: the registry's version map (`epi.pair.canonical` 2) and the list of templates unreachable with `UNKNOWN` (the three new pair templates).

### Step 4: C-2d drafted (decision 3)

C-2d is in DESIGN.md section 8 under **Proposed**, dated 2026-11-30, not fixed: the claim as the prompt gave it, falsifiers (a), (b), and (c) for the Owner to choose from, C-2c's method under normalization version 4 and Session 8b's WordPress rule, and what each falsifier would have said about C-2c. For (c), it says what would be needed without building it: every subject page's body kept per run in a git-ignored folder named by `body_sha256`, whatever the validators (the cache keeps a body only with an `ETag` or `Last-Modified`, which kenwalger.com does not send); no ledger change; a way to show the normalized difference between two kept bodies; and a definition of "rendered difference" fixed before the first run, since DEV's SVG ids and deploy markers would otherwise falsify (c) every day.

## Decisions

1. **The render timestamps are kept on the snapshot**, in `unhashed_head_fields`, not dropped: the model cost was one optional field.
2. **The frame rule for the timestamps matches values, not attribute names**: an attribute equal to one of the two fields' values is replaced, so the rule stays tied to those two fields.
3. **One wrong canonical is one defect** (the Owner's ruling, later in this session). The same-article rule runs on both sides wherever a redirect is relied on. But when the declared original itself redirected to a different article and the copy's side is already a defect, the original's side is an `OBSERVED` fact, not a defect: it has the same evidence (both title tags and the redirect receipt), names the redirect and both titles, and ends "The defect is reported once, on the copy's side." It gets no recommendation. When the copy's side is not a defect (the original's own canonical reaches it through a redirect, but the copy names the original exactly), the original's side keeps the defect and the `correct-original-url` recommendation. This stays within `epi.pair.canonical` version 2, since that version was never committed. As first built, the November 17 case gave two defects; it now gives one, and a test checks it both in the pair check and in the run summary's count for the copy.
4. **The copy's side also runs the rule when the declared original itself redirected**, so a copy that agrees with its declared original cannot pass when that original leads elsewhere.
5. **A retitled copy is a known cost.** A copy whose title differs on purpose, and whose canonical reaches the original through a redirect, is reported as a different article. DESIGN.md section 3 says so.

## Checks

Test count: **1510 before, 1541 after** (31 new, counting each parametrized case: 18 in the first pass, 2 for the one-defect ruling, 11 from the audit).

All six checks pass in both shells, Git Bash (Claude Code's) and Windows PowerShell 5.1: `ruff check`, `ruff format --check`, `mypy --strict` (89 source files), `pydoclint src tests`, `pytest` (1541 passed, project venv on Python 3.14), and `uv run --isolated --python 3.12 pytest` (1541 passed).

The AQG construction checker could not run: this machine does not permit symbolic links (`ln -s`: "Operation not permitted"), and the checker refuses a copied `.aqg/current_ledger.md`. The ledger (`.aqg/code-construction/session-08.md`, git-ignored) records it as a skipped check, with the reason.

## Deferred

- **The WordPress frame** (Session 8b): what moves kenwalger.com's frame between days is still unidentified, since its bodies are not cached.
- **DEV frame differences beyond the two fields** (SVG ids, deploy markers, sidebars): reported in DESIGN.md section 3, no rule added.
- **C-2d's falsifiers and the body-keeping (c) needs:** the Owner's choice, then a session to fix C-2d (and build body keeping if (c) is chosen) before any run.

## Audit

**`aud_uimSrrNKFR`, mode `standard`**, approved by the Owner after the one-defect ruling. The artifact was the real `git diff` of `src/` and `tests/` (code, golden files, tests, fixture README) plus `tests/fixtures/dev-render-a.html` in full. To save space, `dev-render-b.html` was sent as an exact statement of its three differences from `-a`, not as the file; two voices flagged that (below). Three voices, OpenAI, Kimi, and Claude, returned 16 findings in all. A "billing skipped" note for Kimi concerned cost accounting only; its findings are in the result.

Facts checked before deciding:
- `compare_urls` returns `reasons=("redirect",)` and nothing else for a redirect: normalization equivalence returns earlier, and never says "redirect" (`src/cernis/urls.py:385-391`).
- The pair check has always used `AUTHOR` for an unreadable copy (`epitext.py` `pair_canonical`, before this session).
- `git diff --no-index` shows the two render fixtures differ in exactly three lines.

| Finding(s) | Decision | Why, and what changed |
|---|---|---|
| OpenAI f2, Claude f1: any copy defect suppressed the original's same-article defect | **Accepted** | Real: a copy with no canonical made the original's side say "reported once, on the copy's side" about a defect the copy's side never named. The original's side now defers only to a copy defect from the same rule (its evidence names the landing page), and names that finding's id. Test `test_an_unrelated_copy_defect_does_not_hide_the_originals` failed first (`defect` `False`). |
| OpenAI f3: the copy summary and rationales could say a URL "leads through a redirect" to itself | **Accepted** | Real when the copy names the landing URL and the declared original redirects to it. The summary now gives the redirect's own hops and receipt; the two copy templates say "the page Cernis reached for it through a redirect". Test `test_the_copy_summary_names_the_redirect_it_relied_on` failed first. |
| OpenAI f5: a title that is only " - DEV Community" was compared as a title | **Accepted** | Real: whitespace normalization removed the suffix's leading space, so it never matched. `title_key` now reduces a suffix-only title to empty, and `article_title` skips such a title like an empty one. Tests `test_title_key` (suffix-only cases) and `test_a_title_that_is_only_the_platform_suffix_is_no_title` failed first. |
| OpenAI f7, Kimi f3, Claude f6: untested branches | **Accepted in part** | Added: the unreadable copy's reason code on the original's side, a same-title trailing-slash redirect (no defect), `title_key` units (suffix, whitespace, case-folding with `ß`, NFC), and the unrelated-defect case. Not added: tests for reason combinations that cannot occur (below), and `name=` versus `property=` `og:title` preference, which `og_image_url` already follows the same way. |
| Kimi f1 and f2, Claude f2: `reasons == ("redirect",)` misses redirects combined with another normalization | **Rejected** | `compare_urls` never combines them (fact above), so no such comparison exists to miss. The receipt lookup's `next()` cannot fail either: `receipt_id` was found by searching the same receipt list. |
| OpenAI f1: canonical tag order changes the result | **Rejected** | The pair check has used the first canonical since version 1 (documented), and order changes the result only when the declared original is itself a different article reached without a redirect. The rule is about redirects relied on, so the order a page writes its own tags in is the page's data, not a defect in the rule. |
| OpenAI f4: timestamp masking compares normalized values and skips empty ones | **Rejected** | Both sides are normalized the same way (`normalize_text`), as every frame value is. Skipping empty values is deliberate, so an empty timestamp cannot mask every empty attribute. |
| OpenAI f6, and Claude's audit limits: `dev-render-b.html` given as a description | **Rejected, artifact limit** | The real file exists, and differs from `-a` only in the three stated lines (`git diff --no-index`). The pinned hashes and the equal-hash test pass on the real files. The shortcut was a mistake in the artifact; recorded here. |
| Claude f3: comparing exact titles gives false defects on retitled copies or `<title>`-only landings | **Rejected, Owner's design** | The title rule is the Owner's decision 2, and DESIGN.md section 3 names this trade-off. `og:title` comes first for exactly this reason: the real pages' `og:title` matches across sites. |
| Claude f4: an unreadable copy withholds the original's answer, with actor `AUTHOR` | **Rejected** | The rule needs the copy's title, so withholding it is the honest answer, with the copy's own reason code. `AUTHOR` matches every pair finding since version 1. |
| Claude f5: `correct-original-url` may blame a correct declaration; `assert` and bare `next()` | **Rejected** | That template is reached only when the declared original is a different article from the copy, so the declaration (or the copy) is wrong either way, and the text says what was found, not who erred. `assert isinstance(...)` narrowing is the module's existing pattern (`_status_evidence`), and `next()` cannot fail (above). |

**Count:** 16 findings; **6 accepted** (OpenAI f2, f3, f5, f7; Claude f1; Kimi f3) plus Claude f6 in part, and **9 rejected** (OpenAI f1, f4, f6; Kimi f1, f2; Claude f2, f3, f4, f5). The accepted fixes stay within `epi.pair.canonical` version 2, which was never committed.
