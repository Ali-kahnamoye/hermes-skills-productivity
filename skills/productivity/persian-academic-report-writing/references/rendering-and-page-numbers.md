# Rendering Persian deliverables to PDF, page numbers, verification

Depth for the SKILL.md rules on PDF export, page numbering and layout verification.

## Find a renderer before giving up

- `command -v soffice` alone is not proof. Check portable and alternate installs, e.g.
  `ls /c/LO/App/libreoffice/program/soffice.exe`, `ls "/c/Program Files/LibreOffice/program/soffice.exe"`.
- `win32com` `Dispatch("PowerPoint.Application")` failing with *Invalid class string* means Office is not registered on the host, not that Python is wrong — go to LibreOffice.
- If no renderer exists, say so and deliver the editable file; never approximate a PDF.

## LibreOffice headless export

```bash
"C:/LO/App/libreoffice/program/soffice.exe" --headless --norestore \
  -env:UserInstallation=file:///<scratch>/loprof \
  --convert-to pdf --outdir "<native outdir>" "<native source.docx|pptx>"
```

- Always pass a private `UserInstallation`: a default profile locked by an open GUI session makes the headless run exit without output.
- Pass native forward-slash paths (`G:/proj/file.docx`). soffice is a native binary; MSYS `/g/proj/...` paths are not translated and it reports “source file could not be loaded”.
- Read the printed `convert ... -> ... using filter` line, then check the page count — a silent 0-byte or short PDF means a filter/font failure, not success.
- Fonts are substituted, never embedded-and-warned: confirm the Persian faces are installed (B Nazanin, B Titr, Vazirmatn) before trusting any render.

## Page numbers with Persian digits

- Keep the live `PAGE` field in the DOCX and `different_first_page_header_footer = True` so the cover carries no number; count from ۲ on the body pages.
- LibreOffice exports every field result in Latin digits. `w:lang w:bidi="fa-IR"` on the run and `PAGE \* ARABIC` do **not** change that (verified: still `2`, `10`).
- Working recipe for Persian digits in the delivered PDF:
  1. Save a copy of the DOCX with all footer runs removed and one 12 pt non-breaking-space run added — this keeps the footer line height, so pagination and the static TOC stay valid.
  2. Export that copy to PDF.
  3. Stamp digits with reportlab + pypdf: B Nazanin at ~11.5 pt, baseline y = 35.3 pt, centred on the page width, skip page 1.
  4. Verify the bottom strip extracts as `۲`, `۲۰` (U+06F2…U+06F9) and that no Latin digit remains.
- Never white-out existing digits and draw new ones on top: the covered glyphs stay in the content stream, so copy-paste and search yield both `2` and `۲`. Remove the field before export instead.
- A python-docx TOC is a static table, not a field: after any edit that can reflow text, re-derive each entry's page from the exported PDF (read the first line of each page, or match one distinctive word in the page text — LibreOffice emits Persian in visual order, so long logical strings do not match).

## Structural verification of a deck or report

python-pptx, per slide:

- Expected picture/label shape present on every slide, identical `left/top/width/height`.
- Per-slide image `md5` of the placed picture — proves the white-variant logo sits on dark slides and the dark variant on light ones, instead of one file reused.
- bbox intersection of the logo/label against every other shape, ignoring full-bleed background rectangles; >5 % overlap is a real collision.
- Rough overflow estimate: wrap the box text with the deck font (`PIL.ImageFont.getlength`) and flag boxes whose needed height exceeds the box at >1.05; inspect only the flagged ones.

pypdfium2 on the exported PDF:

- Character boxes outside the page rect → text spilling past the edge.
- Characters inside a reserved band (logo corner, footer strip) → overlaps the reserved element.
- Pairwise text-rect intersection above ~30 % of the smaller rect → two text blocks drawn on top of each other.

Vision on renders:

- Full slide/page images (`~900–1400 px` wide) frequently time out; crop the region of interest (top-right corner, footer strip, a single panel) to ≤400 px and ask one narrow yes/no question. Crops answer reliably where the whole page does not.
- Always ask the top-right crop question explicitly (“emblem present, no text overlapping?”) and a footer crop question for the numeral.

## Measuring a supplied sample document (pdfplumber)

When the user hands over a PDF and says “write it like this”, derive the spec; do not guess at it.

- **Font census:** `Counter((ch["fontname"].split("+")[-1], round(ch["size"], 1)) for ch in page.chars)` over the first pages — gives body size, heading size, caption size, and the Latin face/size in one shot (body text dominates the count).
- **Rows:** group `extract_words(extra_attrs=["size", "fontname"])` by `round(top/4)`; the row's first word supplies the size, its x-extent the alignment.
- **Margins:** `min(x0)` / `max(x1)` on a dense page. If the text frame's centre is offset from the page centre, the margins are asymmetric — mirror them (e.g. left 3.0 / right 2.5 cm) rather than “fixing” them to symmetric.
- **Line pitch:** histogram of `top` differences between consecutive body words; use the modal value as the fixed spacing (`23.4` pt → `WD_LINE_SPACING.EXACTLY`).
- **Table style:** `page.rects` → `non_stroking_color` plus height finds the black header band (25–30 pt) and the `#F2F2F2` body rows; `page.chars` inside the band gives the header text colour (white).
- **Footer:** the single short word near `y≈775` gives the footer distance and digit size.
- **Figures/equations:** `page.images` bboxes give width, centring (compare bbox centre with page centre) and whether equations carry a number.

## Layout defects these probes catch on the rebuilt file

- **Split table:** collect distinct black header bands per page (`rects` filled black, `height < 45`, `width > 40`); rows continuing on the next page appear without a band.
- **Caption detached from its figure:** look for 12 pt words within ~45 pt below each image bbox; nothing there means the caption flowed to the next page.
- **TOC drift:** regex `(\d{1,2})\.{5,}` over the TOC page text and compare that list, in order, with the mapped heading pages.
- **Keep-together gaps:** per-page `max(bottom)` excluding the footer strip; a page ending above ~620 pt on a 842 pt sheet has a table or figure that jumped, worth one look.
- **Cell overflow:** pairwise bbox intersection of same-size words (e.g. all 13 pt words) — an overlap means a cell's text spills into its neighbour, not that the text is merely tight.

## Stale exports

- Re-export the PDF after every DOCX/PPTX save. A PDF that predates a whole added section is indistinguishable from a current one until a reviewer notices the missing section.
