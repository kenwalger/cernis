# Session 14b: one finding per link target, and no tracebacks

**Date:** 2026-12-02
**Phase:** 0.2.0 (a fix found in use)
**Version:** 0.2.0.dev0 (unchanged)

The Owner ran `uv run cernis pairs --from-dev-user kenwalger --map kenwalger-map.toml --format html --output reports\pairs-all.html`. Every fetch was made, then the run was refused while it was being built: `RunError: Run '20261202T181606Z-28ddef': findings 'f-8850' and 'f-8853' share a key (epi.links.resolve, https://www.kenwalger.com/blog/ai/supply-chain-guardian-provenance-sovereign-vineyard/, 'https://www.kenwalger.com/blog/ai/the-pivot-engine-agile-harvest-ai/')`, and the command ended in a traceback. The `Run` invariant did its job; the bug was in the check, and the traceback in the CLI. This session fixed both. One check changed: `epi.links.resolve`, version 4 to 5. No page of the Owner's was fetched: the collision was reproduced with synthetic articles. Nothing was committed.

## Step 1: the colliding forms, and the cause

A synthetic article with two links to one target, audited through the CLI (`audit`, `pair`, and `pairs`, the fetcher scripted, no network), one form at a time:

| The two links | 0.2.0.dev0 before the fix | 0.1.0 |
|---|---|---|
| the same `href` twice | one finding | one finding |
| one with a fragment (`/linked-post/#part`) | one finding | one finding |
| **a trailing slash** (`/linked-post/` and `/linked-post`) | **`RunError`** on all three | **`RunError`** on all three |
| `http` against `https` | two findings, two keys (the scheme is kept by the key's normalization: two targets) | the same |
| host case (`Blog.Example.COM`) | one finding | one finding |
| relative against absolute (`/linked-post/`) | one finding | one finding |
| **an unreserved character percent-encoded** (`/a~b/` and `/a%7Eb/`) | **`RunError`** on all three | **`RunError`** on all three |

**The cause.** `sort_links` (`src/cernis/checks/links.py`, lines 155 to 171 before the fix) deduplicated links by `str(httpx.URL(resolved))` after removing the fragment. That lowercases the scheme and host and resolves a relative link, but keeps a trailing slash and percent-encoding as written. A finding's key normalizes its target with `cernis.urls.normalize_url` (`finding_key`, `src/cernis/model.py` lines 277 to 279), which also ignores one trailing slash (step 9 in `src/cernis/urls.py`) and normalizes the percent-encoding of unreserved characters (step 8). So two links that the dedup kept apart could share one key. The Owner's case is the first: the target in the error ends in a slash, and the article also links to it without one (or the other way round).

**0.1.0** was checked in a temporary worktree of the `v0.1.0` tag (`git worktree add --detach`, outside the repository, removed afterwards; `main` untouched), with the same script: it **crashes the same way, on `audit`, `pair`, and `pairs`**, for the same two forms. `links.py`, `urls.py`, and `model.py` are identical between `v0.1.0` and `main`'s last commit, and the check is at version 4 in both. (`audit` crashes only when an extractor finds the article body: the first version of the script declared the original `wordpress`, whose extractor found no body in the synthetic page, so only `pair`'s `owned` copy crashed; with `owned` everywhere all three do.)

## Step 2: the fix

