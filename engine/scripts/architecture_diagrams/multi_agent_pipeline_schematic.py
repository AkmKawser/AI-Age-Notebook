"""Render the 6-Agent Multi-Agent Pipeline as a Rule 171 draw.io / IEEE CS Systems Schematic.

Outputs `architecture/architecture image/multi_agent_architecture.png` (3840x1950 px)
with zero embedded title, orthogonal Manhattan-routed arrows, UML decision diamonds,
fork/join bars, cylinder datastores, trust boundaries, and crisp rectilinear nodes.
"""
from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]
OUT_PNG = REPO / "architecture" / "architecture image" / "multi_agent_architecture.png"

INK = "#0F172A"
SUB = "#475569"
BUS = "#334155"
ACT = "#047857"
ACT_BG = "#DCFCE7"
PAR = "#C2410C"
PAR_BG = "#FFEDD5"
PLN = "#111827"
PLN_BG = "#FFFFFF"
ZONE_BG = "#F8FAFC"
ZONE_BD = "#94A3B8"


def node(x: int, y: int, w: int, h: int, code: str, title: str, detail: str, status: str = "active") -> str:
    if status == "active":
        bd, fill, tc, sym, dash = ACT, ACT_BG, ACT, "●", ""
    elif status == "partial":
        bd, fill, tc, sym, dash = PAR, PAR_BG, PAR, "◐", ""
    else:
        bd, fill, tc, sym, dash = PLN, PLN_BG, PLN, "○", 'stroke-dasharray="5,3"'
    cx = x + w / 2
    return f"""
    <g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" stroke="{bd}" stroke-width="1.5" {dash}/>
      <rect x="{x}" y="{y}" width="3.5" height="{h}" fill="{tc}"/>
      <text x="{x + 9}" y="{y + 13}" font-family="Consolas, monospace" font-size="9" font-weight="700" fill="{tc}">{sym} {code}</text>
      <text x="{cx}" y="{y + h/2 + 2}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11.2" font-weight="700" fill="{INK}">{title}</text>
      <text x="{cx}" y="{y + h - 8}" text-anchor="middle" font-family="Consolas, monospace" font-size="8.4" fill="{SUB}">{detail}</text>
    </g>"""


def diamond(cx: int, cy: int, rx: int, ry: int, code: str, line1: str, line2: str, status: str = "active") -> str:
    bd = ACT if status == "active" else PAR
    fill = ACT_BG if status == "active" else PAR_BG
    tc = ACT if status == "active" else PAR
    pts = f"{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}"
    return f"""
    <g>
      <polygon points="{pts}" fill="{fill}" stroke="{bd}" stroke-width="1.5"/>
      <text x="{cx}" y="{cy - 11}" text-anchor="middle" font-family="Consolas, monospace" font-size="8.2" font-weight="700" fill="{tc}">{code}</text>
      <text x="{cx}" y="{cy + 3}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.2" font-weight="700" fill="{INK}">{line1}</text>
      <text x="{cx}" y="{cy + 15}" text-anchor="middle" font-family="Consolas, monospace" font-size="7.8" fill="{SUB}">{line2}</text>
    </g>"""


def datastore(x: int, y: int, w: int, h: int, code: str, title: str, detail: str) -> str:
    ry = 7
    cx = x + w / 2
    return f"""
    <g>
      <path d="M {x} {y+ry} L {x} {y+h-ry} A {w/2} {ry} 0 0 0 {x+w} {y+h-ry} L {x+w} {y+ry} Z" fill="#FFFFFF" stroke="{INK}" stroke-width="1.3"/>
      <ellipse cx="{cx}" cy="{y+ry}" rx="{w/2}" ry="{ry}" fill="#FFFFFF" stroke="{INK}" stroke-width="1.3"/>
      <text x="{cx}" y="{y + 23}" text-anchor="middle" font-family="Consolas, monospace" font-size="8" font-weight="700" fill="{SUB}">{code}</text>
      <text x="{cx}" y="{y + 36}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="9.8" font-weight="700" fill="{INK}">{title}</text>
      <text x="{cx}" y="{y + 49}" text-anchor="middle" font-family="Consolas, monospace" font-size="7.6" fill="{SUB}">{detail}</text>
    </g>"""


