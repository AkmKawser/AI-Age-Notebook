"""Generate 13 Alex Xu style Relationship Map diagrams (1080x560) for all 12 Fundamentals
0.0 <Folder Name> - Overview docs + 0.0 Projects - Overview.
"""

import asyncio
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import COLORS, arrow, render_alex_xu_specs, service_box, tier_box, wrap_svg

OUT_DIR = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts\cache\alex_xu_diagrams")

BLUE_FILL, BLUE_STROKE = "#EFF6FF", COLORS["db_stroke"]
TEAL_FILL, TEAL_STROKE = COLORS["user_fill"], COLORS["user_stroke"]
PURP_FILL, PURP_STROKE = COLORS["tools_fill"], COLORS["tools_stroke"]


def make_chain_map(filename_title: str, banner: str, nodes: list[tuple[int, int, str, int, int, str, str]], edges: list[tuple[int, int, int, int, str, str, int, int]]):
    w, h = 1080, 560
    parts = [tier_box(30, 75, 1020, 455, banner)]
    for x, y, lbl, bw, bh, fill, stroke in nodes:
        parts.append(service_box(x, y, lbl, bw, bh, fill, stroke))
    for x1, y1, x2, y2, lbl, col, dx, dy in edges:
        parts.append(arrow(x1, y1, x2, y2, lbl, col, label_dx=dx, label_dy=dy))
    return wrap_svg("\n".join(parts), w, h, title=filename_title), w, h


def fig_ov_01_data():
    return make_chain_map(
        "01. Data — Sub-Topic Relationship Map",
        "Data Pillar Dependency Flow (0.1 -> 0.2)",
        [
            (290, 290, "0.1 Data Flow & Storage\nMental Model\n(Requests, Payload, Disk & DB)", 320, 110, BLUE_FILL, BLUE_STROKE),
            (790, 290, "0.2 Data Serialization,\nEncoding & Compression\n(JSON, Protobuf, gzip, zstd)", 320, 110, TEAL_FILL, TEAL_STROKE),
        ],
        [
            (450, 290, 630, 290, "encodes & shrinks payloads via", COLORS["arrow_blue"], 0, -18),
        ],
    )


def fig_ov_02_os():
    return make_chain_map(
        "02. Operating Systems — Sub-Topic Relationship Map",
        "Operating Systems & Server Dependency Flow (0.1 -> 0.7)",
        [
            (180, 155, "0.1 What Is a Server?\n(Hardware, Kernel, Ports)", 230, 72, BLUE_FILL, BLUE_STROKE),
            (540, 155, "0.2 Processes & Threads\n(PIDs, Context Switching)", 230, 72, TEAL_FILL, TEAL_STROKE),
            (900, 155, "0.3 Virtual Memory &\nPage Cache (Zero-Copy)", 230, 72, PURP_FILL, PURP_STROKE),
            (250, 300, "0.4 Concurrency, Locks,\nMutexes & Deadlocks", 250, 72, BLUE_FILL, BLUE_STROKE),
            (560, 300, "0.5 Blocking vs Non-Blocking\nI/O, epoll & Event Loops", 260, 72, TEAL_FILL, TEAL_STROKE),
            (870, 300, "0.6 Thread Pools & Server\nCapacity Limits", 240, 72, PURP_FILL, PURP_STROKE),
            (540, 445, "0.7 Backend Socket Execution Patterns\n(Listener, Acceptor, Reader & Socket Sharding)", 440, 72, TEAL_FILL, TEAL_STROKE),
        ],
        [
            (295, 155, 425, 155, "runs programs as", COLORS["arrow_blue"], 0, -14),
            (655, 155, 785, 155, "isolates RAM via", COLORS["arrow_purple"], 0, -14),
            (470, 191, 290, 264, "shares heap needing", COLORS["arrow_blue"], -45, -4),
            (545, 191, 560, 264, "avoids blocking via", COLORS["arrow_green"], 48, 0),
            (690, 300, 750, 300, "feeds", COLORS["arrow_purple"], 0, -14),
            (560, 336, 540, 409, "scales connections using", COLORS["arrow_green"], 68, 0),
        ],
    )


