"""Render 11 Alex Xu style diagrams per SDLC tab (0.1 - 0.7) for full 22-step compliance (Rules 60, 92, 93)."""

import asyncio
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    bucket_icon,
    db_icon,
    elbow_arrow,
    load_balancer_icon,
    mq_icon,
    render_alex_xu_specs,
    sequence_diagram,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    wrap_svg,
)

# Reuse the 7 tab-specific Concept Buildup diagrams from build_sdlc_diagrams.py
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_sdlc_diagrams as base_diags

OUT_DIR = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\sdlc_full_diagrams")


def fig_physical_reality(tab_label: str, left_box: str, mid_box: str, right_box: str):
    """IMG_01 (Rule 92 item 3): Software/files running inside real physical machines & disks."""
    w, h = 1024, 480
    parts = [
        tier_box(45, 85, 290, 330, "Developer Laptop (SSD + OS)"),
        tier_box(365, 85, 290, 330, "CI Cloud VM (Linux + RAM/CPU)"),
        tier_box(685, 85, 290, 330, "Prod Server Rack (NIC + RAM)"),
        service_box(190, 225, left_box, w=210, h=76),
        server_icon(510, 225, mid_box, "Ephemeral Container"),
        server_cluster_icon(830, 225, right_box),
        arrow(298, 225, 450, 225, "Git Push (TCP)", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(570, 225, 765, 225, "Deploy Binary", COLORS["arrow_green"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title=f"Physical Reality ({tab_label}): Software Artifacts Inside Real Hardware"), w, h


def fig_concept_forces(title: str, left_lbl: str, mid_lbl: str, right_lbl: str):
    """IMG_03 (Step 2): Core conceptual mechanics & cost-of-change force."""
    w, h = 1024, 470
    parts = [
        tier_box(45, 85, 935, 320, "Core Mechanics & Risk Reduction"),
        service_box(180, 235, left_lbl, w=200, h=74),
        service_box(512, 235, mid_lbl, w=210, h=74),
        service_box(845, 235, right_lbl, w=200, h=74),
        arrow(285, 235, 404, 235, "Verifies", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(620, 235, 742, 235, "Prevents Outage", COLORS["arrow_green"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def fig_real_world_ex(title: str, a: str, b: str, c: str, d: str):
    """IMG_04 (Step 3): Real-world application walkthrough."""
    w, h = 1024, 480
    parts = [
        tier_box(45, 85, 935, 325, "Real-World Production Walkthrough"),
        service_box(155, 235, a, w=170, h=72),
        service_box(390, 235, b, w=170, h=72),
        server_icon(630, 235, c, "Verified"),
        load_balancer_icon(855, 235, d),
        arrow(242, 235, 302, 235, "1", COLORS["arrow_blue"], label_dy=-12),
        arrow(478, 235, 572, 235, "2", COLORS["arrow_purple"], label_dy=-12),
        arrow(688, 235, 808, 235, "3", COLORS["arrow_green"], label_dy=-12),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def fig_before_after(title: str, bad_top: str, bad_bot: str, good_top: str, good_bot: str):
    """IMG_05 (Step 8): Problem it solves (Without vs. With)."""
    w, h = 1024, 510
    parts = [
        tier_box(45, 80, 445, 370, "WITHOUT (Fails in Production)"),
        tier_box(535, 80, 445, 370, "WITH (Caught Early & Safe)"),
        service_box(268, 175, bad_top, w=260, h=66),
        service_box(268, 345, bad_bot, w=260, h=66, stroke=COLORS["arrow_red"]),
        arrow(268, 212, 268, 308, "No Gate", COLORS["arrow_red"], error_x=True, label_dx=42),
        service_box(758, 175, good_top, w=260, h=66),
        service_box(758, 345, good_bot, w=260, h=66, stroke=COLORS["arrow_green"]),
        arrow(758, 212, 758, 308, "Automated Gate", COLORS["arrow_green"], label_dx=58),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def fig_analogy(title: str, step1: str, step2: str, step3: str):
    """IMG_06 (Step 9): Real-life non-software analogy."""
    w, h = 1024, 470
    parts = [
        tier_box(45, 85, 935, 315, "Real-Life Analogy (Outside Software)"),
        service_box(185, 235, step1, w=205, h=74),
        service_box(512, 235, step2, w=205, h=74),
        service_box(840, 235, step3, w=205, h=74),
        arrow(290, 235, 406, 235, "Check First", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(618, 235, 734, 235, "Safe Operation", COLORS["arrow_green"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def fig_coop_seq(title: str, actors: list[str], msgs: list[tuple[int, int, str, str]]):
    """IMG_07 (Step 12): How the parts cooperate (sequence diagram)."""
    res = sequence_diagram(actors, msgs, w=960, h=500, title=title)
    svg = res[0] if isinstance(res, tuple) else res
    return svg, 960, 500


def fig_tools_internal(title: str, a: str, b: str, c: str):
    """IMG_08 (Step 13): What happens inside the tools."""
    w, h = 1024, 480
    parts = [
        tier_box(45, 85, 935, 325, "Inside the Engineering Tools (Runtime Mechanics)"),
        service_box(185, 235, a, w=205, h=74),
        server_icon(512, 235, b, "Process + Exit Code"),
        bucket_icon(840, 235, c),
        arrow(290, 235, 452, 235, "Invoke", COLORS["arrow_purple"], step=1, label_dy=-14),
        arrow(572, 235, 780, 235, "Store / Enforce", COLORS["arrow_green"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def fig_code_runtime(title: str, cfg: str, gate: str, out: str):
    """IMG_09 (Step 14): Code/YAML to runtime execution."""
    w, h = 1024, 470
    parts = [
        tier_box(45, 85, 935, 315, "Code / Config Execution Path"),
        service_box(185, 235, cfg, w=210, h=74),
        service_box(512, 235, gate, w=210, h=74),
        service_box(840, 235, out, w=210, h=74),
        arrow(292, 235, 404, 235, "Parse & Run", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(620, 235, 732, 235, "Pass / Block", COLORS["arrow_green"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def fig_error_fail_closed(title: str, check_node: str, fail_node: str, pass_node: str):
    """IMG_10 (Step 15): Fail-closed error handling & test gate."""
    w, h = 1024, 490
    parts = [
        tier_box(45, 85, 935, 340, "Fail-Closed Guardrail & Negative Test Gate"),
        service_box(195, 245, check_node, w=215, h=74),
        service_box(540, 165, pass_node, w=230, h=68, stroke=COLORS["arrow_green"]),
        service_box(540, 330, fail_node, w=230, h=68, stroke=COLORS["arrow_red"]),
        server_cluster_icon(865, 165, "Safe Proceed"),
        arrow(305, 225, 422, 175, "Valid / Pass", COLORS["arrow_green"], step=1, label_dy=-14),
        arrow(305, 265, 422, 325, "Error / Breach", COLORS["arrow_red"], error_x=True, label_dy=16),
        arrow(658, 165, 800, 165, "Allow", COLORS["arrow_green"], label_dy=-12),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def fig_going_deeper(title: str, left_n: str, mid_n: str, right_n: str):
    """IMG_11 (Step 16): Advanced production optimization & telemetry."""
    w, h = 1024, 480
    parts = [
        tier_box(45, 85, 935, 325, "Senior / Production-Scale Architecture"),
        service_box(185, 235, left_n, w=215, h=74),
        mq_icon(512, 235, mid_n),
        db_icon(840, 235, right_n, "Metrics & Audit"),
        arrow(295, 235, 445, 235, "Stream", COLORS["arrow_purple"], step=1, label_dy=-14),
        arrow(578, 235, 782, 235, "Measure", COLORS["arrow_green"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


TAB_DIAGRAM_CONFIGS = [
    ("sdlc_01", base_diags.fig_sdlc_01_phases_loop, "0.1 SDLC Overview", "PRD + .git Folder\n(Text & Snapshots)", "CI Runner VM", "Prod API Fleet",
     "Cost of Change: Design vs. Prod", "Design Phase\n(1x Cost)", "Automated CI\n(5x Cost)", "Prod Outage\n(100x Cost)",
     "Live Driver ETA Feature Rollout", "PRD + RFC\n(<300ms ETA)", "Git PR +\nCI Tests", "Canary Server", "Prod LB (100%)",
     "Code-and-Fix vs. SDLC Loop", "Guess & Push\nDirectly to Prod", "Dinner-Rush\nCheckout Crash", "RFC + CI +\nCanary Gate", "Safe Zero-Downtime\nRelease",
     "Analogy: Commercial Aircraft Engineering", "Blueprint &\nWind Tunnel", "Factory Line\n& Flight Test", "In-Flight\nSensor Logs",
     "How SDLC Phases Cooperate", ["Product/Eng", "Git + CI VM", "Edge LB", "Monitoring"],
     [(0, 1, "1. PRD + RFC -> Push PR", COLORS["arrow_blue"]), (1, 2, "2. Verified Artifact -> Ship", COLORS["arrow_green"]), (2, 3, "3. Serve Live Traffic", COLORS["arrow_purple"]), (3, 0, "4. Telemetry & Postmortem", COLORS["arrow_green"])],
     "Inside GitHub Actions + Registry", "YAML Workflow\n(.github/workflows)", "CI Runner VM", "Docker Registry\n(v1.4.2)",
     "YAML Gate Execution", "on: [pull_request]", "pytest --maxfail=1", "Block or Allow\nMerge Button",
     "Fail-Closed Health Check Gate", "GET /healthz\n(DB + Cache)", "200 OK -> Promote", "500 -> Halt Deploy\n& Roll Back",
     "DORA Metrics Telemetry Loop", "4 DORA Signals\n(Freq, Lead, MTTR)", "Telemetry Bus", "Engineering\nScorecard"),

    ("sdlc_02", base_diags.fig_sdlc_02_models_compare, "0.2 SDLC Models", "Sprint / Kanban\nTicket Backlog", "CI Runner VM", "Prod Release Fleet",
     "Batch Size vs. Blast Radius", "Small PR\n(100 Lines)", "Fast CI +\nPeer Review", "Tiny Blast\nRadius",
     "Infusion Pump vs. SaaS Backend", "V-Model\nSafety Trace", "2-Week Scrum\nSprint", "DevOps Canary", "Daily Prod\nReleases",
     "4-Month Big-Bang vs. Small Batch", "120 Changes\nShipped Together", "Unrecoverable\nLaunch Outage", "1 Small PR\nPer Feature", "Instant 5s\nRollback",
     "Analogy: Printed Book vs. Live News", "Annual 500-Page\nPrint Edition", "60-Second\nDigital Article", "Automated\nSpellcheck Gate",
     "How Agile & DevOps Cooperate", ["Product", "Dev Team", "CI Pipeline", "Users"],
     [(0, 1, "1. Prioritized Backlog", COLORS["arrow_blue"]), (1, 2, "2. Small PR -> Auto Test", COLORS["arrow_purple"]), (2, 3, "3. Canary -> Prod", COLORS["arrow_green"]), (3, 0, "4. Usage Feedback", COLORS["arrow_blue"])],
     "Inside Kanban WIP & CI Queue", "Kanban Board\n(WIP Limit <= 3)", "CI Runner VM", "Deployment Log",
     "PR Size Guardrail Check", "git diff --stat", "CHANGED_LINES <= 500", "Mergeable Small\nBatch PR",
     "WIP Limit & Flaky Test Gate", "Sprint / WIP Gate", "Tests Green &\nWIP <= 3", "WIP Breached ->\nStop Starting New",
     "Accelerate DORA Feedback", "Small Batch\nCommits", "CI/CD Stream", "Faster Speed +\nHigher Stability"),

    ("sdlc_03", base_diags.fig_sdlc_03_rfc_adr_flow, "0.3 RFCs & ADRs", "RFC Markdown\n(/docs/adr/*.md)", "Git Repo Host", "Backend Fleet",
     "FR vs. NFR Capacity Alignment", "Functional Spec\n(What It Does)", "NFR Numbers\n(QPS, p99, SLA)", "Right DB &\nCache Choice",
     "URL Shortener RFC & ADR-004", "FR: Shorten\n& Redirect", "NFR: 10k QPS\np99 < 20ms", "RFC Review", "ADR-004 Locked\n(Redis+Postgres)",
     "Verbal Decisions vs. RFC + ADR", "Whiteboard\nGuesswork", "500 QPS Table\nCollapse", "Peer-Reviewed\nRFC + ADR", "Scalable Schema\nBefore Coding",
     "Analogy: Blueprint & City Permit", "Architect\nBlueprint", "Structural\nPeer Review", "Signed City\nBuilding Permit",
     "How PRD, RFC & ADR Cooperate", ["Product", "Author", "Staff Reviewers", "Git /docs/adr"],
     [(0, 1, "1. PRD + NFR Targets", COLORS["arrow_blue"]), (1, 2, "2. RFC Draft (Options)", COLORS["arrow_purple"]), (2, 1, "3. Critique & Sign-Off", COLORS["arrow_green"]), (1, 3, "4. Commit Immutable ADR", COLORS["arrow_blue"])],
     "Inside /docs/adr/ Git History", "Markdown ADR\n(Context/Decision)", "Git Commit\n(Immutable SHA)", "Permanent Team\nMemory",
     "ADR Structure & Linting", "## Status / Context\n## Decision", "RFC Section\nLinter", "Approved ADR\nMerged to main",
     "Missing NFR Gate", "RFC Completeness\nCheck", "NFRs + Rollback\nPresent", "Reject Incomplete\nDesign Doc",
     "Capacity Math in RFCs", "Avg vs. 3x Peak\nQPS & Storage", "Design Review", "Cost & Scale\nForecast"),

    ("sdlc_04", base_diags.fig_sdlc_04_git_branching_pr, "0.4 Git & Review", "Local .git Folder\n(Blobs & Trees)", "CI Runner VM", "Protected main",
     "Snapshots, Branches & Flags", "Commit Snapshot\n(SHA-1 Hash)", "Short Branch\n(< 2 Days)", "Feature Flag\nDecoupled Merge",
     "Parallel Login & Billing PRs", "feat/oauth\n(180 Lines)", "CI Lint +\nUnit Tests", "Peer Review", "main (Flag Off)",
     "3-Week GitFlow vs. Trunk-Based", "3-Week Diverged\nBranches", "40 Conflicts +\nLost Fix", "Daily Small PR\n+ Feature Flag", "Clean Continuous\nIntegration",
     "Analogy: Google Doc Suggesting Mode", "Small Hourly\nSuggestions", "Peer Accept\nImmediately", "Clean Shared\nDocument",
     "How Branch, CI & Review Cooperate", ["Dev", "GitHub PR", "CI Runner", "Reviewer"],
     [(0, 1, "1. Push Short Branch", COLORS["arrow_blue"]), (1, 2, "2. Run Lint + Tests", COLORS["arrow_purple"]), (1, 3, "3. Review <300 Lines", COLORS["arrow_blue"]), (1, 0, "4. Squash Merge to main", COLORS["arrow_green"])],
     "Inside .git Object Store", "Working Tree\n(Edited Files)", "Git CLI\n(Hash & Compress)", ".git/objects\n(Immutable Store)",
     "Feature Flag Runtime Branch", "flags.is_enabled(\n'new_v2_checkout')", "Runtime Flag\nStore (Redis)", "Safe Dark Code\nin main",
     "Branch Protection Gate", "PR Merge Check", "CI Green + 1\nApproval", "Force-Push &\nUnreviewed Blocked",
     "SemVer & CODEOWNERS", "MAJOR.MINOR.PATCH\n+ CODEOWNERS", "Release Tag", "Safe Downstream\nUpgrades"),

    ("sdlc_05", base_diags.fig_sdlc_05_cicd_canary_bluegreen, "0.5 CI/CD & Release", ".github/workflows\n(deploy.yml)", "CI Runner VM", "Canary + Prod LB",
     "Deployment vs. Release", "Build Artifact\nOnce (v2.1)", "Deploy Dark\nto Staging/Prod", "Shift 5% -> 100%\nLB Traffic",
     "Checkout API v2.1 Canary", "Push v2.1\nCommit", "Build & Push\napp:v2.1", "Canary 5% Node", "Edge LB (100%)",
     "Manual SSH vs. Build-Once Canary", "Manual SSH +\nRebuild Per Env", "100% Outage on\nMissing Dep", "Immutable Image\n+ 5% Canary", "5-Second Auto\nRollback",
     "Analogy: Coal-Mine Canary", "Send 1 Canary\nInto Tunnel", "Verify Air\nIs Safe", "Send Full Team\nSafely",
     "How CI, Registry & LB Cooperate", ["Git", "CI Runner", "Registry", "Edge LB"],
     [(0, 1, "1. Build & Test Once", COLORS["arrow_blue"]), (1, 2, "2. Push app:sha", COLORS["arrow_purple"]), (2, 3, "3. Deploy 5% Canary", COLORS["arrow_green"]), (3, 2, "4. Healthy -> 100%", COLORS["arrow_green"])],
     "Inside Docker & LB Routing", "Dockerfile +\nGit SHA Tag", "Artifact Registry", "Nginx / Envoy\nWeight Table",
     "Canary Auto-Rollback Script", "error_rate_5xx\n& p99_ms", "SLO Threshold\nEvaluator", "lb.set_weights(\nv1=100, v2=0)",
     "Expand-and-Contract DB Gate", "Schema Migration\nCheck", "Backward-Compat\nExpand Phase", "DROP COLUMN\nBlocked During v1",
     "Shadow Traffic Dark Launch", "Live Read\nRequests", "Traffic Mirror", "Zero-Risk v2\nLoad Test"),

    ("sdlc_06", base_diags.fig_sdlc_06_env_incident_postmortem, "0.6 Envs & Postmortems", "OS Env Vars\n(DATABASE_URL)", "Vault / KMS", "Isolated Prod Fleet",
     "12-Factor Parity & Isolation", "Identical App\nImage (v2.1)", "Per-Env Secrets\n& DB Host", "Zero Cross-Env\nData Contamination",
     "Vault-Injected Staging vs. Prod", "os.environ[\n'DATABASE_URL']", "Staging DB\n(Synthetic)", "Vault / KMS", "Prod DB\n(Customer Data)",
     "Shared DB + Blame vs. Isolation", "Shared Config\n& Blame Culture", "Wiped Prod DB\n& Repeat Error", "Isolated Envs +\nBlameless Review", "Permanent\nGuardrail Fix",
     "Analogy: Aviation NTSB Investigation", "Incident Occurs\nIn Flight", "Investigate\nSystem Design", "Redesign Cockpit\nSwitch",
     "How Envs, Alerts & Postmortems Loop", ["Vault/Config", "Prod Fleet", "On-Call", "Postmortem"],
     [(0, 1, "1. Inject Prod Secrets", COLORS["arrow_blue"]), (1, 2, "2. SLO Breach -> Page", COLORS["arrow_red"]), (2, 1, "3. Runbook Mitigate", COLORS["arrow_green"]), (2, 3, "4. Blameless Action Items", COLORS["arrow_purple"])],
     "Inside OS Env & Secret Manager", "KMS / Vault\nEncrypted Store", "Container Boot\nInjector", "Process Memory\n(os.environ)",
     "Fail-Fast Boot Config", "os.environ[\n'DATABASE_URL']", "Startup Key\nValidator", "Boot or Crash\nImmediately",
     "Missing Secret Boot Gate", "Startup Config\nCheck", "All Required\nKeys Present", "KeyError -> Abort\nBefore Serving",
     "Error Budget Governance", "99.9% SLO\n(0.1% Budget)", "Burn-Rate Alert", "Freeze Features\nIf Budget=0"),

    ("sdlc_07", base_diags.fig_sdlc_07_devsecops_shift_left, "0.7 DevSecOps", "Pre-Commit Hook\n(.git/hooks)", "CI Security VM", "WAF + Audit Logs",
     "Shift-Left Cost & Detection", "Design STRIDE\nThreat Model", "IDE + CI\nSAST & SCA", "Runtime DAST\n& WAF Defense",
     "File-Upload Endpoint Security", "STRIDE Check\n(Auth/Tamper)", "Gitleaks\nSecret Scan", "Semgrep + Trivy", "WAF + IAM",
     "Last-Minute Pentest vs. Shift-Left", "Wait Until 2 Days\nBefore Launch", "Auth Bypass ->\n3-Week Delay", "30s CI Scans +\nDesign STRIDE", "Zero-Delay\nSecure Release",
     "Analogy: Airport Gate Screening", "Check Bags\nBefore Boarding", "Block Hazards\nAt Gate", "Safe Flight\nIn Air",
     "How DevSecOps Gates Cooperate", ["Design", "Git Hook", "CI Scanner", "Prod WAF"],
     [(0, 1, "1. STRIDE Approved", COLORS["arrow_blue"]), (1, 2, "2. 0 Leaked Secrets", COLORS["arrow_purple"]), (2, 3, "3. 0 Critical CVEs", COLORS["arrow_green"]), (3, 0, "4. Audit & DAST Alerts", COLORS["arrow_blue"])],
     "Inside Gitleaks, Semgrep & Trivy", "Staged Code &\nDocker Image", "AST + CVE\nRule Engine", "SARIF Report &\nExit Code",
     "Pre-Commit Secret Hook", ".pre-commit-\nconfig.yaml", "Gitleaks Regex\n& Entropy Scan", "Block git commit\nLocally",
     "Critical CVE Build Gate", "Trivy / SAST\nScan Result", "0 CRITICAL\nFindings", "Exit 1 -> Block\nImage Push",
     "SBOM Zero-Day Response", "Software Bill\nof Materials", "Dependency Index", "Instant Impact\nQuery on 0-Day"),
]


async def main():
    specs = []
    for cfg in TAB_DIAGRAM_CONFIGS:
        (slug, fn_buildup, lbl, p_l, p_m, p_r,
         c_t, c_l, c_m, c_r,
         rw_t, rw_a, rw_b, rw_c, rw_d,
         ba_t, ba_bt, ba_bb, ba_gt, ba_gb,
         an_t, an_1, an_2, an_3,
         sq_t, sq_actors, sq_msgs,
         tl_t, tl_a, tl_b, tl_c,
         cd_t, cd_1, cd_2, cd_3,
         er_t, er_c, er_p, er_f,
         dp_t, dp_1, dp_2, dp_3) = cfg

        specs.extend([
            (f"{slug}_01_physical.png", fig_physical_reality(lbl, p_l, p_m, p_r)),
            (f"{slug}_02_buildup.png", fn_buildup()),
            (f"{slug}_03_concept.png", fig_concept_forces(c_t, c_l, c_m, c_r)),
            (f"{slug}_04_realworld.png", fig_real_world_ex(rw_t, rw_a, rw_b, rw_c, rw_d)),
            (f"{slug}_05_problem.png", fig_before_after(ba_t, ba_bt, ba_bb, ba_gt, ba_gb)),
            (f"{slug}_06_analogy.png", fig_analogy(an_t, an_1, an_2, an_3)),
            (f"{slug}_07_coop.png", fig_coop_seq(sq_t, sq_actors, sq_msgs)),
            (f"{slug}_08_tools.png", fig_tools_internal(tl_t, tl_a, tl_b, tl_c)),
            (f"{slug}_09_code.png", fig_code_runtime(cd_t, cd_1, cd_2, cd_3)),
            (f"{slug}_10_errors.png", fig_error_fail_closed(er_t, er_c, er_f, er_p)),
            (f"{slug}_11_deeper.png", fig_going_deeper(dp_t, dp_1, dp_2, dp_3)),
        ])

    await render_alex_xu_specs(specs, OUT_DIR)
    print(f"Rendered {len(specs)} Alex Xu diagrams across 7 SDLC tabs to {OUT_DIR}")


if __name__ == "__main__":
    asyncio.run(main())
