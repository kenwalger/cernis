# CLAUDE.md

Rules for any session working in this repository.

## Purpose

Cernis is a content discoverability auditor for published articles. Given an article URL, it fetches the page and the things around it, runs deterministic checks, and reports findings backed by evidence. Every finding says whether it was observed, is a recommendation, or cannot be determined, and Cernis never scores a page or predicts an outcome.

## Authority

- `docs/DESIGN.md` is the source of truth. Before changing anything, read `README.md`, then `docs/DESIGN.md` and `docs/adr/`, then `tests/fixtures/README.md`.
- Do not contradict an ADR. If a task seems to require it, stop and ask.
- Record each session in `docs/sessions/SESSION-NN.md` (a follow-up session adds a letter, as in `SESSION-01b.md`): what was built, decisions made, and anything deferred. Session records are not rewritten; a later session supersedes an earlier decision in its own record.
- ADRs are amended with a dated amendment section, never rewritten.

## Current stage

**Phase 1 (scaffold) is built (session 1, 2026-10-28).** The finding and receipt model with its status rules (`src/cernis/model.py`, ADR-001), the no-promise checker (`src/cernis/promises.py`), the check registry with every planned check at version 1 and none implemented (`src/cernis/checks/registry.py`), and `cernis checks`. Session 1b aligned the model with DESIGN.md draft 2: `would_require` for no-attempt questions, `RATE_LIMITED`, receipt `error_kind`, finding `target` and derived `key`, `Snapshot`, and `ChangeClass` (ADR-001 amendment 1).

**Phase 2 (the fetcher) is built (session 3, 2026-10-29).** `src/cernis/fetch/`: robots.txt for Cernis's own user agent, per-host pacing, manual redirects, 429 and 503 retries, a body limit (ADR-003), a conditional-request cache, and one receipt per attempt (ADR-004); `cernis fetch`. Session 3b added the address screen (ADR-005), Cernis's own RFC 9309 matcher (`src/cernis/fetch/rfc9309.py`, replacing `urllib.robotparser`), the overall request deadline, and ADR-006 (429 on robots.txt). Runtime dependencies: httpx (below 0.29) and httpcore.

**Phase 3, part one (foundations) is built (session 4a, 2026-10-30).** `src/cernis/parse/` (parser, extractors, snapshots, on selectolax), `src/cernis/urls.py` (the one URL normalization and `compare_urls`), and final finding keys, which must not change before Phase 5 without an ADR.

**Phase 3 is built (session 4b, 2026-10-30).** The nine peritext checks, fetch outcomes as `NOT_DETERMINABLE` findings, recommendations, a self-validating `Run`, JSON and Markdown reports, `cernis audit`, and the pair map format (`docs/PAIR-MAP.md`). Golden report files are in `tests/golden/`; regenerate them only with `CERNIS_UPDATE_GOLDEN=1`, and read the diff. Session 4d finished Phase 3: path-prefix site types (`[[site]]`, `cernis audit --map`) and standards defects in `peri.lang` and `peri.og.core` (both at version 2).

**Phase 4, part one (the pair check) is built (session 5a, 2026-11-02).** `src/cernis/checks/epitext.py`: `epi.pair.canonical`, `epi.canonical.resolves`, and `epi.og.image.resolves`; the `owned` site type; `cernis pair` and `cernis pairs --map`; one fetch per distinct URL per run (`RunFetches` in `src/cernis/audit.py`); `Run.pairs`. DESIGN.md is at draft 2.5.

**Phase 4 is built (session 5b, 2026-11-02).** `peri.robots.directives`; `epi.robots.access` (`src/cernis/checks/robots_access.py`, crawler list `src/cernis/data/ai_crawlers.toml`); `epi.sitemap.listed` (`src/cernis/sitemaps.py`, `src/cernis/checks/sitemap_listed.py`); `epi.links.resolve` (`src/cernis/checks/links.py`); `ReasonCode.LIMIT_REACHED` (ADR-001 amendment 2); URL sources (`src/cernis/sources.py`: `--from-sitemap`, `--from-dev-user`); `copies` in the pair map; `cernis pairs --from-dev-user`. DESIGN.md is at draft 2.6.

