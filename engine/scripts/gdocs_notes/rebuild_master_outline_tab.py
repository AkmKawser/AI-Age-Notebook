import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json
from build_hld_outline_tab import HLD_PILLARS, PILLAR_COLORS

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"
BASE_URL = f"https://docs.google.com/document/d/{DOC_ID}/edit?tab="
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

# Exact Claude Section 3.1 / Rule 56 RGB tokens
NAVY_RGB = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
SLATE_HDR = {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}
H2_BG_RGB = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
H2_TEXT_RGB = {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}
H2_BORDER = {
    "color": {"color": {"rgbColor": H2_TEXT_RGB}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 4.5, "unit": "PT"},
}
INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
WHITE_RGB = {"red": 1.0, "green": 1.0, "blue": 1.0}
ZEBRA_BG = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
BORDER_RGB = {"red": 0.79607844, "green": 0.8352941, "blue": 0.88235295}
CELL_BORDER = {
    "color": {"color": {"rgbColor": BORDER_RGB}},
    "width": {"magnitude": 0.5, "unit": "PT"},
    "dashStyle": "SOLID",
}

OVERVIEW_ROWS = [
    ["Part", "Scope in This Google Doc", "Tab Status", "What You Learn Here"],
    ["1. Fundamentals", "Core building blocks (6 live + 10 suggested = 16 areas)", "Active", "Networking, SDLC, Architecture, Principles, Security & IAM, APIs — plus Requirements, OS/Concurrency, Single-Node DBs, Backend/Frontend, Stack Selection, Containers, Serialization, Load Testing, and Cloud/IaC/FinOps."],
    ["2. HLD", "Distributed systems & scale (9 pillars, 72 topics)", "In Progress", "Multi-machine foundations, Load Balancing & DDoS, Scaling Databases & Migrations, Caching, Streaming & Workflows, Resilience & Cells, Observability, 16 real-world designs, and Modern Data/AI/SaaS HLD."],
]

