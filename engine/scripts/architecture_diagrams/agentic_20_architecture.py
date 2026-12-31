"""Render the pure-SVG 4K Agentic AI 20-Technique Layered Architecture Diagram.

Produces `architecture/architecture image/agentic_20_architecture.png` (3840x2220 px)
as a clean technical system diagram showing all 20 techniques grouped across 5 execution
layers with clear status indicators: Active (9), Partial (7), and Not Used Yet (4).
"""
from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]
OUT_PNG = REPO / "architecture" / "architecture image" / "agentic_20_architecture.png"

# Status palette (true technical diagram — clean white canvas, subtle borders)
STATUS_STYLE = {
    "active":  {"fill": "#ECFDF5", "stroke": "#059669", "dot": "#059669", "badge_bg": "#D1FAE5", "badge_fg": "#065F46", "badge": "ACTIVE", "dash": ""},
    "partial": {"fill": "#FFFBEB", "stroke": "#D97706", "dot": "#D97706", "badge_bg": "#FEF3C7", "badge_fg": "#92400E", "badge": "PARTIAL", "dash": ""},
    "planned": {"fill": "#F8FAFC", "stroke": "#64748B", "dot": "#64748B", "badge_bg": "#E2E8F0", "badge_fg": "#334155", "badge": "NOT USED", "dash": 'stroke-dasharray="5,4"'},
}


def node(x: int, y: int, w: int, h: int, num: str, title: str, sub: str, status: str) -> str:
    st = STATUS_STYLE[status]
    cx = x + w // 2
    dot_x = x + 13
    dot_y = y + 14
    badge_w = 54
    badge_x = x + w - badge_w - 8
    badge_y = y + 6
    return f"""
    <g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{st['fill']}" stroke="{st['stroke']}" stroke-width="1.6" {st['dash']}/>
      <circle cx="{dot_x}" cy="{dot_y}" r="4.5" fill="{st['dot']}"/>
      <text x="{dot_x + 9}" y="{dot_y + 3.5}" font-family="Consolas, monospace" font-size="11" font-weight="700" fill="{st['stroke']}">#{num}</text>
      <rect x="{badge_x}" y="{badge_y}" width="{badge_w}" height="15" rx="4" fill="{st['badge_bg']}"/>
      <text x="{badge_x + badge_w/2}" y="{badge_y + 10.5}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="8.2" font-weight="700" fill="{st['badge_fg']}" letter-spacing="0.4">{st['badge']}</text>
      <text x="{cx}" y="{y + 42}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#0F172A">{title}</text>
      <text x="{cx}" y="{y + 59}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="9.8" fill="#475569">{sub}</text>
    </g>"""


def layer_box(x: int, y: int, w: int, h: int, label: str, accent: str) -> str:
    return f"""
    <g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.3"/>
      <rect x="{x}" y="{y}" width="6" height="{h}" rx="3" fill="{accent}"/>
      <text x="{x + 18}" y="{y + 21}" font-family="Segoe UI, sans-serif" font-size="10.5" font-weight="700" fill="{accent}" letter-spacing="0.9">{label}</text>
    </g>"""