def fig_ov_03_networking():
    return make_chain_map(
        "03. Networking — Sub-Topic Relationship Map",
        "Networking Stack Dependency Flow (0.1 -> 0.6)",
        [
            (180, 165, "0.1 Networking & DNS\n(IP, Anycast, Resolution)", 230, 74, BLUE_FILL, BLUE_STROKE),
            (540, 165, "0.2 TCP, UDP, Sockets\n& Kernel Queues", 230, 74, TEAL_FILL, TEAL_STROKE),
            (900, 165, "0.3 TLS, HTTPS &\nCertificates", 230, 74, PURP_FILL, PURP_STROKE),
            (240, 370, "0.4 Proxies, Load\nBalancing & Routing", 240, 74, BLUE_FILL, BLUE_STROKE),
            (560, 370, "0.5 Network Performance\n& HTTP/3 (QUIC)", 240, 74, TEAL_FILL, TEAL_STROKE),
            (880, 370, "0.6 Real-Time & Streaming\n(WebSockets, SSE, gRPC)", 240, 74, PURP_FILL, PURP_STROKE),
        ],
        [
            (295, 165, 425, 165, "resolves IP for", COLORS["arrow_blue"], 0, -14),
            (655, 165, 785, 165, "secures socket via", COLORS["arrow_purple"], 0, -14),
            (840, 202, 290, 333, "routes traffic through", COLORS["arrow_blue"], -60, -8),
            (360, 370, 440, 370, "optimizes", COLORS["arrow_green"], 0, -14),
            (680, 370, 760, 370, "enables", COLORS["arrow_purple"], 0, -14),
        ],
    )


def fig_ov_04_api():
    return make_chain_map(
        "04. API — Sub-Topic Relationship Map",
        "API Pillar Dependency Flow (0.1 -> 0.5)",
        [
            (190, 165, "0.1 API Collection\n(Core Mental Model)", 240, 74, BLUE_FILL, BLUE_STROKE),
            (540, 165, "0.2 API Outline &\nOverview Patterns", 240, 74, TEAL_FILL, TEAL_STROKE),
            (890, 165, "0.3 How to Design API\n(Contracts & Versioning)", 240, 74, PURP_FILL, PURP_STROKE),
            (360, 375, "0.4 REST API\n(Resources, Verbs, Status)", 260, 74, BLUE_FILL, BLUE_STROKE),
            (740, 375, "0.5 Security, Governance\n& Observability", 260, 74, TEAL_FILL, TEAL_STROKE),
        ],
        [
            (310, 165, 420, 165, "organizes", COLORS["arrow_blue"], 0, -14),
            (660, 165, 770, 165, "guides", COLORS["arrow_purple"], 0, -14),
            (820, 202, 430, 338, "implements standard", COLORS["arrow_blue"], -55, -6),
            (490, 375, 610, 375, "hardens & monitors", COLORS["arrow_green"], 0, -14),
        ],
    )


def fig_ov_05_bcp():
    return make_chain_map(
        "05. Backend Communication Design Patterns — Relationship Map",
        "Backend Communication Patterns Dependency Flow (0.1 -> 0.11)",
        [
            (190, 145, "0.1 Request-Response\n& 0.2 Sync vs Async", 250, 70, BLUE_FILL, BLUE_STROKE),
            (540, 145, "0.3 Short/Long Polling,\n0.4 Push & 0.5 SSE", 250, 70, TEAL_FILL, TEAL_STROKE),
            (890, 145, "0.6 Webhooks\n(Reverse APIs)", 230, 70, PURP_FILL, PURP_STROKE),
            (230, 300, "0.7 Pub/Sub & Event\nStreaming (Kafka)", 250, 70, BLUE_FILL, BLUE_STROKE),
            (560, 300, "0.8 Multiplexing (HTTP/2)\n& 0.9 Stateful/Stateless", 270, 70, TEAL_FILL, TEAL_STROKE),
            (880, 300, "0.10 Sidecar Pattern\n(Proxy Decoupling)", 230, 70, PURP_FILL, PURP_STROKE),
            (540, 445, "0.11 Distributed Messaging & Resiliency\n(ECST, Transactional Outbox, Retries & Circuit Breaker)", 480, 72, TEAL_FILL, TEAL_STROKE),
        ],
        [
            (315, 145, 415, 145, "evolves to", COLORS["arrow_blue"], 0, -14),
            (665, 145, 775, 145, "callbacks via", COLORS["arrow_purple"], 0, -14),
            (210, 180, 230, 265, "decouples via", COLORS["arrow_blue"], -45, 0),
            (355, 300, 425, 300, "scales over", COLORS["arrow_green"], 0, -14),
            (695, 300, 765, 300, "offloads via", COLORS["arrow_purple"], 0, -14),
            (560, 335, 540, 409, "hardened by", COLORS["arrow_green"], 48, 0),
        ],
    )


