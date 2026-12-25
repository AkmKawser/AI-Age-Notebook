"""Render 40 bespoke Alex Xu style conceptual diagrams (10 per note) for all 4 notes in
12. CI/CD & Deployment (0.1, 0.2, 0.3, 0.4):
  cd01_01..10.png — 0.1 Version Control, Git Workflows & Code Review
  cd02_01..10.png — 0.2 CI Pipelines & Build Automation
  cd03_01..10.png — 0.3 CD & Deployment Strategies
  cd04_01..10.png — 0.4 Environments, Config & Release Governance
"""

import asyncio
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a").parents[0]  # unused
SYS_SCRIPTS = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts")
if str(SYS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SYS_SCRIPTS))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    cache_icon,
    db_icon,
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


def two_box_compare(title: str, lt: str, l1: str, l2: str, rt: str, r1: str, r2: str) -> tuple[str, int, int]:
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 412, 286, ""),
        tier_box(484, 52, 412, 286, ""),
        tools_box(230, 168, [l1, l2], title=lt),
        arrow(438, 195, 482, 195, "vs", COLORS["arrow_slate"]),
        tools_box(690, 168, [r1, r2], title=rt),
        service_box(230, 280, "Higher Risk / Drift", w=240, h=46, stroke=COLORS["arrow_red"]),
        service_box(690, 280, "Clean & Reversible", w=240, h=46, stroke=COLORS["arrow_green"]),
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
        user_box(125, 148, show_browser=False, show_mobile=True, label="Change"),
        arrow(215, 148, 300, 148, "1", COLORS["arrow_blue"]),
        load_balancer_icon(365, 148, g1),
        arrow(365, 200, 365, 272, f1, COLORS["arrow_red"], error_x=True, label_dx=66, label_dy=0),
        tools_box(365, 314, [f1], title="Block 1"),
        arrow(430, 148, 535, 148, "pass", COLORS["arrow_green"]),
        server_icon(600, 148, g2),
        arrow(600, 200, 600, 272, f2, COLORS["arrow_red"], error_x=True, label_dx=66, label_dy=0),
        tools_box(600, 314, [f2], title="Block 2"),
        arrow(665, 148, 755, 148, "safe", COLORS["arrow_green"]),
        server_cluster_icon(820, 148, ok_lbl),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


