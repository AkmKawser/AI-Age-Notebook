"""Render dedicated Alex Xu icon diagrams for Lenses 2, 3, 4, and 5 across all 12
remaining Overview folders (01, 02, 03, 05, 06, 07, 08, 09, 10, 11, 12, 13).
Uses varied real-life topologies (Round-Trip Data Flow, 3-Gate Failure Funnel,
3-Stage Scale & Cost Ladder, and CI/CD Rollback Loop) per Rule 97.
"""

import asyncio
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    cache_icon,
    db_cluster_icon,
    db_icon,
    elbow_arrow,
    load_balancer_icon,
    mq_icon,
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

OUT_DIR = SCRIPTS_DIR / "cache" / "alex_xu_diagrams"

# (key, folder_title, l2_nodes, l3_gates, l4_stages, l5_steps)
TOPICS = [
    (
        "01_data", "01. Data",
        ("JSON / Media (0.1)", "Protobuf + zstd (0.2)", "WAL + B-Tree (0.1)", "Compact DTO (0.2)"),
        ("Bad Schema (400)", "Corrupt Checksum", "Disk Full -> S3 Spill"),
        ("100: Raw JSON", "10K: Protobuf + gzip", "10M: Columnar + Tiered"),
        ("Schema PR", "Backward Check", "Dual-Write", "Drain Old Format"),
    ),
    (
        "02_os", "02. Operating Systems",
        ("User Buffer (0.1)", "Kernel Socket (0.5)", "Page Cache RAM (0.3)", "Zero-Copy Reply"),
        ("Port Exhausted", "Mutex Deadlock (0.4)", "OOM Killer -> Restart"),
        ("100: 1 Thread/Req", "10K: epoll Loop (0.5)", "10M: Multi-Core Shards"),
        ("Kernel Tune PR", "Bench p99", "Canary Node", "Sysctl Rollback"),
    ),
    (
        "03_networking", "03. Networking",
        ("DNS + IP (0.18)", "TLS 1.3 Frame (0.20)", "LB -> Origin (0.23)", "HTTP/3 QUIC (0.28)"),
        ("DNS Timeout", "Bad TLS Cert (495)", "Origin Down -> Reroute"),
        ("100: Single IP", "10K: CDN + L7 LB (0.23)", "10M: Anycast + Edge"),
        ("Route / DNS PR", "TLS Dry-Run", "Weighted 5% LB", "Instant DNS Revert"),
    ),
    (
        "05_bcp", "05. Backend Comm.",
        ("HTTP 202 Req (0.2)", "Outbox Row (0.11)", "Kafka Event (0.7)", "WS / Webhook (0.4,0.6)"),
        ("Slow Downstream", "Poison Msg -> DLQ", "Circuit Open (0.11)"),
        ("100: Sync REST", "10K: Async Queue (0.7)", "10M: Partitioned Bus"),
        ("Event Schema PR", "Consumer Contract", "Shadow Topic", "Drain & Revert"),
    ),
    (
        "06_database", "06. Database",
        ("SQL Write (0.1)", "ACID Lock + WAL (0.1)", "Buffer Pool RAM", "SSD + Read Replica"),
        ("Deadlock Rollback", "Slow Full Scan", "Primary Down -> Failover"),
        ("100: Single DB", "10K: Indexes + Replicas", "10M: Sharding + Cache"),
        ("Migration PR", "Expand-Contract", "Zero-Downtime", "Snapshot Restore"),
    ),
    (
        "07_security", "07. Security & IAM",
        ("Credentials (0.1)", "Signed JWT (0.1)", "RBAC Claims Check", "Redacted Audit Log"),
        ("Expired JWT (401)", "Missing Role (403)", "Brute Force -> Rate Limit"),
        ("100: Session Cookie", "10K: Stateless JWT", "10M: Edge WAF + KMS"),
        ("Policy PR", "Secret Scan (SAST)", "Staging Auth Test", "Revoke & Rotate"),
    ),
    (
        "08_arch", "08. Architecture",
        ("Domain Event (0.1)", "Validated Entity (0.2)", "Service Boundary (0.3)", "Isolated Store (0.4)"),
        ("Tight Coupling", "Cascading Failure", "Bulkhead Isolation (0.4)"),
        ("100: Monolith (0.4)", "10K: Modular Monolith", "10M: Microservices"),
        ("ADR / RFC (0.1)", "ArchUnit Gate", "Strangler Fig", "Feature Flag Off"),
    ),
    (
        "09_frameworks", "09. Frameworks",
        ("UI State Form (0.2)", "SSR / API Call (0.1)", "ORM Model Pool (0.1)", "Hydrated JSON (0.2)"),
        ("UI Validation Err", "Worker Pool Starved", "Fallback Cached Shell"),
        ("100: Single App", "10K: CDN + Async Pool", "10M: Edge SSR + BFF"),
        ("Component PR", "Bundle + E2E Test", "1% Feature Flag", "Instant Rollback"),
    ),
    (
        "10_testing", "10. Testing",
        ("Fixture Seed (0.1)", "Testcontainer DB", "k6 Load Stream (0.1)", "p99 Latency Report"),
        ("Unit Assert Fail", "Contract Mismatch", "p99 SLA Breach -> Block"),
        ("100: Unit Suite", "10K: Integration + CI", "10M: Chaos + Soak Test"),
        ("Test PR (0.1)", "Flake Check", "Staging k6 Gate", "Block Bad Release"),
    ),
    (
        "11_sdlc", "11. SDLC",
        ("Cycle Plan (0.1)", "Sprint Backlog (0.2)", "Increment + Demo", "Retrospective"),
        ("Scope Creep", "Missed Sprint Goal", "Scope Cut / Re-Plan"),
        ("100: Ad-Hoc Solo", "10K: Scrum / Kanban", "10M: Multi-Team Agile"),
        ("Process RFC (0.1)", "Team Retro (0.2)", "Pilot 1 Squad", "Adapt Cadence"),
    ),
    (
        "12_cicd", "12. CI/CD & Deployment",
        ("Git Commit (0.1)", "CI Build + Test (0.2)", "Artifact Registry", "Canary Live (0.3)"),
        ("Merge Conflict", "CI Test Fail (0.2)", "Canary Error -> Rollback"),
        ("100: Manual FTP", "10K: GitHub Actions", "10M: Parallel CI + Canary"),
        ("PR Review (0.1)", "CI Matrix (0.2)", "Blue/Green (0.3)", "Instant Revert (0.3)"),
    ),
    (
        "13_devops", "13. DevOps & SRE",
        ("IaC Diff (0.2)", "Vault + SAST (0.3)", "Cluster State (0.2)", "SLO Telemetry (0.4)"),
        ("Leaked Secret (0.3)", "Config Drift (0.2)", "SLO Burn -> Page + Fix"),
        ("100: Shell Scripts", "10K: Terraform + Alerts", "10M: GitOps + SRE Ops"),
        ("Terraform PR (0.2)", "DevSecOps Scan (0.3)", "Progressive Apply", "State Revert (0.2)"),
    ),
    (
        "12_cloud", "14. Cloud Computing",
        ("Ingress Packet (0.4)", "VPC + ALB Route (0.2)", "K8s Pod Memory (0.3)", "S3 / RDS Persist (0.2)"),
        ("AZ Outage", "Pod OOMKilled (0.3)", "Multi-AZ Auto-Heal"),
        ("100: 1 EC2 + RDS", "10K: Auto-Scale K8s", "10M: Multi-Region FinOps"),
        ("Terraform PR (0.4)", "tfsec + Plan Gate", "Blue/Green Pod", "tfstate Revert"),
    ),
    (
        "13_projects", "3. Projects",
        ("Order Payload (1–3)", "API + Redis (4–5)", "Kafka + Shard (6–9)", "Live WS + Receipt"),
        ("Bad Input (400)", "DB Slow -> Cache/Queue", "AZ Crash -> Multi-AZ DR"),
        ("100: MVP (Steps 1–3)", "10K: Cache+LB (4–5)", "10M: Shards+K8s (6–14)"),
        ("Feature PR", "CI + k6 Load", "Canary Deploy", "Auto-Rollback + Alert"),
    ),
]