**The first site-wide audit ran (session 5c, 2026-11-02).** Claim numbers fixed (DESIGN.md section 8); `wordpress.entry` 2 (share widgets excluded); site-level findings (`epi.og.image.shared`, `SITE_LEVEL` in the registry) and the report's Summary and Site sections. Real reports go in `reports/`, which is git-ignored. DESIGN.md is at draft 2.7.

**Claim results recorded (session 5d, 2026-11-02).** C-1 falsified (0 of 42 articles with an `AUTHOR` defect), C-3 holds weakly (21 of 21 defects genuine, one type), C-1b proposed; DESIGN.md section 8. The consolidated pre-0.1.0 audit list is `docs/RELEASE-AUDIT.md`. DESIGN.md is at draft 2.8.

**Network-safety fixes (session 5e, 2026-11-02).** 24 of the 28 real findings from the tier comparison (`docs/experiments/2026-11-tier-comparison.md`) are fixed, 4 deferred: more refused ranges and IPv6 translation forms (ADR-005 amendment 1), a bounded DNS lookup, complete-stream and multi-member decoding (ADR-003 amendment 2), robots.txt reading version 2 (`MATCHER_VERSION` 2: a 500 KiB parsing limit), fragments never requested, and tests for the network layer's deadline and TLS paths. DESIGN.md is at draft 2.9.

**Session 6a stopped at the store (2026-11-04).** A whole-fetch time budget (`fetch_timeout`, ADR-005 amendment 2) and an accurate bare `cernis` message are built. The receipt store is not: sovereign-sdk-ledger 1.3.0 has no public way to read entries back (`docs/SDK-FRICTION.md`, 2026-11-04), so C-5 awaits the Owner's decision. DESIGN.md is at draft 2.10.

**The receipt store is built (session 6b, 2026-11-04).** C-5 falsified; the gaps were fixed in the SDK as sovereign-sdk-ledger 2.0.0. `src/cernis/store/` (ADR-002 amendment 1): the ledger store and an in-memory store behind `ReceiptStore`, `cernis runs`, `cernis history`, and `cernis store verify`; DESIGN.md section 5, "The receipt ledger". Claim C-5b holds. DESIGN.md is at draft 2.11.

**Change classification and `cernis diff` are built (session 6c, 2026-11-05).** Snapshots keep their head fields (normalization version 2); `src/cernis/data/head_fields.toml` says who controls each; `src/cernis/history/` classifies page and finding changes with causes. Claim C-2 is falsified: the five WordPress originals' frames differ per request (20 `PLATFORM_RENDERING` events); C-2b is proposed. Session 6d fixed 19 of the 23 findings of the 6c audit (`aud_ZoO0lIpLnb`): causes must be shown, and the classifier version is `2+h1`; C-2's result stands. DESIGN.md is at draft 2.13.

**Frame normalization version 3 and C-2b (session 6e, 2026-11-05).** Hidden input values are left out of the frame (`+n3`); `AUTHOR_FRAME` is a frame change on WordPress or owned pages (classifier `3+h1`); a finding about a head field takes its actor from `head_fields.toml`. Claim C-2b holds (0 change events in five back-to-back runs); C-2c, across days, is proposed. DESIGN.md is at draft 2.14.

**Loose ends, C-2c fixed and started, C-4 held (session 7, 2026-11-17).** Every hidden value stays dropped (decision recorded in DESIGN.md section 3). Recommendations on `UNKNOWN` defects are worded on a condition (`variant_of`, `template_for`; ten check versions moved). Every command writes UTF-8, and `runs`, `history`, and `diff` take `--output`. `cernis evaluate c4` (`src/cernis/evaluate/c4.py`). C-2c is fixed in DESIGN.md section 8; run 1 is `20261117T154815Z-407563`, and runs 2 to 5 follow `docs/experiments/2026-11-c2c.md`. The second full audit is `20261117T155809Z-2105cd` (not a C-2c run); C-4 holds over it. A run keeps one snapshot per receipt. DESIGN.md is at draft 2.15.

**C-2c falsified, normalization version 4, the same-article rule (session 8, 2026-11-30).** C-2c is recorded in DESIGN.md section 8 (40 of 40 page diffs changed, 0 finding changes); its result is never rewritten. DEV's render timestamps are recorded on snapshots but not hashed (`unhashed_head_fields`; `dev.article` 2, `+n4`). `epi.pair.canonical` 2: a redirect counts only when it lands on the same article as the copy, by title; `compare_urls` is unchanged for every other check. The November 17 false negative is under C-3's notes. C-2d is drafted under Proposed. DESIGN.md is at draft 2.16.

