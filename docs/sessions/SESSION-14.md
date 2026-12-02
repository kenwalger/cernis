# Session 14: re-rendering stored runs, six report fixes, and an easier `pairs`

**Date:** 2026-12-02
**Phase:** 0.2.0 reporting (DESIGN.md section 7)
**Version:** 0.2.0.dev0 (unchanged)

The Owner read three real HTML reports (the committed example, an audit of his home page, and a pair report with 111 findings) and found six problems in how they read. This session fixed them, added `cernis report --run` to render a stored run again from the store alone, rendered the December 1 run as a "before" example, and made `pairs` easier to start. No check, extractor, or platform changed. The JSON report is unchanged (`format_version` 1). No real request was made: the "before" example was rendered from the store, and the map for the Owner's cross-posts is written but not run. Nothing was committed.

## Step 1: what a stored run holds, and `cernis report --run`

### What a stored run holds

Read from `src/cernis/store/` and checked against all 25 runs in the main store (read-only: verified, then read):

- **Every entry's record is exactly what the JSON report writes** for that receipt, snapshot, or finding (`receipt_as_dict`, `snapshot_as_dict`, `finding_as_dict`), and the run record holds the run's id, times, Cernis version, subjects, pairs, sources, counts, and (since Session 11) sites, platform skips, and the classifier version. Findings keep their check versions, evidence, and receipt ids; receipts keep their URLs, statuses, times, and body hashes.
- **The ledger status** is not stored as such, but it can be rebuilt: the tip after a run is its run record's own entry (the run record is written last, under the single writer), whose hash the ledger SDK returns with each entry; what the check before the run found is its `anchor_status`. The one thing that cannot always be known is whether the anchor was written after the run: it is known when the next run's check found the anchor at the tip, or, for the last run, when the store's verified anchor is that run's entry.
- **What was missing** (the Session 13 record said the store held everything; that was not so):
  - every run stored before Session 11 (all 23 runs before today, all 0.1.0.dev0) has no `sites` or `platform_skips` in its run record, and snapshots without `site_type` and `platform` (the oldest also without `head_fields` or `unhashed_head_fields`);
  - the first two runs have no `anchor_status`;
  - **every run with a source** (`--from-sitemap`, `--from-dev-user`) kept only each source's `kind`, `query`, and `listed`, never its `receipt_ids` or `notes`, in every version up to this session, including 0.2.0.dev0 before this change. Four stored runs have a source, among them `20261201T184701Z-750291`.
  - The command that made a run (`audit`, `pair`, `pairs`) was never stored.
- **Today's two runs** (`20261202T160859Z-088559`, `20261202T162232Z-2d3f18`, no source) lack nothing. All 25 runs rebuild under today's model.

The Owner was asked before building around the gaps, and decided:

1. **Record what was missing from now on: entry schema 2.** A new run record keeps `command`, and each source's `receipt_ids` and `notes` (everything the JSON report says about a source). `ENTRY_SCHEMA_VERSION` is 2, at the Owner's request (adding keys alone would not have required it under the rule), and `READABLE_SCHEMA_VERSIONS` is (1, 2): schema 1 entries are still read, and no past entry is rewritten. Each entry read back now carries its chain hash (`StoredEntry.entry_hash`).
2. **The conditions, and how each is shown:**
   - *The JSON report of a new `audit`, `pair`, or `pairs` run is unchanged:* `report_json` was not touched; the Markdown and JSON goldens' JSON is byte-identical (only `audit.md` and `audit.html` changed, for Step 3), and `test_a_new_run_record_keeps_its_command_and_its_sources` checks that the stored sources equal the JSON report's.
   - *History and the classifier ignore the new keys:* `test_history_and_diff_see_no_change_from_the_new_keys` stores a schema 1 run (written as 0.1.0.dev0 wrote it) and then a schema 2 run of the same page, and `cernis diff` finds no finding changes and nothing `UNCLASSIFIED`.
3. **JSON from a run that lacks part of it is refused, with exit 3.** Exit 2 is the usage-error code, and missing data is not a usage error; 1 is a failed or unreadable store. 3 is the code `store verify` already uses for "not determinable" (a chain with no anchor to check it against), and a JSON report the store cannot determine is the same kind of answer. The message names what is missing and points to `--format md` or `--format html`.

