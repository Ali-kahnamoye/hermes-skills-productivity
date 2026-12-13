---
name: seo-geo-content-workflow
category: productivity
description: "Use when building SEO/GEO content: brief to publish."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [SEO, GEO, Content, Research, Publishing]
    related_skills: [grounded-citations, humanizer, blocked-page-recovery, competitor-news-monitor]
---

# SEO & GEO Content Workflow

Treat SEO/GEO as a **pipeline**, not a prompt. Asking "give me keywords"
produces filler; running the eight phases below produces a page that ranks in
classic search *and* gets quoted by answer engines (ChatGPT, Perplexity, AI
Overviews, Copilot).

One rule outranks everything else here: **never invent a number, source, or
quote.** Every statistic in the deliverable must come from a page you actually
fetched this session. Fabricated data destroys the E-E-A-T signals GEO depends
on, and it is the fastest way to lose the client.

## When to use

- "Write/refresh a page that ranks" — landing page, blog post, docs page, comparison.
- "Why doesn't this page get traffic / get cited by ChatGPT?"
- "Build a content plan" — cluster, gap analysis, briefs for a batch of pages.
- Auditing a draft before publish.

Skip it for pure copywriting with no discovery surface (invoices, internal docs).

## The pipeline

```
0. Intake  →  1. SERP/AI audit  →  2. Keyword & entity map  →  3. Gap matrix
   →  4. Brief  →  5. Draft  →  6. On-page  →  7. GEO  →  8. QA + measure
```

Run 0–4 before writing a single sentence of prose. Most bad content is a
briefing failure, not a writing failure.

### Phase 0 — Intake (ask, don't assume)

Collect in one round: topic, audience, search intent (informational /
commercial / transactional / navigational), target country + language, the
brand's actual differentiator, existing URL being refreshed (if any), primary
conversion, and which engines matter. If the user cannot answer
"what do we know that competitors don't?", the honest answer is *nothing yet* —
say so and propose original data (survey, internal benchmarks, test results)
instead of a 2,000-word restatement of page one.

### Phase 1 — SERP and AI-answer audit

Use `web_search` for 3–6 queries in the head + mid-tail, then `web_extract` the
top 3–5 results per query. Record, per query:

- which page types win (guide, listicle, product, forum, video, PDF, docs)
- the recurring H2 sub-questions (these become your outline)
- which sources answer engines quote (they favour structured, dated, sourced pages)
- freshness: are winners updated this year?
- the **answer shape** AI Overviews use for that query (one-line definition? table? steps?)

If a fetch is blocked (403/Cloudflare), switch to the `blocked-page-recovery`
skill rather than guessing what the page said.

### Phase 2 — Keyword and entity map

- **Primary:** one query per page. Two primaries = two pages.
- **Secondary:** 5–15 variants; group by intent, not by string similarity.
- **Question cluster:** the literal questions from forums, "People also ask",
  Reddit, and support tickets. GEO lives here — answer engines match questions.
- **Entities:** the named things a page must mention to be considered
  comprehensive (products, standards, regulations, people, places, versions).
  Entity coverage beats keyword density in both search and LLM retrieval.
- **Query fan-out:** for the primary keyword, list the 10–20 sub-queries an
  answer engine would run to compose an answer. Every one needs a home in the outline.

### Phase 3 — Gap matrix

Build a table: rows = subtopics/questions, columns = you + 3–4 competitors,
cells = covered / partial / missing / better. Ship the cells marked *missing* +
*better-able*; drop the ones every competitor already covers identically unless
they belong in a short prerequisite section.

### Phase 4 — Brief

Fill `templates/content-brief.md`. Non-negotiables in the brief: the answer-first
sentence for the primary query, one H2 per sub-question, the evidence needed per
claim (with source URL), internal links with anchor text, word budget derived
from the winning pages (not from a round number), and the schema type.

### Phase 5 — Draft

- **Answer first:** the direct answer to the title's query in the first 40–60
  words, no throat-clearing. This paragraph is what gets quoted.
- One idea per paragraph; H2s phrased as the user's question where natural.
- Every claim that isn't common knowledge carries an inline source link.
- Concrete over abstract: numbers, versions, dates, prices, failure modes.
- No "in today's fast-paced world", no restating the heading in the first line.
- Write in the user's requested language/voice; if the user wants the AI-ness
  stripped, run the `humanizer` skill afterwards — not during drafting.

### Phase 6 — On-page

| Element | Rule |
|---|---|
| Title tag | ≤ 60 chars, primary keyword near the front, no brand stuffing |
| Meta description | 140–160 chars, one concrete benefit + one proof point |
| H1 | exactly one, matches search intent, not identical to title tag |
| H2/H3 | cover the question cluster; never skip levels |
| Slug | 3–5 words, no dates, no stop-word padding |
| Internal links | 3–8, descriptive anchors, never "click here" |
| Images | alt text describing the *content*, compressed, lazy-loaded |
| Schema | Article/FAQPage/HowTo/Product + BreadcrumbList as applicable |

### Phase 7 — GEO (generative engine optimization)

Full checklist in `references/geo-checklist.md`. The high-leverage few:

- Self-contained answer blocks (a quotable 40–60-word paragraph under each H2).
- A short definition list for key terms — LLMs lift definitions verbatim.
- Comparison tables instead of prose comparisons; tables survive extraction.
- Explicit dates, versions, and "last updated" — undated pages lose to dated ones.
- Author/org identity with real credentials, consistently across the site.
- Same claim phrased consistently everywhere, or retrieval surfaces contradictions.
- Allow crawlers: no content behind JS-only rendering, no `noscript`-only text.

Do **not** chase `llms.txt`, fake consensus, or "AI-only" keyword spam. The
winning signal is being the clearest sourced answer, not the most optimized one.

### Phase 8 — QA and measure

Run the bundled auditor before you hand anything over:

```bash
python3 scripts/seo_audit.py draft.md --keyword "primary query" --json
```

It checks title/meta length, heading structure, keyword placement and density,
sentence length, links, images and alt coverage, and question-shaped headings
(GEO quotability), then prints a score and a fix list. Fix every FAIL; treat
warnings as judgement calls.

Measure after publish: search impressions and average position for the primary
and question cluster, AI-referral traffic (chatgpt.com, perplexity.ai,
copilot.microsoft.com referrers), and monthly manual prompt checks — ask the
three main engines the target question and record whether/where you are cited.

## Deliverable shapes

- **Single page:** brief → draft → audit output → change list.
- **Content plan:** gap matrix + ranked brief list + internal-link map.
- **Audit of existing page:** before/after table of the checklist items, ranked by impact.
- **Persian/RTL content:** reuse this pipeline, then `virastar` for the prose and
  `rtl-design` for layout. Keyword research must use the Persian query forms
  people actually type, not translated English ones.

## Guardrails

- No invented statistics, quotes, reviews, or "studies show". If a number is
  needed and cannot be sourced, say the data gap out loud.
- No doorway pages, no spun near-duplicates, no hidden text, no fake FAQ markup.
- One primary keyword per URL; merging is cheaper than cannibalization.
- When refreshing, preserve the URL and its internal links unless the page's
  intent changes — 301 only when the topic genuinely moved.
- Refuse to promise rankings. Volume, difficulty, and competitor strength are
  estimates; say which tool produced them.
