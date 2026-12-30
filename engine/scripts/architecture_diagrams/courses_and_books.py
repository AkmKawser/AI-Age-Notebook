"""Draws architecture/architecture image/courses_and_books.png. Run: python engine/scripts/architecture_diagrams/courses_and_books.py"""
import sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "engine" / "scripts"))
OUT = str(REPO / "architecture" / "architecture image" / "courses_and_books.png")
from alex_xu_diagrams import wrap_svg, tier_box, _text
from alex_xu_patterns import icon, step_circle, arrow_head
from copyright_mark import marked_svg, STRIP
from watch_diagram_overlap import check, trim
from playwright.sync_api import sync_playwright

W, H = 1360, 700
BLUE, GREEN, PURPLE = "#2F6690", "#1E7B1E", "#6B4C9A"
s = []
def t(x, y, text, size=14, weight=400, color="#111111", anchor="middle"):
    s.append(_text(x, y, text, size, color, anchor, weight))
def path(*pts):
    s.append('<path d="M' + " L".join(f"{x},{y}" for x, y in pts) + f'" fill="none" stroke="{BLUE}" stroke-width="1.7"/>')
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    s.append(arrow_head(bx, by, (bx > ax) - (bx < ax), (by > ay) - (by < ay), BLUE))
def node(cx, cy, kind, title, sub="", sub2="", num=None):
    s.append(icon(kind, cx, cy, 0.85))
    t(cx, cy + 56, title, 15, 700)
    if sub: t(cx, cy + 76, sub, 13, color="#555555")
    if sub2: t(cx, cy + 94, sub2, 13, color="#555555")
    if num: s.append(step_circle(cx - 52, cy - 30, num))

t(30, 40, "How a course, book, random file, or URL becomes a note", 19, 700, anchor="start")

s.append(tier_box(20, 70, 250, 610, "", GREEN))
t(145, 96, "YOU GIVE", 16, 700, GREEN)
node(145, 165, "app", "Course folder", ".md lessons, PDFs", "Google Drive")
node(145, 305, "document", "PDF book", "Google Drive")
node(145, 445, "disk", "Random file", "Ingestion/Random/")
node(145, 585, "wifi", "URL", "any link (Drive / web)", "docs, video, blog, repo")
path((270, 360), (375, 360))

node(430, 360, "gear", "Agent asks", "which subject", "and topic?", num=1)
node(430, 150, "table", "Source Links", "tab in the", "Master Index", num=2)
path((430, 320), (430, 270))
path((485, 360), (625, 360))

node(690, 360, "layers", "Universal Bundle", "ingest_universal_source.py", "text + key source images", num=3)
node(940, 360, "search", "Visuals & Concepts", "extract_md_visuals.py", "contact sheet + checklist", num=4)
path((755, 360), (875, 360))
node(1200, 360, "document", "Write & Animate", "Zero-to-Senior Doc +", "recreated Slides anims", num=5)
path((1005, 360), (1140, 360))
node(1200, 570, "ok", "Audit & Publish", "Cold-Read + completeness,", "in-place Google Drive", num=6)
path((1200, 462), (1200, 532))

s.append(tier_box(560, 130, 510, 130, "", PURPLE))
t(815, 165, "Local scratch bundle (never pushes raw course images)", 15, 700, PURPLE)
t(815, 192, "source_bundle.json + key_visuals_contact_sheet.png", 13.5)
t(815, 214, "deduplicates 90+ video frames into ~8–15 key diagrams", 13, color="#555555")
path((690, 320), (690, 262))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": W, "height": H + STRIP}, device_scale_factor=3)
    pg.set_content("<body style='margin:0'>" + wrap_svg("".join(s), W, H) + "</body>")
    print("defects:", check(pg))  # measured before the faint copyright mark, which lies over everything on purpose
    pg.set_content("<body style='margin:0'>" + marked_svg("".join(s), W, H) + "</body>")
    pg.screenshot(path=OUT)
    b.close()
trim(OUT)