**The WordPress frame identified, C-2d fixed (session 8b, 2026-12-01).** Two captures of one original differ only in the sidebar's Calendar widget (it marks today), a real visible change, so no normalization rule was added and the normalization stays at version 4 (DESIGN.md section 3). C-2d is fixed in DESIGN.md section 8 with falsifiers (a) `UNKNOWN` causes and (b) `UNCLASSIFIED` page changes; its procedure is `docs/experiments/2026-12-c2d.md`, window not chosen. DESIGN.md is at draft 2.17.

**The GEO/AEO checks (session 9, 2026-12-01).** `src/cernis/checks/geo.py` (`peri.jsonld.article`, `peri.dates`, `peri.author`, `peri.content.served`) and `src/cernis/checks/llms_txt.py` (site-level `epi.llms_txt`), each at version 1, with sources cited in DESIGN.md section 4. Claim C-6 is fixed in section 8; the first full audit after them is in `docs/experiments/2026-12-geo-review.md`, awaiting the Owner's review. DESIGN.md is at draft 2.18.

**C-6 not evaluated (session 9b, 2026-12-01).** The Owner changed kenwalger.com (a `BlogPosting` JSON-LD block and author `meta` on every post, the display name, and robots.txt `Sitemap:` lines) before reviewing the sheet, so C-6 is recorded as not evaluated (DESIGN.md section 8), and the sheet stays as the run's record, with an "After the review sheet" entry. Why a scheduled post's modified date precedes its published date is in DESIGN.md section 4 (`peri.dates`, unchanged). DESIGN.md is at draft 2.19.

**C-7 and C-1b (session 10, 2026-12-01).** `cernis sample dev-crossposts` (`src/cernis/sample.py`) reads one UTC day of DEV's latest feed, never an article, and writes a pair map and counts. C-7 holds (2,156 of 6,741 articles on 2026-11-30 have a canonical off dev.to). C-1b, amended before its audit to declare originals on hosts the author deploys `owned`, holds: 13 of 25 pairs (52%) have an author-actionable finding; 0 of 25 as a stranger runs Cernis (every original generic). Aggregates only in `docs/experiments/2026-12-c1b.md`; per-article results stay in `reports/`. `epi.sitemap.listed` already read every `Sitemap:` line; tests now say so, and its version is unchanged. DESIGN.md is at draft 2.20.

**Platforms and the assumed default (session 11, 2026-12-01).** `src/cernis/platforms/` (`base.py` the `Platform` protocol, `builtin.py` thirteen built-ins with sources in DESIGN.md section 3, `registry.py` loading from the `cernis.platforms` entry-point group and the selection order); `docs/PLATFORMS.md`. `SiteType` is an open, interned type with `hosted` added. An unrecognized site is `owned`, assumed, stated once per site in the report header and the JSON `sites`. The generic extractor (version 2) finds a body by the `<article>`, `<main>`, h-entry rule. Every check but `epi.pair.canonical` moved up one version; on `hosted` pages the article body's findings are `AUTHOR` (the Owner's decision); itch.io is built in and a host match is carried through a redirect (platforms version 2); classifier `4+h2+p2`. The standard audit `aud_vWg8iLHbi7` (18 of 19 accepted) hardened the plugin boundary. The stranger's-view information run recovered 16 of 25 pairs (15 with platforms version 2, derived) (`docs/experiments/2026-12-c1b.md`). DESIGN.md is at draft 2.21.

**Release 0.1.0 prepared (session 12, 2026-12-02).** Version `0.1.0` in `pyproject.toml` (and `uv.lock`); Alpha, Python 3.12 to 3.14, project URLs, `idna<4` and `selectolax<2`. The README is written for a stranger (quickstart, an example report excerpt, PyPI install first, absolute links only), `CHANGELOG.md` has `[0.1.0] - YYYY-MM-DD` with highlights first, `docs/REPORTS.md` states the report-format policy (JSON `format_version` 1), and `docs/RELEASING.md` checks PyPI's trusted publisher before tagging. The wheel was built, checked, installed, and run outside the repository. Not tagged or published: the Owner releases.

