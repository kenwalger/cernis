# C-2d: instructions for the runs

This sheet is all you need to run the C-2d experiment: it, uv, and Windows PowerShell 5.1 (the PowerShell that comes with Windows). It carries out the procedure in [`2026-12-c2d.md`](2026-12-c2d.md), as changed by its Amendment 1 (the pinned build). If the sheet and the procedure ever disagree, stop and ask.

## 1. What this is

Cernis audits the same ten pages five times, on five different days, with nothing about Cernis allowed to change in between. Then it compares each run with the next one and says, for every page, what changed and why. The experiment asks whether every change Cernis reports comes with a cause it can show.

The claim fails (is "falsified") if either of these happens even once:

- **(a)** a finding changed between two runs, and Cernis says the cause is `UNKNOWN`;
- **(b)** a page changed between two runs, and Cernis says the change is `UNCLASSIFIED`.

Every other change is fine. It is written down, but it does not make the claim fail.

## 2. The rules for the window

The window runs from run 1 until run 5 is done.

**Do not edit any of these ten pages.** Not a typo, not a tag, not a setting.

1. https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october
2. https://dev.to/kenwalger/sixty-feet-six-inches-of-october-3e00
3. https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/
4. https://dev.to/kenwalger/a-message-from-our-founder-on-the-winding-down-of-laasy-467a
5. https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/
6. https://dev.to/kenwalger/four-ways-a-test-can-lie-to-you-2ibf
7. https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/
8. https://dev.to/kenwalger/your-website-changed-did-the-ai-get-the-memo-2jgc
9. https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing
10. https://dev.to/kenwalger/views-measure-views-4co7

The other rules:

- **Publishing new posts is fine.** Log each one the same day, in `log.md`: the date, the time in UTC, the title, and the site. A post on both kenwalger.com and DEV is two lines.
- **Runs are at least 24 hours apart.** There is no maximum gap.
- **Each run starts at run 1's time of day (UTC) or later.** The 24-hour check below tests both.
- **Never run twice in one day, and never reuse a cache.** Each run gets a new, empty cache folder. The run block refuses to start if today's already exists.
- **Never run Cernis from the repository** (`uv run cernis`). Always use the pinned command in these blocks, exactly as written:

```powershell
uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0
```

That command always runs the same Cernis (0.2.0 from PyPI), with the same libraries and the same Python. Work in the repository can go on during the window; it cannot reach these runs.

## 3. Before the first run (once)

### Check uv

```powershell
uv --version
if ($LASTEXITCODE -ne 0) { throw "uv is not installed. Install it from https://docs.astral.sh/uv/getting-started/installation/ and open a new PowerShell window." }
```

### Check the build

```powershell
$version = uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0 --version
if ($LASTEXITCODE -ne 0 -or $version -ne 'cernis 0.2.0') { throw "Wrong build: '$version'. Stop, and ask." }
"Build: $version"
```

It must print `Build: cernis 0.2.0`. The first time, uv also prints a line like `Installed 10 packages`; that is normal.

### Create the folder

Everything for C-2d lives in one folder, `$HOME\cernis-c2d` (for example `C:\Users\<you>\cernis-c2d`). The block refuses to run if the folder already exists, so an old store is never mixed in.

```powershell
if (Test-Path "$HOME\cernis-c2d") { throw "$HOME\cernis-c2d already exists. Do not reuse it. Stop, and ask." }
New-Item -ItemType Directory "$HOME\cernis-c2d\reports" | Out-Null
Set-Location "$HOME\cernis-c2d"
New-Item -ItemType File counted-runs.txt | Out-Null
Get-ChildItem
```

The store (`store`) and each day's cache (`cache-<date>`) are created by the runs.

### Write the map

The map tells Cernis the five pairs (each original and its DEV copy), and that kenwalger.com/blog/ is WordPress.

