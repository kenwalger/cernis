# Example reports

## `report-example.html`

An HTML report of one of the author's own posts, made with Cernis 0.2.0.dev0 on 2026-12-02 (Session 13):

```bash
cernis audit https://www.kenwalger.com/blog/ai-engineering/do-you-need-an-ai-review-panel/   --site-type wordpress --format html --output docs/examples/report-example.html   --store <a temporary store> --cache-dir <a temporary cache>
```

It is run `20261202T155228Z-5e7363`, recorded in a temporary receipt store that was then deleted, so its ledger tip in the header refers to no store you can check. The page is the author's own content (DESIGN.md section 2, principle 9).

The post has nothing for its author to act on, so **What you can act on** says only "Nothing here for you to act on." That is a result, not an empty report: the full findings below it (51 observed, 4 not determinable) are what Cernis verified and what it could not.

To view it, download the file and open it in a browser. GitHub shows HTML files as source. It makes no request of any kind (no script, no font, no image from anywhere), so it works offline, and it follows your system's light or dark setting.
