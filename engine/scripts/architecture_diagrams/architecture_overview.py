"""Draws architecture/architecture image/architecture_overview.png. Run: python engine/scripts/architecture_diagrams/architecture_overview.py"""
import asyncio, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "engine" / "scripts"))
OUT = str(REPO / "architecture" / "architecture image" / "architecture_overview.png")
from alex_xu_diagrams import wrap_svg, tier_box, _text
from alex_xu_patterns import icon, step_circle, arrow_head, box
from watch_diagram_overlap import trim
from playwright.async_api import async_playwright

W, H = 1580, 1000
s = []
def t(x, y, text, size=13.5, anchor="middle", weight=400, color="#111111"):
    s.append(_text(x, y, text, size, color, anchor, weight))
def path(pts, color="#2F6690", dash=False):
    s.append('<path d="M' + " L".join(f"{x},{y}" for x, y in pts) + f'" fill="none" stroke="{color}" stroke-width="1.7"'
             + (' stroke-dasharray="7 5"' if dash else '') + '/>')
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    s.append(arrow_head(bx, by, (bx > ax) - (bx < ax), (by > ay) - (by < ay), color))
def node(cx, cy, kind, title, sub="", sub2="", num=None):
    s.append(icon(kind, cx, cy, 0.85))
    t(cx, cy + 56, title, 14.5, weight=700)
    if sub: t(cx, cy + 75, sub, 12.5, color="#555555")
    if sub2: t(cx, cy + 92, sub2, 12.5, color="#555555")
    if num: s.append(step_circle(cx - 46, cy - 30, num))

O = "#B45309"
s.append(tier_box(20, 20, 1540, 960, "", "#3FB0CE"))
t(42, 52, "Architecture: instructions, data ingestion and publishing", 18, "start", 700)

s.append(tier_box(36, 200, 300, 690, "", "#2F6690"))
t(186, 226, "DATA INGESTION", 17, weight=700, color="#2F6690")
def group(y, h, title, sub, color, items):
    s.append(tier_box(50, y, 272, h, "", color))
    t(186, y + 26, title, 15.5, weight=700, color=color)
    t(186, y + 45, sub, 12.5, color="#555555")
    for iy, k, a, b in items:
        s.append(icon(k, 92, iy, 0.65))
        t(132, iy - 3, a, 14.5, "start", 700); t(132, iy + 16, b, 12.5, "start", color="#555555")
group(238, 355, "User sources", "you give these", "#1E7B1E", [
    (320, "document", "Book", "Drive link"), (398, "app", "Course", "Drive link"),
    (476, "disk", "Random", "Ingestion/Random/"), (554, "wifi", "URL", "any link (Drive / web)")])
group(608, 245, "Agent sources", "the agent gets these itself", "#6B4C9A", [
    (693, "wifi", "Web research", "search + page tools"), (798, "chip", "Training knowledge", "never cited")])

# instructions
node(480, 140, "gear", "Claude", "reads CLAUDE.md")
node(720, 140, "document", "CLAUDE.md", "only imports AGENTS.md")
node(960, 140, "document", "AGENTS.md", "shared instructions")
node(1200, 140, "gear", "Antigravity, others", "read AGENTS.md")
path([(540, 140), (660, 140)])
path([(780, 140), (900, 140)])
t(840, 128, "imports", 13)
path([(1135, 140), (1020, 140)])
node(960, 350, "document", "Rules", "universal_rules.md", "+ rules-system_design.md")
path([(960, 250), (960, 310)])
t(975, 285, "says what to read", 13, "start")
path([(900, 350), (480, 350), (480, 535)])
t(690, 338, "the agent follows them", 13)
path([(1040, 350), (1200, 350), (1200, 535)])
t(1125, 338, "partly checked by", 13)

# work
node(480, 580, "gear", "Dual-Mode Agent", "HITL: Single vs Multi-Agent", "asks subject and topic")
node(720, 580, "search", "Layer 1: Ingest", "concepts + source images", "ingest_universal_source.py")
node(960, 580, "document", "Layer 2: Write", "Zero-to-Senior Doc +", "4K visuals & Slides")
node(1200, 580, "ok", "Layer 3: Audit", "Cold-Read + completeness", "audit_master_sheet.py")
node(1440, 580, "disk", "Google Drive", "Docs, /present Slides,", "Master Sheet + .trash")
path([(338, 580), (420, 580)])
for a, b in [(540, 660), (780, 900), (1020, 1140), (1260, 1380)]:
    path([(a, 580), (b, 580)])
t(1320, 568, "publish", 13)
node(480, 815, "table", "Note Sources", "Source Type + clickable links", "Concept % + Course summary")
path([(460, 685), (460, 775)]); path([(500, 775), (500, 685)])
t(445, 735, "save", 12.5, "end"); t(515, 735, "find", 12.5, "start")
node(740, 815, "disk", "Sheet Resource Hubs", "GitHub Repos (1,864)", "+ Online Resources Col O")
path([(560, 815), (680, 815)])
node(960, 815, "layers", "GitHub (main)", "rules, scripts, multi_agent/", "public repository")
path([(960, 670), (960, 775)])
t(975, 730, "code, rules, docs", 12.5, "start")
path([(480, 920), (480, 945), (960, 945), (960, 925)])
t(720, 963, "cloud-first Master Sheet is the single source of truth", 13)

t(1535, 960, "\u00a9 2026 AkmKawser", 16, "end", 700, "#2F6690")

s.append('<g opacity="0.10">')
for row, wy in enumerate(range(90, 1001, 150)):
    for wx in range(60 + (row % 2) * 190, 1600, 380):
        s.append(f'<g transform="rotate(-28 {wx + 100} {wy})">')
        t(wx, wy, "\u00a9 AkmKawser", 34, "start", 700, "#1F4E79")
        s.append('</g>')
s.append('</g>')

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=4)
        await pg.set_content("<body style='margin:0'>" + wrap_svg("".join(s), W, H) + "</body>")
        await pg.screenshot(path=OUT)
        await b.close()
    trim(OUT)
asyncio.run(main())
