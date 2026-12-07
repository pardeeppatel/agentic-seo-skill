<div align="center">

# Agentic SEO & GEO Skill

**End-to-end Technical SEO, AI Search (GEO), Schema.org, SERP Competitor Audits, Content Strategy, Anti-AI-Slop Writing, and Backlink Intelligence — built natively for AI coding agents.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Stdlib)-10B981)](scripts/)
[![AI Search Ready](https://img.shields.io/badge/GEO-AI%20Search%20Ready-6366F1)](references/technical-and-geo.md)
[![Antigravity & Agent Skills](https://img.shields.io/badge/Format-SKILL.md-0EA5E9)](SKILL.md)

[Installation](#installation) · [Capabilities](#capabilities) · [CLI Usage](#cli-usage) · [Prompt Playbook](#prompt-playbook) · [Configuration](#configuration) · [Credits](#credits)

</div>

---

## Overview

`agentic-seo-skill` is a self-contained SEO & Generative Engine Optimization (GEO) toolkit designed for AI agents (**Antigravity**, **Claude Code**, **Cursor**, and any `SKILL.md`-compatible environment).

Core auditing, multi-page crawling, `robots.txt` / `sitemap.xml` / `llms.txt` inspection, Schema.org validation, Shopify storefront checks, public mention discovery, and live backlink verification run on **pure Python 3 standard library**—zero `pip install`, zero Node/Playwright bloat, and zero API keys required to get started.

---

## Capabilities

| Pillar | What It Covers | Backing Assets |
|---|---|---|
| **Technical & Crawl SEO** | Multi-page BFS crawl, HTTP status/redirects, broken links, duplicate titles/metas, thin pages, canonicals, Core Web Vitals & CrUX | [`crawl_site.py`](scripts/crawl_site.py), [`audit_page.py`](scripts/audit_page.py), [`pagespeed_check.py`](scripts/pagespeed_check.py) |
| **GEO & AI Readiness** | AI crawler rules (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`), `/llms.txt` validation, citation-ready structure | [`audit_site_files.py`](scripts/audit_site_files.py), [`technical-and-geo.md`](references/technical-and-geo.md) |
| **Schema.org & Rich Results** | JSON-LD extraction, syntax & `@graph` validation, ready-to-use `Product`, `Article`, `FAQPage`, `Organization`, `BreadcrumbList` patterns | [`audit_page.py`](scripts/audit_page.py), [`technical-and-geo.md`](references/technical-and-geo.md) |
| **SERP & Content Strategy** | Live 7-dimension page audits vs. top competitors, E-E-A-T scoring, EAV semantic gaps, hub-and-spoke topic clusters, featured snippets | [`content-and-serp.md`](references/content-and-serp.md) |
| **Anti-AI-Slop Writing** | Strict editorial standard eliminating generic AI filler, enforcing burstiness, first-party information gain, and verifiable proof | [`content-and-serp.md`](references/content-and-serp.md) |
| **E-Commerce & Instant Indexing** | Keyless Shopify storefront audits (`/products.json`, `/collections.json`, filter `robots.txt` rules) and IndexNow URL/sitemap submission | [`shopify_audit.py`](scripts/shopify_audit.py), [`indexnow_submit.py`](scripts/indexnow_submit.py) |
| **Backlinks & Authority** | Free public mention discovery, live referring-URL link/anchor/`rel` verifier, authority-phase playbooks, and optional DataForSEO/Moz/GSC/GA4 | [`backlink_search.py`](scripts/backlink_search.py), [`link-strategy.md`](references/link-strategy.md) |

---

## Architecture

```text
agentic-seo-skill/
├── SKILL.md                      # Agent entrypoint, trigger rules & 7-workflow router
├── README.md                     # Documentation, CLI reference & prompt playbook
├── .gitignore
├── references/                   # Progressive-disclosure guides (loaded on demand)
│   ├── technical-and-geo.md      # Technical checklist, CWV targets, AI bots & Schema
│   ├── content-and-serp.md       # Anti-AI-slop standard, E-E-A-T, EAV & snippets
│   └── link-strategy.md          # Foundation/Growth/Authority phases & anchor safety
└── scripts/                      # Zero-dependency Python 3 stdlib tools (JSON output)
    ├── audit_page.py             # Single-page HTML, meta, headings, links & JSON-LD
    ├── audit_site_files.py       # robots.txt (AI bots), sitemap.xml & llms.txt audit
    ├── crawl_site.py             # Multi-page internal BFS crawler & duplicate detector
    ├── pagespeed_check.py        # PageSpeed Insights v5 & CrUX Core Web Vitals
    ├── shopify_audit.py          # Public Shopify storefront SEO audit
    ├── indexnow_submit.py        # IndexNow key verification & URL/sitemap submission
    ├── backlink_search.py        # Public mentions, live link verifier & API lookup
    ├── gsc_query.py              # Google Search Console analytics & URL inspection
    ├── ga4_report.py             # Google Analytics 4 organic landing-page report
    └── seo_apis.py               # DataForSEO Live SERP & Moz URL metrics
```

---

## Installation

### 1. Project Workspace (Recommended)
Install inside a specific project's `.agents/skills/` directory:

```bash
mkdir -p .agents/skills
git clone https://github.com/pardeeppatel/agentic-seo-skill.git .agents/skills/agentic-seo-skill
chmod +x .agents/skills/agentic-seo-skill/scripts/*.py
```

### 2. Global (All Projects)
Install into your machine's global skills directory:

```bash
mkdir -p ~/.gemini/config/skills
git clone https://github.com/pardeeppatel/agentic-seo-skill.git ~/.gemini/config/skills/agentic-seo-skill
chmod +x ~/.gemini/config/skills/agentic-seo-skill/scripts/*.py
```

### 3. Other Agent IDEs
Clone or copy `agentic-seo-skill/` into `.agent/skills/agentic-seo-skill/` or `.claude/skills/agentic-seo-skill/`.

---

## Configuration

Core audits, crawling, `robots.txt` / `sitemap.xml` / `llms.txt`, Shopify audits, public mentions, and live backlink verification work **without any API keys**.

Set optional environment variables only for authenticated or high-volume integrations:

| Variable | Used By | Purpose |
|---|---|---|
| `PAGESPEED_API_KEY` | `pagespeed_check.py` | Optional higher-quota Google PageSpeed Insights v5 access |
| `INDEXNOW_KEY` | `indexnow_submit.py` | Your host's IndexNow verification key |
| `GSC_ACCESS_TOKEN` | `gsc_query.py` | OAuth bearer token for Google Search Console |
| `GA4_ACCESS_TOKEN` | `ga4_report.py` | OAuth bearer token for Google Analytics 4 |
| `GA4_PROPERTY_ID` | `ga4_report.py` | Numeric GA4 property ID |
| `GOOGLE_APPLICATION_CREDENTIALS` | `gsc_query.py`, `ga4_report.py` | Service account JSON path (requires `pip install google-auth`) |
| `DATAFORSEO_LOGIN`, `DATAFORSEO_PASSWORD` | `seo_apis.py`, `backlink_search.py` | DataForSEO Live SERP & Backlinks APIs |
| `MOZ_API_TOKEN` | `seo_apis.py`, `backlink_search.py` | Moz Links v2 URL metrics & backlinks |

---

## CLI Usage

Every script outputs structured JSON for easy agent parsing or piping into `jq`:

```bash
# Site files: robots.txt (AI bots), sitemap.xml & llms.txt
python3 scripts/audit_site_files.py https://example.com

# Single-page on-page & JSON-LD audit
python3 scripts/audit_page.py https://example.com/pricing

# Multi-page internal crawl (up to 30 pages)
python3 scripts/crawl_site.py https://example.com 30

# Core Web Vitals & Lighthouse scores (mobile or desktop)
python3 scripts/pagespeed_check.py https://example.com mobile

# Shopify storefront SEO audit (keyless)
python3 scripts/shopify_audit.py https://store.example.com

# IndexNow: verify key file & submit URLs or sitemap
python3 scripts/indexnow_submit.py verify example.com
python3 scripts/indexnow_submit.py submit example.com https://example.com/new-page
python3 scripts/indexnow_submit.py submit-sitemap example.com https://example.com/sitemap.xml 50

# Backlink discovery & live link verification
python3 scripts/backlink_search.py mentions example.com
python3 scripts/backlink_search.py verify example.com https://referring-site.com/post
python3 scripts/backlink_search.py api https://example.com

# Google Search Console & GA4 (authenticated)
python3 scripts/gsc_query.py analytics https://example.com 28
python3 scripts/gsc_query.py inspect https://example.com https://example.com/page
python3 scripts/ga4_report.py 123456789 28

# DataForSEO & Moz (authenticated)
python3 scripts/seo_apis.py dataforseo-serp "technical seo checklist"
python3 scripts/seo_apis.py moz-metrics https://example.com
```

---

## Prompt Playbook

Use these prompts directly in your AI coding agent:

- **Full Technical & GEO Audit**
  > `Run a full technical SEO and GEO audit on https://example.com. Check robots.txt, sitemap.xml, llms.txt, crawl up to 30 pages for broken links and duplicates, run a mobile PageSpeed check, and give me a prioritized Critical/High/Medium/Low action plan.`

- **AI Search (GEO) & Agent Readiness**
  > `Audit https://example.com for AI search (GEO) and agent readiness. Check whether GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, and Google-Extended are allowed, validate /llms.txt, and show how to restructure key pages for LLM citations.`

- **7-Dimension Page & SERP Competitor Audit**
  > `Audit https://example.com/guide against the top 3 Google competitors for "<target keyword>". Score all 7 dimensions, find missing semantic entities and E-E-A-T gaps, and rewrite the title tag and meta description with character counts.`

- **Schema.org Validation & Generation**
  > `Inspect the JSON-LD schema on https://example.com/product, flag syntax or missing-field issues, and generate clean Product + FAQPage + BreadcrumbList JSON-LD.`

- **Topic Clusters & Content Brief**
  > `Build a hub-and-spoke topic cluster around "<seed topic>" with publishing order and internal link anchors, then create a writer-ready brief for the pillar page.`

- **Anti-AI-Slop Article Writing / Page Refresh**
  > `Write an SEO article targeting "<keyword>" using the agentic-seo-skill anti-AI-slop ruleset. Ask me 2-3 quick questions first to capture real first-hand experience, then draft it with a 40-55 word featured snippet block.`

- **Backlink Discovery & Verification**
  > `Find public mentions for example.com, verify whether these referring URLs still carry live dofollow links (<url1>, <url2>), classify our authority phase, and build a safe 60-day link plan.`

- **Shopify Storefront Audit**
  > `Run a Shopify SEO audit on https://my-store.com, list products and collections missing descriptions or images, check robots.txt filter rules, and prioritize fixes.`

- **Instant Indexing via IndexNow**
  > `Verify our IndexNow key file on example.com and submit all URLs from https://example.com/sitemap.xml.`

---

## Credits

**Created & Maintained By**
- **Author:** Pardeep Kumar
- **Repository:** [github.com/pardeeppatel/agentic-seo-skill](https://github.com/pardeeppatel/agentic-seo-skill)
- **Powered by:** [ToolNPlay.com](https://toolnplay.com) and [CodeBodh.com](https://codebodh.com)