- **One finding per link target**, deduplicated by `normalize_url(resolved)`, the normalization the finding key uses. The target is fetched once, at the first occurrence's resolved URL (the URL the check requests, which is the finding's `target`).
- **Every occurrence in the evidence**: after the fetch's own evidence (the status, a redirect chain, or a not-determinable reason's evidence), one piece per link that names the target, location `article body link <n> of <total>` (its position among the body's links), observed the `href` as written, in page order. A link written three ways is one finding with three occurrences. `BodyLinks` gains `occurrences`; `link_finding` takes them.
- **`epi.links.resolve` version 5**, with a registry comment and a CHANGELOG entry under Fixed. History reads a version change on the same key as a `CHECKER` change; that is already tested for every check (`test_a_check_version_change_is_a_checker_change`, `tests/test_history_classify.py`).
- **The goldens** changed only in the check's version and one occurrence line per link finding (the JSON diff was read: `"version": "5"`, and `article body link 1 of 3`, `https://www.example.org/paper`, and `article body link 2 of 3`, `/example-author/another-post-3c4d`, as written, relative). No renderer changed.
- **Other per-target checks**, checked for the same mistake; none has it:
  - `epi.canonical.resolves`: its URLs come from `canonical_urls`, which already deduplicates by `normalize_url` (`src/cernis/checks/epitext.py`, line 167).
  - `epi.og.image.resolves`: one `og:image` per page, so one target.
  - `epi.og.image.shared`: grouped by `normalize_url(image)`.
  - `epi.robots.access`: the targets are the crawler list's tokens and `*`; the list refuses a token that repeats, ignoring case (`src/cernis/crawlers.py`, lines 81 and 82), and `*` is not a valid product token.
  - `epi.llms_txt`: at most two URLs per site, both built by `httpx` from the same origin, compared before they are added; findings for different sites have different subjects, so different keys.

**C-2d:** this changes a check (`epi.links.resolve` 4 to 5), so C-2d's five runs must all be made from this build or later, and it should be committed well before the holiday window. C-2d's procedure names the normalization and classifier versions at run 1 (`docs/experiments/2026-12-c2d.md`); a check version changing between runs would show as `CHECKER` finding changes.

## Step 3: no tracebacks, and the lost work

- **`main` catches every exception Cernis did not expect** (`RunError`, or any other; not `SystemExit` or `KeyboardInterrupt`) at the top of the CLI. It prints one line: `cernis: internal error: <type>: <message>. This is a bug in Cernis; please report it at https://github.com/kenwalger/cernis/issues with the command you ran and the output of `cernis --version` (run it again with --debug for the full traceback).` and exits **70** (`EXIT_INTERNAL_ERROR`). 70 is `EX_SOFTWARE` from BSD's `sysexits.h`, "internal software error", and collides with no code any command returns (0 to 4; argparse's 2).
- **`--debug`**, accepted anywhere on the command line (it is taken out before parsing, so it can be added to the end of the command that failed), prints the traceback, then the same line, and the same code.
- Documented in `cernis --help` (the epilog, and `--debug`), in the auditing commands' exit codes, in the README's exit-code table, and in DESIGN.md section 7.
- The handler carries the `# aqg: top-level boundary` marker: it is the one broad `except`, and it never hides an error.

**What happened to the fetched receipts.** Nothing was kept in the store. A run's receipts live in memory (`RunFetches.receipts`) until `audit()` builds the `Run`, and only a built `Run` is recorded, so a failure while building it loses every receipt and finding. The fetch cache kept what it always keeps: the bodies of the pages and robots.txt files, so running the command again (after this fix) sends conditional requests for those; links are fetched without storing their bodies, so they are fetched again in full.

**A small change that would keep the receipts** (described, not built): when `audit()` raises while building the `Run`, the CLI could record the receipts it already holds as entries of the failed run's id, with no run record. The store already treats entries with no run record as an incomplete run that readers ignore (DESIGN.md section 5), so nothing that reads the store would change. It would cost a store method that writes receipt entries alone (about 30 lines and tests), a way for `audit()` to hand its receipts out with the error (its fetches are the CLI's, so the CLI already holds them), a sentence in the error saying they were kept, and the store growing by one incomplete run per failure. What it would not give: findings, or a report; turning kept receipts into a run would need the checks run again over cached bodies, which is a recovery mechanism, not a small change.

## Step 4: the 0.1.1 patch release (proposed, not built)

0.1.0 has the crash, so a 0.1.1 patch is proposed, from a branch off the `v0.1.0` tag, carrying only the check fix and the no-traceback handling. Nothing below has been done; it waits for the Owner's go-ahead. In Windows PowerShell, from the repository:

1. **Branch from the tag.**
   ```powershell
   git switch -c release/0.1.x v0.1.0
   ```
