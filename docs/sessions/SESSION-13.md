# Session 13: the HTML report, What you can act on, and `--fail-on`

**Date:** 2026-12-02
**Phase:** 0.2.0 reporting (DESIGN.md section 7)
**Version:** 0.2.0.dev0 (unchanged)

This session added a report for people in HTML, a short "What you can act on" section in both reports for people, and exit codes for automation. No check, extractor, or platform changed: the renderers present the report model the run already holds. The JSON report is unchanged (`format_version` 1). One real request set was made: the audit of the Owner's own post for the example report (Step 5), into a temporary store. Nothing was committed.

## Step 1: What you can act on

- **The set** (`src/cernis/report/actionable.py`): `OBSERVED` with `defect` true and actor `AUTHOR`, plus `RECOMMENDATION` with actor `AUTHOR`, in the run's order. Nothing else: a `PLATFORM` or `UNKNOWN` defect (a hosted page's template, say) is not in it, and a not-determinable finding never is. It is a view: no finding is created, removed, or reclassified.
- **The arrangement** both reports for people share is `src/cernis/report/layout.py` (`page_groups`, `report_title`): each pair as one group (original, copy, then the pair check), then each other page. The Markdown renderer was moved onto it; its output was byte-identical apart from the new section, checked in the golden diff.
- **Markdown:** `## What you can act on (N)` after Summary and Site, before the full findings. Each item: the summary, the check id, a recommendation's `Based on:` observations by check and summary, and the evidence inline. With any site assumed `owned`, the first line is "Some pages were assumed to be yours; declare them to confirm.", once. Empty, the section is the heading and "Nothing here for you to act on." and nothing more.
- The Markdown golden (`tests/golden/audit.md`) changed only by the new section (10 items: the DEV copy's two broken links and their recommendations, then the two-canonicals page's defects and recommendations), regenerated and read. `test_the_markdown_report_has_the_header_and_three_sections` now lists the new heading.

## Step 2: the HTML report

