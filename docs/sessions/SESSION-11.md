# Session 11: platform plugins, the assumed default, and article bodies on unfamiliar sites

**Date:** 2026-12-01
**Phase:** 6 (DESIGN.md section 10)
**Version:** 0.1.0.dev0 (unchanged; not built for release, not published)

Session 10's C-1b showed that, run as a stranger would run it, Cernis reported nothing actionable on 25 of 25 other authors' originals: every unrecognized page had no site type, so every actor was `UNKNOWN`, and the generic extractor found no body (72 of 117 not-determinable findings). This session makes platforms pluggable, adds built-in platforms with their sources, makes an unrecognized site `owned`, assumed (stated once per site), and gives the generic extractor a body rule from the HTML standard and microformats.

No real audit was made. Network requests were for documentation only: the HTML Living Standard, microformats h-entry, each platform's documentation, WordPress's developer reference, and Ghost's source on GitHub (all read 2026-12-01, cited in DESIGN.md section 3). The Step 5 information run waits for the Owner.

## Step 1: the plugin interface

`src/cernis/platforms/`:

- `base.py`: the `Platform` protocol (`id`, `version`, `match(url, page) -> PlatformMatch | None`; optional `site_type` and `head_fields`), `PlatformMatch` (site type, signal `host` or `page`, evidence, optional extractor), `PageSignals` (URL, host, every `generator` meta, every `link`/`script`/`img` URL, and the parsed tree), and `page_signals`.
- `registry.py`: `load_platforms` (built-ins, then entry points of the `cernis.platforms` group sorted by id; an entry point may name an instance or a no-argument class) and `Platforms.resolve`, the selection order. A plugin that raises while loading, is not a platform, repeats an id, or defines a site type or controls that do not load, is skipped; one that raises while matching, or answers with the wrong type, counts as no match for that page. Every skip is a `PlatformSkip` in the run (id, stage, error type, count), in the Markdown header and the JSON's `platform_skips`. When two platforms match in one step, the first is used and the others are recorded in `PlatformRef.others`.
- **Site types plugins define.** `SiteType` was a closed `StrEnum`; it is now an open, interned `str` type (`SiteType.define` for a plugin's name; built-ins `dev`, `wordpress`, `owned`, `hosted`; iterating it gives the built-ins, so `--site-type` and the pair map accept only those). Every existing check's site-dependent rule already falls back to `UNKNOWN` for a type it does not name, so a plugin type needs no code anywhere else. A plugin's `head_fields` are parsed like a `head_fields.toml` section (`site_control`, factored out of `load_head_fields`) and registered for its type only (`register_site_controls`, which refuses a built-in name). Chosen over threading a platform through every actor function: one change in one class, rather than in 34 signatures.
- **Recording.** `ExtractorSelection` gains `detected` and `assumed` (`generic` stays for stored snapshots). Snapshots gain `site_type` and `platform` (id, version, signal, evidence, others); runs gain `sites` (one `SiteRecord` per origin, site type, selection, and platform) and `platform_skips`. Both reports and the stored run record carry them. History reads a snapshot's own `site_type` (history version 4), and the same platform at a different version between two snapshots is a `CHECKER` reason (narrowed by the audit, below: a different platform, or the evidence alone, is the page's).
- `docs/PLATFORMS.md`: how to write and install a plugin, with a complete example (`pyproject.toml` entry point and a class with its own site type, controls, and extractor), what `match` receives, versions, and failures. `tests/test_platforms.py` loads the example from the document and runs it. The README links to it.

## Step 2: the built-in platforms

Twelve, in order, each a `Platform` registered like a plugin (`src/cernis/platforms/builtin.py`), each with its source and read date in DESIGN.md section 3's table:

