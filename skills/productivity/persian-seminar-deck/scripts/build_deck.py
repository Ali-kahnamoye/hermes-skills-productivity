#!/usr/bin/env python3
"""Build a Persian academic seminar deck in the <template-id> template.

Usage:  python build_deck.py spec.json out.pptx [--template TEMPLATE.pptx]

The template carries the master design (black base, cyan "data wave"
picture, university logo top-right). Every slide is built with explicit
coordinates so the result matches the reference deck.
"""
import json
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt, Emu
from pptx.oxml.ns import qn
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE

# ---------------------------------------------------------------- geometry (inches)
TITLE = (1.928, 0.605, 9.664, 0.583)
PGNUM = (12.139, 6.578, 0.50, 0.438)
BODY_R = (6.850, 1.600, 4.450, 2.900)
FIG_L = (1.530, 0.660, 4.800, 5.100)
WIDE_TXT = (4.148, 1.644, 7.214, 1.500)
WIDE_FIG = (2.024, 3.537, 9.338, 2.009)
CARD_W, CARD_H, CARD_Y, CARD_GAP = 2.463, 2.765, 1.692, 0.950
FRAME = (1.350, 1.520, 5.270, 3.005)
COL_L = (2.190, 1.597, 3.972, 3.875)
COL_R = (7.190, 1.597, 4.028, 3.875)
CLOSE_TITLE = (5.106, 2.507, 3.027, 0.583)
CLOSE_NOTE = (4.132, 3.256, 5.089, 0.404)
CLOSE_MAIL = (4.546, 3.696, 4.220, 0.370)
COVER_TITLE = (1.623, 1.318, 10.043, 1.031)
COVER_EN = (1.645, 2.646, 10.000, 0.704)
COVER_ID = (5.146, 3.794, 2.998, 2.289)

WHITE = "FFFFFF"
MUTED = "BFBFBF"
BORDER = "135E83"
TITR, NAZANIN, LATIN_FONT = "B Titr", "B Nazanin", "Times New Roman"

FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"


def fa_num(n):
    return "".join(FA_DIGITS[int(c)] if c.isdigit() else c for c in str(n))


FONT_DIRS = [
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
    "C:/Windows/Fonts",
]


def font_path(*names):
    for d in FONT_DIRS:
        for name in names:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return p
    return None


def measure_in(text, pt, path):
    """Approximate line width in inches (isolated forms over-estimate: safe)."""
    from PIL import ImageFont
    f = ImageFont.truetype(path, max(8, int(round(pt * 96 / 72))))
    return f.getlength(text) / 96.0


def title_size(text, base=28, max_w=9.30, minimum=20):
    """Shrink a Persian title until it fits one line of the 9.66in box."""
    path = font_path("BTitrBold.ttf", "B Titr.ttf", "B-TITR.TTF")
    if not path:
        return base
    size = base
    while size > minimum and measure_in(text, size, path) > max_w:
        size -= 1
    return size


# ---------------------------------------------------------------- text helpers
def _run_fmt(run, size=None, bold=False, color=WHITE, cs=NAZANIN,
             latin=LATIN_FONT, lang="fa-IR"):
    rPr = run._r.get_or_add_rPr()
    rPr.set("lang", lang)
    if size is not None:
        run.font.size = Pt(size)
    if bold:
        run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(color)
    run.font.name = latin  # a:latin
    # formatter ignores a:cs -> insert it explicitly, before sym/hlink/rtl
    old = rPr.find(qn("a:cs"))
    if old is not None:
        rPr.remove(old)
    cs_el = rPr.makeelement(qn("a:cs"), {"typeface": cs, "charset": "-78"})
    rPr.insert_element_before(
        cs_el, "a:sym", "a:hlinkClick", "a:hlinkMouseOver", "a:rtl", "a:extLst"
    )
    return run


def _para_fmt(p, align="r", rtl=True, line_spacing=1.25, space_before=0,
              space_after=0):
    pPr = p._p.get_or_add_pPr()
    p.alignment = {"r": PP_ALIGN.RIGHT, "l": PP_ALIGN.LEFT,
                   "c": PP_ALIGN.CENTER, "j": PP_ALIGN.JUSTIFY}[align]
    pPr.set("rtl", "1" if rtl else "0")
    if line_spacing:
        p.line_spacing = line_spacing
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    return p