FUNDAMENTALS_ROWS = [
    ["#", "Fundamentals Tab / Sub-Tab", "Status", "What It Covers in Simple Words"],
    ["1.1", "Networking", "Active Tab", "OSI/TCP-IP, DNS, TLS 1.3, HTTP, sockets (epoll/kqueue/io_uring), Nagle vs. Delayed ACK, syncookies DDoS defense, VPCs, and tcpdump/dig/ss."],
    ["1.2", "SDLC", "Active Tab", "Conway's Law, PRDs/RFCs/ADRs, Contract (Pact) & Mutation testing, SAST/DAST security gates, CI/CD, and SRE metrics."],
    ["1.3", "Software Architecture & Modeling", "Active (3 Sub-Tabs)", "1. Styles (Monolith, Modular Monolith, Microservices, EDA, Space-Based), 2. Patterns & Anti-Patterns (CQRS, Saga, Sinkhole, Distributed Monolith), 3. Modeling (C4, 4+1)."],
    ["1.4", "Software Principles", "Active (2 Sub-Tabs)", "Core clean-design principles: Separation of Concerns, Coupling and Cohesion."],
    ["1.5", "Security and IAM", "Active (13 Notes Written)", "STRIDE threat modeling, AuthN (2.1–2.10 written), Sessions & PASETO/Biscuits, OAuth/OIDC, RBAC/ABAC/ReBAC (Zanzibar), Postgres RLS, Crypto & Vault."],
    ["1.6", "API Overview & Communication Patterns", "Active (4 Sub-Tabs)", "REST, gRPC, GraphQL, WebSockets, SSE, OpenAPI/AsyncAPI, RFC 7807 standard errors, API Versioning, Pagination, Idempotency & Observability."],
    ["1.7", "System Requirements & SLA Thinking", "Suggested New Tab", "Functional vs. Non-Functional goals, Gherkin (Given-When-Then) contracts, SLA/latency math, and Compliance (GDPR, HIPAA, SOC 2, PCI-DSS)."],
    ["1.8", "Operating Systems & Concurrency Basics", "Suggested New Tab", "How one machine runs your code: processes vs. threads, CPU cores, RAM, locks, deadlocks, and non-blocking I/O (epoll / event loops)."],
    ["1.9", "Single-Node Database Fundamentals (SQL & ACID)", "Suggested New Tab", "How one database works before scaling: tables, B-Tree indexes, joins, ACID transactions, isolation levels, and connection pools (HikariCP)."],
    ["1.10", "Science of Backend Language Frameworks", "Suggested New Tab", "How runtimes behave under load: Java Virtual Threads, Go Goroutines, Node event loop, Python FastAPI, garbage collection, and ORMs vs. SQL."],
    ["1.11", "Frontend & Design System Fundamentals", "Suggested New Tab", "Browser rendering, client vs. server state, design tokens, WCAG Accessibility (a11y/WAI-ARIA), Storybook visual tests, and Monorepos (Turborepo/Nx)."],
    ["1.12", "Technology Stack Selection", "Suggested New Tab", "Total Cost of Ownership (TCO), Weighted Scoring (MCDA), Proof-of-Concept spikes, and avoiding hype-driven stack choices."],
    ["1.13", "Linux, Containers & Cloud Basics", "Suggested New Tab", "Everyday infrastructure foundations: Linux processes/ports, Docker containers vs. VMs, and what Kubernetes does in simple words."],
    ["1.14", "Data Serialization, Encoding & Compression", "Suggested New Tab", "Packing data for networks & disk: JSON vs. Protobuf vs. Avro vs. Parquet, schema evolution, and compression (gzip, Brotli, Zstd)."],
    ["1.15", "Testing & Load Testing for Backend Systems", "Suggested New Tab", "Proving systems hold up before launch: Unit, Integration, Contract (Pact), Load/Stress testing (k6, Locust), and Shadow Traffic."],
    ["1.16", "Cloud Fundamentals, IaC & FinOps", "Suggested New Tab", "Regions vs. Availability Zones, managed vs. self-hosted services, Infrastructure as Code (Terraform), and cloud cost control (egress, FinOps)."],
]

HLD_SUMMARY_ROWS = [
    ["Pillar", "HLD Pillar Name", "Doc Tab Status", "Topics Count & Focus"],
    ["2.1", "Distributed Systems Foundations", "Tab Created (Distributed Systems)", "10 topics — Distributed basics, Amdahl/USL scaling, tail latency, CAP/PACELC, clocks, quorums, Raft/Paxos/ZAB, BFT vs. CFT."],
    ["2.2", "Traffic Ingress, Edge & Load Balancing", "Suggested New Tab", "8 topics — GeoDNS, Anycast, CDNs/DSA, L4/L7 & DSR, Consistent Hashing, Flap Damping, Gateways, Rate Limiting, DDoS/WAF."],
    ["2.3", "Scaling Databases & Distributed Storage", "Tab Created (Scaling Databases)", "9 topics — Vertical/Horizontal DB scaling, SQL vs. NoSQL, B+ vs. LSM, Replication, Range/Hash/Directory Sharding, 2PC/3PC/Saga, S3/Search, Zero-Downtime Migrations."],
    ["2.4", "Distributed Caching & Locking", "Suggested New Tab", "5 topics — Multi-tier caches, Refresh-Ahead & SLRU/ARC, XFetch/Bloom/Jitter failure defenses, Distributed Locks."],
    ["2.5", "Messaging, Queues & Stream Processing", "Suggested New Tab", "7 topics — RabbitMQ/SQS vs. Kafka/Pulsar, partitions, delivery guarantees, backpressure, Flink, CDC, Workflow Engines (Temporal)."],
    ["2.6", "Resilience & Fault Tolerance", "Suggested New Tab", "7 topics — Cascading failures, timeouts, backoff + jitter, Circuit Breakers, Bulkheads, Multi-region, Chaos, Cell-Based Architecture."],
    ["2.7", "Observability, Deployment & Operations", "Suggested New Tab", "6 topics — Metrics (RED/USE), Structured Logs, Tracing (OpenTelemetry), SLOs & MTTD/MTTR, Deep/Shallow Probes & Canary rollouts, Autoscaling."],
    ["2.8", "Real-World HLD Case Studies", "Suggested New Tab", "16 end-to-end blueprints — TinyURL, Snowflake, Rate Limiter, Feed, Chat, YouTube, Uber, Flash Sale, Stripe, Drive, Search, Dynamo, Notifications, Cron, Google Docs, Ad Click Aggregator."],
    ["2.9", "Modern Data, SaaS & AI Systems HLD", "Suggested New Tab", "4 modern senior topics — Data Lakes/Warehouses (ETL/ELT), Recommendation Systems, LLM & RAG Architecture, and Multi-Tenant SaaS."],
]

