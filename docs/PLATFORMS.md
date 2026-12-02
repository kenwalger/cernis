# Platform plugins

A **platform** tells Cernis which kind of site a page is on, so it can find the article body and say who controls what. Cernis ships with built-in platforms (GitHub Pages, Medium, self-hosted WordPress, and others: DESIGN.md section 3, "Platforms"), and you can add your own as a plugin: a small Python package that Cernis finds when it is installed in the same environment. Built-in platforms use exactly the interface described here.

This page was written in Session 11 (2026-12-01).

## How Cernis chooses a site type

For each page, the first of these that applies decides:

1. a **declared** site type: `--site-type`, or the URL's entry in a pair map (`docs/PAIR-MAP.md`);
2. the longest matching **prefix** rule (`[[site]]` in a pair map);
3. a **known host** (`dev.to`), or a platform's **host match**, which works before the page is fetched;
4. a platform's **page-signal match**, after the fetch, such as a `generator` meta tag;
5. a platform's host match on the **requested** URL, carried to the final page when the page redirected to a host nothing recognizes, with the evidence "matched by host on the requested URL, then redirected to the final host";
6. otherwise **`owned`, assumed**. The report says, once per site: "Site type: owned (assumed: Cernis did not recognize this site; declare it with `--site-type` or a map entry to confirm)."

Within steps 3 and 4, platforms are asked in order: the built-ins first, in their own order, then plugins sorted by id. The first match wins; every other platform that matched the same page in that step is recorded next to it as evidence, never chosen. A declaration or a prefix always wins over any platform.

## A complete minimal plugin

Two files make a plugin. The package name, the module name, and the platform id are yours to choose.

`pyproject.toml`:

```toml
[project]
name = "cernis-platform-exampleblog"
version = "0.1.0"
dependencies = ["cernis"]

[project.entry-points."cernis.platforms"]
exampleblog = "cernis_exampleblog:ExampleBlog"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

`cernis_exampleblog.py`:

```python
"""A Cernis platform for the (fictional) ExampleBlog hosting service."""

from urllib.parse import urlsplit

from cernis.parse import SiteType
from cernis.parse.extractors import Extractor
from cernis.platforms import PageSignals, PlatformMatch, Signal


class ExampleBlog:
    """ExampleBlog: posts at <name>.exampleblog.net, or on a custom domain."""

    id = "exampleblog"
    version = "1"
    site_type = "exampleblog"
    head_fields = {
        "default": "UNKNOWN",
        "source": "ExampleBlog writes the page template.",
        "field": [
            {"name": "title", "control": "AUTHOR", "source": "The post's title field."},
        ],
    }
    extractor = Extractor(id="exampleblog.post", version="1", selectors=(".post-body",))

    def match(self, url: str, page: PageSignals | None) -> PlatformMatch | None:
        """Match ExampleBlog's hosts, or (after the fetch) its generator tag."""
        host = (urlsplit(url).hostname or "").lower()
        if host.endswith(".exampleblog.net"):
            return PlatformMatch(
                site=SiteType(self.site_type),
                signal=Signal.HOST,
                evidence=f"host {host}",
                extractor=self.extractor,
            )
        if page is not None:
            for generator in page.generators:
                if generator.startswith("ExampleBlog"):
                    return PlatformMatch(
                        site=SiteType(self.site_type),
                        signal=Signal.PAGE,
                        evidence=f"generator meta: {generator}",
                        extractor=self.extractor,
                    )
        return None