def _body_pr(tf, anchor=None, wrap=True, autofit=True, rtl_col=True,
             margins=(0.10, 0.05, 0.10, 0.05)):
    bp = tf._txBody.find(qn("a:bodyPr"))
    if bp is None:
        bp = tf._txBody.makeelement(qn("a:bodyPr"))
        tf._txBody.insert(0, bp)
    bp.set("wrap", "square" if wrap else "none")
    bp.set("rtlCol", "1" if rtl_col else "0")
    if anchor:
        bp.set("anchor", {"t": "t", "m": "ctr", "b": "b"}[anchor])
    for tag in ("a:spAutoFit", "a:normAutofit", "a:noAutofit"):
        for el in bp.findall(qn(tag)):
            bp.remove(el)
    if autofit:
        bp.append(bp.makeelement(qn("a:spAutoFit"), {}))
    l, t, r, b = margins
    bp.set("lIns", str(int(l * 914400)))
    bp.set("tIns", str(int(t * 914400)))
    bp.set("rIns", str(int(r * 914400)))
    bp.set("bIns", str(int(b * 914400)))


def add_text(slide, box, paras, size=20, align="r", anchor="t", wrap=True,
             color=WHITE, bold=False, cs=NAZANIN, line_spacing=1.25,
             autofit=True, margins=(0.10, 0.05, 0.10, 0.05)):
    """paras: list of str | dict(text,size,bold,color,align,cs,blank,spacing)."""
    x, y, w, h = box
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    _body_pr(tf, anchor=anchor, wrap=wrap, autofit=autofit, margins=margins)
    first = True
    for item in paras:
        d = {"text": item} if isinstance(item, str) else dict(item)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        _para_fmt(p, align=d.get("align", align), rtl=True,
                  line_spacing=d.get("spacing", line_spacing))
        if d.get("blank"):
            continue
        runs = d.get("runs")
        if runs is None:
            runs = [{"text": d.get("text", ""), "bold": d.get("bold", bold),
                     "size": d.get("size", size), "color": d.get("color", color),
                     "cs": d.get("cs", cs)}]
        for rd in runs:
            r = p.add_run()
            r.text = rd.get("text", "")
            _run_fmt(r, size=rd.get("size", d.get("size", size)),
                     bold=rd.get("bold", d.get("bold", bold)),
                     color=rd.get("color", d.get("color", color)),
                     cs=rd.get("cs", d.get("cs", cs)))
    return tb


def fit_image(slide, path, box):
    """Insert a picture inside box, preserving aspect ratio, top-left anchored."""
    from PIL import Image
    bx, by, bw, bh = box
    iw, ih = Image.open(path).size
    scale = min(bw / iw, bh / ih)
    w, h = iw * scale, ih * scale
    x, y = bx + (bw - w) / 2, by + (bh - h) / 2
    return slide.shapes.add_picture(path, Inches(x), Inches(y),
                                    Inches(w), Inches(h))


def _glow(shape):
    spPr = shape._element.spPr
    # keep schema order: after ln, before scene3d
    xml = (
        '<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:glow rad="101600"><a:schemeClr val="accent1">'
        '<a:satMod val="175000"/><a:alpha val="40000"/></a:schemeClr></a:glow>'
        "</a:effectLst>"
    )
    from lxml import etree
    el = etree.fromstring(xml)
    for old in spPr.findall(qn("a:effectLst")):
        spPr.remove(old)
    spPr.append(el)


def add_card(slide, x, y, w, h, rounded=True):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor(0x00, 0x00, 0x00)
    sh.line.color.rgb = RGBColor.from_string(BORDER)
    sh.line.width = Pt(1)
    sh.shadow.inherit = False
    _glow(sh)
    return sh


def card_text(sh, paras, size=20, anchor="m"):
    tf = sh.text_frame
    _body_pr(tf, anchor=anchor, wrap=True, autofit=False)
    tf.word_wrap = True
    first = True
    for item in paras:
        d = {"text": item} if isinstance(item, str) else dict(item)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        _para_fmt(p, align=d.get("align", "c"), rtl=True,
                  line_spacing=d.get("spacing", 1.25))
        if d.get("blank"):
            continue
        r = p.add_run()
        r.text = d.get("text", "")
        _run_fmt(r, size=d.get("size", size), bold=d.get("bold", False),
                 color=d.get("color", WHITE), cs=d.get("cs", NAZANIN))


# ---------------------------------------------------------------- slide builders
def content_slide(prs, title):
    s = prs.slides.add_slide(prs.slide_layouts[0])
    tsize = title_size(title)
    add_text(s, TITLE, [{"text": title, "size": tsize, "cs": TITR}],
             size=tsize, align="r", cs=TITR, autofit=False, line_spacing=1.0,
             margins=(0.10, 0.05, 0.10, 0.05))
    return s


def page_number(slide, n):
    add_text(slide, PGNUM, [{"text": fa_num(n), "size": 20, "bold": True}],
             size=20, align="l", bold=True, wrap=False, autofit=True)


