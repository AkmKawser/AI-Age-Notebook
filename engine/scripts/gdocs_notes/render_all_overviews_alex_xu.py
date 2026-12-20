"""Render authentic Alex Xu icon diagrams (Relationship Map + Request/Flow Map, 600-648pt Landscape,
uninterrupted arrows from alex_xu_diagrams.py) for all 12 remaining folder Overviews
(01, 02, 03, 05, 06, 07, 08, 09, 10, 11, 12, 13) and update all 12 Google Docs.
"""

import asyncio
import json
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS_DIR = Path(r"C:\Users\USER\Documents\.MYGITHUB\System-Design\engine\scripts")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    cache_icon,
    cdn_icon,
    db_cluster_icon,
    db_icon,
    dns_icon,
    load_balancer_icon,
    mq_icon,
    server_cluster_icon,
    server_icon,
    service_box,
    step_badge,
    tier_box,
    tools_box,
    user_box,
    wrap_svg,
)
from playwright.async_api import async_playwright

OUT_DIR = SCRIPTS_DIR / "cache" / "alex_xu_diagrams"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/System-Design/main/engine/scripts/cache/alex_xu_diagrams"


def rel_chain_2(title: str, left_svg: str, right_svg: str, lbl: str, col: str) -> tuple[str, int, int]:
    w, h = 864, 340
    parts = [
        tier_box(24, 48, 816, 276, ""),
        left_svg,
        arrow(290, 186, 574, 186, lbl, col, step=1),
        right_svg,
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def rel_chain_3(title: str, n1: str, n2: str, n3: str, l1: str, l2: str) -> tuple[str, int, int]:
    w, h = 864, 340
    parts = [
        tier_box(24, 48, 816, 276, ""),
        n1,
        arrow(205, 186, 365, 186, l1, COLORS["arrow_blue"], step=1),
        n2,
        arrow(495, 186, 655, 186, l2, COLORS["arrow_green"], step=2),
        n3,
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def vert_4tier(
    title: str,
    r1_svg: str,
    a1_lbl: str,
    r2_svg: str,
    a2_lbl: str,
    r3_svg: str,
    branches: list[tuple[str, str, int, int]],
    r4_svgs: list[str],
) -> tuple[str, int, int]:
    w, h = 864, 676
    parts = [
        tier_box(24, 48, 816, 612, ""),
        r1_svg,
        arrow(432, 192, 432, 244, a1_lbl, COLORS["arrow_blue"], step=1),
        r2_svg,
        arrow(432, 334, 432, 390, a2_lbl, COLORS["arrow_green"], step=2),
        r3_svg,
    ]
    xs = [185, 432, 686] if len(branches) == 3 else [260, 604]
    sx_list = [368, 432, 496] if len(branches) == 3 else [382, 482]
    for (lbl, col, dx, dy), sx, tx in zip(branches, sx_list, xs):
        parts.append(arrow(sx, 504, tx, 534, lbl, col, label_dx=dx, label_dy=dy))
    parts.extend(r4_svgs)
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


SPECS_PNG = {
    # 01. Data
    "ov_01_data_map.png": lambda: rel_chain_2(
        "01. Data — Relationship Map",
        user_box(190, 186, show_browser=False, show_mobile=True, label="0.1 Data Flow & Storage"),
        db_cluster_icon(680, 186, "0.2 Serialization & Compression"),
        "encodes & shrinks via",
        COLORS["arrow_blue"],
    ),
    "ov_01_data_flow.png": lambda: vert_4tier(
        "Following Data From App to Disk",
        user_box(432, 122, show_browser=False, show_mobile=True, label="App Sends JSON Payload (0.1)"),
        "1. Encode & Compress (0.2)",
        server_icon(432, 274, "Serializer", "Protobuf / zstd"),
        "2. Buffer & Write",
        server_cluster_icon(432, 434, "Backend & WAL (0.1)"),
        [("3. Fast RAM", COLORS["arrow_purple"], -46, -14), ("4. Disk Pages", COLORS["arrow_blue"], 62, 0), ("5. Shrink Log", COLORS["arrow_green"], 48, -14)],
        [cache_icon(185, 576, "Memory Cache", "Hot Keys"), db_icon(432, 576, "Database", "B-Tree / SSD"), tools_box(686, 582, ["Compression (0.2)", "gzip · zstd · Avro"])],
    ),
    # 02. Operating Systems (Relationship Map + Flow Map already Alex Xu style, upgrade both to 648pt icon flow)
    "ov_02_os_map.png": lambda: vert_4tier(
        "02. Operating Systems — Relationship & Execution Map",
        user_box(432, 122, show_browser=False, show_mobile=True, label="1,000 Requests -> Port 443 (0.1)"),
        "1. Accept via epoll (0.5)",
        load_balancer_icon(432, 274, "OS Kernel & Socket Queue (0.1, 0.7)"),
        "2. Dispatch to Workers (0.2, 0.6)",
        server_cluster_icon(432, 434, "Thread Pools & Async Workers"),
        [("3. Locks (0.4)", COLORS["arrow_purple"], -46, -14), ("4. RAM (0.3)", COLORS["arrow_blue"], 58, 0), ("5. Sharding (0.7)", COLORS["arrow_green"], 50, -14)],
        [tools_box(185, 582, ["Mutex & Locks", "Concurrency (0.4)"]), cache_icon(432, 576, "Virtual Memory", "Page Cache · 0.3"), server_icon(686, 576, "Socket Workers", "Zero-Copy")],
    ),
    # 03. Networking (Relationship Map upgraded to clean Alex Xu icons; Section 4 already has exact AlgoMaster diagram!)
    "ov_03_networking_map.png": lambda: vert_4tier(
        "03. Networking — Sub-Topic Relationship Map",
        user_box(432, 122, show_browser=True, show_mobile=True, label="Client Device"),
        "1. Resolve IP (0.1)",
        dns_icon(432, 274, "DNS & Anycast (0.1)"),
        "2. TCP + TLS Handshake (0.2, 0.3)",
        load_balancer_icon(432, 434, "CDN / Load Balancer (0.4)"),
        [("3. HTTP/3 (0.5)", COLORS["arrow_purple"], -46, -14), ("4. Streams (0.6)", COLORS["arrow_blue"], 62, 0), ("5. TLS Edge (0.3)", COLORS["arrow_green"], 48, -14)],
        [server_icon(185, 576, "QUIC / HTTP3", "Low Latency"), mq_icon(432, 576, "WebSockets / SSE"), tools_box(686, 582, ["Certificates", "TLS 1.3 · HTTPS"])],
    ),
    # 05. Backend Communication Design Patterns
    "ov_05_bcp_map.png": lambda: rel_chain_3(
        "05. Backend Communication Patterns — Relationship Map",
        user_box(140, 186, show_browser=False, show_mobile=True, label="0.1–0.6 Client/Server"),
        mq_icon(430, 186, "0.7–0.9 Async & Pub/Sub"),
        tools_box(720, 186, ["0.10 Sidecar Proxy", "0.11 Outbox & Retries"]),
        "decouples via",
        "hardened by",
    ),
    "ov_05_bcp_flow.png": lambda: vert_4tier(
        "Following an Async Order Across Communication Patterns",
        user_box(432, 122, show_browser=False, show_mobile=True, label="Client Sends Request (0.1, 0.2)"),
        "1. 202 Accepted + Sidecar (0.10)",
        load_balancer_icon(432, 274, "API & Sidecar Proxy (0.8–0.10)"),
        "2. Publish via Outbox (0.7, 0.11)",
        mq_icon(432, 434, "Pub/Sub & Event Stream (0.7)"),
        [("3. Push Live (0.4)", COLORS["arrow_purple"], -48, -14), ("4. Webhook (0.6)", COLORS["arrow_blue"], 64, 0), ("5. Retry/DLQ (0.11)", COLORS["arrow_green"], 52, -14)],
        [server_icon(185, 576, "WebSocket / SSE", "Live Client Push"), server_icon(432, 576, "Webhook Callback", "Partner Notify"), tools_box(686, 582, ["Resiliency (0.11)", "Retries · Circuit Breaker"])],
    ),
    # 06. Database
    "ov_06_database_map.png": lambda: rel_chain_2(
        "06. Database — Relationship Map",
        db_icon(190, 186, "0.1 Single-Node DB", "SQL · ACID · B-Trees"),
        db_cluster_icon(680, 186, "HLD 2.3 Scaling DBs"),
        "scales outward into",
        COLORS["arrow_blue"],
    ),
    "ov_06_database_flow.png": lambda: vert_4tier(
        "Following a Write & Query Inside One Database",
        user_box(432, 122, show_browser=False, show_mobile=True, label="App Sends SQL Write (0.1)"),
        "1. Parse & Acquire Lock",
        server_icon(432, 274, "Query Planner", "ACID Transaction"),
        "2. Append WAL + Update Index",
        db_icon(432, 434, "Storage Engine (0.1)", "B-Tree + WAL"),
        [("3. Buffer Pool", COLORS["arrow_purple"], -46, -14), ("4. Flush SSD", COLORS["arrow_blue"], 50, -14)],
        [cache_icon(260, 576, "Shared Buffers", "RAM Pages"), db_cluster_icon(604, 576, "Disk Data & Indexes")],
    ),
    # 07. Security and IAM
    "ov_07_security_map.png": lambda: rel_chain_2(
        "07. Security and IAM — Relationship Map",
        tools_box(190, 186, ["0.1 AuthN & AuthZ", "OAuth2 · JWT · RBAC"]),
        server_cluster_icon(680, 186, "APIs, DBs & Cloud IAM"),
        "enforces identity on",
        COLORS["arrow_blue"],
    ),
    "ov_07_security_flow.png": lambda: vert_4tier(
        "Following an Authenticated Request (AuthN -> AuthZ)",
        user_box(432, 122, show_browser=False, show_mobile=True, label="User Signs In (0.1)"),
        "1. Issue JWT / Session",
        server_icon(432, 274, "Identity Server", "OAuth2 / OIDC"),
        "2. Verify Token & RBAC",
        load_balancer_icon(432, 434, "API Gateway (AuthZ)"),
        [("3. Allowed (200)", COLORS["arrow_green"], -48, -14), ("4. Audit Log", COLORS["arrow_blue"], 50, -14)],
        [server_cluster_icon(260, 576, "Protected Backend"), tools_box(604, 582, ["IAM & Audit (0.1)", "Least Privilege"])],
    ),
    # 08. Software Architecture & Principles
    "ov_08_arch_map.png": lambda: rel_chain_3(
        "08. Software Architecture — Relationship Map",
        tools_box(140, 186, ["0.1 Requirements", "SLAs & Constraints"]),
        server_icon(430, 186, "0.2–0.3 Principles", "SoC · Patterns"),
        server_cluster_icon(720, 186, "0.4 Architecture Styles"),
        "guides",
        "shapes",
    ),
    "ov_08_arch_flow.png": lambda: vert_4tier(
        "Following a Feature Through Architecture Layers",
        user_box(432, 122, show_browser=False, show_mobile=True, label="SLA & Requirement (0.1)"),
        "1. Apply Principles (0.2)",
        tools_box(432, 274, ["Separation of Concerns", "Low Coupling (0.2)"]),
        "2. Model & Style (0.3, 0.4)",
        server_cluster_icon(432, 434, "Modular / Service Layer"),
        [("3. Data Access", COLORS["arrow_blue"], -46, -14), ("4. Events", COLORS["arrow_green"], 48, -14)],
        [db_icon(260, 576, "Domain Storage", "Clean Boundaries"), mq_icon(604, 576, "Event-Driven Bus")],
    ),
    # 09. Frameworks, Frontend & Tech Stack
    "ov_09_frameworks_map.png": lambda: rel_chain_3(
        "09. Frameworks & Tech Stack — Relationship Map",
        server_icon(140, 186, "0.1 Backend", "Runtimes & Pools"),
        user_box(430, 186, show_browser=True, show_mobile=False, label="0.2 Frontend"),
        tools_box(720, 186, ["0.3 Tech Stack", "Trade-offs & SLA"]),
        "serves",
        "informs",
    ),
    "ov_09_frameworks_flow.png": lambda: vert_4tier(
        "Following a Request From Frontend UI to Backend Framework",
        user_box(432, 122, show_browser=True, show_mobile=False, label="Frontend Design System (0.2)"),
        "1. Render & Call API",
        cdn_icon(432, 274, "Static Edge / SPA (0.2)"),
        "2. Route to Runtime (0.1)",
        server_cluster_icon(432, 434, "Backend Framework (0.1)"),
        [("3. Async / Threads", COLORS["arrow_blue"], -50, -14), ("4. Stack Fit (0.3)", COLORS["arrow_green"], 54, -14)],
        [db_icon(260, 576, "ORM & Database", "Driver Pool"), tools_box(604, 582, ["Tech Stack (0.3)", "Team · Latency · Cost"])],
    ),
    # 10. Testing
    "ov_10_testing_map.png": lambda: rel_chain_2(
        "10. Testing — Relationship Map",
        tools_box(190, 186, ["0.1 Unit, Contract", "& Load Testing"]),
        server_cluster_icon(680, 186, "11. SDLC & 12. Cloud Prod"),
        "verifies before release",
        COLORS["arrow_green"],
    ),
    "ov_10_testing_flow.png": lambda: vert_4tier(
        "Following a Change Through Automated & Load Testing",
        user_box(432, 122, show_browser=False, show_mobile=True, label="Code Commit (0.1)"),
        "1. Fast Unit & Contract",
        tools_box(432, 274, ["Test Pyramid (0.1)", "Unit · Testcontainers"]),
        "2. Stress & Spike Load",
        load_balancer_icon(432, 434, "Load Generator (k6 · 0.1)"),
        [("3. Check p99", COLORS["arrow_blue"], -46, -14), ("4. Chaos / Canary", COLORS["arrow_green"], 54, -14)],
        [server_cluster_icon(260, 576, "Staging Under Load"), tools_box(604, 582, ["Quality Gate", "Zero Regressions"])],
    ),
    # 11. SDLC
    "ov_11_sdlc_map.png": lambda: rel_chain_3(
        "11. SDLC — Relationship Map",
        tools_box(140, 186, ["0.1–0.3 Plan", "RFCs & ADRs"]),
        server_icon(430, 186, "0.4–0.5 Build", "Git & CI/CD"),
        tools_box(720, 186, ["0.6–0.7 Operate", "Env · DevSecOps"]),
        "builds via",
        "ships safely to",
    ),
    "ov_11_sdlc_flow.png": lambda: vert_4tier(
        "Following a Code Change From RFC to Production",
        tools_box(432, 122, ["1. Plan & RFC (0.1–0.3)", "Requirements & ADR"]),
        "2. PR & Code Review (0.4)",
        server_icon(432, 274, "Git + DevSecOps", "0.4, 0.7"),
        "3. Build & CI/CD (0.5)",
        server_cluster_icon(432, 434, "CI/CD Pipeline (0.5)"),
        [("4. Canary Prod (0.6)", COLORS["arrow_green"], -54, -14), ("5. Postmortem (0.6)", COLORS["arrow_blue"], 58, -14)],
        [load_balancer_icon(260, 576, "Live Production"), tools_box(604, 582, ["Logs & Alerts", "Rollback if Broken"])],
    ),
    # 12. Cloud Computing
    "ov_12_cloud_map.png": lambda: rel_chain_3(
        "12. Cloud Computing — Relationship Map",
        server_icon(140, 186, "0.1 Linux", "Containers"),
        server_cluster_icon(430, 186, "0.2–0.3 AWS & K8s"),
        tools_box(720, 186, ["0.4 IaC & FinOps", "VPCs & Cost"]),
        "runs on",
        "governed by",
    ),
    "ov_12_cloud_flow.png": lambda: vert_4tier(
        "Following a Request Inside Production Cloud Infrastructure",
        user_box(432, 122, show_browser=True, show_mobile=True, label="Internet Traffic"),
        "1. VPC & Edge Ingress (0.4)",
        load_balancer_icon(432, 274, "Cloud ALB / VPC (0.2, 0.4)"),
        "2. Schedule Pods (0.1, 0.3)",
        server_cluster_icon(432, 434, "Kubernetes Cluster (0.3)"),
        [("3. Managed DB (0.2)", COLORS["arrow_blue"], -54, -14), ("4. IaC & FinOps (0.4)", COLORS["arrow_green"], 58, -14)],
        [db_cluster_icon(260, 576, "RDS / S3 Storage"), tools_box(604, 582, ["Terraform & FinOps", "Auto-Scale & Cost"])],
    ),
    # 13. Projects
    "ov_13_projects_map.png": lambda: rel_chain_3(
        "3. Projects — Relationship Map",
        server_icon(140, 186, "Steps 1–4", "Core MVP"),
        server_cluster_icon(430, 186, "Steps 5–9: Scale Out"),
        tools_box(720, 186, ["Steps 10–14", "DR · CI/CD · Cost"]),
        "scales into",
        "hardened by",
    ),
    "ov_13_projects_flow.png": lambda: vert_4tier(
        "Following One Product From MVP to Millions of Users",
        user_box(432, 122, show_browser=True, show_mobile=True, label="FoodTown Users (Steps 1–3)"),
        "1. Cache & Load Balance (Steps 4–5)",
        load_balancer_icon(432, 274, "LB + Redis Cache"),
        "2. Shard, Queue & K8s (Steps 6–9)",
        server_cluster_icon(432, 434, "Microservices & K8s"),
        [("3. Live Tracking (10)", COLORS["arrow_purple"], -54, -14), ("4. Payments (11)", COLORS["arrow_blue"], 66, 0), ("5. DR & Cost (12–14)", COLORS["arrow_green"], 58, -14)],
        [mq_icon(185, 576, "Real-Time Events"), db_cluster_icon(432, 576, "Sharded DBs"), tools_box(686, 582, ["DR · CI/CD · FinOps", "Coverage Matrix"])],
    ),
}


async def render_all():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for fname, fn in SPECS_PNG.items():
            svg, w, h = fn()
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            await page.set_content(f"<html><body style='margin:0;background:#fff;'>{svg}</body></html>")
            await page.locator("svg").screenshot(path=str(OUT_DIR / fname))
            await page.close()
            print(f"Rendered {fname} ({w}x{h})", flush=True)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(render_all())
    subprocess.run("git add engine/scripts/cache/alex_xu_diagrams/ov_*.png", shell=True, check=True)
    subprocess.run('git commit -m "Render Alex Xu icon diagrams for all folder Overviews"', shell=True)
    subprocess.run("git push origin main", shell=True)
    print("[Done] Rendered & pushed all Overview PNGs")
