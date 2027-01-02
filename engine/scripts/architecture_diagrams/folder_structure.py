"""Draws architecture/architecture image/folder_structure.png. Run: python engine/scripts/architecture_diagrams/folder_structure.py"""
import asyncio, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "engine" / "scripts"))
OUT = str(REPO / "architecture" / "architecture image" / "folder_structure.png")
from alex_xu_diagrams import tier_box, _text
from copyright_mark import marked_svg, STRIP
from alex_xu_patterns import icon, arrow_head
from watch_diagram_overlap import trim
from playwright.async_api import async_playwright

W, H = 1920, 1030
B, G, P, T, R, O = "#2F6690", "#1E7B1E", "#6B4C9A", "#0F756E", "#C2410C", "#B45309"
s = []

def t(x, y, text, size=14.5, anchor="middle", weight=400, color="#111111"):
    s.append(_text(x, y, text, size, color, anchor, weight))

def line(pts, head=False):
    s.append('<path d="M' + " L".join(f"{x},{y}" for x, y in pts) + '" fill="none" stroke="#2F6690" stroke-width="1.8"/>')
    if head:
        x, y = pts[-1]; s.append(arrow_head(x, y, 0, 1, "#2F6690"))

def card(x, y, color, kind, name, purpose, rows):
    cw = 352
    s.append(tier_box(x, y, cw, 350, "", color))
    s.append(icon(kind, x + cw // 2, y + 46, 0.7))
    t(x + cw // 2, y + 102, name, 19, weight=700, color=color)
    t(x + cw // 2, y + 128, purpose, 13, color="#555555")
    for i, (text, tag) in enumerate(rows):
        yy = y + 166 + i * 32
        t(x + 18, yy, text, 13.5, "start", color=R if tag else "#111111", weight=700 if tag else 400)
        if tag:
            t(x + cw - 16, yy, tag, 11, "end", weight=700, color=R)

s.append(tier_box(16, 16, W - 32, H - 32, "", "#3FB0CE"))
t(40, 52, "Local project folder (4-Plane Architecture)", 21, "start", 700)
t(W - 40, 52, "Notes, PDFs & HTML decks also live on Google Drive.", 14, "end", color="#555555")
s.append(icon("layers", W // 2, 82, 0.8))
t(W // 2, 140, "Multi-Agent-Notebook/", 20, weight=700)
t(W // 2, 164, "README.md   AGENTS.md   CLAUDE.md   .gitignore   LICENSE", 14, color="#444444")

xs = [40, 412, 784, 1156, 1528]
line([(W // 2, 180), (W // 2, 582)])
line([(xs[0] + 176, 196), (xs[4] + 176, 196)])
for x in xs:
    line([(x + 176, 196), (x + 176, 214)], True)

# Row 1: Control, Sources, Core Engine, Decks, Archive
card(xs[0], 216, O, "app", "apps/", "All desktop GUI apps & launchers", [
    ("Multi-Agent Watcher Control.lnk", ""),
    ("Multi-Agent Arch & Rules Hub.lnk", ""),
    ("watcher_gui/  ·  docs_gui/", ""),
    ("create_shortcuts.ps1 · .ico", ""),
])
card(xs[1], 216, G, "disk", "Ingestion/", "local drop-off (untracked)", [
    ("Random/  (dropped files)", ""),
    ("100% uploaded to Drive (R160)", ""),
])
card(xs[2], 216, P, "gear", "engine/", "scripts, state & subjects", [
    ("scripts/  (9 watchers + builders)", ""),
    ("state/  (snapshots & ledgers)", ""),
    ("subjects/  (SD, AI, Coding)", ""),
    ("diagram_style/  (Pro C4-Plus)", ""),
    ("SCRIPTS_CATALOG.md", ""),
])
card(xs[3], 216, T, "app", "presentations/", "interactive HTML slide decks", [
    ("science-of-backend/index.html", ""),
    ("agentic-ai-0-1-intro/index.html", ""),
    ("agentic-ai-0-2-workflows/", ""),
    ("Rule 159 & 166 (F1-F8 standard)", ""),
])
card(xs[4], 216, "#555555", "layers", "Archived/", "archived legacy backups", [
    ("topics/  (archived local folders)", ""),
    ("old notes and pictures", ""),
    ("Database Management System", ""),
])

line([(xs[0] + 176, 582), (xs[4] + 176, 582)])
for x in xs:
    line([(x + 176, 582), (x + 176, 606)], True)

# Row 2: Rules, Architecture, Documentation, Multi-Agent, Chat
card(xs[0], 608, R, "document", "rules/", "what every agent follows", [
    ("universal_rules.md  (R1-R174)", ""),
    ("rules-system_design.md", ""),
    ("rules-coding.md", ""),
    ("rules-artificial_intelligence.md", ""),
])
card(xs[1], 608, B, "app", "architecture/", "how the project is built", [
    ("architecture.md  (4-Plane)", ""),
    ("folderstructure.md", ""),
    ("diagram_style_guide.md", ""),
    ("filenaming.md", ""),
    ("architecture image/  (PNGs)", ""),
])
card(xs[2], 608, G, "document", "documentation/", "standards & reference", [
    ("note-gold-standard.md", ""),
    ("slide-gold-standard.md", ""),
    ("standards-sync-status.md", ""),
    ("reference/  (auto-generated)", ""),
])
card(xs[3], 608, T, "layers", "multi_agent/", "6-agent specialist pipeline", [
    ("MULTI_AGENT_GUIDE.md", ""),
    ("agents/  (01..06 roles)", ""),
    ("config.json  (Neon High pins)", ""),
    ("schemas/handoff_contract.md", ""),
])
card(xs[4], 608, B, "document", "chat/", "Drive-only episodic log (R174)", [
    ("chatLog.md  (local only)", "GIT-IGNORED"),
    ("Auto-sync -> Google Drive", ""),
    ("Chatlog (never delete)", ""),
    ("Mandatory new-PC download gate", ""),
])

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H + STRIP}, device_scale_factor=4)
        await pg.set_content("<body style='margin:0'>" + marked_svg("".join(s), W, H) + "</body>")
        await pg.screenshot(path=OUT)
        await b.close()
    trim(OUT)

asyncio.run(main())
