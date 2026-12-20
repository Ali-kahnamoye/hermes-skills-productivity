---
name: persian-academic-report-writing
description: Write Persian academic reports in university format.
version: 1.0.0
author: Nous Research
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [persian, rtl, academic, report, university, writing, word, docx, latex, <university>]
    category: productivity
    related_skills: [microsoft-office, pdf, humanizer, virastar, drawio-skill]
---

# Persian Academic Report Writing

## When to use

Load this skill **before drafting any Persian academic report**, homework report, article or thesis-style text, whether the output is Markdown, a `.docx`, or a PDF. This skill is mandatory for the user's university work and overrides generic writing habits.

## Source of truth and precedence

1. **Official instructor requirements and the university template take priority.** For the Neural Networks course, instructor requirements and the university template are authoritative. For other courses, that course's instructor instructions come first.
2. Items marked **recommended** in this skill are not official instructor requirements; they are quality defaults.
3. Persian `Academic_Report_Writing_Guidelines_RTL.docx` is the canonical RTL Word reference (styles, font sizes, spacing). `Academic_Report_Writing_Guidelines_Final.md` is the canonical textual reference. The user's own `Report.pdf` is the reference for writing style, `Report template.docx` for page layout, and other sample reports are supplementary — preserve their structure and style but do not repeat their weaknesses.
4. Quality content, scientific analysis, clarity and precision take priority over report length, plain description, complexity and generalization.

## Non-negotiable writing rules

### Tone and style

- Formal, scientific, specialized, academic tone; natural for an AI master's student.
- Avoid conversational, promotional, exaggerated and machine-like wording.
- Short, precise, purposeful sentences; avoid long, convoluted or ambiguous ones.
- No clichés, filler, repetition or artificial padding; explain only as much as the problem needs.
- Avoid literal translation of English sources; keep terminology consistent throughout.
- Active and passive voice as appropriate to the scientific context; keep tone uniform.

### Persian language

- Full half-spaces (نیمفاصله): پیادهمسازی، مجموعهداده، پیشپردازش، بهروزرسانی، شبکههای عصبی.
- Correct Persian punctuation and standard «ی» and «ک»; proper spacing around punctuation.
- Use established Persian equivalents for technical terms; give the English equivalent in parentheses at first use when useful.
- Do not mix Persian and English carelessly; keep short English terms in LTR runs, long English phrases and formulas on their own lines.
- Consistent numerals, percentages and decimals.

### Structure and cohesion

- Every section has a clear purpose; every paragraph focuses on one main idea.
- Move from general concepts to technical detail; connect theory, method and results logically.
- Introduce the need for a formula/table/figure before it appears; explain its significance after it appears.
- Avoid scattered, unrelated explanation. Use bullet lists only when needed (goals, features, settings); prefer cohesive scientific paragraphs.

### Scientific accuracy

- All definitions, relations and explanations must be scientifically correct.
- No unsupported categorical claims; no “best method” or “excellent performance” without evidence.
- Separate experimental results, assumptions and interpretation; phrase causes as tentative interpretations, not facts.
- Do not overgeneralize limited results. State strengths, weaknesses and limitations realistically.
- Every number and result must match the actual experiment/notebook output. Never invent metrics.

### Headings

- Short, precise, technical titles without trailing periods; hierarchical numbering linked to Word Heading styles, e.g. «۱. مقدمه» and «۱-۱. معرفی تمرین».
- Use real `Heading 1` / `Heading 2` styles; Heading 3 only if needed.
- Persian headings: RTL, right aligned, black. Enable Keep with next and Keep lines together.
- Cover-page titles follow the university template, not these sizes.

### Equations

- Scientific standard notation, consistent symbols, every variable defined; explain each relation's use.
- Display formulas centered, LTR, editable Word Equation (OMML, Alt+=), Cambria Math.
- Markdown: inline `$...$`, display `$$...$$`. Never leave raw LaTeX in final Word output.
- Fraction/power/index/radical/sum structures native; scalars italic, vectors/matrices consistently distinct (preferably bold), operators like `\log`, `\exp`, `\arg\max` upright.
- Number important relations consecutively at the right of the formula line as (1), (2), … and reference them as «رابطه (۱)»; avoid numbering trivial inline formulas.
- Multi-step relations on separate lines with aligned equals signs; verify calculations, derivatives and dimensional consistency.

### Results, tables and figures

