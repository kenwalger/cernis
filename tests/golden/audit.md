# Cernis audit

Run: 20261030T120000Z-0a1b2c · Cernis <CERNIS_VERSION>
Started: 2026-10-30T12:00:00+00:00 · Finished: 2026-10-30T12:00:01+00:00
Checks: peri.canonical.present 2 · peri.canonical.single 3 · peri.canonical.absolute 3 · peri.meta.description 2 · peri.og.core 5 · peri.og.url_matches_canonical 4 · peri.lang 4 · peri.jsonld.parses 4 · peri.title 3 · peri.robots.directives 3 · peri.jsonld.article 2 · peri.dates 3 · peri.author 2 · peri.content.served 3 · epi.canonical.resolves 3 · epi.og.image.resolves 4 · epi.robots.access 2+c1+m2 · epi.sitemap.listed 3 · epi.links.resolve 4 · epi.llms_txt 2

Subjects:

- https://dev.to/example-author/a-synthetic-post-1a2b: read whole (receipt r-002); extractor dev.article 2+n4, host
- https://blog.example.com/two-canonicals/: read whole (receipt r-004); extractor wordpress.entry 2+n4, declared
- https://blog.example.com/gone/: not read (FETCH_FAILED)

Sites:

- https://dev.to: Site type: dev (host).
- https://blog.example.com: Site type: wordpress (declared).

## Summary

AUTHOR defects per article:

- https://dev.to/example-author/a-synthetic-post-1a2b: 2
- https://blog.example.com/two-canonicals/: 2
- https://blog.example.com/gone/: 0

Articles with at least one AUTHOR defect: 2 of 3.

## Site (2)

- PLATFORM · epi.llms_txt · https://dev.to/llms.txt
  https://dev.to/llms.txt answered 404: there is no llms.txt there. llms.txt is a proposal (llmstxt.org), not a standard.
  Evidence: `HTTP status`: `404` (receipt r-015)

- AUTHOR · epi.llms_txt · https://blog.example.com/llms.txt
  https://blog.example.com/llms.txt answered 404: there is no llms.txt there. llms.txt is a proposal (llmstxt.org), not a standard.
  Evidence: `HTTP status`: `404` (receipt r-016)

## What you can act on (10)

### https://dev.to/example-author/a-synthetic-post-1a2b

- DEFECT · AUTHOR · epi.links.resolve · https://www.example.org/paper
  The link https://www.example.org/paper answers 404, so it leads to no page.
  Evidence: `HTTP status`: `404` (receipt r-010)

- DEFECT · AUTHOR · epi.links.resolve · https://dev.to/example-author/another-post-3c4d
  The link https://dev.to/example-author/another-post-3c4d answers 404, so it leads to no page.
  Evidence: `HTTP status`: `404` (receipt r-011)

