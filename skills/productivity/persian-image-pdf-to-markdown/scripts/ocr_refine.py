#!/usr/bin/env python3
# Hybrid Persian/English OCR for image-only PDFs. Edit the 4 constants below.
# Output: OUT/<chapter>.jsonl with {chapter, page, text} (0-based page).
# Needs: pypdfium2 + PIL in the python env; tesseract with fas.traineddata and copied configs/tessconfigs.
import os, sys, glob, json, subprocess, tempfile, time, re, csv, io
from multiprocessing import Pool
import pypdfium2 as pdfium

WORK = r'C:/ProgramData/hermes/ml_chapters/work'      # folder containing ML_Chapters/<name>/.../*.pdf
TESDATA = r'C:/ProgramData/hermes/ml_chapters/tessdata'  # fas.traineddata + eng + configs + tessconfigs
TESS = r'C:/Program Files/Tesseract-OCR/tesseract.exe'
OUT = r'C:/ProgramData/hermes/ml_chapters/ocr_final'

PERSIAN_WORD = re.compile(r'[\u0621-\u064A\u0671-\u06D3\u06FA-\u06FF]{3,}')
ASCII_TOK = re.compile(r'^[A-Za-z0-9][A-Za-z0-9+\-*/^_=<>()\[\]{}.,:;!?%\'"`~|&@#\\]*$')
HAS_ALPHA = re.compile(r'[A-Za-z]')


def run_tess(img, lang):
    cmd = [TESS, img, 'stdout', '--tessdata-dir', TESDATA, '-l', lang, '--psm', '3', 'tsv']
    return subprocess.run(cmd, capture_output=True, timeout=240).stdout.decode('utf-8', 'replace')


def parse_tsv(txt):
    out = []
    for r in csv.reader(io.StringIO(txt), delimiter='\t', quoting=csv.QUOTE_NONE):
        if len(r) < 12 or r[0] != '5':
            continue
        w = (r[11] if len(r) == 12 else '\t'.join(r[11:])).strip()
        if not w:
            continue
        try:
            conf = float(r[10])
        except Exception:
            conf = 0.0
        out.append({'block': r[2], 'par': r[3], 'line': r[4], 'left': int(r[6]), 'top': int(r[7]),
                    'width': int(r[8]), 'height': int(r[9]), 'conf': conf, 'text': w})
    return out


def group_lines(words):
    lines, order = {}, []
    for w in words:
        k = (w['block'], w['par'], w['line'])
        if k not in lines:
            lines[k] = {'words': [], 'conf': [], 'top': 10**9, 'bottom': 0, 'block': w['block'], 'par': w['par']}
            order.append(k)
        d = lines[k]
        d['words'].append(w['text']); d['conf'].append(w['conf'])
        d['top'] = min(d['top'], w['top']); d['bottom'] = max(d['bottom'], w['top'] + w['height'])
    res = []
    for k in order:
        d = lines[k]
        d['text'] = ' '.join(d['words'])
        res.append(d)
    return res


def persian_words_count(s):
    return len(PERSIAN_WORD.findall(s.replace('\u200c', ' ')))


def ocr_page(args):
    chap, path, idx = args
    try:
        pdf = pdfium.PdfDocument(path)
        img = pdf[idx].render(scale=3.0).to_pil()
        tmp = tempfile.mktemp(suffix='.png', dir=tempfile.gettempdir())
        img.save(tmp, format='PNG')
        fas_txt = run_tess(tmp, 'fas')
        eng_txt = run_tess(tmp, 'eng')
        os.unlink(tmp)
    except Exception as e:
        return {'chapter': chap, 'page': idx, 'error': f'{type(e).__name__}: {e}'}

    fas_lines = group_lines(parse_tsv(fas_txt))
    eng_words = [w for w in parse_tsv(eng_txt) if w['conf'] >= 85 and ASCII_TOK.match(w['text']) and (len(w['text']) >= 2 or w['text'].isdigit())]
    eng_lines = group_lines(eng_words)
    for el in eng_lines:
        el['words'] = [w for w in el['words'] if HAS_ALPHA.search(w) or len(w) >= 3]
        el['text'] = ' '.join(el['words']).strip()
    eng_lines = [e for e in eng_lines if e['text']]

    used, out_lines = set(), []
    for fl in fas_lines:
        text = fl['text'].strip()
        if not text:
            continue
        matched = None
        if persian_words_count(text) == 0:
            best = 0
            for i, el in enumerate(eng_lines):
                ov = min(fl['bottom'], el['bottom']) - max(fl['top'], el['top'])
                h = min(fl['bottom'] - fl['top'], el['bottom'] - el['top']) or 1
                if ov > 0.4 * h and ov > best:
                    best, matched = ov, i
        if matched is not None:
            out_lines.append([fl['block'], eng_lines[matched]['text']])
            used.add(matched)
        else:
            out_lines.append([fl['block'], text])

    parts, prev_block = [], None
    for b, t in out_lines:
        if prev_block is not None and b != prev_block:
            parts.append('')
        parts.append(t)
        prev_block = b
    body = '\n'.join(parts)

    low = body.lower()
    extras = []
    for i, el in enumerate(eng_lines):
        if i in used:
            continue
        t = el['text']
        if len(t) < 3 or t.lower() in low:
            continue
        if not any(len(w) >= 3 and HAS_ALPHA.search(w) for w in t.split()):
            continue
        if t not in extras:
            extras.append(t)
    if extras:
        body += '\n\nEnglish terms: ' + ' | '.join(extras)
    return {'chapter': chap, 'page': idx, 'text': body}


def chapter_files():
    res = {}
    for d in sorted(glob.glob(os.path.join(WORK, 'ML_Chapters', '*'))):
        pdfs = glob.glob(os.path.join(d, '*', '*.pdf'))
        if pdfs:
            res[os.path.basename(d)] = pdfs[0]
    return res


def main():
    os.makedirs(OUT, exist_ok=True)
    chaps = chapter_files()
    only = sys.argv[1:] if len(sys.argv) > 1 else list(chaps)
    for chap in only:
        path = chaps[chap]
        outfile = os.path.join(OUT, f'{chap}.jsonl')
        done = set()
        if os.path.exists(outfile):
            for line in open(outfile, encoding='utf-8'):
                try:
                    done.add(json.loads(line)['page'])
                except Exception:
                    pass
        n = len(pdfium.PdfDocument(path))
        todo = [(chap, path, i) for i in range(n) if i not in done]
        if not todo:
            print(f'{chap}: complete {n}', flush=True); continue
        t0 = time.time()
        with Pool(processes=8) as pool, open(outfile, 'a', encoding='utf-8') as f:
            got = 0
            for res in pool.imap_unordered(ocr_page, todo, chunksize=1):
                f.write(json.dumps(res, ensure_ascii=False) + '\n')
                got += 1
                if got % 10 == 0:
                    f.flush(); print(f'  {chap}: {got}/{len(todo)} {time.time()-t0:.0f}s', flush=True)
        print(f'{chap}: finished {n} in {time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
