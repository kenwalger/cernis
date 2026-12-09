# Example reports

Two HTML reports of the author's own site (DESIGN.md section 2, principle 9), and an example map. To view a report, download the file and open it in a browser; GitHub shows HTML files as source. Neither report makes a request of any kind (no script, no font, no image from anywhere), so both work offline, and both follow your system's light or dark setting.

Both are audits of one page, the home page https://www.kenwalger.com/, before and after the author changed it, made by the same build of Cernis (0.2.0.dev0, the build released as 0.2.0) with `cernis audit` and the site declared `owned`. Both were rendered from the receipt store, with no request, by `cernis report` (Session 14), on 2026-12-09 (UTC) by Cernis 0.2.0, and each header says so:

```bash
cernis report --run 20261208T230302Z-b47b7c --format html --output docs/examples/report-before.html
cernis report --run 20261209T000051Z-ac3866 --format html --output docs/examples/report-after.html
```

## `report-before.html`: December 8, before the change

Run `20261208T230302Z-b47b7c`, 2026-12-08 at 23:03 UTC: one page, 39 findings (32 observed, 4 recommendations, 3 not determinable).

## `report-after.html`: December 9, after the change

Run `20261209T000051Z-ac3866`, 2026-12-09 at 00:00 UTC, about an hour later: one page, 37 findings (32 observed, 2 recommendations, 3 not determinable).

## What changed

**Every check version is the same in both runs**, so a changed finding is a change in what the page and its site served, not in Cernis. The 17 checks with findings, in both runs: `peri.canonical.present` 2, `peri.canonical.single` 3, `peri.meta.description` 2, `peri.og.core` 5, `peri.og.url_matches_canonical` 4, `peri.lang` 4, `peri.jsonld.parses` 4, `peri.title` 3, `peri.robots.directives` 4, `peri.jsonld.article` 2, `peri.dates` 3, `peri.author` 2, `peri.content.served` 3, `epi.robots.access` 2+c1+m2, `epi.sitemap.listed` 3, `epi.links.resolve` 5, and `epi.llms_txt` 3. The page was read by the same extractor in both, `generic` 2+n5.

- **Action items:** 4 before, 2 after.
- **Checks whose findings changed:** two, each by one finding and its recommendation.
  - `peri.lang`: before, "The page does not declare a language (no lang attribute on `<html>`); WCAG 2 success criterion 3.1.1 (Language of Page, Level A) requires one.", a defect, with the recommendation to add one. After, "The page declares its language as 'en'.", and no recommendation.
  - `epi.sitemap.listed`: before, the sitemap read (`/blog/sitemap-1.xml` and `/blog/image-sitemap-1.xml`) did not list the page, a defect, with the recommendation to add it. After, "The sitemap https://www.kenwalger.com/sitemap.xml lists the page.", and no recommendation.
- **Every other finding is the same** in status, actor, defect, and summary, by its key.

The two action items left, from `peri.jsonld.article` and `peri.author`, recommend Article structured data and its author. A home page is not an article, and every report says that article recommendations may not apply to a page that is not one: Cernis audits each URL as an article, since it cannot tell which pages are not.

## `cernis-map.toml`

A complete map to copy and edit: a WordPress blog under `/blog/`, a static site at the root of its host, and one pair. `cernis pairs --help` shows the same map. Every key is in `docs/PAIR-MAP.md`.
