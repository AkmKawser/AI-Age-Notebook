"""Layer 2 — Composable Block-Based 9-Section Universal Note Builder.

Keeps the approved 9-Section Gold Standard Story Format (Inverted Pyramid Intro + TEEL,
Diagram-First, Blue #1D4ED8 inline definitions [Rule 83], Newline Bold Indigo #302E82
ordering markers [Rule 64], real *italic*, Yellow #FEF08A [Source: ...] badges [Rule 141],
100% US Letter Portrait 7.20 in PDF-book layout [Rule 158] + pure-SVG 4K diagrams [Rule 156]), while replacing rigid single slots with
UNLIMITED composable typed blocks inside EVERY section (1..8):
  - {"type": "diagram", "path": "...", "caption": "...", "width_in": 7.15, "max_height_in": 3.85}
  - {"type": "prose",   "text": "...", "bold_lead": "..."}
  - {"type": "table",   "headers": [...], "rows": [[...]], "widths": [...]}
  - {"type": "code",    "code": "...", "title": "..."}
  - {"type": "callout", "kind": "tldr|pause_guess|do_not_confuse|rule138|reference|warning", "label": "...", "text": "..."}
  - {"type": "math",    "formula": "...", "explanation": "..."}
  - {"type": "steps",   "items": ["Step 1: ...", "Step 2: ..."]}

Usage:
    python engine/scripts/universal_note_builder.py note_spec.json --out output.docx
"""
import argparse
import json
import pathlib
import re

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

NAVY   = RGBColor(0x0F, 0x17, 0x2A)
INDIGO = RGBColor(0x30, 0x2E, 0x82)
BLUE   = RGBColor(0x1D, 0x4E, 0xD8)
SLATE  = RGBColor(0x47, 0x55, 0x69)
BODY   = RGBColor(0x1E, 0x29, 0x3B)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
YELLOW = RGBColor(0xFD, 0xE0, 0x47)
TEAL   = RGBColor(0x0F, 0x76, 0x6E)
AMBER  = RGBColor(0x92, 0x40, 0x0E)
RED    = RGBColor(0x99, 0x1B, 0x1B)

SEQ_RE = re.compile(r"\b(Step \d+|First|Second|Third|Fourth|Fifth|Firstly|Secondly|Thirdly|Next|Finally)\b")
CONNECTOR_RE = re.compile(
    r"\b(For example|For instance|That is|In other words|By this I mean|Simply put|"
    r"To put it simply|Specifically|As a result|Because of this|Therefore|In contrast|"
    r"However|Notice that|This means|Think of it as)\b",
    re.IGNORECASE,
)
DEF_RE = re.compile(r"(\([^()]{10,}\))")
SRC_RE = re.compile(r"(\[Source:[^\]]+\])")
ITALIC_RE = re.compile(r"(?<!\*)\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\*)")
NEWLINE_SEQ_RE = re.compile(r"([.?!:;])\s+((?:Step \d+|First|Second|Third|Fourth|Fifth|Firstly|Secondly|Thirdly|Next|Finally)\b[,:]?)")

CALLOUT_STYLES = {
    "topic_sentence": ("E0F2FE", "0284C7", BLUE),
    "note_summary":   ("EEF2FF", "4F46E5", INDIGO),
    "tldr":           ("CCFBF1", "0F766E", TEAL),
    "pause_guess":    ("FEF3C7", "D97706", AMBER),
    "do_not_confuse": ("FEF3C7", "D97706", AMBER),
    "rule138":        ("E0F2FE", "0284C7", BLUE),
    "reference":      ("EEF2FF", "3730A3", INDIGO),
    "warning":        ("FEF2F2", "DC2626", RED),
}


def shade(cell, fill):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))


def cell_margins(cell, top=75, bottom=75, left=115, right=115):
    cell._tc.get_or_add_tcPr().append(
        parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    )


