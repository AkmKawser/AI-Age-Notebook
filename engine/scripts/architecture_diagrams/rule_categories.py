"""Draws architecture/architecture image/rule_categories.png. Run: python engine/scripts/architecture_diagrams/rule_categories.py"""
import asyncio, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "engine" / "scripts"))
OUT = str(REPO / "architecture" / "architecture image" / "rule_categories.png")
from alex_xu_diagrams import wrap_svg, tier_box, _text
from copyright_mark import marked_svg, STRIP
from alex_xu_patterns import icon, arrow_head
from watch_diagram_overlap import trim
from playwright.async_api import async_playwright

W, H = 1600, 900
s = []
def t(x, y, text, size=14, anchor="middle", weight=400, color="#111111"):
    s.append(_text(x, y, text, size, color, anchor, weight))
def line(pts, head=True):
    s.append('<path d="M' + " L".join(f"{x},{y}" for x, y in pts) + '" fill="none" stroke="#2F6690" stroke-width="1.8"/>')
    if head:
        x, y = pts[-1]; s.append(arrow_head(x, y, 0, 1, "#2F6690"))
def card(x, y, color, kind, title, count, lines):
    s.append(tier_box(x, y, 340, 270, "", color))
    s.append(icon(kind, x + 170, y + 52, 0.8))
    t(x + 170, y + 112, title, 17, weight=700, color=color)
    t(x + 170, y + 150, count, 24, weight=700)
    for i, l in enumerate(lines):
        t(x + 170, y + 186 + i * 24, l, 13.5, color="#444444")

B, G, P, T, R = "#2F6690", "#1E7B1E", "#6B4C9A", "#0F756E", "#C2410C"
s.append(tier_box(20, 20, 1560, 860, "", "#3FB0CE"))
t(44, 56, "Where the rules are", 21, "start", 700)
s.append(icon("document", 800, 80, 0.8))
t(800, 140, "universal_rules.md  |  Rules 1–145, every subject", 17, weight=700)
xs = [44, 432, 820, 1208]
line([(800, 156), (800, 180)], head=False)
line([(214, 180), (1378, 180)], head=False)
for x in xs: line([(x + 170, 180), (x + 170, 208)])
card(xs[0], 210, B, "gear", "A. Process, communication", "21 rules", ["How the agent works with you", "ask first, reply in English"])
card(xs[1], 210, B, "ok", "B. Editing, document safety", "5 rules", ["Never delete or change", "what you wrote"])
card(xs[2], 210, P, "document", "C. Formatting, rendering", "23 rules", ["Fonts, tables, highlights,", "page layout"])
card(xs[3], 210, P, "app", "D. Diagrams, images", "20 rules", ["Picture style, size,", "real photos"])
card(xs[0], 540, G, "search", "E. Content: what to write", "40 rules", ["Zero-to-Senior (R145), 100% source", "images (R143) & animations (R144)"])
card(xs[1], 540, G, "disk", "F. Folders, documentation", "16 rules", ["Single README.md (R10),", "ingestion & .trash (R136)"])
card(xs[2], 540, T, "table", "G. Watchers, auto-checks", "14 rules", ["Rules gate, Sheet audit,", "10 background watchers"])
card(xs[3], 540, G, "ok", "Separate file", "7 rules", ["rules-system_design.md", "System Design only"])
# branch to the second row
line([(800, 180), (800, 510)], head=False)
line([(214, 510), (1378, 510)], head=False)
for x in xs: line([(x + 170, 510), (x + 170, 538)])
t(800, 852, "145 rule numbers in universal_rules.md (through Rule 145) + 7 System Design rules", 15, weight=700, color=R)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H + STRIP}, device_scale_factor=4)
        await pg.set_content("<body style='margin:0'>" + marked_svg("".join(s), W, H) + "</body>")
        await pg.screenshot(path=OUT)
        await b.close()
    trim(OUT)
asyncio.run(main())