def draw_lens2(title: str, nodes: tuple[str, str, str, str]) -> tuple[str, int, int]:
    """Round-Trip Data Flow (4-node U-turn)."""
    w, h = 864, 460
    n1, n2, n3, n4 = nodes
    parts = [
        tier_box(24, 52, 816, 390, ""),
        user_box(160, 142, show_browser=False, show_mobile=True, label=n1),
        arrow(270, 142, 490, 142, "1. Encode & Validate", COLORS["arrow_blue"], step=1),
        server_icon(620, 142, n2),
        arrow(620, 200, 620, 286, "2. Persist", COLORS["arrow_green"], step=2, label_dx=54, label_dy=0),
        db_cluster_icon(620, 344, n3),
        arrow(500, 344, 270, 344, "3. Clean Return DTO", COLORS["arrow_purple"], step=3),
        tools_box(160, 344, [n4, "Zero Raw Secrets"], title="Response"),
    ]
    return wrap_svg("\n".join(parts), w, h, title=f"{title} — Lens 2: Follow the Data"), w, h


def draw_lens3(title: str, gates: tuple[str, str, str]) -> tuple[str, int, int]:
    """3-Gate Early-Exit & Recovery Funnel."""
    w, h = 864, 460
    g1, g2, g3 = gates
    parts = [
        tier_box(24, 52, 816, 390, ""),
        user_box(130, 152, show_browser=False, show_mobile=True, label="Incoming Traffic"),
        arrow(235, 152, 330, 152, "1", COLORS["arrow_blue"]),
        load_balancer_icon(400, 152, "Edge / Gate 1"),
        arrow(400, 212, 400, 314, g1, COLORS["arrow_red"], error_x=True, label_dx=72, label_dy=0),
        tools_box(400, 366, [g1, "Fast Fail / Reject"], title="Gate 1"),
        arrow(470, 152, 570, 152, "2. Valid", COLORS["arrow_green"]),
        server_cluster_icon(655, 152, "Core Handler"),
        arrow(655, 212, 655, 314, g2, COLORS["arrow_red"], error_x=True, label_dx=72, label_dy=0),
        tools_box(655, 366, [g2, g3], title="Resilience & Fallback"),
    ]
    return wrap_svg("\n".join(parts), w, h, title=f"{title} — Lens 3: Follow a Failure"), w, h