**The HTML report, What you can act on, and `--fail-on` (session 13, 2026-12-02).** `src/cernis/report/html.py` (escape-by-default builder, no script, strict CSP), `src/cernis/report/actionable.py` (the set, and `--fail-on`), and `src/cernis/report/layout.py` (the arrangement both reports for people share). `--fail-on` exits 4. Golden `tests/golden/audit.html`. Example `docs/examples/report-example.html` (renamed `report-after.html` in session 14). No check changed. DESIGN.md is at draft 2.22.

**Re-rendering stored runs, and the report fixes (session 14, 2026-12-02).** Entry schema 2 (`ENTRY_SCHEMA_VERSION` 2; schema 1 still read): run records keep `command` and each source's `receipt_ids` and `notes`. `src/cernis/store/rebuild.py` and `cernis report --run` (JSON byte-identical, or exit 3 naming what an older run lacks; Markdown and HTML say "not recorded" where it applies); `cernis runs --limit`. Report fixes in `src/cernis/report/layout.py` (action items, per-target tables, pair headings, the article sentence) and both renderers; `--expanded`. The example map `docs/examples/cernis-map.toml` (`cernis pairs --help`); examples `report-before.html` (rendered from the store) and `report-after.html`. No check changed. DESIGN.md is at draft 2.23.

**One finding per link target, and no tracebacks (session 14b, 2026-12-02).** `epi.links.resolve` 5 deduplicates by `normalize_url` and records every occurrence; a `RunError` from a trailing-slash or percent-encoding duplicate had crashed `audit`, `pair`, and `pairs` (0.1.0 too). `main` catches any unexpected exception: one line, exit 70 (`EXIT_INTERNAL_ERROR`), `--debug` for the traceback. The DEV listing reads the cached copy on a 304 (it had stopped there, so every run after the first listed nothing), and `pairs` says why it has nothing to audit. A 0.1.1 patch carrying the four fixes is prepared on `release/0.1.x` (worktree `..rnis-0.1.x`, uncommitted), stopped before the tag: the publish workflow requires the release commit on `main`, so the Owner chooses how (`docs/sessions/SESSION-14b.md`); On a 304 every check reads the cached response's status and headers, which the cache now keeps (`FetchResult.answer`; older entries are no cache); `epi.canonical.resolves` 4, `epi.llms_txt` 3, `peri.robots.directives` 4, normalization `+n5` (a cached page's charset; history reads the change as `CHECKER`). C-2d's runs start from this build. DESIGN.md is at draft 2.24.

**0.1.1 released (2026-12-02)** from `release/0.1.x` (worktree `..\cernis-0.1.x`), recorded in `main`'s history by a `-s ours` merge so the publish workflow's on-`main` check passes; the procedure is `docs/RELEASING.md`, "Patch releases from a maintenance branch". `.gitattributes` keeps `tests/fixtures` and `tests/golden` at LF, so a default Windows clone passes the tests.

**The summary at a terminal (session 15, 2026-12-08).** `src/cernis/report/summary.py`: `audit`, `pair`, `pairs`, and `report --run` print a plain-text summary only for Markdown, no `--output`, and a terminal; `--full` and `--summary` override (both at once, or `--summary` with html or json, exit 2). Piped and `--output` output is unchanged. Page text is stripped of control and bidirectional characters, not Markdown-escaped. Goldens `tests/golden/summary-*.txt`. No check changed. DESIGN.md is at draft 2.25.

**Release 0.2.0 prepared (session 15b, 2026-12-08).** Version `0.2.0` (`pyproject.toml`, `uv.lock`), `CHANGELOG.md` `[0.2.0] - 2026-12-08`, README Status 0.2.0. The examples are the home-page runs `20261208T230302Z-b47b7c` (before) and `20261209T000051Z-ac3866` (after), same build and check versions, rendered from the store. Not tagged or published: the Owner releases (`docs/sessions/SESSION-15b.md`). After it, `uv version 0.3.0.dev0`.

**C-2d pinned to the published build (session 16, 2026-12-09).** Amendment 1 of `docs/experiments/2026-12-c2d.md`, before any data: every run and every diff uses `uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0`, from `$HOME\cernis-c2d` with its own store, never the working copy; the recorded build (wheel SHA-256, check versions, `+n5`, classifier `4+h2+p2`) and a per-run check that voids a mismatched run. The instruction sheet is `docs/experiments/2026-12-c2d-instructions.md`. No code changed.

