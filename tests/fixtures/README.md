# Test fixtures

All fixtures in this directory are synthetic: hand-written HTML pages, robots.txt files, and sitemaps. None is captured from a real page, and none may be.

- Write each fixture by hand to exercise one condition (a missing canonical, two canonicals, a relative canonical, and so on).
- Real fetched pages live only in the git-ignored cache, never here.

## The pages

Each imitates the structure of a DEV article or a WordPress entry. The hosts are `dev.to` (so host-based extractor selection can be tested) or reserved example domains, the author is "Example Author", and every token is made up.

| Fixture | Imitates | Condition |
| --- | --- | --- |
| `dev-article.html` | DEV | Well formed: one canonical (pointing at the WordPress original), description, `og:*`, one JSON-LD block, `#article-body`, a CSRF token and hashed assets |
| `wordpress-entry.html` | WordPress | Well formed: single-quoted attributes, Yoast-style JSON-LD graph, `.entry-content`, `?ver=` assets, a `_wpnonce` |
| `missing-canonical.html` | WordPress | No `rel="canonical"` link (other `link` elements present) |
| `two-canonicals.html` | WordPress | Two canonicals with different hosts, one with `rel="CANONICAL"` |
| `relative-canonical.html` | WordPress | A canonical that is a path |
| `missing-og.html` | WordPress | No `og:url` or description, no `html lang`, an `og:` property in `name=`, and an empty `og:image` |
| `broken-jsonld.html` | WordPress | Four JSON-LD blocks: valid, broken, an array with a list `@type`, and empty; plus a non-JSON-LD script |
| `malformed.html` | WordPress | No head or body tags, unquoted attributes, misnested and unclosed elements, a canonical with no `href`, JSON-LD with a trailing comma, two `.entry-content` blocks, and a `meta` in the body |
| `volatile-a.html`, `volatile-b.html` | DEV | The same page twice, differing only in volatile tokens: the CSRF meta, hidden-input and `data-` values, nonces, `integrity` hashes, hashed asset file names, `?ver=` values, and a token in an inline script |
| `dev-render-a.html`, `dev-render-b.html` | DEV | `dev-article.html` with DEV's render timestamps (`head-cached-at`, `last-updated`, and `last-updated` repeated as the comments section's `data-updated-at`) and a `comment-textarea-script` meta; the two differ only in the timestamps (normalization version 4, Session 8) |
| `geo-wordpress.html` | WordPress | An SEO plugin's `@graph`: a `BlogPosting` whose `author` and `publisher` are given by `@id`, `article:published_time` and `article:modified_time`, an author meta tag, a `rel="author"` byline, and three `<time datetime>` elements in the body (`dt-published`, `updated`, and one with no role), all agreeing (Session 9) |
| `geo-dev.html` | DEV | DEV-style `Article` JSON-LD with an image list, a publisher, and a nested `DiscussionForumPosting`; a header `<time>` outside `#article-body` (Session 9) |
| `geo-generic.html` | No site type | A top-level JSON-LD array whose second item is a `BlogPosting` with a text author, no image, and no `dateModified` (Session 9) |
| `geo-no-structured-data.html` | WordPress | No JSON-LD, no date or author meta, and a `<time class="published">` in the footer, outside `.entry-content` (Session 9) |
| `geo-bad-dates.html` | WordPress | A `NewsArticle` with `datePublished` "20/10/2026", a thirteenth month, an empty headline, and a nameless author; `article:modified_time` "last Tuesday" (Session 9) |
| `geo-dates-disagree.html` | WordPress | A `TechArticle`; published dates that agree only once a +02:00 offset moves one to UTC, a body `<time class="published">` on another day, and modified dates a day apart (Session 9) |
| `geo-authors-disagree.html` | WordPress | Author meta "Example Author", `article:author` as a URL, JSON-LD authors "  example   AUTHOR " and "Second Writer", a `<link rel="author">` with no name, and a byline `rel="author external"` naming "Someone Else" (Session 9) |
| `app-shell.html` | No site type | A JavaScript app shell: an empty `#root`, a module script, an inline script, and a `<noscript>` message (Session 9) |
| `llms-shaped.txt`, `llms-unshaped.txt` | An `llms.txt` | One that opens with an H1, as the llms.txt proposal requires, and one whose first line is plain text (Session 9) |
