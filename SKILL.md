---
name: agentic-seo-skill
description: >-
  Unified Technical SEO, AI Search (GEO), Schema.org, SERP Competitor Audit,
  Content Strategy, Anti-AI-Slop Writing, and Link Acquisition skill. Use when
  auditing a website or URL, checking robots.txt/sitemap/llms.txt, generating or
  validating JSON-LD schema, researching keywords or topic clusters, writing or
  refreshing SEO content, analyzing semantic gaps, or planning link building.
---

# Agentic SEO & GEO Skill

An end-to-end search visibility system combining **technical site engineering**, **AI/Generative Engine Optimization (GEO)**, **live SERP competitor analysis**, and **high-gain content production**.

## Operating Principles

1. **Evidence Over Guessing**: Always fetch the live URL, inspect real HTML/headers, or run a live web search before scoring or recommending fixes. Never invent word counts, rankings, or schema errors.
2. **Progressive Reference Loading**: Read only the reference file needed for the active task:
   - Technical, CWV, Schema, or GEO/AI-readiness -> [technical-and-geo.md](./references/technical-and-geo.md)
   - Content briefs, audits, E-E-A-T, semantic gaps, snippets, or writing -> [content-and-serp.md](./references/content-and-serp.md)
   - Link acquisition & authority building -> [link-strategy.md](./references/link-strategy.md)
3. **Deterministic Local Checks**: Use the bundled Python scripts in `scripts/` (zero external dependencies required) for fast, repeatable HTML, schema, `robots.txt`, `sitemap.xml`, and `llms.txt` inspection.

---

## Workflows by Task

### 1. Technical & Full-Site SEO Audit
**When:** User asks for a site audit, technical SEO check, crawl/index review, or page speed check.
1. Run `python3 .agents/skills/agentic-seo-skill/scripts/audit_site_files.py <base_url>` to inspect `robots.txt`, `sitemap.xml`, and `llms.txt`.
2. Run `python3 .agents/skills/agentic-seo-skill/scripts/crawl_site.py <start_url> 30` for a multi-page internal crawl (broken links, duplicate titles/descriptions, missing H1s, thin pages).
3. Run `python3 .agents/skills/agentic-seo-skill/scripts/pagespeed_check.py <url> mobile` (and `desktop`) for Lighthouse scores, Core Web Vitals, and CrUX field data.
4. Run `python3 .agents/skills/agentic-seo-skill/scripts/audit_page.py <url>` on key landing pages.
5. Check the technical checklist in [technical-and-geo.md](./references/technical-and-geo.md) (canonicals, redirect chains, indexability, Core Web Vitals, mobile viewport, security headers, thin/duplicate pages).
6. Output a prioritized action plan sorted by **Impact (Critical / High / Medium / Low)** with exact fixes and verification steps.

### 1b. E-Commerce (Shopify) & Authenticated Live Data
**When:** Auditing a Shopify storefront or pulling live Search Console, GA4, DataForSEO, or Moz data.
- **Shopify Storefront**: Run `python3 .agents/skills/agentic-seo-skill/scripts/shopify_audit.py <store_url>` (no API key needed) to check product/collection descriptions, images, and Shopify `robots.txt` filter rules.
- **Google Search Console**: Run `gsc_query.py analytics <site_url> [days]` or `gsc_query.py inspect <site_url> <page_url>` (requires `GSC_ACCESS_TOKEN` or `GOOGLE_APPLICATION_CREDENTIALS`).
- **Google Analytics 4**: Run `ga4_report.py <property_id> [days]` for organic landing-page sessions and conversions (requires `GA4_ACCESS_TOKEN` or `GOOGLE_APPLICATION_CREDENTIALS`).
- **DataForSEO / Moz**: Run `seo_apis.py dataforseo-serp <keyword>` or `seo_apis.py moz-metrics <url>` when `DATAFORSEO_LOGIN`/`DATAFORSEO_PASSWORD` or `MOZ_API_TOKEN` are configured.
- **IndexNow Instant Indexing**: Run `indexnow_submit.py verify <host>` to check the key file, and `indexnow_submit.py submit <host> <url1> ...` or `submit-sitemap <host> <sitemap_url>` (requires `INDEXNOW_KEY`).

