"""Publish the complete 22-step study note:
  0.1 System Requirements & SLA Thinking (1SxzJSuixNXHRsbFWQfgMoRJ4aaif8BduNH-GCHfAJg4)
with 100% Universal-Rule compliance on the very first pass:
  Rules 44, 49, 50, 54, 56, 58, 63, 64, 82, 83, 86, 88, 92, 93, 94, 100, 101, 102, 104.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_cicd_all_notes as pub
from note_quality_gate import postpublish_verify

DOC_ID = "1SxzJSuixNXHRsbFWQfgMoRJ4aaif8BduNH-GCHfAJg4"


def std_diags(items: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
    return [
        (
            f"Diagram {i+1}: {cap}",
            f"How to read Diagram {i+1}: {how}",
            f"Diagram {i+1} Description: {desc}",
        )
        for i, (cap, how, desc) in enumerate(items)
    ]


def build_cfg() -> dict:
    return {
        "doc_id": DOC_ID,
        "prefix": "req01",
        "title": "0.1 System Requirements & SLA Thinking",
        "subtitle": "1. Fundamentals  ·  System Requirements & SLA Thinking  ·  22-Step Study Guide",
        "intro": (
            "Complete 22-Step Study Guide (1. Fundamentals) — how engineers turn vague business wishes into "
            "clear, measurable Functional Requirements (FR), Non-Functional Requirements (NFR), Constraints, "
            "SLAs/SLOs, HLD/LLD specifications, RFCs/ADRs, and testable acceptance criteria [1, 2]. "
            "Synthesizes and expands the restored archive note System_Requirements_Engineering.md."
        ),
        "in_real_life": (
            "In real life: Imagine hiring a builder and saying, \"Build me a nice house.\" Without rooms, budget, "
            "plumbing specs, or earthquake rules, you get a house you cannot live in—and tearing down concrete "
            "walls costs 100x more than changing a pencil line on a blueprint. Software works the exact same way."
        ),
        "s1_p1": (
            "Every software system starts as an ambiguous problem (\"users want faster checkout\"). "
            "First, engineers elicit scope and boundaries (explicit In-Scope vs. Out-of-Scope). "
            "Second, they classify every requirement using a clean taxonomy (a structured classification system) "
            "into three buckets: Functional Requirements (what the system does), Non-Functional Requirements "
            "(how well it performs), and Constraints (fixed legal, budget, or vendor limits). "
            "Third, they quantify numbers—DAU (Daily Active Users), QPS (Queries Per Second), p99 latency, "
            "availability, and durability—so the team builds one predictable, testable contract."
        ),
        "s1_key": (
            "Key idea: System Requirements Engineering turns ambiguous ideas into measurable engineering contracts "
            "before a single line of production code is written."
        ),
        "s2_p1": (
            "Functional Requirements (FR) define what the system must specifically do—its features, core user workflows, "
            "inputs, validation rules, pre-conditions (what must be true before an action runs), deterministic outputs, "
            "error handling, and post-conditions (the guaranteed state after completion). "
            "Teams often write FRs as User Stories (\"As a shopper, I want to...\") checked with INVEST "
            "(Independent, Negotiable, Valuable, Estimable, Small, Testable) and verified with Gherkin acceptance "
            "criteria (Given/When/Then scenarios)."
        ),
        "s2_p2": (
            "Non-Functional Requirements (NFR / Quality Attributes) define how well the system operates: "
            "Performance (p50/p95/p99 latency and throughput — cross-link 1.14.9), Scalability (RPS/QPS, 10x spikes, "
            "horizontal vs. vertical), Availability (99.9% vs. 99.99% uptime, MTTR/MTTD — cross-link 2.7.5), "
            "Reliability (fault tolerance, idempotent writes, error rate <0.01%), Consistency (Strong vs. Eventual, "
            "CAP and PACELC trade-offs), Durability (99.999999999% data persistence), Security (OAuth2, OIDC, RBAC, "
            "encryption at-rest/in-transit, data masking, tamper-evident audit logs), and Observability "
            "(metrics, logs, distributed tracing). Constraints lock fixed limits such as GDPR, HIPAA, PCI-DSS, "
            "cloud vendor rules, legacy interoperability, and monthly budget."
        ),
        "s2_key": (
            "Key idea: FRs shape your APIs and business code; NFRs shape your architecture, caching, and replication; "
            "Constraints eliminate disallowed options immediately."
        ),
        "words": (
            "Words you need: Taxonomy (structured filing system separating FR, NFR, and Constraints). "
            "SLA (Service Level Agreement, a legal contract promising uptime/latency with penalties). "
            "SLO (Service Level Objective, the stricter internal engineering target). "
            "SLI (Service Level Indicator, the live metric measured, such as error rate or p99 latency). "
            "Durability (probability stored data is never lost). "
            "PACELC (extends CAP: even without a partition, trade Latency vs. Consistency)."
        ),
        "s3_p1": (
            "Consider a real-world E-Commerce Checkout flow. Instead of writing \"build checkout,\" an architect "
            "breaks it into concrete, deterministic FRs: "
            "FR-1 (Cart Conversion) converts active cart items into an immutable Order record only after payment "
            "authorization succeeds. "
            "FR-2 (Inventory Allocation) places a 15-minute stock reservation hold during checkout so two shoppers "
            "cannot buy the last item simultaneously. "
            "FR-3 (Async Notification) emits an order-confirmed event to dispatch emails and warehouse webhooks "
            "without blocking the shopper's HTTP response."
        ),
        "s3_p2": (
            "Beside those FRs sit measurable NFRs and SLAs: Checkout API p99 latency < 250 ms, error rate < 0.01%, "
            "payment writes strictly idempotent (safe to retry without double-charging), 99.99% availability "
            "(~52 minutes downtime/year), strong consistency on inventory decrement, and 99.999999999% (eleven nines) "
            "durability on finalized order records under PCI-DSS compliance."
        ),
        "s5": (
            "Before you draft a specification, make sure you understand three core ideas: "
            "(1) Request/response basics (how a client calls an API and receives status codes), "
            "(2) The difference between an average and a tail percentile like p99 (100 slow requests can hide inside "
            "a healthy average), and "
            "(3) Basic trade-offs (every engineering choice—consistency vs. latency, cost vs. redundancy—gives up "
            "something to gain something else)."
        ),
        "s6_p": (
            "Requirements engineering evolved from rigid upfront paperwork into living, collaborative specifications "
            "that stay tied to automated tests and live production SLOs."
        ),
        "s8": (
            "Without structured requirements, teams suffer four expensive failures: "
            "(1) Ambiguity (engineers build conflicting interpretations of the same feature), "
            "(2) Scope creep (untracked wishes expand deadlines endlessly), "
            "(3) Hidden bottlenecks (systems crash on launch day because nobody estimated peak QPS or IOPS), and "
            "(4) Unmeasurable quality (\"make it fast\" cannot be tested or alerted on). "
            "A structured spec fixes all four by locking boundaries, numbers, and Gherkin pass/fail criteria early."
        ),
        "s9": (
            "Think of constructing an office tower. The client brief describes goals and budget. "
            "The architect's blueprint specifies room counts (FRs), wind-load and fire-safety ratings (NFRs), "
            "and city zoning height caps (Constraints). Only after the blueprint passes inspection do builders "
            "pour concrete. Moving a doorway in pencil costs $10; moving it with a jackhammer costs $100,000."
        ),
        "s12": (
            "Follow the 5-Step Requirements Elicitation Framework so nothing slips through: "
            "Step 1 (Clarify Scope & Boundaries) explicitly lists In-Scope and Out-of-Scope items with stakeholders. "
            "Step 2 (Enumerate Functional Use Cases) maps primary actors, entry points, and end-to-end journeys. "
            "Step 3 (Derive Traffic & Capacity Math) converts DAU/MAU into Read/Write QPS, bandwidth, IOPS, and "
            "5-year storage (cross-link 2.1.5 Back-of-the-Envelope Capacity Math). "
            "Step 4 (Pinpoint NFRs & CAP/PACELC Priorities) picks AP vs. CP and Latency vs. Consistency intentionally. "
            "Step 5 (Formalize Acceptance Criteria) locks testable Gherkin scenarios and measurable SLIs/SLOs."
        ),
        "s13": (
            "HLD (High-Level Design) and LLD (Low-Level Design) requirements zoom in at different altitudes. "
            "HLD governs macro system boundaries, distributed topology, data pipelines, capacity scoping "
            "(QPS, DAU, network bandwidth, TB/PB storage), external protocols (HTTP/2, gRPC, WebSocket, message "
            "broker payloads), and invariants like High Availability, Partition Tolerance, and Disaster Recovery. "
            "LLD governs micro class structure, object interfaces, memory footprint, thread pools, lock contention, "
            "GC pauses, method signatures, exceptions, DTOs, dependency injection, concurrency safety, and SOLID."
        ),
        "s14_p": (
            "Below is the reusable Production Requirements Template (preserved from the restored archive note and "
            "updated with Gherkin, Durability, 5-year storage, incoming/outgoing bandwidth, and IOPS). Copy it "
            "at the start of any HLD, LLD, or RFC document:"
        ),
        "code": (
            "# [System Name] - Requirements Specification\n"
            "  Scope & Goals: Objective | In-Scope | Out-of-Scope\n"
            "  FR-01: Convert cart -> immutable Order after payment auth\n"
            "  FR-02: Reserve inventory 15m (fail if stock == 0)\n"
            "  FR-03: Emit async order.confirmed webhook + email\n"
            "  Gherkin: Given stock=1 When 2 buyers pay Then 1 succeeds\n"
            "  NFR: Avail 99.99% | Read p99 <20ms | Write p99 <100ms\n"
            "  NFR: Durability 99.999999999% | Error <0.01% | Idempotent\n"
            "  Scale: DAU/MAU | Read:Write QPS (100:1) | IOPS\n"
            "  Storage: Daily GB/day -> 5-Year TB | BW In/Out MB/s"
        ),
        "s15": (
            "Review every draft spec through two strict gates before coding starts. "
            "Gate 1 (Ambiguity & Scope Gate) blocks specs missing an explicit Out-of-Scope list, actor list, or "
            "failure-path behavior. "
            "Gate 2 (Measurability & Gherkin/SLA Gate) rejects vague words like \"fast,\" \"scalable,\" or \"secure\" "
            "unless replaced by numbers (p99 < 200 ms, 10k RPS peak, OAuth2 + encrypted at rest) and pass/fail "
            "Given/When/Then acceptance tests."
        ),
        "s16": (
            "Keep requirements alive after launch with a Requirement Traceability Matrix (RTM). "
            "Every requirement ID (FR-01, NFR-02) links forward to its RFC/ADR decision, UML/C4 diagram "
            "(Use Case, Activity, Sequence, State), API contract, automated test suite, and live production SLO "
            "dashboard. When a requirement changes, update the RFC and write a new ADR rather than letting code "
            "silently drift away from documentation."
        ),
        "yellow": [
            "ambiguous problem",
            "measurable engineering contracts",
            "immutable Order record",
            "15-minute stock reservation",
            "eleven nines",
            "moving it with a jackhammer costs $100,000",
            "Requirement Traceability Matrix",
        ],
        "diags": std_diags([
            ("From Vague Idea to Production System Requirements", "Read left to right: vague business goals are sorted by taxonomy into FR, NFR, and Constraints, then quantified into a signed spec with QPS, SLA, and test targets.", "This diagram maps the end-to-end transformation of an ambiguous idea into an engineering contract. On the left, Business Goal captures why the product exists. The middle node applies the Taxonomy (FR, NFR, Constraints) so unrelated concerns stop colliding. On the right, Signed Spec adds measurable numbers (QPS, latency, SLA, tests) so implementation starts with shared clarity."),
            ("System Requirements Taxonomy (3 Core Buckets)", "Scan left to right across the three core buckets: FR (what it does), NFR (how well it works), and Constraints (fixed limits you cannot change).", "This diagram shows the three-bucket taxonomy that prevents messy, flat requirement lists. FR (What) drives APIs, business logic, and data models. NFR (How Well) drives architecture choices like caching, load balancing, and replication. Constraints (Limits) enforce legal compliance (GDPR, HIPAA, PCI-DSS), cloud rules, and budget caps. Takeaway: classify every requirement before designing components."),
            ("E-Commerce Checkout FR Flow", "Follow the circled numbers 1 to 3 from Shopper through Cart->Order, 15-min Inventory Hold, and Async Mail/Webhook dispatch.", "This diagram walks through the concrete E-Commerce Checkout worked example. Step 1 (pay) triggers FR-1 to convert the cart into an immutable Order after payment authorization. Step 2 (reserve) executes FR-2 to lock inventory for 15 minutes against overselling. Step 3 (event) executes FR-3 asynchronously so email and warehouse webhooks never block the shopper's HTTP response."),
            ("Ad-Hoc Guessing vs. Structured Requirements", "Compare the left red-bordered failure box (no requirements) with the right green-bordered box (structured specification).", "This side-by-side comparison shows why teams invest time upfront. On the left, skipping specs leads to conflicting implementations, hidden scaling crashes, and costly late rework. On the right, explicit In-Scope/Out-of-Scope boundaries plus measurable p99, SLA, and durability goals yield predictable architecture and clean, testable delivery."),
            ("Real-Life Analogy — Building Blueprint Before Bricks", "Read left to right: Client Brief leads to Architect Blueprint (paper fixes are cheap), which gates Construction (concrete fixes are expensive).", "This analogy compares software specs to building construction. Changing a room layout during the Client Brief or Blueprint stage costs almost nothing. Once crews pour concrete (production code and cloud infrastructure), reversing a bad structural choice costs orders of magnitude more. Always validate requirements on paper before writing production code."),
            ("The 5-Step Requirements Elicitation Pipeline", "Follow the pipeline from Stakeholder through Steps 1-2 (Scope & FR), Step 3 (Capacity Math), and Steps 4-5 (NFR & Gherkin).", "This diagram illustrates the repeatable 5-step elicitation workflow. Stakeholders begin with a broad goal. Steps 1 and 2 lock boundaries and functional use cases. Step 3 translates user volume into concrete QPS, bandwidth, IOPS, and 5-year storage math. Steps 4 and 5 pin down NFRs, CAP/PACELC priorities, and testable Gherkin acceptance criteria."),
            ("HLD Requirements vs. LLD Requirements", "Compare the left HLD (macro) box with the right LLD (micro) box across metrics, protocols, and invariants.", "This comparison separates macro High-Level Design requirements from micro Low-Level Design requirements. HLD covers DAU, QPS, bandwidth, 5-year storage, IOPS, HTTP/2/gRPC/WebSocket/broker payloads, DR, and CAP. LLD zooms into single-process design: method signatures, DTOs, dependency injection, SOLID principles, thread safety, lock contention, and GC pauses."),
            ("BRD -> PRD -> SRS -> RFC -> ADR Document Chain", "Trace left to right from product alignment docs (BRD/PRD), through technical peer review (SRS/RFC), to durable decision logs (ADR).", "This diagram shows how real engineering organizations sequence specification documents. BRD and PRD align stakeholders on why and what to build. SRS and RFC specify how to build it and go through peer engineering review. ADR logs record why Option X beat Option Y so future teams understand historical trade-offs."),
            ("Requirement Review & Acceptance Criteria Gates", "Follow Draft Spec left to right through Ambiguity Gate and Gherkin/SLA Gate; red downward arrows show what blocks approval.", "This gate diagram defines two quality checks before engineering starts. Ambiguity Gate rejects any draft missing an Out-of-Scope section or actor list. Gherkin/SLA Gate rejects unmeasurable adjectives like 'fast' or 'reliable' until converted into numbers and pass/fail scenarios. Only passing drafts become Approved RFCs."),
            ("Traceability Matrix (RTM) & Anti-Drift Loop", "Follow steps 1 to 3 from FR/NFR ID through RFC/UML and API/Code to Test/SLO, with the dashed red feedback loop catching drift.", "This diagram visualizes the Requirement Traceability Matrix (RTM). Every numbered FR/NFR maps forward to its design doc (RFC/UML), implementation (API/Code), and verification (automated Test/live SLO). Whenever requirements change or SLOs drift, the red feedback arrow routes back to update the ID, RFC, and ADR together—eliminating stale specs and silent scope creep."),
        ]),
        "tables": {
            "s4": ([168, 240, 240], [
                ["Stage", "What Requirements Feed", "Downstream Artifact"],
                ["Discovery (0.1)", "Problem, actors, In-Scope / Out-of-Scope", "BRD / PRD"],
                ["Architecture (HLD)", "QPS, IOPS, 5-yr storage, CAP/PACELC, SLA", "RFC / C4 Diagrams"],
                ["Implementation (LLD)", "FRs, DTOs, method contracts, thread safety", "UML / API OpenAPI"],
                ["Testing & Ops", "Gherkin criteria, p99 target, error rate", "E2E Tests & SLO Alerts"],
            ]),
            "s6": ([118, 190, 340], [
                ["Era", "Milestone", "Why It Matters"],
                ["1970s-80s", "Waterfall SRS (IEEE 830)", "Introduced formal FR/NFR specs, but too rigid for fast changes"],
                ["2001", "Agile Manifesto & User Stories", "Shifted toward iterative discovery and testable acceptance criteria"],
                ["2010s", "Google SRE (SLI / SLO / Error Budget)", "Replaced vague uptime wishes with mathematical reliability targets"],
                ["Modern", "RFCs, ADRs & Living Traceability", "Lightweight peer-reviewed design docs versioned right inside Git"],
            ]),
            "s7": ([175, 225, 248], [
                ["Term", "Literal Meaning", "Simple Mental Model"],
                ["Taxonomy", "Arrangement / classification", "Filing cabinet separating FR, NFR, and Constraints"],
                ["Elicitation", "Drawing out hidden facts", "Interviewing stakeholders to uncover unspoken needs"],
                ["SLA / SLO / SLI", "Agreement / Objective / Indicator", "Promise / Target / Thermometer reading"],
                ["ADR", "Architecture Decision Record", "Short receipt explaining why you picked X over Y"],
            ]),
            "s10": ([175, 235, 238], [
                ["Context", "Primary Focus", "Key Output"],
                ["System Design Interview", "5-step scoping in 5-7 minutes", "FR list, NFR list, QPS/storage estimate"],
                ["Startup MVP", "Strict In-Scope vs. Out-of-Scope", "Lean 1-page PRD + top 3 Gherkin flows"],
                ["Enterprise / Fintech", "Compliance, audit & DR rigor", "Signed SRS, PCI-DSS/GDPR matrix, SLA"],
                ["Platform Migration", "Zero downtime & legacy limits", "RFC, ADR log & rollback criteria"],
            ]),
            "s11": ([145, 260, 243], [
                ["NFR Category", "Primary Metrics & Dimensions", "Key Architect Question"],
                ["Performance", "Latency (p50/p95/p99), Throughput (1.14.9)", "Is read p99 < 50ms and write p99 < 100ms?"],
                ["Scalability", "RPS/QPS, concurrent users, 10x spikes", "Horizontal vs. vertical scaling at peak?"],
                ["Availability", "99.9% vs. 99.99%, MTTR/MTTD (2.7.5)", "Survives single-node or region failure?"],
                ["Reliability", "Fault tolerance, error <0.01%, idempotency", "Are retried writes safe from duplicates?"],
                ["Consistency", "Strong vs. Eventual (CAP & PACELC)", "Does every read see the latest write?"],
                ["Durability", "99.999999999% (eleven nines) persistence", "Zero data loss allowed after ACK?"],
                ["Security", "OAuth2, OIDC, RBAC, masking, audit logs", "Tamper-evident logs & encrypted data?"],
                ["Observability", "Metrics, logs, distributed tracing", "Can you trace 1 request across services?"],
            ]),
            "s17": ([205, 215, 228], [
                ["Beginner Mistake", "Why It Hurts", "Better Habit"],
                ["Mixing FR, NFR & Constraints", "APIs, infra & legal limits tangle together", "Apply the 3-bucket Taxonomy first"],
                ["Writing 'fast' or 'scalable'", "Impossible to test or alert on", "Use numbers (p99 < 100ms, 10k RPS)"],
                ["Skipping Out-of-Scope", "Endless scope creep delays launch", "Always list 3+ Out-of-Scope items"],
                ["Treating SLA = SLO", "Zero safety buffer before penalties", "Set internal SLO stricter than public SLA"],
                ["Leaving no ADR trail", "Future teams repeat rejected mistakes", "Write a 1-page ADR for major trade-offs"],
            ]),
            "s18": ([155, 245, 248], [
                ["Document", "Audience & Purpose", "When to Use"],
                ["BRD", "Business goals, ROI & stakeholders", "Justifying funding before product scoping"],
                ["PRD", "User value, FRs & success metrics", "Aligning PM, design & engineering on what"],
                ["SRS", "Formal exhaustive FR/NFR contract", "Regulated, fixed-bid or safety-critical builds"],
                ["RFC", "Technical proposal for peer review", "Major new service, API or migration"],
                ["ADR", "Immutable decision + trade-off log", "Choosing Postgres vs. DynamoDB, REST vs. gRPC"],
            ]),
            "s19": ([155, 245, 248], [
                ["Decision Point", "Heavy Upfront Spec (SRS)", "Lightweight Iterative (PRD/RFC/ADR)"],
                ["Best Fit", "Compliance, medical, banking, contracts", "Fast-moving SaaS, startups, internal platforms"],
                ["Change Cost", "High (formal change-request board)", "Low (update RFC + append new ADR in Git)"],
                ["Risk Control", "Strict legal & audit traceability", "Fast feedback via Gherkin + canary SLOs"],
                ["SLA Buffer", "Contractual uptime (e.g., 99.9%)", "Internal SLO tighter (e.g., 99.95%)"],
            ]),
            "s20": ([250, 398], [
                ["Interviewer Question", "Strong Answer Outline"],
                ["FR vs. NFR vs. Constraint?", "FR = what it does; NFR = how well (p99, SLA, CAP); Constraint = fixed limit (GDPR, budget)."],
                ["SLA vs. SLO vs. SLI?", "SLI is the metric; SLO is the internal target; SLA is the legal contract with penalties."],
                ["Why set SLO stricter than SLA?", "Gives an error-budget buffer to detect and fix issues before violating customer contracts."],
                ["Strong vs. Eventual consistency?", "Use strong (CP) for balances/inventory; eventual (AP) for feeds, likes & analytics."],
                ["How do you avoid scope creep?", "Lock In-Scope/Out-of-Scope early, quantify NFRs, and track changes via RFC/ADR + RTM."],
            ]),
            "s21": ([290, 358], [
                ["Self-Check Prompt", "Target Answer"],
                ["Name the 3 buckets in a Requirements Taxonomy.", "FR (behavior), NFR (quality attributes), and Constraints (hard limits)."],
                ["What is 99.99% availability in downtime/year?", "Roughly 52.6 minutes per year (four nines)."],
                ["Which archive metrics belong in capacity scoping?", "DAU/MAU, Read/Write QPS, ratio, IOPS, daily GB, 5-yr TB, BW in/out."],
                ["What does PACELC add beyond CAP?", "Even with no network partition (Else), trade Latency vs. Consistency."],
                ["Why link FR IDs to tests in an RTM?", "Ensures every requirement is verified and prevents silent doc drift."],
            ]),
        },
        "refs": [
            "[1] Restored Archive Note — Archived/0.FUNDAMENTALS/System Requirements/System_Requirements_Engineering.md (FR, NFR Matrix, HLD vs. LLD, Production Template & 5-Step Elicitation).",
            "[2] IEEE 29148 — Systems and Software Engineering: Life Cycle Processes — Requirements Engineering.",
            "[3] Google SRE Book — Chapter 4: Service Level Objectives (SLIs, SLOs, SLAs & Error Budgets).",
            "[4] Martin Kleppmann — Designing Data-Intensive Applications (Consistency, Durability, CAP & PACELC trade-offs).",
            "[5] Michael Nygard — Documenting Architecture Decisions (ADR format & lifecycle).",
            "[6] Cross-links inside this curriculum: 1.14.9 Tail Latency (p50/p95/p99), 2.1.5 Back-of-the-Envelope Capacity Math, 2.7.5 SLIs, SLOs, Error Budgets & MTTD / MTTR.",
        ],
    }


def publish_requirements(cfg: dict) -> None:
    doc_id = cfg["doc_id"]
    items = pub.make_note(cfg)
    # Replace hardcoded CI/CD subtitle with the exact System Requirements subtitle
    items[0]["text"] = f"{cfg['title']}\v{cfg['subtitle']}"
    yellow_phrases = cfg["yellow"]

    d0 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    tab_id = d0["tabs"][0]["tabProperties"]["tabId"]
    body0 = d0["tabs"][0]["documentTab"]["body"]["content"]
    end0 = body0[-1]["endIndex"] - 1

    # Step 1: Landscape + clear stub
    ops0 = [{"op": "raw", "raw_request": {"updateDocumentStyle": {"documentStyle": {"pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}}, "marginTop": {"magnitude": 72, "unit": "PT"}, "marginBottom": {"magnitude": 72, "unit": "PT"}, "marginLeft": {"magnitude": 72, "unit": "PT"}, "marginRight": {"magnitude": 72, "unit": "PT"}}, "fields": "pageSize,marginTop,marginBottom,marginLeft,marginRight"}}}]
    if end0 > 1:
        ops0.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end0, "tabId": tab_id}}}})
    pub.mutate(doc_id, tab_id, ops0, "req_init")

    # Step 2: Insert text + markers
    lines = []
    tbl_specs = {}
    img_specs = {}
    tc = ic = 0
    for it in items:
        k = it["kind"]
        if k == "tbl":
            tc += 1
            tag = f"[[TBL_{tc:02d}]]"
            tbl_specs[tag] = (it["widths"], it["rows"])
            lines.append((k, tag, None))
        elif k == "img":
            ic += 1
            tag = f"[[IMG_{ic:02d}]]"
            img_specs[tag] = (it["file"], it["w"], it["h"])
            lines.append(("img", tag, None))
            lines.append(("cap", it["cap"], None))
        else:
            lines.append((k, it["text"], None))

    full_txt = "".join(t + "\n" for _, t, _ in lines)
    pub.mutate(doc_id, tab_id, [{"op": "raw", "raw_request": {"insertText": {"location": {"index": 1, "tabId": tab_id}, "text": full_txt}}}], "req_txt")

    # Step 3: Live read & style paragraphs
    d1 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    b1 = d1["tabs"][0]["documentTab"]["body"]["content"]
    code_lines = set(cfg["code"].split("\n"))
    st_ops = []
    for el in b1:
        if "paragraph" not in el:
            continue
        s, e = el["startIndex"], el["endIndex"]
        txt = pub.para_text(el)
        if not txt or re.fullmatch(r"\[\[(IMG|TBL)_\d+\]\]", txt):
            continue
        if "\x0b" in txt and txt.startswith(cfg["title"]):
            t_len = pub.u16len(cfg["title"])
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_1", "alignment": "CENTER", "lineSpacing": 135, "shading": {"backgroundColor": {"color": {"rgbColor": pub.SLATE}}}, "borderTop": pub.TOP_PAD, "borderBottom": pub.BOT_TEAL, "spaceAbove": {"magnitude": 8, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "namedStyleType,alignment,lineSpacing,shading,borderTop,borderBottom,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + t_len, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 21, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": pub.WHITE}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,weightedFontFamily"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + t_len + 1, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": pub.YELLOW_TXT}}, "backgroundColor": {}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,backgroundColor,weightedFontFamily"}}},
            ])
        elif re.match(r"^([1-9]|1\d|2[0-2])\.\s+", txt) and len(txt) < 60:
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "shading": {"backgroundColor": {"color": {"rgbColor": pub.H2_BG}}}, "borderLeft": pub.H2_BORDER, "spaceAbove": {"magnitude": 18, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,shading,borderLeft,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 14, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": pub.NAVY}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,weightedFontFamily"}}},
            ])
        elif txt in code_lines:
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 112, "shading": {"backgroundColor": {"color": {"rgbColor": pub.CODE_BG}}}, "borderLeft": pub.CODE_BORDER, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 2, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 9.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Consolas"}, "bold": False}, "fields": "fontSize,weightedFontFamily,bold"}}},
            ])
        elif re.match(r"^Diagram \d+:", txt):
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": pub.CAP}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,foregroundColor,weightedFontFamily"}}},
            ])
        else:
            st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": False, "foregroundColor": {"color": {"rgbColor": pub.BODY}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
            if txt.startswith("Key idea:"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": pub.CALLOUT_BG}}}, "borderLeft": pub.CALLOUT_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif txt.startswith("Words you need:"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": pub.WORDS_BG}}}, "borderLeft": pub.WORDS_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif txt.startswith("How to read Diagram"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": pub.DIAG_BG}}}, "borderLeft": pub.DIAG_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif re.match(r"^Diagram \d+ Description:", txt):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": pub.DESC_BG}}}, "borderLeft": pub.DESC_BORDER, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            else:
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "lineSpacing,spaceBelow"}}})

            c = txt.find(":") + 1
            if 0 < c < 48 and txt.startswith(("In real life:", "Key idea:", "Words you need:", "How to read Diagram", "Diagram ", "What it is NOT:", "Step ")):
                st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + pub.u16len(txt[:c]), "tabId": tab_id}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": pub.INDIGO}}}, "fields": "bold,foregroundColor"}}})
            if not txt.startswith(("Key idea:", "Words you need:", "How to read Diagram", "Diagram ")):
                for phrase in yellow_phrases:
                    idx = txt.lower().find(phrase.lower())
                    if idx != -1:
                        st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + pub.u16len(txt[:idx]), "endIndex": s + pub.u16len(txt[:idx + len(phrase)]), "tabId": tab_id}, "textStyle": {"backgroundColor": {"color": {"rgbColor": pub.YELLOW_BG}}}, "fields": "backgroundColor"}}})
            for m in re.finditer(r"\([^()]{2,}\)", txt):
                st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + pub.u16len(txt[:m.start()]), "endIndex": s + pub.u16len(txt[:m.end()]), "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": pub.BLUE}}}, "fields": "foregroundColor"}}})
    pub.mutate(doc_id, tab_id, st_ops, "req_styles")

    # Step 4: Replace [[TBL_xx]] highest -> lowest
    d2 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    tbl_tasks = [(el["startIndex"], el["endIndex"], pub.para_text(el).strip()) for el in d2["tabs"][0]["documentTab"]["body"]["content"] if "paragraph" in el and pub.para_text(el).strip() in tbl_specs]
    tbl_tasks.sort(key=lambda x: x[0], reverse=True)
    for ts, te, tag in tbl_tasks:
        widths, rows = tbl_specs[tag]
        pub.mutate(doc_id, tab_id, [
            {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": ts, "endIndex": te - 1, "tabId": tab_id}}}},
            {"op": "raw", "raw_request": {"insertTable": {"rows": len(rows), "columns": len(widths), "location": {"index": ts, "tabId": tab_id}}}},
        ], f"req_tins_{tag.strip('[]')}")

    # Step 5: Live read -> fill & style tables
    d3 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    live_tbls = [el for el in d3["tabs"][0]["documentTab"]["body"]["content"] if "table" in el]
    ordered_tags = sorted(tbl_specs.keys())
    fill_ops = []
    for tbl, tag in reversed(list(zip(live_tbls, ordered_tags))):
        widths, rows = tbl_specs[tag]
        t_start = tbl["startIndex"]
        for ci, w_pt in enumerate(widths):
            fill_ops.append({"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "columnIndices": [ci], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}}, "fields": "width,widthType"}}})
        fill_ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "tableCellStyle": {"contentAlignment": "MIDDLE", "borderTop": pub.CELL_BORDER, "borderBottom": pub.CELL_BORDER, "borderLeft": pub.CELL_BORDER, "borderRight": pub.CELL_BORDER, "paddingTop": {"magnitude": 4, "unit": "PT"}, "paddingBottom": {"magnitude": 4, "unit": "PT"}, "paddingLeft": {"magnitude": 6, "unit": "PT"}, "paddingRight": {"magnitude": 6, "unit": "PT"}}, "fields": "contentAlignment,borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight"}}})
        for ri in range(len(rows)):
            bg = pub.HDR_RGB if ri == 0 else (pub.ZEBRA_RGB if ri % 2 == 0 else pub.WHITE)
            fill_ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableRange": {"tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "rowIndex": ri, "columnIndex": 0}, "rowSpan": 1, "columnSpan": len(widths)}, "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}}, "fields": "backgroundColor"}}})
        for ri in reversed(range(len(rows))):
            for ci in reversed(range(len(widths))):
                c_idx = tbl["table"]["tableRows"][ri]["tableCells"][ci]["content"][0]["startIndex"]
                txt = rows[ri][ci]
                fill_ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": tab_id}, "text": txt}}})
                fg = pub.WHITE if ri == 0 else (pub.INDIGO if ci == 0 else pub.BODY)
                fill_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + pub.u16len(txt), "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 9.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (ri == 0 or ci == 0), "foregroundColor": {"color": {"rgbColor": fg}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
                if ri > 0:
                    for m in re.finditer(r"\([^()]{2,}\)", txt):
                        fill_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx + pub.u16len(txt[:m.start()]), "endIndex": c_idx + pub.u16len(txt[:m.end()]), "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": pub.BLUE}}}, "fields": "foregroundColor"}}})
    pub.mutate(doc_id, tab_id, fill_ops, "req_tfill")

    # Step 6: Replace [[IMG_xx]] highest -> lowest with 500pt centered Alex Xu PNGs
    d4 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    img_tasks = [(el["startIndex"], el["endIndex"], pub.para_text(el).strip()) for el in d4["tabs"][0]["documentTab"]["body"]["content"] if "paragraph" in el and pub.para_text(el).strip() in img_specs]
    img_tasks.sort(key=lambda x: x[0], reverse=True)
    img_ops = []
    for is_, ie, tag in img_tasks:
        fname, w_pt, h_pt = img_specs[tag]
        img_ops.extend([
            {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": is_, "endIndex": ie - 1, "tabId": tab_id}}}},
            {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": is_, "tabId": tab_id}, "uri": f"{pub.RAW_BASE}/{fname}", "objectSize": {"width": {"magnitude": w_pt, "unit": "PT"}, "height": {"magnitude": h_pt, "unit": "PT"}}}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": is_, "endIndex": is_ + 2, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 3, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
        ])
    pub.mutate(doc_id, tab_id, img_ops, "req_imgs")

    # Step 7: Quality gate (Rule 94)
    ok = postpublish_verify(doc_id, tab_id)
    print(f"[DONE] {cfg['title']} ({doc_id}) -> postpublish_verify={ok}", flush=True)
    assert ok, f"Gate failed on {cfg['title']}!"


if __name__ == "__main__":
    publish_requirements(build_cfg())