- `owned`, by host: GitHub Pages (`*.github.io`), GitLab Pages (`*.gitlab.io`), Netlify (`*.netlify.app`), Vercel (`*.vercel.app`), Cloudflare Pages (`*.pages.dev`).
- `hosted`, by host: Medium (`medium.com` and subdomains), Hashnode (`*.hashnode.dev`), Substack (`*.substack.com`); and by host or generator: Ghost (`*.ghost.io`, or `Ghost <version>`), WordPress.com (`*.wordpress.com`, or `WordPress.com`), Blogger (`*.blogspot.com`, or `blogger`).
- `wordpress`, by page: self-hosted WordPress, a `generator` starting `WordPress` (not `WordPress.com`), else an asset under `/wp-content/` on the page's own host.

**Sources, honestly graded.** The HTML standard, microformats, GitHub, GitLab, Netlify, Vercel, Cloudflare, WordPress's developer reference, WordPress.com's support page, and Ghost's help and source code were read directly. Three help pages could not be fetched (Medium's answered 403, Substack's 403, Hashnode's host did not resolve) and were read through a search engine's summary; Blogger's help page was fetched but did not show the sentence, which came from a search summary. The generators `WordPress.com` and `blogger` are documented by neither company: they rest on published markup and a fingerprinting tool's rule, seen in search results. DESIGN.md marks each of these "read secondhand" or "secondary". The Ghost generator line is quoted from Ghost's source (`ghost/core/frontend/helpers/ghost_head.js`, commit `3021209`, 2026-11-19).

**Self-hosted Ghost** is `hosted`, control `UNKNOWN`, with the reason in the evidence and in DESIGN.md: its generator is the same as Ghost(Pro)'s, and nothing in the page tells them apart.

## Step 3: owned, assumed

A page nothing recognizes is `owned`, selection `assumed`. The Markdown header lists every site with how it was typed and gives the assumption in the words of the prompt once per site; the JSON's `sites` has `"assumed": true` and the same note. Findings keep `AUTHOR`. The decision and its reason are in DESIGN.md section 3: principle 9 makes an unrecognized site most often the auditor's own, and repeating the assumption on every finding would bury the findings. Its cost is stated there too: a hosted publication on a custom domain that no platform recognizes is assumed owned. A page that cannot be fetched keeps what the pre-fetch steps gave (`owned`, assumed if nothing), so its fetch failure is `AUTHOR`, as on a declared owned site.

## Step 4: the body rule

`generic` version 2 (`unfamiliar_body`): exactly one `<article>`, else exactly one `<main>` without `hidden`, else exactly one `h-entry` with exactly one `e-content`, else no body with the reason (none found, or the counts of candidates). Direct-child `nav`, `aside`, `header`, and `footer` are left out of the text and links (`Extractor.exclude_children`). A missing body is now `AMBIGUOUS` with the reason, since the generic extractor looks (`Extractor.searches`); it was `REQUIRES_EXTERNAL_DATA`.

**Versions:** `generic` 2; every implemented check but `epi.pair.canonical` up one (listed in DESIGN.md section 3); `head_fields.toml` 2 (the `hosted` section); history 4; classifier `4+h2`. `epi.pair.canonical` stays at 2: its findings are `AUTHOR` on any site, and it reads titles, not the body.

## Tests