def add_hyperlink(p, text, url, color="1D4ED8", size=10.8, bold=True):
    r_id = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    hl = OxmlElement("w:hyperlink"); hl.set(qn("r:id"), r_id)
    r = OxmlElement("w:r"); rPr = OxmlElement("w:rPr")
    rPr.append(parse_xml(f'<w:rFonts {nsdecls("w")} w:ascii="Calibri" w:hAnsi="Calibri"/>'))
    rPr.append(parse_xml(f'<w:b {nsdecls("w")}/>' if bold else f'<w:b {nsdecls("w")} w:val="0"/>'))
    rPr.append(parse_xml(f'<w:u {nsdecls("w")} w:val="single"/>'))
    rPr.append(parse_xml(f'<w:color {nsdecls("w")} w:val="{color}"/>'))
    rPr.append(parse_xml(f'<w:sz {nsdecls("w")} w:val="{int(size*2)}"/>'))
    r.append(rPr); t = OxmlElement("w:t"); t.text = text; r.append(t)
    hl.append(r); p._p.append(hl)


def _strip_md(text: str) -> str:
    return text.replace("**", "").replace("`", "")


def _add_connectors(p, chunk, size, base_color, italic=False):
    idx = 0
    for m in CONNECTOR_RE.finditer(chunk):
        if m.start() > idx:
            r = p.add_run(chunk[idx:m.start()]); r.font.name = "Calibri"; r.font.size = Pt(size); r.font.color.rgb = base_color; r.font.italic = italic
        cr = p.add_run(m.group(1)); cr.font.name = "Calibri"; cr.font.size = Pt(size); cr.font.bold = True; cr.font.color.rgb = TEAL; cr.font.italic = italic
        idx = m.end()
    if idx < len(chunk):
        r = p.add_run(chunk[idx:]); r.font.name = "Calibri"; r.font.size = Pt(size); r.font.color.rgb = base_color; r.font.italic = italic


def _add_seq(p, chunk, size, base_color, italic=False):
    idx = 0
    for m in SEQ_RE.finditer(chunk):
        if m.start() > idx:
            _add_connectors(p, chunk[idx:m.start()], size, base_color, italic=italic)
        sr = p.add_run(m.group(1)); sr.font.name = "Calibri"; sr.font.size = Pt(size); sr.font.bold = True; sr.font.color.rgb = INDIGO; sr.font.italic = italic
        idx = m.end()
    if idx < len(chunk):
        _add_connectors(p, chunk[idx:], size, base_color, italic=italic)


def _add_italic_and_seq(p, chunk, size, base_color):
    idx = 0
    for m in ITALIC_RE.finditer(chunk):
        if m.start() > idx:
            _add_seq(p, chunk[idx:m.start()], size, base_color, italic=False)
        _add_seq(p, m.group(1), size, base_color, italic=True)
        idx = m.end()
    if idx < len(chunk):
        _add_seq(p, chunk[idx:], size, base_color, italic=False)


def _add_defs_and_seq(p, chunk, size, base_color):
    idx = 0
    for m in DEF_RE.finditer(chunk):
        if m.start() > idx:
            _add_italic_and_seq(p, chunk[idx:m.start()], size, base_color)
        _add_italic_and_seq(p, m.group(1), size, BLUE)
        idx = m.end()
    if idx < len(chunk):
        _add_italic_and_seq(p, chunk[idx:], size, base_color)


def add_rich(p, text: str, size=9.8, base_color=BODY):
    clean = NEWLINE_SEQ_RE.sub(r"\1\n\2", _strip_md(text))
    idx = 0
    for m in SRC_RE.finditer(clean):
        if m.start() > idx:
            _add_defs_and_seq(p, clean[idx:m.start()], size, base_color)
        sr = p.add_run(m.group(1))
        sr.font.name = "Calibri"; sr.font.size = Pt(max(size - 0.5, 9.0)); sr.font.bold = True; sr.font.color.rgb = AMBER
        sr._r.get_or_add_rPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="FEF08A"/>'))
        idx = m.end()
    if idx < len(clean):
        _add_defs_and_seq(p, clean[idx:], size, base_color)


