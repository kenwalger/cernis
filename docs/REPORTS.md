# Report formats

Cernis writes two report formats: Markdown for people (the default) and JSON for programs (`--format json`). Session 12, 2026-12-02, for release 0.1.0.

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

The Markdown report has no version: it is for reading, and its layout may change in any release. Script against the JSON.

The finding model itself (the three statuses, `OBSERVED`, `RECOMMENDATION`, and `NOT_DETERMINABLE`, the actors, `AUTHOR`, `PLATFORM`, and `UNKNOWN`, and a finding's evidence and receipt) is the stable part, and changes to it are recorded as ADR amendments.