### The command

```text
cernis report --run <run id> [--store <dir>] [--format md|markdown|html|json] [--output <file>]
              [--expanded] [--fail-on never|author-defect|author-actionable|any-defect]
```

- `src/cernis/store/rebuild.py`: `stored_report(entries, run_id, anchor=...)` reads a run's records back into the model (each finding with its recorded check version, the run with its recorded Cernis version; a finding's stored key must equal the key it derives), rebuilds the ledger status, and lists what the run lacks (`MISSING_*`, defined in `src/cernis/report/layout.py` so the store can import them without a cycle).
- The store is verified first, by the same reader as `runs`, `history`, and `diff`; a failure is printed and the exit is 1, as for them.
- An unknown run id: exit 2, naming the id and `cernis runs --store <dir>`.
- **JSON** is `report_json` over the rebuilt run and ledger status: byte-identical to what the run wrote. **Markdown and HTML** add "Rendered from the store by Cernis <version> on <date>." and say where each missing part would be: "Site types: not recorded (this run was stored by Cernis 0.1.0.dev0, before the store kept them).", the same for platform skips, a source's "receipts not recorded" and "Notes: not recorded.", and on the ledger line, when the check before the run or the anchor after it is not recorded.
- `--fail-on` has the auditing commands' meanings and exit 4 (and the assumed-site note); `--expanded` applies to HTML.
- **Exit codes:** 0, 1 (store failed, unreadable, or the run cannot be rebuilt), 2 (usage, unknown run id, unwritable output), 3 (JSON from an incomplete run), 4 (`--fail-on`).

### Listing runs

`cernis runs` already existed (Session 6b: id, times, Cernis version, counts, subjects), so no second command was added. It gained `--limit N` (the most recent N) and, on each line, the command and the number of pages; a schema 1 run says "command not recorded". Its JSON gains `command` (null when not recorded); the listing's version is unchanged, by its rule that adding a field does not change it.

## Step 2: the before-and-after examples

