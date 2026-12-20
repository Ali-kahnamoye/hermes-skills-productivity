# GEO Checklist

Generative-engine optimization = being the **extractable, sourced, current**
answer. AI Overviews, ChatGPT, Perplexity and Copilot all build answers by
retrieving chunks and quoting spans; optimize for the chunk, not the page.

## Chunk-level (highest leverage)

- [ ] Each H2 begins or ends with a self-contained 40–60 word answer block that
      makes sense with zero surrounding context.
- [ ] Key terms have a one-line definition in a `<dl>` or "X is …" sentence —
      LLM answers lift definitions verbatim.
- [ ] Comparisons are tables (feature × option), not paragraphs.
- [ ] Steps are numbered lists with one action per line.
- [ ] Every statistic carries a number + unit + date + named source in the same
      sentence as the claim.

## Entity and identity

- [ ] Named entities appear exactly as the industry writes them (product names,
      standards, version numbers) — no invented synonyms.
- [ ] Author byline with real credentials, linked to an About page that states
      the same credentials.
- [ ] Organization identity consistent across site (name, logo, same legal name).
- [ ] "Last updated" date visible in the page body, not only in headers.

## Retrievability

- [ ] Content is in the initial HTML (SSR/SSG), not injected after JS hydration.
- [ ] No key text locked in images, canvas, accordions that need JS to expand
      into the DOM, or PDF-only content.
- [ ] Semantic structure: one H1, ordered H2/H3, real `<table>`/`<ul>` markup.
- [ ] `robots.txt` does not block GPTBot, PerplexityBot, ClaudeBot, Bingbot,
      Google-Extended — a blocked bot can never cite you.
- [ ] Canonical URLs are self-referential and stable; no duplicate variants.
- [ ] Structured data passes Rich Results validation (Article, FAQPage, HowTo,
      Product, Organization).

## Trust signals

- [ ] Claims that could be contested link to a primary source, not another blog.
- [ ] Original data (benchmarks, tests, surveys) is dated and methodologically
      described — this is the only durable moat.
- [ ] Corrections and update notes are visible rather than silently rewritten.
- [ ] No contradiction between this page and other pages on the same site.

## Measurement

- [ ] Track AI referrers: chatgpt.com, perplexity.ai, copilot.microsoft.com,
      gemini.google.com.
- [ ] Monthly manual prompt set (10–20 questions) run in 3 engines; record
      whether we are cited and which URL.
- [ ] Compare citation wins against the pages that beat us — note their chunk
      shape, not their keyword choice.

## Anti-patterns

- `llms.txt` cargo-culting, "write for AI" keyword spam, hidden text, fake FAQ
  schema, spun near-duplicates, AI-generated fake statistics, undated evergreen
  pages that claim to be current.
