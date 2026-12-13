#!/usr/bin/env python3
"""SEO/GEO pre-publish auditor for a Markdown or HTML draft.

Stdlib only. Reports structural signals that are objectively checkable from the
text: title/meta length, heading structure, keyword placement and density,
sentence length, links, images and alt coverage, and question-shaped headings
(GEO quotability). It cannot judge writing quality or rank anything.

Usage:
    python3 seo_audit.py draft.md --keyword "primary query"
    python3 seo_audit.py draft.md --keyword "primary query" --json
    python3 seo_audit.py page.html --keyword "primary query" --title "Title tag" \
        --meta "Meta description text"

Exit code: 0 if no FAIL, 1 if any check failed (useful in CI).
"""

import argparse
import json
import re
import sys

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
SENT_SPLIT = re.compile(r"(?<=[.!?\u061F\u06D4])\s+")


def load(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def frontmatter(text):
    meta = {}
    m = FRONTMATTER.match(text)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip().strip('"\'')
        text = text[m.end():]
    return meta, text


def strip_noise(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", text, flags=re.S | re.I)
    return text


def html_parts(text):
    title = re.search(r"<title[^>]*>(.*?)</title>", text, re.S | re.I)
    meta = re.search(
        r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', text, re.S | re.I
    ) or re.search(
        r'<meta[^>]+content=["\'](.*?)["\'][^>]+name=["\']description["\']', text, re.S | re.I
    )
    body = re.search(r"<body.*?>(.*)</body>", text, re.S | re.I)
    return (
        title.group(1).strip() if title else "",
        meta.group(1).strip() if meta else "",
        body.group(1) if body else text,
    )


def headings_and_prose(text, is_html):
    headings = []
    if is_html:
        for level, raw in re.findall(r"<h([1-6])[^>]*>(.*?)</h\1>", text, re.S | re.I):
            headings.append((int(level), re.sub(r"<[^>]+>", " ", raw).strip()))
        prose = re.sub(r"<(h[1-6]|table|ul|ol|dl|nav|footer|header)[^>]*>.*?</\1>", " ",
                       text, flags=re.S | re.I)
        prose = re.sub(r"<[^>]+>", " ", prose)
    else:
        in_code = False
        for line in text.splitlines():
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            m = re.match(r"^(#{1,6})\s+(.*)$", line)
            if m:
                headings.append((len(m.group(1)), m.group(2).strip().rstrip("#").strip()))
                continue
        prose = re.sub(r"^(#{1,6}\s+.*|>.*|\|[\s\S]*?\||[-*+]\s+.*|\d+\.\s+.*)$", " ",
                       text, flags=re.M)
        prose = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", prose)
        prose = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", prose)
    prose = re.sub(r"\s+", " ", prose).strip()
    return headings, prose


def check(rules, name, value, ok, detail, severity="fail"):
    rules.append(
        {"check": name, "value": value, "severity": severity,
         "status": "PASS" if ok else severity.upper(), "detail": detail}
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--keyword", "-k", default="")
    ap.add_argument("--title")
    ap.add_argument("--meta")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    raw = load(args.path)
    is_html = args.path.lower().endswith((".html", ".htm")) or "<html" in raw[:4000].lower()
    fm, text = frontmatter(raw)
    h_title, h_meta, body = html_parts(text) if is_html else ("", "", text)
    title = args.title or h_title or fm.get("title", "")
    meta = args.meta or h_meta or fm.get("description", "")

    body = strip_noise(body) if not is_html else body
    headings, prose = headings_and_prose(body, is_html)
    words = re.findall(r"[^\s]+\s*", prose)
    word_count = len(re.findall(r"\w+", prose)) or len(words)
    sentences = [s for s in SENT_SPLIT.split(prose) if s.strip()]
    sent_lens = [len(re.findall(r"\w+", s)) for s in sentences] or [0]
    avg_sent = round(sum(sent_lens) / len(sent_lens), 1)

    kw = args.keyword.strip()
    kw_occurrences = 0
    density = 0.0
    if kw:
        kw_occurrences = len(re.findall(re.escape(kw), prose, flags=re.I))
        density = round(100.0 * kw_occurrences / max(word_count, 1), 2)

    links_int = len(re.findall(r"\]\((?!https?:|mailto:)[^)]+\)", text))
    links_ext = len(re.findall(r"\]\(https?://[^)]+\)", text))
    if is_html:
        links_int = len(re.findall(r'href=["\'](?!https?:|mailto:|#)[^"\']+', body, flags=re.I))
        links_ext = len(re.findall(r'href=["\']https?://', body, flags=re.I))
    img_all = re.findall(r"!\[[^\]]*\]\([^)]*\)", text) if not is_html else re.findall(r"<img[^>]*>", text, flags=re.I)
    if is_html:
        img_missing_alt = [i for i in img_all if not re.search(r"alt=[\"\']?[^\"\'\s]", i, flags=re.I)]
    else:
        img_missing_alt = [i for i in img_all if re.match(r"!\[\s*\]", i)]

    q_headings = [h for _, h in headings if h.rstrip().endswith("?") or h.lower().startswith(("what", "why", "how", "when", "where", "who", "which", "can", "do", "does", "is", "should", "چرا", "چگونه", "چیست", "آیا", "چه"))]
    numbers = len(re.findall(r"\b\d[\d.,]*\s*(%|percent|ms|s|kb|mb|gb|x|users|requests|items|days|hours|USD|\$|€|تومان|درصد)?\b", prose))

    rules = []
    check(rules, "title length", f"{len(title)} chars", bool(title) and len(title) <= 60,
          "Aim for 20-60 characters; primary keyword near the front.")
    check(rules, "meta description", f"{len(meta)} chars", bool(meta) and 100 <= len(meta) <= 160,
          "Aim for 140-160 characters with one concrete benefit.", "warn")
    h1 = [h for lvl, h in headings if lvl == 1]
    check(rules, "single h1", str(len(h1)), len(h1) == 1, "Exactly one H1 per page.")
    skipped = [(a[0], b[0]) for a, b in zip(headings, headings[1:]) if b[0] - a[0] > 1]
    check(rules, "heading levels", f"{len(headings)} headings, {len(skipped)} skipped levels",
          not skipped, "Do not jump H2 -> H4; nest properly.")
    check(rules, "word count", str(word_count), word_count >= 300,
          "Under 300 words rarely covers an intent; confirm against SERP winners.", "warn")
    check(rules, "avg sentence length", f"{avg_sent} words", avg_sent <= 22,
          "Split sentences over 25 words; long ones lose scanners and chunkers.", "warn")
    if kw:
        first_block = " ".join(prose.split()[:120])
        check(rules, "keyword in title", kw, kw.lower() in title.lower(),
              "Primary keyword should appear in the title tag.")
        check(rules, "keyword in first 120 words", kw, kw.lower() in first_block.lower(),
              "Answer-first: name the primary query early.")
        check(rules, "keyword in h1", kw, any(kw.lower() in h.lower() for h in h1),
              "H1 should reflect the query without mirroring the title tag.", "warn")
        check(rules, "keyword density", f"{density}% ({kw_occurrences}x)",
              0.2 <= density <= 2.5,
              "Outside 0.2-2.5% reads as stuffing or as a missing topic signal.", "warn")
        tokens = [t for t in re.findall(r"\w+", kw.lower()) if len(t) > 2]
        head_blob = " ".join(h for _, h in headings).lower()
        covered = sum(1 for t in tokens if t in head_blob)
        check(rules, "keyword in headings",
              f"{covered}/{len(tokens)} keyword terms",
              covered >= max(1, int(round(0.6 * len(tokens)))),
              "Headings should collectively carry the query's main terms.", "warn")
    check(rules, "internal links", str(links_int), links_int >= 3,
          "3-8 internal links with descriptive anchors.", "warn")
    check(rules, "external citations", str(links_ext), links_ext >= 2,
          "Claims need primary sources, not other blogs.", "warn")
    check(rules, "images with alt", f"{len(img_all) - len(img_missing_alt)}/{len(img_all)}",
          not img_missing_alt, "Every image needs alt text describing its content.", "warn")
    check(rules, "question-shaped headings", str(len(q_headings)), len(q_headings) >= 2,
          "GEO: phrase 2+ H2s as the questions users actually ask.", "warn")
    check(rules, "concrete figures", str(numbers), numbers >= 3,
          "Numbers, versions, dates beat adjectives for both engines and readers.", "warn")

    fails = [r for r in rules if r["status"] == "FAIL"]
    warns = [r for r in rules if r["status"] == "WARN"]
    score = round(100 * sum(1 for r in rules if r["status"] == "PASS") / len(rules))

    if args.json:
        print(json.dumps({
            "path": args.path, "keyword": kw, "title": title, "meta": meta,
            "word_count": word_count, "avg_sentence_words": avg_sent,
            "headings": [{"level": l, "text": t} for l, t in headings],
            "question_headings": q_headings, "score": score,
            "fails": len(fails), "warns": len(warns), "checks": rules,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"SEO/GEO audit — {args.path}")
        print(f"  keyword={kw or '(none)'}  words={word_count}  avg sentence={avg_sent}  score={score}/100")
        for r in rules:
            mark = {"PASS": "ok  ", "WARN": "warn", "FAIL": "FAIL"}[r["status"]]
            print(f"  [{mark}] {r['check']}: {r['value']}")
            if r["status"] != "PASS":
                print(f"         -> {r['detail']}")
        if headings:
            print("  outline:")
            for lvl, h in headings:
                print(f"    {'  ' * (lvl - 1)}H{lvl} {h}")
        print(f"\n{len(fails)} fail(s), {len(warns)} warning(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
