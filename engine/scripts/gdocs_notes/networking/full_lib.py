"""Builds one 22-step Concept note (Rules 101, 105, 86-88, 92, 100, 83, 58, 64, 56) as .docx.

A note module defines TITLE, SUBTITLE, FILE, DIAGRAMS {key: (svg_body, caption, how, description)}
and STEPS [(heading, [blocks])]. Usage: python full_lib.py <module> <outdir>

Blocks: "text" paragraph; ("fig", key); ("table", head, rows); ("list", [..]); ("h3", text);
("key", text); ("code", text); ("graph", key, [(label, text), ..]).
Inside text, ==phrase== is highlighted yellow and (brackets) are turned blue.
"""

import importlib
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from alex_xu_diagrams import wrap_svg  # noqa: E402
from watch_diagram_overlap import approve, check, crop  # noqa: E402

INK, INDIGO, BLUE = "1E293B", "302E82", "1D4ED8"
LEADS = (r"In real life:|Why this matters so much:|What this is NOT:|Without it:|With it:|Takeaway:|Caution:|"
         r"Please verify:|Line \d+(?: to \d+)?:|Using it:|Answer:|Firstly,|Secondly,|Thirdly,|First,|Second,|Third,|Fourth,|Fifth,|Next,|Finally,|Step \d+:|Stage \d+:")
TOKEN = re.compile(rf"(==.+?==|\([^()]*\)|{LEADS})")


def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


def shade(parent, fill):
    parent.append(el("w:shd", val="clear", color="auto", fill=fill))


def border(pPr, side, color, size):
    bdr = el("w:pBdr")
    bdr.append(el("w:" + side, val="single", sz=size, space=6, color=color))
    pPr.append(bdr)


def run(p, text, color=None, bold=False, italic=False, size=None, mark=False, font=None):
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    if size:
        r.font.size = Pt(size)
    if font:
        r.font.name = font
    if mark:
        shade(r._r.get_or_add_rPr(), "FFF59D")
    return r


def rich(p, text, **kw):
    """Add text with blue bracketed definitions, indigo lead-ins and yellow key phrases."""
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("=="):
            rich(p, part[2:-2], mark=True, **kw)
        elif part.startswith("("):
            run(p, part, color=BLUE, **kw)
        elif re.fullmatch(LEADS, part):
            run(p, part, color=INDIGO, bold=True, **{k: v for k, v in kw.items() if k != "color"})
        else:
            run(p, part, **kw)


class Note:
    def __init__(self):
        d = self.doc = Document()
        s = d.sections[0]
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = Pt(792), Pt(612)
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Pt(72)
        st = d.styles["Normal"]
        st.font.name, st.font.size = "Arial", Pt(11)
        st.font.color.rgb = RGBColor.from_string(INK)
        st.paragraph_format.space_after = Pt(8)
        st.paragraph_format.line_spacing = 1.15
        for name, size, color in (("Heading 1", 22, "FFFFFF"), ("Heading 2", 14, "475469"), ("Heading 3", 12, INDIGO)):
            h = d.styles[name]
            h.font.name, h.font.size, h.font.bold = "Arial", Pt(size), True
            h.font.color.rgb = RGBColor.from_string(color)
            fonts = h.element.rPr.rFonts
            for a in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
                fonts.attrib.pop(qn("w:" + a), None)
            h.paragraph_format.space_before = Pt(22 if name == "Heading 2" else 10)
            h.paragraph_format.space_after = Pt(10 if name == "Heading 2" else 6)

    def banner(self, title, subtitle):
        p = self.doc.add_heading("", 1)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run(p, title, color="FFFFFF").add_break()
        run(p, subtitle, color="FDE047", size=12, bold=False)
        pPr = p._p.get_or_add_pPr()
        border(pPr, "bottom", "0D9488", 32)
        shade(pPr, "0F172A")

    def heading(self, text, level=2):
        p = self.doc.add_heading(text, level)
        if level == 2:
            pPr = p._p.get_or_add_pPr()
            border(pPr, "left", "475469", 36)
            shade(pPr, "F2F5FA")

    def para(self, text, fill=None, bar=None, style=None):
        p = self.doc.add_paragraph(style=style)
        pPr = p._p.get_or_add_pPr()
        if bar:
            border(pPr, "left", bar, 28)
        if fill:
            shade(pPr, fill)
        rich(p, text)
        return p

    def labelled(self, label, text, fill, bar):
        p = self.para("", fill=fill, bar=bar)
        run(p, label + " ", color=INDIGO, bold=True)
        rich(p, text)

    def code(self, text):
        p = self.doc.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        border(pPr, "left", "0F756E", 24)
        shade(pPr, "F2F5F7")
        r = run(p, "", font="Consolas", size=9)
        for i, line in enumerate(text.strip("\n").split("\n")):
            if i:
                r.add_break()
            r.add_text(line)

    def table(self, head, rows):
        n = len(head)
        longest = [max(len(str(r[i])) for r in [head] + rows) for i in range(n)]
        weight = [max(9, min(70, v)) ** 0.7 for v in longest]
        widths = [int(12960 * w / sum(weight)) for w in weight]
        widths[-1] += 12960 - sum(widths)
        t = self.doc.add_table(rows=1 + len(rows), cols=n)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        tblPr = t._tbl.tblPr
        borders, margins = el("w:tblBorders"), el("w:tblCellMar")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(el("w:" + side, val="single", sz=4, color="CBD5E1"))
        for side, w in (("top", 100), ("left", 160), ("bottom", 100), ("right", 160)):
            margins.append(el("w:" + side, w=w, type="dxa"))
        tblPr.append(borders)
        tblPr.append(margins)
        for col, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
            col.set(qn("w:w"), str(w))
        t.rows[0]._tr.get_or_add_trPr().append(el("w:tblHeader"))
        for row_ in t.rows:
            row_._tr.get_or_add_trPr().append(el("w:cantSplit"))
        for i, row in enumerate([head] + rows):
            for j, value in enumerate(row):
                c = t.cell(i, j)
                c.width = Pt(widths[j] / 20)
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                if i == 0:
                    run(p, value, color="FFFFFF", bold=True, size=10)
                elif j == 0:
                    run(p, value, color=INDIGO, bold=True, size=10)
                else:
                    rich(p, value, size=10)
                tcPr = c._tc.get_or_add_tcPr()
                if i == 0:
                    shade(tcPr, "475469")
                elif i % 2 == 0:
                    shade(tcPr, "F2F5FA")
                tcPr.append(el("w:vAlign", val="center"))
        self.doc.add_paragraph()

    def figure(self, n, png, w, h, caption, how, desc, credit=None):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        width = min(500.0, 282.0 * w / h, 0.65 * w)  # the last limit stops a small figure being blown up
        p.add_run().add_picture(str(png), width=Pt(width))
        if credit:
            line = self.doc.add_paragraph()
            line.alignment = WD_ALIGN_PARAGRAPH.CENTER
            line.paragraph_format.keep_with_next = True
            run(line, credit, color="596678", size=9)
        c = self.doc.add_paragraph()
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run(c, f"Diagram {n}: {caption}", color="596678", italic=True, size=10)
        self.labelled(f"How to read Diagram {n}:", how, "E0F2FE", "0284C7")
        self.labelled(f"Diagram {n} Description:", desc, "F8FAFC", "64748B")


