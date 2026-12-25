"""Render 66 bespoke Alex Xu style conceptual diagrams for the complete System Requirements series:
  rs00_01..06.png — 0.0 System Requirements - Overview (6 diagrams, 2-tier relationship map + flow)
  rs01_01..10.png — 0.1 Requirements Elicitation, Scope & Stakeholder Discovery
  rs02_01..10.png — 0.2 Functional Requirements (FR), User Stories & Acceptance Criteria (Gherkin)
  rs03_01..10.png — 0.3 Non-Functional Requirements (NFR), Durability, Compliance & Constraints
  rs04_01..10.png — 0.4 HLD vs. LLD Requirements & Production Template
  rs05_01..10.png — 0.5 Product & Engineering Docs: BRD, PRD, SRS, RFCs & ADRs
  rs06_01..10.png — 0.6 Visualizing Requirements (UML/C4) & Traceability (RTM)
"""

import asyncio
import subprocess
import sys
from pathlib import Path

SYS_SCRIPTS = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts")
if str(SYS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SYS_SCRIPTS))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    elbow_arrow,
    load_balancer_icon,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    tools_box,
    user_box,
    wrap_svg,
)
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

OUT_DIR = SYS_SCRIPTS / "cache" / "alex_xu_diagrams"


def chain3(title: str, n1: tuple, n2: tuple, n3: tuple, a1: str, a2: str, foot: str) -> tuple[str, int, int]:
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        service_box(165, 165, f"{n1[0]}\n{n1[1]}", w=210, h=64),
        arrow(275, 165, 355, 165, a1, COLORS["arrow_blue"]),
        service_box(460, 165, f"{n2[0]}\n{n2[1]}", w=210, h=64),
        arrow(570, 165, 650, 165, a2, COLORS["arrow_green"]),
        service_box(755, 165, f"{n3[0]}\n{n3[1]}", w=210, h=64),
        tools_box(460, 282, [foot], title="Key Takeaway"),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def two_box_compare(title: str, lt: str, l1: str, l2: str, rt: str, r1: str, r2: str, lf: str = "Risk / Drift", rf: str = "Clear & Testable") -> tuple[str, int, int]:
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 412, 286, ""),
        tier_box(484, 52, 412, 286, ""),
        tools_box(230, 168, [l1, l2], title=lt),
        arrow(438, 195, 482, 195, "vs", COLORS["arrow_slate"]),
        tools_box(690, 168, [r1, r2], title=rt),
        service_box(230, 280, lf, w=240, h=46, stroke=COLORS["arrow_red"]),
        service_box(690, 280, rf, w=240, h=46, stroke=COLORS["arrow_green"]),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def flow4_icons(title: str, u_lbl: str, s1: str, s2: str, s3: str, a1: str, a2: str, a3: str, foot: str) -> tuple[str, int, int]:
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        user_box(130, 168, show_browser=False, show_mobile=True, label=u_lbl),
        arrow(225, 168, 305, 168, a1, COLORS["arrow_blue"]),
        server_icon(370, 168, s1),
        arrow(430, 168, 520, 168, a2, COLORS["arrow_green"]),
        load_balancer_icon(585, 168, s2),
        arrow(645, 168, 735, 168, a3, COLORS["arrow_purple"]),
        server_cluster_icon(800, 168, s3),
        tools_box(460, 284, [foot], title="Flow Rule"),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def loop_diagram(title: str, b1: str, b2: str, b3: str, b4: str, ret_lbl: str) -> tuple[str, int, int]:
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 872, 304, ""),
        service_box(135, 155, b1, w=175, h=58),
        arrow(228, 155, 290, 155, "1", COLORS["arrow_blue"]),
        service_box(375, 155, b2, w=175, h=58),
        arrow(468, 155, 530, 155, "2", COLORS["arrow_green"]),
        service_box(615, 155, b3, w=175, h=58),
        arrow(708, 155, 760, 155, "3", COLORS["arrow_purple"]),
        service_box(820, 155, b4, w=120, h=58),
        elbow_arrow([(615, 190), (615, 286), (135, 286), (135, 190)], "", COLORS["arrow_red"], dashed=True),
        f'<text x="375" y="274" text-anchor="middle" font-family=\'-apple-system, "Segoe UI", Helvetica, Arial, sans-serif\' font-size="13" font-weight="700" fill="{COLORS["arrow_red"]}">{ret_lbl}</text>',
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def gate_funnel(title: str, g1: str, f1: str, g2: str, f2: str, ok_lbl: str) -> tuple[str, int, int]:
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 872, 304, ""),
        user_box(125, 148, show_browser=False, show_mobile=True, label="Draft"),
        arrow(215, 148, 300, 148, "1", COLORS["arrow_blue"]),
        load_balancer_icon(365, 148, g1),
        arrow(365, 200, 365, 272, f1, COLORS["arrow_red"], error_x=True, label_dx=72, label_dy=0),
        tools_box(365, 314, [f1], title="Block 1"),
        arrow(430, 148, 535, 148, "pass", COLORS["arrow_green"]),
        server_icon(600, 148, g2),
        arrow(600, 200, 600, 272, f2, COLORS["arrow_red"], error_x=True, label_dx=72, label_dy=0),
        tools_box(600, 314, [f2], title="Block 2"),
        arrow(665, 148, 755, 148, "safe", COLORS["arrow_green"]),
        server_cluster_icon(820, 148, ok_lbl),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


