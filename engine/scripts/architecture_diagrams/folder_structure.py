"""Draws architecture/architecture image/folder_structure.png. Run: python engine/scripts/architecture_diagrams/folder_structure.py"""
import asyncio, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "engine" / "scripts"))
OUT = str(REPO / "architecture" / "architecture image" / "folder_structure.png")
from alex_xu_diagrams import wrap_svg, tier_box, _text
from copyright_mark import marked_svg, STRIP
from alex_xu_patterns import icon, arrow_head
from watch_diagram_overlap import trim
from playwright.async_api import async_playwright

W, H = 1600, 1030
B, G, P, T, R = "#2F6690", "#1E7B1E", "#6B4C9A", "#0F756E", "#C2410C"
s = []
def t(x, y, text, size=15, anchor="middle", weight=400, color="#111111"):
    s.append(_text(x, y, text, size, color, anchor, weight))
def line(pts, head=False):
    s.append('<path d="M' + " L".join(f"{x},{y}" for x, y in pts) + '" fill="none" stroke="#2F6690" stroke-width="1.8"/>')
    if head:
        x, y = pts[-1]; s.append(arrow_head(x, y, 0, 1, "#2F6690"))
def card(x, y, color, kind, name, purpose, rows):
    s.append(tier_box(x, y, 360, 350, "", color))
    s.append(icon(kind, x + 180, y + 46, 0.7))
    t(x + 180, y + 102, name, 20, weight=700, color=color)
    t(x + 180, y + 128, purpose, 13.5, color="#555555")
    for i, (text, tag) in enumerate(rows):
        yy = y + 166 + i * 34
        t(x + 22, yy, text, 14.5, "start", color=R if tag else "#111111", weight=700 if tag else 400)
        if tag:
            t(x + 340, yy, tag, 11.5, "end", weight=700, color=R)

s.append(tier_box(16, 16, 1568, 998, "", "#3FB0CE"))
t(40, 52, "Local project folder", 21, "start", 700)
t(1560, 52, "Notes and slides stay on Google Drive.", 14, "end", color="#555555")
s.append(icon("layers", 800, 82, 0.8))
t(800, 140, "AI-Age-Notebook/", 20, weight=700)
t(800, 164, "README.md   AGENTS.md   CLAUDE.md   LICENSE", 14, color="#444444")
xs = [40, 426, 812, 1198]
line([(800, 180), (800, 582)])
line([(xs[0] + 180, 196), (xs[3] + 180, 196)])
for x in xs:
    line([(x + 180, 196), (x + 180, 214)], True)
line([(800, 196), (800, 214)])
card(xs[0], 216, B, "document", "chat/", "history only", [
    ("chatLog.md", "")])
card(xs[1], 216, G, "disk", "Ingestion/", "what you give in", [
    ("Random/  (dropped files)", "")])
card(xs[2], 216, P, "gear", "engine/", "code that does the work", [
    ("scripts/  (all the code)", ""), ("subjects/  (one per subject)", ""),
    ("diagram_style/  (icons, shapes)", ""), ("SCRIPTS_CATALOG.md", "")])
card(xs[3], 216, T, "search", "topics/", "study material, by subject", [
    ("system-design/", ""), ("      0.FUNDAMENTALS, 1.LLD, 2.HLD", ""), ("      Master Outline (.docx)", ""),
    ("artificial-intelligence/", ""), ("science-of-coding/", "")])
line([(xs[0] + 180, 582), (xs[3] + 180, 582)])
for cx in [x + 180 for x in xs]:
    line([(cx, 582), (cx, 606)], True)
card(xs[0], 608, R, "document", "rules/", "what every agent follows", [
    ("universal_rules.md", ""), ("rules-system_design.md", "")])
card(xs[1], 608, B, "app", "architecture/", "how the project is built", [
    ("architecture.md", ""), ("folderstructure.md", ""), ("diagram_style_guide.md", ""), ("filenaming.md", ""), ("architecture image/  (these pictures)", "")])
card(xs[3], 608, "#0F766E", "layers", "multi_agent/", "6-agent specialist pipeline", [
    ("agents/  (01..06 roles)", ""), ("config.json  (Neon High pins)", ""), ("schemas/handoff_contract.md", ""), ("Archived/  (legacy backups)", "")])

card(xs[2], 608, G, "document", "documentation/", "explanations", [
    ("scripts/SCRIPTS.md", ""), ("      what each script does", "")])

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H + STRIP}, device_scale_factor=4)
        await pg.set_content("<body style='margin:0'>" + marked_svg("".join(s), W, H) + "</body>")
        await pg.screenshot(path=OUT)
        await b.close()
    trim(OUT)
asyncio.run(main())
