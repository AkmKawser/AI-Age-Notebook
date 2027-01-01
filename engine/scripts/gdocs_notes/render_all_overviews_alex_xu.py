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

SCRIPTS_DIR = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    bridge_badge,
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
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

OUT_DIR = SCRIPTS_DIR / "cache" / "alex_xu_diagrams"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams"


def rel_chain_2(
    title: str,
    left_svg: str,
    right_svg: str,
    lbl: str,
    col: str,
    bridge_in: tuple[str, str] | None = None,
    bridge_out: tuple[str, str] | None = None,
) -> tuple[str, int, int]:
    w, h = 864, 380
    parts = [
        tier_box(24, 48, 816, 210, ""),
        left_svg,
        arrow(290, 155, 574, 155, lbl, col, step=1),
        right_svg,
    ]
    if bridge_in:
        parts.append(bridge_badge(216, 322, "in", bridge_in[0], bridge_in[1], w=250, h=58))
        parts.append(arrow(216, 290, 216, 232, "powers", "#0284C7", dashed=True, label_dx=36, label_dy=0))
    if bridge_out:
        parts.append(bridge_badge(648, 322, "out", bridge_out[0], bridge_out[1], w=250, h=58))
        parts.append(arrow(648, 232, 648, 290, "feeds", "#7C3AED", dashed=True, label_dx=32, label_dy=0))
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def rel_chain_3(
    title: str,
    n1: str,
    n2: str,
    n3: str,
    l1: str,
    l2: str,
    bridge_in: tuple[str, str] | None = None,
    bridge_out: tuple[str, str] | None = None,
) -> tuple[str, int, int]:
    w, h = 864, 380
    parts = [
        tier_box(24, 48, 816, 210, ""),
        n1,
        arrow(205, 155, 365, 155, l1, COLORS["arrow_blue"], step=1),
        n2,
        arrow(495, 155, 655, 155, l2, COLORS["arrow_green"], step=2),
        n3,
    ]
    if bridge_in:
        parts.append(bridge_badge(216, 322, "in", bridge_in[0], bridge_in[1], w=250, h=58))
        parts.append(arrow(216, 290, 216, 232, "powers", "#0284C7", dashed=True, label_dx=36, label_dy=0))
    if bridge_out:
        parts.append(bridge_badge(648, 322, "out", bridge_out[0], bridge_out[1], w=250, h=58))
        parts.append(arrow(648, 232, 648, 290, "feeds", "#7C3AED", dashed=True, label_dx=32, label_dy=0))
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
    bridge_in: tuple[str, str] | None = None,
    bridge_out: tuple[str, str] | None = None,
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
    if bridge_in:
        parts.append(bridge_badge(132, 274, "in", bridge_in[0], bridge_in[1], w=178, h=58))
        parts.append(arrow(226, 274, 368, 274, "enables", "#0284C7", dashed=True, label_dy=-10))
    if bridge_out:
        parts.append(bridge_badge(732, 274, "out", bridge_out[0], bridge_out[1], w=178, h=58))
        parts.append(arrow(496, 274, 638, 274, "feeds", "#7C3AED", dashed=True, label_dy=-10))
    xs = [185, 432, 686] if len(branches) == 3 else [260, 604]
    sx_list = [368, 432, 496] if len(branches) == 3 else [382, 482]
    for (lbl, col, dx, dy), sx, tx in zip(branches, sx_list, xs):
        parts.append(arrow(sx, 504, tx, 534, lbl, col, label_dx=dx, label_dy=dy))
    parts.extend(r4_svgs)
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def hld_global_map() -> tuple[str, int, int]:
    w, h = 960, 640
    def layer_hdr(y: float, text: str) -> str:
        return (
            f'<text x="44" y="{y}" font-family=\'-apple-system, "Segoe UI", Helvetica, Arial, sans-serif\' '
            f'font-size="13" font-weight="800" fill="#475569">{text}</text>'
        )

    parts = [
        tier_box(24, 54, 912, 146, ""),
        layer_hdr(74, "LAYER 1 — CORE MACHINE & NETWORK FOUNDATIONS (01–03)"),
        db_icon(140, 122, "01. Data", "Encoding · Bytes"),
        arrow(205, 122, 405, 122, "stored & served by", COLORS["arrow_blue"]),
        server_icon(480, 122, "02. OS", "Threads · epoll · RAM"),
        arrow(545, 122, 745, 122, "opens sockets over", COLORS["arrow_green"]),
        dns_icon(820, 122, "03. Net"),

        tier_box(24, 214, 912, 142, ""),
        layer_hdr(236, "LAYER 2 — CONTRACTS, MESSAGING & SECURITY (04, 05, 07)"),
        load_balancer_icon(140, 290, "04. API"),
        arrow(205, 290, 405, 290, "async & events", COLORS["arrow_purple"]),
        mq_icon(480, 290, "05. Backend Comm."),
        arrow(545, 290, 745, 290, "AuthN / AuthZ", COLORS["arrow_blue"]),
        tools_box(820, 290, ["TLS · JWT · RBAC"], title="07. Security & IAM"),

        tier_box(24, 374, 912, 142, ""),
        layer_hdr(396, "LAYER 3 — PERSISTENCE, ARCHITECTURE & DELIVERY (06, 08–12)"),
        db_cluster_icon(140, 450, "06. Database"),
        arrow(210, 450, 395, 450, "modeled by", COLORS["arrow_slate"]),
        server_cluster_icon(480, 450, "08. Arch & 09. Stack"),
        arrow(560, 450, 735, 450, "verified & shipped", COLORS["arrow_green"]),
        tools_box(820, 450, ["10. Test · 11. SDLC", "12. CI/CD · 13. DevOps", "14. Cloud / K8s"], title="Delivery & Ops"),

        arrow(480, 196, 480, 224, "", COLORS["arrow_blue"], dashed=True),
        arrow(480, 356, 480, 384, "", COLORS["arrow_purple"], dashed=True),
        arrow(480, 516, 480, 546, "converges into", COLORS["arrow_green"], step=1, label_dx=62, label_dy=0),

        tier_box(160, 548, 640, 78, ""),
        service_box(320, 587, "2. HLD (9 Pillars)\nDistributed Scale", w=210, h=54),
        arrow(435, 587, 545, 587, "applied in", COLORS["arrow_green"]),
        tools_box(645, 587, ["FoodTown · TinyLink"], title="3. Projects"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="System-Wide Cross-Topic Map (All 12 Fundamentals → HLD → Projects)"), w, h


SPECS_PNG = {
    # 01. Data
    "ov_01_data_map.png": lambda: rel_chain_2(
        "01. Data — Relationship Map & Cross-Topic Bridges",
        user_box(190, 155, show_browser=False, show_mobile=True, label="0.1 Data Flow & Storage"),
        db_cluster_icon(680, 155, "0.2 Serialization & Compression"),
        "encodes & shrinks via",
        COLORS["arrow_blue"],
        bridge_in=("App Payloads", "JSON · Media · Events"),
        bridge_out=("04. API · 06. Database", "Wire Format · WAL Pages"),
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
        bridge_in=("01. Data", "Bytes · Buffers · Files"),
        bridge_out=("03. Networking · 09. Stack", "Sockets · Thread Pools"),
    ),
    # 03. Networking (Relationship Map upgraded to clean Alex Xu icons; Section 4 already has exact AlgoMaster diagram!)
    "ov_03_networking_map.png": lambda: vert_4tier(
        "03. Networking — Relationship Map & Cross-Topic Bridges",
        user_box(432, 122, show_browser=True, show_mobile=True, label="Client Device"),
        "1. Resolve IP (0.18)",
        dns_icon(432, 274, "DNS", "Anycast · 0.18, 0.24"),
        "2. TCP + TLS Handshake (0.15, 0.20)",
        load_balancer_icon(432, 434, "CDN / Load Balancer (0.23, 0.24)"),
        [("3. HTTP/3 (0.28)", COLORS["arrow_purple"], -46, -14), ("4. Streams (0.21)", COLORS["arrow_blue"], 62, 0), ("5. TLS Edge (0.20)", COLORS["arrow_green"], 48, -14)],
        [server_icon(185, 576, "QUIC / HTTP3", "Low Latency"), mq_icon(432, 576, "WebSockets / SSE"), tools_box(686, 582, ["Certificates", "TLS 1.3 · HTTPS"])],
        bridge_in=("02. Operating Systems", "Sockets · epoll · Kernel"),
        bridge_out=("04. API · 07. Security", "HTTPS · LB · mTLS"),
    ),
    # 04. API
    "ov_04_api_map.png": lambda: rel_chain_3(
        "04. API — Relationship Map & Cross-Topic Bridges",
        tools_box(140, 155, ["0.1–0.2 Collections", "& Async APIs"]),
        server_icon(430, 155, "0.3–0.4 REST, GraphQL", "& DTOs"),
        load_balancer_icon(720, 155, "0.5 API Gateway"),
        "shaped by",
        "protected by",
        bridge_in=("03. Networking", "DNS · TCP · TLS · LB"),
        bridge_out=("05. BCP & 07. Security", "Events · AuthN / AuthZ"),
    ),
    # 05. Backend Communication Design Patterns
    "ov_05_bcp_map.png": lambda: rel_chain_3(
        "05. Backend Comm. Patterns — Relationship & Bridges",
        user_box(140, 155, show_browser=False, show_mobile=True, label="0.1–0.6 Client/Server"),
        mq_icon(430, 155, "0.7–0.9 Async & Pub/Sub"),
        tools_box(720, 155, ["0.10 Sidecar Proxy", "0.11 Outbox & Retries"]),
        "decouples via",
        "hardened by",
        bridge_in=("02. OS · 04. API", "epoll · HTTP · Contracts"),
        bridge_out=("06. DB · 2.5 HLD Queues", "Outbox · Kafka · Streams"),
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
        "06. Database — Relationship Map & Cross-Topic Bridges",
        db_icon(190, 155, "0.1 Single-Node DB", "SQL · ACID · B-Trees"),
        db_cluster_icon(680, 155, "2.3 HLD Scaling DBs"),
        "scales outward into",
        COLORS["arrow_blue"],
        bridge_in=("01. Data · 02. OS", "Encoding · Page Cache · SSD"),
        bridge_out=("2.3 HLD · 2.4 Caching", "Sharding · Replicas · Redis"),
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
        "07. Security & IAM — Relationship Map & Cross-Topic Bridges",
        tools_box(190, 155, ["0.1 AuthN & AuthZ", "OAuth2 · JWT · RBAC"]),
        server_cluster_icon(680, 155, "APIs, DBs & Cloud IAM"),
        "enforces identity on",
        COLORS["arrow_blue"],
        bridge_in=("03. Networking · 04. API", "TLS · Gateway · Tokens"),
        bridge_out=("11. SDLC · 12. Cloud", "DevSecOps · Least Privilege"),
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
        "08. Software Architecture — Relationship & Bridges",
        tools_box(140, 155, ["0.1 Requirements", "SLAs & Constraints"]),
        server_icon(430, 155, "0.2–0.3 Principles", "SoC · Patterns"),
        server_cluster_icon(720, 155, "0.4 Architecture Styles"),
        "guides",
        "shapes",
        bridge_in=("04. API · 05. BCP", "Contracts · Event Boundaries"),
        bridge_out=("09. Stack · 2.1 HLD", "Services · Distributed Scale"),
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
        "09. Frameworks & Tech Stack — Relationship & Bridges",
        server_icon(140, 155, "0.1 Backend", "Runtimes & Pools"),
        user_box(430, 155, show_browser=True, show_mobile=False, label="0.2 Frontend"),
        tools_box(720, 155, ["0.3 Tech Stack", "Trade-offs & SLA"]),
        "serves",
        "informs",
        bridge_in=("02. OS · 08. Architecture", "Event Loops · Clean Modules"),
        bridge_out=("10. Testing · 3. Projects", "App Code · MVP Build"),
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
        "10. Testing — Relationship Map & Cross-Topic Bridges",
        tools_box(190, 155, ["0.1 Unit, Contract", "& Load Testing"]),
        server_cluster_icon(680, 155, "11. SDLC & 12. Cloud Prod"),
        "verifies before release",
        COLORS["arrow_green"],
        bridge_in=("04. API · 09. Frameworks", "Contracts · App Services"),
        bridge_out=("11. SDLC · 2.6 HLD", "CI Gates · Chaos Resilience"),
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
    # 11. SDLC (Pure Lifecycle Phases & Models: 0.1–0.2)
    "ov_11_sdlc_map.png": lambda: rel_chain_2(
        "11. SDLC — Relationship Map & Cross-Topic Bridges",
        tools_box(190, 155, ["0.1 Core Phases", "Plan · Build · Ship"]),
        tools_box(680, 155, ["0.2 SDLC Models", "Agile · Scrum · Waterfall"]),
        "structured by",
        COLORS["arrow_blue"],
        bridge_in=("08. Architecture", "Requirements · RFCs · ADRs"),
        bridge_out=("12. CI/CD & Deployment", "Code · Build · Release"),
    ),
    "ov_11_sdlc_flow.png": lambda: vert_4tier(
        "Following a Feature Through SDLC Phases & Agile Loops",
        tools_box(432, 122, ["1. Core Phases (0.1)", "Plan · Design · Build · Test"]),
        "2. Pick Lifecycle Model (0.2)",
        server_icon(432, 274, "Waterfall vs. Agile", "0.2 Methodologies"),
        "3. Iterate in Sprints (0.2)",
        server_cluster_icon(432, 434, "Scrum / Kanban Cadence"),
        [("4. Retro & Metrics", COLORS["arrow_green"], -54, -14), ("5. Handoff to CI/CD", COLORS["arrow_blue"], 58, -14)],
        [tools_box(260, 582, ["Sprint Review", "Continuous Feedback"]), tools_box(604, 582, ["12. CI/CD Pipeline", "Automated Delivery"])],
    ),
    # 12. CI/CD & Deployment
    "ov_12_cicd_map.png": lambda: rel_chain_3(
        "12. CI/CD & Deployment — Relationship & Bridges",
        tools_box(140, 155, ["0.1 Version Control", "Git · PR Review"]),
        server_icon(430, 155, "0.2 CI Pipelines", "Build · Test · Artifact"),
        load_balancer_icon(720, 155, "0.3–0.4 CD & Env"),
        "triggers",
        "deploys via",
        bridge_in=("10. Testing · 11. SDLC", "Test Gates · Agile Sprints"),
        bridge_out=("13. DevOps · 14. Cloud", "IaC · Canary · Prod"),
    ),
    "ov_12_cicd_flow.png": lambda: vert_4tier(
        "Following a Commit From Git PR to Canary Production",
        user_box(432, 122, show_browser=False, show_mobile=True, label="Developer Opens PR (0.1)"),
        "1. Automated CI Gates (0.2)",
        server_icon(432, 274, "CI Build & Tests (0.2)", "Immutable Artifact"),
        "2. Promote to Staging (0.4)",
        server_cluster_icon(432, 434, "Env Parity & Config (0.4)"),
        [("3. Canary 5% (0.3)", COLORS["arrow_green"], -54, -14), ("4. Auto-Rollback (0.3)", COLORS["arrow_blue"], 58, -14)],
        [load_balancer_icon(260, 576, "Blue/Green & Canary"), tools_box(604, 582, ["Feature Flags", "Instant Revert"])],
    ),
    # 13. DevOps & SRE
    "ov_13_devops_map.png": lambda: rel_chain_3(
        "13. DevOps & SRE — Relationship & Bridges",
        server_icon(140, 155, "0.1–0.2 Automation", "Linux · IaC · Ansible"),
        tools_box(430, 155, ["0.3 DevSecOps", "Secrets · SAST · SBOM"]),
        tools_box(720, 155, ["0.4 SRE & Telemetry", "SLO · Alerts · Postmortem"]),
        "secured by",
        "monitored via",
        bridge_in=("12. CI/CD & Deployment", "Pipelines · Releases"),
        bridge_out=("14. Cloud · 2.7 HLD", "K8s · Observability"),
    ),
    "ov_13_devops_flow.png": lambda: vert_4tier(
        "Following an Infra Change & Incident Through DevOps & SRE",
        tools_box(432, 122, ["1. IaC & Automation (0.1, 0.2)", "Terraform · Ansible"]),
        "2. Security & Secrets Gate (0.3)",
        tools_box(432, 274, ["DevSecOps & Vault (0.3)", "SAST · Signed Images"]),
        "3. Apply & Observe (0.4)",
        server_cluster_icon(432, 434, "Live Infra & Telemetry (0.4)"),
        [("4. SLO Burn Alert", COLORS["arrow_purple"], -54, -14), ("5. Postmortem (0.4)", COLORS["arrow_green"], 58, -14)],
        [tools_box(260, 582, ["Logs · Metrics · Traces", "Error Budgets"]), tools_box(604, 582, ["Blameless Review", "Prevent Recurrence"])],
    ),
    # 14. Cloud Computing
    "ov_12_cloud_map.png": lambda: rel_chain_3(
        "14. Cloud Computing — Relationship Map & Bridges",
        server_icon(140, 155, "0.1 Linux", "Containers"),
        server_cluster_icon(430, 155, "0.2–0.3 AWS & K8s"),
        tools_box(720, 155, ["0.4–0.5 IaC, FinOps", "& Domain/Hosting"]),
        "runs on",
        "governed by",
        bridge_in=("12. CI/CD · 13. DevOps", "Pipelines · IaC · SRE"),
        bridge_out=("2.2–2.7 HLD · 3. Projects", "Multi-AZ · K8s · FinOps"),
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
        "3. Projects — Relationship Map & Cross-Topic Bridges",
        server_icon(140, 155, "Steps 1–4", "Core MVP"),
        server_cluster_icon(430, 155, "Steps 5–9: Scale Out"),
        tools_box(720, 155, ["Steps 10–14", "DR · CI/CD · Cost"]),
        "scales into",
        "hardened by",
        bridge_in=("1. Fundamentals · 2. HLD", "All 12 Pillars + 9 HLD"),
        bridge_out=("Interview Mastery", "End-to-End Blueprints"),
    ),
    # Tier 2: Global System-Wide Cross-Topic Map (for 0.0 HLD - Overview)
    "ov_hld_global_map.png": hld_global_map,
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
            trim(OUT_DIR / fname)
            await page.close()
            print(f"Rendered {fname} ({w}x{h})", flush=True)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(render_all())
    subprocess.run("git add engine/scripts/cache/alex_xu_diagrams/ov_*.png", shell=True, check=True)
    subprocess.run('git commit -m "Render Alex Xu icon diagrams for all folder Overviews"', shell=True)
    subprocess.run("git push origin main", shell=True)
    print("[Done] Rendered & pushed all Overview PNGs")