- **`docs/examples/report-before.html`:** run `20261201T184701Z-750291` from the main store, rendered with `cernis report --run 20261201T184701Z-750291 --format html` (no request). 44 pages, 22 pairs, 2,025 findings, 46 action items. Its Sites section says "Site types: not recorded", "Platform plugins skipped: not recorded", and the DEV source's "receipts not recorded" and "Notes: not recorded."
- **`docs/examples/report-after.html`:** `report-example.html` renamed (with `mv`, so the index is untouched; the author's commit records the rename). Every link to it was updated: the CHANGELOG's Unreleased entry and CLAUDE.md; the README links the examples' README. Session 13's own record still names the old file, and is not edited. The after run's temporary store was deleted in Session 13, so it was not re-rendered: it is Session 13's rendering, without this session's report fixes; rendering it again needs the post audited again, a request this session did not name.
- **`docs/examples/README.md`** compares the one post in both, as plain counts: action items 2 before (`peri.jsonld.article` and `peri.author`), 0 after; findings 47 about the post before, 55 in the after report (1 of them the site-level `epi.llms_txt`). **Every check differs in version between the two runs** (twenty, listed with both versions), so, by the Owner's rule, no check's findings are counted as a change in the page; the README says so, and that a like-for-like comparison needs two runs of one Cernis version.
- **Opened in a browser** (headless Chrome, a throwaway profile, the local files): both reports in light and dark at 1200px. Checked: the header (the run's own version, "entry 15941, hash f40852...", the rendered line), the Sites section's "not recorded" lines, the paired action items (each recommendation with its observation and evidence inside), and both themes legible. The tables were checked in dark on the golden report (a jump to a table row in the 1.5 MB "before" report rendered blank in headless Chrome, so a trimmed copy of the golden was used): rows, operator and group columns, the anchors (two 404 links linking to their full findings), and the "shown only in the tables above" line. Both files parsed for loaders: no element or attribute that loads anything, no `url(` or `@import`, no `on*` attribute, every `href` `http(s)` or `#`.

## Step 3: six report fixes, and `--expanded`

Each in both reports, from `src/cernis/report/layout.py` (shared) and the two renderers; each with a test in `tests/test_report_fixes.py` written first.

1. **A recommendation and the observation behind it are one item** (`action_items`). An `AUTHOR` defect that a recommendation in the set rests on is shown inside it; one that none rests on is its own item; the heading counts items. `actionable()` and `--fail-on author-actionable` are unchanged. Tests: `test_a_defect_and_its_recommendation_are_one_item` (heading 1, the defect's text once), `test_author_actionable_keeps_its_meaning`, `test_a_defect_with_no_recommendation_stays_its_own_item`. The golden's section went from 10 to 6.
2. **No Markdown in HTML text.** The only report string carrying Markdown into HTML was the assumed-site note (`ASSUMED_NOTE`, ``declare it with `--site-type` ``); every recommendation template and check summary was searched (none has a backtick). `_prose` renders its code spans as `<code>`, escaped. Test: `test_no_backtick_reaches_the_html_text` (no backtick in the HTML text outside evidence lists, on an assumed site).
3. **Per-target findings as tables.** `TargetTable` and `TARGET_TABLES` in `layout.py`: `epi.robots.access` (crawler, operator, access, group, rule, from the finding's target, summary, and evidence as recorded) and `epi.links.resolve` (link, outcome, status, for findings whose target is a link). Every row keeps its anchor: a row shown only in the table is the anchor (`<tr id="f-069">`); a defect, a blocked crawler, or a not-determinable row is also listed in full, and its row links to it. Counts are unchanged; a page's status list says "N of these are shown only in the tables above." In Markdown, the tables are in each page's Observed part. Tests: `test_robots_and_links_are_one_table_per_page`, `test_what_matters_is_also_a_full_finding`, `test_markdown_has_the_same_tables`, `test_the_counts_are_unchanged`.
4. **The ledger line names its values:** "Ledger: recorded, entry 16129, hash a47ed...". Checked in `src/cernis/store/base.py`: the tip is `StoreTip(sequence, entry_hash)`, the ledger entry's sequence number and chain hash. Test: `test_the_ledger_line_says_entry_and_hash`.
5. **Every report says, in Sites,** "Cernis audits each URL as an article. On pages that aren't articles, such as a home page, article recommendations may not apply." (`ARTICLE_ONLY`); the README says it in "What it checks today". Test: `test_the_article_sentence_is_in_every_report`.
6. **A pair is headed by its original:** "Pair: <original> and its copy at <copy>" (`PAIR_HEADING`), in both sections of both reports; the Original and Copy subheadings keep their order. The single-pair Markdown header ("Copy:" then "Original:") was briefly swapped too, then put back, since the step asked only for the headings. Test: `test_a_pair_heading_leads_with_the_original`.

**`--expanded`** (HTML, on `audit`, `pair`, `pairs`, and `report`): every `<details>` open. Tests: `test_expanded_opens_every_details` (with it, all open; without, only What you can act on), `test_expanded_is_an_option_of_the_auditing_commands`.

The HTML report also now lists a run's sources in Sites, as the Markdown report did, so a stored run's missing source receipts can be said there.

**Goldens:** `tests/golden/audit.md` (diff read: the article sentence, 6 items with their basis, the tables, robots findings moving into them, the "only in the tables" lines) and `tests/golden/audit.html`, both with `<CERNIS_VERSION>`. Tests that pinned old wording were updated (the pair heading in three tests, the ledger line in two, the action-item count, schema 1 in one, and a finding's anchor now being a table row when it is shown only there).

## Step 4: making `pairs` easier to run

- **`EXAMPLE_MAP`** (`src/cernis/pairs.py`): a WordPress blog under `/blog/`, a static site (`owned`) at the root of its host, and one pair, with comments. `cernis pairs --help` shows it in its epilog (the pairs parser uses argparse's raw description formatter, with its description and the exit codes wrapped by hand); the README shows it under `pairs`; it is `docs/examples/cernis-map.toml`. A test keeps the three identical and the map valid.
- **Errors name the problem and point to the example:** a missing map says "<file> does not exist" (it said "cannot read ... No such file"); an unreadable one "cannot read"; invalid TOML names the line; an unknown key names the key and where. Each is followed by "`cernis pairs --help` shows a complete example map (docs/examples/cernis-map.toml in the repository; docs/PAIR-MAP.md has every key)". Tests for each.
- **A map with a byte-order mark is read** (`utf-8-sig`). Windows PowerShell 5.1's `Set-Content -Encoding utf8` writes one, and such a map failed at line 1 with a TOML error that named nothing useful; a stranger following a PowerShell example would hit it. Test: `test_a_map_saved_with_a_byte_order_mark_is_read`.
- **A map-free form of `pairs` was not added.** It would be worth adding for the common case of one blog and one DEV account: `cernis pairs --from-dev-user <user> --original-site wordpress --original-prefix https://example.com/blog/` would build the one `[[site]]` entry the map holds. It would take two options on `pairs` (valid only with `--from-dev-user` or a map), building a `SitePrefix` from them exactly as the map's `[[site]]` does, a rule for when both a map and the options give a prefix (the options win, or it is a usage error), and tests; no check changes. The cost is a second way to say what the map says, so the README would show the options first and the map for anything larger.

### The Owner's own map and command

The originals are on the WordPress blog under `https://www.kenwalger.com/blog/`, the copies on DEV user `kenwalger`. The three pairs are the three most recent cross-posts in the December 1 run (its first three stored pairs). `--from-dev-user kenwalger --limit 3` was not used: `--limit` counts DEV articles listed, not pairs, so it would give fewer than three pairs if one of the three newest articles is not a cross-post. The map was checked to parse (3 pairs, 1 site), with and without a byte-order mark. In Windows PowerShell, from the repository (until 0.2.0 is released, `uv run cernis` runs this version):

```powershell
New-Item -ItemType Directory -Force reports | Out-Null
@'
format = 1

# The WordPress blog: every page under /blog/.
[[site]]
prefix = "https://www.kenwalger.com/blog/"
type = "wordpress"

# Three cross-posts: each original on the blog, its copy on DEV (kenwalger).
[[pair]]
original = { url = "https://www.kenwalger.com/blog/developer-relations/sealing-my-own-experiment/" }
copy = { url = "https://dev.to/kenwalger/sealing-my-own-experiment-1674" }

[[pair]]
original = { url = "https://www.kenwalger.com/blog/developer-relations/one-script-four-documents/" }
copy = { url = "https://dev.to/kenwalger/one-script-four-documents-2lb" }

[[pair]]
original = { url = "https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/" }
copy = { url = "https://dev.to/kenwalger/do-you-need-an-ai-review-panel-151n" }
'@ | Set-Content -Encoding utf8 kenwalger-map.toml
uv run cernis pairs --map kenwalger-map.toml --format html --output reports\pairs.html
```

`reports\` is git-ignored. Every cross-post instead of three: `uv run cernis pairs --from-dev-user kenwalger --map kenwalger-map.toml --format html --output reports\pairs.html` (the map's `[[site]]` declares the originals; its pairs are then not needed).

## Step 5: recorded for later

DESIGN.md section 13 (open questions), items 7 and 8: the reason code for "no article body found" (`peri.dates`, `peri.content.served`, and `epi.links.resolve` say `AMBIGUOUS` when there is no `<article>`, `<main>`, or h-entry; a check change with version bumps, for 0.3.0), and whether Cernis should ever decide a page is not an article (not before there is a standard to rest it on).

## Step 6: docs

- `README.md`: the Reports section (paired items, tables, `--expanded`, both examples), the receipt store section (`cernis report`, `runs --limit`, and their exit codes), the article sentence in "What it checks today", the example map under `pairs`, and the Documentation link.
- `docs/REPORTS.md`: "Re-rendering a stored run" (a re-rendered JSON report is identical to the original, when the store holds all of it).
- `docs/DESIGN.md`: draft 2.23; section 5's `cernis_entry` and run record (schema 2); section 7, "Re-rendering a stored run" and "The report fixes"; section 13, items 7 and 8.
- `CHANGELOG.md`: Added and Changed under Unreleased.
- `CLAUDE.md`: "Current stage" and "Next".

## Tests

Before: 1,819. After: 1,852 (33 new), passing all six checks in Git Bash and in Windows PowerShell 5.1; with the hostile table tests, 1,867 (15 more), passing all six in both shells again.

New files: `tests/test_report_command.py` (13), `tests/test_report_fixes.py` (13), `tests/test_pair_map_help.py` (7). After the Owner's decision below: `tests/test_markdown_table_hostile.py` (15).

**Failed first, on behavior:** every new test was run before its code and failed for the behavior it names (no `report` command, no `command` key or entry hash, the old renderers, an empty example map), against stubs where an import would otherwise have failed (`cernis.store.rebuild` with only `MISSING_SITES` and a raising `stored_report`; `EXAMPLE_MAP = ""`; the `ASSUMED_MET` constant before Session 13's note). Two tests passed at once and are coverage, not fixes: the byte-identical JSON tests passed as soon as the store kept the source fields and the rebuild existed (before any renderer change), and three report-fix tests passed against the old renderer, as guards rather than fixes: `test_author_actionable_keeps_its_meaning` (the set was never changed), `test_a_defect_with_no_recommendation_stays_its_own_item` (the old renderer already counted a lone defect as one item), and `test_the_counts_are_unchanged`. One test was wrong at first and corrected: the per-page table count counted pages with any link finding, though page-level link findings (no link as target) are listed, not tabled.

## Deferred

- The "after" example keeps Session 13's rendering until the post is audited again.
- A map-free form of `pairs` (above).
- Section 13's items 7 and 8.

## Audit

The rule for this session: propose an audit only if new code renders page-derived values outside the escaping helpers Session 13 built and audited.

- **HTML:** every new rendering of page-derived values (table cells, source notes, the paired items) goes through `el()` and `link()`; `_prose` builds its `<code>` elements with `el()`. The hostile-content tests and the whole-report parse test pass unchanged.
- **Markdown:** the new table cells (crawler tokens, robots.txt rules, link URLs, all from pages) go through a new helper, `_cell` in `src/cernis/report/markdown.py`: the existing `escape`, then whitespace collapsed and `|` escaped so a value cannot end its cell. That is new code rendering page-derived values outside Session 13's audited helpers.

So, by the rule, an audit is proposed: a **fast** Decision Engine audit of `_cell` and `_table` in `markdown.py`, and `_robots_cells`, `_link_cells`, and `TargetTable` in `layout.py`, as real code. It costs credits. Not run; the policy is ask.

### The Owner's decision: no audit; hostile-content tests instead

The Owner declined the audit and asked instead for hostile-content tests of `_cell` and `_table`. They are in `tests/test_markdown_table_hostile.py` (15 tests). Each hostile value goes through both tables as page-derived text: as the deciding rule of a robots.txt group (the Rule column of `epi.robots.access`), and as the end of an article link (the Link column of `epi.links.resolve`). The values: a pipe (with an escaped pipe, `c\|d`, beside it), a newline with carriage returns (`\n`, `\r\n`, `\r`), backticks, `<img src=x onerror=alert(1)>`, `[text](javascript:alert(1))`, a leading `#`, and a leading `-`. For each, the tests assert:

- the row is one line, starting with `| `;
- it has the table's column count (6 for robots, 4 for links), split as a GFM table splits it, a backslash escaping the next character (a test checks that the splitter counts a bare pipe as a separator);
- the cell reads as the literal value, whitespace collapsed, once its backslash escapes are read;
- no Markdown or HTML punctuation (`` \ ` * < > [ ] | ``) stands unescaped in the cell;
- the finding column still holds the finding's id.

**None failed first.** All 15 passed on their first run: `_cell` already escaped every one of these values. To show the tests can catch a regression, `_cell` was broken three ways in turn, the tests run against each, and the file restored (checked byte for byte):

- without the pipe escape: the two `pipe` cases failed;
- without collapsing whitespace: the two newline cases failed;
- without `escape()`: eight failed, the backtick, HTML tag, Markdown link, and pipe cases in both tables (the pipe case fails because the value's own backslash would then escape the cell's separator).

No break made the leading `#` or `-` cases fail: a cell never begins a line (each row begins `| `, which the tests assert), so neither character can start a heading or a list item. The tests guard that structure rather than an escape.

No audit was run.