2. **Re-apply the two fixes** (a cherry-pick of this session's commit would bring Session 13 and 14's reports with it, since they are not in 0.1.0; the files the fix touches are identical between `v0.1.0` and `main`'s last commit, so the change applies as written):
   - `src/cernis/checks/links.py`: the `sort_links` dedup by `normalize_url`, `BodyLinks.occurrences`, `_occurrences`, and `link_finding`'s `occurrences` (this session's diff of the file, whole);
   - `src/cernis/checks/registry.py`: `epi.links.resolve` version `"5"` and its comment;
   - `src/cernis/cli.py`: `EXIT_INTERNAL_ERROR`, `ISSUES_URL`, `--debug`, `main` wrapping `_main`, and the exit-code text (in 0.1.0 the auditing commands have no `EXIT_CODES` epilog, so only the top-level epilog and `--debug`);
   - tests: `tests/test_links_duplicates.py` and `tests/test_internal_error.py` (without the test for the auditing commands' exit-code list, which 0.1.0 does not have), the version in `tests/test_registry.py` and `tests/test_unfamiliar_body.py`, `tests/test_cli_store.py`'s failed-run test (exit 70), and 0.1.0's goldens regenerated with `CERNIS_UPDATE_GOLDEN=1` and their diff read (only the check version and the occurrence lines should change);
   - `README.md`: the exit code 70 line, if 0.1.0's README lists exit codes (it does not have the table; one sentence under Usage);
   - `CHANGELOG.md`: a `[0.1.1] - YYYY-MM-DD` section above `[0.1.0]`, with this session's two Fixed entries.
3. **Run the six checks** in both shells on the branch.
4. **Set the version:** `uv version 0.1.1`; confirm `uv version --short` and `uv run cernis --version` say `0.1.1`.
5. **Commit** (the author): one commit, `Release 0.1.1`, with `pyproject.toml`, `uv.lock`, and the files above.
6. **Before tagging**, as `docs/RELEASING.md` says: confirm PyPI's trusted publisher (owner `kenwalger`, repository `cernis`, workflow `publish.yml`, environment `pypi`), and that the `pypi` environment's tag rule `v*` allows the tag (it does not care which branch it is on).
7. **Tag and push the branch and the tag:**
   ```powershell
   git push origin release/0.1.x
   git tag -a v0.1.1 -m "Cernis 0.1.1"
   git push origin v0.1.1
   ```
8. **Publish a GitHub release** for `v0.1.1` with the `[0.1.1]` changelog section as its notes; publishing starts `publish.yml`. Check the `checks` and `build` jobs, that the run's commit is `git rev-parse "v0.1.1^{commit}"`, note the files' SHA-256, and approve the `pypi` deployment.
9. **After it:** `main` stays at 0.2.0.dev0. Add the `[0.1.1]` section to `main`'s CHANGELOG too, so both lines record it, and switch back with `git switch main`.

## Docs

- `README.md`: exit code 70 and `--debug` in the exit-code table.
- `docs/DESIGN.md`: draft 2.24; section 4's `epi.links.resolve` row (one finding per target, occurrences, why); section 7's exit-code table (70).
- `CHANGELOG.md`: Unreleased, Fixed (both).
- `CLAUDE.md`: "Current stage" and "Next".

## Tests

Before: 1,867. After: 1,884 (17 new), passing all six checks in Git Bash and in Windows PowerShell 5.1.

New: `tests/test_links_duplicates.py` (10) and `tests/test_internal_error.py` (7).

**Failed first, on behavior, all 17:** in `test_links_duplicates.py`, the trailing-slash and percent-encoding forms, the three-occurrence test, and the page with every colliding form raised `RunError` ("share a key"); the identical, fragment, host-case, and relative forms, and http against https, failed because no occurrence was recorded; the version test failed on 4. In `test_internal_error.py`, run against a stub `EXIT_INTERNAL_ERROR = 0` and the old `main`, every test failed (the error propagated as a traceback; `--debug` was unknown; the help said nothing). Updated to the new behavior: the check's version in `tests/test_registry.py` and `tests/test_unfamiliar_body.py`, and `tests/test_cli_store.py`'s failed-run test, which expected the `RunError` to propagate and now expects exit 70 (the store still holds nothing).

## Deferred

- Keeping a failed run's receipts (described above).
- The 0.1.1 release, awaiting the Owner.

## Audit

None proposed: the fix touches neither the HTML nor the Markdown renderer. The goldens changed only through the check's data (its version and the occurrence evidence), which the renderers present as they already did.

## After 14b: the DEV listing under a 304

A second bug, found on real data after the fixes above: `pairs --from-dev-user` said "nothing to audit" on any run after the first. With an empty `--cache-dir` the same command listed 127 pairs.

### Reproduced

- **The cause.** Each page of DEV's articles API is cached like any other response, so the next run's request is conditional (`If-None-Match`). DEV answers `304`. The fetcher already handles that correctly: it hands back the cached body and records the `304` on the receipt with the cached body's hash (`src/cernis/fetch/client.py`, the `status == 304` branch of `_read_response`). But `from_dev_user` (`src/cernis/sources.py`) accepted only a `200`: `final.status_code != 200` ended the listing with the note "the listing stops here: it answered 304", so no article was listed and `pairs` had nothing to audit.
- **The tests** (`tests/test_dev_listing_304.py`): a loopback server on 127.0.0.1 stands in for DEV's API, answering 200 with an `ETag`, then 304 to a request that names it, with `sources.DEV_API` pointed at it and a real `Fetcher` with `allow_loopback` and one cache shared by two listings. The CLI test could not use the loopback server: `pairs` refuses `--allow-loopback` together with `--from-dev-user` (a safety rule from Session 5e: a source's pages could name services on this machine), and that rule was not bypassed. So the CLI test scripts the same two answers through the real fetcher and cache (`httpx.MockTransport`, as the other CLI tests do) and runs `pairs --from-dev-user --list-only` twice with one cache: before the fix, the second run's listing stopped at the 304 and listed no pair.

