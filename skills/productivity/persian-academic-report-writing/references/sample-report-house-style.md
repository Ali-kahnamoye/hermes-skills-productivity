# Sample-report house style — build notes and pitfalls

Measured from the user's `گزارش_تمرین_یادگیری_ماشین_اصلاح_شده-9.pdf` (A4, 19 pp, produced by LibreOffice from a Word file). The rebuilt QT-TDM report lives at `report/QT-TDM_Report_FA_v2.docx` + `.pdf`.

## Measured numbers

- Page 595 × 842 pt; text frame x 85 → 524.5 pt (left 3.0 cm, right 2.5 cm), top 71 pt, body bottom ~771 pt, page number baseline ~775 pt.
- Fonts: `Vazirmatn-Regular` 10 pt (body, 8 081 chars measured), 12 pt (captions, 13 pt in tables), `Vazirmatn-Bold` 16 pt headings, 13 pt table headers/cover labels, `TimesNewRomanPSMT` 12 pt for Latin runs inside body text, 11 pt for the English title line on the cover.
- Body line pitch 23.4–24.4 pt → `line_spacing = Pt(23.5)` with `WD_LINE_SPACING.EXACTLY`. Setting `line_spacing = 2.0` instead gives 31 pt lines whenever a 12 pt Latin run appears, because Word takes the tallest run in the line.
- Table header band 25–30 pt tall, cells 13 pt, body rows 30 pt, alternating `#F2F2F2`.
- TOC entry pitch 28.4 pt in the sample (double-spaced); 24 pt exact fits 54 entries in 2 pages.

## python-docx pitfalls (each one cost a render cycle)

1. **Persian bold needs `w:bCs`.** `run.bold = True` only writes `w:b`; complex-script runs stay regular. Append `<w:bCs/>` next to it.
2. **`w:bidi` on the paragraph + `w:rtl` on Persian runs**, plus `w:lang w:bidi="fa-IR"`. Right alignment alone is not bidi.
3. **Runs need `w:rFonts` with `w:cs` = Persian font and `w:szCs` = Persian size**, while `w:ascii/w:hAnsi` stay Times and `w:sz` is the Latin size. That is how one run renders 10 pt Persian next to 12 pt Latin.
4. **TOC dot leaders**: put `title + "\t" + number` in a bidi paragraph and add the tab stop at `Cm(text_width - 1.0)` with `WD_TAB_ALIGNMENT.RIGHT` and `WD_TAB_LEADER.DOTS`. A stop at exactly the text width, or `LEFT` alignment, makes every 2-digit number wrap onto its own line (54 entries exploded from 2 to 4 TOC pages).
5. **Keep tables on one page**: `w:cantSplit` on every row, `w:tblHeader` on row 1, and `keep_with_next` on the paragraphs of every row but the last. Tables then jump whole to the next page instead of splitting.
6. **Normalise OOXML child order before saving.** Hand-appended `w:bidi`, `w:bCs`, `w:bidiVisual`, `w:tblBorders`, `w:shd`, `w:lang`, `w:rtl` land at the end of their parent, which is schema-invalid (Word can reject the file). Sort children of `w:pPr`, `w:rPr`, `w:tblPr`, `w:tcPr`, `w:trPr` by the schema sequence right before `doc.save()`.
7. **Two-pass TOC**: build with a placeholder page number, render with LibreOffice, map each heading to its page, rebuild. Verify stability by re-mapping the second render — zero changes means the numbers are right. Map headings from 16 pt bold lines: the numbering token appears in the PDF as `.۲-۱` (dot first) and the words are reversed, so match `line.startswith("."+number)`, strip U+200C before comparing, and skip TOC pages.
8. **LibreOffice prints the `PAGE` field with Latin digits** no matter what `w:lang`/field switch is used; the sample itself shows Latin digits, so this matches the house style (unlike the earlier B Nazanin report, where Persian digits required stamping — see `rendering-and-page-numbers.md`).
9. Cover uses `different_first_page_header_footer = True` so page 1 carries no number while numbering still counts it.
10. `footer_distance = Cm(2.0)` puts the page number at y≈776 pt, matching the sample; 1.2 cm puts it at 809 pt, too close to the paper edge.
11. **Keep a figure with its caption.** `keep_with_next` has to sit on the paragraph that holds the picture, not only on the caption paragraph; otherwise LibreOffice leaves the image at the bottom of page N and pushes its «شکل ۱.» caption to N+1 — a defect no font check will reveal, only a caption-below-image probe or the page itself.

## RTL alignment trap that breaks every heading

