#!/usr/bin/env python3
"""Sanity-check a .pptx layout: bounds + unexpected overlaps.

Usage: python check_layout.py deck.pptx [--json]
Exit code 1 when a hard problem (shape outside the slide) is found.
"""
import json
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

W, H = 13.3333, 7.5
TOL = 0.06          # shapes may bleed slightly past the edge
TEXT_TOL = 0.02     # ignore hairline touching


def rect(sh):
    return (sh.left / 914400, sh.top / 914400,
            sh.width / 914400, sh.height / 914400)


def inside(inner, outer, tol=0.02):
    ix, iy, iw, ih = inner
    ox, oy, ow, oh = outer
    return (ix >= ox - tol and iy >= oy - tol
            and ix + iw <= ox + ow + tol and iy + ih <= oy + oh + tol)


def inter(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    x = max(ax, bx)
    y = max(ay, by)
    r = min(ax + aw, bx + bw)
    btm = min(ay + ah, by + bh)
    if r <= x or btm <= y:
        return 0.0
    return (r - x) * (btm - y)


def main(path):
    prs = Presentation(path)
    problems, warnings = [], []
    for i, s in enumerate(prs.slides, 1):
        items = []
        for sh in s.shapes:
            if sh.left is None or sh.width is None:
                continue
            r = rect(sh)
            kind = "text" if (sh.has_text_frame and sh.text_frame.text.strip()) else \
                   ("picture" if sh.shape_type == MSO_SHAPE_TYPE.PICTURE else "shape")
            items.append((kind, r, sh.name, sh.text_frame.text[:40] if sh.has_text_frame else ""))
            if r[0] < -TOL or r[1] < -TOL or r[0] + r[2] > W + TOL or r[1] + r[3] > H + TOL:
                problems.append(f"slide {i}: {sh.name} outside slide bounds {tuple(round(v,2) for v in r)}")
        texts = [it for it in items if it[0] == "text"]
        for a in range(len(texts)):
            for b in range(a + 1, len(texts)):
                area = inter(texts[a][1], texts[b][1])
                if area > TEXT_TOL:
                    warnings.append(
                        f"slide {i}: text boxes overlap ({texts[a][2]} / {texts[b][2]}) area={area:.2f}in2")
        containers = [it for it in items if it[0] != "picture"]
        for t in texts:
            for p in [it for it in items if it[0] == "picture"]:
                # an icon sitting inside its own card is intentional
                if any(inside(p[1], c[1]) for c in containers):
                    continue
                area = inter(t[1], p[1])
                if area > TEXT_TOL:
                    warnings.append(
                        f"slide {i}: text {t[2]} overlaps picture {p[2]} area={area:.2f}in2")
    out = {"slides": len(prs.slides), "problems": problems, "warnings": warnings}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
