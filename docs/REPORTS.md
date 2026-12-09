# Report formats

Cernis writes three report formats, and a summary for a terminal. **HTML, Markdown, and the summary are for people; JSON is the contract.** Markdown is the default; `--format html` writes one self-contained page; `--format json` is for programs. Session 12, 2026-12-02, for release 0.1.0; the HTML report and "What you can act on" were added in Session 13, 2026-12-02.

## The reports for people

The Markdown and HTML reports present the same run in the same order: the header (run, Cernis version, times, and the ledger tip or why the run was not recorded), Sites, Summary (plain counts), **What you can act on**, and every finding by page, pairs together, then by status. They hold nothing the JSON report does not.

**What you can act on** is every `OBSERVED` finding with `defect` true and actor `AUTHOR`, and every `RECOMMENDATION` with actor `AUTHOR`; nothing else (`src/cernis/report/actionable.py`). Each item shows its summary, check id, the observations a recommendation rests on (by their summaries), and its evidence. When any site was assumed `owned`, the section says once at its top: "Some pages were assumed to be yours; declare them to confirm." When the set is empty it says only "Nothing here for you to act on." The section is a view of findings the run already holds: it creates, removes, and reclassifies none, and the JSON report has no such field, since a program can select the same findings from `findings`.

**The HTML report** (`src/cernis/report/html.py`) is one file:

- **No script and no external request.** The stylesheet is inline, the Cernis mark is inline SVG, and a Content-Security-Policy `<meta>` (`default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'`) and `<meta name="referrer" content="no-referrer">` are set, so a browser would refuse a script or a fetch even if one got in.
- **Page content is text, never markup.** Everything taken from an audited page (titles, meta values, JSON-LD, URLs, evidence, error messages) is escaped, in text and in attributes alike, by a builder with no way to mark a string safe. Only absolute `http` and `https` URLs become links, with `rel="noopener noreferrer nofollow"`; any other scheme (`javascript:`, `data:`, a scheme-relative `//host`) is shown as text. Page HTML is never embedded. Values longer than 160 characters are cut, with their full length stated; the JSON report has them whole.
- **Each finding is a `<details>` element** whose closed line shows the status badge, the actor, and the check id, and whose open body shows the evidence (where, and the value seen or what was searched for), the receipt, and the check version; a not-determinable finding adds its question and reason code. Each has a stable anchor (`#f-001`), and recommendations link to the observations they rest on.
- **Badges carry meaning by line first, color second**: solid for observed, outlined for a recommendation, dashed for not determinable.
- **Light by default, dark with `prefers-color-scheme`**, in BRAND.md's palettes; every text color passes WCAG 2.2 AA (4.5:1) on every background it is used on, and the brand blue is used for borders, never for text. It reads at phone width and has a print stylesheet (printed in the light palette).

Neither report for people has a version: its layout may change in any release. Script against the JSON.

## The summary at a terminal

At a terminal, `audit`, `pair`, `pairs`, and `report --run` print a short plain-text summary instead of the Markdown report (Session 15, `src/cernis/report/summary.py`). **The summary is for people, not a contract: JSON is the contract.** Its layout may change in any release, and it holds nothing the reports do not.

- **When:** the format is Markdown (the default), there is no `--output`, and standard output is a terminal. In every other case (a pipe, a redirect to a file, `--output`, `--format html` or `json`) the output is the full report, byte for byte what it was before Session 15.
- **Overrides:** `--full` prints the full Markdown report at a terminal; `--summary` prints the summary anywhere, `--output` included (for a log). Both at once is a usage error (exit 2), and so is `--summary` with `--format html` or `json`.
- **What it says, in order:** one header line (the run id and the Cernis version that made the run), then the page's title when the report would show one; each site, its type, and how it was selected, and once, if any site was assumed, "Some pages were assumed to be yours; declare them to confirm."; the article-only sentence; **What you can act on**, the same items as the reports' section, by page with pairs together and the original first, each with its summary and check id and the summaries of the observations it rests on, never evidence (or only "Nothing here for you to act on."); **Other people's to fix**, every `PLATFORM` defect, one line per check and platform, naming the check by what it expects, as in "DEV: 1 page has a defect in the check 'og:url agrees with the canonical URL' (peri.og.url_matches_canonical)." (left out when there are none); the counts of observed and not-determinable findings; and the command that shows everything: `cernis report --run <id> --format html --output report.html` (and the Markdown form, with `--store` when the store is not the default) for a recorded run, or, when the run was not recorded, why, and to run the command again with `--output`.
- **Width:** lines wrap at the terminal's width (100 columns when it cannot be read), never inside a word, so a URL is never cut: a URL longer than the line runs past it. A command is never wrapped, so it can be copied.
- **Terminal safety:** the summary is plain text for a terminal, so it is not Markdown-escaped. From every value taken from the run (summaries, URLs, titles, site origins), every control character is removed: C0 controls but newline, DEL, and C1 controls (`0x9B` is a one-byte CSI to some terminals), and every Unicode bidirectional control (U+061C, U+200E, U+200F, U+202A to U+202E, U+2066 to U+2069). A page cannot move the cursor, retitle the window, rewrite what the terminal shows, or reorder a line. The Markdown and HTML reports keep their own escaping.