### 2. GEO & AI Agent Readiness Audit
**When:** User asks about AI Overviews, ChatGPT/Perplexity/Gemini citations, `llms.txt`, or agent readiness.
1. Inspect AI bot rules in `robots.txt` (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`, `Applebot-Extended`).
2. Verify `/llms.txt` presence and structure (clear summary, canonical markdown/doc links, no noise).
3. Evaluate page extractability: clean semantic HTML, explicit entity definitions, concise direct-answer blocks (40-60 words), verifiable stats/citations, and Schema.org entities (`Organization`, `Person`, `Product`, `FAQPage`, `Article`).

### 3. Schema.org & Rich Results
**When:** User asks to audit, fix, or generate structured data.
1. Run `audit_page.py <url>` to extract existing JSON-LD blocks and flag syntax or missing-field issues.
2. Match the page type to the recommended Schema.org types in [technical-and-geo.md](./references/technical-and-geo.md).
3. Output valid, copy-paste-ready `<script type="application/ld+json">` blocks using `@id` linking where appropriate.

### 4. On-Page & SERP Competitor Audit
**When:** User provides a URL (or URL + keyword) for a page-level SEO or E-E-A-T audit.
1. Run `audit_page.py <url>` to get exact title/meta lengths, heading tree, word count, image alt coverage, links, and schema.
2. Identify the primary keyword (or use the one provided) and search the live SERP for the top 3-5 ranking competitors.
3. Score across 7 dimensions (1-10): **Search Intent Match, On-Page Basics, Content Depth & Semantic Entities, E-E-A-T Signals, Technical & UX, Structured Data, and GEO/Snippet Readiness**.
4. Provide char-counted title/meta rewrites, missing entities/subtopics, and concrete E-E-A-T upgrades.

### 5. Keyword Research, Topic Clusters & Content Briefs
**When:** User wants a content plan, keyword roadmap, or writer-ready brief.
1. Search the target keyword/topic and classify **Search Intent** (Informational, Commercial, Transactional, Navigational) and SERP format (guides, listicles, comparisons, tools).
2. For clusters: design a **Hub (Pillar) + Spoke** architecture with explicit internal linking anchors and publishing priority.
3. For briefs: deliver H1/H2/H3 outline, target word-count range, required entities/EAV triples, featured snippet target block, schema type, and differentiation angle.

### 6. Content Writing & Page Refresh (Anti-AI-Slop)
**When:** User asks to write a new SEO article or rewrite/improve an underperforming page.
1. Read [content-and-serp.md](./references/content-and-serp.md) and strictly enforce the **Anti-AI-Slop Ruleset** (zero boilerplate intros, zero banned buzzwords, high sentence-length variation, concrete examples/numbers).
2. If first-party expertise is missing, ask 2-3 sharp questions to extract unique experience before drafting.
3. Embed E-E-A-T signals, direct-answer snippet blocks, scannable tables/lists, and internal link placeholders.

### 7. Link Acquisition, Backlink Search & Authority Strategy
**When:** User asks for a backlink plan, backlink lookup/verification, off-page SEO, or outreach strategy.
1. Run `python3 .agents/skills/agentic-seo-skill/scripts/backlink_search.py mentions <domain>` for free public mentions, `verify <target_domain> <ref_url...>` to check live link/anchor/`rel` status, or `api <target_url>` if DataForSEO/Moz keys are set.
2. Classify the site's current authority phase (**Foundation / Growth / Authority**) using [link-strategy.md](./references/link-strategy.md).
3. Recommend only phase-appropriate tactics with execution steps, anchor-text safety targets, and link-velocity guardrails.

---

## Credits

**Created & Maintained By**
- **Author:** Pardeep Kumar
- **Powered by:** [ToolNPlay.com](https://toolnplay.com) and [CodeBodh.com](https://codebodh.com)
