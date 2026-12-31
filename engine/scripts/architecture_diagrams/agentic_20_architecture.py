"""Render a publication-grade CS Systems Architecture Schematic for the 20 Agentic AI Techniques.

Outputs `architecture/architecture image/agentic_20_architecture.png` (3840x2280 px)
using authentic software-engineering schematic notation:
  - Orthogonal Manhattan-routed data/control/telemetry buses
  - Dashed trust & zone boundaries (Control Plane, Runtime, Trust Boundary, Local Zone)
  - UML-style diamond decision nodes, datastore cylinders, and fork/join bars
  - Crisp rectilinear boxes (solid = Active, amber-marked = Partial, dashed = Not Used Yet)
  - Engineering title block (lower-right), zero poster/postcard card clutter
"""
from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]
OUT_PNG = REPO / "architecture" / "architecture image" / "agentic_20_architecture.png"

# Restraint CS schematic palette (high-contrast white drafting sheet)
INK = "#0F172A"
SUB = "#475569"
BUS = "#334155"
ACT = "#047857"      # Active marker (green)
ACT_BG = "#DCFCE7"   # Active light green fill
PAR = "#C2410C"      # Partial marker (orange)
PAR_BG = "#FFEDD5"   # Partial light orange fill
PLN = "#111827"      # Not used marker (black & white)
PLN_BG = "#FFFFFF"   # Not used white fill
ZONE_BG = "#F8FAFC"
ZONE_BD = "#94A3B8"


def box(x: int, y: int, w: int, h: int, code: str, title: str, detail: str, status: str) -> str:
    if status == "active":
        bd, sw, dash, fill, tag_col, tag = ACT, 1.5, "", ACT_BG, ACT, "●"
    elif status == "partial":
        bd, sw, dash, fill, tag_col, tag = PAR, 1.5, "", PAR_BG, PAR, "◐"
    else:
        bd, sw, dash, fill, tag_col, tag = PLN, 1.3, 'stroke-dasharray="5,3"', PLN_BG, PLN, "○"
    cx = x + w / 2
    return f"""
    <g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" stroke="{bd}" stroke-width="{sw}" {dash}/>
      <rect x="{x}" y="{y}" width="3.5" height="{h}" fill="{tag_col}"/>
      <text x="{x + 9}" y="{y + 13}" font-family="Consolas, monospace" font-size="9.5" font-weight="700" fill="{tag_col}">{tag} {code}</text>
      <text x="{cx}" y="{y + h/2 + 2}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11.2" font-weight="700" fill="{INK}">{title}</text>
      <text x="{cx}" y="{y + h - 8}" text-anchor="middle" font-family="Consolas, monospace" font-size="8.6" fill="{SUB}">{detail}</text>
    </g>"""


def diamond(cx: int, cy: int, rx: int, ry: int, code: str, line1: str, line2: str, status: str) -> str:
    bd = ACT if status == "active" else (PAR if status == "partial" else PLN)
    fill = ACT_BG if status == "active" else (PAR_BG if status == "partial" else PLN_BG)
    tc = ACT if status == "active" else (PAR if status == "partial" else PLN)
    pts = f"{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}"
    return f"""
    <g>
      <polygon points="{pts}" fill="{fill}" stroke="{bd}" stroke-width="1.5"/>
      <text x="{cx}" y="{cy - 12}" text-anchor="middle" font-family="Consolas, monospace" font-size="8.5" font-weight="700" fill="{tc}">{code}</text>
      <text x="{cx}" y="{cy + 2}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.2" font-weight="700" fill="{INK}">{line1}</text>
      <text x="{cx}" y="{cy + 14}" text-anchor="middle" font-family="Consolas, monospace" font-size="8" fill="{SUB}">{line2}</text>
    </g>"""