**Next:** C-2d's five runs from the instruction sheet, suggested December 25 to 29 at 18:00 UTC, with December 30 to January 1 spare; the rest of Phase 6 (DESIGN.md section 10).

## Principles (DESIGN.md section 2)

1. Keep what was observed, what is recommended, and what cannot be determined apart. Every finding has a status (`OBSERVED`, `RECOMMENDATION`, `NOT_DETERMINABLE`) and, separately, an actor (`AUTHOR`, `PLATFORM`, `UNKNOWN`).
2. No scores, grades, or summary numbers. The run summary gives plain counts only (each article's `AUTHOR` defects, and how many articles have any), never weighted or turned into a percentage.
3. No predicted outcomes. A recommendation says what to change and why, never what will happen. The no-promise test makes this a build failure.
4. A defect violates a published standard or the author's stated intent, never a style convention. Lengths are facts, not defects.
5. Absence is evidence. A check records what it searched for, not only what it found.
6. Findings are receipts: URL, time, response hash, evidence, and check version.
7. Deterministic first. No model or LLM in the loop.
8. Polite by default: only content principle 9 allows, an honest user agent, robots.txt respected, paced requests, a cache.
9. Audit content you are authorized to audit: your own, or a client's with their permission. Someone else's public pages only in a small, polite sample (robots.txt respected, normal pacing), for example to test claim C-1b.
10. Facts are not defects after the fact: a claim's result never reclassifies findings to rescue the claim.

## Code standards

- Python 3.12+, managed with uv, src layout. American English.
- All functions, methods, and module-level variables have complete type hints, including return types, in `src/` and `tests/`.
- Every public module, class, function, and method has a Sphinx-style (reST field list) docstring: `:param name:` for every parameter, `:return:`, `:raises:` for exceptions the caller should handle, no `:rtype:` (hints carry it). Dataclass fields are documented as `:param:` in the class docstring.
- Configuration is in `pyproject.toml`: ruff (including ANN and D), mypy strict over `src/` and `tests/`, pydoclint in Sphinx style.
- Model types are frozen dataclasses that validate in `__post_init__` and raise `ModelError` with a message naming the field and the rule.
- Every recommendation template goes in `cernis.checks.recommendations.TEMPLATES`. The test suite fails on a template defined anywhere else, and on any template that contains outcome language.
- Bump a check's `version` in the registry whenever its behavior changes.

## Tests

- Tests never touch the network.
- Fixtures are synthetic and hand-written, never captured from real pages (`tests/fixtures/README.md`).
- The suite must pass from plain PowerShell as well as from Claude Code's shell. On Windows, `bash` on `PATH` may be the System32 WSL launcher; the release gate tests find Git for Windows' bash themselves, skip with a reason when no usable bash exists, and fail instead of skipping in CI.
- All of these must pass before finishing:
  1. `uv run ruff check .`
  2. `uv run ruff format --check .`
  3. `uv run mypy --strict`
  4. `uv run pydoclint src tests`
  5. `uv run pytest`
  6. `uv run --isolated --python 3.12 pytest` (the declared floor; the project venv may run a newer Python)

## Decision Engine audits

An audit artifact contains real code only: the diff or the files themselves, never summaries or pseudocode. In Session 5b, six of one voice's nine findings described code that did not exist, because parts of the artifact were summarized; each had to be rejected against the real source. If an artifact is too large, audit fewer files in full rather than more files in summary.

## SDK friction

Cernis is a real-world test of the Sovereign Systems SDK. Record every rough edge in the SDK in `docs/SDK-FRICTION.md` when it happens.

## Credentials

Never read or print `.env` files or tokens. Cernis needs no credentials in the MVP.

## Writing

No em-dashes in any prose, docs, code comments, commit messages, or generated reports. Use a colon, comma, parentheses, or a new sentence instead.

## Attribution

Do not add AI attribution anywhere: no `Co-Authored-By` trailers, "Generated with" lines, session links, or similar credits in code comments or commit messages.

## Git workflow

Never commit. The author commits. Write the message to `commit-message.txt` and stop.

## Audit Policy

Audit policy: ask.