def build_cover(prs, c):
    s = prs.slides.add_slide(prs.slide_layouts[0])
    add_text(s, COVER_TITLE, [{"text": c["title_fa"], "size": 24, "cs": TITR}],
             size=24, align="c", cs=TITR, autofit=False, line_spacing=1.0)
    if c.get("title_en"):
        add_text(s, COVER_EN, [{"text": c["title_en"], "size": 18, "bold": True,
                                "cs": LATIN_FONT, "color": WHITE}],
                 size=18, align="c", bold=True, cs=LATIN_FONT, autofit=False,
                 line_spacing=1.0)
    lines = []
    if c.get("presenter"):
        lines.append({"text": "ارائه دهنده: " + c["presenter"]})
    if c.get("student_id"):
        lines.append({"text": "شماره دانشجویی: " + str(c["student_id"])})
    lines.append({"blank": True, "text": ""})
    if c.get("supervisor"):
        lines.append({"text": "استاد راهنما: " + c["supervisor"]})
    if c.get("course"):
        lines.append({"text": "درس: " + c["course"]})
    lines.append({"blank": True, "text": ""})
    if c.get("term"):
        lines.append({"text": c["term"]})
    add_text(s, COVER_ID, lines, size=18, align="c", color=MUTED, bold=True,
             wrap=False, autofit=True, line_spacing=1.0)
    return s


def build_agenda(prs, a, n):
    s = content_slide(prs, a.get("title") or "عناوین مورد بحث")
    items = []
    for i, it in enumerate(a["items"], 1):
        items.append({"text": "%d.  %s" % (i, it), "size": 20})
    add_text(s, (2.139, 1.550, 8.628, 3.025), items, size=20, align="r",
             line_spacing=1.25)
    page_number(s, n)
    return s


def build_bullets_figure(prs, sp, n):
    s = content_slide(prs, sp["title"])
    add_text(s, BODY_R, [{"text": t} for t in sp.get("bullets", [])], size=20,
             align="r", line_spacing=1.25)
    if sp.get("figure"):
        fit_image(s, sp["figure"], tuple(sp.get("figure_box", FIG_L)))
    page_number(s, n)
    return s


def build_bullets_wide_figure(prs, sp, n):
    s = content_slide(prs, sp["title"])
    add_text(s, WIDE_TXT, [{"text": t} for t in sp.get("bullets", [])], size=20,
             align="r", line_spacing=1.25)
    if sp.get("figure"):
        fit_image(s, sp["figure"], tuple(sp.get("figure_box", WIDE_FIG)))
    page_number(s, n)
    return s


def build_bullets(prs, sp, n):
    s = content_slide(prs, sp["title"])
    add_text(s, (2.30, 1.560, 8.500, 4.200), [{"text": t} for t in sp["bullets"]],
             size=20, align="r", line_spacing=1.25)
    page_number(s, n)
    return s


def build_cards(prs, sp, n):
    s = content_slide(prs, sp["title"])
    cards = sp["cards"][:3]
    total = 3 * CARD_W + 2 * CARD_GAP
    x0 = (13.3333 - total) / 2
    xs = [x0 + i * (CARD_W + CARD_GAP) for i in range(3)]
    # RTL: first card sits on the right
    xs = list(reversed(xs))
    for i, card in enumerate(cards):
        sh = add_card(s, xs[i], CARD_Y, CARD_W, CARD_H)
        if card.get("icon"):
            from PIL import Image
            iw, ih = Image.open(card["icon"]).size
            scale = min(0.80 / iw, 0.62 / ih)
            w, h = iw * scale, ih * scale
            s.shapes.add_picture(card["icon"],
                                 Inches(xs[i] + (CARD_W - w) / 2),
                                 Inches(CARD_Y + 0.11),
                                 Inches(w), Inches(h))
        paras = []
        if card.get("heading"):
            paras.append({"text": card["heading"], "cs": LATIN_FONT,
                          "bold": True, "size": 20})
        if card.get("body"):
            paras.append({"text": card["body"], "size": 20})
        if paras:
            card_text(sh, paras, anchor="b" if card.get("icon") else "m")
    page_number(s, n)
    return s


def build_figure_frame(prs, sp, n):
    s = content_slide(prs, sp["title"])
    add_text(s, (7.042, 1.657, 4.325, 2.700),
             [{"text": t} for t in sp.get("bullets", [])], size=20, align="r",
             line_spacing=1.25)
    if sp.get("figure"):
        fx, fy, fw, fh = (1.347, 1.528, 5.269, 3.005)
        add_card(s, fx, fy, fw, fh, rounded=False)
        fit_image(s, sp["figure"], (fx + 0.12, fy + 0.10, fw - 0.24, fh - 0.20))
    page_number(s, n)
    return s