**1,671 before, 1,768 after** (97 new; 1,735 before the Owner's hosted-body decision and the audit, 1,757 before itch.io and the redirect carry-over). All six checks pass in Git Bash and in PowerShell, `--python 3.12` included.

- **Failed first, on behavior:** the 10 body-rule tests (generic version 1 against the new tests: no body, version 1), then, against a stub `platforms` package with the real types that loaded nothing and never matched, 28 platform tests and 4 report tests (32 in all), before the real registry and built-ins were written. Two history tests (a platform version change is `CHECKER`; a recorded site type is used) failed when run against HEAD's history code, and pass now.
- **Not seen failing:** the `hosted` controls test (an undescribed type was already `UNKNOWN` at HEAD, so no behavior changed); the evidence-only history test (a guard); the two malformed-plugin tests and the documented-example test, written after the code they cover in the same step.
- **Changed on purpose** (expectations moved with the behavior, each read): versions in `test_registry.py`, `test_robots_access.py`, `test_checks_peritext.py`, `test_reports.py`, `test_cli.py`; selections in `test_model.py`, `test_parse_extractors.py`, `test_parse_snapshot.py`; the generic extractor now finding bodies in `test_checks_epitext.py`, `test_checks_geo.py` (the generic fixture's `<main>`: 57 words, counted independently with a regex over the fixture), and `test_links.py` (a page with no candidate is `AMBIGUOUS`; one with an `<article>` has its links checked); history in `test_history_classify.py` and `test_cli_diff.py` (an owned page with a body: a template edit is `AUTHOR_FRAME`, a title change `AUTHOR_METADATA`; the legacy-record test keeps `generic` by dropping `site_type`); the undeclared WordPress fixture is now detected by its generator. Goldens regenerated and read: versions, the header's Sites lines, and the new JSON fields; no finding changed.
- One test expectation of mine was corrected before the code passed: the furniture test expected "cites." but the text normalization puts a space before punctuation after an inline element; the test text was changed so it tests exclusion only.

## Step 5: the information run (stranger's view)

After the audit's fixes, at the Owner's direction: run **`20261202T001757Z-704548`**, `cernis pairs --map reports\c1b-map-stranger.toml` (Session 10's sample map with no site types), a fresh cache, its own store (`.cernis\c1b-stranger-store`, `VERIFIED`), the normal limits, once. 663 receipts, 2,700 findings. Aggregates only, in `docs/experiments/2026-12-c1b.md`, "Session 11"; per-pair details in the git-ignored `reports\c1b-stranger-results.md`. C-1b's recorded result does not change.

- **Pairs with an author-actionable finding: 16 of 25 (64%)**, against 0 of 25 in Session 10's stranger's view and 13 of 25 under amendment 1. One of the 16 is the itch.io pair, assumed `owned` because no built-in recognizes itch.io, so its template's missing Open Graph tags count as the author's: without it, 15 of 25.
- **How the originals were typed:** of 20 own domains, 18 assumed `owned`, 1 self-hosted WordPress and 1 Ghost detected by page signal; GitHub Pages, Netlify, and Medium detected by host; the Vercel original was detected by host before the fetch but redirected to its own domain and was assumed `owned` after it; itch.io assumed `owned`.
- **`NOT_DETERMINABLE` on the originals:** 63 of 1,426 (4%), against 95 of 1,160 (8%) in Session 10; `REQUIRES_EXTERNAL_DATA` (72 in Session 10) is gone. What remains: body links refused by their sites' robots.txt, limits, three pages with no single body candidate, and Medium's 403.
- **Found:** the Vercel original now redirects to the author's own domain, where the title differs slightly from the copy's, so the pair check reports the copy's canonical as leading to a different article (a real change since Session 10, reported as found).

## The Owner's further decisions: itch.io, and a host match through a redirect

- **itch.io** is a built-in `hosted` platform (`itch-io`, version 1, a subdomain of `itch.io`). Source, read 2026-12-02: itch.io's "Designing your page" (https://itch.io/docs/creators/design), where a creator edits colors, fonts, images, and layout inside itch.io's theme editor, so itch.io writes the template. That a creator's address is `username.itch.io` rests on itch.io's update "Change your username/URL" (2016-09-07, which ties username and URL) and on a search engine's summary of itch.io's pages, so DESIGN.md marks it read secondhand; itch.io's creator FAQ and getting-started pages, fetched, do not state it.
- **A host match is carried through a redirect.** When the requested URL matched a platform by host and the page answered at another host, the final URL's host and the final page's signals are asked first; if neither matches, the requested URL's platform is kept for the final page (`detected`), with the evidence "matched by host on the requested URL, then redirected to the final host (<requested host> to <final host>)", followed by the original evidence (`registry._carried`).
- **Versions:** results change only for pages on `*.itch.io` and for pages that redirected away from a platform's host, and no check's logic changed. So instead of moving every check again, the built-in platforms and the selection rules got a version of their own, `PLATFORMS_VERSION` 2 (`cernis.platforms.builtin`), now part of the classifier version: `4+h2+p2` (`classifier_version`, and the diff's own). A diff across the change is therefore `CHECKER`, for pages and findings alike, as history already treats a classifier change.
- **Tests:** `tests/test_platform_redirects.py`, 11. Failed first, on behavior: the itch.io match, the carry-over for an owned static host (Vercel) and for a hosted platform (Substack), the carry-over through a real redirect in a run (head findings `UNKNOWN`), and the classifier version's `+p2` (5). Passed already, as guards: itch.io itself and look-alikes not detected (3), a page signal on the final page winning, a host match on the final URL winning, and nothing to carry from an unrecognized requested URL. Changed on purpose: the three tests that pin the classifier version (`test_history_fields.py`, `test_history_classify.py`, `test_cli_diff.py`).
- **The stranger's view, derived from the same run (not a second one):** the itch.io pair's only author-actionable findings were itch.io's template's missing Open Graph tags, `UNKNOWN` on a hosted page, so **15 of 25 (60%)**; the Vercel pair is unchanged, since the carried match keeps it `owned`. `docs/experiments/2026-12-c1b.md` gives both numbers.

## Decisions

1. `SiteType` became an open, interned type, so plugins can define site types without touching any check (above).
2. Option A: `owned`, assumed, stated once per site (DESIGN.md section 3).
3. A missing body on an unfamiliar site is `AMBIGUOUS` with the rule's reason, not `REQUIRES_EXTERNAL_DATA`.
4. History reads a snapshot's own site type; an assumed owned page's frame change is `AUTHOR_FRAME`.
5. Sources that could only be read secondhand are used and labeled as such, not dropped; the Owner may prefer to drop them.

## Deferred

- **Hosted platforms on custom domains** (Medium, Hashnode, Substack): no documented page signal, so they are assumed `owned`.
- **`*.wpcomstaging.com`** (WordPress.com's address for plugin-enabled sites): not matched.
- ~~The article body's actor on `hosted` pages~~: decided by the Owner, below.
- **Extractors for hosted platforms** (for example, WordPress.com themes' `.entry-content`): they use the body rule.
- ~~An itch.io platform~~ and ~~a host match through a redirect~~: decided by the Owner, below.

## The Owner's decision: a hosted page's body is the author's

On `hosted` pages, findings about the extracted article body are `AUTHOR`, as on DEV, because the words are the author's: `epi.links.resolve` (every finding), `peri.content.served`, and `peri.dates`' `<time>` elements in the body. Head and template findings stay `UNKNOWN`. `body_actor` moved to `checks/peritext.py` (beside `actor_for`) and names `hosted`; `links.py` uses it instead of `epi_actor`; `served_actor` gives `AUTHOR` on hosted (it stays `PLATFORM` on DEV, where it is how DEV serves the page). Versions moved only where actors change: `peri.dates` 3, `peri.content.served` 3, `epi.links.resolve` 4. Test first: `test_on_a_hosted_page_body_findings_are_the_authors_and_the_rest_unknown` (a Hashnode-hosted synthetic page) failed on behavior (the body findings were `UNKNOWN`), then passed. Goldens: versions only.

## Audit

**`aud_vWg8iLHbi7`, mode `standard`**, run at the Owner's direction. The artifact was real code, 86 KB: `src/cernis/platforms/` whole; the diffs of `parse/extractors.py`, `audit.py`, `checks/peritext.py`, `checks/geo.py`, `checks/links.py`, and `history/classify.py`; and `tests/test_platforms.py` and `tests/test_unfamiliar_body.py`. **Stated plainly:** to fit the artifact, the docstrings of test helpers and of some functions in the diffs were left out (every code line is verbatim), and the artifact still labeled the test files "whole"; the version-bump, model, report, store, and `history/fields.py` diffs were left out and named as left out in the context. Three voices: Voice 1 (OpenAI gpt-6.2-sol) 8 findings, Voice 2 (Kimi k2.7-code) 1, Voice 3 (Claude sonnet-5-5) 10; all three `has-serious-issues`. A "billing skipped" note for Kimi concerned cost accounting only.

**Facts checked before deciding:** `LexborNode.iter()` yields direct children only (`['p', 'blockquote', 'footer']` for an article whose blockquote holds a footer); `tree.css("link[href], script[src], img[src]")` returns elements in document order; `PlatformMatch(signal="host")` is accepted by the dataclass, so the crash path was real.

| Finding(s) | Decision | Why, and what changed |
|---|---|---|
| V1 f1, V3 f1: a malformed match (a `str` signal, blank or non-text evidence, a non-`Extractor` extractor, a page signal before the fetch) crashes outside the guard; plugin metadata read again; the entry-point read unguarded | **Accepted** | Every field is checked inside the boundary (`_malformed`); the `PlatformRef` is built inside it; id and version are read once at load (`_Entry`); reading the entry points is guarded and a failure is a skip named `cernis.platforms` |
| V1 f2 (and V3 f1's extractor part): a plugin extractor that raises aborts the run | **Accepted** | `_read_body` in `audit.py` falls back to the site type's built-in extractor and records a skip at the new stage `extract` (model) |
| V1 f3: a matcher can change the tree used for extraction | **Accepted in part** | Matchers get their own parse; extraction uses another. Plugins still share theirs (stated in `docs/PLATFORMS.md`) |
| V1 f4, V3 f6: duplicate ids resolved in discovery order | **Accepted** | Entry points are sorted by name, then value, before loading |
| V1 f5, V3 f7: a plugin can inherit another's, or an earlier load's, controls; registration before validation | **Accepted** | A site type has one owner (plugin id); everything is checked before anything is registered (`parse_site_controls`, `SiteType.check_name`); loading without controls clears them (`set_site_controls`) |
| V1 f6, V3 f4: a different platform id counted as `CHECKER` | **Accepted** | Only the same id at a new version is a `CHECKER` reason |
| V1 f7, V3 f8: `resources` grouped by tag, not in document order | **Accepted** | One traversal |
| V1 f8, V3 f9: weak report and body tests | **Accepted** | Two pages on one origin and one on another (two notes; body checks give facts with the link checked); malformed-field cases added |
| V2 f1: `iter()` recurses into descendants | **Rejected** | It yields direct children only (fact above); `test_furniture_deeper_inside_the_text_stays` passes |
| V3 f2: an in-body `<img>` under `/wp-content/` taken as WordPress | **Accepted** | Only stylesheets and scripts count |
| V3 f3: one origin can get several site records | **Accepted in part** | Per-page evidence no longer splits a site; genuinely different typings of one origin stay separate records, which is what happened |
| V3 f5: a raising plugin counted three times per readable page | **Accepted in part** | After the fetch the host step is reused when the URL did not change, so a page asks each platform twice (before and after the fetch); the count is of calls |
| V3 f10: the post's date sits in the article's `<header>`, which is left out | **Accepted in part** | `<time>` is read from the whole chosen element; text and links keep the exclusion |

**Count:** 19 findings; **18 accepted** (4 in part), **1 rejected** (V2 f1).

**Tests seen failing first, for the fixes:** 19 of 21 in `tests/test_platform_audit_fixes.py` failed on behavior before the code changed (two passed already: one discovery order of the duplicate-id test, and the per-origin note count). One of my earlier tests (`test_a_platform_version_change_is_checker`) changed on purpose: the reason now reads "the platform ghost changed version (1 to 2)".

## Not touched

Earlier session records; claims and their results (C-1b's recorded result stands); the fetcher; every check's logic beyond the body-search condition in `geo.py` and `links.py`.