def build(mod, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    pngs = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(device_scale_factor=3.84)
        total = len(mod.DIAGRAMS)
        for i, (key, spec) in enumerate(mod.DIAGRAMS.items(), 1):
            body, title = spec[0], spec[1]
            w, h = 1000, 540
            page.set_viewport_size({"width": w, "height": h})
            page.set_content(f"<body style='margin:0'>{wrap_svg(body, w, h)}</body>")
            pngs[key] = (out / f"{key}.png", w, h)
            found = check(page)  # Rule 115: measured on the full canvas
            w, h = crop(page, body, pngs[key][0])  # Rule 116: the picture is as big as its content
            pngs[key] = (pngs[key][0], w, h)
            if '<image ' not in body:  # flat drawings: a palette PNG stays sharp and small
                from PIL import Image
                Image.open(pngs[key][0]).convert('RGB').quantize(256, dither=Image.Dither.NONE).save(pngs[key][0], optimize=True)
            if '<image ' in mod.DIAGRAMS[key][0]:  # photos as JPEG keep the upload small
                from PIL import Image
                jpg = out / f'{key}.jpg'
                im = Image.open(pngs[key][0]).convert('RGB')
                im.thumbnail((1400, 1400))  # a note with many photos passes the upload size limit (HTTP 413)
                im.save(jpg, quality=82, optimize=True)
                pngs[key] = (jpg, w, h)
            approve(found, pngs[key][0], f"{mod.FILE} {key}")
            bar = "#" * (20 * i // total)
            print(f"[{bar:-<20}] {i}/{total} {key}")
        browser.close()

    note, count, used = Note(), 0, []
    # section 3.4: the gate accepts a note only if every drawing used the Alex Xu primitives
    if all('<image ' in s[0] or '-apple-system' in s[0] for s in mod.DIAGRAMS.values()):
        note.doc.core_properties.keywords = 'diagrams:alex_xu'
    note.banner(mod.TITLE, mod.SUBTITLE)
    for heading, blocks in mod.STEPS:
        note.heading(heading)
        for b in blocks:
            if isinstance(b, str):
                note.para(b)
                continue
            kind = b[0]
            if kind in ("fig", "graph"):
                count += 1
                used.append(b[1])
                png, w, h = pngs[b[1]]
                note.figure(count, png, w, h, *mod.DIAGRAMS[b[1]][1:])
                if kind == "graph":
                    note.para("How to read this graph (Beginner to Advanced):")
                    for label, text in b[2]:
                        note.para(f"{label} {text}")
            elif kind == "table":
                note.table(b[1], b[2])
            elif kind == "list":
                for item in b[1]:
                    note.para(item, style="List Bullet")
            elif kind == "h3":
                note.heading(b[1], 3)
            elif kind == "key":
                note.labelled("Key idea:", b[1], "FFF7D9", "B5540A")
            elif kind == "code":
                note.code(b[1])
    missing = set(mod.DIAGRAMS) - set(used)
    assert not missing, f"diagrams never placed: {missing}"
    path = out / mod.FILE
    note.doc.save(path)
    return path


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    module = importlib.import_module(sys.argv[1])
    print(build(module, Path(sys.argv[2])))