`w:jc="right"` inside a `w:bidi` paragraph makes **LibreOffice render the line left-aligned** (it maps Word's physical "right" to logical "end", and end = left in RTL). Word itself aligns it right, so the DOCX looks fine there and only the export is wrong. Always emit `w:jc="start"` for right-aligned RTL paragraphs; it is correct in both. Symptom: headings hug x≈85 pt while body text spans the full 85–524 pt width.

Heading numbering such as «۷-۲.» always displays as «۲-۷.» with the digits swapped (UBA splits the two Arabic-number runs at the hyphen). The sample PDF does exactly the same, so it is house style, not a bug — only change it if the user explicitly asks for `۷-۲` order, and then wrap the number in an LTR isolate.

## Code / shell blocks

Command lines must **not** be body paragraphs: justified RTL text stretches them to 300 pt gaps between words. Emit each line as its own LTR paragraph (`w:jc="left"`, no `w:bidi`), monospace 9 pt (`Consolas`), `line_spacing` exact 13 pt, 0.3 cm left indent, `w:shd` fill `F5F5F5`; keep Persian comments (`# …`) inside the same LTR paragraph — the RTL run still shapes correctly. Long commands wrap at spaces, which is fine.

## Clickable / updatable TOC

1. Give every heading a real `Heading 1`/`Heading 2` style (redefine the style to Vazirmatn 16 pt bold, black, `jc=start`) — this also makes LibreOffice export a PDF outline.
2. Add `<w:bookmarkStart w:name="_Toc_001">` at each heading and wrap every TOC line in `<w:hyperlink w:anchor="_Toc_001" w:history="1">`.
3. Wrap all generated entries in a `TOC \o "1-2" \h \z \u` field (begin / instrText / separate … end) so Word can refresh it with F9 while the cached result keeps the exported PDF correct. LibreOffice keeps the cached text on export.
4. Verify: read each page's `/Annots`, resolve `/Dest[0]` to a page index, and compare with the page map — 54/54 must match.

## Lists of tables and figures, and keeping page numbers honest

- Build them exactly like the TOC (10 pt, dot leaders, page number at the left margin, hyperlink to the caption) and give every caption its own bookmark (`_tab_01`, `_fig_01`).
- **Shorten the entry text** (`caption.split("(")[0]`, truncate at ~62 chars) or the long caption wraps and the number lands on a line of its own; keep the **full** caption as the lookup key into the page map, otherwise every entry renders `0`.
- Start the lists on a fresh page (`WD_BREAK.PAGE` before the first heading) — otherwise the heading is orphaned at the bottom of the TOC page.
- **The bookmark is ground truth, the map is not.** After exporting, read each `/Link` annotation's `/Dest[0]`, resolve it to a page index, and compare with the map used for the text: any mismatch means the TOC prints a wrong number (this is how four appendix entries drifted). Rewrite the map from the link targets, rebuild, re-export, and require zero mismatches.
- `map_pages2.py`-style helpers must take the PDF path as an argument. A hard-coded path silently maps the *previous* build and produces an off-by-N TOC that still looks plausible.

## Improving an existing deck without touching it

- Copy the `.pptx`, edit the copy with python-pptx; never regenerate from a generator script that has drifted from the delivered file (the stored `build_pptx.py` still carries text that the shipped deck no longer has).
- Page-number boxes: delete every existing one by geometry (bottom-left, ≤3 Persian digits) and re-create them per slide, zero-padded (`۰۲`), skipping the cover and the final slide. The conclusion slide of a 12-slide deck has no box to update once a 13th slide is appended — it needs one created.
- Numerals: replace both whole-run matches (`"24" → "۲۴"`) and substrings (`"در برابر 20+" → "در برابر ۲۰+"`); a single pass over runs misses labels that share a run with Persian text.
- Add facts with a source: the deck gained a strip «۹۲٪ پارامتر کمتر · ۸۵٪ افق کوتاهتر · ۹ گام برنامه‌ریزی به‌جای ۲۰+» straight from the paper's Table V and §V, plus a closing references slide (IEEE citation, arXiv, repo).

## Rebuilding the QT-TDM report in this style

- Content was extracted from the previous DOCX into `_work/content.json` (blocks: paragraph/heading/table/image, images exported to `_work/media/`), then rebuilt by `_work/build_v3.py`; `_work/map_pages2.py` + `_work/fix_pages.py` compute the TOC map, `_work/toc_match.py` verifies all 54 numbers against the rendered PDF.
- Old cover/TOC blocks and the equation-number labels are dropped; the equations stay as centred PNG images at 9.2 cm, figures at 11.6 cm.
- Result: ~35 pages, 13 content tables, 4 figures, 10 equations, TOC on pp. 2–3 (the old cover-metadata and TOC tables are dropped, not rebuilt).
- The emblem in `arm uni sh.docx` is the same bitmap that sits on the sample's cover (228 × 344 PNG, mean pixel difference 1.5), so it is the user's real university logo — no need to question it again.
