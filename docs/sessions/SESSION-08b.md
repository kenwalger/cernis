# Session 8b: what moves the WordPress frame, and C-2d fixed

**Date:** 2026-12-01
**Phase:** 6 (DESIGN.md section 10)
**Version:** 0.1.0.dev0 (unchanged; not built for release, not published)

This session compared the Owner's two captures of one WordPress original to find what moves its frame between days, decided from that whether a normalization rule was justified (it was not), and fixed claim C-2d before any run, with its daily procedure.

No real network request was made. The session read the two captures, `reports/wp-capture-day1.html` and `reports/wp-capture-day2.html` (the Owner's, git-ignored), and the local store, read only, to try the procedure's commands. Nothing from the captures was copied into the repository, and neither was deleted. No code changed.

## Step 1: what changed between the captures

Both are of https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/. **They are 23 hours and 11 minutes apart, not at least 24:** 07:32:40 on 2026-11-30 and 06:43:46 on 2026-12-01, Pacific time, from LiteSpeed's footer comment in each, which matches the files' own modification times. The comparison does not depend on the gap, since the difference found follows the calendar date.

Snapshots under the current normalization (version 4), `wordpress.entry 2+n4`, built with the module's own functions (`_head_fields`, `find_body`, `visible_text`, `_frame_tokens`) by a scratch script in the session's scratchpad:

| Hash | Day 1 | Day 2 | |
|---|---|---|---|
| `content_sha256` | `be3c12f62d83e8caf68a737d8d7ac5411a87683213fbca9f13d48ec789ef3012` | the same | equal |
| `head_sha256` | `00a4369368e24319c0672b41cec00eeb942e4744ac613484b2ee19299101b711` | the same | equal |
| `frame_sha256` | `ef0c820f9f8baf409a00f5d57074f4838acd5207736b6244eae9acc5b188803b` | `9cd15eb3c61e8a6dcc47bce670821a3c996a4b284d9ff2407c4ebf5c8afec4ed` | **differ** |

**The frame differences, from the frame tokens** (1516 tokens on day 1, 1507 on day 2). Every difference is inside one element, `section#calendar-2.widget.widget_calendar`, in the sidebar `aside#secondary`: WordPress's own Calendar widget, titled "Calendar of Posts", inside `div#calendar_wrap` and `table#wp-calendar.wp-calendar-table`.

| Token(s), day 1 | Token(s), day 2 | What it is |
|---|---|---|
| `["text", "November 2026"]` in `caption` | `["text", "December 2026"]` | the month shown |
| first row: `["open", "td", [["class", "pad"], ["colspan", "6"]]]`, then `1` | `["open", "td", [["class", "pad"], ["colspan", "1"]]]`, then `["open", "td", [["id", "today"]]]` with `1` | the grid starts on another weekday; today is the 1st |
| `["open", "a", [["aria-label", "Posts published on November 3, 2026"], ["href", "https://www.kenwalger.com/blog/2026/11/03/"]]]`, and the same for November 5, 10, 17, and 24, with their `close a` | the day numbers alone | days with posts are links; December has none yet |
| `close tr` / `open tr` at other places | likewise, shifted | the weeks break on other days |
| `["open", "td", [["id", "today"]]]` with `30` | `["open", "td", []]` with `30`, and a new `31` cell | today was the 30th |
| last row: `["open", "td", [["class", "pad"], ["colspan", "6"]]]` | `["open", "td", [["class", "pad"], ["colspan", "3"]]]` | trailing padding |
| `["open", "a", [["href", "https://www.kenwalger.com/blog/2026/10/"]]]`, `["text", "« Oct"]` in `span.wp-calendar-nav-prev` | `https://www.kenwalger.com/blog/2026/11/`, `["text", "« Nov"]` | the previous-month link |

With `section#calendar-2` removed from both captures (scratch copies only), all three hashes are equal: the frame is `bce4e9f3e651ad8e6114b680c38cfb75f1354b8633e9366fcd8cf59b06d570a4` in both, 1350 tokens each. So the calendar is the whole frame difference.

**Classification.**

- **The Calendar widget: a real change, produced by one named component.** The page shows something different (another month, another day marked), with no change to the article or the site's design. It is not per-request noise, and it has no general pattern: a rule would have to name the widget's markup. It changes every day, not only at a month's end, because `id="today"` moves. That is consistent with every WordPress original changing its frame alone in C-2c's daily diffs, which C-2c could not show, since no body was kept.
- **Per-request or per-day by nature:** none in the frame.

**What else differed in the raw bytes,** none of which reached a hash (from a plain `diff` of the two files):

| Difference | Kind | Why no hash moved |
|---|---|---|
| `akismet_comment_nonce` value `9a2abc4fe8` to `5e85471c08`; `ak_js` value `81` to `32` (Akismet) | per-request (hidden values) | normalization version 3 drops every hidden value |
| Paid Memberships Pro 3.9.2 to 3.9.3: two stylesheets' `?ver=3.9.2` to `?ver=3.9.3`, and the comment "Memberships powered by Paid Memberships Pro v3.9.2." | **real change** (a plugin update) | `ver` is a cache-busting parameter (`~`), and comments are dropped |
| LiteSpeed Cache 7.9.3 to 7.9.4, in the footer comment with its timestamp | **real change** (a plugin update), and a timestamp | comments are dropped |
| `data-email-share-nonce` `3f231b16cf` to `a7d84ce058` (Jetpack sharing) | per-request, a nonce in an ordinary attribute | it is inside `.entry-content`, the article body, which counts only as text |
| one whitespace text node moved among the stylesheet links | none | empty after normalization |

`content_sha256` and `head_sha256` are equal, so there is nothing more to report for them.

## Step 2: no rule (decision 1)

No frame normalization rule was added, because Step 1 found no per-request or per-day pattern in the frame:

- The calendar is a real, visible change produced by one named widget. The prompt says to change nothing for those, and a rule for it would have to name WordPress's markup.
- The Jetpack nonce in an ordinary attribute is a per-request pattern, but it moved no hash: it is inside the article body. A rule for it (for example, dropping any attribute whose name contains `nonce`, as `csrf` names are dropped) would be justified only by a page where it moves the frame, and none has been seen. Noted in DESIGN.md section 3, not built.

**Plainly: what changes kenwalger.com's frame every day is the Calendar widget in the sidebar.** It is WordPress's own widget, not a plugin, and it is a fact about the site: whether to keep it is the Owner's decision, not Cernis's. Cernis reports its change as `AUTHOR_FRAME`.

The normalization version stays 4, no extractor version moved, and the captures still differ in `frame_sha256`, by the calendar only.

Recorded in DESIGN.md section 3, "What moves the WordPress frame between days".

## Step 3: C-2d fixed (decision 2)

C-2d is fixed in DESIGN.md section 8, dated 2026-12-01, before any run: a row in the claims table, and "C-2d: the fixed claim", with the claim, falsifiers (a) and (b), what is not a falsifier, the sample (C-2's ten pages), C-2c's method, the versions (those current at run 1, named in the result), the conditions, the window (not chosen), and the result rule. It was removed from the Proposed table. Session 8's draft is kept, with a note at its top that the fixed claim governs, (c) was not chosen, and no WordPress frame rule was added.

`docs/experiments/2026-12-c2d.md` is modeled on `2026-11-c2c.md`:

- the same blocks: the 24-hour check, the run, recording it, the diffs, reader comments, and the result;
- the run and record blocks start with `$d = (Get-Date).ToString('yyyy-MM-dd')`, so they are the same every day (one run a day, since the cache directory is named by the date);
- a schedule table with empty dates, a line for the versions at run 1, and an excluded-runs table;
- one diff loop over the four pairs of run ids, writing each diff as JSON and as Markdown;
- a summary command that prints, for every diff, the page change class, the number of finding changes, and every finding change's cause, then "Diffs read", and the counts for (a) and (b).

**The commands were tried** in Windows PowerShell 5.1: the diff loop and the summary over C-2c's runs 1 to 3 for two of the pages, read only from the local store, with output in the scratchpad (`AUTHOR_FRAME` and `PLATFORM_RENDERING`, 0 finding changes, (a) 0, (b) 0); the summary again with two hand-made diff files, one with an `UNCLASSIFIED` page change and causes `UNKNOWN, PAGE, UNKNOWN` (read as (a) 2, (b) 1) and one with no change (read as `none`, 0); and the record block's fields over C-2c's run 5 report.

## Decisions

1. **No normalization rule** (above): the only frame difference is a real, widget-specific change.
2. **The reader-comment check applies only to diffs that show (a) or (b).** C-2c checked every page change; under C-2d every WordPress page changes daily (the calendar), so checking all of them would only add work, and an excluded diff can change the result only if it shows a falsifier. "More than two pages excluded" still makes C-2d incomplete.
3. **A version change during the window makes C-2d incomplete,** since the claim's versions are fixed at run 1. The record block prints each run's extractor versions so this is seen at once.
4. **One run a day:** the run block names the cache directory and report by the local date, and refuses a second run on the same day, which could not count anyway.

## Amendment: publishing allowed during the window (the Owner's change, before any run)

After C-2d was fixed, and before anything was committed or run, the Owner changed one condition. They publish on Tuesdays and sometimes Thursdays, and a new post changes what surrounds the ten pages, which Cernis classifies as `AUTHOR_FRAME` or `PLATFORM_RENDERING`. That trips neither (a) nor (b), so publishing is part of what C-2d tests, not something that spoils it.

- **DESIGN.md section 8:** the fixed claim keeps its date (2026-12-01) and gains the line "Amendment (2026-12-01, Session 8b): Amended before any run: publishing allowed during the window." The no-publishing condition is removed. "No edits to the ten pages between the first and fifth runs" stays, and still stops the claim as incomplete, not falsified; the reader-comment rule and the 24-hour rule stay. Each post published during the window is logged (date, time in UTC, title, site); a page change in a pair of runs whose interval contains a publication is reported with that note and still counts under (a) and (b): publishing can explain a change, but never excuses an `UNCLASSIFIED` one. The window is any five days at least 24 hours apart, with no publishing restriction. The status line mentions the amendment.
- **`docs/experiments/2026-12-c2d.md`:** the Tuesday-based window and the "No publishing" paragraph are gone (the no-edits rule stays); a publish log table (date, time in UTC, title, site) and a section on checking each pair of runs against it were added; a post no longer breaks the window in the result rule.
- This supersedes Step 3's window and conditions above, which describe C-2d as first fixed.

## Checks

Test count: **1541 before, 1541 after** (no code changed, so no test was added and none failed first).

All six checks pass in both shells, Git Bash (Claude Code's) and Windows PowerShell 5.1 with `C:\Windows\System32` first on `PATH`: `ruff check`, `ruff format --check`, `mypy --strict` (89 source files), `pydoclint src tests`, `pytest` (1541 passed, project venv), and `uv run --isolated --python 3.12 pytest` (1541 passed).

The AQG construction checker could not run, for the reason recorded in Session 8 (no symbolic links on this machine); the ledger, `.aqg/code-construction/session-08b.md` (git-ignored), records it as a skipped check.

## Deferred

- **C-2d's window and runs:** the Owner's to choose and make, from `docs/experiments/2026-12-c2d.md`.
- **The Calendar widget:** the Owner's decision whether to keep it. Cernis changes nothing for it.
- **A rule for nonces in ordinary attributes** (such as Jetpack's `data-email-share-nonce`): only if a page shows one moving the frame.
- **DEV frame differences** (SVG ids, deploy markers, sidebars), from Session 8: still not normalized; under C-2d they are `PLATFORM_RENDERING`, reported but not falsifiers.

## Audit

None run. Audit policy is `ask`. Proposed: one `fast` Decision Engine audit of the real diff (DESIGN.md, `docs/experiments/2026-12-c2d.md`, CHANGELOG.md, CLAUDE.md, and this record), since the change is prose and procedure only, with no code. It waits for the Owner's yes.

## Not touched

- `src/` and `tests/`; every normalization, extractor, check, and classifier version.
- C-2c's recorded result and its fixed claim (principle 10).
- The two captures, which stay in `reports/`.