### Fixed

- **On a `304`, the listing uses the cached body** the fetcher returns. The receipt records the `304` and the cached body's hash (it already did; that is how every `304` receipt is written, ADR-004 and DESIGN.md section 6). The receipt has no field that says "from the cache" in words: adding one would be a change to the model and the JSON report (an ADR-001 amendment and a `format_version` bump), so it was not made. Instead the source's notes say it for each such page: "answered 304: Cernis used its cached copy of this page (SHA-256 <hash>)", which goes in the report and, since Session 14's entry schema 2, in the stored run record.
- **Validators but no body:** the cache never sends a conditional request without a body to fall back on. `Cache.lookup` returns no entry when the body file is missing or does not match its hash (`src/cernis/fetch/cache.py`), and the fetcher sends conditional headers only for an entry it got back, so the request goes out without them and gets a 200. A test deletes the cached bodies between two listings and checks that the second request names no `ETag` and lists every article. It passed before the fix: this was already the behavior.
- **"Nothing to audit" says why**, for `pairs --from-dev-user` (`_nothing_from_dev` in `src/cernis/cli.py`): `nothing to audit: DEV user <user>: <n> articles listed, <m> not cross-posted, <k> cross-posted to a canonical no [[site]] in the map covers` (or `no map was given, ...`), then `; the listing stopped early: <why>` when the listing was cut short, then the `--list-only` command that shows the listing with a note for each article not paired. Whether a canonical is covered uses the same longest-prefix rule as the audit (`longest_prefix`). The exit code stays 2. With this message, the Owner's run would have said "0 articles listed ... the listing stopped early: it answered 304".

### Every other cached request, checked

A scratch probe audited one owned page on a loopback server twice with one cache (`--allow-loopback` with `audit` and a URL, which is allowed), the server sending an `ETag` on every response and answering `304` to every conditional request, then compared the two runs' findings and ran `cernis diff`. The second run sent conditional requests for robots.txt, the page, the sitemap, and llms.txt (each answered 304); the linked page and the image are fetched without storing their bodies, so they are never cached and were fetched again (200).

- **robots.txt:** correct. `src/cernis/fetch/robots.py` reads the rules from the cached body on a `304`; `epi.robots.access`'s findings were the same in both runs.
- **The page:** correct. The page is read from the cached body; every page finding was the same.
- **Sitemaps:** correct. `src/cernis/sitemaps.py` accepts a `304` with its body; `epi.sitemap.listed` was the same.
- **`epi.canonical.resolves`: not the same mistake (nothing is lost), but a related one.** The canonical is the page itself, cached, so its fetch answered `304`, and the finding says "The canonical URL ... answers 304." where the first run said "answers 200.": the status of Cernis's conditional request, not the page's.
- **`epi.llms_txt`: the same kind.** It says "answered 304 with no Content-Type and 20 bytes": the size and the H1 come from the cached body, but the status and the content type come from the `304` response, which has no `Content-Type`.
- **What `cernis diff` makes of it:** no page change, and two finding changes, `epi.canonical.resolves` and `epi.llms_txt`, each with cause `UNKNOWN`. Between two runs of an unchanged site that sends validators, that is falsifier (a) of C-2d.
- **C-2d is not affected:** its procedure gives every run a fresh, empty cache directory and refuses to run otherwise (`docs/experiments/2026-12-c2d.md`, lines 17 and 65), so no request in a C-2d run is conditional. Any other comparison of two runs that share a cache is affected.
- **Not fixed here** (the step asked for the other cached requests to be checked and reported): fixing either is a check change with a version bump. The fix would follow the rule the classifier already uses for `RESOURCE` causes ("a `304` that validated a cached `200` is compared as that `200`", DESIGN.md section 5): report the cached response's status and content type, and say that the server revalidated it with a `304`. That needs the cache to keep the original status and content type beside the body, since a `304` carries neither. Recommended before anyone compares runs that share a cache; the Owner's decision.