EXTRA_HLD_PILLAR = (
    "9. Modern Data, SaaS & AI Systems HLD (Suggested Advanced Pillar)",
    "Modern senior system design topics that go beyond classic web apps—covering analytics pipelines, recommendations, AI/RAG systems, and multi-tenant SaaS.",
    [
        ("9.1", "Data Pipelines, Data Lakes & Warehouses (ETL / ELT)", "Suggested", "Moving data from app databases into analytics platforms (Spark, BigQuery, Snowflake) without slowing down users."),
        ("9.2", "Recommendation & Ranking Systems", "Suggested", "How feeds and shops pick what to show you next using candidate generation, feature stores, and fast ranking."),
        ("9.3", "LLM & RAG System Design", "Suggested", "Building production AI apps with embeddings, Vector Databases, semantic caching, guardrails, and token streaming."),
        ("9.4", "Multi-Tenant SaaS Architecture", "Suggested", "Serving thousands of companies safely on shared infrastructure—tenant isolation, noisy-neighbor defense, and billing metering."),
    ],
)
EXTRA_PILLAR_COLOR = {"red": 0.357, "green": 0.173, "blue": 0.435}


def run_gdocs(cmd: str, max_retries: int = 5) -> str:
    for attempt in range(1, max_retries + 1):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        out = (res.stdout or "") + "\n" + (res.stderr or "")
        if res.returncode == 0:
            return res.stdout
        if any(k in out.lower() for k in ("429", "ratelimit", "rate_limit", "quota")):
            print(f"    [Rate limit {attempt}/{max_retries}] sleeping 65s...", flush=True)
            time.sleep(65)
            continue
        if attempt < max_retries:
            print(f"    [Retry {attempt}/{max_retries}]: {out.strip()[:160]}", flush=True)
            time.sleep(10)
            continue
        raise RuntimeError(f"CMD failed: {cmd}\n{out}")
    raise RuntimeError(f"Exhausted retries: {cmd}")


def dump_live(out_path: Path):
    stdout = run_gdocs(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID}")
    out_path.write_text(stdout, encoding="utf-8")


def send_raw(reqs: list, tag: str):
    ops = [{"op": "raw", "raw_request": r} for r in reqs]
    bf = SCRATCH / f"moutline_{tag}.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    out = run_gdocs(f'gdocs mutate batch {DOC_ID} --file "{bf}" --tab {TAB_ID}')
    print(f"  [{tag}] ({len(ops)} reqs) OK: {out.strip()}", flush=True)


