#!/usr/bin/env python3
"""Render a .pptx to a rough HTML preview (no PowerPoint/LibreOffice needed).

Usage: python preview_html.py deck.pptx out.html
Text is drawn with the deck's own font names; if those fonts are installed the
browser shapes Persian correctly, so this is a usable visual check.
"""
import base64
import html
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

PX = 96.0  # px per inch
W, H = 13.3333, 7.5


def emu(v):
    return 0.0 if v is None else v / 914400.0


def color_of(node, default="#ffffff"):
    """node may be a run property node or a solidFill element itself."""
    if node is None:
        return default
    fill = node if node.tag == qn("a:solidFill") else node.find(qn("a:solidFill"))
    if fill is None:
        return default
    for child in fill:
        tag = child.tag.split("}")[-1]
        if tag == "srgbClr":
            return "#" + child.get("val")
        if tag == "schemeClr":
            val = child.get("val")
            if val in ("bg1", "lt1"):
                return "#ffffff"
            if val in ("tx1", "dk1"):
                return "#000000"
            return "#4472C4"
        if tag == "prstClr":
            return {"white": "#ffffff", "black": "#000000"}.get(child.get("val"), "#ffffff")
    return default


def shape_css(sh):
    css = [
        "position:absolute",
        "left:%.2fpx" % (emu(sh.left) * PX),
        "top:%.2fpx" % (emu(sh.top) * PX),
        "width:%.2fpx" % (emu(sh.width) * PX),
        "height:%.2fpx" % (emu(sh.height) * PX),
    ]
    if getattr(sh, "rotation", 0):
        css.append("transform:rotate(%.1fdeg)" % sh.rotation)
    return ";".join(css) + ";"


def para_html(p, base_size=18):
    pPr = p._p.find(qn("a:pPr"))
    algn = {"l": "left", "r": "right", "ctr": "center", "just": "justify", "dist": "justify"}
    align = algn.get(pPr.get("algn") if pPr is not None else None, "right")
    rtl = (pPr is None) or pPr.get("rtl") in (None, "1")
    ls = 1.0
    if pPr is not None:
        ln = pPr.find(qn("a:lnSpc"))
        if ln is not None:
            pct = ln.find(qn("a:spcPct"))
            if pct is not None:
                ls = int(pct.get("val")) / 100000.0
    runs = []
    for r in p.runs:
        rPr = r._r.find(qn("a:rPr"))
        sz = int(rPr.get("sz")) / 100.0 if rPr is not None and rPr.get("sz") else base_size
        bold = rPr is not None and rPr.get("b") == "1"
        cs = rPr.find(qn("a:cs")) if rPr is not None else None
        font = cs.get("typeface") if cs is not None else "B Nazanin"
        col = color_of(rPr)
        style = "font-size:%.2fpx;font-family:'%s';color:%s;%s" % (
            sz * PX / 72.0, font, col, "font-weight:700;" if bold else "")
        runs.append('<span style="%s">%s</span>' % (style, html.escape(r.text)))
    if not runs:
        return '<div style="height:%.1fpx"></div>' % (base_size * PX / 72.0)
    return '<div style="direction:%s;text-align:%s;line-height:%.2f;margin:0">%s</div>' % (
        "rtl" if rtl else "ltr", align, ls, "".join(runs))


def render_shape(sh, out):
    if not hasattr(sh._element, "spPr"):
        return  # OLE/graphic frames (stale chart objects) are not rendered
    if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
        try:
            blob = sh.image.blob
            mime = sh.image.content_type or "image/png"
        except Exception:
            return
        b64 = base64.b64encode(blob).decode()
        out.append('<img style="%s;object-fit:fill" src="data:%s;base64,%s">'
                   % (shape_css(sh), mime, b64))
        return
    fill = ""
    line = ""
    try:
        sf = sh._element.spPr.find(qn("a:solidFill"))
        if sf is not None:  # noFill / background fill must stay transparent
            fill = "background:%s;" % color_of(sf)
    except Exception:
        pass
    try:
        ln = sh._element.spPr.find(qn("a:ln"))
        if ln is not None and ln.find(qn("a:solidFill")) is not None:
            line = "border:1px solid %s;" % color_of(ln)
    except Exception:
        pass
    radius = ""
    if sh._element.spPr.find(qn("a:prstGeom")) is not None:
        prst = sh._element.spPr.find(qn("a:prstGeom")).get("prst")
        if prst == "roundRect":
            radius = "border-radius:14px;"
    body = ""
    if sh.has_text_frame and sh.text_frame.text.strip():
        anchor = sh.text_frame._txBody.find(qn("a:bodyPr")).get("anchor", "t")
        justify = {"ctr": "center", "b": "flex-end"}.get(anchor, "flex-start")
        inner = "".join(para_html(p) for p in sh.text_frame.paragraphs)
        body = ('<div style="display:flex;flex-direction:column;justify-content:%s;'
                'height:100%%;padding:2px 6px;box-sizing:border-box">%s</div>'
                % (justify, inner))
    if not fill and not line and not body:
        return
    out.append('<div style="%s%s%s%s">%s</div>' % (shape_css(sh), fill, line, radius, body))


def main(path, out_path):
    prs = Presentation(path)
    out = ['<html><head><meta charset="utf-8"><style>'
           'body{margin:0;background:#222;font-family:"B Nazanin",sans-serif}'
           '.slide{position:relative;width:%.0fpx;height:%.0fpx;background:#000;'
           'overflow:hidden;margin:0 0 14px 0}</style></head><body>'
           % (W * PX, H * PX)]
    masters = list(prs.slide_masters)
    for i, s in enumerate(prs.slides, 1):
        out.append('<div class="slide" id="slide%d">' % i)
        for m in masters:
            for sh in m.shapes:
                render_shape(sh, out)
            break
        for sh in s.shapes:
            render_shape(sh, out)
        out.append("</div>")
    out.append("</body></html>")
    open(out_path, "w", encoding="utf-8").write("\n".join(out))
    print(out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
