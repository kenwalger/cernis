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
