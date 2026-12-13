---
name: persian-seminar-deck
description: Persian seminar PowerPoint decks (RTL, fixed template).
version: 1.0.1
author: Nous Research
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [powerpoint, pptx, persian, farsi, rtl, seminar, university, slides]
    category: productivity
    related_skills: [microsoft-office, persian-academic-report-writing, drawio-skill, rtl-design]
---

# Persian Seminar Deck (ارائه سمینار)

Build Persian university seminar presentations in the layout of
`ارائه سمینار _ 40413174.pptx` (Sirjan/Shahrood engineering seminar deck):
black 16:9 stage, cyan "data wave" artwork, university logo top-right,
B Titr / B Nazanin typography, Persian page numbers bottom-right.

Geometry was measured from that deck; `assets/template.pptx` is its master
(both background pictures + logo slot, zero slides).

## When to Use

Any time the user asks for a PowerPoint / پاورپوینت / ارائه سمینار / اسلاید
for a Persian university course. If the professor supplied a different
template, use theirs instead and only reuse the rules below.

## Rule 0 — Never reuse another student's data

The reference deck belongs to a different student. Its name, student ID,
email, supervisor and topic are **not** template content: always ask, never
carry them over, never leave them in a file. They also must not be cached in
this skill or in memory.

## Step 1 — Intake (ask every time, one round of questions)

Ask in Persian, in a single message or one `clarify` call. Never guess:

| Field | Persian label | Notes |
|---|---|---|
| University + logo file | نام دانشگاه و فایل لوگو | logo goes top-right on every slide, 1.0×1.0 in |
| Course / seminar name | نام درس یا سمینار | optional; cover only |
| Persian title | موضوع پاور (فارسی) | the paper/thesis title |
| English title | عنوان انگلیسی | cover subtitle |
| Presenter | نام ارائه‌دهنده | |
| Student ID | شماره دانشجویی | **ask where it goes**: cover line under the presenter, or only in the file name |
| Supervisor / advisor | استاد راهنما | |
| Term / date | ترم یا تاریخ | e.g. «بهار 1405» |
| Contact email | ایمیل | last slide |
| Outline + figures | سرفصل‌ها و شکل‌ها | slide-by-slide bullets, image files |
| Professor's rules | مقررات استاد | page limit, font, logo per slide, deadline |

If a value is missing, ask; do not fill it with an example.

## Step 2 — Build

```bash
PY=<interpreter with python-pptx + Pillow>   # see microsoft-office skill
"$PY" scripts/build_deck.py spec.json "ارائه سمینار _ <student-id>.pptx" \
    --logo="<university logo.png>"
"$PY" scripts/check_layout.py "ارائه سمینار _ <student-id>.pptx"   # must be empty
"$PY" scripts/preview_html.py "ارائه سمینار _ <student-id>.pptx" preview.html
```

`--logo` swaps the master's top-right emblem (fitted into the 1×1 in slot);
without it the template keeps the observed Sirjan logo, which is almost never
what the user wants. `assets/logo-observed.jpg` is only a size/shape reference.

`assets/example-spec.json` shows the schema. Slide types:
`bullets_figure`, `bullets_wide_figure`, `bullets`, `cards`, `figure_frame`,
`two_columns`; plus `cover`, `agenda`, `closing`, `author`, `deck_title`.

Diagrams for slides: build them with the `drawio-skill` skill as `.drawio`
XML and export a PNG per slide (or render Mermaid → draw.io → PNG), so the
figure stays editable instead of arriving as a flat screenshot. Any HTML/SVG
mock or preview page meant for a Persian audience follows `rtl-design` and
`designing-persian-rtl-web-ui` — direction, ZWNJ, Persian digits, no
`letter-spacing` on Persian text.

Deck skeleton: cover → agenda → content → closing. Numbers start at ۲ on
the agenda (cover is unnumbered). File name is always
`ارائه سمینار _ <student id>.pptx`.

## Step 3 — Verify (no PowerPoint on this host)

1. `check_layout.py` → `problems` and `warnings` must both be empty.
2. `preview_html.py` (approximate renderer: browser shaping, no glow/shadow)
   → open the HTML, screenshot each slide type and check it with
   `vision_analyze`: Persian joined, no clipped or overlapping text, figures
   clear of the title band and the page number. Use it for layout only — the
   deck itself is the .pptx.
3. `scripts/pptx_read.py --outline` (microsoft-office skill) → confirm every
   text, the page numbers and the image count.
4. Only then hand over the file, plus a 2–3 line note of what to check in
   PowerPoint (fonts installed, logo swapped, ID shown where the professor
   wants it).

## Non-negotiables

- Every paragraph: `rtl="1"`, right alignment, Persian runs carry
  `a:cs="B Titr"`/`"B Nazanin"`, Latin runs `Times New Roman`.
- All text is white (`bg1`); the cover identity block is grey `#BFBFBF`.
- Titles are one line: shrink to fit 9.3 in before splitting.
- Bottom band belongs to the artwork and the page number — never put a
  figure or a card below y ≈ 6.4 in.
- Do not copy the reference deck's OLE chart sliver (a 0.02 in graphic frame
  at x = 6.656) or its zero-height helper rectangle; they are leftovers.

See `references/layout-spec.md` for every measured coordinate and font size.