## Re-rendering a stored run

`cernis report --run <id>` renders a run's report again from the receipt store alone (Session 14). It makes no request. It verifies the store first, and each finding keeps the check version it was recorded with, and the run the Cernis version that made it.

- **A re-rendered JSON report is identical to the original**, byte for byte, when the store holds everything the report has: every run recorded by Cernis 0.2.0.dev0 since Session 14 (entry schema 2), and earlier runs with no source and with site records. A test audits a synthetic site into a store, keeping the JSON, renders it back, and compares bytes, with and without a DEV source.
- **A run that lacks part of it** (runs stored before Session 11 have no site records; schema 1 runs with a source lack its receipts and notes) is refused as JSON, with exit 3 and a message naming what is missing. Markdown and HTML render it, saying "not recorded" where each missing part would be shown.
- **The reports for people** add one line to the header: "Rendered from the store by Cernis <version> on <date>."

## Exit codes

`audit`, `pair`, and `pairs` exit 0 when the audit ran and was recorded (whatever it found), 1 when it ran but was not recorded or the store failed, 2 for a usage error, nothing to audit, a URL Cernis will not request at all (not an absolute http or https URL, or one with user information), a source that cannot be listed, the store in use, or a report that cannot be written, and 4 when the `--fail-on` condition was met (`author-defect`, `author-actionable`, or `any-defect`; `never` by default). The report is written in full either way. An error code wins over 4, and a not-determinable finding (a page that timed out, say) never meets a condition. Pages on a site only assumed to be yours count as yours, and a met condition on one is named on standard error. Exit code 4 is new in Session 13 and collides with no code any command returns (`store verify` uses 3 for not determinable).

## The JSON report

The JSON report is one object, and its first two fields say what it is:

```json
{
  "format": "cernis-report",
  "format_version": 1,
  ...
}
```

- `format` is always `"cernis-report"`.
- `format_version` is an integer. **Version 1** is the format released in Cernis 0.1.0.

The fields after them, as of version 1: `run` (id, start and finish times, Cernis version, and whether the run reached the receipt store), `checks` (each check and version with a finding in the run), `subjects`, `pairs`, `sources`, `counts`, `summary`, `findings` (every field of every finding, with its evidence), `receipts`, `snapshots`, `sites` (how each site was typed, with `assumed` and its note), and `platform_skips`. Each field is described in the module that writes it, `src/cernis/report/json_report.py` (https://github.com/kenwalger/cernis/blob/main/src/cernis/report/json_report.py), and the finding model in `docs/DESIGN.md` section 3 (https://github.com/kenwalger/cernis/blob/main/docs/DESIGN.md).

## The policy, before 1.0

- **A report format can change in a minor release** (0.1 to 0.2, say), not only in a major one.
- **Every change to the JSON report bumps `format_version`**: a field added, removed, or renamed, or a value whose meaning changes.
- **Every bump is listed in `CHANGELOG.md`**, with what changed.
- **If you script against the JSON, check `format` and `format_version` first**, and stop or warn on a version you do not know, rather than reading fields that may have moved.

The Markdown and HTML reports have no version: they are for reading, and their layout may change in any release. Script against the JSON. The JSON report did not change in Sessions 13, 14, or 15 and is still `format_version` 1.

The finding model itself (the three statuses, `OBSERVED`, `RECOMMENDATION`, and `NOT_DETERMINABLE`, the actors, `AUTHOR`, `PLATFORM`, and `UNKNOWN`, and a finding's evidence and receipt) is the stable part, and changes to it are recorded as ADR amendments.