NOTES_DIAGS = [
    # 0.0 System Requirements - Overview (6 diagrams)
    ("rs00_01.png", lambda: flow4_icons("Diagram 1: End-to-End Requirements Request-to-Delivery Journey", "Business Goal", "0.1-0.3 Specs", "0.4-0.5 RFC", "0.6 UML/RTM", "elicit", "size", "verify", "Requirements link business intent directly to architecture, code & tests")),
    ("rs00_02.png", lambda: chain3("Diagram 2: System Requirements Taxonomy (3 Core Buckets)", ("FR (What)", "Features & flows"), ("NFR (How Well)", "Speed · Scale · SLA"), ("Constraints", "GDPR · Budget"), "0.2", "0.3", "Separate features, quality targets & hard limits before designing")),
    ("rs00_03.png", lambda: two_box_compare("Diagram 3: Tier-1 Intra-Topic Map (0.1–0.6 Dependencies)", "DISCOVERY & SPEC", "0.1 Elicit Scope & Actors", "0.2 FR + 0.3 NFR/Constraints", "DESIGN & VERIFY", "0.4 HLD/LLD + 0.5 BRD/RFC/ADR", "0.6 UML/C4 & Traceability RTM", "Inputs Locked", "Build & Track")),
    ("rs00_04.png", lambda: two_box_compare("Diagram 4: Tier-2 Cross-Topic Links Across Curriculum", "OUTSIDE FEEDS", "1.14.9 Tail Latency (p50/p99)", "2.1.5 Capacity Math", "LIVE OPS LINKS", "2.7.4 SLIs, SLOs & Error Budgets", "1.2 Arch / 1.11 SDLC / 1.12 CI/CD", "Quantify Targets", "Verify Live")),
    ("rs00_05.png", lambda: gate_funnel("Diagram 5: From Raw Idea to Approved Specification", "Scope Gate", "No Out-of-Scope", "Quality Gate", "Vague NFR", "Signed RFC")),
    ("rs00_06.png", lambda: loop_diagram("Diagram 6: Anti-Drift Lifecycle Across Notes 0.1–0.6", "0.1 Elicit", "0.2-0.3 FR/NFR", "0.4-0.5 RFC/ADR", "0.6 RTM", "Loop back on scope change or SLO breach to keep docs live")),

    # 0.1 Requirements Elicitation, Scope & Stakeholder Discovery (10)
    ("rs01_01.png", lambda: two_box_compare("Diagram 1: Guessing Wishes vs. Structured Elicitation", "GUESSING", "Hidden assumptions explode late", "Endless scope creep", "ELICITATION", "Clear actors & boundaries", "Signed In-Scope / Out-of-Scope", "Late Rework", "Aligned Team")),
    ("rs01_02.png", lambda: chain3("Diagram 2: Real-Life Analogy — Architect Interview", ("Owner Wish", "Nice big house"), ("Rooms & Budget", "Q&A Session"), ("Site Plan", "Fixed Boundary"), "ask why", "write", "Good questions expose unstated limits before drawing walls")),
    ("rs01_03.png", lambda: chain3("Diagram 3: The 3 Core Inputs to Elicitation", ("Stakeholders", "Users · PM · Legal"), ("Constraints", "Budget · Time"), ("Legacy Reality", "Existing APIs"), "align", "bound", "Collect business, legal, and technical truths together")),
    ("rs01_04.png", lambda: chain3("Diagram 4: Scope Boundary Ring (In vs. Out)", ("In-Scope v1", "Core MVP Flows"), ("Deferred v2", "Future Roadmap"), ("Out-of-Scope", "Explicitly No"), "prioritize", "park", "Writing what you will NOT build saves half your schedule")),
    ("rs01_05.png", lambda: flow4_icons("Diagram 5: From Ambiguous Prompt to Scoped Brief", "Prompt", "Ask Why x5", "List Actors", "Lock Scope", "clarify", "map", "sign", "Convert broad wishes into concrete actors & version-1 limits")),
    ("rs01_06.png", lambda: flow4_icons("Diagram 6: 5-Step Elicitation Pipeline", "Stakeholder", "1-2 Scope/FR", "3 Math/Scale", "4-5 NFR/Test", "elicit", "size", "verify", "Every step reduces ambiguity until specs are testable")),
    ("rs01_07.png", lambda: chain3("Diagram 7: E-Commerce Discovery Session Output", ("Actors", "Buyer · Admin"), ("Core Journeys", "Search · Checkout"), ("Out-of-Scope", "Crypto · Auctions"), "flows", "limits", "One 45-minute workshop prevents weeks of wrong coding")),
    ("rs01_08.png", lambda: two_box_compare("Diagram 8: Stakeholder Mapping (Who Decides What)", "PRODUCT & LEGAL", "PM owns priority & MVP", "Legal owns GDPR / PCI rules", "ENGINEERING", "Arch owns feasibility & CAP", "SRE owns SLA & on-call cost", "What & Limits", "How & Risk")),
    ("rs01_09.png", lambda: gate_funnel("Diagram 9: Discovery Readiness Gates", "Boundary Gate", "Missing Out-Scope", "Assumption Gate", "Unverified Guess", "Ready for FR")),
    ("rs01_10.png", lambda: loop_diagram("Diagram 10: Prototype & Feedback Discovery Loop", "Interview", "Low-Fi Flow", "Test w/ User", "Lock Scope", "Iterate fast on paper before engineering locks sprint dates")),

    # 0.2 Functional Requirements (FR), User Stories & Acceptance Criteria (Gherkin) (10)
    ("rs02_01.png", lambda: two_box_compare("Diagram 1: Vague Feature Wish vs. Testable FR", "VAGUE WISH", "Support checkout smoothly", "No failure or retry rule", "TESTABLE FR", "Pre/post-conditions locked", "Gherkin Given/When/Then pass/fail", "Bug Disputes", "Clear Contract")),
    ("rs02_02.png", lambda: chain3("Diagram 2: Real-Life Analogy — Vending Machine Rule", ("Coin + Select", "Pre-condition"), ("Drop Snack", "Success Output"), ("Refund if Empty", "Error Path"), "valid", "fail", "Every FR specifies both the happy path and empty/error path")),
    ("rs02_03.png", lambda: chain3("Diagram 3: Anatomy of a Complete Functional Requirement", ("Inputs", "Valid & invalid"), ("Behavior", "State change"), ("Post-condition", "Final DB state"), "check", "commit", "Never leave error states or side effects unstated")),
    ("rs02_04.png", lambda: chain3("Diagram 4: User Story -> INVEST -> Gherkin", ("User Story", "As X, I want Y"), ("INVEST Check", "Small & Testable"), ("Gherkin", "Given/When/Then"), "refine", "prove", "Stories start talk; Gherkin proves when the job is done")),
    ("rs02_05.png", lambda: flow4_icons("Diagram 5: Evolving One Story Into Automated Tests", "PM Story", "FR-01 Spec", "Gherkin File", "CI Pass", "detail", "bdd", "run", "Acceptance criteria become executable regression tests")),
    ("rs02_06.png", lambda: flow4_icons("Diagram 6: E-Commerce Checkout FR-1 to FR-3 Flow", "Shopper", "FR-1 Order", "FR-2 Hold 15m", "FR-3 Webhook", "pay", "lock", "async", "Checkout isolates sync payment from async notifications")),
    ("rs02_07.png", lambda: chain3("Diagram 7: Happy Path vs. Edge Cases Matrix", ("Happy Path", "Valid payment"), ("Boundary Case", "Last item = 1"), ("Failure Case", "Card timeout"), "guard", "recover", "Production bugs live inside boundary and failure paths")),
    ("rs02_08.png", lambda: two_box_compare("Diagram 8: Imperative Code vs. Declarative Gherkin", "CODE-COUPLED", "Click button #submit-btn", "Breaks when UI changes", "BEHAVIOR GHERKIN", "Given stock=1 When 2 buy", "Then 1 order succeeds", "Brittle Tests", "Readable Spec")),
    ("rs02_09.png", lambda: gate_funnel("Diagram 9: FR Quality & INVEST Gates", "INVEST Gate", "Too Big / Vague", "Edge-Case Gate", "No Error Path", "Sprint Ready")),
    ("rs02_10.png", lambda: loop_diagram("Diagram 10: Story Splitting & Acceptance Refinement", "Epic", "Slice FR-01", "Add Gherkin", "Review QA", "Split large epics into vertical slices testable in 1–2 days")),

    # 0.3 Non-Functional Requirements (NFR), Durability, Compliance & Constraints (10)
    ("rs03_01.png", lambda: two_box_compare("Diagram 1: Unmeasured Adjectives vs. Quantified NFRs", "VAGUE NFR", "Fast, scalable & reliable", "Cannot test or alert on it", "QUANTIFIED NFR", "p99 < 100ms · 10k RPS", "99.99% avail · 11-nines dur", "Launch Outage", "Testable Target")),
    ("rs03_02.png", lambda: chain3("Diagram 2: Real-Life Analogy — Bridge Load Rating", ("Car Traffic", "Normal Load"), ("Max 40 Tons", "NFR Limit"), ("Earthquake Rule", "Constraint"), "design", "law", "A bridge fails if you only specify where it goes, not its load")),
    ("rs03_03.png", lambda: chain3("Diagram 3: SLI -> SLO -> SLA Buffer Stack", ("SLI (Metric)", "Live p99 / 5xx"), ("SLO (Target)", "99.95% internal"), ("SLA (Contract)", "99.9% public"), "track", "buffer", "Always keep your internal SLO tighter than your legal SLA")),
    ("rs03_04.png", lambda: chain3("Diagram 4: CAP & PACELC Trade-Off Triangle", ("Partition (P)", "AP vs. CP"), ("Else Normal (E)", "Latency vs. Cons"), ("Durability", "99.999999999%"), "pick", "persist", "Declare consistency & durability rules before picking a DB")),
    ("rs03_05.png", lambda: flow4_icons("Diagram 5: Scaling NFRs From 100 to 100k RPS", "Traffic", "p99 < 50ms", "Cache + Shards", "10x Spike OK", "measure", "scale", "survive", "NFR numbers tell you when a single server stops being enough")),
    ("rs03_06.png", lambda: flow4_icons("Diagram 6: Security & Compliance Constraint Layer", "Request", "OAuth2 / OIDC", "RBAC + Mask", "Audit Log", "auth", "guard", "record", "Security and GDPR/PCI-DSS are constraints, not optional features")),
    ("rs03_07.png", lambda: chain3("Diagram 7: Availability Nines vs. Yearly Downtime", ("99.9% (3 nines)", "8.76 hrs/yr"), ("99.99% (4)", "52.6 min/yr"), ("99.999% (5)", "5.26 min/yr"), "10x", "10x", "Each extra nine multiplies infra redundancy and cost")),
    ("rs03_08.png", lambda: two_box_compare("Diagram 8: Durability vs. Availability", "AVAILABILITY", "Can serve requests NOW?", "Measured in uptime %", "DURABILITY", "Is stored data NEVER lost?", "Measured in 11 nines (S3)", "Online Now", "Data Intact")),
    ("rs03_09.png", lambda: gate_funnel("Diagram 9: NFR & Compliance Release Gates", "Perf/SLA Gate", "p99 Breach", "Compliance Gate", "Missing Masking", "Prod Sign-Off")),
    ("rs03_10.png", lambda: loop_diagram("Diagram 10: Error Budget Burn & Remediation Loop", "Live SLI", "Check SLO", "Burn > Threshold", "Freeze Deploys", "Pause risky features when error budget burns too fast")),

    # 0.4 HLD vs. LLD Requirements & Production Template (10)
    ("rs04_01.png", lambda: two_box_compare("Diagram 1: Wrong Altitude Mix-Up vs. Clean HLD/LLD Split", "MIXED ALTITUDE", "Debating DTOs during QPS sizing", "Or skipping thread safety", "CLEAN SPLIT", "HLD: topology, BW, storage, DR", "LLD: classes, locks, GC, DI", "Slow Design", "Clear Ownership")),
    ("rs04_02.png", lambda: chain3("Diagram 2: Real-Life Analogy — City Map vs. House Plan", ("City Map", "HLD Systems"), ("Floor Plan", "LLD Modules"), ("Wiring Detail", "Code Contracts"), "zoom in", "build", "Pick the right zoom level for the decision in front of you")),
    ("rs04_03.png", lambda: chain3("Diagram 3: Capacity Scoping Conversion Chain", ("DAU / MAU", "Daily Users"), ("QPS & IOPS", "Read:Write Ratio"), ("5-Yr Storage", "BW In/Out MB/s"), "peaks", "grow", "Translate user counts into real disks, NICs, and servers")),
    ("rs04_04.png", lambda: two_box_compare("Diagram 4: HLD Protocols vs. LLD Contracts", "HLD PROTOCOLS", "HTTP/2, gRPC, WebSockets", "Kafka / SQS broker payloads", "LLD CONTRACTS", "Method signatures & exceptions", "DTOs, DI & SOLID interfaces", "Network Edge", "In-Process")),
    ("rs04_05.png", lambda: flow4_icons("Diagram 5: Zooming From HLD Spec to LLD Code", "1M DAU", "HLD Spec", "LLD Class", "Java/Py Code", "size", "design", "ship", "HLD constrains LLD; LLD delivers HLD invariants safely")),
    ("rs04_06.png", lambda: flow4_icons("Diagram 6: Production Requirements Template Pipeline", "Template", "1. Scope", "2-3. FR & NFR", "4. Capacity", "fill", "quant", "lock", "One standard template stops teams from forgetting IOPS or DR")),
    ("rs04_07.png", lambda: chain3("Diagram 7: Key Invariants (HLD vs. LLD)", ("HLD Invariants", "HA · DR · CAP"), ("LLD Invariants", "Thread-safe · GC"), ("Shared Goal", "Zero corruption"), "align", "verify", "Both altitudes protect correctness under stress")),
    ("rs04_08.png", lambda: chain3("Diagram 8: Read-Heavy vs. Write-Heavy Ratios", ("100:1 Read", "Feed / TinyURL"), ("1:1 Balanced", "Chat / Docs"), ("1:10 Write", "Metrics / IoT"), "cache", "shard", "Read/write ratio dictates caching vs. write-optimized storage")),
    ("rs04_09.png", lambda: gate_funnel("Diagram 9: HLD/LLD Template Completeness Gates", "Math Gate", "No 5-Yr Storage", "Contract Gate", "No Error DTO", "Ready to Build")),
    ("rs04_10.png", lambda: loop_diagram("Diagram 10: Re-Sizing Capacity as Traffic Grows 10x", "Actual QPS", "Compare Spec", "Update Math", "Scale Tier", "Re-check assumptions every quarter against real telemetry")),

    # 0.5 Product & Engineering Docs: BRD, PRD, SRS, RFCs & ADRs (10)
    ("rs05_01.png", lambda: two_box_compare("Diagram 1: Tribal Chat Memory vs. Versioned Design Docs", "SLACK MEMORY", "Decisions buried in 10k chats", "New hires repeat old mistakes", "DOC CHAIN", "RFC peer review before coding", "Immutable ADR decision log", "Lost Context", "Durable Memory")),
    ("rs05_02.png", lambda: chain3("Diagram 2: Real-Life Analogy — Court Transcript & Law", ("Business Case", "BRD / PRD"), ("Technical Trial", "RFC Review"), ("Final Ruling", "ADR Record"), "debate", "record", "Write decisions down once so teams stop re-litigating them")),
    ("rs05_03.png", lambda: chain3("Diagram 3: BRD -> PRD -> SRS Scope Ladder", ("BRD", "Why & ROI"), ("PRD", "What & Metrics"), ("SRS", "Formal Contract"), "product", "spec", "Each document answers a different stakeholder's question")),
    ("rs05_04.png", lambda: chain3("Diagram 4: RFC Lifecycle (Draft -> Review -> Ship)", ("Draft RFC", "Problem & Opts"), ("Peer Review", "Comments & Fixes"), ("Accepted", "Build + Archive"), "share", "lock", "Cheap peer feedback catches flawed designs before coding")),
    ("rs05_05.png", lambda: flow4_icons("Diagram 5: From Business Goal to ADR in Git", "Sponsor", "PRD", "RFC Review", "ADR-007.md", "fund", "design", "decide", "Commit ADRs right next to source code for fast discovery")),
    ("rs05_06.png", lambda: flow4_icons("Diagram 6: Anatomy of an Architecture Decision Record", "Context", "Options A/B", "Decision", "Consequences", "weigh", "pick", "own", "Record rejected options and trade-offs, not just the winner")),
    ("rs05_07.png", lambda: two_box_compare("Diagram 7: One-Pager vs. Full RFC", "1-PAGER", "Low risk, 1 team, <2 weeks", "Ship fast after quick review", "FULL RFC", "Multi-team, schema, SLA change", "Requires cross-team sign-off", "Lightweight", "High-Rigor")),
    ("rs05_08.png", lambda: chain3("Diagram 8: Superseding an Old ADR Safely", ("ADR-003", "Superseded"), ("New Evidence", "10x Load Shift"), ("ADR-014", "Accepted"), "trigger", "append", "Never delete old ADRs—mark them Superseded and link the new one")),
    ("rs05_09.png", lambda: gate_funnel("Diagram 9: RFC Approval & Sign-Off Gates", "Options Gate", "Only 1 Option", "Risk Gate", "No Rollback Plan", "Approved RFC")),
    ("rs05_10.png", lambda: loop_diagram("Diagram 10: Doc Review & ADR Update Feedback Loop", "Ship Code", "Measure Prod", "Spot Trade-Off", "New ADR", "Keep ADRs honest by updating status when reality shifts")),

    # 0.6 Visualizing Requirements (UML/C4) & Traceability (RTM) (10)
    ("rs06_01.png", lambda: two_box_compare("Diagram 1: Wall-of-Text Spec vs. Visual + RTM", "WALL OF TEXT", "Hidden actors & missed states", "Specs silently drift from code", "VISUAL + RTM", "UML/C4 expose gaps in 10 sec", "RTM links ID -> RFC -> Test", "Blind Spots", "Zero Drift")),
    ("rs06_02.png", lambda: chain3("Diagram 2: Real-Life Analogy — Subway Map & Ticket Log", ("System Map", "C4 / Use Case"), ("Route Schedule", "Sequence / State"), ("Audit Log", "RTM Matrix"), "navigate", "verify", "Visual maps show flow; the matrix proves every stop is tested")),
    ("rs06_03.png", lambda: chain3("Diagram 3: Picking the Right UML/C4 Diagram", ("Use Case / C4", "Who & Boundaries"), ("Sequence", "Step-by-step API"), ("State / Activity", "Lifecycle rules"), "zoom", "flows", "Pick the simplest diagram that removes today's confusion")),
    ("rs06_04.png", lambda: chain3("Diagram 4: Bridging Requirements to UML & C4", ("FR / Actors", "0.2 Spec"), ("Use Case + Seq", "UML Diagrams"), ("C4 Container", "Arch Topology"), "model", "deploy", "One requirement flows smoothly into behavior & infra views")),
    ("rs06_05.png", lambda: flow4_icons("Diagram 5: End-to-End Traceability Chain", "FR-01 ID", "RFC / UML", "API / Code", "Test / SLO", "design", "code", "prove", "Every ID links forward to proof and backward to business value")),
    ("rs06_06.png", lambda: flow4_icons("Diagram 6: Detecting Scope Creep With RTM", "New Request", "Check RTM", "No FR ID?", "Block / RFC", "scan", "miss", "gate", "Unlinked features show up instantly as untracked scope creep")),
    ("rs06_07.png", lambda: chain3("Diagram 7: State Machine Preventing Illegal Transitions", ("DRAFT", "Editable"), ("PAID", "Immutable"), ("REFUNDED", "Terminal"), "pay", "refund", "State diagrams stop bugs like refunding an unpaid order")),
    ("rs06_08.png", lambda: two_box_compare("Diagram 8: Forward vs. Backward Traceability", "FORWARD RTM", "FR -> Design -> Code -> Test", "Finds untested requirements", "BACKWARD RTM", "Code -> FR -> Business Goal", "Finds gold-plated dead code", "Coverage", "Relevance")),
    ("rs06_09.png", lambda: gate_funnel("Diagram 9: Traceability & Release Sign-Off Gates", "Link Gate", "Orphan FR ID", "Test Gate", "No Green Test", "Ready to Ship")),
    ("rs06_10.png", lambda: loop_diagram("Diagram 10: Continuous Anti-Drift RTM Sync Loop", "Change Req", "Update FR/RFC", "Update Diagram", "Pass CI Tests", "Treat specs, diagrams, and tests as one synced artifact in Git")),
]


async def render_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for fname, fn in NOTES_DIAGS:
            svg, w, h = fn()
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            await page.set_content(f"<html><body style='margin:0;background:#fff;'>{svg}</body></html>")
            await page.locator("svg").screenshot(path=str(OUT_DIR / fname))
            trim(OUT_DIR / fname)
            await page.close()
        await browser.close()
    print(f"Rendered {len(NOTES_DIAGS)} diagrams into {OUT_DIR}", flush=True)


if __name__ == "__main__":
    asyncio.run(render_all())
    subprocess.run("git add engine/scripts/cache/alex_xu_diagrams/rs0*.png", shell=True, check=True)
    subprocess.run('git commit -m "Render 66 Alex Xu diagrams for System Requirements series (0.0-0.6)"', shell=True)
    subprocess.run("git push origin main", shell=True)
    print("[Done] Pushed all 66 System Requirements series diagrams!")
