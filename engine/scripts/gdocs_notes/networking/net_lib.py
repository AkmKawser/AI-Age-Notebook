"""Shared builder for the Networking notes (0.0.1 to 0.13).

A note module defines NOTES = [Note(...)]. Running `python build.py <module> <outdir>`
writes one .docx per note with rendered diagrams, ready to upload to Drive.
The .docx route keeps landscape pages, heading shading and table widths on import.
"""

import html
import math

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

INK, MUTED = "#1E293B", "#475569"
TINT = {
    "blue": ("#EFF6FF", "#2563EB"),
    "green": ("#F0FDF4", "#16A34A"),
    "amber": ("#FFFBEB", "#B45309"),
    "purple": ("#FAF5FF", "#7C3AED"),
    "slate": ("#F8FAFC", "#475569"),
    "red": ("#FEF2F2", "#DC2626"),
}
CYCLE = ["blue", "green", "amber", "purple", "slate"]
FONT = "Segoe UI, Arial, sans-serif"


# ---------------- diagrams (SVG) ----------------
def _wrap(text, width, size):
    limit = max(6, int(width / (size * 0.55)))
    lines, cur = [], ""
    for word in str(text).split():
        if cur and len(cur) + 1 + len(word) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur] if cur else lines


def _text(x, y, s, size, color=INK, weight=400, anchor="middle"):
    return (f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-family="{FONT}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">{html.escape(str(s))}</text>')


def _box(x, y, w, h, title, sub="", tint="blue"):
    fill, line = TINT[tint]
    t, s = _wrap(title, w - 12, 21), _wrap(sub, w - 12, 17) if sub else []
    total = len(t) * 25 + len(s) * 21
    cy = y + (h - total) / 2 + 19
    out = f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="12" fill="{fill}" stroke="{line}" stroke-width="2.2"/>'
    for ln in t:
        out += _text(x + w / 2, cy, ln, 21, INK, 700)
        cy += 25
    for ln in s:
        out += _text(x + w / 2, cy, ln, 17, MUTED)
        cy += 21
    return out


def _arrow(x1, y1, x2, y2, label="", color=MUTED, ly=-8):
    ang = math.atan2(y2 - y1, x2 - x1)
    head = " ".join(f"{x2 - 11 * math.cos(ang + d):.0f},{y2 - 11 * math.sin(ang + d):.0f}" for d in (-0.45, 0.45))
    out = (f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2 - 6 * math.cos(ang):.0f}" y2="{y2 - 6 * math.sin(ang):.0f}" stroke="{color}" stroke-width="2.4"/>'
           f'<polygon points="{x2:.0f},{y2:.0f} {head}" fill="{color}"/>')
    if label:
        vertical = abs(x2 - x1) < 5
        out += _text((x1 + x2) / 2 + (10 if vertical else 0), (y1 + y2) / 2 + (5 if vertical else ly), label, 16, color, 600,
                     "start" if vertical else "middle")
    return out


