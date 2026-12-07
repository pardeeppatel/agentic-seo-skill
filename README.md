# Agentic SEO & GEO Skill

An end-to-end **Technical SEO, AI Search (GEO), Schema.org, SERP Audit, Content Strategy, Anti-AI-Slop Writing, and Backlink** skill built natively for AI coding agents.

Zero external Python dependencies required for core auditing—everything in `scripts/` runs on **Python 3 standard library**, with optional environment-variable connectors for Google Search Console, GA4, PageSpeed Insights, IndexNow, DataForSEO, and Moz.

---

## Directory Structure

```text
agentic-seo-skill/
├── SKILL.md                      # Main agent instructions & workflow router
├── README.md                     # Installation, CLI usage & prompt guide
├── .gitignore
├── references/
│   ├── technical-and-geo.md      # Technical checklist, CWV, AI/GEO & Schema patterns
│   ├── content-and-serp.md       # Anti-AI-slop rules, E-E-A-T, EAV gaps & snippets
│   └── link-strategy.md          # Authority phases, link tactics & anchor safety
└── scripts/
    ├── audit_page.py             # Single-page HTML, meta, headings, links & JSON-LD
    ├── audit_site_files.py       # robots.txt (AI bots), sitemap.xml & llms.txt check
    ├── crawl_site.py             # Multi-page internal BFS crawler & duplicate finder
    ├── pagespeed_check.py        # PageSpeed Insights v5 & CrUX Core Web Vitals
    ├── shopify_audit.py          # Public Shopify storefront SEO audit
    ├── indexnow_submit.py        # IndexNow key verification & URL/sitemap submission
    ├── backlink_search.py        # Public mentions, live link verifier & API lookup
    ├── gsc_query.py              # Google Search Console analytics & URL inspection
    ├── ga4_report.py             # Google Analytics 4 organic landing page report
    └── seo_apis.py               # DataForSEO Live SERP & Moz URL metrics
```

---

## How to Install

### Option 1: Workspace Installation (Recommended for a Project)
Place the skill folder inside your project's `.agents/skills/` directory:

```bash
mkdir -p .agents/skills
git clone https://github.com/<your-username>/<your-repo>.git .agents/skills/agentic-seo-skill
chmod +x .agents/skills/agentic-seo-skill/scripts/*.py
```

### Option 2: Global Installation (Available Across All Projects)
Copy or clone into your global agent skills directory:

```bash
mkdir -p ~/.gemini/config/skills
git clone https://github.com/<your-username>/<your-repo>.git ~/.gemini/config/skills/agentic-seo-skill
chmod +x ~/.gemini/config/skills/agentic-seo-skill/scripts/*.py
```

### Option 3: Other Agent IDEs (`.agent/skills/` or `.claude/skills/`)
Copy the `agentic-seo-skill/` folder directly into `.agent/skills/agentic-seo-skill/` or `.claude/skills/agentic-seo-skill/`.

### Optional Environment Variables
Core auditing, crawling, `robots.txt`/`sitemap.xml`/`llms.txt`, Shopify audits, public mentions, and backlink verification require **no API keys**. Set these only if you want authenticated or high-volume API data:

```bash
# PageSpeed Insights (optional; works without a key for low-volume checks)
export PAGESPEED_API_KEY="your-google-api-key"

# IndexNow
export INDEXNOW_KEY="your-indexnow-hex-key"

# Google Search Console & GA4 (bearer token OR service account JSON)
export GSC_ACCESS_TOKEN="ya29...."
export GA4_ACCESS_TOKEN="ya29...."
export GA4_PROPERTY_ID="123456789"
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json" # optional: pip install google-auth

# DataForSEO & Moz (optional)
export DATAFORSEO_LOGIN="your-login"
export DATAFORSEO_PASSWORD="your-password"
export MOZ_API_TOKEN="your-moz-token"
```

---

## How to Use

### A. With Your AI Agent
Once installed, simply ask your agent in natural language (see the **Prompt Guide** below). The agent will automatically activate `agentic-seo-skill`, run the appropriate Python scripts, load only the relevant `references/*.md` guide, and return a prioritized report or draft.

### B. Direct CLI Script Usage
You can also run any script directly from the terminal (all output clean JSON):