```powershell
Set-Location "$HOME\cernis-c2d"
@'
# Claim C-2's fixed sample (DESIGN.md section 8, Session 6c, 2026-11-05).
format = 1

[[site]]
prefix = "https://www.kenwalger.com/blog/"
type = "wordpress"

[[pair]]
original = { url = "https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october" }
copy = { url = "https://dev.to/kenwalger/sixty-feet-six-inches-of-october-3e00" }

[[pair]]
original = { url = "https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/" }
copy = { url = "https://dev.to/kenwalger/a-message-from-our-founder-on-the-winding-down-of-laasy-467a" }

[[pair]]
original = { url = "https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/" }
copy = { url = "https://dev.to/kenwalger/four-ways-a-test-can-lie-to-you-2ibf" }

[[pair]]
original = { url = "https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/" }
copy = { url = "https://dev.to/kenwalger/your-website-changed-did-the-ai-get-the-memo-2jgc" }

[[pair]]
original = { url = "https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing" }
copy = { url = "https://dev.to/kenwalger/views-measure-views-4co7" }
'@ | Set-Content -Encoding UTF8 c2-map.toml
Get-Content c2-map.toml
```

### Write the log

```powershell
Set-Location "$HOME\cernis-c2d"
@'
# C-2d log

## Days

| Day | Date | Started (UTC) | Run id | Check | Published since the last run | Anything unusual |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |

## Void or failed runs

| Date | Started (UTC) | Run id (if any) | Why |
|---|---|---|---|

## Publish log

| Date | Time (UTC) | Title | Site |
|---|---|---|---|

## Run lines (added by the record block; do not edit)

'@ | Set-Content -Encoding UTF8 log.md
Get-Content log.md
```

Edit `log.md` in any text editor (Notepad is fine). Keep the "Run lines" section last: the record block adds a line to the end of the file after each run.

### The suggested calendar

Run at 10:00 a.m. Pacific time, which is 18:00 UTC (Pacific time is UTC-8 all through the window). Start each run at that time or a little later, never earlier. If run 1 actually starts at, say, 10:07 a.m., every later run must start at 10:07 a.m. or later.

| Day | Date | Pacific time | UTC |
|---|---|---|---|
| 1 | Friday, December 25, 2026 | 10:00 a.m. | 18:00, December 25 |
| 2 | Saturday, December 26 | 10:00 a.m. | 18:00, December 26 |
| 3 | Sunday, December 27 | 10:00 a.m. | 18:00, December 27 |
| 4 | Monday, December 28 | 10:00 a.m. | 18:00, December 28 |
| 5 | Tuesday, December 29 | 10:00 a.m. | 18:00, December 29 |
| Spare | Wednesday, December 30, to Friday, January 1, 2027 | 10:00 a.m. | 18:00 |

The spare days are for a missed day or a void run. Gaps longer than 24 hours are allowed.

## 4. Each day

Do these blocks in order, **in one PowerShell window**, and keep it open until the last block is done. The blocks are the same every day. Only the day number in the 24-hour check changes.

A "day" here means a counted run. If a run is void, the next attempt keeps the same day number.

### Step 1: go to the folder and check the build

```powershell
Set-Location "$HOME\cernis-c2d"
$version = uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0 --version
if ($LASTEXITCODE -ne 0 -or $version -ne 'cernis 0.2.0') { throw "Wrong build: '$version'. Do not run today." }
"Build: $version"
```

It must print `Build: cernis 0.2.0`.

### Step 2: the 24-hour check (skip on day 1)

Change the day number on the first line, and only that.

