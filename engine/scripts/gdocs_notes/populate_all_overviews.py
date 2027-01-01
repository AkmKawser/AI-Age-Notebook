"""Populate all 13 folder Overview Google Docs (12 Fundamentals + Projects) per Rule 97:
ONLY:
1. Sub-Topic Overview & Directory (648pt table with clickable links to every doc in that folder)
2. Relationship Map (centered 500x259pt Alex Xu PNG + caption + How to read Diagram 1 #E0F2FE)
3. Relationship Map Explanation (11pt)

Preserves existing content-rich docs in Data (0.1), API (0.1b), and Security (0.1) by renaming
them and creating fresh 0.0 Overview docs before populating.
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams"
MASTER_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
MASTER_TAB_ID = "t.avot8g27g9t9"

# (folder_name, folder_id, ov_doc_id_or_None, png_name, intro, how_to_read, explanation)
OVERVIEWS = [
    (
        "01. Data",
        "1q92jyOGFQCjH13jBgL7Fk_iWo9osD91z",
        None,  # Create fresh after renaming old Data -> 0.1 Data Flow & Storage Mental Model
        "ov_01_data_map.png",
        "Every backend system exists to receive, transform, encode, store, and return data. This folder covers what data actually is in motion and at rest (0.1) and how it is serialized, encoded, and compressed for fast network and disk efficiency (0.2).",
        "How to read Diagram 1: Start on the left with 0.1 Data Flow & Storage Mental Model to see how user requests become structured payloads and database records. Follow the arrow to the right into 0.2 Data Serialization, Encoding & Compression, which turns those payloads into compact bytes for the wire and disk.",
        "Why they are related: Understanding how data flows through an application (0.1) comes first because you cannot choose a wire format or compression algorithm until you know what data is moving and where bottlenecks occur. Once you see the data lifecycle, 0.2 shows how formats like JSON, Protocol Buffers, and zstd shrink payload size and CPU cost across every hop.",
    ),
    (
        "02. Operating Systems",
        "1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE",
        "1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0",
        "ov_02_os_map.png",
        "Every backend service runs inside a real operating system on a server. This folder builds from bare hardware and kernel port binding (0.1) through processes, memory, concurrency locks, non-blocking I/O, worker pools, and socket execution patterns (0.2–0.7).",
        "How to read Diagram 1: Read the top row left to right from 0.1 What Is a Server? through 0.2 Processes & Threads and 0.3 Virtual Memory & Page Cache. Then follow the downward arrows into 0.4 Concurrency & Locks and 0.5 Non-Blocking I/O (epoll), which feed into 0.6 Thread Pools & Capacity and 0.7 Backend Socket Execution Patterns.",
        "Why they are related: A server starts as CPU, RAM, disk, and NIC managed by a kernel (0.1). The kernel isolates running programs as processes and threads (0.2) backed by virtual memory and page caches (0.3). When threads share state they need locks (0.4), when sockets wait on slow networks they use non-blocking epoll event loops (0.5), and production backends bound both inside sized thread pools (0.6) and socket architectures (0.7).",
    ),
    (
        "03. Networking",
        "1r8P6afpTqGoTVTfDsRq8cUzBV2SNgzEV",
        "1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg",
        "ov_03_networking_map.png",
        "Once code runs on a server, machines must find each other and exchange packets reliably and securely over the internet. This folder covers the full networking stack from DNS and TCP/UDP up to TLS, load balancers, HTTP/3, and real-time streaming (0.1–0.6).",
        "How to read Diagram 1: Follow the top row left to right from 0.1 Networking & DNS to 0.2 TCP, UDP & Sockets and 0.3 TLS & HTTPS. Then follow the arrow down to the bottom row: 0.4 Proxies & Load Balancing, 0.5 Network Performance & HTTP/3 (QUIC), and 0.6 Real-Time & Streaming Networking.",
        "Why they are related: A client first resolves a domain name to an IP address via DNS (0.1), opens a reliable transport socket via TCP or UDP (0.2), and encrypts that connection with TLS/HTTPS (0.3). At scale, proxies and load balancers distribute those connections (0.4), HTTP/3 and congestion tuning eliminate head-of-line blocking (0.5), and WebSockets, SSE, or gRPC enable continuous streaming (0.6).",
    ),
    (
        "04. API",
        "1YQxGv092XSDVBq7UTlzsgytZXa6aytMp",
        None,  # Create fresh after renaming old 0.0 API - Overview -> 0.1b API Overview & Communication Patterns
        "ov_04_api_map.png",
        "With servers connected over the network, APIs define the formal contract between clients and backends. This folder covers core API mental models (0.1), overview patterns (0.2), API design principles (0.3), REST conventions (0.4), and API security & governance (0.5).",
        "How to read Diagram 1: Start at the top-left with 0.1 API Collection (Core Mental Model), move right through 0.2 API Outline and 0.3 How to Design API, and follow the diagonal arrow down into 0.4 REST API and 0.5 Security, Governance & Observability.",
        "Why they are related: Before designing endpoints, you need the core mental model of requests, responses, and contracts (0.1–0.2). Good design principles (0.3) then translate directly into concrete REST resources, HTTP verbs, and status codes (0.4), which must be protected and monitored in production with rate limiting, auth, and telemetry (0.5).",
    ),
    (
        "05. Backend Communication Design Patterns",
        "1TSQDCNvxhoB_HT893xm59V5OWsS_NOeQ",
        "1QRIBhPubRxBDf1e40OAnn9p3TwiFrgeK5xqNhVn6_8I",
        "ov_05_bcp_map.png",
        "Beyond basic request-response, distributed backends need reliable ways to coordinate work, push updates, and survive partial failures. This folder covers all 11 core backend communication design patterns (0.1–0.11).",
        "How to read Diagram 1: Read the top row left to right from 0.1–0.2 (Request-Response & Sync/Async) to 0.3–0.5 (Polling, Push, WebSockets, SSE) and 0.6 Webhooks. Follow the downward arrow to 0.7 Pub/Sub & Event Streaming, 0.8–0.9 (Multiplexing & Stateless Backends), 0.10 Sidecar Pattern, and finally 0.11 Distributed Messaging & Resiliency at the bottom.",
        "Why they are related: Most systems start with synchronous Request-Response (0.1–0.2). When clients need live updates, you choose Polling, WebSockets, SSE, or Webhooks (0.3–0.6); when services decouple, you introduce Pub/Sub and event streaming (0.7). High-throughput backends layer HTTP/2 multiplexing, stateless scaling, and sidecar proxies (0.8–0.10), all hardened by ECST, the Transactional Outbox, retries, and circuit breakers (0.11).",
    ),
    (
        "06. Database",
        "1lbW92UAHPUYrJmO79BK8Wd7snEHdah51",
        "1jTUiBSlDKI_1WlcCwYsBa_hRqZfDBc6_0yQFfzU0mnI",
        "ov_06_database_map.png",
        "Every stateful application must persist and query data safely on disk. This folder starts with single-node relational database internals—SQL, ACID transactions, B-Tree indexes, and query optimization (0.1)—which forms the foundation before scaling databases across multiple nodes in HLD 2.3.",
        "How to read Diagram 1: Start on the left with 0.1 Single-Node Database Fundamentals (SQL & ACID), then follow the arrow to the right showing how single-node internals scale outward into HLD 2.3 Scaling Databases & Distributed Storage.",
        "Why they are related: You cannot understand replication lag, read replicas, or sharding in distributed systems until you understand how a single database engine executes queries, maintains ACID locks, writes to the WAL, and uses B-Tree indexes on one machine (0.1).",
    ),
    (
        "07. Security and IAM",
        "1PWQzVeO_7LqKsc30I55XMsr9o18d3c0I",
        None,  # Create fresh after renaming old 0.0 Security -> 0.1 Authentication, Authorization & IAM
        "ov_07_security_map.png",
        "Every exposed API, database, and internal service must verify identity and enforce least-privilege access. This folder covers Authentication (AuthN), Authorization (AuthZ), RBAC/ABAC, OAuth2, JWTs, password hashing, and IAM governance (0.1).",
        "How to read Diagram 1: Start on the left with 0.1 Authentication, Authorization & IAM, and follow the arrow to the right showing how those identity and access controls apply across Networking (TLS), APIs, SDLC (DevSecOps), and Cloud IAM.",
        "Why they are related: Identity and access control (0.1) is a cross-cutting pillar—every network boundary, API endpoint, database query, and cloud resource relies on strong authentication and authorization rules to prevent unauthorized access.",
    ),
    (
        "08. Software Architecture & Principles",
        "1SiIYTO-82YTY0KotK3i0Uvt0eVsRyEbm",
        "1XrMioKJ1TpE71mQS-RQaEuKuEi1XGo6uXAir5GQxRQ8",
        "ov_08_arch_map.png",
        "Knowing servers, APIs, and databases is not enough—you also need to structure software so teams can evolve it cleanly without creating a tangled monolith. This folder covers requirements & SLAs (0.1), core software principles (0.2), modeling & patterns (0.3), and macro architecture styles (0.4).",
        "How to read Diagram 1: Read the top row left to right from 0.1 System Requirements & SLA Thinking to 0.2 Software Principles and 0.3 Software Architecture & Modeling, then follow the downward arrow to 0.4 Architecture Styles.",
        "Why they are related: System requirements and SLAs (0.1) define what the architecture must achieve. Software principles like Separation of Concerns and low coupling (0.2) guide how modules are modeled (0.3), which together determine whether a system should be a Modular Monolith, Microservices, or Event-Driven architecture (0.4).",
    ),
    (
        "09. Frameworks, Frontend & Tech Stack",
        "15F1OdWQ3i5ZHK7F-ci9yLyNTMPo7qQhl",
        "1ucxhmKQjyQIve7-09H7640NMla8CCBydbFL_VhYggnI",
        "ov_09_frameworks_map.png",
        "With architecture and requirements clear, engineers must choose concrete languages, backend frameworks, and frontend tools. This folder covers how backend frameworks execute requests (0.1), frontend & design system fundamentals (0.2), and technology stack selection trade-offs (0.3).",
        "How to read Diagram 1: Read left to right from 0.1 Science of Backend Language Frameworks through 0.2 Frontend & Design System Fundamentals to 0.3 Technology Stack Selection.",
        "Why they are related: Backend runtimes and frameworks (0.1) determine concurrency, latency, and developer velocity, while frontend architectures (0.2) govern client rendering and UX. Together, their strengths and team constraints feed directly into Technology Stack Selection (0.3).",
    ),
    (
        "10. Testing",
        "14gFmRtYcnLUJEBEp5sZ78Y4cR-Xr_J3W",
        "1EC0wLvEJDLHOle2Bo7ym5YabZhhDr5-Ym_CTrXd2wkM",
        "ov_10_testing_map.png",
        "Before shipping any backend service to production, you must verify both functional correctness and capacity under load. This folder covers the testing pyramid, unit/integration/contract tests, and load/stress testing (0.1).",
        "How to read Diagram 1: Start on the left with 0.1 Testing & Load Testing for Backend Systems, and follow the arrow to the right showing how automated test suites gate CI/CD pipelines (11. SDLC) and validate auto-scaling capacity (12. Cloud).",
        "Why they are related: Automated correctness tests catch regressions before code merges, while load tests prove your single-server and distributed capacity math holds up under real traffic spikes.",
    ),
    (
        "11. SDLC",
        "1GKVuoFVPCg3p7lcNwQZeMQTbON8n_DM9",
        "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8",
        "ov_11_sdlc_map.png",
        "Software engineering is a team sport—systems must be planned, reviewed, built, deployed, monitored, and secured repeatedly. This folder covers the complete Software Development Lifecycle from core phases and RFCs through Git, CI/CD, environments, postmortems, and DevSecOps (0.1–0.7).",
        "How to read Diagram 1: Read the top row left to right from 0.1–0.2 (SDLC Phases & Models) to 0.3 Requirements, RFCs & ADRs and 0.4 Version Control & Code Review. Follow the arrow down to 0.5 Build & CI/CD, 0.6 Environments & Postmortems, and 0.7 SDLC Security (DevSecOps).",
        "Why they are related: Every change starts with planning and design docs (0.1–0.3), moves into version-controlled code reviews (0.4), gets built and shipped by CI/CD pipelines (0.5) into isolated staging/production environments with incident postmortems (0.6), and is continuously protected by DevSecOps gates (0.7).",
    ),
    (
        "12. Cloud Computing",
        "1OolhgjAY5UJ8eWjA9_K7ss_hkInQ--0b",
        "1MtjaUkBRzzyHvypGchm-SQ9MtaR54cjkPSEi7w7RLNk",
        "ov_12_cloud_map.png",
        "Cloud Computing brings all Fundamentals together in production and serves as the direct bridge into High-Level Design (2. HLD). This folder covers Linux & container basics (0.1), AWS & cloud provider services (0.2), Kubernetes orchestration (0.3), and VPCs, IaC & FinOps (0.4).",
        "How to read Diagram 1: Read the top row left to right from 0.1 Linux, Containers & Cloud Basics through 0.2 AWS Core Services and 0.3 Containers & K8s Orchestration, then follow the arrow down into 0.4 Cloud Fundamentals, IaC & FinOps.",
        "Why they are related: Containers package your application on Linux (0.1), cloud providers supply managed compute, storage, and networking primitives (0.2), orchestrators like Kubernetes schedule and auto-heal those containers at scale (0.3), and Infrastructure-as-Code plus FinOps govern VPCs, deployments, and cloud cost (0.4).",
    ),
    (
        "3. Projects",
        "1XC3IeGRNmlFcJrBvbvqYcysurnk25cOh",
        "17Y_gEChR1se75zkflVool1hzxDBDVDODMGz7ILEYgc4",
        "ov_13_projects_map.png",
        "The Projects folder applies every Fundamentals and HLD concept to real end-to-end systems—building one product step by step from a single-server MVP to millions of users, backed by a coverage matrix against the Master Outline.",
        "How to read Diagram 1: Read the top row left to right from Steps 1–4 (Core App) through Steps 5–9 (Scale Out) and Steps 10–14 (Production Hardening & FinOps), then follow the downward arrow to the Project Coverage Matrix.",
        "Why they are related: Rather than studying isolated components, each project walks through the exact sequence of bottlenecks a growing startup hits—forcing you to combine OS, Networking, APIs, Databases, Caching, Queues, Containers, and Cloud Operations into one coherent design.",
    ),
]


def run_cmd(cmd: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("RATE_LIMIT_EXCEEDED" in err or "rateLimitExceeded" in err or "502" in err or "connectex" in err) and attempt < retries - 1:
            wait = (20 if "rate" in err.lower() else 3) * (attempt + 1)
            print(f"[Retry] Waiting {wait}s...", flush=True)
            time.sleep(wait)
            continue
        raise RuntimeError(f"Command failed: {cmd}\n{err}")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def set_landscape(doc_id: str):
    ops = [{
        "op": "raw",
        "raw_request": {
            "updateDocumentStyle": {
                "documentStyle": {
                    "pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}},
                    "marginTop": {"magnitude": 72, "unit": "PT"},
                    "marginBottom": {"magnitude": 72, "unit": "PT"},
                    "marginLeft": {"magnitude": 72, "unit": "PT"},
                    "marginRight": {"magnitude": 72, "unit": "PT"},
                },
                "fields": "pageSize,marginTop,marginBottom,marginLeft,marginRight",
                "tabId": "t.0",
            }
        },
    }]
    p = SCRATCH / f"ov_l_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab t.0')


def clear_t0(doc_id: str) -> str:
    d = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
    tab_id = d["tabs"][0]["tabProperties"]["tabId"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]
    end_idx = body[-1]["endIndex"]
    if end_idx > 2:
        p = SCRATCH / f"ov_clr_{doc_id[:8]}.json"
        p.write_text(
            json.dumps([{"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end_idx - 1, "tabId": tab_id}}}}]),
            encoding="utf-8",
        )
        run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab {tab_id}')
    return tab_id


def populate_overview(folder_name: str, folder_id: str, doc_id: str, png_name: str, intro: str, how_to_read: str, explanation: str):
    tab_id = clear_t0(doc_id)

    # List all non-0.0 docs in this folder (sorted by name)
    items = json.loads(run_cmd(f"gdrive readonly ls {folder_id} --max 100 --json"))
    subdocs = sorted(
        [it for it in items if it.get("mimeType") == "application/vnd.google-apps.document" and not it["name"].startswith("0.0 ")],
        key=lambda x: x["name"],
    )

    title = f"0.0 {folder_name} — Overview & Relationship Map\n"
    h1 = "1. Sub-Topic Overview & Directory\n"
    p_intro = intro + "\n"

    ops1 = [
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": 1, "tabId": "t.0"}, "text": title + h1 + p_intro}}},
        {
            "op": "raw",
            "raw_request": {
                "updateParagraphStyle": {
                    "range": {"startIndex": 1, "endIndex": 1 + u16len(title), "tabId": "t.0"},
                    "paragraphStyle": {"namedStyleType": "HEADING_1", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}},
                    "fields": "namedStyleType,spaceAbove,spaceBelow",
                }
            },
        },
        {
            "op": "raw",
            "raw_request": {
                "updateParagraphStyle": {
                    "range": {"startIndex": 1 + u16len(title), "endIndex": 1 + u16len(title + h1), "tabId": "t.0"},
                    "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}},
                    "fields": "namedStyleType,spaceAbove,spaceBelow",
                }
            },
        },
        {
            "op": "raw",
            "raw_request": {
                "updateParagraphStyle": {
                    "range": {"startIndex": 1 + u16len(title + h1), "endIndex": 1 + u16len(title + h1 + p_intro), "tabId": "t.0"},
                    "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 125, "spaceBelow": {"magnitude": 8, "unit": "PT"}},
                    "fields": "namedStyleType,lineSpacing,spaceBelow",
                }
            },
        },
        {
            "op": "raw",
            "raw_request": {
                "updateTextStyle": {
                    "range": {"startIndex": 1 + u16len(title + h1), "endIndex": 1 + u16len(title + h1 + p_intro) - 1, "tabId": "t.0"},
                    "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}},
                    "fields": "fontSize,weightedFontFamily",
                }
            },
        },
        {
            "op": "raw",
            "raw_request": {
                "insertTable": {
                    "rows": max(2, len(subdocs) + 1),
                    "columns": 3,
                    "location": {"index": 1 + u16len(title + h1 + p_intro), "tabId": "t.0"},
                }
            },
        },
    ]
    p1 = SCRATCH / f"ov_p1_{doc_id[:8]}.json"
    p1.write_text(json.dumps(ops1, indent=2).replace('"t.0"', f'"{tab_id}"'), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {doc_id} -f "{p1}" --tab {tab_id}')

    # Re-dump live doc to populate table + append Relationship Map + Explanation
    live = json.loads(run_cmd(f"gdocs readonly dump-body {doc_id} --tab {tab_id} --json"))
    body = live.get("body", live).get("content", [])
    tbl_el = [x for x in body if "table" in x][0]
    t_start = tbl_el["startIndex"]
    t_end = tbl_el["endIndex"]
    t_rows = tbl_el["table"]["tableRows"]

    ops2 = []
    for ci, w in enumerate([70, 448, 130]):
        ops2.append({
            "op": "raw",
            "raw_request": {
                "updateTableColumnProperties": {
                    "tableStartLocation": {"index": t_start, "tabId": "t.0"},
                    "columnIndices": [ci],
                    "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w, "unit": "PT"}},
                    "fields": "width,widthType",
                }
            },
        })

    # Append Relationship Map + Explanation AFTER table (at t_end)
    h2 = "\n2. Relationship Map\n"
    img_line = "\n"  # image goes at start of this paragraph
    cap_txt = f"Diagram 1: {folder_name} — How the sub-topics inside this folder connect.\n"
    how_txt = how_to_read + "\n"
    h3 = "\n3. Relationship Map Explanation\n"
    exp_txt = explanation + "\n"

    after_all = h2 + img_line + cap_txt + how_txt + h3 + exp_txt
    ops2.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": t_end, "tabId": "t.0"}, "text": after_all}}})

    # Style H2, image paragraph, caption, how_to_read (#E0F2FE), H3, explanation
    s_h2 = t_end
    s_img = s_h2 + u16len(h2)
    s_cap = s_img + u16len(img_line)
    s_how = s_cap + u16len(cap_txt)
    s_h3 = s_how + u16len(how_txt)
    s_exp = s_h3 + u16len(h3)

    ops2.extend([
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_h2 + 1, "endIndex": s_img, "tabId": "t.0"}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_img, "endIndex": s_cap, "tabId": "t.0"}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_cap, "endIndex": s_how, "tabId": "t.0"}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_cap, "endIndex": s_how - 1, "tabId": "t.0"}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,weightedFontFamily"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_how, "endIndex": s_h3, "tabId": "t.0"}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 125, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_how, "endIndex": s_h3 - 1, "tabId": "t.0"}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "backgroundColor": {"color": {"rgbColor": {"red": 0.8784, "green": 0.9490, "blue": 0.9961}}}}, "fields": "fontSize,weightedFontFamily,backgroundColor"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_how, "endIndex": s_how + u16len("How to read Diagram 1:"), "tabId": "t.0"}, "textStyle": {"bold": True}, "fields": "bold"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_h3 + 1, "endIndex": s_exp, "tabId": "t.0"}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_exp, "endIndex": s_exp + u16len(exp_txt), "tabId": "t.0"}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 125, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_exp, "endIndex": s_exp + u16len(exp_txt) - 1, "tabId": "t.0"}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
        # Insert inline image at s_img (after styling s_cap/s_how above, or before table cell edits since s_img > t_end)
        {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": s_img, "tabId": "t.0"}, "uri": f"{RAW_BASE}/{png_name}", "objectSize": {"width": {"magnitude": 500, "unit": "PT"}, "height": {"magnitude": 259.26, "unit": "PT"}}}}},
    ])

    # Build table rows
    tbl_rows_data = [("#", "Sub-Topic Document", "Folder Link")]
    if subdocs:
        for idx_d, sd in enumerate(subdocs, start=1):
            tbl_rows_data.append((f"{idx_d}", sd["name"], f"https://docs.google.com/document/d/{sd['id']}/edit"))
    else:
        tbl_rows_data.append(("—", "No sub-topic docs yet", None))

    for ri in range(len(tbl_rows_data) - 1, -1, -1):
        is_hdr = ri == 0
        num_s, name_s, url_s = tbl_rows_data[ri]
        vals = [
            (num_s, None),
            (name_s, url_s if not is_hdr else None),
            ("Document" if not is_hdr else "Open", url_s if not is_hdr else None),
        ]
        for ci in range(2, -1, -1):
            cs = t_rows[ri]["tableCells"][ci]["content"][0]["startIndex"]
            txt, link_u = vals[ci]
            bg = {"color": {"rgbColor": {"red": 0.1216, "green": 0.2314, "blue": 0.5412}}} if is_hdr else (
                {"color": {"rgbColor": {"red": 0.9686, "green": 0.9765, "blue": 0.9882}}} if ri % 2 == 0 else {"color": {"rgbColor": {"red": 1, "green": 1, "blue": 1}}}
            )
            ops2.append({
                "op": "raw",
                "raw_request": {
                    "updateTableCellStyle": {
                        "tableRange": {"tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": "t.0"}, "rowIndex": ri, "columnIndex": ci}, "rowSpan": 1, "columnSpan": 1},
                        "tableCellStyle": {"backgroundColor": bg, "contentAlignment": "MIDDLE", "paddingTop": {"magnitude": 6, "unit": "PT"}, "paddingBottom": {"magnitude": 6, "unit": "PT"}, "paddingLeft": {"magnitude": 8, "unit": "PT"}, "paddingRight": {"magnitude": 8, "unit": "PT"}},
                        "fields": "backgroundColor,contentAlignment,paddingTop,paddingBottom,paddingLeft,paddingRight",
                    }
                },
            })
            ops2.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cs, "tabId": "t.0"}, "text": txt}}})
            ts = {"fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": is_hdr or ci == 0}
            fields = "fontSize,weightedFontFamily,bold"
            if is_hdr:
                ts["foregroundColor"] = {"color": {"rgbColor": {"red": 1, "green": 1, "blue": 1}}}
                fields += ",foregroundColor"
            elif link_u:
                ts["link"] = {"url": link_u}
                fields += ",link"
            ops2.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs, "endIndex": cs + u16len(txt), "tabId": "t.0"}, "textStyle": ts, "fields": fields}}})

    p2 = SCRATCH / f"ov_p2_{doc_id[:8]}.json"
    p2.write_text(json.dumps(ops2, indent=2).replace('"t.0"', f'"{tab_id}"'), encoding="utf-8")
    out = run_cmd(f'gdocs mutate batch {doc_id} -f "{p2}" --tab {tab_id}')
    print(f"[Overview Populated] {folder_name} ({doc_id}): {out}", flush=True)


def main():
    # 1. Preserve content-rich docs in Data, API, Security before creating fresh 0.0 Overviews
    preserved_renames = [
        ("1j2BU6EDEr0qXDDlqVps3VkZVvqFjdFKfok9wNslFkDk", "0.1 Data Flow & Storage Mental Model"),
        ("1nM9ZCyLwKibkDOcLuYvNSVX7J45l2FFSFdBfnGcZXdM", "0.2 Data Serialization, Encoding & Compression"),
        ("1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0", "0.1b API Overview & Communication Patterns"),
        ("1VXGqTgVZV6illasdMG_l1jk0crKA1AeoCNWSYF60h4E", "0.1 Authentication, Authorization & IAM"),
    ]
    for did, new_name in preserved_renames:
        run_cmd(f'gdocs mutate rename {did} "{new_name}"')
        print(f"[Preserved & Renamed] {did} -> {new_name}", flush=True)
        time.sleep(0.3)

    new_ov_ids = {}
    for folder_name, folder_id, existing_ov_id, png_name, intro, how_to_read, explanation in OVERVIEWS:
        if existing_ov_id:
            did = existing_ov_id
        else:
            short = folder_name.split(". ", 1)[1] if ". " in folder_name else folder_name
            title = f"0.0 {short} - Overview"
            existing = json.loads(run_cmd(f"gdrive readonly ls {folder_id} --max 50 --json"))
            by_name = {it["name"]: it["id"] for it in existing}
            if title in by_name:
                did = by_name[title]
            else:
                out = json.loads(run_cmd(f'gdocs mutate create --folder {folder_id} --pageless=false --title "{title}" --json'))
                did = out.get("document_id") or out.get("documentId") or out.get("id")
                set_landscape(did)
                print(f"[Created Fresh Overview] {title} ({did})", flush=True)
        new_ov_ids[folder_name] = did
        populate_overview(folder_name, folder_id, did, png_name, intro, how_to_read, explanation)
        time.sleep(0.4)

    (Path(__file__).resolve().parent / "final_overviews_map.json").write_text(json.dumps(new_ov_ids, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