- State results quantitatively first, then analyze; analysis must not merely repeat table numbers.
- Explain possible reasons for trends/differences, relate results to theory, compare methods on identical criteria, distinguish percent from percentage points, avoid exaggeration.
- Tables: centered, numbered consecutively, title above, precise column labels, units, suitable decimal precision, referenced in text and analyzed afterward. Suggested style: black header with white text, alternating white/gray rows.
- Figures: high quality, centered, caption below; short scientific captions; chart axes labeled with units; labels preferably English; simple scientific colors; reference in text and analyze trends afterward.

### Introduction and conclusion

- Introduction: problem, scientific background, importance, exercise objective; no long history or irrelevant generalities.
- Conclusion: summarize method, main quantitative and qualitative findings, scientific takeaway; do not repeat sections verbatim, introduce new material, or assert unproven claims.

### Citations and final checks

- Real, credible sources only; consistent citation style; cite borrowed scientific material; never fabricate references. Use IEEE when no instructor style is specified.
- Final check: spelling, half-spaces, terminology, numbering, references, fonts/sizes, equations/tables/figures in PDF, all numbers vs notebook output, no unsupported claims, page numbers, TOC and cross-references; student review before submission.

## Exact layout specification for Word output

| Item | Standard |
|---|---|
| Paper | A4 |
| Persian body font / size | B Nazanin, 14 pt |
| English body font / size | Times New Roman, 12 pt |
| Paragraph alignment | Justified |
| Direction | RTL for Persian, LTR for English/formulas |
| Heading 1 | B Titr (Persian) / Times New Roman (English), 16 pt, Bold, space before 12 pt, after 0 pt |
| Heading 2 | B Nazanin / Times New Roman, 16 pt, Bold, space before 2 pt, after 0 pt |
| Heading 3 (optional) | B Nazanin / Times New Roman, 14 pt, Bold, space before 6 pt, after 0 pt |
| Caption | 12 pt, Italic, matching template Caption style; Persian B Nazanin, English Times New Roman |
| Equation font | Cambria Math |
| Equation size | 14 pt display (recommended), 12 pt inline (recommended) |
| Margins, borders | As in the official university template |
| Page numbers | Mandatory |
| TOC | Automatic and mandatory |
| Lists of figures/tables | When needed |
| Figure caption | Below image |
| Table caption | Above table |
| Figure/table position | Centered |
| Typical length | 5–40 pages (recommendation, not hard limit) |

Explicit table settings above override conflicting Word defaults. Keep the cover page and university logo. Delete template instruction pages. Do **not** put the student ID on the cover of the Neural Networks course report. Update TOC, captions and cross-references before PDF export. Avoid unnecessary blank space, orphan headings, captions separated from their figure/table, and badly broken tables.

### RTL implementation in python-docx

True bidi must be implemented; right alignment alone is not enough. Set `w:bidi` on paragraphs and `w:rtl` on Persian runs, apply `w:bidiVisual` to tables and bidi/right alignment to cell paragraphs, set Persian language and explicit complex-script font (`w:cs`) and size (`w:szCs`) as in the `microsoft-office` skill. Keep English-only references LTR. Inspect a render if possible — structural checks do not prove visual order.

Reference RTL source styles observed in the provided DOCX: Normal/BodyText/Compact use Times New Roman 12 pt for Latin and B Nazanin 14 pt (`w:szCs=28`) for complex script, with bidi paragraphs. Title uses B Titr 18 pt. Heading 1 uses B Titr 16 pt (`before=240 twips`), Heading 2 B Nazanin 16 pt (`before=40`), Heading 3 B Nazanin 14 pt (`before=120`); page A4, margins 1440 twips on all sides.

## Deliverables: PDF export, page numbers, supplied logo

- Deliver each editable file with a PDF exported from **that** file; re-export after every DOCX/PPTX save, because a stale PDF can silently predate a whole section.
- Word page numbers: cover unnumbered, body counted from ۲ in Persian digits, live `PAGE` field kept in the DOCX. LibreOffice exports the field in Latin digits regardless of `w:lang`/field switches, so produce the Persian digits for the shipped PDF with the stamping recipe in `references/rendering-and-page-numbers.md`.
- PowerPoint numbering: number every slide except the first and the last. Those two stay unnumbered but keep their place in the count, so the second slide reads ۲ — switch to ۱…n over the numbered slides only when the user asks for that. Use the deck's own numeral style and keep the label small and grey in a corner.
- Supplied emblem/logo: small (~0.5 × 0.7 in, ~0.3 in from the edges) in the top-right of every slide, clear of the title band; white variant on dark slides, dark variant on light ones.
- If the supplied emblem does not match the university named in the document, say so and ask before substituting — do not silently use it on a cover that names a different university.
- Rendering commands, digit stamping, and the structural checks that replace eyeballing a render: `references/rendering-and-page-numbers.md`.