```powershell
$day = 2   # <-- CHANGE THIS: today's day number, 2, 3, 4, or 5
$counted = @(Get-Content counted-runs.txt)
if ($counted.Count -ne $day - 1) { throw "counted-runs.txt lists $($counted.Count) runs, but day $day needs $($day - 1). Check the day number and the log." }
uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0 runs --store store --format json --output runs.json
if ($LASTEXITCODE -ne 0) { throw "cernis runs failed (exit $LASTEXITCODE). Do not run today." }
$runs = @((Get-Content -Raw -Encoding UTF8 runs.json | ConvertFrom-Json).runs)
$latest = $runs | Sort-Object started_at | Select-Object -Last 1
$first = $runs | Where-Object { $_.id -eq $counted[0] }
$now = [DateTimeOffset]::UtcNow
$hours = ($now - [DateTimeOffset]::Parse($latest.started_at)).TotalHours
$firstTime = [DateTimeOffset]::Parse($first.started_at).UtcDateTime.TimeOfDay
"{0:N1} hours since the latest run, {1}, started at {2}" -f $hours, $latest.id, $latest.started_at
"Run 1 started at {0:hh\:mm} UTC. It is now {1:hh\:mm} UTC." -f $firstTime, $now.UtcDateTime.TimeOfDay
if ($hours -lt 24) { throw "Less than 24 hours since the latest run. Wait, then run this block again." }
if ($now.UtcDateTime.TimeOfDay -lt $firstTime) { throw "Earlier in the day than run 1. Wait until run 1's time, then run this block again." }
"OK to run."
```

Go on only if it ends with `OK to run.` The "latest run" includes void runs, so a repeat is always at least 24 hours after the run it replaces.

### Step 3: the run

```powershell
$d = (Get-Date).ToString('yyyy-MM-dd')
if (Test-Path "cache-$d") { throw "cache-$d already exists. Never reuse a cache, and never run twice in one day. Stop for today." }
New-Item -ItemType Directory "cache-$d" | Out-Null
uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0 pairs --map c2-map.toml --cache-dir "cache-$d" --store store --format json --output "reports\$d-c2d-run.json"
"Exit code: $LASTEXITCODE"
```

It takes a few minutes. Check the output:

- the last Cernis line reads `cernis pairs: recorded run <run id> in store: tip <number> <hash>`. The word **recorded** must be there.
- `Exit code: 0`.

If either is missing, go to "If something goes wrong".

### Step 4: record and check the run

```powershell
if (-not $d) { throw "Run this block in the same window as the run." }
if (-not (Test-Path "reports\$d-c2d-run.json")) { throw "No report for $d. The run failed: see 'If something goes wrong'." }
$expected = @{
  'peri.canonical.present' = '2'; 'peri.canonical.single' = '3'; 'peri.canonical.absolute' = '3'
  'peri.meta.description' = '2'; 'peri.og.core' = '5'; 'peri.og.url_matches_canonical' = '4'
  'peri.lang' = '4'; 'peri.jsonld.parses' = '4'; 'peri.title' = '3'; 'peri.robots.directives' = '4'
  'peri.jsonld.article' = '2'; 'peri.dates' = '3'; 'peri.author' = '2'; 'peri.content.served' = '3'
  'epi.pair.canonical' = '2'; 'epi.canonical.resolves' = '4'; 'epi.og.image.resolves' = '4'
  'epi.og.image.shared' = '3'; 'epi.robots.access' = '2+c1+m2'; 'epi.sitemap.listed' = '3'
  'epi.links.resolve' = '5'; 'epi.llms_txt' = '3'
}
$report = Get-Content -Raw -Encoding UTF8 "reports\$d-c2d-run.json" | ConvertFrom-Json
$problems = @()
if ($report.run.cernis_version -ne '0.2.0') { $problems += "Cernis version is $($report.run.cernis_version), not 0.2.0" }
if ($report.run.ledger.status -ne 'recorded') { $problems += "the run was not recorded ($($report.run.ledger.status))" }
foreach ($check in $report.checks) { if ($expected[$check.id] -ne $check.version) { $problems += "check $($check.id) is at version $($check.version)" } }
$extractors = @($report.snapshots | ForEach-Object { "$($_.extractor_id) $($_.extractor_version)" } | Sort-Object -Unique)
foreach ($e in $extractors) { if ($e -notlike '*+n5') { $problems += "extractor $e is not at normalization version 5" } }
$notModified = @($report.receipts | Where-Object { $_.status_code -eq 304 }).Count
if ($notModified -gt 0) { $problems += "$notModified receipts are 304: the cache was not fresh" }
uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0 store verify --store store
if ($LASTEXITCODE -ne 0) { $problems += "store verify failed (exit $LASTEXITCODE)" }
$statuses = ($report.receipts | Group-Object status_code | Sort-Object Name | ForEach-Object { "$($_.Name): $($_.Count)" }) -join ', '
""
"Run id:     $($report.run.id)"
"Started:    $($report.run.started_at)"
"Cernis:     $($report.run.cernis_version)"
"Ledger:     $($report.run.ledger.status), tip $($report.run.ledger.tip.sequence) $($report.run.ledger.tip.entry_hash)"
"Extractors: $($extractors -join ', ')"
"Receipts:   $statuses"
if ($problems.Count -eq 0) {
  Add-Content -Encoding ASCII counted-runs.txt $report.run.id
  $verdict = "COUNTED, run $(@(Get-Content counted-runs.txt).Count) of 5"
} else {
  $verdict = "VOID: " + ($problems -join '; ')
}
Add-Content -Encoding UTF8 log.md "- $d, started $($report.run.started_at): run $($report.run.id): $verdict"
$verdict
```