- epi.links.resolve
  Update or remove the article's link to https://www.example.org/paper.
  Based on: epi.links.resolve (The link https://www.example.org/paper answers 404, so it leads to no page.)

- epi.links.resolve
  Update or remove the article's link to https://dev.to/example-author/another-post-3c4d.
  Based on: epi.links.resolve (The link https://dev.to/example-author/another-post-3c4d answers 404, so it leads to no page.)

### https://blog.example.com/two-canonicals/

- DEFECT · AUTHOR · peri.canonical.single
  The page declares 2 canonical links that name different URLs.
  Evidence: `head > link[rel="canonical"] href`: `https://blog.example.com/two-canonicals/` (receipt r-004)
  Evidence: `head > link[rel="canonical"] href`: `https://dev.to/example-author/two-canonicals-5e6f` (receipt r-004)

- peri.canonical.single
  Remove the extra canonical links so that the page declares one canonical URL, the page's preferred URL.
  Based on: peri.canonical.single (The page declares 2 canonical links that name different URLs.)

- peri.jsonld.article
  Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image.
  Based on: peri.jsonld.article (The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.)

- peri.author
  Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item.
  Based on: peri.author (The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.)

- DEFECT · AUTHOR · epi.canonical.resolves · https://dev.to/example-author/two-canonicals-5e6f
  The canonical URL https://dev.to/example-author/two-canonicals-5e6f answers 404, so it names no page.
  Evidence: `HTTP status`: `404` (receipt r-012)

- epi.canonical.resolves
  Change the canonical URL https://dev.to/example-author/two-canonicals-5e6f to the URL of a page that exists.
  Based on: epi.canonical.resolves (The canonical URL https://dev.to/example-author/two-canonicals-5e6f answers 404, so it names no page.)

## Observed (94)

### https://dev.to/example-author/a-synthetic-post-1a2b

- AUTHOR · peri.canonical.present
  The page declares a canonical link.
  Evidence: `head > link[rel="canonical"] href`: `https://blog.example.com/2026/10/a-synthetic-post/` (receipt r-002)

- AUTHOR · peri.canonical.single
  The page declares one canonical URL: https://blog.example.com/2026/10/a-synthetic-post/.
  Evidence: `head > link[rel="canonical"] href`: `https://blog.example.com/2026/10/a-synthetic-post/` (receipt r-002)

- AUTHOR · peri.canonical.absolute
  The canonical URL is absolute.
  Evidence: `head > link[rel="canonical"] href`: `https://blog.example.com/2026/10/a-synthetic-post/` (receipt r-002)

- AUTHOR · peri.meta.description
  The page has a meta description of 68 characters.
  Evidence: `head > meta[name="description"] content`: `A hand-written page that imitates a DEV article, for Cernis's tests.` (receipt r-002)

- AUTHOR · peri.og.core · og:title
  og:title is present.
  Evidence: `head > meta[property="og:title"] content`: `A Synthetic Post About Fixtures` (receipt r-002)

- PLATFORM · peri.og.core · og:type
  og:type is present.
  Evidence: `head > meta[property="og:type"] content`: `article` (receipt r-002)

- AUTHOR · peri.og.core · og:description
  og:description is present.
  Evidence: `head > meta[property="og:description"] content`: `A hand-written page that imitates a DEV article.` (receipt r-002)

- UNKNOWN · peri.og.core · og:image
  og:image is present.
  Evidence: `head > meta[property="og:image"] content`: `https://media.dev.example/cover/synthetic-cover.png` (receipt r-002)

- PLATFORM · peri.og.core · og:url
  og:url is present.
  Evidence: `head > meta[property="og:url"] content`: `https://dev.to/example-author/a-synthetic-post-1a2b` (receipt r-002)

- DEFECT · PLATFORM · peri.og.url_matches_canonical
  og:url (https://dev.to/example-author/a-synthetic-post-1a2b) and the canonical URL (https://blog.example.com/2026/10/a-synthetic-post/) are different; the Open Graph protocol (ogp.me) defines og:url as the object's canonical URL.
  Evidence: `head > meta[property="og:url"] content`: `https://dev.to/example-author/a-synthetic-post-1a2b` (receipt r-002)
  Evidence: `head > link[rel="canonical"] href`: `https://blog.example.com/2026/10/a-synthetic-post/` (receipt r-002)

- PLATFORM · peri.lang
  The page declares its language as 'en'.
  Evidence: `html lang`: `en` (receipt r-002)

- UNKNOWN · peri.jsonld.parses · block 1
  JSON-LD block 1 parses; its @type is Article.
  Evidence: `script[type="application/ld+json"] #1`: `{ "@context": "http://schema.org", "@type": "Article", "headline": "A Synthetic Post About Fixtures", "author": {"@type": "Person", "name": "Example Author"}, "`... (200 characters) (receipt r-002)

- UNKNOWN · peri.title
  The page's title is 47 characters long.
  Evidence: `head > title`: `A Synthetic Post About Fixtures - DEV Community` (receipt r-002)

- PLATFORM · peri.robots.directives
  The page declares no robots directives: no robots meta tag and no X-Robots-Tag header.
  Evidence: `the whole document`: searched for a \<meta\> named one of: amazonbot, applebot-extended, bingbot, ccbot, chatgpt-user, claude-searchbot, claude-user, claudebot, google-extended, googlebot, googlebot-news, gptbot, meta-externalagent, oai-searchbot, perplexity-user, perplexitybot, robots, found none (receipt r-002)
  Evidence: `response headers`: searched for an X-Robots-Tag header, found none (receipt r-002)

- UNKNOWN · peri.jsonld.article · headline
  headline is present in the Article item in JSON-LD block 1: "A Synthetic Post About Fixtures".
  Evidence: `script[type="application/ld+json"] #1 headline`: `A Synthetic Post About Fixtures` (receipt r-002)

- UNKNOWN · peri.jsonld.article · author
  author is present in the Article item in JSON-LD block 1, naming Example Author.
  Evidence: `script[type="application/ld+json"] #1 author`: `{"@type":"Person","name":"Example Author"}` (receipt r-002)

- UNKNOWN · peri.jsonld.article · datePublished
  datePublished is present in the Article item in JSON-LD block 1: 2026-10-20T12:00:00Z.
  Evidence: `script[type="application/ld+json"] #1 datePublished`: `2026-10-20T12:00:00Z` (receipt r-002)

- UNKNOWN · peri.jsonld.article · dateModified
  dateModified is absent from the Article item in JSON-LD block 1.
  Evidence: `script[type="application/ld+json"] #1 dateModified`: searched for the "dateModified" property, found none (receipt r-002)

- UNKNOWN · peri.jsonld.article · image
  image is absent from the Article item in JSON-LD block 1.
  Evidence: `script[type="application/ld+json"] #1 image`: searched for the "image" property, found none (receipt r-002)

- UNKNOWN · peri.jsonld.article · publisher
  publisher is absent from the Article item in JSON-LD block 1.
  Evidence: `script[type="application/ld+json"] #1 publisher`: searched for the "publisher" property, found none (receipt r-002)

- UNKNOWN · peri.dates · json-ld datePublished
  JSON-LD datePublished is 2026-10-20T12:00:00Z (2026-10-20 in UTC).
  Evidence: `script[type="application/ld+json"] #1 datePublished`: `2026-10-20T12:00:00Z` (receipt r-002)

- UNKNOWN · peri.dates · agreement
  One source states a published date: JSON-LD datePublished (2026-10-20); there is nothing to compare it with. No source states a modified date that can be compared. Dates are compared as days in UTC; a value with no time zone is taken as written.
  Evidence: `script[type="application/ld+json"] #1 datePublished`: `2026-10-20T12:00:00Z` (receipt r-002)
  Evidence: `the whole document`: searched for dateModified in an article-type JSON-LD item, found none (receipt r-002)
  Evidence: `the whole document`: searched for a \<meta property="article:published_time"\>, found none (receipt r-002)
  Evidence: `the whole document`: searched for a \<meta property="article:modified_time"\>, found none (receipt r-002)
  Evidence: `article body`: searched for a \<time\> element with a datetime, found none (receipt r-002)

- UNKNOWN · peri.author · json-ld author
  JSON-LD author names Example Author.
  Evidence: `script[type="application/ld+json"] #1 author`: `{"@type":"Person","name":"Example Author"}` (receipt r-002)

- UNKNOWN · peri.author · agreement
  One source names the author: JSON-LD author, Example Author; there is nothing to compare it with. Names are compared after Unicode NFC, whitespace, and case-folding; visible bylines are not read.
  Evidence: `script[type="application/ld+json"] #1 author`: `{"@type":"Person","name":"Example Author"}` (receipt r-002)
  Evidence: `the whole document`: searched for \<meta name="author"\>, found none (receipt r-002)
  Evidence: `the whole document`: searched for \<meta property="article:author"\>, found none (receipt r-002)
  Evidence: `the whole document`: searched for an \<a\> or \<link\> with rel="author", found none (receipt r-002)

- PLATFORM · peri.content.served
  The article body found by the dev.article extractor has 44 words in the HTML as served, before any script runs.
  Evidence: `article body (dev.article)`: `44 words` (receipt r-002)

- AUTHOR · epi.canonical.resolves · https://blog.example.com/2026/10/a-synthetic-post/
  The canonical URL https://blog.example.com/2026/10/a-synthetic-post/ answers 200.
  Evidence: `HTTP status`: `200` (receipt r-006)

- UNKNOWN · epi.og.image.resolves · https://media.dev.example/cover/synthetic-cover.png
  og:image https://media.dev.example/cover/synthetic-cover.png answers 200 with an image (image/png).
  Evidence: `HTTP status`: `200` (receipt r-008)
  Evidence: `Content-Type`: `image/png` (receipt r-008)

- PLATFORM · epi.robots.access · \*
  robots.txt answered 404, so under RFC 9309 it allows general crawlers (\*) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · GPTBot
  robots.txt answered 404, so under RFC 9309 it allows GPTBot (OpenAI) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · ChatGPT-User
  robots.txt answered 404, so under RFC 9309 it allows ChatGPT-User (OpenAI) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · OAI-SearchBot
  robots.txt answered 404, so under RFC 9309 it allows OAI-SearchBot (OpenAI) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · ClaudeBot
  robots.txt answered 404, so under RFC 9309 it allows ClaudeBot (Anthropic) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · Claude-User
  robots.txt answered 404, so under RFC 9309 it allows Claude-User (Anthropic) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · Claude-SearchBot
  robots.txt answered 404, so under RFC 9309 it allows Claude-SearchBot (Anthropic) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · Google-Extended
  robots.txt answered 404, so under RFC 9309 it allows Google-Extended (Google) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · PerplexityBot
  robots.txt answered 404, so under RFC 9309 it allows PerplexityBot (Perplexity) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · Perplexity-User
  robots.txt answered 404, so under RFC 9309 it allows Perplexity-User (Perplexity) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · CCBot
  robots.txt answered 404, so under RFC 9309 it allows CCBot (Common Crawl) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · Applebot-Extended
  robots.txt answered 404, so under RFC 9309 it allows Applebot-Extended (Apple) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · Amazonbot
  robots.txt answered 404, so under RFC 9309 it allows Amazonbot (Amazon) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- PLATFORM · epi.robots.access · Meta-ExternalAgent
  robots.txt answered 404, so under RFC 9309 it allows Meta-ExternalAgent (Meta) to fetch this page.
  Evidence: `https://dev.to/robots.txt`: `404` (receipt r-001)

- DEFECT · AUTHOR · epi.links.resolve · https://www.example.org/paper
  The link https://www.example.org/paper answers 404, so it leads to no page.
  Evidence: `HTTP status`: `404` (receipt r-010)

- DEFECT · AUTHOR · epi.links.resolve · https://dev.to/example-author/another-post-3c4d
  The link https://dev.to/example-author/another-post-3c4d answers 404, so it leads to no page.
  Evidence: `HTTP status`: `404` (receipt r-011)

- AUTHOR · epi.links.resolve · skipped links
  1 of the article body's 3 links is not checked, by design: 1 fragment-only.
  Evidence: `article body links`: `1 fragment-only` (receipt r-002)

### https://blog.example.com/two-canonicals/

- AUTHOR · peri.canonical.present
  The page declares 2 canonical links.
  Evidence: `head > link[rel="canonical"] href`: `https://blog.example.com/two-canonicals/` (receipt r-004)
  Evidence: `head > link[rel="canonical"] href`: `https://dev.to/example-author/two-canonicals-5e6f` (receipt r-004)

- DEFECT · AUTHOR · peri.canonical.single
  The page declares 2 canonical links that name different URLs.
  Evidence: `head > link[rel="canonical"] href`: `https://blog.example.com/two-canonicals/` (receipt r-004)
  Evidence: `head > link[rel="canonical"] href`: `https://dev.to/example-author/two-canonicals-5e6f` (receipt r-004)

- AUTHOR · peri.canonical.absolute
  All 2 canonical URLs are absolute.
  Evidence: `head > link[rel="canonical"] href`: `https://blog.example.com/two-canonicals/` (receipt r-004)
  Evidence: `head > link[rel="canonical"] href`: `https://dev.to/example-author/two-canonicals-5e6f` (receipt r-004)

- AUTHOR · peri.meta.description
  The page has a meta description of 34 characters.
  Evidence: `head > meta[name="description"] content`: `Two canonical links that disagree.` (receipt r-004)

- AUTHOR · peri.og.core · og:title
  og:title is absent.
  Evidence: `the whole document`: searched for a \<meta property="og:title"\>, found none (receipt r-004)

- AUTHOR · peri.og.core · og:type
  og:type is absent.
  Evidence: `the whole document`: searched for a \<meta property="og:type"\>, found none (receipt r-004)

- AUTHOR · peri.og.core · og:description
  og:description is absent.
  Evidence: `the whole document`: searched for a \<meta property="og:description"\>, found none (receipt r-004)

- AUTHOR · peri.og.core · og:image
  og:image is absent.
  Evidence: `the whole document`: searched for a \<meta property="og:image"\>, found none (receipt r-004)

- AUTHOR · peri.og.core · og:url
  og:url is absent.
  Evidence: `the whole document`: searched for a \<meta property="og:url"\>, found none (receipt r-004)

- AUTHOR · peri.og.url_matches_canonical
  There is no og:url to compare with the canonical URL.
  Evidence: `the whole document`: searched for a \<meta property="og:url"\>, found none (receipt r-004)

- AUTHOR · peri.lang
  The page declares its language as 'en'.
  Evidence: `html lang`: `en` (receipt r-004)

- AUTHOR · peri.jsonld.parses
  The page has no JSON-LD blocks.
  Evidence: `the whole document`: searched for \<script type="application/ld+json"\>, found none (receipt r-004)

- AUTHOR · peri.title
  The page's title is 26 characters long.
  Evidence: `head > title`: `A Post With Two Canonicals` (receipt r-004)

- AUTHOR · peri.robots.directives
  The page declares no robots directives: no robots meta tag and no X-Robots-Tag header.
  Evidence: `the whole document`: searched for a \<meta\> named one of: amazonbot, applebot-extended, bingbot, ccbot, chatgpt-user, claude-searchbot, claude-user, claudebot, google-extended, googlebot, googlebot-news, gptbot, meta-externalagent, oai-searchbot, perplexity-user, perplexitybot, robots, found none (receipt r-004)
  Evidence: `response headers`: searched for an X-Robots-Tag header, found none (receipt r-004)

- AUTHOR · peri.jsonld.article
  The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.
  Evidence: `the whole document`: searched for a JSON-LD item whose @type is Article, BlogPosting, NewsArticle, or TechArticle (top level, in a top-level array, or in an @graph), found none (receipt r-004)

- AUTHOR · peri.dates · agreement
  The page states no published or modified date in any source Cernis reads: JSON-LD datePublished and dateModified, article:published_time, article:modified_time, and time elements in the article body.
  Evidence: `the whole document`: searched for datePublished in an article-type JSON-LD item, found none (receipt r-004)
  Evidence: `the whole document`: searched for dateModified in an article-type JSON-LD item, found none (receipt r-004)
  Evidence: `the whole document`: searched for a \<meta property="article:published_time"\>, found none (receipt r-004)
  Evidence: `the whole document`: searched for a \<meta property="article:modified_time"\>, found none (receipt r-004)
  Evidence: `article body`: searched for a \<time\> element with a datetime, found none (receipt r-004)

- AUTHOR · peri.author · agreement
  The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.
  Evidence: `the whole document`: searched for \<meta name="author"\>, found none (receipt r-004)
  Evidence: `the whole document`: searched for \<meta property="article:author"\>, found none (receipt r-004)
  Evidence: `the whole document`: searched for author in an article-type JSON-LD item, found none (receipt r-004)
  Evidence: `the whole document`: searched for an \<a\> or \<link\> with rel="author", found none (receipt r-004)

- AUTHOR · peri.content.served
  The article body found by the wordpress.entry extractor has 7 words in the HTML as served, before any script runs.
  Evidence: `article body (wordpress.entry)`: `7 words` (receipt r-004)

- AUTHOR · epi.canonical.resolves · https://blog.example.com/two-canonicals/
  The canonical URL https://blog.example.com/two-canonicals/ answers 200.
  Evidence: `HTTP status`: `200` (receipt r-004)

- DEFECT · AUTHOR · epi.canonical.resolves · https://dev.to/example-author/two-canonicals-5e6f
  The canonical URL https://dev.to/example-author/two-canonicals-5e6f answers 404, so it names no page.
  Evidence: `HTTP status`: `404` (receipt r-012)

- AUTHOR · epi.robots.access · \*
  robots.txt answered 404, so under RFC 9309 it allows general crawlers (\*) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · GPTBot
  robots.txt answered 404, so under RFC 9309 it allows GPTBot (OpenAI) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · ChatGPT-User
  robots.txt answered 404, so under RFC 9309 it allows ChatGPT-User (OpenAI) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · OAI-SearchBot
  robots.txt answered 404, so under RFC 9309 it allows OAI-SearchBot (OpenAI) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · ClaudeBot
  robots.txt answered 404, so under RFC 9309 it allows ClaudeBot (Anthropic) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Claude-User
  robots.txt answered 404, so under RFC 9309 it allows Claude-User (Anthropic) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Claude-SearchBot
  robots.txt answered 404, so under RFC 9309 it allows Claude-SearchBot (Anthropic) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Google-Extended
  robots.txt answered 404, so under RFC 9309 it allows Google-Extended (Google) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · PerplexityBot
  robots.txt answered 404, so under RFC 9309 it allows PerplexityBot (Perplexity) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Perplexity-User
  robots.txt answered 404, so under RFC 9309 it allows Perplexity-User (Perplexity) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · CCBot
  robots.txt answered 404, so under RFC 9309 it allows CCBot (Common Crawl) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Applebot-Extended
  robots.txt answered 404, so under RFC 9309 it allows Applebot-Extended (Apple) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Amazonbot
  robots.txt answered 404, so under RFC 9309 it allows Amazonbot (Amazon) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Meta-ExternalAgent
  robots.txt answered 404, so under RFC 9309 it allows Meta-ExternalAgent (Meta) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.sitemap.listed
  No sitemap was found: Cernis looked in robots.txt and at https://blog.example.com/sitemap.xml (answered 404); https://blog.example.com/wp-sitemap.xml (answered 404).
  Evidence: `robots.txt`: searched for a Sitemap: line, found none (receipt r-003)
  Evidence: `https://blog.example.com/sitemap.xml`: `answered 404` (receipt r-013)
  Evidence: `https://blog.example.com/wp-sitemap.xml`: `answered 404` (receipt r-014)

- AUTHOR · epi.links.resolve
  The article body has no links.
  Evidence: `article body`: searched for an \<a href\> element, found none (receipt r-004)

### https://blog.example.com/gone/

- AUTHOR · epi.robots.access · \*
  robots.txt answered 404, so under RFC 9309 it allows general crawlers (\*) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · GPTBot
  robots.txt answered 404, so under RFC 9309 it allows GPTBot (OpenAI) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · ChatGPT-User
  robots.txt answered 404, so under RFC 9309 it allows ChatGPT-User (OpenAI) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · OAI-SearchBot
  robots.txt answered 404, so under RFC 9309 it allows OAI-SearchBot (OpenAI) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · ClaudeBot
  robots.txt answered 404, so under RFC 9309 it allows ClaudeBot (Anthropic) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Claude-User
  robots.txt answered 404, so under RFC 9309 it allows Claude-User (Anthropic) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Claude-SearchBot
  robots.txt answered 404, so under RFC 9309 it allows Claude-SearchBot (Anthropic) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Google-Extended
  robots.txt answered 404, so under RFC 9309 it allows Google-Extended (Google) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · PerplexityBot
  robots.txt answered 404, so under RFC 9309 it allows PerplexityBot (Perplexity) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Perplexity-User
  robots.txt answered 404, so under RFC 9309 it allows Perplexity-User (Perplexity) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · CCBot
  robots.txt answered 404, so under RFC 9309 it allows CCBot (Common Crawl) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Applebot-Extended
  robots.txt answered 404, so under RFC 9309 it allows Applebot-Extended (Apple) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Amazonbot
  robots.txt answered 404, so under RFC 9309 it allows Amazonbot (Amazon) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

- AUTHOR · epi.robots.access · Meta-ExternalAgent
  robots.txt answered 404, so under RFC 9309 it allows Meta-ExternalAgent (Meta) to fetch this page.
  Evidence: `https://blog.example.com/robots.txt`: `404` (receipt r-003)

## Recommendations (8)

### https://dev.to/example-author/a-synthetic-post-1a2b

- If a key in the post's DEV front matter sets dateModified in its Article structured data (JSON-LD block 1), set it, giving the date and time the article was last modified, with a time zone; if DEV writes dateModified, only DEV can change it.
  Why: Google Search Central's Article structured data documentation recommends dateModified in article structured data, and the page's Article item has no dateModified. On DEV, the structured data mixes what the post's front matter sets with what DEV writes.
  Based on: peri.jsonld.article (dateModified is absent from the Article item in JSON-LD block 1.)

- If a key in the post's DEV front matter sets image in its Article structured data (JSON-LD block 1), set it, giving the URL of an image representative of the article; if DEV writes image, only DEV can change it.
  Why: Google Search Central's Article structured data documentation recommends image in article structured data, and the page's Article item has no image. On DEV, the structured data mixes what the post's front matter sets with what DEV writes.
  Based on: peri.jsonld.article (image is absent from the Article item in JSON-LD block 1.)

- Update or remove the article's link to https://www.example.org/paper.
  Why: The link names https://www.example.org/paper, which answers 404: HTTP defines 404 as no current representation of the resource and 410 as gone (RFC 9110).
  Based on: epi.links.resolve (The link https://www.example.org/paper answers 404, so it leads to no page.)

- Update or remove the article's link to https://dev.to/example-author/another-post-3c4d.
  Why: The link names https://dev.to/example-author/another-post-3c4d, which answers 404: HTTP defines 404 as no current representation of the resource and 410 as gone (RFC 9110).
  Based on: epi.links.resolve (The link https://dev.to/example-author/another-post-3c4d answers 404, so it leads to no page.)

### https://blog.example.com/two-canonicals/

- Remove the extra canonical links so that the page declares one canonical URL, the page's preferred URL.
  Why: The page declares 2 canonical links that name different URLs (https://blog.example.com/two-canonicals/, https://dev.to/example-author/two-canonicals-5e6f). RFC 6596 defines the canonical link relation as naming one preferred URL for a page; links that disagree leave that URL undeclared.
  Based on: peri.canonical.single (The page declares 2 canonical links that name different URLs.)

- Add Article or BlogPosting structured data to the page as a JSON-LD block, with headline, author (with a name), datePublished, dateModified, and image.
  Why: Google Search Central's Article structured data documentation recommends Article, NewsArticle, or BlogPosting structured data for an article, with no required properties, and recommends author, dateModified, datePublished, headline, and image; the page's JSON-LD has no Article, BlogPosting, NewsArticle, or TechArticle item.
  Based on: peri.jsonld.article (The page has no JSON-LD, so it has no Article, BlogPosting, NewsArticle, or TechArticle item.)

- Add the article's author to its structured data, as author with a name (a Person or Organization) on its Article or BlogPosting item.
  Why: Google Search Central's Article structured data documentation recommends author, with author.name, and the page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, or rel=author links.
  Based on: peri.author (The page names no author in any source Cernis reads: the author meta tag, article:author, JSON-LD author, and rel=author links. Visible bylines are not read.)

- Change the canonical URL https://dev.to/example-author/two-canonicals-5e6f to the URL of a page that exists.
  Why: A canonical URL names the preferred URL for the page (RFC 6596), and https://dev.to/example-author/two-canonicals-5e6f answers 404, so it names no page.
  Based on: epi.canonical.resolves (The canonical URL https://dev.to/example-author/two-canonicals-5e6f answers 404, so it names no page.)

## Not determinable (non liquet) (20)

### https://blog.example.com/gone/

- The page could not be read: the request timed out.
  Reason: FETCH_FAILED. Not determinable: whether the page declares a canonical link; how many canonical URLs the page declares, and whether they agree; whether the page's canonical URL is absolute; whether the page has a meta description, and how long it is; whether the page declares og:title; whether the page declares og:type; whether the page declares og:description; whether the page declares og:image; whether the page declares og:url; whether og:url agrees with the canonical URL; whether the page declares its language; whether the page's JSON-LD blocks parse; what the page's title is, and how long it is; which robots directives the page declares; what the page's article structured data says; which published and modified dates the page states, and whether they agree; which author names the page states, and whether they agree; how many words of the article are in the HTML as served; whether the site's sitemap lists the page; whether the article body's links resolve.
  Evidence: `error_kind`: `TIMEOUT` (receipt r-005)
