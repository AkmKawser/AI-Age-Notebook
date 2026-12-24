#!/usr/bin/env python3
"""
Drawing primitives for animated slide decks (Rule 125).
Every press of Next advances one step: each step is its own slide, and whatever
does not change stays in exactly the same place.
"""
from io import BytesIO

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

BG, PANEL, LINE, TEXT, MUTED = "0B1220", "17233B", "33456B", "F1F5F9", "9FB0CC"
ACCENT, WARN, GOOD, INK, DIM = "2DD4BF", "FBBF24", "4ADE80", "0B1220", "24385F"
LAYER = {7: "C4B5FD", 6: "A5B4FC", 5: "93C5FD", 4: "6EE7B7", 3: "FCD34D", 2: "FDBA74", 1: "FCA5A5"}
FONT, MONO = "Arial", "Courier New"
LEFT, CENTER, RIGHT = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
OVAL, RECT, ROUND = MSO_SHAPE.OVAL, MSO_SHAPE.RECTANGLE, MSO_SHAPE.ROUNDED_RECTANGLE


def fit(text, w, h, size, floor=11):
    """Largest font size (pt) at which the text fits a w x h inch box."""
    plain = str(text).replace("==", "")
    while size > floor:
        per_line = max(1, int((w - 0.2) * 72 / (size * 0.52)))
        lines = sum(-(-len(part) // per_line) or 1 for part in plain.split("\n"))
        if lines * size * 1.2 / 72 <= h - 0.1:
            break
        size -= 1
    return size


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(13.333), Inches(7.5)
        self.section, self.s, self._pictures = "", None, {}

    def _write(self, tf, text, size, color, bold, align, font=FONT):
        """==marked== words are drawn in the warning colour."""
        tf.word_wrap, tf.auto_size = True, None
        tf.margin_left = tf.margin_right = Inches(0.09)
        tf.margin_top = tf.margin_bottom = Inches(0.03)
        tf.clear()
        marked = False
        for i, part in enumerate(str(text).split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            for j, piece in enumerate(part.split("==")):
                marked ^= j > 0
                if not piece:
                    continue
                run = p.add_run()
                run.text = piece
                run.font.size, run.font.bold, run.font.name = Pt(size), bold, font
                run.font.color.rgb = RGBColor.from_string(WARN if marked and color != INK else color)

    def new(self, title, caption="", bg=BG, holder=(0.45, 0.2, 9.5, 0.85), size=28):
        self.s = self.prs.slides.add_slide(self.prs.slide_layouts[5])
        fill = self.s.background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor.from_string(bg)
        t = self.s.shapes.title
        t.left, t.top, t.width, t.height = map(Inches, holder)
        self._write(t.text_frame, title, fit(title, holder[2], holder[3], size, 18), TEXT, True, LEFT)
        t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        if self.section and size == 28:
            self.text(10.1, 0.4, 2.8, 0.45, self.section, 12, ACCENT, True, RIGHT)
        if caption:
            self.box(0.45, 6.12, 12.43, 1.15, caption, PANEL, TEXT, 17, line=LINE, align=LEFT)

    def box(self, x, y, w, h, text="", fill=PANEL, color=TEXT, size=16, bold=False, line=None,
            shape=ROUND, align=CENTER, font=FONT, dash=False):
        shp = self.s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        shp.shadow.inherit = False
        if shape == ROUND:
            shp.adjustments[0] = min(0.5, 0.09 / max(min(w, h), 0.01))
        if fill:
            shp.fill.solid()
            shp.fill.fore_color.rgb = RGBColor.from_string(fill)
        else:
            shp.fill.background()
        if line:
            shp.line.color.rgb = RGBColor.from_string(line)
            shp.line.width = Pt(1.25)
            if dash:
                shp.line.dash_style = 4
        else:
            shp.line.fill.background()
        if text != "":
            self._write(shp.text_frame, text, fit(text, w, h, size), color, bold, align, font)
            shp.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        return shp

    def text(self, x, y, w, h, text, size=16, color=TEXT, bold=False, align=LEFT, font=FONT):
        shp = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        self._write(shp.text_frame, text, size if font == MONO else fit(text, w, h, size), color, bold, align, font)
        shp.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    def dot(self, x, y, label="", fill=WARN, d=0.42, color=INK, size=14):
        shp = self.box(x - d / 2, y - d / 2, d, d, "", fill, shape=OVAL)
        if label != "":
            tf = shp.text_frame
            self._write(tf, label, size, color, True, CENTER)
            tf.margin_left = tf.margin_right = 0

    def arrow(self, x1, y1, x2, y2, color=MUTED, width=2.0, head=True, dash=False):
        c = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = RGBColor.from_string(color)
        c.line.width = Pt(width)
        if dash:
            c.line.dash_style = 4
        if head:
            ln = c.line._get_or_add_ln()
            ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))

    def picture(self, path, x, y, w, h):
        """Fit a picture inside the box, keeping its shape."""
        if path not in self._pictures:
            im = Image.open(path).convert("RGB")
            im.thumbnail((900, 900))
            buf = BytesIO()
            im.save(buf, "JPEG", quality=80)
            self._pictures[path] = (buf.getvalue(), im.size)
        data, (pw, ph) = self._pictures[path]
        k = min(w / pw, h / ph)
        self.s.shapes.add_picture(BytesIO(data), Inches(x + (w - pw * k) / 2), Inches(y + (h - ph * k) / 2),
                                  Inches(pw * k), Inches(ph * k))

    def save(self, path):
        self.prs.save(path)
        return len(self.prs.slides)