def fig_ov_06_database():
    return make_chain_map(
        "06. Database — Sub-Topic Relationship Map",
        "Database Pillar Dependency Flow (0.1 -> Future Distributed DBs)",
        [
            (290, 290, "0.1 Single-Node Database\nFundamentals (SQL & ACID)\n(Tables, B-Trees, WAL, Locks)", 330, 110, BLUE_FILL, BLUE_STROKE),
            (790, 290, "Bridge to HLD 2.3\nScaling Databases\n(Replication, Sharding, NoSQL)", 330, 110, TEAL_FILL, TEAL_STROKE),
        ],
        [
            (455, 290, 625, 290, "scales outward into", COLORS["arrow_blue"], 0, -18),
        ],
    )


def fig_ov_07_security():
    return make_chain_map(
        "07. Security and IAM — Sub-Topic Relationship Map",
        "Security & IAM Pillar Flow (0.1 Foundations -> Production Hardening)",
        [
            (250, 290, "0.1 Authentication, Authorization\n& IAM (AuthN, AuthZ, RBAC,\nOAuth2, JWT, Passwords)", 340, 115, BLUE_FILL, BLUE_STROKE),
            (780, 290, "Applied Across All Layers\n(TLS 03, API Gateways 04,\nSDLC DevSecOps 11, Cloud 12)", 340, 115, TEAL_FILL, TEAL_STROKE),
        ],
        [
            (420, 290, 610, 290, "enforces identity across", COLORS["arrow_blue"], 0, -18),
        ],
    )


def fig_ov_08_arch():
    return make_chain_map(
        "08. Software Architecture & Principles — Relationship Map",
        "Software Architecture & Principles Flow (0.1 -> 0.4)",
        [
            (190, 165, "0.1 System Requirements\n& SLA Thinking", 240, 74, BLUE_FILL, BLUE_STROKE),
            (540, 165, "0.2 Software Principles\n(SoC, Coupling/Cohesion)", 250, 74, TEAL_FILL, TEAL_STROKE),
            (890, 165, "0.3 Software Architecture\n& Modeling (Patterns)", 240, 74, PURP_FILL, PURP_STROKE),
            (540, 380, "0.4 Architecture Styles\n(Monolith, Modular, Microservices, Event-Driven)", 460, 76, BLUE_FILL, BLUE_STROKE),
        ],
        [
            (310, 165, 415, 165, "constrains", COLORS["arrow_blue"], 0, -14),
            (665, 165, 770, 165, "shapes", COLORS["arrow_purple"], 0, -14),
            (540, 202, 540, 342, "determines macro style", COLORS["arrow_green"], 75, 0),
        ],
    )


def fig_ov_09_frameworks():
    return make_chain_map(
        "09. Frameworks, Frontend & Tech Stack — Relationship Map",
        "Frameworks, Frontend & Tech Stack Flow (0.1 -> 0.3)",
        [
            (200, 290, "0.1 Science of Backend\nLanguage Frameworks\n(Threads, Async, Runtimes)", 250, 95, BLUE_FILL, BLUE_STROKE),
            (540, 290, "0.2 Frontend & Design\nSystem Fundamentals\n(Rendering, State, UI)", 250, 95, TEAL_FILL, TEAL_STROKE),
            (880, 290, "0.3 Technology Stack\nSelection\n(Trade-offs, Team, SLA)", 250, 95, PURP_FILL, PURP_STROKE),
        ],
        [
            (325, 290, 415, 290, "pairs with", COLORS["arrow_blue"], 0, -16),
            (665, 290, 755, 290, "informs", COLORS["arrow_purple"], 0, -16),
        ],
    )


def fig_ov_10_testing():
    return make_chain_map(
        "10. Testing — Sub-Topic Relationship Map",
        "Testing & Load Testing Flow (0.1 -> Production Readiness)",
        [
            (280, 290, "0.1 Testing & Load Testing\nfor Backend Systems\n(Unit, Integration, Contract, k6)", 340, 110, BLUE_FILL, BLUE_STROKE),
            (790, 290, "CI/CD Gate & Capacity Proof\n(Feeds 11. SDLC Pipelines &\n12. Cloud Auto-Scaling)", 340, 110, TEAL_FILL, TEAL_STROKE),
        ],
        [
            (450, 290, 620, 290, "verifies before release", COLORS["arrow_blue"], 0, -18),
        ],
    )


