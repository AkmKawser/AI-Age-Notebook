"""Render the canonical 6-Agent Single-Branch Dual-Mode Architecture diagram
to architecture/architecture image/multi_agent_architecture.png (2x Retina PNG).
"""
import pathlib
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parents[3]
OUT_PNG = REPO / "architecture" / "architecture image" / "multi_agent_architecture.png"

SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1040" viewBox="0 0 1600 1040">
  <defs>
    <style>
      .f { font-family: 'Segoe UI', Arial, sans-serif; }
      .title { font-size: 26px; font-weight: 800; fill: #FFFFFF; }
      .sub { font-size: 13.5px; font-weight: 500; fill: #CBD5E1; }
      .sec { font-size: 13px; font-weight: 800; letter-spacing: 0.8px; }
      .card-t { font-size: 15.5px; font-weight: 800; fill: #0F172A; }
      .card-b { font-size: 12px; font-weight: 500; fill: #334155; }
      .pill { font-size: 11px; font-weight: 800; }
      .foot { font-size: 12px; font-weight: 600; fill: #F8FAFC; }
    </style>
    <marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#475569"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#DC2626"/>
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#0F766E"/>
    </marker>
    <filter id="sh" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0F172A" flood-opacity="0.08"/>
    </filter>
  </defs>

  <!-- Background -->
  <rect width="1600" height="1040" fill="#F8FAFC"/>

  <!-- Top Hero Header -->
  <rect x="24" y="20" width="1552" height="78" rx="14" fill="#0F172A"/>
  <text x="52" y="54" class="f title">AI-AGE NOTEBOOK — SINGLE-BRANCH DUAL-MODE ARCHITECTURE (2026-12-28)</text>
  <text x="52" y="79" class="f sub">One Branch (main)  ·  Mandatory HITL Mode Gate  ·  6 Specialist Agents  ·  Near-100% Concept + Source Image Extraction  ·  Cloud-Only Docs, Slides &amp; Audited Master Sheet</text>

  <!-- Row 1: User + HITL Gate + Dual Mode Split -->
  <g filter="url(#sh)">
    <rect x="24" y="118" width="330" height="108" rx="12" fill="#EEF2FF" stroke="#4F46E5" stroke-width="2"/>
    <rect x="40" y="130" width="128" height="22" rx="11" fill="#4F46E5"/>
    <text x="104" y="145" text-anchor="middle" class="f pill" fill="#FFFFFF">USER + SOURCES</text>
    <text x="40" y="172" class="f card-t">Task Prompt &amp; External Inputs</text>
    <text x="40" y="191" class="f card-b">• Course .md / .txt + Slides (Google Drive)</text>
    <text x="40" y="208" class="f card-b">• PDF Books/Chapters  ·  URLs  ·  Feedback</text>
  </g>

  <line x1="354" y1="172" x2="404" y2="172" stroke="#475569" stroke-width="2.5" marker-end="url(#arr)"/>

  <g filter="url(#sh)">
    <rect x="410" y="118" width="370" height="108" rx="12" fill="#FEF3C7" stroke="#D97706" stroke-width="2.2"/>
    <rect x="426" y="130" width="186" height="22" rx="11" fill="#D97706"/>
    <text x="519" y="145" text-anchor="middle" class="f pill" fill="#FFFFFF">MANDATORY HITL GATE</text>
    <text x="426" y="172" class="f card-t">Choose Execution Mode Before Edits</text>
    <text x="426" y="191" class="f card-b">Ask user before any note, deck, sheet, Drive, or repo edit:</text>
    <text x="426" y="208" class="f card-b" font-weight="700">Single-Agent (Fast)  vs.  Multi-Agent (6 Specialists)</text>
  </g>

  <line x1="780" y1="150" x2="844" y2="150" stroke="#475569" stroke-width="2.5" marker-end="url(#arr)"/>
  <line x1="780" y1="194" x2="844" y2="194" stroke="#0F766E" stroke-width="2.5" marker-end="url(#arr-teal)"/>

  <!-- Mode A: Single Agent -->
  <g filter="url(#sh)">
    <rect x="850" y="118" width="345" height="108" rx="12" fill="#FFFFFF" stroke="#64748B" stroke-width="2"/>
    <rect x="866" y="130" width="154" height="22" rx="11" fill="#334155"/>
    <text x="943" y="145" text-anchor="middle" class="f pill" fill="#FFFFFF">MODE A · DEFAULT</text>
    <text x="866" y="172" class="f card-t">Single-Agent Mode (Fast)</text>
    <text x="866" y="191" class="f card-b">Direct end-to-end execution by active agent</text>
    <text x="866" y="208" class="f card-b">Best for quick fixes, Sheet updates &amp; rule edits</text>
  </g>

  <!-- Mode B: Multi Agent -->
  <g filter="url(#sh)">
    <rect x="1216" y="118" width="360" height="108" rx="12" fill="#ECFEFF" stroke="#0F766E" stroke-width="2.2"/>
    <rect x="1232" y="130" width="212" height="22" rx="11" fill="#0F766E"/>
    <text x="1338" y="145" text-anchor="middle" class="f pill" fill="#FFFFFF">MODE B · multi_agent/ ON main</text>
    <text x="1232" y="172" class="f card-t">6-Agent Specialist Factory</text>
    <text x="1232" y="191" class="f card-b">Dedicated roles, strict handoff contracts, retry loops</text>
    <text x="1232" y="208" class="f card-b">Gemini Neon (High) pinned on Writing, Visuals &amp; Audit</text>
  </g>

  <!-- Connector down into 6-Agent Pipeline Container -->
  <line x1="1396" y1="226" x2="1396" y2="254" stroke="#0F766E" stroke-width="2.5" marker-end="url(#arr-teal)"/>

  <!-- 6-Agent Pipeline Container -->
  <rect x="24" y="258" width="1552" height="456" rx="16" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="2"/>
  <rect x="24" y="258" width="1552" height="36" rx="16" fill="#1E293B"/>
  <rect x="24" y="278" width="1552" height="16" fill="#1E293B"/>
  <text x="44" y="281" class="f sec" fill="#FDE047">THE 6-AGENT SPECIALIST PIPELINE  (multi_agent/agents/01..06)</text>
  <text x="1554" y="281" text-anchor="end" class="f pill" fill="#CBD5E1">Gold Badge = Pinned to Gemini Neon (High)  ·  Slate Badge = inherit</text>

  <!-- Agent 01: Orchestrator -->
  <g filter="url(#sh)">
    <rect x="44" y="312" width="484" height="170" rx="12" fill="#F8FAFC" stroke="#475569" stroke-width="2"/>
    <rect x="60" y="324" width="166" height="22" rx="11" fill="#334155"/>
    <text x="143" y="339" text-anchor="middle" class="f pill" fill="#FFFFFF">01 · ORCHESTRATOR</text>
    <rect x="434" y="324" width="78" height="22" rx="11" fill="#E2E8F0"/>
    <text x="473" y="339" text-anchor="middle" class="f pill" fill="#334155">inherit</text>
    <text x="60" y="368" class="f card-t">Control Plane &amp; Stage Router</text>
    <text x="60" y="389" class="f card-b">• Enforces HITL mode choice &amp; reads live sheet_memory.md</text>
    <text x="60" y="408" class="f card-b">• Dispatches stages 02 → 03 → 04 → 05 → 06 sequentially</text>
    <text x="60" y="427" class="f card-b">• Manages audit retry loops (max 2 fixes on FAIL verdict)</text>
    <text x="60" y="446" class="f card-b">• Updates Standards Sync &amp; logs milestones in chatLog.md</text>
    <text x="60" y="468" class="f pill" fill="#475569">Write: Yes  ·  Web: No  ·  File: 01_orchestrator.md</text>
  </g>

  <line x1="528" y1="397" x2="554" y2="397" stroke="#475569" stroke-width="2.5" marker-end="url(#arr)"/>

  <!-- Agent 02: Research & Source -->
  <g filter="url(#sh)">
    <rect x="560" y="312" width="484" height="170" rx="12" fill="#F0F9FF" stroke="#0284C7" stroke-width="2"/>
    <rect x="576" y="324" width="192" height="22" rx="11" fill="#0284C7"/>
    <text x="672" y="339" text-anchor="middle" class="f pill" fill="#FFFFFF">02 · RESEARCH &amp; SOURCE</text>
    <rect x="950" y="324" width="78" height="22" rx="11" fill="#E0F2FE"/>
    <text x="989" y="339" text-anchor="middle" class="f pill" fill="#0369A1">inherit</text>
    <text x="576" y="368" class="f card-t">Near-100% Concept + Image Extractor</text>
    <text x="576" y="389" class="f card-b">• Stream-extracts course .md/.txt, PDFs &amp; verified RFCs/docs</text>
    <text x="576" y="408" class="f card-b">• Builds complete concept_checklist (95–100% capture target)</text>
    <text x="576" y="427" class="f card-b">• Extracts source_images (figures/diagrams) — not text only</text>
    <text x="576" y="446" class="f card-b">• Tags source_tag + Source Type + Prerequisite Placement Plan</text>
    <text x="576" y="468" class="f pill" fill="#0369A1">Write: No  ·  Web: Yes  ·  File: 02_research_source.md</text>
  </g>

  <line x1="1044" y1="397" x2="1070" y2="397" stroke="#475569" stroke-width="2.5" marker-end="url(#arr)"/>

  <!-- Agent 03: Content Writer (Gemini Neon High) -->
  <g filter="url(#sh)">
    <rect x="1076" y="312" width="480" height="170" rx="12" fill="#FEFCE8" stroke="#CA8A04" stroke-width="2.4"/>
    <rect x="1092" y="324" width="184" height="22" rx="11" fill="#A16207"/>
    <text x="1184" y="339" text-anchor="middle" class="f pill" fill="#FFFFFF">03 · CONTENT WRITER</text>
    <rect x="1394" y="324" width="146" height="22" rx="11" fill="#FDE047" stroke="#CA8A04" stroke-width="1"/>
    <text x="1467" y="339" text-anchor="middle" class="f pill" fill="#713F12">Gemini Neon (High)</text>
    <text x="1092" y="368" class="f card-t">Zero-to-Senior A-to-Z Story Author</text>
    <text x="1092" y="389" class="f card-b">• Standalone 0→Staff arc, 3–4 sent paragraphs, TEEL + Diagram-First</text>
    <text x="1092" y="408" class="f card-b">• Covers 95–100% of concept_checklist + [Source: ...] badges</text>
    <text x="1092" y="427" class="f card-b">• 1-term-per-row glossary + Blue defs + Newline Indigo markers</text>
    <text x="1092" y="446" class="f card-b">• Real runnable Sec 5 code/CLI + 8-frame moving anim specs</text>
    <text x="1092" y="468" class="f pill" fill="#854D0E">Write: Yes  ·  Web: No  ·  File: 03_content_writer.md</text>
  </g>

  <!-- Vertical arrow from 03 down to 04 -->
  <path d="M 1316 482 L 1316 502 L 286 502 L 286 520" fill="none" stroke="#475569" stroke-width="2.5" marker-end="url(#arr)"/>

  <!-- Agent 04: Visual & Deck Builder (Gemini Neon High) -->
  <g filter="url(#sh)">
    <rect x="44" y="526" width="484" height="170" rx="12" fill="#FDF4FF" stroke="#9333EA" stroke-width="2.4"/>
    <rect x="60" y="538" width="206" height="22" rx="11" fill="#7E22CE"/>
    <text x="163" y="553" text-anchor="middle" class="f pill" fill="#FFFFFF">04 · VISUAL &amp; DECK BUILDER</text>
    <rect x="366" y="538" width="146" height="22" rx="11" fill="#FDE047" stroke="#CA8A04" stroke-width="1"/>
    <text x="439" y="553" text-anchor="middle" class="f pill" fill="#713F12">Gemini Neon (High)</text>
    <text x="60" y="582" class="f card-t">Pro C4-Plus 4K Diagrams &amp; Zero-GIF Decks</text>
    <text x="60" y="603" class="f card-b">• Adapts &amp; redraws source_images into 4K (5×) Pro C4-Plus PNGs</text>
    <text x="60" y="622" class="f card-b">• Builds Diagram-First .docx (#FEF08A yellow tags, real *italic*)</text>
    <text x="60" y="641" class="f card-b">• Renders 2× moving packet frames &amp; 4-panel comics</text>
    <text x="60" y="660" class="f card-b">• Recreates dynamic Course Animations in Slides + Doc link boxes</text>
    <text x="60" y="682" class="f pill" fill="#6B21A8">Write: Yes  ·  Web: No  ·  File: 04_visual_deck_builder.md</text>
  </g>

  <line x1="528" y1="611" x2="554" y2="611" stroke="#475569" stroke-width="2.5" marker-end="url(#arr)"/>

  <!-- Agent 05: Rules Gate & Auditor (Gemini Neon High) -->
  <g filter="url(#sh)">
    <rect x="560" y="526" width="484" height="170" rx="12" fill="#FEF2F2" stroke="#DC2626" stroke-width="2.4"/>
    <rect x="576" y="538" width="210" height="22" rx="11" fill="#B91C1C"/>
    <text x="681" y="553" text-anchor="middle" class="f pill" fill="#FFFFFF">05 · RULES GATE &amp; AUDITOR</text>
    <rect x="882" y="538" width="146" height="22" rx="11" fill="#FDE047" stroke="#CA8A04" stroke-width="1"/>
    <text x="955" y="553" text-anchor="middle" class="f pill" fill="#713F12">Gemini Neon (High)</text>
    <text x="576" y="582" class="f card-t">Cold-Read Fresher &amp; Concept-Level Gate</text>
    <text x="576" y="603" class="f card-b">• Dual-End Cold-Read Audit (0-Knowledge Beginner + Staff Depth)</text>
    <text x="576" y="622" class="f card-b">• Concept-level source audit (FAIL &lt; 90%, ignores Whisper typos)</text>
    <text x="576" y="641" class="f card-b">• Verifies source visuals adapted, yellow tags &amp; watch_rules_gate</text>
    <text x="576" y="660" class="f card-b">• Stage-1 PNG visual QA + Stage-2 Sheet PNG verification</text>
    <text x="576" y="682" class="f pill" fill="#991B1B">Write: No  ·  FAIL → Retry 03/04  ·  File: 05_rules_auditor.md</text>
  </g>

  <line x1="1044" y1="611" x2="1070" y2="611" stroke="#0F766E" stroke-width="2.5" marker-end="url(#arr-teal)"/>

  <!-- Agent 06: Cloud Publisher & Sheet Manager -->
  <g filter="url(#sh)">
    <rect x="1076" y="526" width="480" height="170" rx="12" fill="#ECFDF5" stroke="#059669" stroke-width="2.2"/>
    <rect x="1092" y="538" width="236" height="22" rx="11" fill="#047857"/>
    <text x="1210" y="553" text-anchor="middle" class="f pill" fill="#FFFFFF">06 · CLOUD PUBLISHER &amp; SHEET</text>
    <rect x="1462" y="538" width="78" height="22" rx="11" fill="#D1FAE5"/>
    <text x="1501" y="553" text-anchor="middle" class="f pill" fill="#065F46">inherit</text>
    <text x="1092" y="582" class="f card-t">Drive In-Place Sync &amp; Master Sheet Ops</text>
    <text x="1092" y="603" class="f card-b">• Bare PowerShell gdrive/gsheets with 403 backoff &amp; batch ops</text>
    <text x="1092" y="622" class="f card-b">• In-place Doc &amp; Slides updates (/present links, 0 local .pptx)</text>
    <text x="1092" y="641" class="f card-b">• Syncs Master Sheet A:N + Note Sources (Col E Type, Col J %)</text>
    <text x="1092" y="660" class="f card-b">• Runs Drive-API audit_master_sheet.py &amp; .trash quarantine</text>
    <text x="1092" y="682" class="f pill" fill="#065F46">Write: Yes  ·  Web: No  ·  File: 06_cloud_publisher.md</text>
  </g>

  <!-- Row 3: Cloud Outputs, Master Sheet Schema & Watchers -->
  <line x1="1316" y1="696" x2="1316" y2="736" stroke="#059669" stroke-width="2.5" marker-end="url(#arr-teal)"/>

  <g filter="url(#sh)">
    <rect x="24" y="742" width="494" height="174" rx="12" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="2"/>
    <rect x="40" y="754" width="218" height="22" rx="11" fill="#1D4ED8"/>
    <text x="149" y="769" text-anchor="middle" class="f pill" fill="#FFFFFF">CLOUD OUTPUTS (GOOGLE DRIVE)</text>
    <text x="40" y="798" class="f card-t">Single Source of Truth in Drive</text>
    <text x="40" y="819" class="f card-b">• Google Docs: 9-Section Diagram-First + #FEF08A tags</text>
    <text x="40" y="838" class="f card-b">• Google Slides: 1 Master Storyboard/note (/present, 0 .pptx)</text>
    <text x="40" y="857" class="f card-b">• No Overview Docs · 1 folder per note + Slides subfolder</text>
    <text x="40" y="876" class="f card-b">• Deletions move to .trash quarantine (never Drive Trash)</text>
    <text x="40" y="898" class="f pill" fill="#1D4ED8">In-Place ID Preservation  ·  Zero Local .pptx</text>
  </g>

  <g filter="url(#sh)">
    <rect x="542" y="742" width="520" height="174" rx="12" fill="#FFFFFF" stroke="#0F766E" stroke-width="2"/>
    <rect x="558" y="754" width="268" height="22" rx="11" fill="#0F766E"/>
    <text x="692" y="769" text-anchor="middle" class="f pill" fill="#FFFFFF">MASTER SHEET + NOTE SOURCES TAB</text>
    <text x="558" y="798" class="f card-t">Live Directory, Coverage &amp; Health Gate</text>
    <text x="558" y="819" class="f card-b">• Outline Tabs (A:N): D=/present Slides · E=Source · F=Live Cov %</text>
    <text x="558" y="838" class="f card-b">• Note Sources (A:J): Col E Source Type · Col F Links · Col J Concept %</text>
    <text x="558" y="857" class="f card-b">• Side Summary Panel (L4:R19): Per-course avg % &amp; live KPIs</text>
    <text x="558" y="876" class="f card-b">• Permanent Audit: gdrive export .xlsx → audit_master_sheet.py</text>
    <text x="558" y="898" class="f pill" fill="#0F766E">0 Quota Hit Audits  ·  Strict G/H/J/K Dropdowns</text>
  </g>

  <g filter="url(#sh)">
    <rect x="1086" y="742" width="490" height="174" rx="12" fill="#FFFFFF" stroke="#4F46E5" stroke-width="2"/>
    <rect x="1102" y="754" width="246" height="22" rx="11" fill="#4F46E5"/>
    <text x="1225" y="769" text-anchor="middle" class="f pill" fill="#FFFFFF">10 WATCHERS &amp; GITHUB SYNC</text>
    <text x="1102" y="798" class="f card-t">Continuous Multi-Tool Synchronization</text>
    <text x="1102" y="819" class="f card-b">• watch_universal_rules + watch_github_autopush (origin/main)</text>
    <text x="1102" y="838" class="f card-b">• watch_standards_sync (SHA256 drift) + watch_rules_gate</text>
    <text x="1102" y="857" class="f card-b">• watch_sheet_drive_sync (2-way safety + sheet_memory.md)</text>
    <text x="1102" y="876" class="f card-b">• watch_architecture + watch_documentation + agent_activity</text>
    <text x="1102" y="898" class="f pill" fill="#4F46E5">Shared by Claude Code &amp; Google Antigravity</text>
  </g>

  <!-- Bottom Footer Strip -->
  <rect x="24" y="936" width="1552" height="80" rx="12" fill="#0F172A"/>
  <text x="52" y="968" class="f foot" fill="#FDE047">QUALITY INVARIANTS:</text>
  <text x="218" y="968" class="f foot">Zero-to-Senior A-to-Z  ·  95–100% Source Capture  ·  Adapt Source Images  ·  Recreated Slides Animations  ·  Yellow [Source: ...] Badges</text>
  <text x="52" y="994" class="f sub">Both Single-Agent &amp; Multi-Agent modes run on origin/main and produce the exact same verified Cloud Docs, /present Slides &amp; Master Sheet.</text>
</svg>
"""

def main():
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    html = f"<!doctype html><html><body style='margin:0;padding:0;background:#F8FAFC'>{SVG}</body></html>"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 1040}, device_scale_factor=2)
        page.set_content(html)
        page.screenshot(path=str(OUT_PNG), full_page=True)
        browser.close()
    print(f"Rendered {OUT_PNG} ({OUT_PNG.stat().st_size // 1024} KB)")

if __name__ == "__main__":
    main()