def datastore(x: int, y: int, w: int, h: int, code: str, title: str, detail: str, status: str) -> str:
    bd = ACT if status == "active" else PLN
    dash = "" if status == "active" else 'stroke-dasharray="4,3"'
    fill = ACT_BG if status == "active" else PLN_BG
    tc = ACT if status == "active" else PLN
    ry = 7
    cx = x + w / 2
    return f"""
    <g>
      <path d="M {x} {y+ry} L {x} {y+h-ry} A {w/2} {ry} 0 0 0 {x+w} {y+h-ry} L {x+w} {y+ry} Z" fill="{fill}" stroke="{bd}" stroke-width="1.3" {dash}/>
      <ellipse cx="{cx}" cy="{y+ry}" rx="{w/2}" ry="{ry}" fill="{fill}" stroke="{bd}" stroke-width="1.3" {dash}/>
      <text x="{cx}" y="{y + 22}" text-anchor="middle" font-family="Consolas, monospace" font-size="8.2" font-weight="700" fill="{tc}">{code}</text>
      <text x="{cx}" y="{y + 35}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="9.8" font-weight="700" fill="{INK}">{title}</text>
      <text x="{cx}" y="{y + 47}" text-anchor="middle" font-family="Consolas, monospace" font-size="7.6" fill="{SUB}">{detail}</text>
    </g>"""


def zone(x: int, y: int, w: int, h: int, label: str, fill: str = ZONE_BG, stroke: str = ZONE_BD) -> str:
    return f"""
    <g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.1" stroke-dasharray="6,4"/>
      <rect x="{x + 8}" y="{y - 8}" width="{len(label) * 6.4 + 12}" height="15" fill="#FFFFFF"/>
      <text x="{x + 14}" y="{y + 3}" font-family="Consolas, monospace" font-size="9" font-weight="700" fill="#334155" letter-spacing="0.6">{label}</text>
    </g>"""


def arrow_label(x: int, y: int, text: str, anchor: str = "middle") -> str:
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Consolas, monospace" font-size="8.2" fill="#334155">{text}</text>'