What to check in the output:

- `store verify` ends with `Result: VERIFIED`.
- `Cernis:` is `0.2.0`, and `Ledger:` starts with `recorded`.
- `Extractors:` lists `dev.article 2+n5` and `wordpress.entry 2+n5`.
- `Receipts:` is mostly `200`. A few others are normal (an earlier experiment saw one 403 and one 404 every run). There must be no `304`.
- The last line is `COUNTED, run N of 5` or `VOID: <reasons>`.

Then fill in that day's row in `log.md`, in the "Days" table:

- **Date** and **Started (UTC):** from `Started:` (it is already in UTC).
- **Run id:** from `Run id:`.
- **Check:** `COUNTED` or `VOID`.
- **Published since the last run:** every post published since the previous run, or "none". Each post also goes in the publish log.
- **Anything unusual:** a slow run, an error message, a receipt status you have not seen before, a site that was down. Or "none".

If the run is void, also add a row to "Void or failed runs", and go to "If something goes wrong".

### The five days at a glance

Print this, or copy it, and tick it off.

| Day | Date | Run id | Check (COUNTED or VOID) |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |

## 5. After the fifth run

Do this any time after run 5 is `COUNTED`, in one PowerShell window. It reads the pages from the store, not from the web.

### Verify the store

```powershell
Set-Location "$HOME\cernis-c2d"
uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0 store verify --store store
"Exit code: $LASTEXITCODE"
```

It must end with `Result: VERIFIED` and `Exit code: 0`. If it does not, stop and bring the output back.

### Compare the runs

This compares run 1 with run 2, 2 with 3, 3 with 4, and 4 with 5, for each of the ten pages (40 comparisons, the ones the claim is judged on). It then compares run 1 with run 5 for each page (10 more, reported alongside). It reads the run ids from `counted-runs.txt`. Each comparison is written twice: as JSON, for the summary, and as Markdown, to read.