def render_block(doc: Document, block: dict):
    btype = block.get("type", "prose")
    if btype == "diagram":
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.widow_control = True
        # Rule 158: Fit inside 7.20 in PDF-book width, cap height at 3.85 in to avoid big bottom-of-page gaps
        pic = p.add_run().add_picture(str(block["path"]), width=Inches(min(block.get("width_in", 7.15), 7.15)))
        max_h_emu = int(Inches(block.get("max_height_in", 3.85)))
        if pic.height > max_h_emu:
            scale = max_h_emu / pic.height
            pic.height = max_h_emu
            pic.width = int(pic.width * scale)
        if block.get("caption"):
            cp = doc.add_paragraph(); cp.alignment = WD_ALIGN_PARAGRAPH.CENTER; cp.paragraph_format.space_after = Pt(4)
            cp.paragraph_format.keep_with_next = True
            cp.paragraph_format.widow_control = True
            add_rich(cp, block["caption"], size=8.4, base_color=SLATE)

    elif btype == "prose":
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3.5); p.paragraph_format.line_spacing = 1.18
        p.paragraph_format.widow_control = True
        lead_txt = re.sub(r"^\s*#{2,6}\s+", "", block.get("bold_lead") or "")
        body_txt = re.sub(r"^\s*#{2,6}\s+", "", block.get("text") or "")
        if lead_txt.strip().startswith("▸") or (re.match(r"^Pattern\s+\d+\s+—", lead_txt.strip()) and not body_txt.strip()):
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.keep_together = True
        if lead_txt:
            lr = p.add_run(lead_txt); lr.font.name = "Calibri"; lr.font.size = Pt(9.8); lr.font.bold = True; lr.font.color.rgb = INDIGO
        add_rich(p, body_txt, size=9.8, base_color=BODY)

    elif btype == "topic_summary_card":
        # Rule 151: Unified Topic Sentence (Sky-Blue centered) + Full-Note Summary ALWAYS as a structured table
        # Part A: Topic Sentence banner (full-width centered Sky-Blue box)
        tbl_top = doc.add_table(rows=1, cols=1); tbl_top.alignment = WD_TABLE_ALIGNMENT.CENTER; tbl_top.autofit = False
        c_top = tbl_top.cell(0, 0); c_top.width = Inches(7.2); shade(c_top, "E0F2FE"); cell_margins(c_top, 110, 95, 160, 160)
        c_top._tc.get_or_add_tcPr().append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="20" w:space="0" w:color="0284C7"/>'
            f'<w:left w:val="single" w:sz="8" w:space="0" w:color="7DD3FC"/>'
            f'<w:right w:val="single" w:sz="8" w:space="0" w:color="7DD3FC"/>'
            f'<w:bottom w:val="single" w:sz="16" w:space="0" w:color="0284C7"/>'
            f'</w:tcBorders>'
        ))
        pk1 = c_top.paragraphs[0]; pk1.alignment = WD_ALIGN_PARAGRAPH.CENTER; pk1.paragraph_format.space_after = Pt(3)
        rk1 = pk1.add_run(block.get("topic_label", "📌  TOPIC SENTENCE  ·  THE WHOLE NOTE IN ONE LINE"))
        rk1.font.name = "Calibri"; rk1.font.size = Pt(8.8); rk1.font.bold = True; rk1.font.color.rgb = BLUE
        pt1 = c_top.add_paragraph(); pt1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pt1.paragraph_format.space_after = Pt(0); pt1.paragraph_format.line_spacing = 1.20
        add_rich(pt1, block.get("topic_text", ""), size=11.2, base_color=NAVY)

        # Tiny spacer between Topic Sentence and Summary Table
        sp = doc.add_paragraph(); sp.paragraph_format.space_before = Pt(0); sp.paragraph_format.space_after = Pt(3)

        # Part B: Full-Note Summary ALWAYS rendered as a clean structured table
        summary_rows = block.get("summary_rows")
        if not summary_rows:
            raw_lines = [ln.strip() for ln in block.get("summary_text", "").splitlines() if ln.strip()]
            summary_rows = [[f"Part {i + 1}", ln] for i, ln in enumerate(raw_lines)]
        summary_headers = block.get("summary_headers") or ["Stage / Part", "What You Will Learn (Plain English)"]
        col_widths = block.get("summary_widths") or [1.80, 5.40]
        if sum(col_widths) > 7.21:
            sc = 7.2 / sum(col_widths)
            col_widths = [round(w * sc, 2) for w in col_widths]

        tbl_sum = doc.add_table(rows=2 + len(summary_rows), cols=2)
        tbl_sum.alignment = WD_TABLE_ALIGNMENT.CENTER; tbl_sum.autofit = False
        tbl_sum._tbl.tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="16" w:space="0" w:color="4F46E5"/>'
            f'<w:left w:val="single" w:sz="8" w:space="0" w:color="C7D2FE"/>'
            f'<w:right w:val="single" w:sz="8" w:space="0" w:color="C7D2FE"/>'
            f'<w:bottom w:val="single" w:sz="20" w:space="0" w:color="4F46E5"/>'
            f'<w:insideH w:val="single" w:sz="6" w:space="0" w:color="C7D2FE"/>'
            f'<w:insideV w:val="single" w:sz="6" w:space="0" w:color="C7D2FE"/>'
            f'</w:tblBorders>'
        ))
        # Merged banner row for summary_label
        ban = tbl_sum.cell(0, 0).merge(tbl_sum.cell(0, 1))
        ban.width = Inches(7.2); shade(ban, "4F46E5"); cell_margins(ban, 65, 65, 110, 110)
        pban = ban.paragraphs[0]; pban.alignment = WD_ALIGN_PARAGRAPH.CENTER; pban.paragraph_format.space_after = Pt(0)
        rban = pban.add_run(block.get("summary_label", "🧭  FULL-NOTE SUMMARY  ·  WHAT YOU WILL LEARN"))
        rban.font.name = "Calibri"; rban.font.size = Pt(9.2); rban.font.bold = True; rban.font.color.rgb = WHITE

        # Column header row
        for ci, h in enumerate(summary_headers):
            ch = tbl_sum.cell(1, ci); ch.width = Inches(col_widths[ci]); shade(ch, "E0E7FF"); cell_margins(ch, 60, 60, 95, 95)
            ph = ch.paragraphs[0]; ph.paragraph_format.space_after = Pt(0)
            ph.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci == 0 else WD_ALIGN_PARAGRAPH.LEFT
            rh = ph.add_run(h); rh.font.name = "Calibri"; rh.font.size = Pt(9.2 if ci == 0 else 8.8); rh.font.bold = True; rh.font.color.rgb = INDIGO

        # Data rows (zebra-shaded; cantSplit so rows never break mid-line!)
        for ri, row in enumerate(summary_rows):
            tbl_sum.rows[2 + ri]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            rbg = "FFFFFF" if ri % 2 == 0 else "EEF2FF"
            for ci in range(2):
                val = str(row[ci]) if ci < len(row) else ""
                cell = tbl_sum.cell(2 + ri, ci); cell.width = Inches(col_widths[ci])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                shade(cell, rbg); cell_margins(cell, 62, 62, 95, 95)
                pr = cell.paragraphs[0]; pr.paragraph_format.space_after = Pt(0); pr.paragraph_format.line_spacing = 1.18
                if ci == 0:
                    pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    rr = pr.add_run(_strip_md(val)); rr.font.name = "Calibri"; rr.font.size = Pt(9.2); rr.font.bold = True; rr.font.color.rgb = INDIGO
                else:
                    add_rich(pr, val, size=8.6, base_color=BODY)
        doc.add_paragraph().paragraph_format.space_after = Pt(3)

    elif btype == "callout":
        bg, bar, lbl_rgb = CALLOUT_STYLES.get(block.get("kind", "reference"), ("EEF2FF", "3730A3", INDIGO))
        tbl = doc.add_table(rows=1, cols=1); tbl.alignment = WD_TABLE_ALIGNMENT.CENTER; tbl.autofit = False
        tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        c = tbl.cell(0, 0); c.width = Inches(7.2); shade(c, bg); cell_margins(c, 75, 75, 125, 125)
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="0" w:color="{bar}"/><w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/></w:tcBorders>'))
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.18
        if block.get("label"):
            lr = p.add_run(block["label"] + " "); lr.font.name = "Calibri"; lr.font.size = Pt(9.1); lr.font.bold = True; lr.font.color.rgb = lbl_rgb
        add_rich(p, block.get("text", ""), size=9.1, base_color=BODY)
        doc.add_paragraph().paragraph_format.space_after = Pt(3)

    elif btype == "table":
        headers = block["headers"]; rows = block["rows"]
        widths = block.get("widths") or [round(7.2 / len(headers), 2)] * len(headers)
        if sum(widths) > 7.21:
            sc = 7.2 / sum(widths)
            widths = [round(w * sc, 2) for w in widths]
        tbl = doc.add_table(rows=1 + len(rows), cols=len(headers)); tbl.alignment = WD_TABLE_ALIGNMENT.CENTER; tbl.autofit = False
        tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for ci, h in enumerate(headers):
            c = tbl.cell(0, ci); c.width = Inches(widths[ci]); shade(c, "0F172A"); cell_margins(c, 62, 62, 85, 85)
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            r = p.add_run(h); r.font.name = "Calibri"; r.font.size = Pt(8.6); r.font.bold = True; r.font.color.rgb = WHITE
        for ri, row in enumerate(rows):
            tbl.rows[1 + ri]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            bg = "FFFFFF" if ri % 2 == 0 else "F8FAFC"
            for ci, val in enumerate(row):
                c = tbl.cell(1 + ri, ci); c.width = Inches(widths[ci]); c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                shade(c, bg); cell_margins(c, 55, 55, 80, 80)
                p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.15
                if ci == 0:
                    r = p.add_run(_strip_md(str(val))); r.font.name = "Calibri"; r.font.size = Pt(8.4); r.font.bold = True; r.font.color.rgb = NAVY
                else:
                    add_rich(p, str(val), size=8.4, base_color=BODY)
        doc.add_paragraph().paragraph_format.space_after = Pt(3)

    elif btype == "code":
        if block.get("title"):
            tp = doc.add_paragraph(); tp.paragraph_format.space_after = Pt(2); tp.paragraph_format.keep_with_next = True
            tr = tp.add_run(block["title"]); tr.font.name = "Calibri"; tr.font.size = Pt(9.0); tr.font.bold = True; tr.font.color.rgb = INDIGO
        tbl = doc.add_table(rows=1, cols=1); tbl.alignment = WD_TABLE_ALIGNMENT.CENTER; tbl.autofit = False
        tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        c = tbl.cell(0, 0); c.width = Inches(7.2); shade(c, "0F172A"); cell_margins(c, 85, 85, 130, 130)
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="0" w:color="14B8A6"/><w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/></w:tcBorders>'))
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.18
        r = p.add_run(block.get("code", "")); r.font.name = "Consolas"; r.font.size = Pt(8.6); r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
        doc.add_paragraph().paragraph_format.space_after = Pt(3)

    elif btype == "math":
        tbl = doc.add_table(rows=1, cols=1); tbl.alignment = WD_TABLE_ALIGNMENT.CENTER; tbl.autofit = False
        tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        c = tbl.cell(0, 0); c.width = Inches(7.2); shade(c, "F8FAFC"); cell_margins(c, 75, 75, 120, 120)
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="18" w:space="0" w:color="4F46E5"/></w:tcBorders>'))
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
        r = p.add_run(block.get("formula", "")); r.font.name = "Cambria Math"; r.font.size = Pt(10.8); r.font.bold = True; r.font.color.rgb = INDIGO
        if block.get("explanation"):
            ep = c.add_paragraph(); ep.paragraph_format.space_after = Pt(0)
            add_rich(ep, block["explanation"], size=9.0, base_color=BODY)
        doc.add_paragraph().paragraph_format.space_after = Pt(3)

    elif btype == "steps":
        for item in block.get("items", []):
            p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3.2); p.paragraph_format.left_indent = Inches(0.16); p.paragraph_format.line_spacing = 1.18
            p.paragraph_format.widow_control = True
            add_rich(p, item, size=9.3, base_color=BODY)

    elif btype == "animation_link":
        # Rule 144: prominent clickable Doc-to-Slides callout linking straight to the recreated course animation
        tbl = doc.add_table(rows=1, cols=1); tbl.alignment = WD_TABLE_ALIGNMENT.CENTER; tbl.autofit = False
        tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        c = tbl.cell(0, 0); c.width = Inches(7.2); shade(c, "EFF6FF"); cell_margins(c, 75, 75, 125, 125)
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="24" w:space="0" w:color="1D4ED8"/><w:top w:val="single" w:sz="6" w:space="0" w:color="BFDBFE"/><w:right w:val="single" w:sz="6" w:space="0" w:color="BFDBFE"/><w:bottom w:val="single" w:sz="6" w:space="0" w:color="BFDBFE"/></w:tcBorders>'))
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(2)
        lr = p.add_run("🎬 INTERACTIVE COURSE ANIMATION (IN SLIDES):  "); lr.font.name = "Calibri"; lr.font.size = Pt(8.8); lr.font.bold = True; lr.font.color.rgb = INDIGO
        add_hyperlink(p, block.get("label", "▶ Watch Step-by-Step Animation in Slides ↗"), block["url"], color="1D4ED8", size=9.2, bold=True)
        if block.get("note"):
            np = c.add_paragraph(); np.paragraph_format.space_after = Pt(0)
            add_rich(np, block["note"], size=8.6, base_color=SLATE)
        doc.add_paragraph().paragraph_format.space_after = Pt(3)


