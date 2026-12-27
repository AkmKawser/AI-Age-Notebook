"""Build the 9-Section Story Format showcase edition of:
  0.13 ACID Transactions, Concurrency Control & Isolation Levels

Uses the new Pro C4-Plus vector diagram standard (Rule 113, pro_c4_diagrams.py),
meaningful real-world photos only (2 photos, no filler), interactive 'Pause & Guess:'
prompts, and clean Landscape house styling (index-format.md / Rule 86 / Rule 101).
"""
import asyncio
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from playwright.async_api import async_playwright

SCRIPT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SCRIPT_DIR))
from pro_c4_diagrams import FONT, PALETTE, ProC4, auto_crop_png, defs_block, load_icon

OUT_DIR = Path(r"C:\Users\USER\.gemini\antigravity\brain\c5fa64a7-e4d3-4fda-a5ee-07b9400bc3c5\scratch\db_013_v2")
SVG_DIR = OUT_DIR / "svg"
PNG_DIR = OUT_DIR / "png"
DOCX_PATH = OUT_DIR / "0.13 ACID Transactions, Concurrency Control & Isolation Levels.docx"
PHOTOS_DIR = Path.home() / ".system-design-photos"
CREDITS = json.loads((PHOTOS_DIR / "credits.json").read_text(encoding="utf-8"))

