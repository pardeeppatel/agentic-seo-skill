# Content Strategy, SERP Analysis & Anti-AI-Slop Reference

## 1. Anti-AI-Slop Writing Standard

Every drafted or refreshed page MUST pass these rules:

### Banned Filler & Buzzwords
Never use generic openers or hollow AI phrasing:
- **Openers**: *"In today's fast-paced digital world..."*, *"In an era where..."*, *"Have you ever wondered..."*, *"When it comes to..."*
- **Words**: *delve, tapestry, testament, revolutionize, game-changer, landscape, leverage (as filler), unlock, unleash, seamless, cutting-edge, robust, comprehensive guide, navigate the complexities, it's important to note, ultimately, in conclusion*.
- **Structural Clichés**: Symmetrical 3-item lists in every section, repetitive "Not only X, but also Y" cadence, or summarizing what you just said at the end of every paragraph.

### High Perplexity, Burstiness & Information Gain
- **Vary sentence rhythm**: Mix short, direct claims (4-8 words) with concrete, detailed explanations.
- **Lead with the answer**: State the conclusion, benchmark, or step in sentence one; explain the nuance in sentence two.
- **Information Gain**: Every major section must add something competitors lack—specific numbers, edge cases, failure modes, decision tables, or real-world trade-offs.
- **Horoscope Test**: If a sentence could apply to any company in any industry, delete or rewrite it with specifics.

---

## 2. E-E-A-T Scoring & Signal Rubric

| Dimension | What to Look For | High-Impact Fixes |
|---|---|---|
| **Experience** | First-hand testing, screenshots, original data, specific edge cases encountered | Add "What we observed / tested" callouts, real metrics, original visuals |
| **Expertise** | Accurate terminology, depth beyond surface summaries, clear trade-offs | Add named author bio with credentials, technical nuance, methodology |
| **Authoritativeness** | Topical breadth (cluster coverage), brand mentions, cited primary sources | Link to supporting cluster pages, cite official specs/studies, add `sameAs` schema |
| **Trustworthiness** | Clear ownership, HTTPS, updated dates, transparent pricing/disclosures, no deceptive claims | Add `About`/`Contact`/editorial policy links, `dateModified`, clear source citations |

---

## 3. Semantic Gap Analysis (EAV Framework)

Compare the target page against the top 3-5 SERP competitors across:
1. **Core Entities**: Tools, standards, concepts, and named items all top results cover.
2. **Entity-Attribute-Value (EAV) Triples**: Specific properties competitors quantify (e.g., *Metric -> Target Threshold -> Measurement Method*).
3. **Subtopic & Intent Coverage**: Questions from "People Also Ask" and competitor H2/H3s that the target page misses.
4. **Format Parity**: If the top 3 use comparison tables, calculators, or step-by-step checklists, match or beat that format.

---

## 4. Featured Snippet Optimization

Match the snippet format currently winning the SERP:
- **Paragraph Snippet (Definition / "What is" / "Why")**: Place the target question as an `<h2>`, followed immediately by a crisp **40-55 word** objective definition/answer starting with the subject noun.
- **List Snippet ("How to" / "Steps" / "Best")**: Use an `<h2>` followed by numbered `<h3>` steps or a clean `<ol>`/`<ul>` of 5-8 concise items.
- **Table Snippet ("Pricing" / "Comparison" / "Specs")**: Use a clean semantic `<table>` with `<thead>` and 3-5 columns directly under the relevant `<h2>`.

---

## 5. Content-Type Structural Patterns

- **How-To Guide**: Prerequisites -> Numbered steps with expected outcomes -> Common errors/troubleshooting -> FAQ.
- **Comparison (`X vs Y`)**: Quick verdict table -> Key differences by use case -> Pricing/limits -> Who should choose X vs Y.
- **Pillar / Hub Page**: High-level landscape -> Core subtopic summaries linking out to dedicated spoke articles -> Master FAQ.
- **Product / Landing Page**: Clear value prop H1 -> Proof/metrics -> How it works -> Comparison/objection handling -> Pricing/CTA -> FAQ.