def fig_ov_11_sdlc():
    return make_chain_map(
        "11. SDLC — Sub-Topic Relationship Map",
        "SDLC Delivery Pipeline Flow (0.1 -> 0.7)",
        [
            (180, 155, "0.1 SDLC Overview &\n0.2 Models (Agile/DevOps)", 240, 72, BLUE_FILL, BLUE_STROKE),
            (540, 155, "0.3 Requirements,\nRFCs & ADRs", 230, 72, TEAL_FILL, TEAL_STROKE),
            (900, 155, "0.4 Version Control\n& Code Review (Git)", 230, 72, PURP_FILL, PURP_STROKE),
            (260, 365, "0.5 Build, CI/CD &\nRelease Management", 250, 74, BLUE_FILL, BLUE_STROKE),
            (580, 365, "0.6 Environments, Config\n& Postmortems", 250, 74, TEAL_FILL, TEAL_STROKE),
            (890, 365, "0.7 SDLC Security\n(DevSecOps)", 230, 74, PURP_FILL, PURP_STROKE),
        ],
        [
            (300, 155, 425, 155, "defines", COLORS["arrow_blue"], 0, -14),
            (655, 155, 785, 155, "implemented via", COLORS["arrow_purple"], 0, -14),
            (840, 191, 310, 328, "triggers", COLORS["arrow_blue"], -55, -8),
            (385, 365, 455, 365, "deploys to", COLORS["arrow_green"], 0, -14),
            (705, 365, 775, 365, "hardened by", COLORS["arrow_purple"], 0, -14),
        ],
    )


def fig_ov_12_cloud():
    return make_chain_map(
        "12. Cloud Computing — Sub-Topic Relationship Map",
        "Cloud Computing Dependency Flow (0.1 -> 0.4 -> 2. HLD)",
        [
            (180, 165, "0.1 Linux, Containers\n& Cloud Basics", 230, 74, BLUE_FILL, BLUE_STROKE),
            (540, 165, "0.2 AWS Core Services\n& Cloud Provider Map", 240, 74, TEAL_FILL, TEAL_STROKE),
            (900, 165, "0.3 Containers & K8s\nOrchestration", 230, 74, PURP_FILL, PURP_STROKE),
            (540, 380, "0.4 Cloud Fundamentals, IaC & FinOps\n(VPCs, Terraform, Cost Control -> Bridge to HLD)", 440, 76, BLUE_FILL, BLUE_STROKE),
        ],
        [
            (295, 165, 420, 165, "runs on", COLORS["arrow_blue"], 0, -14),
            (660, 165, 785, 165, "orchestrated by", COLORS["arrow_purple"], 0, -14),
            (540, 202, 540, 342, "automated & governed by", COLORS["arrow_green"], 82, 0),
        ],
    )


def fig_ov_13_projects():
    return make_chain_map(
        "3. Projects — Sub-Topic Relationship Map",
        "Hands-On System Design Progression (Project 1 FoodTown: Steps 1 -> 14)",
        [
            (200, 175, "Steps 1-4: Core App\n(Problem, Internet, Auth,\nIndexes & Caching)", 260, 88, BLUE_FILL, BLUE_STROKE),
            (540, 175, "Steps 5-9: Scale Out\n(Load Balancers, Sharding,\nQueues, K8s, CDN/Search)", 260, 88, TEAL_FILL, TEAL_STROKE),
            (880, 175, "Steps 10-14: Production\n(Tracking, Payments, DR,\nCI/CD, FinOps & Review)", 260, 88, PURP_FILL, PURP_STROKE),
            (540, 395, "Project Coverage Matrix & Next Projects\n(Maps Every Fundamentals & HLD Topic to Real Systems)", 480, 76, BLUE_FILL, BLUE_STROKE),
        ],
        [
            (330, 175, 410, 175, "scales into", COLORS["arrow_blue"], 0, -14),
            (670, 175, 750, 175, "hardened by", COLORS["arrow_purple"], 0, -14),
            (540, 219, 540, 357, "verified against", COLORS["arrow_green"], 62, 0),
        ],
    )


SPECS = [
    ("ov_01_data_map.png", fig_ov_01_data),
    ("ov_02_os_map.png", fig_ov_02_os),
    ("ov_03_networking_map.png", fig_ov_03_networking),
    ("ov_04_api_map.png", fig_ov_04_api),
    ("ov_05_bcp_map.png", fig_ov_05_bcp),
    ("ov_06_database_map.png", fig_ov_06_database),
    ("ov_07_security_map.png", fig_ov_07_security),
    ("ov_08_arch_map.png", fig_ov_08_arch),
    ("ov_09_frameworks_map.png", fig_ov_09_frameworks),
    ("ov_10_testing_map.png", fig_ov_10_testing),
    ("ov_11_sdlc_map.png", fig_ov_11_sdlc),
    ("ov_12_cloud_map.png", fig_ov_12_cloud),
    ("ov_13_projects_map.png", fig_ov_13_projects),
]

if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    asyncio.run(render_alex_xu_specs([(name, fn()) for name, fn in SPECS], OUT_DIR))
    print(f"[Done] Rendered {len(SPECS)} overview relationship map PNGs to {OUT_DIR}")
