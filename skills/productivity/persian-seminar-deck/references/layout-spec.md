# Layout spec — measured from `ارائه سمینار _ <template-id>.pptx`

All units are inches on a 13.333 × 7.5 slide (16:9). `L/T/W/H` are absolute
positions. Nothing here is user data: names, IDs and topics in the source deck
were replaced by placeholders on purpose.

## Stage

| Piece | Where | Detail |
|---|---|---|
| Base rectangle | (-0.05, -0.167, 13.383, 7.667) | solid black (`tx1`) |
| Artwork picture | (-0.117, 0.944, 15.55, 7.5) | cyan "data wave", bleeds right/bottom; top 0.94 in stays black |
| University logo | (12.333, 0.15, 1.0, 1.0) | square, white on dark, top-right corner |

All three live on the **slide master**, so they must not be re-added per slide.
Their combined effect: a black title band across the top ~1.2 in, artwork
behind the lower 6.5 in, logo floating top-right.

## Typography

| Role | Font (complex script) | Latin font | Size | Colour | Alignment |
|---|---|---|---|---|---|
| Slide title | B Titr | — | 28 | white (`bg1`) | right, RTL |
| Cover Persian title | B Titr | — | 24 | white | centre |
| Cover English title | — | Times New Roman, bold | 18 | white | centre |
| Cover identity block | B Nazanin, bold | — | 18 | `#BFBFBF` (`bg1` lumMod 75%) | centre |
| Body / bullets | B Nazanin | Times New Roman | 20 | white | right, RTL |
| Card text | B Nazanin | Times New Roman | 20 | white | centre, `rtlCol` |
| Page number | B Nazanin, bold | — | 20 | white | bottom-right |
| Closing thanks | B Titr | — | 28 | white | centre |
| Closing note | B Nazanin | — | 18 | white | centre |
| Email line | B Nazanin | Times New Roman | 16 | white | centre |

Every paragraph carries `a:pPr rtl="1"`; body text uses `lnSpc` 125 %.
Text frames use margins 0.10 / 0.05 in (L/R, T/B). Latin words inside Persian
sentences keep the same paragraph; only the typeface differs.

## Slide types

### 1. Cover (unnumbered)

| Element | Box | Notes |
|---|---|---|
| Persian title | (1.623, 1.318, 10.043, 1.031) | 24 pt, centred, may wrap to 2 lines |
| English title | (1.645, 2.646, 10.0, 0.704) | 18 pt bold TNR, centred, one line |
| Identity block | (5.146, 3.794, 2.998, auto) | 18 pt bold grey, centred, `wrap=none`, autofit; lines: presenter → blank → supervisor → blank → term |

The identity block sits slightly left of centre because the university line on
the reference cover is left out; keep the block centred by width, not by eye.

### 2. Agenda — «عناوین مورد بحث»

- Title: (1.942, 0.609, 9.664, 0.583), 28 pt right.
- List: (2.139, 1.550, 8.628, 3.025), 20 pt, `1.  ` prefix, two spaces, lnSpc 125 %.
- 7 items in the reference; up to ~9 fit before the artwork band.

### 3. Content slide (the workhorse)

- Title: (1.928, 0.605, 9.664, 0.583), 28 pt, right, one line.
- Text column right of a figure: x 6.85–7.18, y 1.60–1.66, w 4.1–4.9, h 2.6–2.9.
- Figure left: box (1.53, 0.66, 4.8, 5.1); reference squares were 4.25–4.82 in,
  top y 0.66–0.90. Preserve aspect ratio; never push past y 6.3.
- Wide-figure variant: text (4.148, 1.644, 7.214, 1.4), figure (2.024, 3.537, 9.338, 2.009).
- Text-only variant: blocks at x 6.3–7.9 keep the right edge at ~11.6 in.

### 4. Three cards

- Card: 2.463 × 2.765 at y 1.692, gap 0.95, whole row centred (x ≈ 2.02 / 5.44 / 8.85).
- RTL order: the first card is the **rightmost**.
- Style: black fill, 1 pt border `#135E83`, outer glow `accent1` 40 % alpha, 8 pt radius.
- Icon: 0.6–0.8 in, centred at the top of the card (y ≈ card top + 0.11).
- Text: 20 pt, centred, anchored bottom when an icon is present, middle otherwise.

### 5. Framed figure (results)

- Frame: (1.347, 1.528, 5.269, 3.005) rectangle, same fill/border/glow as a card.
- Picture inset ~0.12 in inside the frame.
- Text: (7.042, 1.657, 4.325, 2.6–2.7), 20 pt right.

### 6. Two columns

- Right column (first in RTL): (7.190, 1.597, 4.028, 3.875).
- Left column: (2.190, 1.597, 3.972, 3.875).
- Same card styling, 20 pt centred, lnSpc 125 %, optional icon at the top.

### 7. Closing

| Element | Box | Notes |
|---|---|---|
| «با سپاس از توجه شما» | (5.106, 2.507, 3.027, 0.583) | 28 pt, centred |
| One-line note | (4.132, 3.256, 5.089, 0.404) | 18 pt, centred |
| Email | (4.546, 3.696, 4.220, 0.370) | 16 pt: «ایمیل ارتباطی: » B Nazanin + address TNR |

The reference also holds an invisible zero-height rectangle at (0,0) with the
email in Arial — a leftover helper, not part of the design. Skip it.

## Page numbers

- Box (12.139, 6.578, 0.34–0.50, 0.438), 20 pt bold B Nazanin, white,
anchored to the right edge; the box grows rightwards for two digits.
- Persian digits (`۰۱۲۳۴۵۶۷۸۹`). The cover is unnumbered; the agenda is «۲»,
so the number equals the 1-based slide index.

## Reference deck: the 15-slide skeleton it uses

| # | Slide | Notes |
|---|---|---|
| 1 | cover | Persian title, English title, presenter/supervisor/term |
| 2 | عناوین مورد بحث | 7 numbered sections |
| 3 | چرا <موضوع>؟ | motivation, 3 short lines + one figure |
| 4 | چالش‌های موجود و هدف پژوهش | problem + one-sentence goal |
| 5 | معماری مدل پیشنهادی | block diagram, 3 bullets |
| 6–9 | one slide per module | figure left, 3 bullets right |
| 10 | سناریوی آزمایش و پایگاه‌های داده | 3 cards + icons |
| 11–12 | عملکرد روی هر مجموعه داده | framed figure + 3 bullets |
| 13 | تحلیل عملکرد اجزای مدل | ablation figure + 3 bullets |
| 14 | جمع‌بندی و چشم‌انداز | two columns: results / future work |
| 15 | با سپاس از توجه شما | one-line note + email |

## Sequence that the reference follows

Cover → agenda → why the topic matters → problem/goal → overall architecture →
one slide per module → fusion/attention → datasets & metrics → results per
dataset → ablation/component analysis → conclusion & future work → thanks.

Keep bodies to 2–4 short lines of 20 pt (≈ 55 Persian characters per line in
a 4.4 in column); a slide that needs more belongs on two slides.

## Leftovers in the source deck — do not reproduce

- `Object 4`: an MSGraph OLE chart remnant, 0.02 × 4.30 in at x = 6.656, on
  slides 5–15. Invisible hairline; it only bloats the file.
- Duplicate empty paragraphs used as vertical spacers inside cards (the builder
  uses text anchoring instead).
- The source `.pptx` core properties carry the previous author; always rewrite
  author/title/last-modified in the output.
