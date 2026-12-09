# Session 15: the summary at a terminal

**Date:** 2026-12-08
**Phase:** 0.2.0
**Version:** 0.2.0.dev0 (unchanged)

Cernis's reports are thorough: one pair report had 111 findings and one thing to act on, and a run across 22 cross-posts made a 1.4 MB report. A reader on DEV said that "What you can act on" is probably all most authors will ever read. Until now, `cernis audit` with no `--output` printed the whole Markdown report to the terminal. This session makes a person at a terminal see a summary first, with the full report one command away. **No check, extractor, or platform changed**, so C-2d can run on the 0.2.0 build. Nothing was committed.

## Step 1: when the summary applies

The summary replaces the full report only when all three hold: the format is Markdown (the default), there is no `--output`, and standard output is a terminal (`sys.stdout.isatty()`, read through `_stdout_is_terminal` in `src/cernis/cli.py`, which tests replace). In every other case the output is what it was before this session.

- `--full` prints the full report at a terminal.
- `--summary` prints the summary anywhere: piped, redirected, or with `--output` (it then writes the summary to the file, for a log).
- Both at once is a usage error: argparse's mutually exclusive group, exit 2.
- **Decision:** `--summary` with `--format html` or `json` is a usage error too (exit 2, refused before any request or store is opened). The alternative, ignoring it silently, would print something other than what was asked for.
- `--full` with html or json is accepted and changes nothing: those are always printed whole.
- It applies to `audit`, `pair`, `pairs`, and `report --run`. `pairs --list-only` prints its listing as before.
- Exit codes do not change; `--fail-on` reads the run, not the text printed.

## Step 2: what the summary says

`src/cernis/report/summary.py`, `report_summary(run, ledger, *, width, store, rendered)`. Plain text, in this order:

1. **The header line:** `Cernis audit: run <id> · Cernis <version>`, the version that made the run (for `report --run`, the run's, as the reports' header gives it). **Added:** a second line, `Title: <title>`, when the reports would show one (one page, or one pair). The session asked for one header line; the title is page-derived text, and showing it is what makes the terminal-safety test about a hostile title meaningful.
2. **Sites**, one line each: `<origin>: <type> (<selection>)`, with the platform id and version when it was detected. With any site assumed, once: "Some pages were assumed to be yours; declare them to confirm." A stored run without site records says "Site types: not recorded (...)", as the reports do.
3. **The article-only sentence**, `ARTICLE_ONLY` from `layout.py`.
4. **What you can act on (N)**: `action_items` over `actionable(run)`, grouped by `page_groups` exactly as the Markdown report's section is (pairs together, original first, then "The pair"). Each item is its summary and check id, then `Based on:` with each observation's summary and check id. No evidence. When empty, "Nothing here for you to act on." and nothing more in the section.
5. **Other people's to fix:** observed defects whose actor is `PLATFORM`, one line per check and platform, naming the check by what it expects: `DEV: 1 page has a defect in the check 'og:url agrees with the canonical URL' (peri.og.url_matches_canonical).` (`3 pages have`, for more than one). The expectation is the check's registry description; the registry has no defect sentence per check, and the findings' own summaries name each page's URLs, so they differ from page to page. (The first version read `DEV: peri.og.url_matches_canonical (og:url agrees with the canonical URL): a defect on 1 page.`, which put the expectation where a defect belongs; the Owner asked for this form before committing.) A wrapped line continues under its text, not under a repeated bullet. The platform is the matched platform's name (`BUILTINS`), or `DEV` and `WordPress` for those site types, or the site type, or the host when the run has no site record. A site-level check counts sites. The section is left out when there are none.
6. **Counts:** `Observed findings: N.` and `Not-determinable findings: M.`, every finding of each status in the run, Site findings included.
7. **How to see everything:** for a recorded run, `cernis report --run <id> --format html --output report.html` and `cernis report --run <id> --output report.md`, with `--store <path>` when the store is not the default (quoted when it has a space). For a run that was not recorded, the reason and the two options to add when running the command again.

**Width:** `shutil.get_terminal_size((100, 24))`. `textwrap` with `break_long_words=False` and `break_on_hyphens=False`, so a line breaks only at spaces: a URL is never cut and runs past the width when it must. The two commands are never wrapped, so they can be copied.

**Safety:** the summary goes to a terminal, not a Markdown renderer, so it is not Markdown-escaped (the Owner's decision before committing; the first version ran values through the Markdown report's `escape`, which showed backslashes in plain text, as in `@graph\[0\]`). `clean()` removes from every value taken from the run (summaries, URLs, titles, origins) every C0 control but newline, DEL, every C1 control (`\x9b` is a one-byte CSI to some terminals), and every Unicode bidirectional control (U+061C, U+200E, U+200F, U+202A to U+202E, U+2066 to U+2069), and collapses whitespace. The Markdown and HTML reports keep their own escaping, unchanged.

**Audit:** none run. The session's rule was to propose one if the summary renders page-derived values without the existing escaping helpers. The first version used them; the plain-text version does not (it relies on `clean()` alone), so a `fast` audit of `src/cernis/report/summary.py` and `tests/test_summary.py` was proposed (audit policy: ask). The Owner declined it.

## Tests

`tests/test_summary.py`, 45 tests, and five goldens in `tests/golden/` (`summary-pair.txt`, `summary-empty.txt`, `summary-assumed.txt`, `summary-platform.txt`, `summary-unrecorded.txt`), compared with `check_golden`, so the Cernis version is a placeholder.