NOTES_DIAGS = [
    # 0.1 Version Control, Git Workflows & Code Review
    ("cd01_01.png", lambda: chain3("Diagram 1: From Local Save Files to Git & PR Review", ("1. Copy Files", "app_final_v2.zip"), ("2. Git Repo", "Commits · Branches"), ("3. Team PRs", "Protected main"), "chaos", "review", "Every line has history, author, and rollback commit SHA")),
    ("cd01_02.png", lambda: chain3("Diagram 2: Working Tree, Staging Area & Git History", ("Working Tree", "Edit Files"), ("Staging Index", "git add"), ("Local / Remote", "git commit / push"), "stage", "snapshot", "Three clean zones prevent accidental unfinished commits")),
    ("cd01_03.png", lambda: flow4_icons("Diagram 3: Real-World PR Flow on GitHub", "Dev Branch", "Push + PR", "CI + Review", "Merge main", "1. push", "2. checks", "3. squash", "Protected main only accepts reviewed and green PRs")),
    ("cd01_04.png", lambda: two_box_compare("Diagram 4: Without vs. With Version Control", "WITHOUT GIT", "Shared zip files overwrite edits", "Zero rollback or blame history", "WITH GIT + PR", "Isolated short-lived branches", "Atomic reverts with full audit trail")),
    ("cd01_05.png", lambda: chain3("Diagram 5: Real-Life Analogy — Drafts, Editor & Published Book", ("Draft Desk", "Local Branch"), ("Editor Review", "Pull Request"), ("Master Print", "main Branch"), "submit", "approve", "No edit prints straight to the master book without review")),
    ("cd01_06.png", lambda: two_box_compare("Diagram 6: Trunk-Based Development vs. GitFlow", "TRUNK-BASED", "Short branches (<1 day) -> main", "Fast CI/CD + Feature Flags", "GITFLOW", "develop / release / hotfix branches", "Good for scheduled versioned apps")),
    ("cd01_07.png", lambda: flow4_icons("Diagram 7: Inside Git Storage (Blobs, Trees & Commits)", "git commit", "Blob Objects", "Tree Snapshot", "Commit SHA", "hash", "link", "parent", "Git stores content-addressed snapshots, not fragile diffs")),
    ("cd01_08.png", lambda: chain3("Diagram 8: Clean Branch, Rebase & Squash-Merge Workflow", ("git checkout -b", "feature/login"), ("git commit", "Small atomic steps"), ("Squash Merge", "1 clean commit"), "code", "PR", "Small PRs (<300 lines) get faster, deeper reviews")),
    ("cd01_09.png", lambda: gate_funnel("Diagram 9: Code Review & Branch Protection Gates", "CI Check", "Test Fail", "Peer Review", "Changes Req", "Merged main")),
    ("cd01_10.png", lambda: loop_diagram("Diagram 10: Fixing a Broken Commit Safely With git revert", "Commit A", "Bad Commit B", "git revert B", "Commit C (fixed)", "Safe forward revert keeps shared history intact")),

    # 0.2 CI Pipelines & Build Automation
    ("cd02_01.png", lambda: chain3("Diagram 1: From Manual Local Builds to Parallel CI", ("1. Manual Build", "Works on my PC"), ("2. CI Server", "GitHub Actions"), ("3. Parallel CI", "Cache + Shards"), "automate", "scale", "Every PR runs the exact same clean build environment")),
    ("cd02_02.png", lambda: flow4_icons("Diagram 2: Complete CI Pipeline Stages", "Git Push", "Lint + Build", "Test Suite", "Registry", "1. trigger", "2. test", "3. push", "Outputs one immutable, SHA-tagged Docker/build artifact")),
    ("cd02_03.png", lambda: flow4_icons("Diagram 3: Real-World PR Triggering GitHub Actions", "Open PR", "Install + Cache", "Unit + Contract", "Green Check", "1. event", "2. run", "3. status", "PR merge button unlocks only when every check passes")),
    ("cd02_04.png", lambda: two_box_compare("Diagram 4: Without CI vs. With Automated CI", "WITHOUT CI", "Broken builds discovered on Friday", "Works only on one laptop", "WITH CI", "Bugs caught in 3 minutes on PR", "Reproducible clean container builds")),
    ("cd02_05.png", lambda: chain3("Diagram 5: Real-Life Analogy — Factory Quality Line", ("Raw Parts", "Source Code"), ("Assembly + QA", "Build + Tests"), ("Sealed Box", "Immutable Artifact"), "feed", "stamp", "Every box leaves the factory tested and sealed once")),
    ("cd02_06.png", lambda: chain3("Diagram 6: How CI Runners, Cache & Registry Cooperate", ("Git Webhook", "Starts Runner"), ("Cache + Tests", "ephemeral VM"), ("Artifact Store", "Docker / JAR"), "spin up", "publish", "Runners are destroyed after every job for clean isolation")),
    ("cd02_07.png", lambda: flow4_icons("Diagram 7: Inside a CI Runner (Docker Layer Caching)", "YAML Job", "Checkout Code", "Layer Cache", "Push Image", "1. pull", "2. reuse", "3. tag SHA", "Caching dependencies cuts build time from 10m to 90s")),
    ("cd02_08.png", lambda: chain3("Diagram 8: YAML Pipeline Mapped to Automated Jobs", ("on: pull_request", "Trigger Event"), ("jobs: lint/test", "Matrix Strategy"), ("jobs: build", "Push to GHCR"), "starts", "gates", "Pipeline-as-code keeps CI config versioned in Git")),
    ("cd02_09.png", lambda: gate_funnel("Diagram 9: Failing Fast Inside CI Pipelines", "Lint / Sec", "Style/Secret", "Unit / Int", "Assert Fail", "Signed Pkg")),
    ("cd02_10.png", lambda: loop_diagram("Diagram 10: Sharding Tests Across Parallel CI Workers", "Split Suite", "Shard 1/2/3", "Aggregate", "Merge Gate", "Quarantine flaky tests so CI stays fast and trusted")),

    # 0.3 CD & Deployment Strategies
    ("cd03_01.png", lambda: chain3("Diagram 1: From Big-Bang Downtime Deploys to Canary", ("1. Big-Bang", "Stop & Replace"), ("2. Rolling", "Batch Swap"), ("3. Canary", "1% -> 5% -> 100%"), "reduce risk", "progressive", "Zero downtime with fast automated rollback on errors")),
    ("cd03_02.png", lambda: flow4_icons("Diagram 2: Continuous Delivery vs. Continuous Deployment", "CI Artifact", "Staging Auto", "Manual Gate", "Prod Release", "CD", "approve?", "auto", "Delivery pauses for human click; Deployment ships automatically")),
    ("cd03_03.png", lambda: flow4_icons("Diagram 3: Real-World Canary Rollout (5% Traffic)", "Users", "Load Balancer", "95% v1 Stable", "5% v2 Canary", "route", "split", "watch", "Watch p99 latency & 5xx before expanding to 100%")),
    ("cd03_04.png", lambda: two_box_compare("Diagram 4: Big-Bang Deploy vs. Zero-Downtime Release", "BIG-BANG", "Site offline during deploy", "100% users hit new bugs at once", "BLUE-GREEN / CANARY", "Zero downtime switchover", "Instant revert back to stable version")),
    ("cd03_05.png", lambda: chain3("Diagram 5: Real-Life Analogy — Opening a New Bridge Lane", ("Old Bridge", "Blue (v1 Live)"), ("Test 1 Lane", "Canary (5%)"), ("New Bridge", "Green (v2 Full)"), "build beside", "shift traffic", "Never demolish the old bridge until the new one holds load")),
    ("cd03_06.png", lambda: chain3("Diagram 6: Blue-Green Switchover With Load Balancer", ("Blue Env (v1)", "Currently Live"), ("Load Balancer", "Instant Weight Flip"), ("Green Env (v2)", "Pre-Warmed"), "old", "new", "Both stacks stay ready so rollback is one instant flip")),
    ("cd03_07.png", lambda: flow4_icons("Diagram 7: Inside Progressive Delivery (Feature Flags)", "Request", "Flag Evaluator", "Dark Launch", "Live Metrics", "check", "cohort", "decide", "Decouple deploy (code on server) from release (users see it)")),
    ("cd03_08.png", lambda: chain3("Diagram 8: Expand-Contract Zero-Downtime DB Migration", ("1. Expand", "Add nullable col"), ("2. Dual-Write", "Backfill batches"), ("3. Contract", "Drop old col"), "deploy v2", "verify", "Never break running v1 servers with destructive SQL")),
    ("cd03_09.png", lambda: gate_funnel("Diagram 9: Automated Canary Analysis & Rollback", "Health Check", "CrashLoop", "SLO Monitor", "5xx Spike", "Promote 100%")),
    ("cd03_10.png", lambda: loop_diagram("Diagram 10: Instant Rollback Loop on Error-Budget Burn", "Canary 5%", "Watch p99/5xx", "Auto-Pause", "100% v1", "Roll back traffic automatically before users notice")),

    # 0.4 Environments, Config & Release Governance
    ("cd04_01.png", lambda: chain3("Diagram 1: Promoting One Artifact Across Environments", ("Dev / Local", "Fast Iterate"), ("Staging", "Prod Parity"), ("Production", "Live Traffic"), "same image", "same image", "Build once, promote everywhere using externalized config")),
    ("cd04_02.png", lambda: flow4_icons("Diagram 2: 12-Factor Config Separation (Code vs. Env)", "Single Image", "Env Vars", "Secrets Vault", "Running App", "inject", "mount", "start", "Code stays identical; config & secrets change per environment")),
    ("cd04_03.png", lambda: flow4_icons("Diagram 3: Real-World Staging Smoke Test Before Prod", "v1.4.2 Image", "Staging DB", "Smoke Tests", "Prod Approval", "deploy", "verify", "promote", "Staging catches missing env vars & migrations safely")),
    ("cd04_04.png", lambda: two_box_compare("Diagram 4: Hardcoded Config vs. 12-Factor Env Config", "HARDCODED", "Secrets leaked inside Git repo", "Rebuild needed per environment", "12-FACTOR ENV", "Zero secrets in source control", "Same artifact runs Dev/Stage/Prod")),
    ("cd04_05.png", lambda: chain3("Diagram 5: Real-Life Analogy — Dress Rehearsal & Show", ("Practice Room", "Dev Env"), ("Dress Rehearsal", "Staging Env"), ("Opening Night", "Prod Env"), "script", "full gear", "Staging uses the same lighting & props as Opening Night")),
    ("cd04_06.png", lambda: chain3("Diagram 6: How Config, Secrets & Feature Flags Cooperate", ("Env Vars", "URLs · Timeouts"), ("Vault / KMS", "DB Pass · API Keys"), ("Feature Flags", "Runtime Toggles"), "plain", "encrypted", "Separate public config, sensitive secrets, and dynamic flags")),
    ("cd04_07.png", lambda: flow4_icons("Diagram 7: Inside Runtime Secret Injection", "Pod Start", "IAM Identity", "KMS / Vault", "Memory Env", "auth", "fetch", "inject", "Secrets stay encrypted at rest and never touch Git")),
    ("cd04_08.png", lambda: chain3("Diagram 8: Environment Config Matrix (Dev vs. Stage vs. Prod)", ("DEV", "DEBUG=true · Mock"), ("STAGING", "Prod-like · Test Keys"), ("PRODUCTION", "HA · Live Keys"), "promote", "promote", "Strict parity prevents 'worked in staging, broke in prod'")),
    ("cd04_09.png", lambda: gate_funnel("Diagram 9: Startup Config Validation & Freeze Gates", "Env Schema", "Missing Key", "Release Gate", "Freeze Window", "Live Prod")),
    ("cd04_10.png", lambda: loop_diagram("Diagram 10: Release Freeze, Audit Trail & Hotfix Loop", "Tag v1.4", "Audit Log", "Hotfix PR", "Verify & Ship", "Every release records who approved, what changed, and when")),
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
    subprocess.run("git add engine/scripts/cache/alex_xu_diagrams/cd0*.png", shell=True, check=True)
    subprocess.run('git commit -m "Render 40 Alex Xu diagrams for 12. CI/CD & Deployment (0.1-0.4)"', shell=True)
    subprocess.run("git push origin main", shell=True)
    print("[Done] Pushed all 40 CI/CD diagrams!")