- `--format html` on `audit`, `pair`, and `pairs`, to standard output or `--output`, always UTF-8 (the existing writer).
- **One file**, `src/cernis/report/html.py`: the stylesheet is in one `<style>` element; the Cernis mark is inline SVG (the three paths of `img/cernis-mark-light.svg`, colored by the theme); no font, image, script, or other request.
- **Structure, in order:** header (mark, title, run id, Cernis version, start and finish, the ledger tip or "Ledger: not recorded:" with the reason); Sites (type and selection; an assumed site labeled "Assumed" with its note); Summary (a `<dl>` of plain counts and AUTHOR defects per article; no percentage, meter, or progress bar); What you can act on (a `<details open>`); All findings (site-level first, then by page with pairs together, then by status in the Markdown order); footer (every receipt: id, URL, status, fetch time, body SHA-256; then "Observed, recommended, and not determinable are kept apart. No scores. No predicted outcomes.").
- **Each finding is a `<details>`** with `id` its finding id (`#f-001`). Closed: status badge, a "Defect" mark when it is one, the actor, the check id, the target, and the summary. Open: the finding id, check and version, a recommendation's rationale and its `Based on` observations as links to their anchors, a not-determinable finding's question, reason code, and what it would need, and the evidence (location; the value, or what was searched for and that none was found; a link to its receipt row).
- **Badges** follow the line rule as the session prompt set it: solid (filled) for observed, outlined for a recommendation, dashed for not determinable, color second. This is the rule of DESIGN.md section 11. BRAND.md's paragraph on the reports sketched otherwise (a filled blue badge for a recommendation, an outlined one for not determinable); it was first left alone and then corrected, below.
- **Themes:** light by default (BRAND.md's Ink #111111, Afterword Blue #477AA3, Mist #C9D3DC on white), dark through `prefers-color-scheme` (Paper #F2F2F2, light blue #689BC3, Slate #34495A on #0D1117). Print uses the light palette.
- **Contrast** (WCAG 2.2 relative luminance, computed by `contrast()` and asserted for every pair in `TEXT_PAIRS` by a test): light 18.88 (text on white), 7.56 (muted on white), 17.74 and 7.10 (text and muted on the card surface), 18.88 (the observed badge's inverse), 12.44 (text on the not-determinable badge's Mist); dark 16.90, 10.46, 15.45, 9.56, 16.90, and 8.35. The brand blue is 4.58:1 on white but 4.31:1 on the light card surface, so it fails as body text there; it is used only for borders, rules, and the focus outline (all at least 3:1, the non-text minimum), never for text. In dark it is 6.37 and 5.82.
- **Accessibility:** `<header>`, `<main>`, `<section aria-labelledby>`, and `<footer>` landmarks; headings in order; `<details>`/`<summary>` work from the keyboard with no script, and the focus outline is 3px; the receipt table has `<th scope="col">`; long tokens wrap (`overflow-wrap: anywhere`), so nothing scrolls sideways at phone width.
- **The HTML golden** is `tests/golden/audit.html` (1,616 lines; block elements end a line so it diffs readably), with `<CERNIS_VERSION>` in place of the running version, through the same `check_golden` as the others.

**No template engine.** The session prompt asked for "the template engine's autoescaping". Cernis had no template engine, and adding Jinja2 would add a runtime dependency whose safety rests on its autoescape setting and on no `|safe` or `Markup()` ever reaching page text. Instead the module builds elements with `el()`, which escapes every string it is given (text and attribute values, with `quote=True`) and has no way to mark a string safe; only a `Markup` the module itself built passes through unescaped, and nothing in the module wraps page text in `Markup`. The one rule is small enough to read in full. The only literal markup is the head's constant `<meta>` tags and the stylesheet, which no page data reaches.

## Step 3: safety with untrusted content

- Every page-derived value goes through `el()`; none is ever wrapped in `Markup`.
- `link()` makes an `<a>` only for an absolute `http` or `https` URL with a host and no whitespace or control character, with `rel="noopener noreferrer nofollow"`; anything else (`javascript:` in any case, `data:`, `vbscript:`, scheme-relative `//host`) is shown as text in a `<span>`.
- Page HTML is never embedded: evidence is text.
- `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">` and `<meta name="referrer" content="no-referrer">`. No `script-src`, so scripts fall back to `default-src 'none'`.
- Values longer than 160 characters are cut, followed by "... (N characters)".
- **Hostile tests** (`tests/test_html_report.py`, each a synthetic page declared `owned`, audited and rendered): a title with `<script>alert(1)</script>`; JSON-LD holding `</script>` and an `onerror` image; a `javascript:` URL as a link in the article and as the canonical; attribute-breaking quotes in a meta value; a 9,999-character value. Plus `link()` on each bad scheme, and one combined test that parses the whole report with `html.parser` and finds no `script`, `iframe`, `object`, or `embed` element, no `on*` attribute, and no `href`, `src`, `action`, or `formaction` that is not `https://`, `http://`, or `#`.

## Step 4: `--fail-on` and exit codes

**Exit codes before this session** (read from `src/cernis/cli.py`):

- `audit`, `pair`, `pairs`: 0 ran and recorded; 1 ran but not recorded, recorded with the anchor unwritten, or a `StoreError`; 2 usage (argparse), nothing to audit, a URL that cannot be fetched at all, a source that cannot be listed, the store locked by another command, or the report unwritable.
- `store verify`: 0 verified, 1 failed, 3 not determinable. `evaluate c4`: 0, 1, 2. `sample`: 0, 1, 2. `fetch`: 0, 2. `runs` and `history`: 1 on error. `diff`: 1, 2.

**Added:** `--fail-on never|author-defect|author-actionable|any-defect` on `audit`, `pair`, and `pairs`, `never` by default. `author-defect` is any `AUTHOR` defect, `author-actionable` any finding in What you can act on, `any-defect` any observed defect. When the condition is met the report is still written in full and the command exits **4** (`EXIT_FAIL_ON`), which no command returned before. Not-determinable findings never meet a condition. An error code (1 or 2) wins: the condition is applied only when the code would otherwise be 0. Each command's `--help` ends with the exit codes (`EXIT_CODES`, as the parser's epilog); the README and DESIGN.md section 7 list them.