NAVY = RGBColor(0x0F, 0x17, 0x2A)
INDIGO = RGBColor(0x30, 0x2E, 0x82)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
SLATE = RGBColor(0x47, 0x55, 0x69)
BODY = RGBColor(0x1E, 0x29, 0x3B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
YELLOW = RGBColor(0xFD, 0xE0, 0x47)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
AMBER = RGBColor(0x92, 0x40, 0x0E)


# ==================== 8 CUSTOM PRO C4-PLUS DIAGRAMS ====================
def build_diagrams() -> list[tuple[str, str]]:
    # 1. Crash hook
    d1 = (
        ProC4(700, 270)
        .card(18, 80, 146, 74, "Phone App", "External · Client", "Tap: Send $50", "actor", "phone")
        .card(198, 80, 152, 74, "Debit Alice", "Step 1 · Executed", "balance: 100 → 50", "data", "disk")
        .card(384, 80, 146, 74, "Power Cut", "Crash · Unplanned", "Server stops cold", "err", "warning")
        .card(560, 80, 124, 74, "$50 Gone", "Broken State", "Bob never got +$50", "err", "warning")
        .arrow(164, 117, 198, 117, "HTTP", "write", 1)
        .arrow(350, 117, 384, 117, "SQL", "write", 2)
        .arrow(530, 117, 560, 117, "fail", "err", 3)
        .outcome_bar(18, 224, 666, "WITHOUT TRANSACTIONS: One millisecond crash erases $50 forever.")
        .to_svg()
    )

    # 2. Vault mental model -> ACID
    d2 = (
        ProC4(700, 270)
        .boundary(18, 16, 664, 196, "BANK VAULT MENTAL MODEL  →  SOFTWARE ACID EQUIVALENT")
        .card(34, 52, 146, 134, "Scratch Sheet", "A · Atomicity", "All lines or none", "service", "document")
        .card(196, 52, 146, 134, "Wall Rule", "C · Consistency", "Total stays valid", "edge", "ok")
        .card(358, 52, 146, 134, "Booth Door", "I · Isolation", "Hide pencil drafts", "warn", "lock")
        .card(520, 52, 146, 134, "Fireproof Safe", "D · Durability", "Ink survives fire", "data", "disk")
        .legend(18, 226, 664, [("#3730A3", "box", "All-or-None"), ("#0F766E", "box", "Rules Valid"), ("#D97706", "box", "Safe Overlap"), ("#B45309", "box", "Crash Survival")])
        .to_svg()
    )

    # 3. Zero-to-ACID 5-stage buildup
    d3 = (
        ProC4(810, 260)
        .card(16, 64, 140, 86, "1. Raw SQL", "No safety", "Crash loses $50", "err", "warning")
        .card(176, 64, 140, 86, "2. Atomicity", "BEGIN..COMMIT", "Undo half-edits", "service", "document")
        .card(336, 64, 140, 86, "3. Consistency", "CHECK & FK", "Block bad state", "edge", "ok")
        .card(496, 64, 140, 86, "4. Isolation", "Locks / MVCC", "Stop collisions", "warn", "lock")
        .card(656, 64, 140, 86, "5. Durability", "WAL + fsync", "Survive power cut", "data", "disk")
        .arrow(156, 107, 176, 107, "", "flow", 1)
        .arrow(316, 107, 336, 107, "", "flow", 2)
        .arrow(476, 107, 496, 107, "", "flow", 3)
        .arrow(636, 107, 656, 107, "", "flow", 4)
        .outcome_bar(16, 214, 780, "KEY INSIGHT: Every letter of ACID exists because a simpler database lost real money.")
        .to_svg()
    )

    # 4. ACID 4-layer stack
    layers = [
        ("A", "Atomicity", "All or none", "#3730A3", "#EEF2FF", "Undo log &amp; TX IDs wipe partial edits on crash"),
        ("C", "Consistency", "Valid state", "#0F766E", "#CCFBF1", "PK, FK, UNIQUE, CHECK &amp; app invariants hold"),
        ("I", "Isolation", "Safe overlap", "#B45309", "#FEF3C7", "Locks, 2PL &amp; MVCC block concurrent anomalies"),
        ("D", "Durability", "Survive crash", "#BE123C", "#FFE4E6", "Write-Ahead Log + fsync flush to SSD before OK"),
    ]
    lb = []
    for i, (ltr, title, pill, fg, bg, desc) in enumerate(layers):
        y = 14 + i * 54
        lb.append(
            f'<rect x="18" y="{y}" width="664" height="44" rx="8" fill="#FFFFFF" stroke="{fg}" stroke-width="1.4"/>'
            f'<rect x="18" y="{y}" width="170" height="44" rx="8" fill="{bg}"/>'
            f'<circle cx="44" cy="{y+22}" r="14" fill="{fg}"/><text x="44" y="{y+26.5}" text-anchor="middle" font-size="13" font-weight="800" fill="#FFF">{ltr}</text>'
            f'<text x="68" y="{y+20}" font-size="11.5" font-weight="700" fill="{fg}">{title}</text>'
            f'<text x="68" y="{y+34}" font-size="8.6" font-weight="600" fill="#334155">{pill}</text>'
            f'<text x="206" y="{y+26}" font-size="10.2" fill="#1E293B">{desc}</text>'
            f'<rect x="562" y="{y+12}" width="104" height="20" rx="10" fill="{bg}" stroke="{fg}" stroke-width="1"/>'
            f'<text x="614" y="{y+25.5}" text-anchor="middle" font-size="8.5" font-weight="700" fill="{fg}">GUARANTEE #{i+1}</text>'
        )
    lb.append('<rect x="18" y="236" width="664" height="28" rx="6" fill="#0F172A"/><text x="350" y="254" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FDE68A">All 4 guarantees cooperate inside every single BEGIN ... COMMIT transaction.</text>')
    d4 = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 280" width="700" height="280" font-family="{FONT}">{defs_block()}<rect width="700" height="280" fill="#FFFFFF" rx="8"/>{"".join(lb)}</svg>'

    # 5. Seat 12A race sequence diagram (swimlanes + status pills!)
    seq = (
        '<rect x="26" y="14" width="174" height="222" rx="8" fill="#EEF2FF" fill-opacity="0.45"/>'
        '<rect x="262" y="14" width="176" height="222" rx="8" fill="#FEF3C7" fill-opacity="0.45"/>'
        '<rect x="500" y="14" width="174" height="222" rx="8" fill="#F1F5F9" fill-opacity="0.7"/>'
        '<rect x="44" y="22" width="138" height="36" rx="7" fill="#3730A3"/><text x="113" y="44" text-anchor="middle" font-size="11.5" font-weight="700" fill="#FFF">Maya (TX 1)</text>'
        '<rect x="280" y="22" width="140" height="36" rx="7" fill="#B45309"/><text x="350" y="44" text-anchor="middle" font-size="11.5" font-weight="700" fill="#FFF">Seat 12A · DB</text>'
        '<rect x="518" y="22" width="138" height="36" rx="7" fill="#475569"/><text x="587" y="44" text-anchor="middle" font-size="11.5" font-weight="700" fill="#FFF">Leo (TX 2)</text>'
        '<line x1="113" y1="58" x2="113" y2="228" stroke="#3730A3" stroke-width="1.6" stroke-dasharray="4 3"/>'
        '<line x1="350" y1="58" x2="350" y2="228" stroke="#B45309" stroke-width="1.6" stroke-dasharray="4 3"/>'
        '<line x1="587" y1="58" x2="587" y2="228" stroke="#475569" stroke-width="1.6" stroke-dasharray="4 3"/>'
        '<rect x="343" y="78" width="14" height="90" rx="3" fill="#F59E0B"/>'
        '<line x1="113" y1="88" x2="341" y2="88" stroke="#3730A3" stroke-width="2" marker-end="url(#arr-indigo)"/>'
        '<text x="227" y="80" text-anchor="middle" font-size="9.2" font-weight="700" fill="#3730A3">SELECT ... FOR UPDATE (open)</text>'
        '<line x1="587" y1="126" x2="359" y2="126" stroke="#B45309" stroke-width="2" marker-end="url(#arr-amber)"/>'
        '<rect x="415" y="109" width="116" height="16" rx="8" fill="#FEF3C7" stroke="#B45309" stroke-width="1"/>'
        '<text x="473" y="120.5" text-anchor="middle" font-size="8.4" font-weight="700" fill="#92400E">WAIT · LOCK HELD</text>'
        '<line x1="113" y1="164" x2="341" y2="164" stroke="#15803D" stroke-width="2" marker-end="url(#arr-green)"/>'
        '<rect x="166" y="147" width="122" height="16" rx="8" fill="#DCFCE7" stroke="#15803D" stroke-width="1"/>'
        '<text x="227" y="158.5" text-anchor="middle" font-size="8.4" font-weight="700" fill="#15803D">COMMIT · BOOKED</text>'
        '<line x1="359" y1="204" x2="587" y2="204" stroke="#DC2626" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#arr-red)"/>'
        '<rect x="415" y="187" width="116" height="16" rx="8" fill="#FEE2E2" stroke="#DC2626" stroke-width="1"/>'
        '<text x="473" y="198.5" text-anchor="middle" font-size="8.4" font-weight="700" fill="#B91C1C">REJECT · TAKEN</text>'
        '<rect x="26" y="246" width="648" height="28" rx="6" fill="#0F172A"/>'
        '<text x="350" y="264" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FDE68A">OUTCOME: Only Maya books Seat 12A — Leo sees a polite message instead of double-booking.</text>'
    )
    d5 = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 288" width="700" height="288" font-family="{FONT}">{defs_block()}<rect width="700" height="288" fill="#FFFFFF" rx="8"/>{seq}</svg>'

    # 6. MVCC Snapshot Versions
    d6 = (
        ProC4(700, 270)
        .boundary(18, 16, 664, 198, "MVCC MULTI-VERSION STORAGE  ·  READERS NEVER BLOCK WRITERS")
        .card(36, 48, 186, 70, "Reader TX 10", "Snapshot · t = 1", "Reads old version v1", "edge", "search")
        .card(36, 130, 186, 70, "Writer TX 11", "Committed · t = 2", "Creates new row v2", "service", "code")
        .card(284, 48, 174, 70, "Row v1 ($100)", "xmin=9 · xmax=11", "Kept alive for TX 10", "data", "table")
        .card(284, 130, 174, 70, "Row v2 ($50)", "xmin=11 · xmax=∞", "Current committed row", "sec", "table")
        .card(502, 88, 164, 72, "VACUUM Worker", "Cleanup · Later", "Frees v1 once TX 10 ends", "warn", "retry")
        .arrow(222, 83, 284, 83, "read", "read")
        .arrow(222, 165, 284, 165, "write", "write")
        .arrow(458, 88, 502, 114, "reap", "repl", None, ldy=-10)
        .legend(18, 228, 664, [("#0F766E", "dash", "Dashed = Non-blocking Read"), ("#3730A3", "line", "Solid = New Version Write"), ("#B45309", "dot", "Dotted = Later VACUUM Cleanup")])
        .to_svg()
    )

    # 7. Optimistic concurrency retry loop
    d7 = (
        ProC4(700, 260)
        .card(18, 72, 148, 80, "1. Read Row", "version = 3", "Load stock + version", "actor", "search")
        .card(192, 72, 152, 80, "2. Update SQL", "WHERE version = 3", "No lock held in UI", "service", "code")
        .card(370, 72, 148, 80, "3. Check Rows", "rowcount == 0?", "Did someone edit?", "warn", "question")
        .card(544, 72, 138, 80, "4. Reload & Retry", "version = 4", "Safe backoff loop", "sec", "retry")
        .arrow(166, 112, 192, 112, "", "write", 1)
        .arrow(344, 112, 370, 112, "", "write", 2)
        .arrow(518, 112, 544, 112, "clash", "err", 3)
        .outcome_bar(18, 214, 664, "OPTIMISTIC LOCK: Zero long locks during user think-time — safe retries on conflict.")
        .to_svg()
    )

    # 8. Decision tree: picking isolation & locking
    d8 = (
        ProC4(700, 280)
        .boundary(18, 16, 664, 214, "DECISION GUIDE  ·  MATCH ISOLATION & LOCKING TO BUSINESS RISK")
        .card(36, 48, 196, 74, "Analytics / Blogs", "Low conflict risk", "Pick: Read Committed", "info", "chart")
        .card(252, 48, 196, 74, "Consistent Reports", "Needs fixed snapshot", "Pick: Repeatable Read", "edge", "layers")
        .card(468, 48, 196, 74, "Money / Ledgers", "Zero anomalies ok", "Pick: Serializable (SSI)", "err", "shield" if False else "lock")
        .card(140, 138, 200, 74, "Rare Row Clashes", "User edits / CMS", "Optimistic (version col)", "sec", "retry")
        .card(368, 138, 200, 74, "Hot Flash-Sale Row", "100s fight 1 seat", "Pessimistic (FOR UPDATE)", "warn", "firewall")
        .legend(18, 240, 664, [("#0284C7", "box", "Low Cost"), ("#0F766E", "box", "Balanced"), ("#DC2626", "box", "Strictest Correctness"), ("#D97706", "box", "High Contention")])
        .to_svg()
    )
    return [
        ("d1_crash_hook", d1),
        ("d2_vault_model", d2),
        ("d3_zero_to_acid", d3),
        ("d4_acid_layers", d4),
        ("d5_seat_race_seq", d5),
        ("d6_mvcc_versions", d6),
        ("d7_optimistic_loop", d7),
        ("d8_decision_tree", d8),
    ]


async def render_svgs(items: list[tuple[str, str]]):
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(device_scale_factor=4)
        for name, svg_txt in items:
            sp = SVG_DIR / f"{name}.svg"
            pp = PNG_DIR / f"{name}.png"
            sp.write_text(svg_txt, encoding="utf-8")
            await page.set_content(f'<html><body style="margin:0;padding:0;background:#fff;">{svg_txt}</body></html>', wait_until="load")
            el = await page.query_selector("svg")
            await el.screenshot(path=str(pp), type="png")
            auto_crop_png(pp, pad=12)
        await browser.close()
    print(f"Rendered & tightly cropped (Rule 116) {len(items)} Pro C4-Plus diagrams at 4x Retina resolution.")


# ==================== DOCX HELPERS ====================
def shade(el, fill_hex):
    el.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_borders(t, c="CBD5E1"):
    t._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{c}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{c}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{c}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{c}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{c}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{c}"/>'
        f'</w:tblBorders>'
    ))

