# Technical SEO, Schema.org & GEO Reference

## 1. Technical SEO Audit Checklist

### Crawlability & Indexation
- **`robots.txt`**: Must return `200 OK` (or valid `404` if intentionally open), reference the canonical `Sitemap:` URL, and avoid accidentally blocking CSS/JS or core product/blog paths.
- **XML Sitemap**: Valid XML, `< 50,000` URLs per file, only `200 OK` canonical indexable URLs (no `3xx`, `4xx`, `5xx`, or `noindex` URLs).
- **Canonicals**: Self-referencing `<link rel="canonical">` on indexable pages; consistent trailing slash and `https://` protocol; no canonical chains.
- **Meta Robots / X-Robots-Tag**: Confirm no stray `noindex` or `nofollow` on money pages.
- **HTTP & Redirects**: Single-hop `301` redirects only; zero redirect loops; `www` vs non-`www` and `http` -> `https` cleanly resolved.

### On-Page Technical Basics
- **Title Tag**: 50-60 characters (approx. 580px max), primary keyword near the front, unique per URL.
- **Meta Description**: 140-160 characters, action-oriented, includes primary entity/value proposition.
- **Heading Hierarchy**: Exactly one `<h1>` matching page intent; logical `<h2>` -> `<h3>` nesting without skipped levels.
- **Images**: Descriptive `alt` attributes on all content images; `width`/`height` set to prevent CLS; modern formats (`WebP`/`AVIF`) with `loading="lazy"` below the fold (never lazy-load the LCP hero image).
- **International (`hreflang`)**: Bidirectional return tags, valid ISO 639-1 / ISO 3166-1 codes, and `x-default` fallback when targeting multiple regions/languages.

### Core Web Vitals Targets
| Metric | Good | Needs Improvement | Poor | Primary Levers |
|---|---|---|---|---|
| **LCP** (Largest Contentful Paint) | `<= 2.5s` | `2.5s - 4.0s` | `> 4.0s` | Preload hero image, inline critical CSS, reduce TTFB |
| **INP** (Interaction to Next Paint) | `<= 200ms` | `200ms - 500ms` | `> 500ms` | Break up long JS tasks, defer non-critical third-party scripts |
| **CLS** (Cumulative Layout Shift) | `<= 0.1` | `0.1 - 0.25` | `> 0.25` | Explicit media dimensions, reserve ad/embed slots, `font-display: swap` |

---

## 2. GEO (Generative Engine Optimization) & Agent Readiness

AI search engines (Google AI Overviews, ChatGPT Search, Perplexity, Gemini, Claude) retrieve, chunk, and cite pages based on **access**, **clarity**, and **verifiability**.

### AI Crawler Access (`robots.txt`)
Check whether the site intentionally allows or blocks:
- `OAI-SearchBot` / `ChatGPT-User` (OpenAI Search & live browsing)
- `GPTBot` (OpenAI training/crawling)
- `PerplexityBot` / `Perplexity-User` (Perplexity indexing & user fetch)
- `ClaudeBot` / `Claude-Web` (Anthropic)
- `Google-Extended` (Gemini grounding/training control; separate from `Googlebot`)
- `Applebot-Extended` (Apple Intelligence)

### `/llms.txt` Best Practices
- Served at `https://example.com/llms.txt` as clean UTF-8 Markdown (`200 OK`).
- Starts with `# Site Name` and a 1-2 sentence blockquote `> summary` of what the site/product does.
- Lists high-value canonical documentation, pricing, product, and guide URLs grouped by `## Section` with brief 1-line descriptions.

### Content Extractability for Citations
- **Answer-First Structure**: Put a self-contained 40-60 word answer immediately under key `<h2>` questions.
- **Atomic Fact Blocks**: Use clean HTML `<table>`, `<ul>`/`<ol>`, and explicit units/dates/numbers so LLMs can quote without ambiguity.
- **Verifiable Attribution**: Include author credentials, publish/update dates (`datePublished`, `dateModified`), and primary-source links.

---

## 3. Schema.org JSON-LD Quick Reference

Always prefer **JSON-LD** in `<head>` or `<body>` with `@context: "https://schema.org"`.

- **Homepage / Brand**: `Organization` (or `LocalBusiness`) + `WebSite` (with `SearchAction` if site search exists).
- **Articles / Guides**: `Article` or `BlogPosting` (`headline`, `datePublished`, `dateModified`, `author` -> `Person` with `url`/`sameAs`, `publisher` -> `Organization`).
- **Products / SaaS**: `Product` or `SoftwareApplication` (`name`, `description`, `offers` with `price`/`priceCurrency`/`availability`, `aggregateRating` only if real on-page reviews exist).
- **FAQs**: `FAQPage` (`mainEntity` array of `Question` + `acceptedAnswer` matching visible on-page Q&A).
- **Navigation**: `BreadcrumbList` on all interior pages.

> **Rule:** Never mark up content in JSON-LD that is not visible to users on the page, and never fabricate review ratings.