`--list-only` with `--format html` is refused as a usage error (2) before any request: a listing is written as Markdown or JSON.

## Step 5: the example report

- One audit of `https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/` (the Owner's own post, principle 9) with `--site-type wordpress --format html`, into a temporary store and cache in `%TEMP%\cernis-example-13`. It ran three times while the stylesheet was corrected (runs `20261202T150857Z-206aed`, `20261202T151057Z-066637`, `20261202T151241Z-27a22e`, all from the same cache with conditional requests, robots.txt respected); the file kept is the last. Exit 0, recorded, `cernis store verify`: VERIFIED.
- `docs/examples/report-example.html` (about 60 KB) and `docs/examples/README.md`.
- The post has nothing to act on: the section reads "Nothing here for you to act on." 55 findings: 51 observed (one site-level, `epi.llms_txt`), 0 recommendations, 4 not determinable.
- **Checked offline**, by parsing the file: no `img`, `script`, `link`, `iframe`, `object`, `embed`, `video`, `audio`, `source`, or `base` element, no `src`, `srcset`, `poster`, or `data` attribute, no `url(` or `@import`, no `on*` attribute, every `href` `http(s)` or `#`, and the CSP above.
- **Opened in a browser** (headless Chrome, a throwaway profile, the local file): light at 1280px, dark (`preferredColorScheme`) at 1280px, phone width at 360px (in an iframe, since headless Chrome will not lay out narrower than 500px: a first "390px" shot was a 500px page cropped), and printed to PDF from dark mode. Seen and corrected: long URLs and the ledger hash overflowed at phone width (fixed with `overflow-wrap: anywhere` on the body and `min-width: 0` on the header's text), and the open "What you can act on" summary put its marker on a line of its own above the heading (fixed by making the heading inline). After the fixes: no horizontal overflow at 360px, both themes legible, the badges distinct, the print in the light palette. The synthetic golden report was viewed the same way, since it has all three badge kinds and a populated What you can act on.
- **Print limitation:** a closed `<details>` stays closed in print, and with no script CSS cannot open it, so a printed report shows each finding's closed line and only the evidence the reader opened. Deferred.

**A "before" example from stored run `20261201T184701Z-750291` (not built).** That run is in the main store, made by 0.1.0.dev0: 44 subjects (22 of the Owner's pairs), 1,924 observed, 46 recommendations, 55 not determinable. The store holds everything the renderer needs (every receipt, snapshot, and finding as dictionaries, and a run record with subjects, pairs, sources, sites, platform skips, and the anchor status), but nothing reads a whole `Run` back: `cernis runs` and `history` read summaries. Rendering it would take:

1. A `run_from_entries(entries, run_id) -> Run` that inverts `receipt_as_dict`, `snapshot_as_dict`, `finding_as_dict`, `site_as_dict`, and `skip_as_dict`, rebuilding the frozen model types (which validate in `__post_init__`, so a run from an older version that fails today's rules would be refused, which is the honest outcome), with a round-trip test: run, entries, run, equal.
2. A read-only command, for example `cernis report --run <id> --format html|md|json`, verifying the ledger first and passing its status to the header.
3. A decision on old runs: the findings carry their own check versions and would be shown as recorded, never re-run or reclassified (principle 10); the header would show the Cernis version that made the run.

No network, and roughly a module and a command with tests. Asked for, not built.

## Step 6: docs

- `README.md`: the Quickstart names What you can act on; "Reports" (md and html for people, json for programs, the example), "Exit codes, for automation" (the table and `--fail-on`), and "The receipt store" as its own heading; the example linked under Documentation.
- `docs/REPORTS.md`: "HTML and Markdown are for people; JSON is the contract", the reports for people, What you can act on, the HTML report's safety, and the exit codes.
- `docs/DESIGN.md`: draft 2.22; section 7, the `--format html` and `--fail-on` options and "Reports and exit codes (Session 13)".
- `CHANGELOG.md`: Added and Changed under Unreleased.
- `CLAUDE.md`: "Current stage" and "Next".

## Tests

Before: 1,769. After: 1,811 (42 new), passing all six checks in Git Bash and in Windows PowerShell 5.1; after the audit fixes, 1,819 (8 more), passing all six in both shells again. New: `tests/test_actionable.py` (7), `tests/test_html_report.py` (17), `tests/test_fail_on.py` (18).

**Failed first, on behavior:** every test in the three new files was written before its code and run against stubs (`report_html` returning `""`, `link` returning its argument, `contrast` returning 0, `EXIT_FAIL_ON = 99` with no option), and failed on behavior, not import. `test_list_only_refuses_html_before_any_request` was written after its first version (a refusal after the listing's fetch), so it was shown to fail by disabling the new early check: the fetcher was built, and the test failed; then the check was restored.

## Deferred

- The print limitation above (closed findings print closed).
- The "before" example from a stored run, and the `run_from_entries` it needs.

## Correction: BRAND.md's badge sketch

After the first summary, the Owner asked for BRAND.md to match DESIGN.md section 11. Its paragraph "The same idea in the reports" had sketched a solid blue badge for recommendations and an outlined badge with the Mist or Slate fill for not determinable, which contradicted section 11 (solid for observed, outlined for a recommendation, dashed for not determinable). It now states section 11's rule, the colors of each badge as the HTML report draws them (solid Ink or Paper; a blue outline around an empty interior; a dashed blue line with the Mist or Slate fill), and a dated note of the correction. The description of the mark's three bands is unchanged: the badges are not the mark. DESIGN.md section 7's sentence saying BRAND.md was left unedited, and the HTML module's docstring, now cite section 11. The report itself did not change.

## Audit

Proposed, not run (policy: ask): a **standard** Decision Engine audit, since the change is multi-file and substantive and its trust-boundary input is rendered into a document people open in a browser. The artifact would be the real files whole: `src/cernis/report/html.py`, `actionable.py`, `layout.py`, the diffs of `markdown.py`, `report/__init__.py`, and `cli.py`, and `tests/test_html_report.py` (the hostile-content tests), `tests/test_fail_on.py`, and `tests/test_actionable.py`. It costs credits. Awaiting the Owner's yes.

The Owner approved it. Run **`aud_gO4V7kj0OU`**, standard, on that artifact as proposed (79,426 characters of real files and diffs, no summaries). Three voices: Voice 1 "has gaps" (5 minor findings), Voice 2 "solid" (none), Voice 3 "has gaps" (5 minor findings; its answer was malformed JSON, so the panel shows no verdict for it, but its findings were readable and were adjudicated like the others). The service noted that billing skipped Voice 2; its verdict was delivered. No finding was blocking, critical, or major.

### Adjudication

Each finding was checked against the real source before it was accepted or rejected.

| Finding | Decision | What was done, or why not |
|---|---|---|
| V1 f1 (a), V3 f2 (1): the quotes test puts quotes in a title, shown as text, so no attribute is tested | Accepted | `test_quotes_cannot_break_out_of_an_href` audits a page whose URL holds `"`, `'`, and `onmouseover=`, and checks the parsed `href` keeps them and no handler appears; the title test is renamed `test_quotes_in_text_stay_text` |
| V1 f1 (b), V3 f2 (4): the JSON-LD fixture closes its own `<script>`, so the value may never reach the report, and the OR assertion passes vacuously | Accepted | The fixture is now valid JSON-LD whose headline decodes (from `<` escapes) to `</script><img src=x onerror=alert(1)>`; the test asserts that exact escaped text is in the report |
| V1 f1 (c): no browser test records network requests | Rejected | The suite has no browser and never touches the network (CLAUDE.md); the report holds no element or CSS that can load anything (asserted by `test_the_report_is_one_self_contained_document` and `assert_inert`), the CSP forbids it, and the example was opened in Chrome and parsed for loaders (Step 5) |
| V1 f2, V3 f3 (`--fail-on` only through `audit`; reports checked only by heading or existence) | Accepted | `test_pair_and_pairs_exit_with_the_fail_on_code`; every exit-code test now checks the report's last section; `test_the_report_is_the_same_whether_or_not_the_condition_is_met` compares the body of the report with and without a met condition; `EXIT_FAIL_ON == 4` asserted literally |
| V3 f3: the `ValueError` branch of `fail_on_met` is untested | Accepted | `test_an_unknown_condition_is_refused` |
| V3 f3: the golden test could pass when the file is missing | Rejected | `check_golden` (`tests/test_reports.py`) reads the file and raises when it is absent; it failed that way earlier this session before the golden existed |
| V1 f3: help says "a URL that cannot be fetched at all" is exit 2, but a timeout exits 0 | Accepted | `FetchError` is raised only by `url_problem`, before any request (`src/cernis/fetch/client.py`): a URL that is not absolute `http` or `https`, or has user information. The help, README, REPORTS.md, and DESIGN.md now say "a URL Cernis will not request at all", and that a timeout or an error answer is a not-determinable finding |
| V1 f4: repeated scans of the findings per part | Rejected | The largest stored run (`20261201T184701Z-750291`, 2,025 findings, 44 subjects, 22 pairs) means about 66 parts times 4 passes over 2,025 findings, roughly half a million comparisons, well under a second; the Markdown renderer has had the same shape since Session 4b. Not worth an index now |
| V1 f5: standalone pages skip from `h3` to `h5` | Accepted | Status headings are `h4` under a page's heading and `h5` under a pair's part heading; `test_headings_never_skip_a_level` checks both a multi-page and a single-page report. The HTML golden changed only in those headings; the example was re-rendered |
| V3 f1: the docstring says no string can be marked safe (but `Markup` is public) and that long values are cut (only evidence values are) | Accepted | The module docstring now says `Markup` is the one unescaped path and is built only from markup the module wrote, that evidence values over 160 characters are cut, and that other long text is shown whole and wraps (the Step 3 requirement allows wrapping or truncating) |
| V3 f2 (2): no test of quotes, whitespace, or control characters in a linked URL | Accepted, and a gap found | `test_a_url_with_a_space_or_a_control_character_is_text`. It found that DEL (U+007F) was not refused by `link()`; it now is, with tab, newline, space, and C0 controls |
| V3 f2 (3): hostile platform evidence, receipt errors, and the Markdown section are untested | Rejected | Each reaches the HTML only as a string child of `el()` or through `link()`, both tested directly, and the whole-report parse test is the net; the Markdown report is text, escaped by the existing `escape` |
| V3 f2 (5): `assert_inert` ignores `style`, `srcset`, `xlink:href`, and `http-equiv` | Accepted | `assert_inert` now rejects any `style`, `srcset`, or `xlink:href` attribute, and any `http-equiv` other than the Content-Security-Policy |
| V3 f4: Markdown's `by_id[ref]` raises `KeyError` on a `based_on` id not in the run, where HTML skips it | Rejected | `Run` validation refuses a run whose `based_on` names a finding not in it (`src/cernis/model.py`, run assembly), and a recommendation's `based_on` is non-empty by the model's rule, so neither case can reach a renderer; the existing Markdown `_render` relies on the same guarantee |
| V3 f5: `--fail-on` counts sites only assumed to be the author's, unsaid | Accepted | The `--fail-on` help says assumed pages count; when a met condition's run has an assumed site, the command prints "the --fail-on condition was met on sites Cernis only assumed to be yours; declare them to confirm" on standard error (`ASSUMED_MET`); README, REPORTS.md, DESIGN.md, and the changelog say so. The set itself is unchanged: an assumed `owned` site's findings are `AUTHOR`, as Session 11 decided |

**Totals:** 15 items from 10 findings (two findings were split into parts): 10 accepted, 5 rejected.

**Failed first:** each accepted behavior change had its test fail before the fix: the help wording, the heading levels, DEL in `link()`, and the assumed note. The note's first test passed vacuously, because pytest's temporary path holds the test's name ("assumed") and that path is printed on standard error; it was rewritten to match the exact note text and then failed as it should. `pair` and `pairs` already exited 4: that test adds coverage, not a fix.

**The example report** was re-rendered once for the heading change: run `20261202T155228Z-5e7363`, the same page and options, into a fresh temporary store (verified, then deleted). It has the same 55 findings and nothing to act on, and it was parsed again for loaders (none).