def build_svg() -> str:
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="772" viewBox="0 0 1280 772">',
        '<defs>',
        '  <marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">',
        '    <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#475569"/>',
        '  </marker>',
        '  <marker id="arr-dash" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#64748B"/>',
        '  </marker>',
        '  <marker id="arr-blue" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">',
        '    <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#2563EB"/>',
        '  </marker>',
        '</defs>',
        '<rect x="0" y="0" width="1280" height="772" fill="#F8FAFC"/>',
        # Header bar (clean technical title, NOT poster art)
        '<rect x="24" y="18" width="1232" height="54" rx="8" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>',
        '<text x="42" y="42" font-family="Segoe UI, sans-serif" font-size="18" font-weight="700" fill="#0F172A">AI-Age-Notebook — 20-Technique Agentic AI System Architecture</text>',
        '<text x="42" y="60" font-family="Segoe UI, sans-serif" font-size="11" fill="#475569">Layered execution flow mapping all 20 techniques (Active · Partial · Not Used Yet) across the live multi-agent pipeline</text>',
        # Legend inside header right
        '<circle cx="842" cy="45" r="5" fill="#059669"/>',
        '<text x="853" y="49" font-family="Segoe UI, sans-serif" font-size="11.5" font-weight="700" fill="#065F46">Active (9)</text>',
        '<circle cx="952" cy="45" r="5" fill="#D97706"/>',
        '<text x="963" y="49" font-family="Segoe UI, sans-serif" font-size="11.5" font-weight="700" fill="#92400E">Partial (7)</text>',
        '<rect x="1055" y="39" width="14" height="12" rx="3" fill="#F8FAFC" stroke="#64748B" stroke-width="1.4" stroke-dasharray="3,2"/>',
        '<text x="1076" y="49" font-family="Segoe UI, sans-serif" font-size="11.5" font-weight="700" fill="#334155">Not Used Yet (4)</text>',
        '<text x="1240" y="49" text-anchor="end" font-family="Consolas, monospace" font-size="10.5" fill="#64748B">TOTAL: 20</text>',
    ]

    # ── LAYER 1: INPUT, RULES & CONTEXT (y=86, h=116) ────────────────────────
    parts.append(layer_box(24, 86, 1232, 116, "LAYER 1  ·  INPUT, RULES &amp; CONTEXT PREPARATION", "#1D4ED8"))
    l1_w, l1_h, l1_y, l1_gap = 216, 72, 118, 22
    l1_x0 = 46
    l1_nodes = [
        ("02", "Rules Files", "AGENTS.md · CLAUDE.md · rules/", "active"),
        ("03", "Spec-First Prompting", "goal · scope · acceptance checks", "partial"),
        ("04", "Plan Mode Before Code", "read → propose → approve → edit", "active"),
        ("01", "Context Engineering", "sheet_memory · _PDF_Extract_Cache", "active"),
        ("07", "Prompt Caching", "stable prefix first, query last", "partial"),
    ]
    for i, (num, t, s, st) in enumerate(l1_nodes):
        x = l1_x0 + i * (l1_w + l1_gap)
        parts.append(node(x, l1_y, l1_w, l1_h, num, t, s, st))
        if i < len(l1_nodes) - 1:
            parts.append(f'<line x1="{x + l1_w}" y1="{l1_y + 36}" x2="{x + l1_w + l1_gap - 2}" y2="{l1_y + 36}" stroke="#475569" stroke-width="1.6" marker-end="url(#arr)"/>')

    # Down connector Layer 1 -> Layer 2
    parts.append('<path d="M 640 202 L 640 218" stroke="#2563EB" stroke-width="2" marker-end="url(#arr-blue)"/>')

    # ── LAYER 2: ORCHESTRATION & EXECUTION (y=222, h=124) ────────────────────
    parts.append(layer_box(24, 222, 1232, 124, "LAYER 2  ·  ORCHESTRATION, ROUTING &amp; PARALLEL EXECUTION", "#4F46E5"))
    l2_nodes = [
        ("09", "Model Routing", "flash (cheap) vs. pro (hard)", "partial"),
        ("05", "Subagents (Parallel)", "multi_agent/ 01–06 fan-out", "active"),
        ("11", "Agent Skills", "SKILL.md on-demand workflows", "active"),
        ("17", "Git Worktrees", "isolated branch per parallel agent", "planned"),
        ("06", "Overnight Loops", "roadmap.md + progress.md rounds", "planned"),
    ]
    l2_y = 256
    for i, (num, t, s, st) in enumerate(l2_nodes):
        x = l1_x0 + i * (l1_w + l1_gap)
        parts.append(node(x, l2_y, l1_w, l1_h, num, t, s, st))
        if i < len(l2_nodes) - 1:
            d = ' stroke-dasharray="4,3"' if i >= 2 else ""
            parts.append(f'<line x1="{x + l1_w}" y1="{l2_y + 36}" x2="{x + l1_w + l1_gap - 2}" y2="{l2_y + 36}" stroke="#475569" stroke-width="1.6"{d} marker-end="url(#arr)"/>')
    # Subtle feedback arc from #06 back to #05
    parts.append('<path d="M 1106 328 L 1106 339 L 392 339 L 392 330" fill="none" stroke="#64748B" stroke-width="1.2" stroke-dasharray="4,3" marker-end="url(#arr-dash)"/>')

    # Down connector Layer 2 -> Layer 3
    parts.append('<path d="M 640 346 L 640 362" stroke="#2563EB" stroke-width="2" marker-end="url(#arr-blue)"/>')

    # ── LAYER 3: TOOLS, CONTRACTS, SECURITY & PRIVACY (y=366, h=116) ─────────
    parts.append(layer_box(24, 366, 1232, 116, "LAYER 3  ·  TOOLS, CONTRACTS, SAFETY &amp; PRIVACY BOUNDARY", "#0F766E"))
    l3_nodes = [
        ("10", "MCP Servers", "gdocs · gsheets · gdrive · playwright", "active"),
        ("08", "Structured Outputs", "JSON snapshots &amp; audit schemas", "partial"),
        ("15", "Prompt-Inj. Guardrails", "data ≠ instructions · least priv.", "partial"),
        ("16", "HITL Approvals", "Rule 139 · Rule 164 · Rule 135/136", "active"),
        ("20", "Local Models", "Ollama for private offline data", "planned"),
    ]
    l3_y = 398
    for i, (num, t, s, st) in enumerate(l3_nodes):
        x = l1_x0 + i * (l1_w + l1_gap)
        parts.append(node(x, l3_y, l1_w, l1_h, num, t, s, st))
        if i < len(l3_nodes) - 1:
            d = ' stroke-dasharray="4,3"' if i == 3 else ""
            parts.append(f'<line x1="{x + l1_w}" y1="{l3_y + 36}" x2="{x + l1_w + l1_gap - 2}" y2="{l3_y + 36}" stroke="#475569" stroke-width="1.6"{d} marker-end="url(#arr)"/>')

    # Down connector Layer 3 -> Layer 4
    parts.append('<path d="M 640 482 L 640 498" stroke="#2563EB" stroke-width="2" marker-end="url(#arr-blue)"/>')

    # ── LAYER 4: VERIFICATION & RESILIENCE (y=502, h=116) ────────────────────
    parts.append(layer_box(24, 502, 1232, 116, "LAYER 4  ·  VERIFICATION, EVALUATION &amp; RESILIENCE GATE", "#B45309"))
    l4_w, l4_gap, l4_x0, l4_y = 360, 54, 46, 534
    l4_nodes = [
        ("19", "Fallbacks &amp; Retries", "google_api_retry.py backoff · 3-Tier image pipeline", "active"),
        ("12", "Evals Before Shipping", "watch_rules_gate · audit_master_sheet · Playwright QA", "partial"),
        ("13", "LLM-as-Judge", "Agent 05 Cold-Read Fresher Audit + pass/fail rubric", "active"),
    ]
    for i, (num, t, s, st) in enumerate(l4_nodes):
        x = l4_x0 + i * (l4_w + l4_gap)
        parts.append(node(x, l4_y, l4_w, l1_h, num, t, s, st))
        if i < len(l4_nodes) - 1:
            parts.append(f'<line x1="{x + l4_w}" y1="{l4_y + 36}" x2="{x + l4_w + l4_gap - 2}" y2="{l4_y + 36}" stroke="#475569" stroke-width="1.6" marker-end="url(#arr)"/>')

    # Dashed telemetry taps Layer 4 -> Layer 5
    parts.append('<path d="M 330 618 L 330 632" stroke="#64748B" stroke-width="1.4" stroke-dasharray="4,3" marker-end="url(#arr-dash)"/>')
    parts.append('<path d="M 950 618 L 950 632" stroke="#64748B" stroke-width="1.4" stroke-dasharray="4,3" marker-end="url(#arr-dash)"/>')

    # ── LAYER 5: TELEMETRY & COST PLANE (y=634, h=114) ───────────────────────
    parts.append(layer_box(24, 634, 1232, 114, "LAYER 5  ·  CROSS-CUTTING TELEMETRY, OBSERVABILITY &amp; COST PLANE", "#334155"))
    parts.append(node(46, 666, 566, 72, "14", "Tracing &amp; Observability", "watcher_task_history.jsonl · .agents_live/events.jsonl · Mission Control GUI", "partial"))
    parts.append(node(668, 666, 566, 72, "18", "Token Cost Per Task", "total spend across calls, retries &amp; tool steps vs. pass rate (next upgrade)", "planned"))

    # Footer micro-line
    parts.append('<text x="1256" y="764" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="9.5" fill="#64748B">AI-Age-Notebook  ·  Pure Vector SVG → 4K PNG (3840×2316)  ·  docs: documentation/agentic-ai-techniques.md</text>')
    parts.append('</svg>')
    return "\n".join(parts)


def main() -> None:
    svg = build_svg()
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    html = f"<!doctype html><html><body style='margin:0;padding:0;background:#F8FAFC'>{svg}</body></html>"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 772}, device_scale_factor=3)
        page.set_content(html, wait_until="load")
        page.screenshot(path=str(OUT_PNG), full_page=False)
        browser.close()
    print(f"SAVED: {OUT_PNG} ({OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