```powershell
Set-Location "$HOME\cernis-c2d"
$ids = @(Get-Content counted-runs.txt)
if ($ids.Count -ne 5) { throw "counted-runs.txt lists $($ids.Count) runs, not 5." }
"Runs 1 to 5: $($ids -join ', ')"
$urls = @(
  'https://www.kenwalger.com/blog/uncategorized/sixty-feet-six-inches-of-october',
  'https://dev.to/kenwalger/sixty-feet-six-inches-of-october-3e00',
  'https://www.kenwalger.com/blog/ai-engineering/a-message-from-our-founder-laasy/',
  'https://dev.to/kenwalger/a-message-from-our-founder-on-the-winding-down-of-laasy-467a',
  'https://www.kenwalger.com/blog/ai-engineering/four-ways-a-test-can-lie/',
  'https://dev.to/kenwalger/four-ways-a-test-can-lie-to-you-2ibf',
  'https://www.kenwalger.com/blog/seo-discoverability/your-website-changed-did-the-ai-get-the-memo/',
  'https://dev.to/kenwalger/your-website-changed-did-the-ai-get-the-memo-2jgc',
  'https://www.kenwalger.com/blog/writing/views-measure-views-nine-years-writing',
  'https://dev.to/kenwalger/views-measure-views-4co7'
)
$failed = 0
$pairs = @(
  @{ From = 1; To = 2; Name = 'diff-1-2' }, @{ From = 2; To = 3; Name = 'diff-2-3' },
  @{ From = 3; To = 4; Name = 'diff-3-4' }, @{ From = 4; To = 5; Name = 'diff-4-5' },
  @{ From = 1; To = 5; Name = 'span-1-5' }
)
foreach ($pair in $pairs) {
  $i = 0
  foreach ($url in $urls) {
    $i++
    $name = "reports\2026-12-c2d-$($pair.Name)-page-$i"
    uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0 diff $url --from $ids[$pair.From - 1] --to $ids[$pair.To - 1] --store store --format json --output "$name.json"
    if ($LASTEXITCODE -ne 0) { $failed++; "FAILED: $name.json (exit $LASTEXITCODE)" }
    uvx --python 3.12 --exclude-newer 2026-12-09T01:00:00Z cernis@0.2.0 diff $url --from $ids[$pair.From - 1] --to $ids[$pair.To - 1] --store store --output "$name.md"
    if ($LASTEXITCODE -ne 0) { $failed++; "FAILED: $name.md (exit $LASTEXITCODE)" }
  }
}
"Comparisons that failed: $failed"
```

It must end with `Comparisons that failed: 0`. "Page 3" always means the third URL in the list above.

### The summary

This reads every comparison and prints, for each one: what kind of page change it found (`none` if the page did not change), how many findings changed, and the cause of each finding change. Then it counts the two falsifiers. It also saves everything it prints to `reports\c2d-summary.txt`.

```powershell
Set-Location "$HOME\cernis-c2d"
$summary = & {
  $read = {
    param($pattern)
    Get-ChildItem $pattern | ForEach-Object {
      $diff = Get-Content -Raw -Encoding UTF8 $_.FullName | ConvertFrom-Json
      $causes = @($diff.finding_changes | ForEach-Object { $_.cause })
      [pscustomobject]@{
        Diff = $_.BaseName
        PageChange = if ($diff.page_change) { $diff.page_change.class } else { 'none' }
        FindingChanges = $causes.Count
        Causes = $causes -join ', '
        Classifiers = (@($diff.classifier_version, $diff.runs.from.classifier_version, $diff.runs.to.classifier_version) | Sort-Object -Unique) -join ', '
      }
    }
  }
  $rows = @(& $read 'reports\2026-12-c2d-diff-*-page-*.json')
  $span = @(& $read 'reports\2026-12-c2d-span-1-5-page-*.json')
  "The four consecutive comparisons (the claim is judged on these):"
  $rows | Sort-Object Diff | Format-Table Diff, PageChange, FindingChanges, Causes -AutoSize -Wrap
  "Diffs read: {0}" -f $rows.Count
  "(a) finding changes with cause UNKNOWN: {0}" -f @($rows | ForEach-Object { $_.Causes -split ', ' } | Where-Object { $_ -eq 'UNKNOWN' }).Count
  "(b) page changes classified UNCLASSIFIED: {0}" -f @($rows | Where-Object { $_.PageChange -eq 'UNCLASSIFIED' }).Count
  "Classifier versions seen: {0}" -f ((@($rows + $span) | ForEach-Object { $_.Classifiers -split ', ' } | Sort-Object -Unique) -join ', ')
  ""
  "Run 1 against run 5 (reported, not counted for (a) or (b)):"
  $span | Sort-Object Diff | Format-Table Diff, PageChange, FindingChanges, Causes -AutoSize -Wrap
  "Span diffs read: {0}" -f $span.Count
} | Out-String -Width 250
$summary | Set-Content -Encoding UTF8 reports\c2d-summary.txt
$summary
```

Check: `Diffs read: 40`, `Span diffs read: 10`, and `Classifier versions seen: 4+h2+p2` (exactly that, nothing else).