```

Install it into the environment Cernis runs in (`uv pip install -e .` or `pip install -e .` from the plugin's directory), and every `cernis audit`, `pair`, and `pairs` run uses it. The test suite loads this exact example from this page (`tests/test_platforms.py`), so it stays correct.

## The interface

A platform is any object with these attributes (the `cernis.platforms.Platform` protocol). The entry point may name an instance, or a class that takes no arguments.

| Attribute | Required | Meaning |
| --- | --- | --- |
| `id` | yes | A short, stable, lowercase name, such as `ghost`. It must not repeat a built-in's or another plugin's. |
| `version` | yes | The platform's version, a string. Bump it whenever `match`, the site type, the controls, or the extractor change. |
| `match(url, page)` | yes | Returns a `PlatformMatch`, or `None`. |
| `site_type` | no | A site type the plugin defines: a lowercase name (a letter, then letters, digits, or hyphens; at most 40 characters). It cannot be a built-in type (`dev`, `wordpress`, `owned`, `hosted`) or `generic`. |
| `head_fields` | no | Who controls each head field on that site type, shaped like one `[site.<type>]` section of `src/cernis/data/head_fields.toml`: a `default` control, a `source`, and a list of `field` tables (`name` or `pattern`, `control`, `source`). It needs a `site_type`. Without it, every field on that site type is `UNKNOWN`. |

**What `match` receives.**

- `url`: before the fetch, the URL Cernis is about to request; after it, the URL the page answered at, after redirects.
- `page`: `None` before the fetch, so only a host match can work then. After the fetch, a `PageSignals` with:
  - `url` and `host` (lowercase);
  - `generators`: the `content` of every `<meta name="generator">`, stripped, in document order;
  - `resources`: the absolute URL of every `<link href>`, `<script src>`, and `<img src>`, in document order;
  - `tree`: the parsed document (selectolax's Lexbor parser), for anything else. Read it; never change it.

`match` is called once per page before the fetch and once after (with the page), and must not make network requests or keep state between pages.

**What a `PlatformMatch` says.**

- `site`: the site type to use. A built-in type (`SiteType.OWNED` for a host the author deploys to, `SiteType.HOSTED` for a platform that controls the template, where head and template findings are `UNKNOWN` and findings about the article body are `AUTHOR`, `SiteType.WORDPRESS`, `SiteType.DEV`), or the plugin's own (`SiteType(self.site_type)`).
- `signal`: `Signal.HOST` or `Signal.PAGE`.
- `evidence`: what was seen, in a phrase. It is recorded with the snapshot and shown in the report, so a reader can check it.
- `extractor`: how to find the article body (`cernis.parse.extractors.Extractor`, with CSS `selectors` tried in order; the first that matches anything decides, and more than one match is no body). `None` uses the site type's built-in extractor: `wordpress.entry` for WordPress, `dev.article` for DEV, and otherwise the generic extractor's body rule (DESIGN.md section 3).

**Who controls what.** Actors follow the site type. A plugin's own type is `UNKNOWN` everywhere except where its `head_fields` say otherwise for a head field; every other rule (the article body, how the page is served, robots.txt) treats it as unknown. Claim only what a source shows: give each field's `source`.

## Versions and history

Every snapshot records how its site type was chosen (`declared`, `prefix`, `host`, `detected`, or `assumed`), the site type, and, when detected, the platform's `id`, `version`, signal, and evidence. The report's header lists each site with how it was typed, and the JSON report's `sites` carries the same.

`cernis diff` treats the same platform at a different `version` between two runs of a page as a `CHECKER` change, like a check's or an extractor's version: Cernis changed, not the page. A different platform, or none, follows from the page (a generator removed, a migration), and so does a different piece of evidence alone (a generator moving from `Ghost 5.1` to `Ghost 5.2`): neither is a `CHECKER` change. An extractor's `id` and `version` are recorded too, so changing your extractor needs a new extractor version as well as a new platform version.

## When a plugin fails

Entry points are loaded in order of name (then value), so if two plugins give the same `id`, the same one wins on every machine; the other is skipped. Each plugin's `id` and `version` are read once, when it loads.

A plugin is skipped when it raises while loading, is not a platform (no `id`, `version`, or `match`), repeats an id, claims a `site_type` another plugin already owns, or gives a site type or controls that do not load; nothing it gives is registered unless all of it loads. Loading again without `head_fields` leaves its type `UNKNOWN`, whatever an earlier load registered. A plugin whose `match` raises, or returns anything but `None` or a well-formed `PlatformMatch` (a `SiteType`, a `Signal`, non-blank text evidence, an `Extractor` or `None`, and no `Signal.PAGE` when `page` is `None`), is treated as not matching that page. A plugin whose extractor raises is replaced, for that page, by the site type's built-in extractor. Every skip is recorded in the run as a fact (the plugin's id, the stage, `load`, `match`, or `extract`, the error's type, and how many times), shown in the report's header and in the JSON's `platform_skips`. A plugin never crashes a run and never changes a result silently.

`page.tree` is a parse of its own, not the one Cernis extracts the article from, so a plugin cannot change what is extracted; but plugins share it, so do not change it.