def add_slide_link(doc, sec_num):
    """Rule 125: preview picture + clickable line under each section heading, both linked to /present."""
    links_path = OUT_DIR / "slides_013_links.json"
    if not links_path.exists():
        return
    info = json.loads(links_path.read_text(encoding="utf-8")).get(str(sec_num))
    if not info:
        return

    # Find matching exported slide-1 preview PNG from check_deck.ps1
    checks_root = OUT_DIR / "deck_checks"
    preview_png = None
    if checks_root.exists():
        matches = sorted(checks_root.glob(f"*_-_{sec_num:02d}_*/s0001.png"))
        if matches:
            preview_png = matches[0]

    if preview_png and preview_png.exists():
        ip = doc.add_paragraph()
        ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
        ip.paragraph_format.space_before = Pt(3)
        ip.paragraph_format.space_after = Pt(1.5)
        img_run = ip.add_run()
        img_run.add_picture(str(preview_png), width=Inches(2.8))
        # Wrap picture drawing run in external hyperlink pointing to /present
        hlink = OxmlElement("w:hyperlink")
        hlink.set(qn("r:id"), ip.part.relate_to(info["url"], RT.HYPERLINK, is_external=True))
        hlink.append(img_run._r)
        ip._p.append(hlink)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), p.part.relate_to(info["url"], RT.HYPERLINK, is_external=True))
    run = p.add_run(f"▶ Play the animation for section {sec_num} (press Next) — {info['slides']} slides")
    run.bold = True; run.underline = True; run.font.size = Pt(9.6); run.font.color.rgb = BLUE
    link.append(run._r)
    p._p.append(link)