def build_two_columns(prs, sp, n):
    s = content_slide(prs, sp["title"])
    cols = sp["columns"][:2]
    # identical vertical anchoring when any column carries an icon, so the two
    # blocks read as a pair instead of one floating up and one down
    any_icon = any(isinstance(c, dict) and c.get("icon") for c in cols)
    for box, col in zip((COL_R, COL_L), cols):
        sh = add_card(s, box[0], box[1], box[2], box[3])
        icon, lines = None, col
        if isinstance(col, dict):
            icon, lines = col.get("icon"), col.get("lines", [])
        paras = [t if isinstance(t, dict) else {"text": t} for t in lines]
        if icon:
            from PIL import Image
            iw, ih = Image.open(icon).size
            scale = min(1.30 / iw, 1.00 / ih)
            w, h = iw * scale, ih * scale
            s.shapes.add_picture(icon, Inches(box[0] + (box[2] - w) / 2),
                                 Inches(box[1] + 0.15), Inches(w), Inches(h))
        if paras:
            card_text(sh, paras, anchor="b" if (icon or any_icon) else "m")
    page_number(s, n)
    return s


def build_closing(prs, cl):
    s = prs.slides.add_slide(prs.slide_layouts[0])
    add_text(s, CLOSE_TITLE, [{"text": cl.get("title", "با سپاس از توجه شما"),
                               "size": 28, "cs": TITR, "align": "c"}],
             size=28, align="c", cs=TITR, autofit=False, line_spacing=1.0)
    if cl.get("note"):
        add_text(s, CLOSE_NOTE, [{"text": cl["note"], "size": 18}],
                 size=18, align="c", wrap=False, line_spacing=1.0)
    if cl.get("email"):
        runs = [{"text": "ایمیل ارتباطی: ", "size": 16, "cs": NAZANIN},
                {"text": cl["email"], "size": 16, "cs": LATIN_FONT}]
        add_text(s, CLOSE_MAIL, [{"runs": runs, "align": "c"}], size=16,
                 align="c", wrap=False, line_spacing=1.0)
    return s


def set_logo(prs, path):
    """Swap the master's top-right university logo (same 1×1 in slot)."""
    if not path:
        return False
    master = prs.slide_masters[0]
    for sh in master.shapes:
        if sh.shape_type != MSO_SHAPE_TYPE.PICTURE or sh.left is None:
            continue
        if abs(sh.left / 914400 - 12.333) > 0.25 or abs(sh.width / 914400 - 1.0) > 0.25:
            continue
        blip = sh._element.find(".//" + qn("a:blip"))
        rId = blip.get(qn("r:embed"))
        part = master.part.related_part(rId)
        with open(path, "rb") as fh:
            part._blob = fh.read()
        ext = os.path.splitext(path)[1].lower()
        part._content_type = "image/png" if ext == ".png" else "image/jpeg"
        from PIL import Image
        iw, ih = Image.open(path).size
        scale = min(1.0 / iw, 1.0 / ih)
        w, h = iw * scale, ih * scale
        sh.left = Inches(12.333 + (1.0 - w) / 2)
        sh.top = Inches(0.15 + (1.0 - h) / 2)
        sh.width = Inches(w)
        sh.height = Inches(h)
        return True
    return False


BUILDERS = {
    "bullets_figure": build_bullets_figure,
    "bullets_wide_figure": build_bullets_wide_figure,
    "bullets": build_bullets,
    "cards": build_cards,
    "figure_frame": build_figure_frame,
    "two_columns": build_two_columns,
}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 1
    spec = json.load(open(args[0], encoding="utf-8"))
    out = args[1] if len(args) > 1 else "deck.pptx"
    tpl = None
    logo = spec.get("logo")
    for a in sys.argv[1:]:
        if a.startswith("--template="):
            tpl = a.split("=", 1)[1]
        elif a.startswith("--logo="):
            logo = a.split("=", 1)[1]
    if tpl is None:
        tpl = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "assets", "template.pptx")
    prs = Presentation(tpl)
    set_logo(prs, logo)

    if spec.get("cover"):
        build_cover(prs, spec["cover"])
    n = 2
    if spec.get("agenda"):
        build_agenda(prs, spec["agenda"], n)
        n += 1
    for sp in spec.get("slides", []):
        fn = BUILDERS.get(sp["type"])
        if fn is None:
            raise SystemExit("unknown slide type: %s" % sp["type"])
        fn(prs, sp, n)
        n += 1
    if spec.get("closing"):
        build_closing(prs, spec["closing"])

    cp = prs.core_properties
    cp.author = spec.get("author") or ""
    cp.title = spec.get("deck_title") or "Seminar"
    cp.last_modified_by = ""
    prs.save(out)
    print(json.dumps({"ok": True, "out": out, "slides": len(prs.slides)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
