---
name: persian-image-pdf-to-markdown
description: Use when image-only (Persian) PDFs need md/txt.
tags: [ocr, pdf, persian, tesseract, markdown]
---

# Image-only PDFs -> Markdown/TXT (Persian + English terms)

Use when a PDF has **no text layer** (scanned/exported slides, e.g. "ML Notes" app PDFs) and the user wants `.md`/`.txt` for cheaper LLM input. Verified on 10 Persian ML chapter PDFs (579 pages, 1100-px-wide bitmaps).

## 1. Detect the real situation first
- `pdftotext -l 2 file.pdf -` prints only `\f` -> no text layer.
- `pypdf`: each page content is `q 825 0 0 534 0 0 cm /Im0 Do Q` with a single Flate image (e.g. 1100x712). Page sizes vary per page (825pt wide) - do not assume A4.
- Do NOT render above the embedded bitmap width; 1100 px -> render `scale=3` (2475 px) is enough for Tesseract; upscaling from native adds nothing.

## 2. Engine choice (measured, do not re-litigate)
- **Tesseract 5.4** with `fas` (tessdata_best) + a separate `eng` pass: ~1.7 s/page at 2475 px with 8 workers; ~90% Persian word accuracy.
- EasyOCR `['fa','en']` (arabic_g1, 190 MB model): **45 s/page on CPU** and worse (drops words, splits bidi lines, Arabic ي/ك forms). Skip it.
- Windows OCR has no `fa` recognizer. `tessdata` shipped only `eng` -> download `fas.traineddata`:
  `curl -L -o <tessdata>/fas.traineddata https://github.com/tesseract-ocr/tessdata_best/raw/main/fas.traineddata`

## 3. Tesseract pitfalls
- If you pass `--tessdata-dir <custom>`, **copy the installed `configs/` and `tessconfigs/` folders into it**, else `tsv` config fails with `Can't open tsv` and you silently get plain text.
- **RTL word/line boxes in TSV are unusable** (left/width cover a few chars) - never crop Persian lines for a second pass. Only `top/bottom` are reliable.
- `-l fas` garbles inline English into Arabic letters (`Machine Learning (ML)` -> `09 ۱۷3۱۱۵...`). `-l fas+eng` or `eng+fas` inserts Latin garbage into Persian lines. Fix = hybrid pass (step 4).
- `--psm 3` is good; scale 4 vs 3 gave no gain.

## 4. Hybrid English recovery (per page, same rendered PNG)
1. Run `fas` TSV and `eng` TSV.
2. From the `eng` pass keep word rows with `conf >= 85` and ASCII tokens - real English words sit at 86-96, Persian-as-Latin noise stays under ~80.
3. Group `eng` words by line, join left-to-right.
4. For each `fas` line with **zero Persian words >= 3 letters** (strip ZWNJ before regex `[\u0621-\u064A]{3,}`), if an `eng` line overlaps it vertically (>40% height), replace the line with the English phrase.
5. Append remaining `eng` phrases not present in the page text as `English terms: a | b`. In post-processing drop single tokens <5 chars that are lowercase (`gle`), keep acronyms (`SVM`, `PCA`) and capitalised words (`Task`).

## 5. Parallel pipeline
- `pypdfium2` render -> temp PNG -> `subprocess` tesseract twice -> JSONL `{chapter,page,text}` per chapter, appended with resume-by-page support (`done` set from existing JSONL).
- 8 worker processes on this 24-thread laptop: 68 pages / 55 s.
- Assemble MD with `## صفحهٔ N` headings per page, blank line between Tesseract blocks; TXT = same without markdown. Combine all chapters into one `.md` + `.txt` with a TOC.
- Typical yield: 579 pages -> ~400k chars (~100-130k tokens), ~670 KB vs 81 MB of PDFs.

## 6. Honest limits to state in README
- Formulas, equations and diagrams are lost (garbled lines / stray numbers); point to the original PDF.
- Persian OCR error ~5-10%: systematic ن/ت and ی/ک substitution in dotted letters. Do NOT run blind dictionary correction - real words like `تمایزی` would be corrupted.
- Keep `منبع: اسلاید ...` lines (provenance) unless the user asks for minimal text.

## 7. When the source is an exam/question sheet (answer it from the notes)
- Tesseract on a 1-2 page question PDF is often enough to read the questions (2.2x render, `-l fas --psm 3`); the bidi order is jumbled, so reconstruct intent from keywords (`رگرسیون`, `دسته‌بندی`, `XOR`, `نرخ یادگیری`, `مولد`). If vision_analyze is rate-limited (503), do not stall on it - OCR plus the notes is enough to answer.
- Ground every answer in the converted chapter files, not general knowledge: grep `ML_Chapters_Text/ML_*.md` for the topic keyword, read the matching section, and reuse the notes' own Persian terminology (e.g. `تفکیک‌کننده` / `مولد` / `تمایزی`, `خطی جدایی‌پذیر نیست`, `واگرایی`, `کانتورهای کشیده و باریک`).
- For an `English terms:` list, only keep what appears in the notes (XOR, Discriminative, Generative, ...); do not introduce terms the converted files do not contain.
- Then format the answer set as a deliverable document (see below) rather than a long chat reply when the user asks for a PDF.

## Scripts
- `scripts/ocr_refine.py` - the per-page hybrid OCR worker pool (edit WORK/TESDATA/OUT constants at the top).
- `scripts/build_persian_pdf.py` - builds a Persian RTL A4 answer PDF (HTML + inline SVG figures -> Chrome `--headless=new --print-to-pdf`); edit the ANSWERS list and FIGURES dict.
- `scripts/ocr_tess.py` - fast single-pass fas-only version (fallback).

## 8. Deliverable format: Persian RTL answer PDF
Use when the user asks for the answers «روی یک pdf با rtl» - and draw a figure for any question that needs a shape (`شکل رسم کن`).
1. Write one HTML file: `<html dir="rtl" lang="fa">`, `@page { size: A4; margin: 16mm 14mm; }`, body `font-family: Vazirmatn` (installed at `%LOCALAPPDATA%\Microsoft\Windows\Fonts\Vazirmatn-*.ttf`; embed as base64 `@font-face` so Chrome does not depend on fontconfig), `line-height: 1.9`.
2. Wrap every Latin/formula island in `<span class="en">` with `direction: ltr; unicode-bidi: isolate` (add U+2066/U+2069 around the content in post-processing) - otherwise formulas like `P(X,Y) = P(Y)·P(X|Y)` are reordered inside the Persian sentence.
3. Draw figures as inline SVG with Persian labels (`direction="rtl"` on the `<text>`); math curves can be generated inline (e.g. 5 concentric rotated ellipses for contour plots, zigzag path for divergence, decaying curve for a good learning rate). Keep them schematic and label them as such.
4. Print: `chrome.exe --headless=new --disable-gpu --no-pdf-header-footer --no-sandbox --print-to-pdf=<out.pdf> file:///<html>`.
5. Verify: PyMuPDF text extraction comes back in VISUAL (reversed) order for RTL PDFs - that is not a rendering bug; check direction by rendering a page and running Tesseract on it (recognized Persian = correct), and check figures by colour-pixel counts per page. Chrome PDF text order itself is not repairable via bidi controls.
6. Keep the same final answer short in chat: what the PDF contains, which figures were drawn, and MEDIA: path.