def add_h2(doc, text):
    import re
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    pPr = p._p.get_or_add_pPr()
    shade(pPr, "F2F5FA")
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="30" w:space="8" w:color="3730A3"/>'
        f'</w:pBdr>'
    ))
    r = p.add_run(text)
    r.bold = True; r.font.size = Pt(13.5); r.font.color.rgb = RGBColor(0x1F, 0x3B, 0x8A)
    m = re.match(r'^(\d+)\.', text.strip())
    if m:
        add_slide_link(doc, int(m.group(1)))
    return p

def _add_with_markers(p, seg, size, color):
    """Rule 64: bold-indigo (#302E82) sequential ordering markers."""
    import re
    pat = re.compile(r'\b(Step \d+|First|Second|Third|Fourth|Fifth|Next|Finally)\b')
    pos = 0
    for m in pat.finditer(seg):
        if m.start() > pos:
            r = p.add_run(seg[pos:m.start()])
            r.font.size = Pt(size); r.font.color.rgb = color
        rm = p.add_run(m.group(0))
        rm.bold = True; rm.font.size = Pt(size); rm.font.color.rgb = INDIGO
        pos = m.end()
    if pos < len(seg):
        r = p.add_run(seg[pos:])
        r.font.size = Pt(size); r.font.color.rgb = color


def add_p(doc, text, bold_lead=None, size=10.5, after=5, color=BODY, blue_brackets=True):
    """Add a paragraph where inline (...) definitions are Blue #1D4ED8 (Rule 83)
    and ordering markers are Bold Indigo #302E82 (Rule 64)."""
    import re
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.2
    if bold_lead:
        rl = p.add_run(bold_lead)
        rl.bold = True; rl.font.size = Pt(size); rl.font.color.rgb = INDIGO
    if not blue_brackets:
        _add_with_markers(p, text, size, color)
        return p
    pos = 0
    for m in re.finditer(r'\([^()]{3,}\)', text):
        grp = m.group(0)
        if re.fullmatch(r'\([0-9A-Za-z_.,\s]{1,6}\)', grp):
            continue
        if m.start() > pos:
            _add_with_markers(p, text[pos:m.start()], size, color)
        rb = p.add_run(grp)
        rb.font.size = Pt(size); rb.font.color.rgb = BLUE
        pos = m.end()
    if pos < len(text):
        _add_with_markers(p, text[pos:], size, color)
    return p

def add_callout(doc, label, text, bg="FEF3C7", bar="D97706", label_rgb=AMBER):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.18
    pPr = p._p.get_or_add_pPr()
    shade(pPr, bg)
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="8" w:color="{bar}"/>'
        f'</w:pBdr>'
    ))
    rl = p.add_run(label + " ")
    rl.bold = True; rl.font.size = Pt(10.2); rl.font.color.rgb = label_rgb
    rb = p.add_run(text)
    rb.font.size = Pt(10.2); rb.font.color.rgb = BODY
    return p

def add_code(doc, code):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    pPr = p._p.get_or_add_pPr()
    shade(pPr, "F2F5F7")
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="8" w:color="0F766E"/>'
        f'</w:pBdr>'
    ))
    r = p.add_run(code)
    r.font.name = "Consolas"; r.font.size = Pt(8.8); r.font.color.rgb = BODY

def add_table(doc, headers, rows, widths_in):
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_borders(t)
    for ci, h in enumerate(headers):
        c = t.rows[0].cells[ci]
        c.width = Inches(widths_in[ci]); shade(c._tc.get_or_add_tcPr(), "475469")
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        cp = c.paragraphs[0]; cp.paragraph_format.space_before = cp.paragraph_format.space_after = Pt(3)
        cr = cp.add_run(h); cr.bold = True; cr.font.size = Pt(9.2); cr.font.color.rgb = WHITE
    for ri, rv in enumerate(rows, 1):
        bg = "F2F5FA" if ri % 2 == 0 else "FFFFFF"
        for ci, val in enumerate(rv):
            c = t.rows[ri].cells[ci]
            c.width = Inches(widths_in[ci]); shade(c._tc.get_or_add_tcPr(), bg)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cp = c.paragraphs[0]; cp.paragraph_format.space_before = cp.paragraph_format.space_after = Pt(2.5)
            cr = cp.add_run(val); cr.font.size = Pt(9)
            if ci == 0:
                cr.bold = True; cr.font.color.rgb = INDIGO
            else:
                cr.font.color.rgb = BODY
    sp = doc.add_paragraph(); sp.paragraph_format.space_before = sp.paragraph_format.space_after = Pt(2)

def add_fig(doc, png_path, caption, how_text, width_in=7.6):
    ip = doc.add_paragraph()
    ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ip.paragraph_format.space_before = Pt(6); ip.paragraph_format.space_after = Pt(2)
    ip.add_run().add_picture(str(png_path), width=Inches(width_in))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(0); cp.paragraph_format.space_after = Pt(4)
    cr = cp.add_run(caption); cr.italic = True; cr.font.size = Pt(9.2); cr.font.color.rgb = SLATE
    add_callout(doc, "How to read:", how_text, bg="E0F2FE", bar="0284C7", label_rgb=BLUE)


