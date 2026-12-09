# Session 16: C-2d pinned to the published build

**Date:** 2026-12-09
**Phase:** 6
**Version:** 0.3.0.dev0 in the repository; the experiment uses 0.2.0 from PyPI

C-2d's procedure (`docs/experiments/2026-12-c2d.md`, Session 8b) ran `uv run cernis` from the repository, so 0.3.0 work during the window would have reached the runs. This session pins every run to the published 0.2.0 build, by an amendment made before any C-2d data, and writes an instruction sheet that runs the whole experiment without the repository. Documents only: no code, check, or test changed.

## What the procedure uses, and what the pin affects

| Command in the procedure | In 0.2.0 (`uvx cernis@0.2.0 <command> --help`) |
|---|---|
| `pairs --map --cache-dir --store --format json --output` | Same options. `--allow-loopback` is there too (used by the dry run only). |
| `runs --format json --output` | Same, plus `--store` and `--limit`. |
| `store verify` | Same, plus `--store` and `--expected-tip`. |
| `diff <url> --from --to --format json --output` | Same, plus `--store`. |

- **No script or helper imports Cernis.** The fresh-cache refusal is an inline PowerShell `Test-Path` line; the 24-hour check and the summary are inline PowerShell over `cernis runs` and `cernis diff` JSON. The only non-command input is `reports\c2-map.toml`, a git-ignored data file. What bypassed the pin was the commands themselves: every one was `uv run cernis`, the working copy. The sheet writes the map's content into its own folder, and every command is the pinned one, so nothing needs a code change.
- **Where things lived:** the store was `.cernis\store` (the repository's main store), the caches `.cernis\cache-c2d-<date>`, the reports and diffs `reports\`, and the log was the tables in the procedure file itself.

## The amendment

"Amendment 1, before any data: the pinned build (2026-12-09, Session 16)" is appended to the procedure; nothing above it is edited. The procedure has no status line, so none was changed. The README has no experiments section, so it has no link.

- **The command:** `uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0`, from `$HOME\cernis-c2d`. Two additions beyond `cernis@0.2.0`, both serving the same purpose: `--exclude-newer` pins the dependencies (a new selectolax would change parsing), and `--python 3.12` pins the interpreter (uvx picked 3.13.5 on its own here).
- **The recorded build:** `cernis 0.2.0`; wheel SHA-256 `6135dffedc50f994bb088da323d4b99f4f01ff89deea27f93f878fe0c227f0d1` from PyPI's listing, matching the digest the publish run (48199325169) attested; the resolved environment (Python 3.12.4, httpx 0.28.1, httpcore 1.0.9, selectolax 1.0.2, idna 3.21, sovereign-sdk-ledger 2.0.0, and the rest); all 22 check versions as a run's report lists them; normalization 5; extractors `wordpress.entry` and `dev.article` at 2+n5; classifier `4+h2+p2`.
- **A difference worth knowing:** `cernis checks` lists `epi.robots.access` as `2`, but a run's report records `2+c1+m2`. The per-run check uses the report's form. A run's `checks` list holds only the checks that ran, so the check compares each listed check against the table, not the list as a whole.
- **The per-run check:** Cernis 0.2.0, ledger `recorded`, every listed check at its recorded version, every extractor at `+n5`, no 304 receipt, `store verify` exit 0. A failure makes the run void, to be repeated at least 24 hours later. The classifier version is checked over every diff after run 5.
- **The store:** a dedicated `$HOME\cernis-c2d\store`, not the main store the procedure named, because development builds write the main store and may write entries 0.2.0 cannot read.
- **Two more changes, stated in the amendment:** the 24-hour check measures from the latest run in the store (counted or not) and also tests run 1's time of day; and run 1 against run 5 is diffed for each page as an added reading, in separate files, not an input to (a) or (b), so "Diffs read" stays 40.

## The dry run

Against a synthetic site served by `python -m http.server` on 127.0.0.1:8791 (a WordPress-prefixed original, a copy naming it canonical, and a blog index), in Windows PowerShell 5.1. The sheet's PowerShell blocks were extracted from the file and run as written, with these substitutions only: the folder was a scratchpad folder instead of `$HOME\cernis-c2d`; the map was the synthetic one; `pairs` got `--allow-loopback` (accepted; `runs`, `store verify`, and `diff` fetch nothing and need no flag); the second run, made the same day, used a cache named `<date>-b`; and the diff block had the two synthetic URLs, expected 2 runs, and compared 1 with 2 under both the `diff-1-2` and `span-1-5` names.

- Build check: `cernis 0.2.0`. Creating the folder a second time was refused.
- Run 1 `20261209T174131Z-e091b9` and run 2 `20261209T174155Z-aa963a`: each `recorded`, exit 0, `Result: VERIFIED`, Cernis 0.2.0, extractors `generic 2+n5` and `wordpress.entry 2+n5`, receipts `200: 3, 404: 7`, and `COUNTED`.
- Refusals, as intended: the 24-hour check before run 2 ("0.0 hours ... Less than 24 hours"); a second run with the same date's cache ("cache-2026-12-09 already exists"); and, after run 2, the 24-hour check for day 3.
- The per-run check with one expected version changed to a wrong value printed `VOID: check peri.title is at version 3` and did not add the run to `counted-runs.txt`.
- After the runs: `store verify` VERIFIED, 0 comparisons failed, and the summary showed `none` for every page, `(a) 0`, `(b) 0`, and `Classifier versions seen: 4+h2+p2`.
- One shell note: when a whole PowerShell 5.1 script's output is redirected (`*>`), the first native stderr line is shown as a `NativeCommandError`. That comes from the redirection, not the sheet, and it did not affect `$LASTEXITCODE`; typed into a console, the blocks print plain text.

The server was stopped, and the temporary store, caches, site, and scripts were removed. Nothing in the real C-2d folder (`$HOME\cernis-c2d`) was created; it does not exist yet. The ten pages were not fetched.

## The instruction sheet

`docs/experiments/2026-12-c2d-instructions.md`, for someone with only the sheet, uv, and Windows PowerShell: what this is and the two falsifiers; the window's rules, with the ten URLs; once before run 1 (uv, the build, the folder, the map, the log, the calendar); four blocks a day (build check, 24-hour check with the day number as the only edit, the run, record and check) and a five-day table; after run 5 (verify, 50 diffs, the summary saved to `reports\c2d-summary.txt`, how to read it with an invented example of each falsifier, the reader-comment check, what to bring back); what to do when something goes wrong; what not to do. Run ids are read from `counted-runs.txt`, which the record block writes, so no block needs one typed in.

**Suggested calendar:** 10:00 a.m. Pacific (18:00 UTC), Friday, December 25, to Tuesday, December 29, 2026, with December 30 to January 1, 2027 as spare days.

## Checks

1943 tests, unchanged. `ruff check`, `ruff format --check`, `mypy --strict`, `pydoclint`, `pytest` (1943 passed), and `uv run --isolated --python 3.12 pytest` (1943 passed), in Git Bash.

## Deferred

- DESIGN.md section 8 still describes C-2d's method by pointing to the procedure, which now carries the amendment; it was not edited, and the draft number is unchanged. The session that records the result can note the pinned build there.
- No external audit: documents only.
