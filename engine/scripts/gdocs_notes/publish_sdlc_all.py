"""Publish all 7 SDLC study-note tabs (0.1 - 0.7) to Google Doc 1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8.

Enforces Rule 86 (Landscape 792x612, 648pt tables), Rule 87 (11pt body), Rule 83 (Blue brackets),
Rule 88 (#E0F2FE How to read Diagram), Rule 92 (Upfront physical nature & real-life appearance),
Rule 82 (Anatomy Before Action), Rule 58 (Yellow highlights), Rule 64 (Bold Indigo lead-ins),
Rule 7 (References), and Section 3.4 (Alex Xu diagrams).
"""

import json
import re
import subprocess
import time
from pathlib import Path

DOC_ID = "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
IMG_DIR = SCRATCH / "sdlc_diagrams"

# Colors
NAVY_RGB = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
H2_BG_RGB = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
H2_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 4.5, "unit": "PT"},
}
CALLOUT_BG_RGB = {"red": 1.0, "green": 0.96862745, "blue": 0.8509804}
CALLOUT_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.70980394, "green": 0.32941177, "blue": 0.039215688}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 4, "unit": "PT"},
}
DIAG_READ_BG_RGB = {"red": 0.8784314, "green": 0.9490196, "blue": 0.99607843}
DIAG_READ_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.00784314, "green": 0.5176471, "blue": 0.78039217}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 3.5, "unit": "PT"},
}
YELLOW_HEX = "#FFF59D"
BLUE_BRK_HEX = "#1D4ED8"
INDIGO_HEX = "#302E82"
CAPTION_HEX = "#596678"
HDR_HEX = "#475469"

LEAD_INS = [
    "In real life:", "Step 1:", "Step 2:", "Step 3:", "Step 4:", "Step 5:", "Step 6:", "Step 7:",
    "First,", "Second,", "Third,", "Fourth,", "Fifth,", "Next,", "Finally,",
    "Why this matters so much:", "Key idea:", "In other words,", "Using it:",
]