def zone(x: int, y: int, w: int, h: int, label: str, stroke: str = ZONE_BD) -> str:
    return f"""
    <g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{ZONE_BG}" stroke="{stroke}" stroke-width="1.1" stroke-dasharray="6,4"/>
      <rect x="{x + 8}" y="{y - 8}" width="{len(label) * 6.2 + 12}" height="15" fill="#FFFFFF"/>
      <text x="{x + 14}" y="{y + 3}" font-family="Consolas, monospace" font-size="8.8" font-weight="700" fill="#334155" letter-spacing="0.5">{label}</text>
    </g>"""


def lbl(x: int, y: int, text: str) -> str:
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Consolas, monospace" font-size="8" fill="#334155">{text}</text>'


def build_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="650" viewBox="0 0 1280 650">
  <defs>
    <marker id="arr" viewBox="0 0 8 8" refX="7.5" refY="4" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 7.5 4 L 0 7 z" fill="{BUS}"/>
    </marker>
    <marker id="arr-r" viewBox="0 0 8 8" refX="7.5" refY="4" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 7.5 4 L 0 7 z" fill="#991B1B"/>
    </marker>
    <marker id="arr-t" viewBox="0 0 8 8" refX="7.5" refY="4" markerWidth="5.5" markerHeight="5.5" orient="auto">
      <path d="M 0 1 L 7.5 4 L 0 7 z" fill="#64748B"/>
    </marker>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#F1F5F9" stroke-width="0.7"/>
    </pattern>
  </defs>

  <rect x="0" y="0" width="1280" height="650" fill="#FFFFFF"/>
  <rect x="16" y="16" width="1248" height="618" fill="url(#grid)" stroke="{INK}" stroke-width="1.4"/>

  <!-- ══ ZONE 1: ORCHESTRATION & INTAKE ══ -->
  {zone(34, 42, 412, 316, "STAGE 0–1  ·  CONTROL &amp; RESEARCH PLANE")}

  <rect x="52" y="88" width="90" height="58" rx="2" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>
  <text x="97" y="110" text-anchor="middle" font-family="Consolas, monospace" font-size="8.2" font-weight="700" fill="{SUB}">ACTOR</text>
  <text x="97" y="125" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11.2" font-weight="700" fill="{INK}">User</text>
  <text x="97" y="138" text-anchor="middle" font-family="Consolas, monospace" font-size="7.6" fill="{SUB}">task / source</text>

  {diamond(218, 117, 54, 38, "● R139", "HITL Gate", "mode + scope", "active")}
  <line x1="142" y1="117" x2="162" y2="117" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>

  {node(288, 86, 142, 62, "AGENT 01", "Orchestrator", "routes 02 → 06", "active")}
  <line x1="272" y1="117" x2="286" y2="117" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>

  {node(212, 188, 218, 66, "AGENT 02", "Research &amp; Source", "PDF cache · web · visuals", "active")}
  <path d="M 359 148 L 359 186" fill="none" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>
  {lbl(388, 171, "brief")}

  {datastore(52, 186, 134, 68, "CACHE", "Source Stores", "3.AGENTIC AI/.BOOKS")}
  <line x1="186" y1="220" x2="210" y2="220" stroke="{BUS}" stroke-width="1.2" stroke-dasharray="3,2" marker-end="url(#arr)"/>

  {datastore(52, 276, 168, 64, "STATE", "Rules &amp; Sheet Memory", "universal · domain · R135")}
  <path d="M 136 276 L 136 164 L 320 164 L 320 150" fill="none" stroke="#64748B" stroke-width="1.1" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>

  {datastore(242, 276, 188, 64, "CONTRACT", "Handoff Schema", "handoff_contract.md")}
  <line x1="321" y1="254" x2="321" y2="274" stroke="#64748B" stroke-width="1.1" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>

  <!-- ══ ZONE 2: AUTHORING & VISUAL FACTORY (CENTER) ══ -->
  {zone(472, 42, 304, 316, "STAGE 2–3  ·  BUILD FACTORY (PARALLEL)")}

  <!-- Fork bar -->
  <rect x="498" y="102" width="5" height="202" fill="{INK}"/>
  <path d="M 430 221 L 496 221" fill="none" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>
  {lbl(464, 214, "JSON")}

  {node(526, 98, 206, 80, "AGENT 03", "Content Writer", "Cognitive 8-Block (R169)", "active")}
  {node(526, 224, 206, 80, "AGENT 04", "Visual &amp; Deck Builder", "4K SVG · HTML Deck · R170", "active")}

  <line x1="503" y1="138" x2="524" y2="138" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="503" y1="264" x2="524" y2="264" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>

  <!-- Join bar -->
  <rect x="752" y="102" width="5" height="202" fill="{INK}"/>
  <line x1="732" y1="138" x2="750" y2="138" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="732" y1="264" x2="750" y2="264" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>

  <!-- ══ ZONE 3: AUDIT & PUBLISH GATE (RIGHT) ══ -->
  {zone(802, 42, 444, 316, "STAGE 4–5  ·  AUDIT GATE &amp; CLOUD PUBLISH")}

  {node(824, 98, 186, 80, "AGENT 05", "Rules &amp; Clarity Auditor", "Cold-read · browser QA", "active")}
  <path d="M 757 138 L 822 138" fill="none" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>
  {lbl(789, 130, "artifacts")}

  {diamond(1118, 138, 60, 42, "GATE", "PASS?", "max 2 retries", "active")}
  <line x1="1010" y1="138" x2="1056" y2="138" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>

  <!-- FAIL loopback (red dashed) back to Build Factory -->
  <path d="M 1118 96 L 1118 68 L 629 68 L 629 96" fill="none" stroke="#991B1B" stroke-width="1.3" stroke-dasharray="5,3" marker-end="url(#arr-r)"/>
  <rect x="820" y="61" width="128" height="12" fill="#FFFFFF"/>
  <text x="884" y="70" text-anchor="middle" font-family="Consolas, monospace" font-size="8" font-weight="700" fill="#991B1B">FAIL → fix &amp; re-audit</text>

  <!-- PASS -> Agent 06 Cloud Publisher -->
  {node(1018, 224, 206, 80, "AGENT 06", "Cloud Publisher &amp; Sheet", "Drive · Docs · _NoteSourcesDB", "active")}
  <path d="M 1118 180 L 1118 222" fill="none" stroke="{ACT}" stroke-width="1.5" marker-end="url(#arr)"/>
  {lbl(1140, 206, "PASS")}

  {datastore(824, 228, 162, 72, "AUDIT", "audit_report.json", "verdict · rules_hash")}
  <line x1="917" y1="178" x2="917" y2="226" stroke="#64748B" stroke-width="1.1" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>

  <!-- ══ TRUST / CLOUD OUTPUT DIVIDER ══ -->
  <line x1="34" y1="382" x2="1246" y2="382" stroke="#991B1B" stroke-width="1.4" stroke-dasharray="7,4"/>
  <rect x="546" y="375" width="188" height="13" fill="#FFFFFF"/>
  <text x="640" y="385" text-anchor="middle" font-family="Consolas, monospace" font-size="8" font-weight="700" fill="#991B1B">CLOUD STORAGE &amp; LIVE WATCHERS</text>

  <!-- ══ BOTTOM: OUTPUT SINKS & VERIFICATION PLANE ══ -->
  {zone(34, 404, 860, 210, "PERSISTENT OUTPUTS, SYNC &amp; TELEMETRY PLANE")}

  {node(56, 434, 186, 68, "SINK 1", "Google Docs (Notes)", "Portrait · R159.4 · R170", "active")}
  {node(266, 434, 186, 68, "SINK 2", "HTML Decks (Drive)", "presentations/ · 8-formula", "active")}
  {node(476, 434, 196, 68, "SINK 3", "Master Sheets (A:V)", "Outline · _NoteSourcesDB", "active")}
  {node(696, 434, 178, 68, "SINK 4", "GitHub (origin/main)", "autopush · rules · code", "active")}

  <!-- Publish bus from Agent 06 -->
  <path d="M 1121 304 L 1121 394 L 149 394 L 149 432" fill="none" stroke="{ACT}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="359" y1="394" x2="359" y2="432" stroke="{ACT}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="574" y1="394" x2="574" y2="432" stroke="{ACT}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="785" y1="394" x2="785" y2="432" stroke="{ACT}" stroke-width="1.3" marker-end="url(#arr)"/>

  {node(56, 526, 396, 66, "WATCHERS (9)", "Autonomous Daemon Plane", "PDF · Standards/HTML · Docs · Arch · Rules · Diagrams", "active")}
  {node(476, 526, 398, 66, "MISSION CONTROL", "apps/watcher_gui/ · Rule 168 Auto-Heal", "2-Stage Scan/Job · Card 1B (Note+HTML) · To Agent", "active")}
  <line x1="452" y1="559" x2="474" y2="559" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>

  <!-- ══ LOWER-RIGHT LEGEND BLOCK ══ -->
  <rect x="920" y="404" width="326" height="210" fill="#FFFFFF" stroke="{INK}" stroke-width="1.3"/>
  <line x1="920" y1="432" x2="1246" y2="432" stroke="{INK}" stroke-width="1"/>
  <text x="934" y="422" font-family="Consolas, monospace" font-size="9.5" font-weight="700" fill="{INK}">SCHEMATIC LEGEND  (6-AGENT PIPELINE)</text>

  <rect x="934" y="446" width="14" height="12" fill="{ACT_BG}" stroke="{ACT}" stroke-width="1.4"/>
  <rect x="934" y="446" width="3.5" height="12" fill="{ACT}"/>
  <text x="956" y="456" font-family="Consolas, monospace" font-size="9" fill="{INK}">Active Agent / Sink / Store</text>

  <line x1="934" y1="480" x2="964" y2="480" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>
  <text x="974" y="484" font-family="Consolas, monospace" font-size="9" fill="{SUB}">Sync handoff / pipeline edge</text>

  <line x1="934" y1="504" x2="964" y2="504" stroke="#64748B" stroke-width="1.1" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>
  <text x="974" y="508" font-family="Consolas, monospace" font-size="9" fill="{SUB}">Read state / audit log</text>

  <line x1="934" y1="528" x2="964" y2="528" stroke="#991B1B" stroke-width="1.3" stroke-dasharray="5,3" marker-end="url(#arr-r)"/>
  <text x="974" y="532" font-family="Consolas, monospace" font-size="9" fill="#991B1B">Audit FAIL retry / trust line</text>

  <rect x="934" y="548" width="10" height="18" fill="{INK}"/>
  <text x="956" y="561" font-family="Consolas, monospace" font-size="9" fill="{SUB}">Parallel Fork / Join barrier</text>

  <line x1="920" y1="582" x2="1246" y2="582" stroke="{INK}" stroke-width="1"/>
  <text x="934" y="601" font-family="Consolas, monospace" font-size="8.1" fill="{SUB}">AI-Age-Notebook · SVG 3840×1950 · Rule 171</text>
</svg>"""


def main() -> None:
    svg = build_svg()
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    html = f"<!doctype html><html><body style='margin:0;padding:0;background:#FFFFFF'>{svg}</body></html>"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 650}, device_scale_factor=3)
        page.set_content(html, wait_until="load")
        page.screenshot(path=str(OUT_PNG), full_page=False)
        browser.close()
    print(f"SAVED: {OUT_PNG} ({OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
