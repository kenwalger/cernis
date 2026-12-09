# Session 15b: release 0.2.0 prepared

**Date:** 2026-12-08 (local; 2026-12-09 UTC)
**Phase:** 0.2.0
**Version:** 0.2.0 (from 0.2.0.dev0)

The Owner audited the home page https://www.kenwalger.com/ twice with the Session 15 build, before and after changing it: run `20261208T230302Z-b47b7c` (before) and run `20261209T000051Z-ac3866` (after), both in the main store. This session made them the example reports, set the version to 0.2.0, moved the changelog, ran the checks and a fresh-install check, and wrote the release commands. Nothing was committed, tagged, or published. Session 15's work was still uncommitted; at the Owner's request it is committed first, with its own message, and the release is a second commit. The Owner declined the `fast` audit of `src/cernis/report/summary.py` proposed in Session 15.

## The examples

- **Check versions:** the same in both runs, all 17 checks with findings (compared from each run's JSON report, rendered from the store): `peri.canonical.present` 2, `peri.canonical.single` 3, `peri.meta.description` 2, `peri.og.core` 5, `peri.og.url_matches_canonical` 4, `peri.lang` 4, `peri.jsonld.parses` 4, `peri.title` 3, `peri.robots.directives` 4, `peri.jsonld.article` 2, `peri.dates` 3, `peri.author` 2, `peri.content.served` 3, `epi.robots.access` 2+c1+m2, `epi.sitemap.listed` 3, `epi.links.resolve` 5, `epi.llms_txt` 3. Both runs: Cernis 0.2.0.dev0, extractor `generic` 2+n5, the site declared `owned`.
- **Rendered** after the version was set, so each header says "Rendered from the store by Cernis 0.2.0 on 2026-12-09." (`cernis report --run <id> --format html --output docs/examples/report-<before|after>.html`). They replace the review-panel examples (runs `20261201T184701Z-750291` and `20261202T155228Z-5e7363`, whose check versions all differed).
- **Counts:** 39 findings before (32 observed, 4 recommendations, 3 not determinable), 37 after (32, 2, 3). Action items: 4 before, 2 after.
- **Checks whose findings changed**, compared by finding key (status, actor, defect, and summary): `peri.lang` (no `lang`, a WCAG 3.1.1 defect, then `'en'`) and `epi.sitemap.listed` (not listed in `/blog/sitemap-1.xml` and `/blog/image-sitemap-1.xml`, a defect, then listed in `/sitemap.xml`), each with its recommendation gone. Every other finding is the same.
- `docs/examples/README.md` rewritten for them, with the note that the two remaining items (`peri.jsonld.article`, `peri.author`) are article recommendations on a page that is not an article. Links updated in the README (the Reports section) and the CHANGELOG's example entry; no other file links to the examples outside session records and friction logs, which are not rewritten.

## The version and the changelog

- `uv version 0.2.0` (updates `pyproject.toml` and `uv.lock`); `uv version --short` and `uv run cernis --version` say `0.2.0`.
- `CHANGELOG.md`: `[Unreleased]` moved to `## [0.2.0] - 2026-12-08` with a short opening paragraph, and an empty `[Unreleased]` above it. The date is today's local date; if the tag is made on a later day, change it in the release commit. No check, extractor, or platform changed since 0.1.1 (`git diff v0.1.1 -- src/cernis/checks src/cernis/parse src/cernis/platforms` is empty), as the paragraph says.
- README Status line: `0.2.0, alpha.`
- **Goldens:** no golden holds a literal version. The placeholder `<CERNIS_VERSION>` covers every place a report embeds the running version: the Markdown, HTML, and summary headers (`Cernis <version>`), and in `audit.json` 17 `cernis_version` fields and 16 user agents (`Cernis/<version> (`). `test_the_goldens_name_no_cernis_version` and every golden test pass at 0.2.0.

## Checks

All six, in both shells, one at a time: each a separate command, none chained, none overlapping. 1943 tests.

| Check | Git Bash | PowerShell |
|---|---|---|
| `uv run ruff check .` | passed | passed |
| `uv run ruff format --check .` | passed | passed |
| `uv run mypy --strict` | passed | passed |
| `uv run pydoclint src tests` | passed | passed |
| `uv run pytest` (3.14) | 1943 passed (1 min 56 s) | 1943 passed (3 min 30 s) |
| `uv run --isolated --python 3.12 pytest` | 1943 passed (2 min 22 s) | 1943 passed (3 min 10 s) |

No run stalled. In Session 15 every stall was a second test run chained in one command; run separately, none did.

## Fresh install

Outside the repository, in a temporary folder removed afterwards:

1. `uv build --no-sources --out-dir <temp>\dist`: `cernis-0.2.0-py3-none-any.whl` and `cernis-0.2.0.tar.gz`; `uvx twine check` passed both (RELEASING.md, "Before tagging", item 2).
2. A new environment (`uv venv --python 3.12`, the declared floor), the wheel installed into it: `cernis --version` printed `cernis 0.2.0`.
3. A synthetic page (hand-written, `lang`, a canonical, a description, no links), served by `python -m http.server` on 127.0.0.1:8765, audited with `cernis audit http://127.0.0.1:8765/post.html --allow-loopback --site-type owned` and a temporary cache and store, with `--summary`: exit 0, run recorded, the loopback warning printed, and the summary showed 2 action items (`peri.jsonld.article`, `peri.author`), 36 observed, 0 not determinable.
4. The summary's own command, `cernis report --run <id> --store <temp store> --format html --output report.html`, as printed, exited 0; `cernis store verify` said `VERIFIED`.
5. The server was stopped and the folder removed.

## The release commands

Given to the Owner in this session's final summary, in Windows PowerShell, following `docs/RELEASING.md`: commit (`git add -A`, `git commit -F commit-message.txt`), push `main`, wait for CI on the pushed commit, the before-tagging checks (PyPI's trusted publisher; the package check was done here), confirm the commit is on `origin/main`, tag `v0.2.0` and push it, publish the GitHub release with the `[0.2.0]` section as notes (extracted to a file; the extraction was tried here), check the `checks` and `build` jobs and the run summary, approve the `pypi` deployment, and verify with `uvx --refresh cernis@0.2.0 --version`. After it, `uv version 0.3.0.dev0` in its own commit.

Stopped before the tag, as asked.