def draw_lens4(title: str, stages: tuple[str, str, str]) -> tuple[str, int, int]:
    """3-Stage Scale & Cost Growth Ladder."""
    w, h = 864, 480
    s1, s2, s3 = stages
    parts = [
        tier_box(24, 52, 816, 410, ""),
        service_box(220, 132, f"Stage 1 (100 Users)\n{s1}", w=270, h=64),
        arrow(360, 132, 450, 132, "bottleneck", COLORS["arrow_blue"]),
        service_box(610, 132, f"Stage 2 (10K Users)\n{s2}", w=290, h=64),
        elbow_arrow([(610, 168), (610, 250), (220, 250), (220, 304)], "100x traffic", COLORS["arrow_purple"]),
        server_cluster_icon(220, 358, f"Stage 3 (10M): {s3}"),
        arrow(310, 358, 490, 358, "governed by", COLORS["arrow_green"], step=3),
        tools_box(630, 358, ["FinOps Cost Guardrails", "Cache Hit % · $/1M Req"], title="Scale & Cost"),
    ]
    return wrap_svg("\n".join(parts), w, h, title=f"{title} — Lens 4: Follow Scale & Cost"), w, h


def draw_lens5(title: str, steps: tuple[str, str, str, str]) -> tuple[str, int, int]:
    """CI/CD Pipeline with Canary & Rollback Loop."""
    w, h = 864, 460
    p1, p2, p3, p4 = steps
    parts = [
        tier_box(24, 52, 816, 390, ""),
        tools_box(135, 160, [p1, "Peer Review"], title="1. Plan & PR"),
        arrow(220, 160, 300, 160, "CI", COLORS["arrow_blue"]),
        server_icon(365, 160, p2),
        arrow(425, 160, 510, 160, "deploy", COLORS["arrow_green"]),
        load_balancer_icon(580, 160, p3),
        arrow(645, 160, 725, 160, "100%", COLORS["arrow_green"]),
        server_cluster_icon(775, 160, "Live Prod"),
        elbow_arrow([(580, 226), (580, 282), (365, 282), (365, 226)], "", COLORS["arrow_red"], dashed=True),
        f'<text x="472" y="272" text-anchor="middle" font-family=\'-apple-system, "Segoe UI", Helvetica, Arial, sans-serif\' font-size="13" font-weight="700" fill="{COLORS["arrow_red"]}">error spike → {p4}</text>',
        tools_box(472, 366, [p4, "Zero-Downtime Revert"], title="Safety Loop"),
    ]
    return wrap_svg("\n".join(parts), w, h, title=f"{title} — Lens 5: Follow a Code Change"), w, h


async def render_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for key, title, l2, l3, l4, l5 in TOPICS:
            items = [
                (f"ov_{key}_lens2.png", draw_lens2(title, l2)),
                (f"ov_{key}_lens3.png", draw_lens3(title, l3)),
                (f"ov_{key}_lens4.png", draw_lens4(title, l4)),
                (f"ov_{key}_lens5.png", draw_lens5(title, l5)),
            ]
            for fname, (svg, w, h) in items:
                page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
                await page.set_content(f"<html><body style='margin:0;background:#fff;'>{svg}</body></html>")
                await page.locator("svg").screenshot(path=str(OUT_DIR / fname))
                trim(OUT_DIR / fname)
                await page.close()
            print(f"Rendered Lenses 2-5 for {title}", flush=True)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(render_all())
    subprocess.run("git add engine/scripts/cache/alex_xu_diagrams/ov_*_lens*.png", shell=True, check=True)
    subprocess.run('git commit -m "Render Alex Xu 5-Lens diagrams (Lenses 2-5) for all 12 Overviews"', shell=True)
    subprocess.run("git push origin main", shell=True)
    print("[Done] Rendered & pushed all 48 Lens PNGs")
