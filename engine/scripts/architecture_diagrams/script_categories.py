"""Draws architecture/architecture image/script_categories.png. Run: python engine/scripts/architecture_diagrams/script_categories.py"""
import asyncio, collections, csv, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "engine" / "scripts"))
OUT = str(REPO / "architecture" / "architecture image" / "script_categories.png")
from alex_xu_diagrams import wrap_svg, tier_box, _text
from copyright_mark import marked_svg, STRIP
from alex_xu_patterns import icon, step_circle, arrow_head
from watch_diagram_overlap import trim
from playwright.async_api import async_playwright

W, H = 1600, 1000
s = []
rows = list(csv.DictReader((REPO / "engine" / "scripts_catalog.csv").open(encoding="utf-8-sig")))
total = collections.Counter(r["category"] for r in rows)
cores = collections.Counter(r["category"] for r in rows if r["role"] == "core")
def t(x, y, text, size=14, anchor="middle", weight=400, color="#111111"):
    s.append(_text(x, y, text, size, color, anchor, weight))
def path(pts, color="#2F6690"):
    s.append('<path d="M' + " L".join(f"{x},{y}" for x, y in pts) + f'" fill="none" stroke="{color}" stroke-width="1.8"/>')
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    s.append(arrow_head(bx, by, (bx > ax) - (bx < ax), (by > ay) - (by < ay), color))
def card(x, y, color, kind, title, what, example, category, num=None, w=300):
    allc, core = total[category], cores[category]
    s.append(tier_box(x, y, w, 230, "", color))
    s.append(icon(kind, x + w / 2, y + 52, 0.85))
    if num: s.append(step_circle(x + 30, y + 30, num))
    t(x + w / 2, y + 114, title, 18, weight=700, color=color)
    t(x + w / 2, y + 140, what, 14)
    t(x + w / 2, y + 162, example, 12.5, color="#555555")
    t(x + w / 2, y + 214, f"{allc} scripts  |  {core} core", 15, weight=700)

G, B, P, O, GR = "#1E7B1E", "#2F6690", "#6B4C9A", "#B45309", "#555555"
s.append(tier_box(20, 20, 1560, 960, "", "#3FB0CE"))
t(44, 56, f"{len(rows)} scripts in {len(total)} categories", 21, "start", 700)
t(1556, 56, "core = reused again and again  |  NEW = now works for System Design, AI and Coding", 14, "end", color=GR)

# row 1: the path of a note
t(44, 92, "The path of a note", 16, "start", 700, B)
card(44, 110, G, "disk", "1. Sources", "Ingests text + visuals", "ingest_universal_source.py", "Sources and ingestion")
card(444, 110, B, "document", "2. Note creation", "Composable 9-Section Doc", "universal_note_builder.py", "Note creation")
card(844, 110, B, "app", "3. Diagrams, pictures", "4K Pro C4-Plus + extractor", "pro_c4_diagrams.py, extract_md_visuals.py", "Diagrams and pictures")
card(1244, 110, P, "app", "4. Slides", "Zero-GIF animated decks", "universal_opener.py", "Slides", w=312)
for a, b in [(344, 444), (744, 844), (1144, 1244)]:
    path([(a, 225), (b, 225)])
# row 2
card(1244, 410, G, "ok", "5. Checking", "Must pass before publishing", "audit_source_completeness.py, audit_master_sheet.py", "Checking", w=312)
card(844, 410, O, "layers", "6. Publishing", "Puts a note into Google Docs", "publish_*.py, setup_*.py", "Publishing to Google")
card(444, 410, O, "document", "7. Editing docs, Drive", "Fixes and reorders old docs", "update_*.py, fix_*.py", "Editing existing docs and Drive")
path([(1400, 340), (1400, 410)])
path([(1244, 525), (1144, 525)])
path([(844, 525), (744, 525)])
t(794, 512, "later", 13)

# support
s.append(tier_box(44, 680, 1512, 278, "", GR))
t(800, 710, "Support: used all along the path", 16, weight=700, color=GR)
def new(cx, y, text):
    s.append(f'<rect x="{cx-118}" y="{y-15}" width="236" height="22" rx="12" fill="#FFF1E6" stroke="#C2410C"/>')
    t(cx, y + 1, text, 13, weight=700, color="#C2410C")
new(594, 294, "NEW: Composable 9-Section")
new(1400, 294, "NEW: Course Animations")
new(1400, 594, "NEW: 4-Dim & Sheet Audit")

s.append(tier_box(70, 722, 330, 230, "", "#C2410C"))
s.append(icon("table", 235, 774, 0.85))
t(235, 836, "NEW: subject settings", 18, weight=700, color="#C2410C")
t(235, 862, "engine/subjects/", 14)
t(235, 884, "System Design, AI, Coding", 12.5, color="#555555")
t(235, 926, "one file for each subject", 15, weight=700)
card(444, 722, GR, "gear", "8. Watchers, repo tools", "Sync and background checks", "watch_github_autopush.py", "Watchers and repo tools")
card(844, 722, GR, "table", "9. Shared libraries", "Code the others use", "subject.py, note_engine.py", "Shared libraries")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H + STRIP}, device_scale_factor=4)
        await pg.set_content("<body style='margin:0'>" + marked_svg("".join(s), W, H) + "</body>")
        await pg.screenshot(path=OUT)
        await b.close()
    trim(OUT)
asyncio.run(main())
