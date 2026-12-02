# Session 12: preparing release 0.1.0

**Date:** 2026-12-02
**Phase:** release (DESIGN.md section 10)
**Version:** 0.1.0 (set in this session; not tagged, not published)

This session prepared Cernis 0.1.0 for PyPI: packaging, a README for a stranger, a stated report format, the changelog, a test of the built package outside the repository, and a reading of the publishing workflow. No check, extractor, or platform behavior changed. Nothing was committed, tagged, pushed, or published. One real request set was made: an audit of the Owner's own post from the installed wheel (Step 5).

## Step 1: packaging

- **Version.** `uv version 0.1.0` set it in `pyproject.toml`, its single source, and in `uv.lock`. `uv version --short` and `uv run cernis --version` give `0.1.0`, and so does the built wheel's metadata (`Version: 0.1.0`).
- **`pyproject.toml`:** `Development Status :: 3 - Alpha`; Python 3.12, 3.13, and 3.14; `Environment :: Console`; topics `Internet :: WWW/HTTP :: Indexing/Search`, `Internet :: WWW/HTTP :: Site Management`, `Text Processing :: Markup :: HTML`, and `Utilities`; `readme = { file = "README.md", content-type = "text/markdown" }`; URLs Homepage, Repository, Issues, Changelog (`CHANGELOG.md` on GitHub), and Documentation (`docs/DESIGN.md` on GitHub); more keywords.
- **The license classifier was not added.** The license is already declared by PEP 639's SPDX expression (`license = "Apache-2.0"`, metadata `License-Expression: Apache-2.0`), which PyPI displays. PEP 639 (https://peps.python.org/pep-0639/, read 2026-12-02) deprecates license classifiers, says build tools "MAY raise an error if one or more license classifiers is included" alongside `License-Expression`, and that the presence of license classifiers "SHOULD NOT raise an error unless `License-Expression` is also provided". `uv_build` accepted the combination when tried, but a tool or index along the way may not, and a failed first upload is the costliest failure of this release. A comment in `pyproject.toml` says why.
- **Package data.** Cernis reads two files at run time, both through `importlib.resources`: `cernis/data/head_fields.toml` and `cernis/data/ai_crawlers.toml`. Both are in the wheel, with `py.typed` and the license. No other file is read from outside the package. The built-in platforms are registered in code (`cernis.platforms.builtin`), not through entry points, so the wheel has one entry point, the `cernis` console script; the `cernis.platforms` group is for third-party plugins only.
- **Dependencies.** Runtime: `httpcore>=1.0.9,<2`, `httpx>=0.28.1,<0.29`, `idna>=3.10,<4` (upper bound added), `selectolax>=1.0.2,<2` (upper bound added: Cernis uses selectolax's Lexbor API, and the lock holds 1.0.2), and `sovereign-sdk-ledger>=2.0.0,<3.0.0`. The dev tools (mypy, pydoclint, pytest, ruff) are in the `dev` dependency group only, not in `Requires-Dist`.

## Step 2: the README for a stranger

- A **Quickstart** right after the opening description: `uv tool install cernis` or `pipx install cernis`, or `uvx cernis` once; `cernis audit <url>`; the three sections; "owned, assumed" and `--site-type`; the polite-use rule.
- **An example report**, marked as an excerpt: Cernis 0.1.0 auditing the Owner's own post (his content, principle 9), from the installed wheel in Step 5, run `20261202T011320Z-bd5d40` (into a temporary store, since deleted). Its Summary, its Site finding, three observed findings, the empty Recommendations section (the post needs none), and one not-determinable finding with a long URL shortened as `[...]`.
- **Install** from PyPI first; **install from source** second, for contributors, who run commands through `uv run`. Usage examples now say `cernis ...`.
- **Status:** "0.1.0, alpha", with what is stable (the finding model, the three statuses, the actors, evidence and receipts) and what may change (command options, report formats).
- **Links:** the logo already used `raw.githubusercontent.com`. Every relative link (`docs/...`, `BRAND.md`, `LICENSE`) is now an absolute GitHub link; the built wheel's description was checked to hold none.

## Step 3: a stated report format

The JSON report already carries `"format": "cernis-report"` and `"format_version": 1`, so no field was added. `docs/REPORTS.md` documents them and the policy: before 1.0 a report format may change in a minor release; every change to the JSON report bumps `format_version` and is listed in the changelog; scripts should check `format` and `format_version`. Version 1 is the format released in 0.1.0. The module's docstring (`src/cernis/report/json_report.py`) said adding a field did not bump the version; it now states the new policy, from 0.1.0 on. The golden reports changed only in the Cernis version (`0.1.0.dev0` to `0.1.0`, in `cernis_version` and the user agent), regenerated and read.

## Step 4: changelog and docs

- `CHANGELOG.md`: an empty `[Unreleased]`, then `[0.1.0] - YYYY-MM-DD` (the Owner fills in the date on release day), with **Highlights** first (what Cernis checks, cross-posts, history and diffs, platforms and plugins, the default, report formats), then the detailed Added, Changed, Fixed, and Security lists.
- `docs/RELEASING.md`: a new "Before tagging: check PyPI and the package" (the trusted publisher, with the sovereign-sdk 2.0.0 lesson, and `twine check` with absolute README links); and "If something goes wrong" rewritten so a pushed tag is never moved, deleted and recreated, or reused (re-run the failed jobs for a setting; the next patch version for a code fix). The workflow itself matched the document otherwise.
- `docs/REPORTS.md` (new), `CLAUDE.md` ("Current stage" and "Next").

## Step 5: the package, tested as a stranger would

All in a temporary folder outside the repository (`%TEMP%\cernis-release-test`), deleted afterward:

1. `uv build --no-sources --out-dir <temp>\dist`: `cernis-0.1.0-py3-none-any.whl` and `cernis-0.1.0.tar.gz`. `uvx twine check <temp>\dist\*`: both PASSED (run again after the README's last change).
2. The wheel: `Version: 0.1.0`, `Requires-Python: >=3.12`, the five dependencies above, `License-Expression: Apache-2.0`, the classifiers and URLs, `Description-Content-Type: text/markdown`; files `cernis/data/head_fields.toml`, `cernis/data/ai_crawlers.toml`, `cernis/py.typed`, and the license; `entry_points.txt` with `cernis = cernis.cli:main` and no `cernis.platforms` group. The description holds the Quickstart, the absolute logo URL, and no relative link.
3. A fresh virtual environment (`uv venv --python 3.12`), the wheel installed with `uv pip install`, run from the temporary folder: `cernis --version` printed `cernis 0.1.0`; `cernis` was imported from the environment's `site-packages`; `cernis checks` listed the 22 checks. `cernis audit https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/ --store store --cache-dir cache --output report.md` recorded run `20261202T011320Z-bd5d40` (tip 72), the report rendered (Sites, Summary, Site 1, Observed 50, Recommendations 0, Not determinable 4), `cernis runs --store store` listed the run, and `cernis store verify --store store` gave `VERIFIED`. After rebuilding with the final README, the reinstalled wheel again printed `cernis 0.1.0`, listed the checks, and verified the store.
4. `uv tool install <wheel>` into a temporary tool directory (`UV_TOOL_DIR` and `UV_TOOL_BIN_DIR` set to the temporary folder, so the Owner's own tool directory was not touched): `cernis --version` printed `cernis 0.1.0`, and `cernis checks` ran.
5. The temporary folder (build output, virtual environment, tool directory, store, and cache) was deleted. The repository's own `dist\` (git-ignored, holding the 0.0.1 files from before) was left as it was.

## Step 6: the publishing workflow

- **Trigger:** a **published GitHub release** (`on: release: types: [published]`), not a tag push. The tag must be `vX.Y.Z` and equal `v` plus the version in `pyproject.toml`, so `v0.1.0`.
- **Workflow file:** `.github/workflows/publish.yml` (PyPI's "workflow name" is `publish.yml`). **Environment:** `pypi`.
- **Before publishing:** the `checks` job runs `ci.yml` (all six checks, on Python 3.12, 3.13, and 3.14) on the tagged commit; the `build` job checks the tag's form and that it equals the version, that the checked-out commit is the tag's and is on `main`, builds with `uv build --no-sources`, checks `dist/` holds exactly the wheel and sdist, installs the wheel in an isolated environment and checks `cernis --version`, and writes the commit and SHA-256 hashes to the run summary; `publish` then waits for approval on the `pypi` environment and uploads with `pypa/gh-action-pypi-publish` (pinned to a commit).
- **For a first Trusted Publishing upload of an existing project:** nothing in the workflow is wrong, and it was not changed, so no audit was proposed. What would fail is outside it: (1) **no trusted publisher on the `cernis` project** (0.0.1 was uploaded with a token, so none was created then): the upload is rejected with an "invalid publisher" error; (2) **a missing `pypi` environment** in the repository, or its tag rule not allowing `v0.1.0`: the `publish` job cannot run; (3) **a remaining API token** does not break the upload, but `docs/RELEASING.md` says to delete it. Also: pushing `main` starts `ci.yml` too, so the "latest run" in `gh run list` may be CI rather than the publish run; the steps below filter by workflow.

## Release steps for the Owner (Windows PowerShell)

1. **PyPI check, before tagging.** On pypi.org, open **Your projects**, **cernis**, **Manage**, **Publishing**. Confirm a GitHub trusted publisher with owner `kenwalger`, repository `cernis`, workflow `publish.yml`, environment `pypi`. If it is missing, add it with exactly those values. In GitHub, confirm **Settings**, **Environments** has `pypi`, with your required review and a deployment tag rule `v*`.
2. **Fill in the changelog date** in `CHANGELOG.md`: change `## [0.1.0] - YYYY-MM-DD` to the release day, for example `## [0.1.0] - 2026-12-02`, in your editor (it is one line; an editor avoids PowerShell 5.1 adding a byte-order mark).
3. **Commit and push to `main`:**

   ```powershell
   git add -A
   git status
   git commit -F commit-message.txt
   git push origin main
   ```

   `git status` should show, staged: modified `CHANGELOG.md`, `CLAUDE.md`, `README.md`, `docs/RELEASING.md`, `pyproject.toml`, `src/cernis/report/json_report.py`, `tests/golden/audit.json`, `tests/golden/audit.md`, `uv.lock`; new `docs/REPORTS.md` and `docs/sessions/SESSION-12.md`. `commit-message.txt` is git-ignored and does not appear. Wait for CI on `main` to pass before tagging.
4. **Tag, then publish the GitHub release** (the release, not the tag, starts the workflow):

   ```powershell
   git tag -a v0.1.0 -m "Cernis 0.1.0"
   git push origin v0.1.0
   $c = Get-Content CHANGELOG.md -Raw
   $notes = [regex]::Match($c, '(?s)## \[0\.1\.0\].*?(?=\r?\n## \[0\.0\.1\])').Value
   [IO.File]::WriteAllText("$PWD\release-notes.md", $notes, (New-Object System.Text.UTF8Encoding $false))
   gh release create v0.1.0 -R kenwalger/cernis --verify-tag --title "Cernis 0.1.0" --notes-file release-notes.md
   Remove-Item release-notes.md
   ```

5. **Watch the workflow, and approve.**

   ```powershell
   $id = gh run list -R kenwalger/cernis --workflow publish.yml --limit 1 --json databaseId --jq '.[0].databaseId'
   gh run watch $id -R kenwalger/cernis
   ```

   When `checks` and `build` have passed, the `publish` job waits for you. Open the run (`gh run view $id -R kenwalger/cernis --web`), compare the commit in the run summary with `git rev-parse "v0.1.0^{commit}"`, note the SHA-256 values, then **Review deployments**, `pypi`, **Approve**. If a job fails, get its log:

   ```powershell
   gh run view $id -R kenwalger/cernis --log-failed
   ```

6. **Verify:**

   ```powershell
   pip index versions cernis
   ```

   It should list 0.1.0. Open https://pypi.org/project/cernis/0.1.0/ and check that the README renders with the logo and that the two files' SHA-256 values match the run summary. In a new terminal: `uvx --refresh cernis --version` prints `cernis 0.1.0`.
7. **If the upload fails after tagging:** do not move or reuse the tag. Fix the cause; if it is a setting (the trusted publisher, the environment), re-run the failed job: `gh run rerun $id -R kenwalger/cernis --failed`. If the fix needs code, release 0.1.1 (new version, new commit, new tag).
8. **After the release:** `uv version 0.2.0.dev0`, and commit `pyproject.toml` and `uv.lock` together.

## Checks

All six pass in Git Bash and in PowerShell, `--python 3.12` included: 1,768 tests (unchanged in number; the two goldens regenerated for the version).

## Decisions

1. No license classifier, for the reason in Step 1.
2. Upper bounds for `idna` and `selectolax`.
3. The report-format policy is the Owner's (Step 3); JSON format version 1 is the released format.
4. `docs/RELEASING.md`'s recovery follows the Owner's rule: a pushed tag is never moved or reused.

## Audit

None. The publishing workflow was not changed.

## Not touched

Every check, extractor, and platform; the workflows; earlier session records.