def build_universal_note(spec: dict, out_path: pathlib.Path) -> pathlib.Path:
    doc = Document(); sec = doc.sections[0]
    # Rule 158: Official PDF-Book Portrait Standard (8.5" x 11.0", 7.20 in printable width)
    sec.orientation = WD_ORIENT.PORTRAIT; sec.page_width = Inches(8.5); sec.page_height = Inches(11.0)
    sec.left_margin = Inches(0.65); sec.right_margin = Inches(0.65); sec.top_margin = Inches(0.58); sec.bottom_margin = Inches(0.58)

    # Top Navy Hero Banner
    bt = doc.add_table(rows=1, cols=1); bt.alignment = WD_TABLE_ALIGNMENT.CENTER; bt.autofit = False
    bt.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    bc = bt.cell(0, 0); bc.width = Inches(7.2); shade(bc, "0F172A"); cell_margins(bc, 125, 125, 175, 175)
    p0 = bc.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.space_after = Pt(2)
    r0 = p0.add_run(spec.get("kicker", "STUDY NOTE  ·  OFFICIAL 8-SECTION PDF-BOOK GOLD STANDARD (RULE 158)"))
    r0.font.name = "Calibri"; r0.font.size = Pt(8.5); r0.font.bold = True; r0.font.color.rgb = YELLOW
    p1 = bc.add_paragraph(); p1.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1.space_after = Pt(2)
    r1 = p1.add_run(spec["title"]); r1.font.name = "Calibri"; r1.font.size = Pt(18.5); r1.font.bold = True; r1.font.color.rgb = WHITE
    if spec.get("tagline"):
        p2 = bc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.space_after = Pt(0)
        r2 = p2.add_run(_strip_md(spec["tagline"])); r2.font.name = "Calibri"; r2.font.size = Pt(9.6); r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    preview_path = spec.get("slide1_preview")
    if not preview_path and spec.get("slides_url"):
        default_prev = pathlib.Path(__file__).resolve().parents[1] / "assets" / "universal_slide1_preview.png"
        if default_prev.exists():
            preview_path = str(default_prev)
    if preview_path and pathlib.Path(preview_path).exists():
        sp = doc.add_paragraph(); sp.alignment = WD_ALIGN_PARAGRAPH.CENTER; sp.paragraph_format.space_before = Pt(5); sp.paragraph_format.space_after = Pt(1.5)
        sp.paragraph_format.keep_with_next = True
        sp.add_run().add_picture(str(preview_path), width=Inches(4.2))
    if spec.get("slides_url"):
        slp = doc.add_paragraph(); slp.alignment = WD_ALIGN_PARAGRAPH.CENTER; slp.paragraph_format.space_after = Pt(4)
        add_hyperlink(slp, spec.get("slides_label", "▶ Open Interactive Master Storyboard ↗"), spec["slides_url"], size=9.3)

    # Section Heading Color-Coded Banner Palette (Option A: soft pastel fill + 3pt matching bottom accent + native H2 outline!)
    SECTION_STYLES = [
        ("F0FDFA", "0D9488", RGBColor(0x0F, 0x76, 0x6E)),  # 1. Teal
        ("EEF2FF", "4F46E5", RGBColor(0x37, 0x30, 0xA3)),  # 2. Indigo
        ("EFF6FF", "2563EB", RGBColor(0x1E, 0x40, 0xAF)),  # 3. Blue
        ("F5F3FF", "7C3AED", RGBColor(0x6B, 0x21, 0xA8)),  # 4. Purple
        ("ECFDF5", "059669", RGBColor(0x06, 0x5F, 0x46)),  # 5. Emerald
        ("FEF2F2", "DC2626", RGBColor(0x99, 0x1B, 0x1B)),  # 6. Rose/Red
        ("FFFBEB", "D97706", RGBColor(0x92, 0x40, 0x0E)),  # 7. Amber
        ("F1F5F9", "475569", RGBColor(0x0F, 0x17, 0x2A)),  # 8. Slate
    ]

    # Render all 8 sections (native Heading 2 preserves clickable Google Docs left sidebar outline!)
    for s_idx, section in enumerate(spec.get("sections", [])):
        s_bg, s_accent, s_ink = SECTION_STYLES[s_idx % len(SECTION_STYLES)]
        h = doc.add_heading(section["heading"], level=2)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        h.paragraph_format.space_before = Pt(11); h.paragraph_format.space_after = Pt(5)
        h.paragraph_format.keep_with_next = True; h.paragraph_format.keep_together = True
        pPr = h._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{s_bg}"/>'))
        pPr.append(parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="4" w:space="5" w:color="{s_bg}"/>'
            f'<w:left w:val="single" w:sz="24" w:space="8" w:color="{s_accent}"/>'
            f'<w:bottom w:val="single" w:sz="24" w:space="5" w:color="{s_accent}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="8" w:color="{s_bg}"/>'
            f'</w:pBdr>'
        ))
        for run in h.runs:
            run.font.name = "Calibri"; run.font.size = Pt(15.0); run.font.bold = True; run.font.color.rgb = s_ink
        for blk in section.get("blocks", []):
            render_block(doc, blk)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Layer 2: Composable Block-Based 9-Section Universal Note Builder")
    ap.add_argument("spec_json", help="Path to note_spec.json")
    ap.add_argument("--out", required=True, help="Output .docx path")
    args = ap.parse_args()
    spec = json.loads(pathlib.Path(args.spec_json).read_text(encoding="utf-8"))
    out = build_universal_note(spec, pathlib.Path(args.out))
    print(f"BUILT UNIVERSAL DOCX: {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