### How to read the result

Look at the two lines marked (a) and (b).

- **Both are 0:** the claim holds (subject to the maintainers' review).
- **Either is more than 0:** the claim may be falsified. Before anything else, do the reader-comment check below.

The rows in between are all reported, whatever they show. Some changes are expected and do not count against the claim:

- every kenwalger.com page should show `AUTHOR_FRAME` in every comparison. The blog's sidebar calendar marks the current day, so the frame around the article changes daily;
- DEV pages often show `PLATFORM_RENDERING`. DEV changes its own page layout and code often;
- finding changes with a shown cause (`CHECKER`, `PAGE`, or `RESOURCE`) are reported and do not count.

**An example of (a)** (made up, for illustration). A row like this:

```text
Diff                         PageChange          FindingChanges Causes
2026-12-c2d-diff-3-4-page-6  PLATFORM_RENDERING  1              UNKNOWN
```

means a finding about page 6 changed between runs 3 and 4, and Cernis could not show why. The (a) line would then read 1.

**An example of (b)** (made up). A row like this:

```text
Diff                         PageChange          FindingChanges Causes
2026-12-c2d-diff-1-2-page-3  UNCLASSIFIED        0
```

means page 3 changed between runs 1 and 2, and Cernis could not say who changed it. The (b) line would then read 1.

### The reader-comment check (only if (a) or (b) is more than 0)

A new reader comment changes a page. For each row with `UNKNOWN` or `UNCLASSIFIED`, open that page in a browser and look at its comments. If a comment was posted between those two runs' start times (from the "Days" table), write down in `log.md` the comparison's name and the comment's date and time. Write down only the timestamp: never the comment's text, never its author.

### Bring it back

Do not edit the repository. The results are written up in the procedure's tables and result section (`docs/experiments/2026-12-c2d.md`, then `docs/DESIGN.md` section 8) in a later working session with the repository's maintainers (the Owner and Claude). Bring to that session:

- `reports\c2d-summary.txt`;
- `log.md` (the days, void runs, the publish log, any reader comments);
- `counted-runs.txt`.

Leave the whole `$HOME\cernis-c2d` folder in place, store and caches included, until the result is recorded. The session reads the store and the comparisons from it.

## 6. If something goes wrong

- **A missed day.** Just run the next day, at run 1's time or later. The rule is at least 24 hours, not exactly 24. Use the next day number as normal (it does not skip).
- **A run fails partway** (no `recorded` line, an exit code other than 0, or no report file). Keep everything: the cache folder (it stops a second run that day), any report, and the PowerShell window's output (copy it into a text file in `reports\`, named for the date). Add a row to "Void or failed runs" in `log.md`. Do not run again that day. Repeat it at least 24 hours after the failed run started, with the same day number. Step 2 measures from the latest run in the store, but a run that was never recorded is not in the store, so wait until the same time the next day or later.
- **A version mismatch** (Step 1 says "Wrong build", or Step 4 says `VOID`). The run is void; do not count it. Log it under "Void or failed runs" with Step 4's reasons, and repeat it at least 24 hours later. If it happens twice, stop and ask.
- **`store verify` fails.** Stop. Do not make another run. Bring the output back.
- **An accidental edit to one of the ten pages.** Stop. Write down in `log.md` what was edited and when (UTC). Do not undo it quietly, and do not make further runs. The experiment is then recorded as "incomplete", which is a fine and honest result.
- **Anything else you are unsure about.** Stop, write it down, and ask. A paused experiment is better than a quietly broken one.

## 7. What not to do

- Do not run `uv run cernis`, or any Cernis command other than the pinned `uvx` command.
- Do not edit the ten pages until run 5 is done.
- Do not run twice in one day.
- Do not reuse, copy, or delete a cache folder.
- Do not delete or move the `store` folder, or any file in `reports\`.
- Do not edit `counted-runs.txt` by hand.
- Do not change the dates or times Cernis recorded, in the log or anywhere else.
- Do not change the pinned command (not the version, not the date, not the Python).