def run_gdocs(args_str: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(f"gdocs {args_str}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("rateLimitExceeded" in err or "Quota exceeded" in err or "429" in err) and attempt < retries - 1:
            wait_s = 20 * (attempt + 1)
            print(f"[rate-limit] Waiting {wait_s}s before retry ({attempt + 1}/{retries})...", flush=True)
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"gdocs failed: {err}")
    raise RuntimeError("gdocs failed after retries")


def dump_live(tab_id: str, path: Path):
    raw = run_gdocs(f"readonly dump-body {DOC_ID} --tab {tab_id} --json")
    path.write_text(raw, encoding="utf-8")
    return json.loads(raw)


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def make_raw_para_style(tab_id: str, start: int, end: int, shading_rgb=None, border_left=None, space_above=None, space_below=None):
    ps = {}
    fields = []
    if shading_rgb:
        ps["shading"] = {"backgroundColor": {"color": {"rgbColor": shading_rgb}}}
        fields.append("shading")
    if border_left:
        ps["borderLeft"] = border_left
        fields.append("borderLeft")
    if space_above is not None:
        ps["spaceAbove"] = {"magnitude": space_above, "unit": "PT"}
        fields.append("spaceAbove")
    if space_below is not None:
        ps["spaceBelow"] = {"magnitude": space_below, "unit": "PT"}
        fields.append("spaceBelow")
    return {
        "op": "raw",
        "raw_request": {
            "updateParagraphStyle": {
                "range": {"startIndex": start, "endIndex": end, "tabId": tab_id},
                "paragraphStyle": ps,
                "fields": ",".join(fields),
            }
        },
    }


def op_h1(t: str):
    return {"op": "heading", "text": t, "level": "1", "font_size": 22, "bold": True, "text_color": "#FFFFFF", "space_above": 30, "space_below": 14}


def op_h2(t: str):
    return {"op": "heading", "text": t, "level": "2", "text_color": "#475469", "space_above": 22, "space_below": 10}


def op_p(t: str):
    return {"op": "append", "text": t, "font_size": 11, "text_color": "#1E293B", "space_above": 8, "space_below": 0}


def op_code(lines: list[str]):
    return {"op": "append", "text": "\v".join(lines), "font_family": "Consolas", "font_size": 9, "text_color": "#1F2937", "paragraph_bg_color": "#F2F5F7", "space_above": 4, "space_below": 10}


def op_img(tag: str, cap: str):
    return [
        {"op": "append", "text": tag, "font_size": 11, "alignment": "CENTER", "space_above": 6, "space_below": 2},
        {"op": "append", "text": cap, "font_size": 10, "italic": True, "text_color": CAPTION_HEX, "alignment": "CENTER", "space_above": 0, "space_below": 10},
    ]


# ---------------------------------------------------------------------------
# 7 Complete Tab Definitions (Rule 92 upfront + Rule 82 + Tables + Diagrams)
# ---------------------------------------------------------------------------

TABS = [
    {
        "tab_id": "t.0",
        "slug": "sdlc_01",
        "h1": "0.1 SDLC Overview & Core Phases",
        "img_file": "sdlc_01_phases_loop.png",
        "yellow": ["software workflow, documents, scripts, and automated servers", "fixes cost 10x to 100x more in production than in design"],
        "ops": [
            op_h1("0.1 SDLC Overview & Core Phases"),
            op_h2("1. Concept Buildup: From Idea to Production Loop"),
            op_p(
                "In real life: The Software Development Lifecycle (SDLC) is not a physical machine or a single piece of hardware—it is an organized engineering workflow made of real documents (specs and RFCs stored in Google Docs or Git), source-code files (text files tracked inside a hidden .git folder on disk), automated runner VMs (cloud Linux virtual machines that compile and test code), and production server processes (backend programs running behind a load balancer) [1]."
            ),
            op_p(
                "Step 1: Start from a single developer writing code on a laptop. When one person builds a small script, they plan in their head, edit a file, and run it manually. That breaks the moment multiple engineers join or real users rely on uptime."
            ),
            op_p(
                "Step 2: Add Planning and Design documents before coding. Before writing backend code, teams write a requirements doc (listing what the system must do and how fast) and an architecture RFC (a shared design proposal reviewed by peers). That is, catching a flawed database schema in a document takes minutes, whereas migrating a live production table with 50 million rows takes days."
            ),
            op_p(
                "Step 3: Add Version Control and a CI Runner VM. Engineers save code snapshots in Git (a distributed version-control program storing compressed file history on disk) and push changes to a remote server like GitHub, which triggers a CI Runner VM (an isolated Linux container/VM) to run automated tests."
            ),
            op_p(
                "Step 4: Deploy through a Release Load Balancer and feed Telemetry back to Planning. Tested build artifacts ship to production servers behind a load balancer, while monitoring agents (background metric collectors) stream error rates and latency back to engineers so every outage improves the next cycle [2]."
            ),
            *op_img("[[IMG_01]]", "Diagram 1: SDLC End-to-End Lifecycle & Physical Artifacts Across Planning, Build, and Operations."),
            op_p(
                "How to read Diagram 1: Start in the left tier (Planning & Design) at box 1 (Plan & Specs) and follow arrow 1 to box 2 (Design & RFC). Follow arrow 2 (Implement) into the middle tier (Build & Test) at box 3 (Code & PR inside .git), then arrow 3 down to the green CI Runner VM (4). Follow green arrow 4 (Ship Artifact) to the right tier (Deploy & Operate) at the blue Release LB (5) and Prod Servers (6), and follow the dashed purple feedback arrow (7) along the bottom back to Design."
            ),
            op_h2("2. The 7 Core SDLC Phases (Anatomy & Artifacts)"),
            op_p(
                "Why this matters so much: Industry studies consistently show that fixes cost 10x to 100x more in production than in design [1]. Each SDLC phase produces a concrete artifact that reduces downstream risk:"
            ),
            op_p("[[TBL_01]]"),
            op_p(
                "Key idea: SDLC is a continuous closed loop, not a one-way finish line—every production incident and user metric feeds directly back into the next planning cycle."
            ),
            op_h2("3. References"),
            op_p("[1] Sommerville, I. — Software Engineering (SDLC Foundations & Cost-of-Change Curve)."),
            op_p("[2] Google SRE Book — Release Engineering & Production Feedback Loops."),
        ],
        "table_anchor": "Each SDLC phase produces a concrete artifact",
        "table": [
            ["Phase", "What Happens", "Physical Artifact in Real Life"],
            ["1. Planning", "Define business goals, scope, budget, and timeline.", "Product Requirements Doc (PRD) & ticket backlog."],
            ["2. Requirements & Analysis", "Capture functional features and non-functional SLAs (latency, QPS).", "Signed-off spec & capacity estimate sheet."],
            ["3. System Design", "Choose databases, APIs, caching, and failure boundaries.", "RFC / Architecture Decision Record (ADR) & diagrams."],
            ["4. Implementation", "Write application code, unit tests, and database migrations.", "Git commits & Pull Requests in source repository."],
            ["5. Testing & Verification", "Run unit, integration, contract, and load tests automatically.", "CI test reports & green build status checks."],
            ["6. Deployment & Release", "Ship immutable build artifacts to staging and production.", "Docker images in registry & LB traffic shift."],
            ["7. Operations & Maintenance", "Monitor metrics, handle on-call pages, and patch bugs.", "Dashboards, alerts, & blameless postmortems."],
        ],
    },
    {
        "tab_id": "t.sh5bxr6wdkns",
        "slug": "sdlc_02",
        "h1": "0.2 SDLC Models & Methodologies",
        "img_file": "sdlc_02_models_compare.png",
        "yellow": ["how often teams ship, test, and gather feedback", "small batch sizes reduce blast radius"],
        "ops": [
            op_h1("0.2 SDLC Models & Methodologies"),
            op_h2("1. Concept Buildup: Why Delivery Models Evolved"),
            op_p(
                "In real life: An SDLC model is not software—it is the team scheduling and release process governing how often humans plan, how Git branches are merged, and how frequently CI/CD server pipelines push new code to production machines [1]."
            ),
            op_p(
                "First, Waterfall (sequential phase gates) was built when software shipped on physical CDs or mainframes where patching after release was nearly impossible. Teams spent months finishing all requirements before writing a single line of code."
            ),
            op_p(
                "Second, Agile and Scrum (fixed 1–2 week sprints) emerged for web applications where requirements change weekly. Teams maintain a prioritized backlog (an ordered list of tickets) and ship working software at the end of every sprint."
            ),
            op_p(
                "Third, DevOps and Continuous Delivery (automated small-batch pipelines) push this further: instead of waiting two weeks for a big release, small Pull Requests pass automated CI tests and deploy via Canary load balancers multiple times a day because small batch sizes reduce blast radius [2]."
            ),
            *op_img("[[IMG_01]]", "Diagram 1: Waterfall Sequential Gates vs. Agile 2-Week Sprints vs. Continuous DevOps Pipelines."),
            op_p(
                "How to read Diagram 1: Compare the three horizontal tiers top to bottom. Tier 1 (Waterfall) moves strictly left-to-right across long phases with no loop back. Tier 2 (Agile / Scrum) cycles repeatedly through Backlog -> 2-Week Sprint -> Sprint Demo with a dashed purple Feedback loop. Tier 3 (DevOps / Continuous Delivery) automates every small PR through a CI Runner VM and Canary Load Balancer straight to the Prod Fleet."
            ),
            op_h2("2. Comparing SDLC Methodologies"),
            op_p("Why this matters so much: Choosing a model determines how often teams ship, test, and gather feedback [1]."),
            op_p("[[TBL_01]]"),
            op_p("Key idea: Match the model to change frequency and regulatory risk—regulated medical/aerospace firmware still uses V-Model traceability, while SaaS backends thrive on Trunk-Based DevOps."),
            op_h2("3. References"),
            op_p("[1] Beck, K. et al. — Manifesto for Agile Software Development."),
            op_p("[2] Forsgren, N., Humble, J., & Kim, G. — Accelerate (DORA Metrics & Small Batch Delivery)."),
        ],
        "table_anchor": "Choosing a model determines how often teams ship",
        "table": [
            ["Model", "Cadence & Structure", "Best Used For", "Primary Trade-Off"],
            ["Waterfall", "Linear sequential gates (Months)", "Fixed-scope hardware, avionics, regulated contracts", "Late discovery of design flaws; rigid to change."],
            ["V-Model", "Each dev phase paired with a test phase", "Safety-critical medical or automotive systems", "Heavy upfront documentation overhead."],
            ["Agile / Scrum", "Fixed 1–2 week sprints with ceremonies", "Product teams iterating on evolving user features", "Meeting overhead if sprints become rigid."],
            ["Kanban", "Continuous pull-based board with WIP limits", "Support, SRE ops, and unpredictable ticket flow", "Less predictable long-term release dates."],
            ["DevOps / CD", "Automated CI/CD pipelines (Daily/Hourly)", "Cloud-native backend microservices & SaaS", "Requires strong automated tests & observability."],
        ],
    },
    {
        "tab_id": "t.9ituyzama48",
        "slug": "sdlc_03",
        "h1": "0.3 Requirements Engineering, RFCs & Architecture Design Docs",
        "img_file": "sdlc_03_rfc_adr_flow.png",
        "yellow": ["Functional Requirements define what it does; Non-Functional Requirements define how well it scales", "immutable record of why a choice was made"],
        "ops": [
            op_h1("0.3 Requirements Engineering, RFCs & Architecture Design Docs"),
            op_h2("1. Concept Buildup: Designing Before Coding"),
            op_p(
                "In real life: Requirements specs, RFCs (Request for Comments), and ADRs (Architecture Decision Records) are plain text or Markdown/Google Doc files—not executable code—stored in a shared docs drive or inside a /docs/adr/ folder in Git so engineers align before spending weeks writing software [1]."
            ),
            op_p(
                "Step 1: Separate Functional vs. Non-Functional Requirements. Functional Requirements define what it does (e.g., \"Users can reset passwords\"); Non-Functional Requirements define how well it scales (e.g., \"99.95% availability, p99 latency under 150ms at 5,000 QPS\")."
            ),
            op_p(
                "Step 2: Write an RFC Draft comparing alternatives and failure modes. Before touching backend servers, the author documents the proposed API contract, data model, rejected alternatives, and rollback plan so staff engineers can spot bottlenecks early."
            ),
            op_p(
                "Step 3: Lock the final choice in an immutable ADR inside Git. An ADR is a short 1-page Markdown file recording Context, Decision, and Consequences—an immutable record of why a choice was made so future engineers never repeat old mistakes [2]."
            ),
            *op_img("[[IMG_01]]", "Diagram 1: Design Governance Flow — From Product Spec and RFC Peer Review to Immutable ADR in Git."),
            op_p(
                "How to read Diagram 1: Follow the flow left to right inside the Design Governance box: 1. Product Spec (FR + NFR SLA) leads via arrow 1 (Propose) to 2. RFC Draft, then arrow 2 (Debate) to 3. Peer Review. Once approved, green arrow 3 (Lock Decision) saves an immutable ADR file in /docs/adr/*.md while blue arrow 4 (Implement) kicks off the Build Phase."
            ),
            op_h2("2. Requirements, RFCs & ADRs Compared"),
            op_p("In other words, each document serves a distinct stage of technical alignment:"),
            op_p("[[TBL_01]]"),
            op_p("Key idea: Never start a large backend change without writing down the NFR numbers (QPS, storage growth, p99 target) and failure modes in a lightweight RFC first."),
            op_h2("3. References"),
            op_p("[1] Google Engineering Practices — Design Docs at Google."),
            op_p("[2] Nygard, M. — Documenting Architecture Decisions (ADR Format)."),
        ],
        "table_anchor": "each document serves a distinct stage",
        "table": [
            ["Document", "Owner", "Core Contents", "Lifecycle"],
            ["PRD / Spec", "Product + Tech Lead", "User stories, Functional Requirements, NFR targets (SLA/QPS)", "Living until feature launch."],
            ["Design Doc / RFC", "Backend / System Engineer", "Architecture diagram, API schema, DB model, alternatives, risks", "Reviewed & debated before coding."],
            ["ADR", "Engineering Team", "1-page Context -> Decision -> Consequences stored in Git", "Immutable once accepted (superseded, never deleted)."],
        ],
    },
    {
        "tab_id": "t.ut5z67o80umo",
        "slug": "sdlc_04",
        "h1": "0.4 Version Control, Branching & Code Review",
        "img_file": "sdlc_04_git_branching_pr.png",
        "yellow": ["short-lived branches merged daily into main", "small Pull Requests catch bugs faster"],
        "ops": [
            op_h1("0.4 Version Control, Branching & Code Review"),
            op_h2("1. Concept Buildup: How Teams Share Code Safely"),
            op_p(
                "In real life: Git is a local CLI program and a hidden .git directory on your SSD containing compressed file snapshots (blobs, trees, and commits)—while GitHub or GitLab is a remote web server hosting a shared copy of that repository and managing Pull Requests [1]."
            ),
            op_p(
                "Step 1: Choose a branching strategy. In GitFlow, teams maintain long-lived develop, release, and hotfix branches—which causes painful merge conflicts when branches drift for weeks. In Trunk-Based Development, engineers work on short-lived branches merged daily into main behind Feature Flags (if/else runtime switches that hide unfinished features from users) [2]."
            ),
            op_p(
                "Step 2: Gate every merge with a Pull Request (PR) and automated CI checks. When you push a branch, GitHub sends a webhook to a CI Runner VM to run linters and unit tests, while peer reviewers inspect correctness, edge cases, and readability—because small Pull Requests catch bugs faster."
            ),
            *op_img("[[IMG_01]]", "Diagram 1: Trunk-Based Development Sequence — Local Git Push, CI Gate, Peer Review, and Merge."),
            op_p(
                "How to read Diagram 1: Read top to bottom across the four vertical lifelines (Dev .git Local, GitHub Remote, CI Runner VM, Peer Reviewer). Step 1 pushes a branch snapshot to GitHub; steps 2–3 trigger the CI Runner VM to verify unit tests and lint; steps 4–5 collect peer approval; step 6 squashes and merges cleanly into main with a Feature Flag off."
            ),
            op_h2("2. Branching Strategies Compared"),
            op_p("That is, your branching model directly controls your merge-conflict rate and deployment speed:"),
            op_p("[[TBL_01]]"),
            op_p("Key idea: Keep Pull Requests under ~300 lines and merge to main daily using Feature Flags instead of long-lived feature branches."),
            op_h2("3. References"),
            op_p("[1] Chacon, S. & Straub, B. — Pro Git (Git Internals & Branching)."),
            op_p("[2] Hammant, P. — Trunk-Based Development & Feature Toggles."),
        ],
        "table_anchor": "your branching model directly controls",
        "table": [
            ["Strategy", "How Branches Work", "Best Used For", "Key Risk"],
            ["Trunk-Based Dev", "Short-lived branches (< 1–2 days) merged to main + Feature Flags", "High-velocity SaaS & CI/CD backend teams", "Requires strong automated CI tests on every PR."],
            ["GitHub Flow", "Feature branches off main -> PR -> Deploy", "Web apps with continuous deployment", "Needs fast rollback or hotfix discipline."],
            ["GitFlow", "Separate main, develop, release, and hotfix branches", "Versioned desktop/SDK software with scheduled releases", "Severe merge conflicts and slow integration."],
        ],
    },
    {
        "tab_id": "t.56kjz7h56nzd",
        "slug": "sdlc_05",
        "h1": "0.5 Build, CI/CD & Release Management",
        "img_file": "sdlc_05_cicd_canary_bluegreen.png",
        "yellow": ["build the immutable artifact once and promote it through every environment", "Canary rollout limits blast radius to a tiny percentage of live traffic"],
        "ops": [
            op_h1("0.5 Build, CI/CD & Release Management"),
            op_h2("1. Concept Buildup: From Commit to Safe Production Rollout"),
            op_p(
                "In real life: A CI/CD pipeline is not magic—it is a YAML instruction file (such as .github/workflows/deploy.yml) executed by ephemeral Linux runner VMs that compile code, package a Docker container image (a frozen filesystem bundle), store it in an Artifact Registry (a binary file server), and instruct a Load Balancer to shift live HTTP traffic to new server processes [1]."
            ),
            op_p(
                "Step 1: Build once, deploy everywhere. Never recompile source code separately for staging and production; instead, build the immutable artifact once and promote it through every environment so staging and production run bit-for-bit identical binaries [2]."
            ),
            op_p(
                "Step 2: Choose a safe deployment strategy instead of restarting all servers at once. A Canary rollout limits blast radius to a tiny percentage of live traffic (e.g., 5%) while watching error rates and p99 latency before promoting to 100%."
            ),
            *op_img("[[IMG_01]]", "Diagram 1: CI/CD Pipeline — Build-Once Artifact Registry & 95%/5% Canary Traffic Shifting."),
            op_p(
                "How to read Diagram 1: Start in the left tier (CI / Artifact Pipeline): Git Push triggers the CI Runner VM (arrow 1) to test and build a Docker image, pushing v2.1 into the Artifact Registry (arrow 2). Follow green arrow 3 (Deploy v2.1) into the right tier, where the Edge LB splits live traffic: 95% to v1.0 Fleet (arrow 4) and 5% to the v2.1 Canary server (arrow 5)."
            ),
            op_h2("2. Deployment Strategies Compared"),
            op_p("Why this matters so much: Zero-downtime releases separate deployment (copying binaries) from release (exposing traffic):"),
            op_p("[[TBL_01]]"),
            op_p("Key idea: Always automate instant rollback (shifting the load balancer back to v1.0 in seconds) before automating forward deployment."),
            op_h2("3. References"),
            op_p("[1] Humble, J. & Farley, D. — Continuous Delivery (Build-Once & Deployment Pipelines)."),
            op_p("[2] Wiggins, A. — The Twelve-Factor App (Build, Release, Run)."),
        ],
        "table_anchor": "Zero-downtime releases separate deployment",
        "table": [
            ["Strategy", "How Traffic Shifts", "Rollback Speed", "Trade-Off"],
            ["Rolling Update", "Replaces instances in batches (e.g., 20% at a time)", "Moderate (roll back batch by batch)", "Mixed v1/v2 versions run briefly together."],
            ["Blue-Green", "Two full fleets (Blue=v1, Green=v2); LB flips 100% at once", "Instant (flip LB back to Blue)", "Requires 2x compute capacity during deploy."],
            ["Canary", "LB sends 1%–5% traffic to v2, then ramps up if healthy", "Instant (set Canary weight to 0%)", "Needs automated metrics & sticky/stateless routing."],
            ["Feature Flags", "Deploy dark code; enable via config without redeploying", "Instant (toggle flag off in ms)", "Adds flag cleanup debt in codebase."],
        ],
    },
    {
        "tab_id": "t.8lcoe6prtxsp",
        "slug": "sdlc_06",
        "h1": "0.6 Environments, 12-Factor Config, On-Call & Blameless Postmortems",
        "img_file": "sdlc_06_env_incident_postmortem.png",
        "yellow": ["strictly separate configuration from code using environment variables", "blameless postmortems fix systems rather than punishing individuals"],
        "ops": [
            op_h1("0.6 Environments, 12-Factor Config, On-Call & Blameless Postmortems"),
            op_h2("1. Concept Buildup: Isolating Environments & Learning from Outages"),
            op_p(
                "In real life: Dev, Staging, and Production are physically or logically separated sets of servers, virtual networks, and databases—meaning Staging has its own database server and secret keys so a test script can never accidentally wipe real customer rows [1]."
            ),
            op_p(
                "Step 1: Keep code identical and inject configuration per environment. Following the 12-Factor App principle, strictly separate configuration from code using environment variables (key-value pairs injected by the OS or secret manager at process startup, never hardcoded in Git) [1]."
            ),
            op_p(
                "Step 2: Run an On-Call & Blameless Postmortem loop. When production breaches an SLO, an automated alert wakes the on-call engineer with a Runbook (a step-by-step recovery checklist). After mitigation, the team writes a postmortem—because blameless postmortems fix systems rather than punishing individuals [2]."
            ),
            *op_img("[[IMG_01]]", "Diagram 1: Isolated Environments, 12-Factor Config Injection & Blameless Postmortem Feedback Loop."),
            op_p(
                "How to read Diagram 1: On the left, code promotes from Dev Env -> Staging Env -> Prod Fleet while Env Secrets inject per-environment variables upward. When Prod breaches an SLO (red arrow 1), it triggers Alert & On-Call (step 1) and then a Blameless Postmortem (arrow 2), whose green dashed action items (arrow 3) loop back into Dev to prevent repeat outages."
            ),
            op_h2("2. Environment Tiers & Config Rules"),
            op_p("In other words, each environment exists to catch a different class of failure safely:"),
            op_p("[[TBL_01]]"),
            op_p("Key idea: Mitigate user impact first (rollback or fail over), investigate root cause second, and turn every postmortem into concrete automated guardrails."),
            op_h2("3. References"),
            op_p("[1] Wiggins, A. — The Twelve-Factor App (Config & Dev/Prod Parity)."),
            op_p("[2] Beyer, B. et al. — Site Reliability Engineering (Postmortem Culture & Incident Response)."),
        ],
        "table_anchor": "each environment exists to catch a different class",
        "table": [
            ["Environment", "Purpose", "Data & Secrets", "Who Accesses It"],
            ["Local / Dev", "Fast coding & unit testing on developer laptop", "Mock/seed data; local dummy keys", "Individual engineer."],
            ["Staging / Pre-Prod", "Final integration, migration & load check before prod", "Isolated prod-like schema; non-prod secrets", "QA, CI/CD & engineers."],
            ["Production", "Serves live customer requests under strict SLA", "Real customer data; KMS/Vault-managed secrets", "End users (restricted SSH/IAM)."],
        ],
    },
    {
        "tab_id": "t.k1ijchsth2c4",
        "slug": "sdlc_07",
        "h1": "0.7 SDLC Security (DevSecOps), Threat Modeling & Governance",
        "img_file": "sdlc_07_devsecops_shift_left.png",
        "yellow": ["Shift-Left Security embeds automated checks in design, IDE, and CI before code reaches production", "never wait until a pre-launch pentest to discover architectural flaws"],
        "ops": [
            op_h1("0.7 SDLC Security (DevSecOps), Threat Modeling & Governance"),
            op_h2("1. Concept Buildup: Embedding Security Into Every SDLC Step"),
            op_p(
                "In real life: DevSecOps is not a separate security department—it is a set of automated scanning tools (CLI binaries and CI runner plugins), pre-commit Git hooks (scripts that run before a commit is saved), and threat-model checklists integrated directly into the developer workflow [1]."
            ),
            op_p(
                "Step 1: Threat Model during the Design phase (STRIDE). Before writing code, engineers ask six questions about every API and database: Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, and Elevation of Privilege—because you should never wait until a pre-launch pentest to discover architectural flaws."
            ),
            op_p(
                "Step 2: Automate Secret Scanning, SAST, and SCA in Git and CI. Shift-Left Security embeds automated checks in design, IDE, and CI before code reaches production [2]. Pre-commit hooks block accidental API keys, SAST scans source code for SQL injection, and SCA checks third-party packages for known CVEs."
            ),
            op_p(
                "Step 3: Verify running apps with DAST and runtime guardrails. In staging, Dynamic Application Security Testing (DAST) probes live HTTP endpoints, while production enforces least-privilege IAM, WAF rules, and immutable audit logs."
            ),
            *op_img("[[IMG_01]]", "Diagram 1: Shift-Left DevSecOps — Security Gates Embedded Across Design, IDE/Git, CI, and Production."),
            op_p(
                "How to read Diagram 1: Follow the four security gates left to right across the SDLC: 1. Design Threat Model (STRIDE), 2. IDE / Git Secret Scan (blocking leaked keys before commit), 3. CI Runner SAST + SCA (failing builds on critical CVEs), and 4. Staging / Prod DAST + WAF."
            ),
            op_h2("2. DevSecOps Security Gates Matrix"),
            op_p("That is, each automated gate catches a specific vulnerability class at the cheapest possible moment:"),
            op_p("[[TBL_01]]"),
            op_p("Key idea: Security gates must be fast and automated inside CI—if a security check takes 3 days manually, teams will route around it; if it runs in 30 seconds in a PR, teams fix it immediately."),
            op_h2("3. References"),
            op_p("[1] OWASP — Software Assurance Maturity Model (SAMM) & DevSecOps Guideline."),
            op_p("[2] NIST SP 800-218 — Secure Software Development Framework (SSDF)."),
        ],
        "table_anchor": "each automated gate catches a specific vulnerability class",
        "table": [
            ["Security Gate", "SDLC Phase", "What It Scans / Checks", "Example Tooling"],
            ["Threat Modeling (STRIDE)", "Design / RFC", "Architectural flaws, auth bypass, trust boundaries", "STRIDE checklist & architecture review."],
            ["Secret Scanning", "IDE / Pre-Commit", "Hardcoded API keys, JWT secrets, DB passwords", "Gitleaks, TruffleHog, GitHub Secret Scanning."],
            ["SAST", "CI Pull Request", "Static source code patterns (SQLi, XSS, SSRF)", "Semgrep, SonarQube, CodeQL."],
            ["SCA & Container Scan", "CI Build", "Vulnerable npm/pip/Go libraries & OS CVEs", "Dependabot, Snyk, Trivy."],
            ["DAST & Audit Logs", "Staging / Prod", "Live HTTP endpoint probing & compliance trails", "OWASP ZAP, Cloud WAF, immutable audit logs."],
        ],
    },
]


def set_landscape(tab_id: str):
    ops = [
        {
            "op": "raw",
            "raw_request": {
                "updateDocumentStyle": {
                    "documentStyle": {
                        "pageSize": {
                            "width": {"magnitude": 792, "unit": "PT"},
                            "height": {"magnitude": 612, "unit": "PT"},
                        },
                        "marginTop": {"magnitude": 72, "unit": "PT"},
                        "marginBottom": {"magnitude": 72, "unit": "PT"},
                        "marginLeft": {"magnitude": 72, "unit": "PT"},
                        "marginRight": {"magnitude": 72, "unit": "PT"},
                    },
                    "fields": "pageSize,marginTop,marginBottom,marginLeft,marginRight",
                    "tabId": tab_id,
                }
            },
        }
    ]
    p = SCRATCH / f"sdlc_land_{tab_id}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{p}" --tab {tab_id}')


def publish_tab(spec: dict):
    tab_id = spec["tab_id"]
    slug = spec["slug"]
    h1_title = spec["h1"]
    print(f"\n=== Publishing {h1_title} ({tab_id}) ===", flush=True)

    # Check if already complete (has inlineObjectElement image and H1)
    d0 = dump_live(tab_id, SCRATCH / f"{slug}_live0.json")
    body0 = d0.get("body", d0).get("content", [])
    has_h1 = any("paragraph" in el and para_text(el).strip() == h1_title for el in body0)
    has_img = any("paragraph" in el and any("inlineObjectElement" in e for e in el["paragraph"].get("elements", [])) for el in body0)
    has_tbl = any("table" in el for el in body0)
    if has_h1 and has_img and has_tbl:
        print(f"[{slug}] Already complete; skipping.", flush=True)
        return

    # If text/table/styles already done (only image missing, e.g. 0.3 after rate limit), just embed image
    if has_h1 and has_tbl and not has_img:
        img_el = next((el for el in body0 if "paragraph" in el and para_text(el).strip() == "[[IMG_01]]"), None)
        if img_el is not None:
            is_, ie = img_el["startIndex"], img_el["endIndex"]
            run_gdocs(f"mutate delete {DOC_ID} {is_} {ie - 1} --confirm --tab {tab_id}")
        else:
            cap_el = next(el for el in body0 if "paragraph" in el and para_text(el).startswith("Diagram 1:"))
            is_ = cap_el["startIndex"]
        png_path = IMG_DIR / spec["img_file"]
        run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png_path}" --index {is_} --tab {tab_id}')
        print(f"[{slug}] Resumed & embedded diagram {spec['img_file']}", flush=True)
        time.sleep(5.0)
        return

    # 1. Set Landscape (Rule 86)
    set_landscape(tab_id)

    # 2. Clear existing stub text if any (e.g., "1. SDLC" in t.0)
    end_idx0 = body0[-1]["endIndex"] - 1
    if end_idx0 > 1:
        run_gdocs(f"mutate delete {DOC_ID} 1 {end_idx0} --confirm --tab {tab_id}")
        time.sleep(1.0)

    # 3. Pass 1: Batch append text/headings/markers
    p1 = SCRATCH / f"{slug}_pass1.json"
    p1.write_text(json.dumps(spec["ops"], indent=2), encoding="utf-8")
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p1}" --tab {tab_id}'), flush=True)
    time.sleep(1.5)

    # 4. Pass 2a: Replace [[TBL_01]] with inline raw insertTable
    d1 = dump_live(tab_id, SCRATCH / f"{slug}_live1.json")
    body1 = d1.get("body", d1).get("content", [])
    tbl_marker = next(el for el in body1 if "paragraph" in el and para_text(el).strip() == "[[TBL_01]]")
    ts, te = tbl_marker["startIndex"], tbl_marker["endIndex"]
    run_gdocs(f"mutate delete {DOC_ID} {ts} {te - 1} --confirm --tab {tab_id}")
    rows_data = spec["table"]
    raw_tbl = [{
        "op": "raw",
        "raw_request": {
            "insertTable": {
                "rows": len(rows_data),
                "columns": len(rows_data[0]),
                "location": {"index": ts, "tabId": tab_id},
            }
        },
    }]
    pt = SCRATCH / f"{slug}_tbl_ins.json"
    pt.write_text(json.dumps(raw_tbl, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{pt}" --tab {tab_id}')
    time.sleep(1.5)

    # 5. Pass 2b: Populate table cells highest -> lowest
    d2 = dump_live(tab_id, SCRATCH / f"{slug}_live2.json")
    body2 = d2.get("body", d2).get("content", [])
    tbl_el = [el for el in body2 if "table" in el][0]
    cell_inserts = []
    for r_idx, row in enumerate(tbl_el["table"]["tableRows"]):
        for c_idx, cell in enumerate(row["tableCells"]):
            cell_inserts.append((cell["content"][0]["startIndex"], rows_data[r_idx][c_idx]))
    cell_inserts.sort(key=lambda x: x[0], reverse=True)
    ins_ops = [{"op": "raw", "raw_request": {"insertText": {"location": {"index": idx, "tabId": tab_id}, "text": txt}}} for idx, txt in cell_inserts]
    pi = SCRATCH / f"{slug}_cells.json"
    pi.write_text(json.dumps(ins_ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{pi}" --tab {tab_id}')
    time.sleep(1.5)

    # 6. Pass 2c: Style headings, Key idea, How to read Diagram, blue brackets, yellow highlights, lead-ins, and 648pt table
    d3 = dump_live(tab_id, SCRATCH / f"{slug}_live3.json")
    body3 = d3.get("body", d3).get("content", [])
    style_ops = []

    for el in body3:
        if "paragraph" not in el:
            continue
        s, e = el["startIndex"], el["endIndex"]
        st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        txt = para_text(el)
        if not txt:
            continue

        if st == "HEADING_1":
            style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=NAVY_RGB, space_above=30, space_below=14))
        elif st == "HEADING_2":
            style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=H2_BG_RGB, border_left=H2_BORDER, space_above=22, space_below=10))
        elif txt.startswith("Key idea:"):
            style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=CALLOUT_BG_RGB, border_left=CALLOUT_BORDER, space_above=4, space_below=10))
        elif txt.startswith("How to read Diagram"):
            style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=DIAG_READ_BG_RGB, border_left=DIAG_READ_BORDER, space_above=4, space_below=10))
            m_dr = re.match(r"^How to read Diagram \d+:", txt)
            if m_dr:
                style_ops.append({"op": "style", "start": s, "end": s + u16len(m_dr.group(0)), "bold": True, "text_color": INDIGO_HEX})

        if st == "NORMAL_TEXT" and not txt.startswith("Diagram ") and not txt.startswith("[["):
            for m in re.finditer(r"\([^()]{2,}\)", txt):
                style_ops.append({"op": "style", "start": s + u16len(txt[:m.start()]), "end": s + u16len(txt[:m.end()]), "text_color": BLUE_BRK_HEX})
            if not txt.startswith("Key idea:") and not txt.startswith("How to read Diagram"):
                for phrase in spec["yellow"]:
                    idx = txt.find(phrase)
                    if idx != -1:
                        style_ops.append({"op": "style", "start": s + u16len(txt[:idx]), "end": s + u16len(txt[:idx + len(phrase)]), "bg_color": YELLOW_HEX})
            for lbl in LEAD_INS:
                if txt.startswith(lbl):
                    style_ops.append({"op": "style", "start": s, "end": s + u16len(lbl), "bold": True, "text_color": INDIGO_HEX})

    tbl3 = [el for el in body3 if "table" in el][0]
    t3_start = tbl3["startIndex"]
    ncols = len(tbl3["table"]["tableRows"][0]["tableCells"])
    col_w = round(648.0 / ncols, 1)
    for c_i in range(ncols):
        w_pt = col_w if c_i < ncols - 1 else round(648.0 - col_w * (ncols - 1), 1)
        style_ops.append({
            "op": "raw",
            "raw_request": {
                "updateTableColumnProperties": {
                    "tableStartLocation": {"index": t3_start, "tabId": tab_id},
                    "columnIndices": [c_i],
                    "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}},
                    "fields": "width,widthType",
                }
            },
        })
    style_ops.append({
        "op": "raw",
        "raw_request": {
            "updateTableCellStyle": {
                "tableStartLocation": {"index": t3_start, "tabId": tab_id},
                "tableCellStyle": {"contentAlignment": "MIDDLE"},
                "fields": "contentAlignment",
            }
        },
    })
    for r_idx, row in enumerate(tbl3["table"]["tableRows"]):
        bg_hex = HDR_HEX if r_idx == 0 else ("#F2F5FA" if r_idx % 2 == 0 else "#FFFFFF")
        style_ops.append({"op": "style-table", "table": 1, "row": r_idx, "row_span": 1, "col": 0, "col_span": ncols, "bg_color": bg_hex})
        for c_idx, cell in enumerate(row["tableCells"]):
            cp = cell["content"][0]
            cs = cp["startIndex"]
            ct = para_text(cp)
            if ct:
                if r_idx == 0:
                    style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ct), "bold": True, "font_size": 10, "text_color": "#FFFFFF"})
                elif c_idx == 0:
                    style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ct), "bold": True, "font_size": 10, "text_color": INDIGO_HEX})
                else:
                    style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ct), "font_size": 10, "text_color": "#1E293B"})

    ps = SCRATCH / f"{slug}_styles.json"
    ps.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{ps}" --tab {tab_id}')
    time.sleep(1.5)

    # 7. Embed Alex Xu diagram
    d4 = dump_live(tab_id, SCRATCH / f"{slug}_live4.json")
    body4 = d4.get("body", d4).get("content", [])
    img_el = next(el for el in body4 if "paragraph" in el and para_text(el).strip() == "[[IMG_01]]")
    is_, ie = img_el["startIndex"], img_el["endIndex"]
    run_gdocs(f"mutate delete {DOC_ID} {is_} {ie - 1} --confirm --tab {tab_id}")
    png_path = IMG_DIR / spec["img_file"]
    run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png_path}" --index {is_} --tab {tab_id}')
    print(f"[{slug}] Completed {h1_title} with diagram {spec['img_file']}", flush=True)
    time.sleep(5.0)


def main():
    for spec in TABS:
        publish_tab(spec)
    print("\nALL 7 SDLC TABS PUBLISHED CLEANLY!", flush=True)


if __name__ == "__main__":
    main()