## House style: the sample ML homework report (`گزارش_تمرین_یادگیری_ماشین_اصلاح_شده-9.pdf`)

The user treats this 19-page A4 PDF as the look they want for any "گزارش کار"/article report. Measured values (pdfplumber):

| Element | Setting |
|---|---|
| Margins | top 2.5, bottom 2.5, **left 3.0, right 2.5 cm** (content sits +7 pt right of centre — reproduce it) |
| Cover stack | logo 7.5 × 11.3 cm centred at y≈97 pt; university **20 bold**; faculty **13 regular**; report type **16 bold** (e.g. «گزارش تمرین درس یادگیری ماشین»); title **16 bold**, 2–3 centred lines; `نگارنده` **13 bold** + value 13 regular; `استاد` label/value same shape **only when the user supplies the name**; date 13 regular («آذر ۱۴۰۵») |
| Body | Vazirmatn **10 pt**, Latin Times **12 pt**, justified, line pitch **23.4 pt** (`EXACTLY`), 6 pt after paragraphs, no first-line indent |
| Headings | **16 pt bold, right aligned** for both H1 «۱. مقدمه» and H2 «۲-۱. …»; section dividers «بخش اول: …» also 16 bold |
| Captions | 12 pt centred; table caption **above** («جدول ۲. …»), figure caption **below** («شکل ۱. …») |
| Tables | 13 pt cells; header row **black fill, white bold text**; body rows alternate white / `#F2F2F2`; thin black grid; whole table on one page |
| Equations | centred image, **no equation number**, variables explained in the following paragraph |
| TOC | «فهرست مطالب» 16 bold centred; entries 10 pt, dot leaders, page number at the left margin, **Latin digits** |
| Page numbers | centred footer, Latin digits, 10.5 pt, cover unnumbered but still counted (page 2 shows 2) |
| Bold inside body | none — bold is reserved for headings, table headers, cover labels and the «کلیدواژه‌ها» line |

Build recipe that reproduces it (see `references/sample-report-house-style.md` for the full script notes): python-docx + hand-written `w:bidi`/`w:bCs`, **`w:jc="start"` (never "right" inside a bidi paragraph — LibreOffice left-aligns it)**, exact line spacing, `w:bidiVisual` tables, LTR monospace paragraphs for shell commands, bookmarks + `w:hyperlink` + a cached `TOC` field for a clickable/refreshable table of contents, two-pass TOC (render → map headings to pages → rebuild), OOXML child-order normalisation, then LibreOffice → PDF.

## Workflow for every report request

1. Load this skill and `microsoft-office` (for `.docx`) or `pdf` (for PDF work).
2. Read the actual assignment and any sample reports/templates the user provides. When the sample's *look* is the requirement, measure it instead of eyeballing it — font/size census, line pitch, margins, table fills, caption sizes from the PDF with pdfplumber (recipe in `references/rendering-and-page-numbers.md`). Extract real numbers from notebooks/outputs; do not infer missing values.
3. Draft in Persian following all rules above. Prefer cohesive paragraphs; use lists only where justified.
4. Generate output with the `microsoft-office` helpers, applying the exact layout and true RTL implementation.
5. Persian language pass: load the `virastar` skill and run its deterministic auditor on the drafted text (`python scripts/audit_virastar.py <files> --format markdown`) — it catches Arabic ي/ك inside Persian, Arabic-Indic digits, ZWNJ and punctuation defects, and translationese patterns. Fix what it reports, then re-run until the MAJOR/BLOCKER count is zero. Diagrams and figures that must be editable go through `drawio-skill` (`.drawio` XML), not a flattened image.
6. Verify: package validation, re-read text/structure, check all numbers against sources, check headings/fonts/figures/tables/captions/page numbers, verify every TOC page number against the exported PDF instead of trusting the table, and inspect representative pages as `references/rendering-and-page-numbers.md` describes.
7. Note that AI use is permitted under instructor policy with student supervision; final student review before submission remains required.