def build_docx():
    doc = Document()
    s = doc.sections[0]
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width = Inches(11); s.page_height = Inches(8.5)
    s.left_margin = s.right_margin = Inches(0.85)
    s.top_margin = s.bottom_margin = Inches(0.65)
    doc.styles["Normal"].font.name = "Roboto"
    doc.styles["Normal"].font.size = Pt(10.5)

    # Banner (Rule 101)
    bp = doc.add_paragraph()
    bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    bp.paragraph_format.space_before = Pt(0); bp.paragraph_format.space_after = Pt(8)
    shade(bp._p.get_or_add_pPr(), "0F172A")
    bp._p.get_or_add_pPr().append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="24" w:space="6" w:color="0D9488"/></w:pBdr>'))
    r1 = bp.add_run("0.13 ACID Transactions, Concurrency Control & Isolation Levels")
    r1.bold = True; r1.font.size = Pt(20); r1.font.color.rgb = WHITE
    r1.add_break()
    r2 = bp.add_run("9-Section Story Edition  ·  Pro C4-Plus Diagrams  ·  Database Fundamentals (Beginner → Production)")
    r2.bold = True; r2.font.size = Pt(10.5); r2.font.color.rgb = YELLOW

    # ---- SECTION 1 ----
    add_h2(doc, "1. The Hook & Quick Takeaway")
    add_p(doc, "Imagine you open your banking app on your phone and tap \"Send $50 to Bob\". Behind the scenes, your app sends a request (a single message asking a server to do one job) over the internet to the bank's backend (the program running on the bank's computers that handles logic and data). That program is software, running on real physical server computers in a data center—using RAM (fast temporary memory chips that forget everything if power stops) while working, and SSD drives (permanent storage chips that keep data even without power) for saved records [1][2].")
    add_p(doc, "To move $50 from you to Bob, the bank's database (the organized program that stores everyone's account balances in tables) cannot do just one step. It actually has to run two separate steps: Step 1 subtracts $50 from Alice's row (your account record), and Step 2 adds $50 to Bob's row. Now picture what happens if a power cut kills that server right after Step 1 finishes, before Step 2 even starts. Alice already lost $50, Bob received $0, and $50 vanished from the world—with no error message anywhere to warn you.")
    add_p(doc, "A second problem hits even when the server never crashes. Imagine an airline has exactly 1 window seat left (Seat 12A). Maya in Dhaka and Leo in London both tap \"Book 12A\" at the exact same millisecond. Because both requests arrive at overlapping moments (called concurrency—two or more users hitting the same data at the same time), both servers check the database, both read status = open, and both write their passenger's name. Now two real people hold confirmed boarding passes for one single chair.")
    add_p(doc, "This entire note teaches the two shields real databases use to stop both disasters: transactions (bundling related steps into one all-or-nothing unit protected by ACID guarantees) and isolation levels (safety settings that decide how strongly overlapping users are separated so they cannot overwrite or mislead each other). Keep both stories—the vanishing $50 and the double-booked Seat 12A—in your head as you read.")
    add_callout(doc, "TL;DR (3 Things to Remember):", "1) A transaction glues multi-step work into one all-or-nothing switch—either every edit succeeds, or zero edits stay (ACID).  2) Isolation levels stop overlapping users from reading unfinished drafts, losing updates, or booking the same seat twice.  3) In production, keep transactions short, catch retry error 40001, and never call slow external APIs (like Stripe or email) while holding a database lock.", bg="EEF2FF", bar="3730A3", label_rgb=INDIGO)
    add_fig(doc, PNG_DIR / "d1_crash_hook.png", "Diagram 1: Why separate SQL statements lose $50 on a sudden crash.", "Follow the numbered arrows left to right. Step 2 executes the debit, Step 3 crashes before the credit, and the result leaves accounts broken.")
    add_fig(doc, PHOTOS_DIR / "nfcpay.jpg", "Photo 1: A contactless payment—both accounts must update together or neither should. " + CREDITS["nfcpay"], "Real-world tap-to-pay depends on atomic database transactions behind the scenes.", width_in=4.2)

    # ---- SECTION 2 ----
    add_h2(doc, "2. The Mental Model & Basics")
    add_p(doc, "Picture a careful bank clerk working inside a locked vault with a big paper ledger (the master record book holding every customer's balance). Before erasing or changing any number in that master ledger, the clerk writes every step of a transfer—both \"subtract $50 from Alice\" and \"add $50 to Bob\"—onto a private scratch sheet. If the clerk suddenly faints halfway through copying that sheet into the main ledger, the night manager throws away the half-finished edit so neither line takes effect (this is Atomicity—all steps succeed together or zero steps happen).")
    add_p(doc, "Next, a rule painted on the vault wall says balances may never go below zero. When the clerk finishes copying, that rule must still be true (this is Consistency—every rule holds before and after). While two clerks serve different customers at the same moment, they shut their booth doors so neither clerk peeks at the other's half-written pencil marks (this is Isolation—overlapping work stays cleanly separated). Finally, once the clerk stamps DONE in permanent ink and locks the ledger inside a fireproof steel safe, even a fire cannot erase it (this is Durability—confirmed work survives crashes and power loss).")
    add_fig(doc, PNG_DIR / "d2_vault_model.png", "Diagram 2: Bank vault mental model mapped directly to the four letters of ACID.", "Scan each card left to right: the top title is the vault analogy; the colored pill below it names the exact database guarantee.")
    add_p(doc, "\"An SQL-transaction (transaction) is a sequence of executions of SQL-statements that is atomic with respect to recovery. That is to say: either the execution result is completely successful, or it has no effect on any SQL-schemas or SQL-data.\" [1]", bold_lead="Official definition of SQL-transaction (ISO/IEC 9075 SQL-92, section 3.1): ", blue_brackets=False)
    add_p(doc, "Every SQL statement placed between BEGIN and COMMIT is glued together into one indivisible package. If every statement finishes, the whole bundle saves; if even one statement fails or the server crashes, the database rolls everything back as if none of them ever ran.", bold_lead="In simple words: ")
    add_p(doc, "\"The four levels of transaction isolation are defined in terms of the phenomena that must not occur between concurrent transactions: dirty read, non-repeatable read, phantom read, and serialization anomaly.\" [2]", bold_lead="Official definition of transaction isolation (PostgreSQL 17, section 13.2): ", blue_brackets=False)
    add_p(doc, "Isolation levels are safety settings that decide which messy overlap surprises (such as reading half-finished data or seeing a row change mid-calculation) your database is allowed or forbidden to show you.", bold_lead="In simple words: ")
    add_table(doc, ["Word", "Plain Meaning", "Everyday Comparison"], [
        ["Transaction", "A bundled group of SQL reads and writes treated as one unit", "One sealed envelope of instructions"],
        ["Commit / Rollback", "Save all changes permanently / cancel and undo every step", "Stamp FINAL / rip up the draft"],
        ["Concurrent", "Two or more requests running during overlapping time", "Two clerks serving at once"],
        ["Constraint", "A rule checked automatically on every write (e.g. balance >= 0)", "A bouncer enforcing house rules"],
        ["Lock", "A temporary software flag restricting who can edit a row", "A BUSY sign on a fitting room"],
        ["WAL (Write-Ahead Log)", "An append-only journal written to SSD before reporting commit", "An airplane black-box recorder"],
        ["Snapshot", "A frozen view of committed rows at one exact instant", "A photo of a live scoreboard"],
    ], [1.7, 3.8, 3.7])
    add_p(doc, "Database pioneer Jim Gray formalized atomic, recoverable transactions at IBM System R in the 1970s [3]. In 1983, Theo Härder and Andreas Reuter coined the catchy acronym ACID (Atomicity, Consistency, Isolation, Durability) so engineers could compare databases with one checklist [4]. Nine years later, the ANSI/ISO SQL-92 standard formally defined the four isolation levels [1].", bold_lead="Origin & name: ")

    # ---- SECTION 3 ----
    add_h2(doc, "3. Step-by-Step Buildup (Zero to Scale)")
    add_p(doc, "Notice that ACID is not four random textbook words—each letter was invented because a simpler database broke in a painful, expensive way. Start with raw SQL in Stage 1 and watch each new safety layer solve the exact failure of the stage right before it:")
    add_fig(doc, PNG_DIR / "d3_zero_to_acid.png", "Diagram 3: Building ACID step by step—each upgrade stops one real disaster.", "Read stages 1 through 5 left to right. Notice each new box solves the exact failure of the stage right before it.")
    add_p(doc, "At Stage 1, your app sends two separate UPDATE statements with no wrapper—a crash between them erases $50. At Stage 2, wrapping them inside BEGIN and COMMIT adds Atomicity so half-done edits undo automatically. At Stage 3, adding schema constraints (database rules like CHECK balance >= 0 and foreign keys linking orders to real customers) adds Consistency so bad data cannot slip in. At Stage 4, adding locks or snapshots brings Isolation so simultaneous buyers stop colliding on Seat 12A. Finally, at Stage 5, flushing a Write-Ahead Log (WAL—a sequential journal file saved onto physical SSD storage before replying OK) adds Durability so committed money survives a sudden power cut [2][6].")
    add_table(doc, ["Stage", "What Broke Before It", "What We Add", "Where It Lives in HLD"], [
        ["1. Raw SQL", "Crash between debit & credit loses $50", "Nothing yet (baseline)", "Unprotected app code"],
        ["2. Atomicity", "Partial writes survive failures", "BEGIN / COMMIT / ROLLBACK", "DB Transaction Engine"],
        ["3. Consistency", "Negative balances & ghost IDs slip in", "CHECK, FK, UNIQUE, NOT NULL", "Schema & App Rules"],
        ["4. Isolation", "Two buyers book the exact same seat", "Locks, 2PL, or MVCC snapshots", "Concurrency Controller"],
        ["5. Durability", "Power cut wipes committed RAM rows", "Write-Ahead Log + fsync to SSD", "Storage & Recovery Layer"],
    ], [1.4, 2.8, 2.6, 2.4])

    # ---- SECTION 4 ----
    add_h2(doc, "4. The Parts & How It Works Inside")
    add_p(doc, "Inside a real database engine like PostgreSQL or MySQL InnoDB, all four ACID guarantees cooperate during every single transaction. Atomicity relies on an undo record or transaction ID tag so half-finished writes remain invisible if you roll back. Consistency checks every schema rule (primary keys, unique indexes, foreign keys, and CHECK expressions) before approving the commit. Isolation shields overlapping users from seeing each other's drafts. Durability calls fsync (an operating-system command that forces data out of volatile RAM caches down onto permanent SSD chips) before your app ever sees \"Transfer complete\" [2][5].")
    add_fig(doc, PNG_DIR / "d4_acid_layers.png", "Diagram 4: The four ACID guarantees, their job, and the engine tool behind each.", "Scan each row top to bottom: Letter → Job → Mechanism → Guarantee badge.")
    add_callout(doc, "Pause & Guess:", "Flight 402 has 1 window seat left (12A). Maya locks row 12A with SELECT ... FOR UPDATE. One millisecond later, Leo runs the same query. Does Leo get an error immediately, overwrite Maya, or wait? (Scroll down to Diagram 5!)", bg="FEF3C7", bar="D97706", label_rgb=AMBER)
    add_fig(doc, PNG_DIR / "d5_seat_race_seq.png", "Diagram 5: Maya vs. Leo racing for Seat 12A under row locking.", "Follow the numbered swimlane steps 1 → 4 top to bottom. Rounded pills show lock state and the dark bottom bar gives the exact outcome.")

    add_p(doc, "When two transactions overlap without strong enough isolation, five famous bugs appear. A dirty read (reading a row modified by another user before they commit) misleads you if they roll back. A non-repeatable read (reading the same existing row twice inside one transaction and getting two different values because someone committed a change in between) breaks multi-step math. A phantom read (running the same range search twice and seeing brand-new matching rows appear) alters totals mid-report. A lost update (two users reading count=10, both adding 1 locally, and both writing 11) silently erases one increment. And write skew (two transactions reading the same shared rule, then each updating a different row so together they break it—like both on-call doctors marking themselves off call at once) slips past even snapshot-based reads [2][6].", bold_lead="The 5 concurrency anomalies to know: ")
    add_p(doc, "To stop those anomalies without freezing the whole server, modern engines combine three tools. First, two-phase locking (2PL—a pessimistic rule where a transaction collects all locks it needs during a growing phase and releases them only after finishing) prevents two writers from touching the same row together. Second, a deadlock detector (a background watchman checking a wait-for graph—a map of who waits on whom—to spot closed loops like A waiting for B while B waits for A) automatically aborts one victim transaction so the other finishes. Third, MVCC (Multi-Version Concurrency Control—instead of overwriting a row in place, each write creates a brand-new row version stamped with transaction IDs called xmin and xmax in PostgreSQL) lets readers keep reading the old committed snapshot so readers never block writers and writers never block readers [2][5].", bold_lead="How the engine implements isolation: ")
    add_fig(doc, PNG_DIR / "d6_mvcc_versions.png", "Diagram 6: How MVCC serves old snapshots while writers create new row versions.", "Notice the line styles: dashed teal = non-blocking read, solid indigo = new row write, dotted amber = later VACUUM cleanup.")
    add_fig(doc, PHOTOS_DIR / "rl_ram.jpg", "Photo 2: Physical RAM stick—fast temporary workspace that empties on power loss, which is why Durability flushes WAL to SSD. " + CREDITS["rl_ram"], "RAM handles active reads/writes quickly; SSD persistence guarantees Durability.", width_in=4.2)

    add_table(doc, ["Isolation Level", "Dirty Read", "Non-Repeatable Read", "Phantom Read", "Write Skew"], [
        ["Read Uncommitted", "Allowed (Postgres treats as RC)", "Allowed", "Allowed", "Allowed"],
        ["Read Committed (Postgres default)", "Prevented", "Allowed", "Allowed", "Allowed"],
        ["Repeatable Read (MySQL default)", "Prevented", "Prevented", "SQL-92: Allowed · PG: Prevented", "Possible"],
        ["Serializable (SSI)", "Prevented", "Prevented", "Prevented", "Prevented"],
    ], [2.4, 1.8, 1.6, 2.0, 1.4])
    add_callout(doc, "Going Deeper (Senior Tip):", "Long-open transactions silently kill MVCC databases! Because active snapshots pin old row versions in memory and disk, one forgotten idle session blocks VACUUM (PostgreSQL's background garbage collector that removes dead row versions) and causes table bloat (tables swelling with dead copies until every query slows down). Always set lock_timeout, statement_timeout, and idle_in_transaction_session_timeout in production.", bg="EEF2FF", bar="3730A3", label_rgb=INDIGO)

    # ---- SECTION 5 ----
    add_h2(doc, "5. Real-World Scenario & Code")
    add_p(doc, "Let us put everything together in one real bank transfer written in SQL. The trick to notice is ORDER BY id FOR UPDATE (locking both account rows in ascending ID order—lowest ID first). Why? Because if Alice transfers to Bob at the exact same moment Bob transfers to Alice, both transactions still ask for row 101 before row 202—making a deadlock mathematically impossible.")
    add_code(doc, "-- transfer.sql: deadlock-safe bank transfer\nBEGIN;\nSELECT balance FROM accounts WHERE id IN (101, 202) ORDER BY id FOR UPDATE;\nUPDATE accounts SET balance = balance - 50 WHERE id = 101 AND balance >= 50;\n-- Verify rowcount == 1 in app code (otherwise ROLLBACK)\nUPDATE accounts SET balance = balance + 50 WHERE id = 202;\nCOMMIT;")
    add_p(doc, "What if a user spends 30 seconds thinking on a shopping checkout page before clicking Buy? Holding a pessimistic lock (locking the row upfront before editing so others must wait) during human think-time would stall other shoppers. Instead, use optimistic concurrency control (assuming conflicts are rare, letting everyone edit freely without locks, and checking a version column at save time to catch stale edits):")
    add_code(doc, "# optimistic_update.py: lock-free version check\ndef buy_item(cursor, item_id, expected_version):\n    cursor.execute(\n        \"UPDATE inventory SET stock = stock - 1, version = version + 1 \"\n        \"WHERE id = %s AND version = %s AND stock > 0\",\n        (item_id, expected_version),\n    )\n    if cursor.rowcount == 0:\n        raise RuntimeError(\"Conflict or out of stock: reload and retry\")")
    add_p(doc, "Line by line: expected_version works like a freshness seal. If another shopper bought the item a millisecond earlier and bumped version from 3 to 4, our WHERE version = 3 condition matches zero rows (rowcount == 0), so our code politely reloads fresh data and retries instead of silently overwriting their purchase.")
    add_fig(doc, PNG_DIR / "d7_optimistic_loop.png", "Diagram 7: Optimistic concurrency check-and-retry loop.", "Read steps 1 → 4 left to right. A conflict returns 0 updated rows, triggering a clean reload and retry.")
    add_p(doc, "Always wrap SERIALIZABLE and optimistic transactions inside a bounded retry loop (trying again up to 3 times with short random delays) whenever PostgreSQL raises SQLSTATE 40001 (serialization_failure—meaning two overlapping transactions clashed in a way that cannot run serially) or 40P01 (deadlock_detected—meaning the deadlock detector aborted one victim). And remember: a single-threaded test can never catch race conditions! Always spawn two parallel threads hitting the exact same test row at the exact same millisecond.", bold_lead="Error handling & testing rule: ")

    # ---- SECTION 6 ----
    add_h2(doc, "6. 3 AM Failures & Beginner Mistakes")
    add_p(doc, "Most real-world database outages tied to transactions fall into five repeatable patterns. Bookmark this playbook table—it pairs each 3 AM symptom directly with its root cause and fastest safe fix:")
    add_table(doc, ["Symptom / Mistake", "Why It Breaks", "Fast Recovery / Better Habit"], [
        ["API hangs with 504 timeouts", "Transaction holds row lock during slow Stripe/email HTTP call", "Kill blocking PID; move HTTP calls outside BEGIN...COMMIT"],
        ["Frequent deadlock_detected (40P01)", "Two code paths lock rows A & B in opposite orders", "Always sort IDs (ORDER BY id FOR UPDATE) + retry loop"],
        ["Disk explodes & queries crawl", "Forgotten idle-in-transaction session blocks MVCC VACUUM", "Kill old idle sessions; set idle_in_transaction_session_timeout"],
        ["Silent negative stock / double-spend", "Check-then-act under READ COMMITTED without lock", "Use atomic UPDATE ... WHERE stock >= qty or FOR UPDATE"],
        ["Missing hospital on-call rule", "Assumed REPEATABLE READ stops write skew across 2 rows", "Use SERIALIZABLE or lock a shared parent row"],
    ], [2.6, 3.2, 3.4])

    # ---- SECTION 7 ----
    add_h2(doc, "7. When to Use, Trade-offs & Close Relatives")
    add_p(doc, "Stricter isolation is not free: it costs extra dependency tracking and occasional retry loops when busy rows collide. A good system designer matches isolation strictness directly to the real cost of a mistake—blogs and click counters happily run on fast Read Committed, whereas bank ledgers and gift-card redemptions pay the small retry cost of Serializable (SSI). Similarly, use optimistic versioning when clashes are rare, and pessimistic FOR UPDATE locking when hundreds of shoppers fight over one hot flash-sale item.")
    add_fig(doc, PNG_DIR / "d8_decision_tree.png", "Diagram 8: Picking isolation level and locking strategy by risk and contention.", "Top row picks isolation level by risk; bottom row picks optimistic vs. pessimistic locking by clash frequency.")
    add_p(doc, "In system design interviews, candidates often confuse single-database ACID with related multi-service patterns. Keep these four close relatives cleanly separated:")
    add_table(doc, ["Close Relative", "How It Differs from Single-DB ACID"], [
        ["BASE (Basically Available, Soft state, Eventual consistency)", "Used by distributed NoSQL stores that prioritize staying online over strict immediate consistency"],
        ["2-Phase Commit (2PC)", "Coordinates one atomic commit across multiple separate databases—much slower and fragile on network failure"],
        ["Saga Pattern", "Replaces cross-service locks with a chain of local ACID transactions plus compensating undo steps if a later step fails"],
        ["Idempotency Keys", "Unique request tokens that stop a retried HTTP call (like tapping Pay twice on bad Wi-Fi) from running the same transaction twice"],
    ], [2.7, 6.5])

    # ---- SECTION 8 ----
    add_h2(doc, "8. Interview Q&A & Quick Recall")
    add_p(doc, "A strong interview answer follows a simple formula: name the exact anomaly, sketch a tiny 2-transaction timeline (T1 vs. T2), give the fix, and state the trade-off. Test yourself on this classic trap first before peeking at the table below:")
    add_callout(doc, "Pause & Guess (Classic Interview Trap):", "Under PostgreSQL REPEATABLE READ, Alice and Bob are both on call (count = 2). Alice runs TX1 marking herself off call; Bob runs TX2 marking himself off call at the same moment. Both succeed! What anomaly is this, and why didn't REPEATABLE READ stop it?", bg="FEF3C7", bar="D97706", label_rgb=AMBER)
    add_table(doc, ["Question", "Crisp Interview Answer"], [
        ["Answer to Pause & Guess above", "Write skew! Both read count=2 from the same snapshot and updated DIFFERENT rows. Fix: SERIALIZABLE (SSI) or lock a shared shift row."],
        ["Non-repeatable vs. Phantom read?", "Non-repeatable: an EXISTING row changed value. Phantom: NEW rows appeared matching your range query."],
        ["How does Postgres handle READ UNCOMMITTED?", "It upgrades it to READ COMMITTED—MVCC never exposes uncommitted rows, so dirty reads cannot happen."],
        ["How do you prevent deadlocks?", "Lock rows in a consistent sorted order, keep transactions short, set timeouts, and retry 40P01."],
        ["Why is MVCC faster than 2PL for reads?", "Readers read an older committed snapshot—they never wait for writers, and writers never wait for readers."],
    ], [3.0, 6.2])

    # ---- SECTION 9 ----
    add_h2(doc, "9. References")
    refs = [
        "[1] ISO/IEC 9075 (SQL-92), Database Language SQL, section 3.1 (SQL-transaction definition and isolation levels). https://en.wikipedia.org/wiki/SQL-92",
        "[2] PostgreSQL Global Development Group, PostgreSQL 17 Documentation, Chapter 13.2: Transaction Isolation (and 13.1 MVCC). https://www.postgresql.org/docs/current/transaction-iso.html",
        "[3] Jim Gray, \"The Transaction Concept: Virtues and Limitations\", Proceedings of VLDB, 1981.",
        "[4] Theo Härder and Andreas Reuter, \"Principles of Transaction-Oriented Database Recovery\", ACM Computing Surveys, Vol. 15, No. 4, 1983.",
        "[5] MySQL 8.4 Reference Manual, InnoDB Locking and Transaction Model. https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-transaction-model.html",
        "[6] Martin Kleppmann, Designing Data-Intensive Applications, Chapter 7: Transactions, O'Reilly Media, 2017.",
    ]
    for ref in refs:
        add_p(doc, ref, size=9.2, after=2.5, color=SLATE)

    doc.save(str(DOCX_PATH))
    print(f"Saved 9-Section showcase docx: {DOCX_PATH}")


if __name__ == "__main__":
    items = build_diagrams()
    asyncio.run(render_svgs(items))
    build_docx()