```bash
# 1. Inspect robots.txt (including AI bots), sitemap.xml, and llms.txt
python3 .agents/skills/agentic-seo-skill/scripts/audit_site_files.py https://example.com

# 2. Audit a single page (title, meta, headings, images, links, JSON-LD)
python3 .agents/skills/agentic-seo-skill/scripts/audit_page.py https://example.com/pricing

# 3. Crawl up to 30 internal pages (broken links, duplicates, thin pages, missing H1)
python3 .agents/skills/agentic-seo-skill/scripts/crawl_site.py https://example.com 30

# 4. Check Core Web Vitals & Lighthouse scores (mobile or desktop)
python3 .agents/skills/agentic-seo-skill/scripts/pagespeed_check.py https://example.com mobile

# 5. Audit a Shopify storefront (no API key needed)
python3 .agents/skills/agentic-seo-skill/scripts/shopify_audit.py https://store.example.com

# 6. IndexNow: verify key file & submit URLs or sitemap
python3 .agents/skills/agentic-seo-skill/scripts/indexnow_submit.py verify example.com
python3 .agents/skills/agentic-seo-skill/scripts/indexnow_submit.py submit example.com https://example.com/new-page
python3 .agents/skills/agentic-seo-skill/scripts/indexnow_submit.py submit-sitemap example.com https://example.com/sitemap.xml 50

# 7. Backlink search & live link verification
python3 .agents/skills/agentic-seo-skill/scripts/backlink_search.py mentions example.com
python3 .agents/skills/agentic-seo-skill/scripts/backlink_search.py verify example.com https://referring-site.com/post
python3 .agents/skills/agentic-seo-skill/scripts/backlink_search.py api https://example.com

# 8. Google Search Console & GA4 (requires credentials)
python3 .agents/skills/agentic-seo-skill/scripts/gsc_query.py analytics https://example.com 28
python3 .agents/skills/agentic-seo-skill/scripts/gsc_query.py inspect https://example.com https://example.com/page
python3 .agents/skills/agentic-seo-skill/scripts/ga4_report.py 123456789 28

# 9. DataForSEO SERP & Moz URL Metrics (requires API keys)
python3 .agents/skills/agentic-seo-skill/scripts/seo_apis.py dataforseo-serp "technical seo checklist"
python3 .agents/skills/agentic-seo-skill/scripts/seo_apis.py moz-metrics https://example.com
```

---

## Prompt Guide (Ready-to-Use Prompts)

Copy and adapt these prompts when working with your agent:

### 1. Full Technical & GEO Site Audit
> `Run a full technical SEO and GEO audit on https://example.com. Check robots.txt, sitemap.xml, llms.txt, crawl up to 30 pages for broken links and duplicates, run a mobile PageSpeed check, and give me a prioritized Critical/High/Medium/Low action plan.`

### 2. AI Search (GEO) & Agent Readiness Check
> `Audit https://example.com for AI search (GEO) and agent readiness. Check whether GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, and Google-Extended are allowed, validate /llms.txt, and tell me how to restructure our key pages so AI engines cite us.`

### 3. Single-Page & SERP Competitor Audit
> `Audit https://example.com/guide against the top 3 Google competitors for "<target keyword>". Score it across all 7 dimensions, find missing semantic entities and E-E-A-T gaps, and rewrite the title tag and meta description with character counts.`

### 4. Schema.org Audit & Generation
> `Inspect the JSON-LD schema on https://example.com/product, flag any syntax or missing-field issues, and generate clean, copy-paste-ready Product + FAQPage + BreadcrumbList JSON-LD.`

### 5. Topic Cluster & Content Brief
> `Build a hub-and-spoke topic cluster around "<seed topic>" with publishing priority and internal linking anchors, then write a complete writer-ready content brief for the pillar page.`

### 6. Write or Refresh Content (Anti-AI-Slop)
> `Write an SEO article targeting "<keyword>" using the agentic-seo-skill anti-AI-slop ruleset. Ask me 2-3 quick questions first to pull in real first-hand experience, then draft the article with a 40-55 word featured snippet answer block.`

> `Refresh https://example.com/old-post to beat the current top 3 SERP results. Keep our voice sharp, remove generic filler, add missing EAV entities, and upgrade E-E-A-T signals.`

### 7. Backlink Search, Verification & Link Plan
> `Find public mentions for example.com, verify whether these referring URLs still have live dofollow links to us (<url1>, <url2>), classify our site's authority phase, and give me a safe 60-day link acquisition plan.`

### 8. Shopify Storefront SEO Audit
> `Run a Shopify SEO audit on https://my-store.com, list products and collections missing descriptions or images, check robots.txt filter rules, and give me the highest-impact fixes.`

### 9. Instant Indexing via IndexNow
> `Verify our IndexNow key file on example.com and submit all URLs from https://example.com/sitemap.xml.`

---

## Credits

**Created & Maintained By**
- **Author:** Pardeep Kumar
- **Powered by:** [ToolNPlay.com](https://toolnplay.com) and [CodeBodh.com](https://codebodh.com)