def build_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="760" viewBox="0 0 1280 760">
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

  <!-- Drafting Sheet Background + Fine Engineering Grid -->
  <rect x="0" y="0" width="1280" height="760" fill="#FFFFFF"/>
  <rect x="16" y="16" width="1248" height="728" fill="url(#grid)" stroke="#0F172A" stroke-width="1.4"/>

  <!-- Top Header Strip (Compact Technical Spec Bar) -->
  <rect x="16" y="16" width="1248" height="36" fill="#0F172A"/>
  <text x="32" y="39" font-family="Consolas, monospace" font-size="13.5" font-weight="700" fill="#FFFFFF" letter-spacing="0.5">FIG 1.0  |  AGENTIC AI SYSTEM ARCHITECTURE — 20-TECHNIQUE CONTROL, DATA &amp; TELEMETRY GRAPH</text>
  <text x="1248" y="39" text-anchor="end" font-family="Consolas, monospace" font-size="10" fill="#CBD5E1">REV 2.0  ·  2026-12-31</text>

  <!-- ══ ZONE 1: CONTROL & CONTEXT PLANE (TOP) ══ -->
  {zone(34, 72, 1212, 108, "CONTROL &amp; CONTEXT PLANE  (PRE-INVOCATION ASSEMBLY)")}

  {box(54, 98, 178, 62, "#02", "Rules Files", "AGENTS.md · rules/*.md", "active")}
  {box(258, 98, 178, 62, "#03", "Spec-First Prompt", "scope · acceptance", "partial")}
  {box(462, 98, 178, 62, "#04", "Plan Mode Gate", "read → plan → approve", "active")}
  {box(666, 98, 198, 62, "#01", "Context Assembler", "memory · PDF cache · trim", "active")}
  {box(890, 98, 180, 62, "#07", "Prefix Cache", "static prefix / dyn tail", "partial")}
  {datastore(1098, 96, 128, 64, "STORE", "Repo &amp; State", "git · JSON · Sheet", "active")}

  <!-- Control plane internal horizontal bus -->
  <line x1="232" y1="129" x2="256" y2="129" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="436" y1="129" x2="460" y2="129" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="640" y1="129" x2="664" y2="129" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="864" y1="129" x2="888" y2="129" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="1098" y1="129" x2="1072" y2="129" stroke="{BUS}" stroke-width="1.1" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>

  <!-- ══ LEFT: OPERATOR / USER ACTOR + HITL ══ -->
  <g>
    <rect x="34" y="294" width="96" height="68" rx="2" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>
    <text x="82" y="317" text-anchor="middle" font-family="Consolas, monospace" font-size="8.5" font-weight="700" fill="{SUB}">ACTOR</text>
    <text x="82" y="334" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11.5" font-weight="700" fill="{INK}">Operator</text>
    <text x="82" y="349" text-anchor="middle" font-family="Consolas, monospace" font-size="8" fill="{SUB}">prompt / review</text>
  </g>

  {diamond(216, 328, 60, 42, "● #16", "HITL Gate", "R139 · R164", "active")}
  <line x1="130" y1="328" x2="154" y2="328" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>
  {arrow_label(142, 320, "req")}

  <!-- ══ ZONE 2: AGENT RUNTIME CORE (CENTER) ══ -->
  {zone(298, 206, 514, 272, "AGENT RUNTIME CORE  (ORCHESTRATION &amp; EXECUTION)")}

  <!-- Vertical context feed from #07 & #01 into runtime -->
  <path d="M 980 160 L 980 192 L 382 192 L 382 284" fill="none" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  {arrow_label(680, 188, "assembled prompt + cached prefix")}

  <!-- Router Decision Diamond #09 -->
  {diamond(382, 328, 58, 42, "◐ #09", "Router", "cheap vs. pro", "partial")}
  <line x1="276" y1="328" x2="322" y2="328" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>
  {arrow_label(299, 320, "ok")}

  <!-- Fork bar -->
  <rect x="470" y="246" width="5" height="164" fill="{INK}"/>
  <line x1="440" y1="328" x2="468" y2="328" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>

  <!-- Parallel execution branches inside runtime -->
  {box(494, 232, 168, 56, "#05", "Subagents (Fan-Out)", "01..06 parallel workers", "active")}
  {box(494, 300, 168, 56, "#11", "Agent Skills", "SKILL.md on-demand", "active")}
  {box(494, 368, 168, 56, "#17", "Git Worktrees", "1 branch / parallel agent", "planned")}

  <line x1="475" y1="260" x2="492" y2="260" stroke="{BUS}" stroke-width="1.2" marker-end="url(#arr)"/>
  <line x1="475" y1="328" x2="492" y2="328" stroke="{BUS}" stroke-width="1.2" marker-end="url(#arr)"/>
  <line x1="475" y1="396" x2="492" y2="396" stroke="{PLN}" stroke-width="1.2" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>

  <!-- Join bar -->
  <rect x="680" y="246" width="5" height="164" fill="{INK}"/>
  <line x1="662" y1="260" x2="678" y2="260" stroke="{BUS}" stroke-width="1.2" marker-end="url(#arr)"/>
  <line x1="662" y1="328" x2="678" y2="328" stroke="{BUS}" stroke-width="1.2" marker-end="url(#arr)"/>
  <line x1="662" y1="396" x2="678" y2="396" stroke="{PLN}" stroke-width="1.2" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>

  <!-- Overnight Loop Controller #06 + State Store -->
  {box(340, 424, 180, 42, "#06", "Overnight Loop Ctrl", "bounded rounds + stop", "planned")}
  {datastore(558, 417, 134, 56, "#06", "Loop State", "roadmap + progress", "planned")}
  <line x1="558" y1="445" x2="522" y2="445" stroke="{PLN}" stroke-width="1.1" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>
  <path d="M 340 445 L 316 445 L 316 328 L 322 328" fill="none" stroke="{PLN}" stroke-width="1.1" stroke-dasharray="4,3"/>
  {arrow_label(748, 318, "tool call")}

  <!-- ══ TRUST BOUNDARY VERTICAL DIVIDER ══ -->
  <line x1="836" y1="202" x2="836" y2="482" stroke="#991B1B" stroke-width="1.8" stroke-dasharray="7,4"/>
  <rect x="794" y="191" width="84" height="13" fill="#FFFFFF"/>
  <text x="836" y="201" text-anchor="middle" font-family="Consolas, monospace" font-size="7.2" font-weight="700" fill="#991B1B">TRUST BOUNDARY</text>

  <!-- ══ ZONE 3: TOOL & EXTERNAL I/O BOUNDARY (RIGHT) ══ -->
  {zone(856, 206, 390, 166, "EXTERNAL TOOLS &amp; APIs  (UNTRUSTED I/O)", "#F8FAFC", "#64748B")}

  {box(874, 232, 162, 56, "#15", "Injection Guardrail", "data ≠ instructions", "partial")}
  {box(1062, 232, 166, 56, "#10", "MCP Tool Servers", "gdocs·gsheets·gdrive", "active")}
  {box(968, 304, 186, 54, "#08", "JSON Schema Validator", "typed enums · strict parse", "partial")}

  <!-- Runtime -> Guardrail -> MCP -> Validator -> back -->
  <path d="M 685 328 L 780 328 L 780 260 L 872 260" fill="none" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>
  <line x1="1036" y1="260" x2="1060" y2="260" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <path d="M 1190 288 L 1190 331 L 1156 331" fill="none" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <path d="M 968 331 L 780 331" fill="none" stroke="{BUS}" stroke-width="1.2" stroke-dasharray="4,2" marker-end="url(#arr)"/>
  {arrow_label(898, 325, "validated payload")}

  <!-- ══ ZONE 4: LOCAL PRIVATE ZONE (BOTTOM-RIGHT) ══ -->
  {zone(856, 392, 390, 86, "LOCAL PRIVATE ZONE  (NO CLOUD EGRESS)", "#F1F5F9", "#475569")}
  {box(874, 408, 354, 54, "#20", "Local Models (Ollama)", "open-weight on local RAM/GPU · sensitive files stay on disk", "planned")}
  <path d="M 780 331 L 780 435 L 872 435" fill="none" stroke="{PLN}" stroke-width="1.1" stroke-dasharray="4,3" marker-end="url(#arr-t)"/>
  <rect x="786" y="422" width="60" height="11" fill="#FFFFFF"/>
  {arrow_label(816, 430, "offline only")}

  <!-- ══ ZONE 5: VERIFICATION & RESILIENCE PIPELINE ══ -->
  {zone(34, 508, 860, 102, "VERIFICATION, EVALUATION &amp; RESILIENCE GATE")}

  {box(54, 534, 214, 60, "#19", "Retries &amp; Fallbacks", "backoff 15→30→60s · cap", "active")}
  {box(306, 534, 224, 60, "#12", "Regression Eval Suite", "rules_gate · sheet_audit · QA", "partial")}
  {box(568, 534, 206, 60, "#13", "LLM-as-Judge", "Agent 05 rubric + reason", "active")}
  {diamond(840, 564, 38, 30, "GATE", "PASS?", "", "active")}

  <!-- Runtime -> Verification -->
  <path d="M 744 328 L 744 494 L 161 494 L 161 532" fill="none" stroke="{BUS}" stroke-width="1.4" marker-end="url(#arr)"/>
  {arrow_label(450, 490, "candidate artifact / diff")}
  <line x1="268" y1="564" x2="304" y2="564" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="530" y1="564" x2="566" y2="564" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <line x1="774" y1="564" x2="800" y2="564" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>

  <!-- Fail loopback edge (red) back to HITL/Operator -->
  <path d="M 840 534 L 840 501 L 216 501 L 216 372" fill="none" stroke="#991B1B" stroke-width="1.2" stroke-dasharray="4,3" marker-end="url(#arr-r)"/>
  {arrow_label(540, 514, "FAIL → revise / escalate")}

  <!-- PASS -> Publish / Commit -->
  <rect x="920" y="534" width="150" height="60" rx="2" fill="#ECFDF5" stroke="{ACT}" stroke-width="1.6"/>
  <text x="995" y="558" text-anchor="middle" font-family="Consolas, monospace" font-size="8.5" font-weight="700" fill="{ACT}">OUTPUT SINK</text>
  <text x="995" y="575" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="{INK}">Publish &amp; Sync</text>
  <text x="995" y="588" text-anchor="middle" font-family="Consolas, monospace" font-size="8" fill="{SUB}">Drive · Sheet · Git</text>
  <line x1="878" y1="564" x2="918" y2="564" stroke="{ACT}" stroke-width="1.5" marker-end="url(#arr)"/>
  {arrow_label(898, 556, "PASS")}

  <!-- ══ CROSS-CUTTING TELEMETRY BUS (BOTTOM) ══ -->
  <line x1="54" y1="636" x2="1070" y2="636" stroke="#64748B" stroke-width="1.2" stroke-dasharray="3,2"/>
  {arrow_label(180, 631, "TELEMETRY &amp; SPAN BUS (ASYNC)")}

  <!-- Vertical taps into telemetry bus -->
  <line x1="161" y1="594" x2="161" y2="636" stroke="#64748B" stroke-width="1" stroke-dasharray="3,2"/>
  <line x1="418" y1="594" x2="418" y2="636" stroke="#64748B" stroke-width="1" stroke-dasharray="3,2"/>
  <line x1="671" y1="594" x2="671" y2="636" stroke="#64748B" stroke-width="1" stroke-dasharray="3,2"/>
  <line x1="995" y1="594" x2="995" y2="636" stroke="#64748B" stroke-width="1" stroke-dasharray="3,2"/>

  {box(54, 650, 420, 62, "#14", "Tracing &amp; Observability", "watcher_task_history · events.jsonl · Mission Control", "partial")}
  {box(498, 650, 396, 62, "#18", "Token Cost Accounting", "cost per finished task (calls + retries + tools)", "planned")}
  <line x1="264" y1="636" x2="264" y2="648" stroke="#64748B" stroke-width="1.1" marker-end="url(#arr-t)"/>
  <line x1="696" y1="636" x2="696" y2="648" stroke="#64748B" stroke-width="1.1" marker-end="url(#arr-t)"/>

  <!-- ══ ENGINEERING TITLE BLOCK / LEGEND (LOWER-RIGHT) ══ -->
  <rect x="920" y="624" width="326" height="104" fill="#FFFFFF" stroke="{INK}" stroke-width="1.3"/>
  <line x1="920" y1="650" x2="1246" y2="650" stroke="{INK}" stroke-width="1"/>
  <line x1="920" y1="696" x2="1246" y2="696" stroke="{INK}" stroke-width="1"/>
  <text x="932" y="641" font-family="Consolas, monospace" font-size="9.5" font-weight="700" fill="{INK}">LEGEND &amp; COVERAGE  (N = 20 TECHNIQUES)</text>
  <rect x="932" y="660" width="12" height="12" fill="{ACT_BG}" stroke="{ACT}" stroke-width="1.4"/>
  <rect x="932" y="660" width="3.5" height="12" fill="{ACT}"/>
  <text x="950" y="670" font-family="Consolas, monospace" font-size="9.5" font-weight="700" fill="{ACT}">● Active: 9</text>
  <rect x="1038" y="660" width="12" height="12" fill="{PAR_BG}" stroke="{PAR}" stroke-width="1.4"/>
  <rect x="1038" y="660" width="3.5" height="12" fill="{PAR}"/>
  <text x="1056" y="670" font-family="Consolas, monospace" font-size="9.5" font-weight="700" fill="{PAR}">◐ Partial: 7</text>
  <rect x="1146" y="660" width="12" height="12" fill="{PLN_BG}" stroke="{PLN}" stroke-width="1.2" stroke-dasharray="3,2"/>
  <text x="1164" y="670" font-family="Consolas, monospace" font-size="9.5" font-weight="700" fill="{PLN}">○ Next: 4</text>
  <line x1="932" y1="685" x2="958" y2="685" stroke="{BUS}" stroke-width="1.3" marker-end="url(#arr)"/>
  <text x="964" y="688" font-family="Consolas, monospace" font-size="8.2" fill="{SUB}">sync flow</text>
  <line x1="1038" y1="685" x2="1064" y2="685" stroke="#64748B" stroke-width="1.1" stroke-dasharray="3,2" marker-end="url(#arr-t)"/>
  <text x="1070" y="688" font-family="Consolas, monospace" font-size="8.2" fill="{SUB}">async / planned</text>
  <line x1="1156" y1="685" x2="1182" y2="685" stroke="#991B1B" stroke-width="1.2" stroke-dasharray="4,2" marker-end="url(#arr-r)"/>
  <text x="1188" y="688" font-family="Consolas, monospace" font-size="8.2" fill="#991B1B">fail/trust</text>
  <text x="932" y="715" font-family="Consolas, monospace" font-size="7.8" fill="{SUB}">AI-Age-Notebook · SVG 3840×2280 · agentic-ai-techniques.md</text>
</svg>"""


def main() -> None:
    svg = build_svg()
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    html = f"<!doctype html><html><body style='margin:0;padding:0;background:#FFFFFF'>{svg}</body></html>"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 760}, device_scale_factor=3)
        page.set_content(html, wait_until="load")
        page.screenshot(path=str(OUT_PNG), full_page=False)
        browser.close()
    print(f"SAVED: {OUT_PNG} ({OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