- **Failed first, on behavior:** the 22 CLI and golden tests failed before `cli.py` was changed (no `_stdout_is_terminal`, no `--full` or `--summary`; no goldens). The renderer was written before its unit tests; the terminal-safety test was then checked against the renderer with its control stripping disabled: the title reached the output as `\x1b\\[2J\x1b\\]0;owned\x07Evil\x9b31m Title`, so the test fails without the fix.
- **Piped output is byte-identical:** `test_piped_output_is_the_full_report_byte_for_byte` keeps the run and ledger status the CLI rendered and compares standard output with `report_markdown` of them. `test_output_to_a_file_is_the_full_report_at_a_terminal` covers `--output`.
- **The terminal-safety test:** `test_a_hostile_title_cannot_reach_the_terminal` serves a synthetic page whose title is `\x1b[2J\x1b]0;owned\x07Evil\x9b31m Title` (clear screen, set the window title, BEL, a C1 CSI); the summary's title line has `Evil` and no control character at all.
- **Plain text, and bidirectional controls** (the Owner's changes before committing), each failing first on the escaping version (15 failures): `test_clean_removes_controls_and_leaves_markdown_punctuation` (`<b>`, `[0]`, and backticks print as written); `test_clean_removes_every_bidirectional_control`, once per control (13 cases); `test_a_right_to_left_override_in_a_title_is_removed`, a title `Invoice <U+202E>gnp.exe` that prints as `Title: Invoice gnp.exe` while the Markdown report still holds the character as before; and the platform-line wording in `test_platform_defects_match_their_golden`, which also checks a wrapped line does not repeat its bullet. The three goldens with a platform line or a JSON-LD path were regenerated, and their diff read: only `@graph[0]` without backslashes and the new platform line.

## Step 3: ready for 0.2.0

Reviewed read-only (CHANGELOG against the code, the README against every command's `--help`, RELEASING.md, and `publish.yml` with `ci.yml`).

**Documentation fixed this session:**

- README: the Status line said 0.1.0 (now 0.1.1, the latest release); the full report's sections were described as three; the "Every report starts with" and "Both start with What you can act on" sentences gave the wrong order (the order is header, Subjects, Sites, Summary, Site, What you can act on, then the findings); the 0.1.0 example excerpt is now said to predate What you can act on; `report --run`'s exit 1 now names all three causes; `sample dev-crossposts` is described (a research tool for claims C-7 and C-1b, its exit codes, and a reminder that its map is other people's pages); `store verify`'s exit codes, 3 included, are listed.
- RELEASING.md: step 2 now also sets the README's Status line and says to leave out, or mark, what a patch release already shipped; step 4 commits `README.md` too; step 6 gives the `gh release create --verify-tag` form; the post-release version is `X.Y+1.0.dev0`, not a fixed `0.2.0.dev0`; the trusted-publisher note no longer calls 0.1.0 the first upload.
- CHANGELOG: every item under Unreleased, Fixed (six), was also released in 0.1.1, so they were removed from Unreleased (the Owner's decision): `[0.1.1]` has its own section.

**Not ready, for the release itself:**

- No `[0.2.0] - <date>` section; the version is `0.2.0.dev0`, so `publish.yml`'s tag gate would refuse `v0.2.0` today. RELEASING.md steps 1 and 2 meet both.
- No `v0.2.0` tag; the on-`main` gate passes once the release commit is pushed to `main` and tagged.
- This session's work is uncommitted; `ci.yml` runs the full check list on the tagged commit.
- Nothing in the workflow checks CHANGELOG.md or the README; adding such a gate would be a change to release machinery (audited at `deep`), not made here.
- PyPI's trusted publisher and the `pypi` environment's tag rule cannot be checked locally: check them before tagging, as RELEASING.md says.

## Docs

- README: the quick start shows a sample summary and when `--full` and `--summary` apply.
- `docs/REPORTS.md`: "The summary at a terminal": for people, not a contract; JSON is the contract.
- `CHANGELOG.md`: under Unreleased, Added.
- `docs/DESIGN.md` draft 2.25, section 7, "The summary at a terminal".
- `CLAUDE.md`: the current stage.

## Checks

Before: 1898 tests. After: 1943 (45 new, in `tests/test_summary.py`; 1930 before the Owner's three changes).

| Check | Git Bash | PowerShell |
|---|---|---|
| `uv run ruff check .` | passed | passed |
| `uv run ruff format --check .` | passed | passed |
| `uv run mypy --strict` | passed | passed |
| `uv run pydoclint src tests` | passed | passed |
| `uv run pytest` (3.14) | 1943 passed | 1943 passed |
| `uv run --isolated --python 3.12 pytest` | 1943 passed | 1943 passed |

Two earlier combined runs (all six checks chained into one command, one per shell) stopped making progress during the test suite and were stopped at their time limit, with no failure reported. The first overlapped a read-only review agent's own `uv run pytest` in the same repository. Each check was then run on its own, and every one passed in both shells, as above. The cause of the stalls was not found. After the Owner's changes, one run of the 3.14 suite took 13 minutes with the test process mostly idle (about 40 seconds of CPU at the 10-minute mark, in the fetch tests); the 3.12 run right after took 3 minutes. Nothing in this session touches the fetcher. A third stall, after the Owner's changes, had the same shape: the 3.12 suite chained after the 3.14 suite in one PowerShell command stopped after about 42 tests (the 3.14 suite before it passed); run on its own it passed in 3 minutes. Every stall was the second or later test run in a chained command, and every run on its own passed.

## Deferred

- A per-check defect sentence for "Other people's to fix", if the registry descriptions read poorly in use.