def main():
    # 1. Dump live Outline. tab (t.avot8g27g9t9) and clear old GitHub-.md outline cleanly (user explicitly approved full rebuild!)
    p0 = SCRATCH / "moutline_live_0.json"
    dump_live(p0)
    doc0 = load_doc_json(p0)
    content0 = doc0.get("body", doc0).get("content", [])
    doc_end = content0[-1]["endIndex"]
    print(f"Live Outline. tab endIndex={doc_end}. Rebuilding cleanly for Fundamentals + HLD (no LLD)...", flush=True)

    # 2. Prepare blocks & tables
    blocks = []
    tables = []  # (rows, widths, hdr_rgb)

    blocks.append(("h1", "System Design — Master Outline (Fundamentals & HLD)"))
    blocks.append(("para", "This Google Doc is the single living home for all System Design notes. Everything is organized into two main parts: Part 1 (Fundamentals) and Part 2 (High-Level Design). Low-Level Design (LLD) is kept separate elsewhere and is intentionally excluded here."))
    tables.append((OVERVIEW_ROWS, [110.0, 210.0, 88.0, 290.0], NAVY_RGB))
    blocks.append(("tbl_ph", f"__MO_TBL_{len(tables) - 1}__"))

    blocks.append(("h2", "Part 1: Fundamentals (6 Live Tabs + 10 Suggested Additions)"))
    blocks.append(("para", "Rows 1.1–1.6 already have live tabs under '1.Fundamentals'. Rows 1.7–1.16 are recommended new Fundamentals tabs covering every single-machine, database, serialization, testing, and cloud foundation before jumping into distributed HLD."))
    tables.append((FUNDAMENTALS_ROWS, [44.0, 210.0, 124.0, 320.0], SLATE_HDR))
    blocks.append(("tbl_ph", f"__MO_TBL_{len(tables) - 1}__"))

    blocks.append(("h2", "Part 2: High-Level Design (HLD) — 9-Pillar Roadmap (72 Topics)"))
    blocks.append(("para", "High-Level Design focuses on how you scale, store, move, cache, protect, and observe systems across many machines—ending with 16 real-world system designs and 4 modern Data/SaaS/AI topics. Pillars 2.1 and 2.3 already have child tabs under '2. HLD'; Pillars 2.2 and 2.4–2.9 are suggested new child tabs."))
    tables.append((HLD_SUMMARY_ROWS, [52.0, 206.0, 140.0, 300.0], NAVY_RGB))
    blocks.append(("tbl_ph", f"__MO_TBL_{len(tables) - 1}__"))

    all_pillars = list(HLD_PILLARS) + [EXTRA_HLD_PILLAR]
    all_colors = list(PILLAR_COLORS) + [EXTRA_PILLAR_COLOR]
    for p_idx, (title, desc, rows_data) in enumerate(all_pillars):
        # Prefix pillar H2 with 2.1 .. 2.9 so it nests cleanly under Part 2: HLD
        p_num = p_idx + 1
        clean_title = title.split(". ", 1)[1] if ". " in title else title
        blocks.append(("h2", f"2.{p_num} {clean_title}"))
        blocks.append(("para", desc))
        tbl_rows = [["#", "HLD Topic", "Status", "What It Covers in Simple Words"]] + [list(r) for r in rows_data]
        tables.append((tbl_rows, [44.0, 214.0, 74.0, 366.0], all_colors[p_idx]))
        blocks.append(("tbl_ph", f"__MO_TBL_{len(tables) - 1}__"))

    full_text = ""
    meta = []
    for kind, txt in blocks:
        rs = len(full_text)
        full_text += txt + "\n"
        re_end = len(full_text)
        meta.append((rs, re_end, kind))

    reqs = []
    if doc_end > 2:
        reqs.append({"deleteContentRange": {"range": {"startIndex": 1, "endIndex": doc_end - 1, "tabId": TAB_ID}}})
    reqs.append({"insertText": {"location": {"index": 1, "tabId": TAB_ID}, "text": full_text}})
    # Reset base style
    reqs.append({
        "updateParagraphStyle": {
            "range": {"startIndex": 1, "endIndex": 1 + len(full_text), "tabId": TAB_ID},
            "paragraphStyle": {
                "namedStyleType": "NORMAL_TEXT",
                "alignment": "START",
                "spaceAbove": {"magnitude": 0, "unit": "PT"},
                "spaceBelow": {"magnitude": 8, "unit": "PT"},
            },
            "fields": "namedStyleType,alignment,spaceAbove,spaceBelow,shading,borderLeft",
        }
    })
    reqs.append({
        "updateTextStyle": {
            "range": {"startIndex": 1, "endIndex": 1 + len(full_text), "tabId": TAB_ID},
            "textStyle": {"bold": False, "italic": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}},
            "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
        }
    })
    for rs, re_end, kind in meta:
        s, e = 1 + rs, 1 + re_end
        if kind == "h1":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "namedStyleType": "HEADING_1",
                        "shading": {"backgroundColor": {"color": {"rgbColor": NAVY_RGB}}},
                        "spaceAbove": {"magnitude": 12, "unit": "PT"},
                        "spaceBelow": {"magnitude": 12, "unit": "PT"},
                    },
                    "fields": "namedStyleType,shading,spaceAbove,spaceBelow",
                }
            })
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID},
                    "textStyle": {"bold": True, "fontSize": {"magnitude": 22, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": WHITE_RGB}}},
                    "fields": "bold,fontSize,foregroundColor",
                }
            })
        elif kind == "h2":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "namedStyleType": "HEADING_2",
                        "shading": {"backgroundColor": {"color": {"rgbColor": H2_BG_RGB}}},
                        "borderLeft": H2_BORDER,
                        "spaceAbove": {"magnitude": 20, "unit": "PT"},
                        "spaceBelow": {"magnitude": 8, "unit": "PT"},
                    },
                    "fields": "namedStyleType,shading,borderLeft,spaceAbove,spaceBelow",
                }
            })
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID},
                    "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": H2_TEXT_RGB}}},
                    "fields": "bold,foregroundColor",
                }
            })
    send_raw(reqs, "text")

    # 3. Live dump -> create all 11 tables (descending index, keeping Rule 44 blank line!)
    p1 = SCRATCH / "moutline_live_1.json"
    dump_live(p1)
    doc1 = load_doc_json(p1)
    ph_locs = []
    for el in doc1.get("body", doc1).get("content", []):
        if "paragraph" not in el:
            continue
        txt = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"].get("elements", [])).strip()
        if txt.startswith("__MO_TBL_") and txt.endswith("__"):
            t_idx = int(txt[len("__MO_TBL_"):-2])
            ph_locs.append((el["startIndex"], el["endIndex"], t_idx))
    ph_locs.sort(key=lambda x: x[0], reverse=True)
    assert len(ph_locs) == len(tables), f"Found {len(ph_locs)} table placeholders, expected {len(tables)}"

    cr_reqs = []
    for s, e, t_idx in ph_locs:
        rows, _, _ = tables[t_idx]
        cr_reqs.append({"deleteContentRange": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID}}})
        cr_reqs.append({"insertTable": {"rows": len(rows), "columns": len(rows[0]), "location": {"index": s, "tabId": TAB_ID}}})
    send_raw(cr_reqs, "tbl_create")

    # 4. Live dump -> populate all 11 tables with 698pt widths, borders, padding, MIDDLE alignment, header & zebra shading
    p2 = SCRATCH / "moutline_live_2.json"
    dump_live(p2)
    doc2 = load_doc_json(p2)
    tbl_els = [el for el in doc2.get("body", doc2).get("content", []) if "table" in el]
    assert len(tbl_els) == len(tables), f"Found {len(tbl_els)} tables, expected {len(tables)}"

    pop_reqs = []
    for tbl_el, (rows, widths, hdr_rgb) in reversed(list(zip(tbl_els, tables))):
        ts = tbl_el["startIndex"]
        nr, nc = len(rows), len(rows[0])
        for c_i, w_pt in enumerate(widths):
            pop_reqs.append({
                "updateTableColumnProperties": {
                    "tableStartLocation": {"index": ts, "tabId": TAB_ID},
                    "columnIndices": [c_i],
                    "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}},
                    "fields": "width,widthType",
                }
            })
        pop_reqs.append({
            "updateTableCellStyle": {
                "tableRange": {
                    "tableCellLocation": {"tableStartLocation": {"index": ts, "tabId": TAB_ID}, "rowIndex": 0, "columnIndex": 0},
                    "rowSpan": nr,
                    "columnSpan": nc,
                },
                "tableCellStyle": {
                    "paddingTop": {"magnitude": 5, "unit": "PT"},
                    "paddingBottom": {"magnitude": 5, "unit": "PT"},
                    "paddingLeft": {"magnitude": 8, "unit": "PT"},
                    "paddingRight": {"magnitude": 8, "unit": "PT"},
                    "contentAlignment": "MIDDLE",
                    "borderTop": CELL_BORDER,
                    "borderBottom": CELL_BORDER,
                    "borderLeft": CELL_BORDER,
                    "borderRight": CELL_BORDER,
                },
                "fields": "paddingTop,paddingBottom,paddingLeft,paddingRight,contentAlignment,borderTop,borderBottom,borderLeft,borderRight",
            }
        })
        for r_i in range(nr - 1, -1, -1):
            bg = hdr_rgb if r_i == 0 else (WHITE_RGB if r_i % 2 == 1 else ZEBRA_BG)
            pop_reqs.append({
                "updateTableCellStyle": {
                    "tableRange": {
                        "tableCellLocation": {"tableStartLocation": {"index": ts, "tabId": TAB_ID}, "rowIndex": r_i, "columnIndex": 0},
                        "rowSpan": 1,
                        "columnSpan": nc,
                    },
                    "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}},
                    "fields": "backgroundColor",
                }
            })
            row_el = tbl_el["table"]["tableRows"][r_i]
            for c_i in range(nc - 1, -1, -1):
                ct = rows[r_i][c_i]
                if not ct:
                    continue
                first_p = next(pe for pe in row_el["tableCells"][c_i]["content"] if "paragraph" in pe)
                pop_reqs.append({"insertText": {"location": {"index": first_p["startIndex"], "tabId": TAB_ID}, "text": ct}})

    for ci in range(0, len(pop_reqs), 400):
        send_raw(pop_reqs[ci:ci + 400], f"tbl_pop_{ci // 400}")

    # 5. Live dump -> Rule 50 cell text styling from exact live indices!
    p3 = SCRATCH / "moutline_live_3.json"
    dump_live(p3)
    doc3 = load_doc_json(p3)
    tbl_els3 = [el for el in doc3.get("body", doc3).get("content", []) if "table" in el]
    style_reqs = []
    for tbl_el in tbl_els3:
        for r_i, row_el in enumerate(tbl_el["table"]["tableRows"]):
            for c_i, cell_el in enumerate(row_el["tableCells"]):
                for pe in cell_el["content"]:
                    if "paragraph" not in pe or pe["endIndex"] - 1 <= pe["startIndex"]:
                        continue
                    if r_i == 0:
                        ts = {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": WHITE_RGB}}}
                    elif c_i == 0:
                        ts = {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}}
                    else:
                        ts = {"bold": False, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}}
                    style_reqs.append({
                        "updateTextStyle": {
                            "range": {"startIndex": pe["startIndex"], "endIndex": pe["endIndex"] - 1, "tabId": TAB_ID},
                            "textStyle": ts,
                            "fields": "bold,fontSize,foregroundColor",
                        }
                    })
    for ci in range(0, len(style_reqs), 400):
        send_raw(style_reqs[ci:ci + 400], f"tbl_style_{ci // 400}")

    print("MASTER OUTLINE TAB (t.avot8g27g9t9) REBUILT CLEANLY!", flush=True)


if __name__ == "__main__":
    main()
