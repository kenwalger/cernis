# Example reports

Two HTML reports of the author's own content (DESIGN.md section 2, principle 9), and an example map. To view a report, download the file and open it in a browser; GitHub shows HTML files as source. Neither report makes a request of any kind (no script, no font, no image from anywhere), so both work offline, and both follow your system's light or dark setting.

## `report-before.html`: December 1, before the structured-data fix

Run `20261201T184701Z-750291`, made by Cernis 0.1.0.dev0 on 2026-12-01 with `cernis pairs --from-dev-user kenwalger`: 22 of the author's cross-posts, 44 pages, 2,025 findings. It was rendered from the receipt store, with no request, by `cernis report` (Session 14):

```bash
cernis report --run 20261201T184701Z-750291 --format html --output docs/examples/report-before.html
```

The header says so ("Rendered from the store by Cernis 0.2.0.dev0 on 2026-12-02."), and the run keeps its own Cernis version and every check version it was recorded with. The store's record of this run predates some of what reports show now, and the report says so where each would be: "Site types: not recorded", "Platform plugins skipped: not recorded", and the DEV source's "receipts not recorded" and "Notes: not recorded".

## `report-after.html`: after the fix

Run `20261202T155228Z-5e7363`, made by Cernis 0.2.0.dev0 on 2026-12-02 (Session 13) with `cernis audit <post> --site-type wordpress`, into a temporary store that was then deleted: one page, the post below, 55 findings. Its report was written as the run was made, by Session 13's renderer, so it does not have Session 14's report changes (the tables, the paired action items, the article sentence). Rendering it again would need the post to be audited again.

## What changed for the one post in both

The post is https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/. These are plain counts of the two reports' findings about it.

- **Action items:** 2 before (the recommendations from `peri.jsonld.article` and `peri.author`, to add Article structured data and its author), 0 after.
- **Findings:** 47 about the post before; 55 in the after report, of which 1 is the site-level `epi.llms_txt` finding (in the before run, the site's `epi.llms_txt` findings were recorded once, against another of its pages, so none is about this post).

**Check versions differ for every check in the comparison**, so by the rule this comparison follows, no check's findings are counted as a change in the page: a finding from a check at a different version may differ because the check changed, not the page.

| Check | Before | After |
|---|---|---|
| `epi.canonical.resolves` | 2 | 3 |
| `epi.links.resolve` | 2 | 4 |
| `epi.llms_txt` | 1 (recorded against another page of the site) | 2 |
| `epi.og.image.resolves` | 3 | 4 |
| `epi.robots.access` | 1+c1+m2 | 2+c1+m2 |
| `epi.sitemap.listed` | 2 | 3 |
| `peri.author` | 1 | 2 |
| `peri.canonical.absolute` | 2 | 3 |
| `peri.canonical.present` | 1 | 2 |
| `peri.canonical.single` | 2 | 3 |
| `peri.content.served` | 1 | 3 |
| `peri.dates` | 1 | 3 |
| `peri.jsonld.article` | 1 | 2 |
| `peri.jsonld.parses` | 3 | 4 |
| `peri.lang` | 3 | 4 |
| `peri.meta.description` | 1 | 2 |
| `peri.og.core` | 4 | 5 |
| `peri.og.url_matches_canonical` | 3 | 4 |
| `peri.robots.directives` | 2 | 3 |
| `peri.title` | 2 | 3 |

Same-version checks with changed findings: none, because no check is at the same version in both runs. The two action items before and none after is a fact about these two reports, not a measure of the page alone. A like-for-like comparison would need two runs of the same Cernis version, before and after a change to the page.

## `cernis-map.toml`

A complete map to copy and edit: a WordPress blog under `/blog/`, a static site at the root of its host, and one pair. `cernis pairs --help` shows the same map. Every key is in `docs/PAIR-MAP.md`.
