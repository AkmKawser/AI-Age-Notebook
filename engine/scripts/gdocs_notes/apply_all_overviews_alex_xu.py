"""Update all 12 remaining folder Overview Google Docs (01, 02, 03, 05-13) with:
- Upgraded Alex Xu icon Diagram 1 (Relationship Map, 600pt Landscape)
- Section 4: Following a Request / Flow (vertical Alex Xu icon Diagram 2 at 600x469pt,
  #E0F2FE How to read Diagram 2, and 4-5 summarized plain-English bullets).
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams"

# (folder, doc_id, diag1_png, diag1_w, diag1_h, sec4_title_or_None, diag2_png, scenario, how2, bullets)
UPDATES = [
    (
        "01. Data",
        "1a8JVatYJFv5XzLKvqWWqP0fsiOX8AyzGcBCYbPopB9g",
        "ov_01_data_map.png", 600.0, 236.0,
        "4. Following Data From App to Disk",
        "ov_01_data_flow.png",
        "Imagine a user submits a form with their profile details and photo—how does that information travel from the app into permanent storage?",
        "How to read Diagram 2: Start at the top with the App sending a JSON payload. Follow arrow 1 through the Serializer (Protobuf/zstd), arrow 2 into the Backend & WAL, and arrows 3–5 down into Memory Cache, Database SSD pages, and Compression.",
        [
            ("1. Encode & Shrink (0.2):", " Text payloads are serialized into compact wire bytes (Protobuf/JSON) and compressed with gzip or zstd."),
            ("2. Buffer & Log (0.1):", " The backend validates the payload and appends writes to a sequential Write-Ahead Log (WAL) for crash safety."),
            ("3. Cache & Index (0.1, 0.2):", " Hot keys stay in fast RAM cache while durable records are indexed on SSD B-Tree pages."),
        ],
    ),
    (
        "02. Operating Systems",
        "1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0",
        "ov_02_os_map.png", 600.0, 469.0,
        None, None, None, None, None,  # Already has Section 2 vertical request flow
    ),
    (
        "03. Networking",
        "1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg",
        "ov_03_networking_map.png", 600.0, 469.0,
        None, None, None, None, None,  # Already has exact AlgoMaster Section 4
    ),
    (
        "05. Backend Communication Design Patterns",
        "1QRIBhPubRxBDf1e40OAnn9p3TwiFrgeK5xqNhVn6_8I",
        "ov_05_bcp_map.png", 600.0, 236.0,
        "4. Following an Async Order Across Communication Patterns",
        "ov_05_bcp_flow.png",
        "Imagine a user places an order that triggers payment, email, and live driver tracking—how do backend services coordinate without making the user wait?",
        "How to read Diagram 2: Start at the top with the Client Request. Arrow 1 passes through the API & Sidecar Proxy (202 Accepted), arrow 2 publishes via the Transactional Outbox to Pub/Sub, and arrows 3–5 push live updates via WebSockets/SSE, notify partners via Webhooks, and handle retries/DLQs.",
        [
            ("1. Fast 202 Accepted & Sidecar (0.2, 0.10):", " The API returns 202 Accepted immediately while a sidecar proxy handles TLS, retries, and connection pooling."),
            ("2. Outbox & Pub/Sub (0.7, 0.11):", " Events are saved atomically with the Transactional Outbox and fanned out over Kafka/RabbitMQ."),
            ("3. Push, Webhooks & Resiliency (0.4–0.6, 0.11):", " Clients receive live updates over WebSockets/SSE, partners receive Webhooks, and circuit breakers protect downstream calls."),
        ],
    ),
    (
        "06. Database",
        "1jTUiBSlDKI_1WlcCwYsBa_hRqZfDBc6_0yQFfzU0mnI",
        "ov_06_database_map.png", 600.0, 236.0,
        "4. Following a Write & Query Inside One Database",
        "ov_06_database_flow.png",
        "Imagine an app executes an UPDATE query on a user's balance—how does a single-node database keep it fast and crash-safe?",
        "How to read Diagram 2: Start at the top with the SQL Write. Arrow 1 acquires ACID locks in the Query Planner; arrow 2 updates the Storage Engine (WAL + B-Tree); arrows 3–4 keep hot pages in Shared Buffers (RAM) and flush safely to SSD.",
        [
            ("1. Parse & Lock (0.1):", " The planner checks syntax, chooses a B-Tree index, and acquires row locks for ACID isolation."),
            ("2. Write-Ahead Log (0.1):", " Changes are appended to the sequential WAL on disk before returning success so crashes never lose committed data."),
            ("3. Buffer Pool & Flush (0.1):", " Reads hit RAM Shared Buffers in microseconds while dirty pages flush cleanly to SSD."),
        ],
    ),
    (
        "07. Security and IAM",
        "18a-cHuwQOf_36V9vtx3LJ0xIgQLAKj12Q5wV5dECGyg",
        "ov_07_security_map.png", 600.0, 236.0,
        "4. Following an Authenticated Request (AuthN -> AuthZ)",
        "ov_07_security_flow.png",
        "Imagine a user logs in and tries to view an admin dashboard—how does the system verify who they are and what they are allowed to touch?",
        "How to read Diagram 2: Start at the top when the User Signs In. Arrow 1 obtains a signed JWT/Session from the Identity Server; arrow 2 verifies the token and RBAC permissions at the API Gateway; arrows 3–4 allow the call to Protected Backend and write an Audit Log.",
        [
            ("1. Authentication — AuthN (0.1):", " The Identity Server verifies credentials and issues a short-lived signed JWT or secure session cookie."),
            ("2. Authorization — AuthZ (0.1):", " Every API request checks scopes and RBAC/ABAC roles at the gateway before reaching backend logic."),
            ("3. Least Privilege & Audit (0.1):", " Every sensitive action is logged with user identity for security compliance."),
        ],
    ),
    (
        "08. Software Architecture & Principles",
        "1XrMioKJ1TpE71mQS-RQaEuKuEi1XGo6uXAir5GQxRQ8",
        "ov_08_arch_map.png", 600.0, 236.0,
        "4. Following a Feature Through Architecture Layers",
        "ov_08_arch_flow.png",
        "Imagine your team designs a new billing module—how do requirements and software principles shape the code structure?",
        "How to read Diagram 2: Start at the top with SLA & Requirements (0.1). Arrow 1 applies Separation of Concerns & Low Coupling (0.2); arrow 2 models the Modular/Service Layer (0.3, 0.4); arrows 3–4 isolate Domain Storage and Event Buses.",
        [
            ("1. Requirements & SLAs (0.1):", " Latency, throughput, and team size constraints decide how simple or distributed the architecture should be."),
            ("2. Core Principles (0.2):", " Separation of concerns and high cohesion keep modules independent and easy to test."),
            ("3. Modeling & Macro Style (0.3, 0.4):", " Clean boundaries let a Modular Monolith evolve smoothly into Microservices or Event-Driven systems."),
        ],
    ),
    (
        "09. Frameworks, Frontend & Tech Stack",
        "1ucxhmKQjyQIve7-09H7640NMla8CCBydbFL_VhYggnI",
        "ov_09_frameworks_map.png", 600.0, 236.0,
        "4. Following a Request From Frontend UI to Backend Framework",
        "ov_09_frameworks_flow.png",
        "Imagine a user opens a web dashboard—how do the frontend design system, backend runtime, and chosen tech stack work together?",
        "How to read Diagram 2: Start at the top with the Frontend Design System (0.2). Arrow 1 serves assets via Static Edge/SPA; arrow 2 calls the Backend Framework runtime (0.1); arrows 3–4 connect to the DB driver pool and Tech Stack trade-offs (0.3).",
        [
            ("1. Frontend & Design System (0.2):", " Components, state management, and SSR/SPA rendering deliver fast, consistent UI."),
            ("2. Backend Runtime & Pools (0.1):", " Frameworks (FastAPI, Go, Node, Spring) map incoming requests onto event loops or worker threads."),
            ("3. Tech Stack Fit (0.3):", " Choosing languages and frameworks balances latency, hiring, and ecosystem maturity."),
        ],
    ),
    (
        "10. Testing",
        "1EC0wLvEJDLHOle2Bo7ym5YabZhhDr5-Ym_CTrXd2wkM",
        "ov_10_testing_map.png", 600.0, 236.0,
        "4. Following a Change Through Automated & Load Testing",
        "ov_10_testing_flow.png",
        "Imagine you optimized a slow database query—how do you prove both correctness and peak-load stability before shipping?",
        "How to read Diagram 2: Start at the top with a Code Commit. Arrow 1 runs the Test Pyramid (unit, integration, contract); arrow 2 blasts Staging with a k6 Load Generator; arrows 3–4 check p99 latency and Chaos/Quality Gates.",
        [
            ("1. Correctness Pyramid (0.1):", " Fast unit tests, Testcontainers integration tests, and API contract tests catch logic bugs in seconds."),
            ("2. Load, Stress & Spike Tests (0.1):", " Tools like k6 simulate thousands of virtual users to expose memory leaks and thread exhaustion."),
            ("3. Quality Gates (0.1):", " Builds pass only when functional assertions and p99 latency budgets stay green."),
        ],
    ),
    (
        "11. SDLC",
        "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8",
        "ov_11_sdlc_map.png", 600.0, 236.0,
        "4. Following a Code Change From RFC to Production",
        "ov_11_sdlc_flow.png",
        "Imagine a team plans, builds, and deploys a new checkout flow—how does it move safely from an idea to live users?",
        "How to read Diagram 2: Start at the top with Plan & RFC (0.1–0.3). Arrow 2 goes through Git PR & DevSecOps (0.4, 0.7); arrow 3 runs the CI/CD Pipeline (0.5); arrows 4–5 roll out via Canary Prod and Postmortem feedback (0.6).",
        [
            ("1. Plan & RFCs (0.1–0.3):", " Design docs and ADRs align engineers on trade-offs before coding starts."),
            ("2. Git Review & DevSecOps (0.4, 0.7):", " Pull requests run automated secret scanning, linting, and peer review."),
            ("3. CI/CD, Canary & Postmortems (0.5, 0.6):", " Pipelines deploy to staging then canary production, with blameless postmortems driving continuous improvement."),
        ],
    ),
    (
        "12. Cloud Computing",
        "1MtjaUkBRzzyHvypGchm-SQ9MtaR54cjkPSEi7w7RLNk",
        "ov_12_cloud_map.png", 600.0, 236.0,
        "4. Following a Request Inside Production Cloud Infrastructure",
        "ov_12_cloud_flow.png",
        "Imagine live user traffic hits your AWS production account—how do VPCs, load balancers, Kubernetes pods, and managed databases handle it?",
        "How to read Diagram 2: Start at the top with Internet Traffic. Arrow 1 enters the Cloud ALB / VPC (0.2, 0.4); arrow 2 schedules containers in the Kubernetes Cluster (0.1, 0.3); arrows 3–4 connect to RDS/S3 Storage and Terraform/FinOps governance.",
        [
            ("1. VPC & Edge Ingress (0.4):", " Public subnets, security groups, and Cloud Load Balancers isolate private workloads."),
            ("2. Containers & Kubernetes (0.1, 0.3):", " Pods auto-scale across nodes and self-heal when containers crash."),
            ("3. Managed Services, IaC & FinOps (0.2, 0.4):", " Terraform provisions infrastructure reproducibly while FinOps tracks cost per request."),
        ],
    ),
    (
        "3. Projects",
        "17Y_gEChR1se75zkflVool1hzxDBDVDODMGz7ILEYgc4",
        "ov_13_projects_map.png", 600.0, 236.0,
        "4. Following One Product From MVP to Millions of Users",
        "ov_13_projects_flow.png",
        "Imagine building FoodTown from scratch—how do all 14 steps combine OS, Networking, Databases, Caching, Queues, and Cloud into one system?",
        "How to read Diagram 2: Start at the top with FoodTown Users (Steps 1–3). Arrow 1 adds LB + Redis Cache (Steps 4–5); arrow 2 scales into Microservices & K8s (Steps 6–9); arrows 3–5 add Real-Time Tracking (10), Payments (11), and DR/CI-CD/FinOps (12–14).",
        [
            ("1. Core MVP (Steps 1–5):", " Start with one server and DB, add auth/security, indexes, Redis cache, and a Load Balancer."),
            ("2. Scale Out (Steps 6–9):", " Split hot data with replication/sharding, buffer bursts with queues, and offload media to S3 + CDN."),
            ("3. Production Hardening (Steps 10–14):", " Add WebSocket tracking, idempotent payments, multi-AZ disaster recovery, CI/CD, and FinOps cost control."),
        ],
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


def update_one_doc(folder, doc_id, d1_png, d1_w, d1_h, s4_title, d2_png, scenario, how2, bullets):
    d = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
    tab_id = d["tabs"][0]["tabProperties"]["tabId"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]

    imgs = [
        (el["startIndex"], el["endIndex"])
        for el in body
        if "paragraph" in el
        for r in el["paragraph"].get("elements", [])
        if "inlineObjectElement" in r
    ]
    sec4_start = None
    for el in body:
        if "paragraph" in el:
            txt = "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", [])).strip()
            if txt.startswith("4. "):
                sec4_start = el["startIndex"]
                break
    end_idx = body[-1]["endIndex"] - 1

    ops = []
    # 1. If we are adding/updating Section 4, delete old Section 4 (higher index first!)
    if s4_title:
        if sec4_start is not None and end_idx > sec4_start:
            ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": sec4_start, "endIndex": end_idx, "tabId": tab_id}}}})
            ins_at = sec4_start
        else:
            ins_at = end_idx

        h4 = f"\n{s4_title}\n"
        sc = scenario + "\n"
        im = "\n"
        cap = f"Diagram 2: {s4_title.split('.', 1)[1].strip()}.\n"
        hw = how2 + "\n"
        b_str = "".join(b[0] + b[1] + "\n" for b in bullets)
        full = h4 + sc + im + cap + hw + b_str

        s_h4 = ins_at
        s_sc = s_h4 + u16len(h4)
        s_im = s_sc + u16len(sc)
        s_cap = s_im + u16len(im)
        s_hw = s_cap + u16len(cap)
        s_bul = s_hw + u16len(hw)
        b_len = u16len(b_str)

        ops.extend([
            {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins_at, "tabId": tab_id}, "text": full}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_h4 + 1, "endIndex": s_sc, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_sc, "endIndex": s_im, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 125, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,spaceBelow"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_sc, "endIndex": s_im - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_im, "endIndex": s_cap, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_cap, "endIndex": s_hw, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_cap, "endIndex": s_hw - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,weightedFontFamily"}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_hw, "endIndex": s_bul, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 125, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,spaceBelow"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_hw, "endIndex": s_bul - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "backgroundColor": {"color": {"rgbColor": {"red": 0.8784, "green": 0.9490, "blue": 0.9961}}}}, "fields": "fontSize,weightedFontFamily,backgroundColor"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_hw, "endIndex": s_hw + u16len("How to read Diagram 2:"), "tabId": tab_id}, "textStyle": {"bold": True}, "fields": "bold"}}},
            {"op": "raw", "raw_request": {"createParagraphBullets": {"range": {"startIndex": s_bul, "endIndex": s_bul + b_len, "tabId": tab_id}, "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_bul, "endIndex": s_bul + b_len, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 125, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "lineSpacing,spaceBelow"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_bul, "endIndex": s_bul + b_len - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
        ])
        cur = s_bul
        for b_bold, b_rest in bullets:
            ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cur, "endIndex": cur + u16len(b_bold), "tabId": tab_id}, "textStyle": {"bold": True}, "fields": "bold"}}})
            cur += u16len(b_bold + b_rest + "\n")
        ops.append({"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": s_im, "tabId": tab_id}, "uri": f"{RAW_BASE}/{d2_png}", "objectSize": {"width": {"magnitude": 600, "unit": "PT"}, "height": {"magnitude": 469, "unit": "PT"}}}}})

    # 2. Upgrade Diagram 1 (lower index, so do after higher-index ops)
    if imgs:
        d1s, d1e = imgs[0]
        ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": d1s, "endIndex": d1e - 1, "tabId": tab_id}}}})
        ops.append({"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": d1s, "tabId": tab_id}, "uri": f"{RAW_BASE}/{d1_png}", "objectSize": {"width": {"magnitude": d1_w, "unit": "PT"}, "height": {"magnitude": d1_h, "unit": "PT"}}}}})

    p = SCRATCH / f"ov_ax_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    out = run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab {tab_id}')
    print(f"[Updated] {folder} ({doc_id}): {out}", flush=True)


def main():
    for row in UPDATES:
        update_one_doc(*row)
        time.sleep(0.4)


if __name__ == "__main__":
    main()