def _svg(body, w, h, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>{_text(w / 2, 36, title, 25, INK, 700)}{body}</svg>', w, h)


def chain(title, items, labels=None, per_row=4):
    """Boxes left to right with arrows, wrapping in a snake. items: (title, sub)."""
    labels = labels or []
    w, bw, bh, gap = 1000, 0, 120, 60
    per_row = min(per_row, len(items))
    bw = (w - 40 - gap * (per_row - 1)) / per_row
    out, pos = "", []
    for i, (t, sub) in enumerate(items):
        r, c = divmod(i, per_row)
        if r % 2:
            c = per_row - 1 - c
        x, y = 20 + c * (bw + gap), 64 + r * (bh + 56)
        pos.append((x, y))
        out += _box(x, y, bw, bh, t, sub, CYCLE[i % len(CYCLE)])
    for i in range(len(items) - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        lab = labels[i] if i < len(labels) else ""
        if y1 == y2:
            a, b = (x1 + bw + 3, x2 - 3) if x2 > x1 else (x1 - 3, x2 + bw + 3)
            out += _arrow(a, y1 + bh / 2, b, y2 + bh / 2, lab)
        else:
            out += _arrow(x1 + bw / 2, y1 + bh + 3, x2 + bw / 2, y2 - 3, lab)
    return _svg(out, w, int(pos[-1][1] + bh + 24), title)


def stack(title, rows):
    """Labelled layers. rows: (label, [(title, sub), ...])."""
    out, w = "", 1000
    for i, (label, cells) in enumerate(rows):
        y = 62 + i * 104
        for k, ln in enumerate(_wrap(label, 170, 19)):
            out += _text(20, y + 34 + k * 22, ln, 19, MUTED, 700, "start")
        cw = (780 - 12 * (len(cells) - 1)) / len(cells)
        for j, (t, sub) in enumerate(cells):
            out += _box(200 + j * (cw + 12), y, cw, 92, t, sub, CYCLE[i % len(CYCLE)])
    return _svg(out, w, 62 + len(rows) * 104 + 8, title)


def seq(title, actors, msgs):
    """Sequence diagram. actors: names. msgs: (from_index, to_index, label)."""
    w, n = 1000, len(actors)
    xs = [110 + i * (780 / max(1, n - 1)) for i in range(n)]
    h = 150 + len(msgs) * 52
    out = ""
    for i, a in enumerate(actors):
        out += f'<line x1="{xs[i]}" y1="118" x2="{xs[i]}" y2="{h - 16}" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6 6"/>'
        out += _box(xs[i] - 90, 60, 180, 56, a, "", CYCLE[i % len(CYCLE)])
    for k, (a, b, label) in enumerate(msgs):
        y = 160 + k * 52
        out += _arrow(xs[a], y, xs[b], y, f"{k + 1}. {label}", "#2563EB" if b > a else "#16A34A")
    return _svg(out, w, h, title)


def star(title, center, leaves):
    """A central node linked to others. center: (title, sub); leaves: [(title, sub)]."""
    w, h = 1000, 560
    out, cx, cy, n = "", w / 2, 310, len(leaves)
    pts = [(cx + 370 * math.cos(-math.pi / 2 + 2 * math.pi * i / n), cy + 195 * math.sin(-math.pi / 2 + 2 * math.pi * i / n)) for i in range(n)]
    for x, y in pts:
        out += f'<line x1="{cx}" y1="{cy}" x2="{x:.0f}" y2="{y:.0f}" stroke="#94A3B8" stroke-width="2.4"/>'
    out += _box(cx - 110, cy - 45, 220, 90, center[0], center[1], "amber")
    for i, ((x, y), (t, sub)) in enumerate(zip(pts, leaves)):
        out += _box(x - 100, y - 48, 200, 96, t, sub, CYCLE[i % len(CYCLE)])
    return _svg(out, w, h, title)


def compare(title, cols):
    """Side by side columns. cols: (heading, [points])."""
    w, n = 1000, len(cols)
    cw = (w - 40 - 16 * (n - 1)) / n
    rows = max(len(c[1]) for c in cols)
    out = ""
    for i, (head, pts) in enumerate(cols):
        x = 20 + i * (cw + 16)
        out += _box(x, 62, cw, 60, head, "", CYCLE[i % len(CYCLE)])
        for j, pt in enumerate(pts):
            out += _box(x, 134 + j * 88, cw, 78, "", pt, "slate")
    return _svg(out, w, 134 + rows * 88 + 8, title)


def fields(title, rows):
    """Header layout. rows: [[(name, size_label, weight), ...], ...]."""
    w, out = 1000, ""
    for r, row in enumerate(rows):
        total = sum(f[2] for f in row)
        x = 20
        for j, (name, size, weight) in enumerate(row):
            fw = 960 * weight / total
            out += _box(x, 62 + r * 94, fw - 4, 88, name, size, CYCLE[(r + j) % len(CYCLE)])
            x += fw
    return _svg(out, w, 62 + len(rows) * 94 + 8, title)


KINDS = {"chain": chain, "stack": stack, "seq": seq, "star": star, "compare": compare, "fields": fields}


# ---------------- document (.docx) ----------------
def _rgb(h):
    return RGBColor.from_string(h.lstrip("#"))


def _shade(el, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill.lstrip("#"))
    el.append(shd)


def _left_border(pPr, color):
    bdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    for k, v in (("val", "single"), ("sz", "36"), ("space", "8"), ("color", color.lstrip("#"))):
        left.set(qn(f"w:{k}"), v)
    bdr.append(left)
    pPr.append(bdr)


class Writer:
    def __init__(self):
        d = self.doc = Document()
        s = d.sections[0]
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = Inches(11), Inches(8.5)
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(1)
        st = d.styles["Normal"]
        st.font.name, st.font.size = "Arial", Pt(11)
        st.font.color.rgb = _rgb(INK)
        st.paragraph_format.space_after = Pt(8)
        st.paragraph_format.line_spacing = 1.15
        for name, size, color in (("Heading 1", 20, "#FFFFFF"), ("Heading 2", 14, "#1F3B8A"), ("Heading 3", 12, "#302E82")):
            h = d.styles[name]
            h.font.name, h.font.size, h.font.bold = "Arial", Pt(size), True
            h.font.color.rgb = _rgb(color)
            rf = h.element.rPr.rFonts
            for a in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
                rf.attrib.pop(qn(f"w:{a}"), None)
            h.paragraph_format.space_before = Pt(16)
            h.paragraph_format.space_after = Pt(8)

    def heading(self, text, level, fill=None, border=None, center=False):
        p = self.doc.add_heading(text, level)
        pPr = p._p.get_or_add_pPr()
        if border:
            _left_border(pPr, border)
        if fill:
            _shade(pPr, fill)
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def para(self, text, bold_prefix="", fill=None, border=None, italic=False, center=False, size=None):
        p = self.doc.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        if border:
            _left_border(pPr, border)
        if fill:
            _shade(pPr, fill)
        if bold_prefix:
            r = p.add_run(bold_prefix + " ")
            r.bold = True
            r.font.color.rgb = _rgb("#302E82")
        r = p.add_run(text)
        r.italic = italic
        if size:
            r.font.size = Pt(size)
        if center:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return p

    def bullets(self, items):
        for it in items:
            self.doc.add_paragraph(it, style="List Bullet")

    def code(self, lines):
        p = self.doc.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        _left_border(pPr, "#0F756E")
        _shade(pPr, "#F2F5F7")
        r = p.add_run("\n".join(lines))
        r.font.name, r.font.size = "Consolas", Pt(9)

    def table(self, head, rows):
        n = len(head)
        lens = [max(len(str(r[i])) for r in [head] + rows) for i in range(n)]
        weights = [max(8, min(60, v)) ** 0.7 for v in lens]
        widths = [9.0 * w / sum(weights) for w in weights]
        t = self.doc.add_table(rows=1 + len(rows), cols=n)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w * 1440)))
        for i, row in enumerate([head] + rows):
            for j, val in enumerate(row):
                c = t.cell(i, j)
                c.width = Inches(widths[j])
                c.text = ""
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                r = p.add_run(str(val))
                r.font.size = Pt(10)
                tcPr = c._tc.get_or_add_tcPr()
                if i == 0:
                    r.bold = True
                    r.font.color.rgb = _rgb("#FFFFFF")
                    _shade(tcPr, "#475469")
                else:
                    if i % 2 == 0:
                        _shade(tcPr, "#F2F5FA")
                    if j == 0:
                        r.bold = True
                        r.font.color.rgb = _rgb("#302E82")
        self.doc.add_paragraph()

    def image(self, path, w, h):
        width = 5.8 if h / w < 0.62 else 5.0
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Inches(width))