### 0.1.0

Checked in a temporary worktree of `v0.1.0` (removed afterwards) with the same two-run script through 0.1.0's own CLI: **0.1.0 has the bug.** Its second run's listing says "the listing stops here: it answered 304" and lists no pair; `main` lists the pair both times. The loopback probe on 0.1.0 shows the same `epi.canonical.resolves` and `epi.llms_txt` wording, and the same two `UNKNOWN` finding changes.

**The 0.1.1 plan (Step 4 above) gains this fix.** In step 2, also re-apply:

- `src/cernis/sources.py`: in `from_dev_user`, a `304` with a body is the cached listing, with its note (this session's diff of the function);
- `src/cernis/cli.py`: `_nothing_from_dev` and its call in `run_pairs` (and the `longest_prefix` import);
- `tests/test_dev_listing_304.py`, whole;
- `CHANGELOG.md`'s `[0.1.1]` section: this fix and the "nothing to audit" message, with the two fixes already listed.

The rest of the plan is unchanged. It still waits for the Owner's go-ahead.

### Tests

Before this part: 1,884. After: 1,889 (5 new, `tests/test_dev_listing_304.py`), passing all six checks in Git Bash and in Windows PowerShell 5.1.

**Failed first, on behavior:** the CLI test (the second run's listing stopped at the 304; the pair was not listed), the source-level test (the second listing was empty), and both "nothing to audit" tests (the message was only "nothing to audit"). **Passed first:** the validators-without-a-body test, as said above: the cache already refused such an entry. The CLI test's first version failed for the wrong reason, twice, and was corrected: `pairs` refused `--allow-loopback` with `--from-dev-user` (the safety rule), and then the scripted response was built with `content=`, which the fetcher's raw read cannot stream (an internal error, exit 70, which the new handler reported in one line); it now uses `fetch_support.respond`.

### Deferred

- `epi.canonical.resolves` and `epi.llms_txt` reporting a `304` as the answer (above), for the Owner's decision.
- The 0.1.1 release, awaiting the Owner after this review.

## After review: a 304 is the answer it validated

The Owner decided to fix the checks that reported a `304` as the answer, and to add them to 0.1.1. This supersedes "Not fixed here" and the first deferred item in the section above.

### Fixed

- **The cache keeps each response's original status and headers** (`src/cernis/fetch/cache.py`): beside the body's hash and the validators, an entry now holds `status` and `headers`, the recorded subset a receipt keeps (`Content-Type` and `X-Robots-Tag` among them). The Owner asked for the status and `Content-Type`; the comparison below showed that `X-Robots-Tag` matters too (`peri.robots.directives` reads it), so the entry keeps every recorded header, of which `Content-Type` is one. Only a `200` is ever cached, so the stored status is 200 today; it is kept anyway, so the rule stays right if that changes.
- **An entry from before has no status or headers and is no cache:** `Cache.lookup` returns nothing for it, so the request is made without conditional headers, and the new `200` rewrites the entry. No migration.
- **On a `304`, the checks read the answer it validated** (`FetchResult.answer`, `src/cernis/fetch/client.py`): the final receipt with the cached status and headers, the same receipt id, and the cached body's hash. The receipt itself, in the run and in the store, still records the `304`. The cached status and headers travel the same path as the cached body (`_Exchange`, `_Attempt`, `FetchResult`); with `store_body=False` there is no cache, and the answer is the receipt.
- **Where the answer is read:** a readable page's receipt (`classify`, `src/cernis/checks/outcomes.py`), which every page check, the HTML parser (its charset), the snapshot, and `epi.llms_txt` read; and `epi.canonical.resolves` and its status evidence (`src/cernis/checks/epitext.py`), which read the fetch result directly. robots.txt and sitemaps already read the cached body on a `304` and read no header that a `304` loses.
- **Versions:** `epi.canonical.resolves` 3 to 4, `epi.llms_txt` 2 to 3, and `peri.robots.directives` 3 to 4, each with a registry comment and a CHANGELOG entry. `peri.robots.directives` moved because its findings on a cached run change, though its own code did not: the fix is in what it is given. The other page checks are not bumped: they read no response header, and the one effect on them, the charset of a page whose charset is only in its `Content-Type` header, comes from the parser, which every page check shares; their findings on an uncached run are unchanged.

### Tested

`tests/test_cached_answers.py`, written first:

- **The two-run comparison, extended so every check's findings must match:** a local site on 127.0.0.1 with robots.txt (a `Sitemap:` line), a sitemap, an llms.txt, a linked page, an image, and an owned page whose charset is only in its `Content-Type` header (`iso-8859-1`, with "Café" in its title and body) and which asks not to be archived only in an `X-Robots-Tag` header. The server sends an `ETag` on every answer and a bare `304` (no `Content-Type`, no `X-Robots-Tag`) to a request naming it. The page is audited twice with one cache; the second run must revalidate robots.txt, the page, the sitemap, and llms.txt (each `304`), and every finding of every check must be the same as the first run's: check, version, status, actor, defect, target, summary, reason, question, and each piece of evidence (all but the receipt ids).
- **`cernis diff`** of those two runs: no page change and no finding change.
- The cache keeps the status and headers; an entry without them is a miss; on a `304` the answer has the cached status and headers and the `304`'s id while the receipt keeps the `304`; an entry from before means an unconditional request (no `If-None-Match`) and a `200`; the three versions.

**Failed first, on behavior, all 7** (against stubs: `CacheEntry` fields with defaults, `store` ignoring the new arguments, `answer` returning the final receipt). The comparison found more than the two checks: `peri.robots.directives` lost the header-only directive, and `peri.title` differed because the page was decoded without its charset; `cernis diff` showed an `UNCLASSIFIED` page change (more than one class at once), which would be C-2d's falsifier (b), and finding changes with causes `UNKNOWN` and `PAGE`. After the fix, all 7 pass, and the scratch probe on the same kind of site shows no finding difference and no page change.

Updated to the new behavior: `tests/test_fetch_cache.py` (its `store` calls give a status and headers), the version table in `tests/test_registry.py`, and the goldens (only the three checks' versions changed: the golden run has no cache).

### 0.1.0

The same comparison on a temporary worktree of `v0.1.0` (removed afterwards): **0.1.0 is affected.** Its second, cached run reports `epi.canonical.resolves` "answers 304", `epi.llms_txt` "answered 304 with no Content-Type", `peri.robots.directives` "declares no robots directives", and a different `peri.title`; `cernis diff` reports an `UNCLASSIFIED` page change and four finding changes. `cache.py`, `client.py`, `outcomes.py`, `epitext.py`, `llms_txt.py`, `peritext.py`, and `tests/test_fetch_cache.py` are identical between `v0.1.0` and `main`'s last commit, and the three checks are at the same versions in 0.1.0, so the change re-applies as written and the new versions mean the same on both lines.

**The 0.1.1 plan gains this fix.** In step 2, also re-apply: `src/cernis/fetch/cache.py` and `src/cernis/fetch/client.py` (the cached status and headers, `FetchResult.answer`), `src/cernis/checks/outcomes.py` and `src/cernis/checks/epitext.py` (reading the answer), `src/cernis/checks/registry.py` (the three versions), `tests/test_cached_answers.py`, the `store` calls in `tests/test_fetch_cache.py`, the version table in `tests/test_registry.py`, and the CHANGELOG's `[0.1.1]` entries for it. 0.1.1 then carries four fixes: one finding per link target, no tracebacks, the DEV listing under a `304`, and cached answers. It still waits for the Owner's go-ahead.

### Tests

Before this part: 1,889. After: 1,896 (7 new), passing all six checks in Git Bash and in Windows PowerShell 5.1.

### Deferred

- The 0.1.1 release, awaiting the Owner.

## Before 0.1.1: the charset change and history

The Owner asked whether the charset fix, which changes what every check reading decoded page text sees on a cached run, should have moved a version, as `peri.robots.directives` did.

**The shared parser has a version that history uses.** `NORMALIZATION_VERSION` (`src/cernis/parse/snapshot.py`) is part of every snapshot's `extractor_version` (`<extractor version>+n<NORMALIZATION_VERSION>`), and history treats a changed extractor version as a `CHECKER` reason for the page change (`src/cernis/history/classify.py`, the checker reasons), and a `CHECKER` page change as the cause of every finding change drawn from the page.

**Without a bump**, an old cached run (a 0.2.0.dev0 build before the fix) against a new one would differ in neither the Cernis version (both 0.2.0.dev0) nor the extractor version (both `+n4`), so the decoded content's new hash would be classified as a change in the page: the test below found an `UNCLASSIFIED` page change (more than one class at once), and a `peri.title` change caused by the page. Across releases (0.1.0 against 0.1.1) the Cernis version differs, so history already said `CHECKER` there.

**So `NORMALIZATION_VERSION` moved from 4 to 5**, with a docstring entry: no rule changed, and the hashes of a page fetched whole are unchanged (the pinned fixture hashes are still version 3's), but what every page check and snapshot reads from a cached page changed. Every extractor's version now ends `+n5`. No check version moved for it.

**Test, written first** (`test_history_calls_the_charset_change_a_checker_change`, `tests/test_cached_answers.py`): three runs of the local site with one cache; the second built as before the fix (the 304's own headers, normalization 4, and `epi.canonical.resolves` 3, `epi.llms_txt` 2, `peri.robots.directives` 3, as that build registered them); the third as now. `cernis diff` of the second and third must show a `CHECKER` page change and only `CHECKER` finding causes, `peri.title` among them. It failed first (`UNCLASSIFIED`). A first version of the test gave the old run today's check versions, so `epi.llms_txt`'s change showed `UNKNOWN`: that was the simulation, not history, and the test now registers the earlier versions. Also `test_the_normalization_version_moved`. Updated to the new version: the extractor versions in `tests/test_cli.py` (ten, `+n4` to `+n5`), `tests/test_parse_snapshot.py` (the version, and one extractor version), and the goldens (only `extractor_version`).

`main`: 1,898 tests, all six checks passing in Git Bash and Windows PowerShell 5.1.

## 0.1.1: the release branch, prepared and stopped before the tag

The branch `release/0.1.x` was made from `v0.1.0` in a separate worktree, `..\cernis-0.1.x` (`git worktree add -b release/0.1.x ../cernis-0.1.x v0.1.0`), so `main`'s uncommitted work was not carried onto it. Nothing was committed, tagged, or pushed. Its changes, uncommitted for the Owner's review, with `commit-message.txt` (`Release 0.1.1`) in the worktree:

- **Carried over whole from `main`**, because each is identical between `v0.1.0` and `main`'s last commit before Session 14b (`f5d0b1c`): `src/cernis/checks/links.py`, `registry.py`, `outcomes.py`, `epitext.py`, `src/cernis/fetch/cache.py`, `client.py`, `src/cernis/parse/snapshot.py`, `src/cernis/sources.py`; the tests `test_fetch_cache.py`, `test_registry.py`, `test_unfamiliar_body.py`, `test_parse_snapshot.py`; and the new `test_links_duplicates.py`, `test_dev_listing_304.py`, `test_cached_answers.py`, `test_internal_error.py`.
- **Re-applied by hand to 0.1.0's `cli.py`**, taken verbatim from `main`'s: `EXIT_INTERNAL_ERROR` and `ISSUES_URL`, `--debug` and the top-level epilog, `main` wrapping `_main`, and `_nothing_from_dev` with its call and import. (0.1.0 has no `EXIT_CODES` epilog on the auditing commands, so `test_internal_error.py` drops that one test and its check against `EXIT_FAIL_ON`, which 0.1.0 does not have.)
- **Adapted tests:** `test_cli_store.py`'s failed-run test expects exit 70; `test_cli.py`'s ten extractor versions are `+n5`.
- **`CHANGELOG.md`:** a `[0.1.1] - YYYY-MM-DD` section with the four fixes and the versions. **`README.md`:** one paragraph under Usage on exit code 70 and `--debug`.
- **Version:** `uv version 0.1.1` (`pyproject.toml` and `uv.lock`); `uv version --short` and `uv run cernis --version` say `0.1.1`.
- **Goldens:** regenerated and read: the check and extractor versions, the link check's occurrence lines, and the Cernis version (0.1.0's goldens hold the version itself). The first regeneration also changed two receipts' body hashes: the new worktree had checked the fixtures out with CRLF line endings (`core.autocrlf=true`; the index holds LF). The fixtures were checked out again as LF for this worktree only (`git -c core.autocrlf=false checkout -- tests/fixtures`, without changing the repository's settings) and the goldens regenerated; the body hashes are unchanged.
- **Checks:** all six pass on the branch in Git Bash and Windows PowerShell 5.1: 1,798 tests.

### Before tagging: the deployment rules, and a blocker

- **The `pypi` environment allows the tag.** Read with `gh api` (read-only): its deployment rule is custom, with one entry, the tag pattern `v*` (type `tag`), and no branch rule; required reviewer `kenwalger`. A tag `v0.1.1` matches whatever branch it is on.
- **The publish workflow does not.** A release event runs the workflow file at the tagged commit, so 0.1.1 would run 0.1.0's `.github/workflows/publish.yml` (unchanged on `main` since). Its `checks` job has the step "Check the release commit is the tag and is on main", which fails unless `git merge-base --is-ancestor "$tag_commit" origin/main` holds. A commit on `release/0.1.x` is not an ancestor of `main`, so the run would stop there, before the build and long before the `pypi` approval. `docs/RELEASING.md` and the 0.1.1 plan above did not catch this; this is where the release stops.

**The Owner's decision, three ways:**

1. **Record the release commit in `main`'s history without its content** (recommended): after the Owner commits `Release 0.1.1` on `release/0.1.x`, on `main` run `git merge -s ours release/0.1.x -m "Record release 0.1.1 in main's history"` and push `main`, then tag and push `v0.1.1` on the release commit. The `ours` strategy keeps `main`'s files exactly as they are (it already has every fix, at a newer version), and makes the release commit an ancestor of `origin/main`, so the workflow's check passes unchanged. No change to the publish workflow, so nothing in the release machinery moves. The cost is one merge commit on `main` whose only content is that link.
2. **Widen the check on `release/0.1.x` only**, to accept a commit on `origin/main` or on `origin/release/0.1.x`, and protect `release/0.1.x` with a ruleset like `main`'s (no force pushes or deletions). This changes the publish workflow, which is release and install integrity: by this project's audit ladder it is a `deep` audit before it ships, and the policy is ask.
3. **Skip 0.1.1** and release 0.2.0 from `main`, which has all four fixes (the JSON report is still `format_version` 1). Nothing about the workflow changes; users on 0.1.0 move to 0.2.0.

After the release, whichever way: add the `[0.1.1]` section to `main`'s CHANGELOG, and `docs/RELEASING.md` should gain a paragraph on patch releases from a maintenance branch, saying which of these ways the project uses.

Not done: committing, the merge, tagging, pushing, publishing. The release waits for the Owner's review of the branch and this decision.

## After the release: 0.1.1 is out

The Owner chose option 1 and ran the release. Checked afterwards, read-only: `release/0.1.x` was committed as `e3006c3` ("Release 0.1.1", the CHANGELOG dated 2026-12-02 before the commit), `main`'s work as `9a11a41`, and the `-s ours` merge as `3205ccb` ("Record release 0.1.1 in main's history"), all pushed; `v0.1.1` is on `origin/main`; the GitHub release `v0.1.1` was published at 2026-12-02T20:51:55Z; the `publish.yml` run for it ended in `success` on `e3006c3`; and `uvx --refresh cernis@0.1.1 --version` prints `cernis 0.1.1`.

Then, on `main`:

- **`CHANGELOG.md`** has the `[0.1.1] - 2026-12-02` section, as on the release branch, between `[Unreleased]` and `[0.1.0]`.
- **`docs/RELEASING.md`** has "Patch releases from a maintenance branch": when to use it; why the `-s ours` merge (the `build` job publishes only a commit on `main`, the merge records the release commit in `main`'s history without changing a file on `main`, and widening the check instead would change the publish workflow, audited at `deep`; the `pypi` environment's rule is the tag pattern `v*` and allows any branch); and the steps in PowerShell, from the worktree to the CHANGELOG on `main`. The "If something goes wrong" entry for a release commit not on `main` points to it.
- **`.gitattributes`** keeps `tests/fixtures/**` and `tests/golden/**` at LF (`text eol=lf`). Git for Windows sets `core.autocrlf=true` in its system configuration, so a default clone checks text out with CRLF, and the fixtures are compared byte for byte.
  - **Before** (a fresh clone of `main` at `3205ccb`, default settings, into a temporary folder): both folders checked out `w/crlf`, and 11 tests failed: the HTML and JSON goldens, three snapshot tests that edit fixture bytes or pin their hashes, and six pair-check tests that replace text in fixtures.
  - **After:** the same clone with the new `.gitattributes` added and the two folders checked out again: all 26 files `w/lf`, and 1,898 tests passed. (The clone was of the committed `main`, which does not have the file yet, so it was copied in; once it is committed, a plain `git clone` gives the same checkout.)
  - The index already holds all 26 files as LF (`git ls-files --eol`: `i/lf`), so the rule changes no stored content, only checkouts.
- **`CLAUDE.md`:** "Current stage" and "Next".

`main`: all six checks pass in Git Bash and Windows PowerShell 5.1 (1,898 tests; no code changed).
