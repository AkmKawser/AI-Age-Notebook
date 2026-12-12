import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json
from enforce_rule45_media import CANONICAL_MEDIA
from reorder_note_steps import RULE60_STEPS

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.n5w6y293ippa"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

# Exact Claude Section 3.1 / Rule 56 RGB tokens
NAVY_RGB = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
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

# Distinctive colored pillar headers matching Security_and_IAM catalog tables
PILLAR_COLORS = [
    {"red": 0.278, "green": 0.329, "blue": 0.412},  # 1. Slate
    {"red": 0.110, "green": 0.310, "blue": 0.851},  # 2. Royal Blue
    {"red": 0.059, "green": 0.459, "blue": 0.431},  # 3. Teal
    {"red": 0.490, "green": 0.231, "blue": 0.929},  # 4. Purple
    {"red": 0.710, "green": 0.329, "blue": 0.039},  # 5. Amber
    {"red": 0.749, "green": 0.071, "blue": 0.239},  # 6. Crimson
    {"red": 0.078, "green": 0.502, "blue": 0.239},  # 7. Emerald
    {"red": 0.122, "green": 0.231, "blue": 0.541},  # 8. Navy
]

PILLAR_9_COLOR = {"red": 0.357, "green": 0.173, "blue": 0.435}  # 9. Deep Plum

HLD_OVERVIEW_ROWS = [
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

HLD_PILLAR_9 = (
    "9. Modern Data, SaaS & AI Systems HLD (Suggested Advanced Pillar)",
    "Modern senior system design topics that go beyond classic web apps—covering analytics pipelines, recommendations, AI/RAG systems, and multi-tenant SaaS.",
    [
        ("9.1", "Data Pipelines, Data Lakes & Warehouses (ETL / ELT)", "Suggested", "Moving data from app databases into analytics platforms (Spark, BigQuery, Snowflake) without slowing down users."),
        ("9.2", "Recommendation & Ranking Systems", "Suggested", "How feeds and shops pick what to show you next using candidate generation, feature stores, and fast ranking."),
        ("9.3", "LLM & RAG System Design", "Suggested", "Building production AI apps with embeddings, Vector Databases, semantic caching, guardrails, and token streaming."),
        ("9.4", "Multi-Tenant SaaS Architecture", "Suggested", "Serving thousands of companies safely on shared infrastructure—tenant isolation, noisy-neighbor defense, and billing metering."),
    ],
)

HLD_PILLARS = [
    (
        "1. Distributed Systems Foundations",
        "The core rules of how many computers work together as one system—and why networks, clocks, and failures make that hard. (Child tab: Distributed Systems)",
        [
            ("1.1", "What is a Distributed System?", "Planned", "Why we split work across many machines, and the 8 common network myths (Fallacies)."),
            ("1.2", "Vertical vs. Horizontal Scaling (Amdahl's & USL)", "Planned", "Buying one bigger server vs. adding many small servers—plus Amdahl's Law and Gunther's USL explaining why adding servers can eventually slow you down."),
            ("1.3", "Latency, Throughput & Tail Latency (p50/p95/p99)", "Planned", "Why averages lie, how slow tail requests add up across services, and Little's Law."),
            ("1.4", "Back-of-the-Envelope Capacity Math", "Planned", "Quick ways to estimate QPS, storage, RAM, and network bandwidth before you design."),
            ("1.5", "Availability Math (99.9% to 99.999%) & RPO/RTO", "Planned", "How much downtime 'nines' allow, plus how much data loss and recovery time a system can tolerate."),
            ("1.6", "CAP & PACELC Theorems", "Planned", "What your system must choose when a network cable breaks—and during normal traffic too."),
            ("1.7", "Consistency Models (Strong, Causal, Eventual)", "Planned", "How fresh data looks to different users when copies live on many machines."),
            ("1.8", "Time, Clocks & Ordering (NTP, Lamport, Vector, TrueTime)", "Planned", "Why computer clocks drift apart and how distributed databases still agree on event order."),
            ("1.9", "Quorums, Split-Brain & Fencing Tokens", "Planned", "Using voting math (W + R > N) and fencing tokens so two leaders never corrupt data."),
            ("1.10", "Consensus & Coordination (Raft, Paxos, ZAB, BFT vs. CFT)", "Planned", "How a cluster safely elects one leader and agrees on state (Raft, Paxos, ZAB, etcd, Consul, ZooKeeper) plus Crash-Fault vs. Byzantine Fault Tolerance."),
        ],
    ),
    (
        "2. Traffic Ingress, Edge & Load Balancing",
        "How user requests travel across the internet, hit the closest edge server, and get spread safely across healthy backend machines.",
        [
            ("2.1", "Global Traffic Routing (GeoDNS, Anycast, BGP)", "Planned", "Sending users in Asia, Europe, and the US to the nearest healthy data center."),
            ("2.2", "CDNs & Edge Caching (PoPs, Origin Shield, DSA, Edge Workers)", "Planned", "Serving images, videos, and dynamic pages (DSA, Cloudflare Workers) from edge servers close to the user."),
            ("2.3", "Layer 4 vs. Layer 7 Load Balancing & DSR", "Planned", "Fast packet forwarding (IPVS, Maglev, Direct Server Return) vs. smart HTTP routing by URL, headers, and cookies (Envoy, Nginx, HAProxy)."),
            ("2.4", "Load-Balancing Algorithms & Consistent Hashing", "Planned", "Round Robin, Least Connections, Power of Two Choices, and Consistent Hashing with virtual nodes."),
            ("2.5", "High Availability, Health Checks & Failover", "Planned", "Keeping traffic flowing with active/passive health checks, flap damping, floating VIPs, and Active-Active vs. Active-Passive failover."),
            ("2.6", "API Gateways vs. Service Mesh Ingress", "Planned", "One front door for auth, routing, and logging vs. sidecar proxies inside a cluster."),
            ("2.7", "Distributed Rate Limiting & Load Shedding", "Planned", "Protecting servers from traffic spikes using Token Bucket, Sliding Window, and Redis Lua."),
            ("2.8", "DDoS Protection, WAF & Bot Mitigation at the Edge", "Suggested", "Stopping L3/L4 packet floods and L7 bot storms at the edge (WAF, challenge gates, IP reputation) before they hit backend servers."),
        ],
    ),
    (
        "3. Scaling Databases & Distributed Storage",
        "How you pick the right database, how storage engines write bytes to disk, and how you split and copy huge datasets across many servers. (Child tab: Scaling Databases)",
        [
            ("3.1", "Choosing the Right Database (SQL vs. NoSQL Families)", "Planned", "When to pick Relational, Document, Key-Value, Wide-Column, Graph, Time-Series, or Vector DBs."),
            ("3.2", "Storage Engines: B+ Trees vs. LSM-Trees", "Planned", "How Postgres/MySQL (B+ Trees, page cache, write amplification) vs. RocksDB/Cassandra (WAL, MemTable, SSTables, Bloom Filters, Compaction) work."),
            ("3.3", "Single-Leader & Multi-Leader Replication", "Planned", "Scaling reads with replicas, handling replication lag, and fixing write conflicts (LWW vs. CRDTs)."),
            ("3.4", "Leaderless Replication (Dynamo-Style)", "Planned", "How Cassandra and DynamoDB stay writable during outages using sloppy quorums and read repair."),
            ("3.5", "Partitioning / Sharding & Hot Keys", "Planned", "Splitting giant tables by Range, Hash, or Directory lookup, rebalancing shards, and handling celebrity hot keys."),
            ("3.6", "Scatter-Gather Queries & Distributed Pagination", "Planned", "Why OFFSET breaks across shards and how cursor-based pagination solves it cleanly."),
            ("3.7", "Distributed Transactions (2PC / 3PC vs. Saga vs. Outbox + CDC)", "Planned", "Keeping data in sync across multiple services without locking everything up."),
            ("3.8", "Object Storage (S3) & Search Engines (Elasticsearch)", "Planned", "Storing huge files cheaply and searching billions of documents with inverted indexes."),
            ("3.9", "Zero-Downtime Schema Migrations & Live Backfills", "Suggested", "Changing giant production tables safely (expand-and-contract, dual writes, online DDL) without locking live traffic."),
        ],
    ),
    (
        "4. Distributed Caching & Locking",
        "How you keep hot data in fast memory so databases stay calm—and how you stop cache outages from taking down your whole site.",
        [
            ("4.1", "Multi-Tier Caching (Browser, CDN, Local, Redis)", "Planned", "Where to place each cache layer and how they work together from phone to database."),
            ("4.2", "Cache Read/Write Patterns & Eviction (LRU, LFU, SLRU, ARC)", "Planned", "Cache-Aside, Read/Write-Through, Write-Behind, Refresh-Ahead, and how caches decide what to drop when full."),
            ("4.3", "Cache Failure Modes (Stampede, Penetration, Avalanche)", "Planned", "Stopping thundering herds (XFetch & mutex locks), fake-key floods (Bloom Filters), and mass expiry storms (TTL jitter)."),
            ("4.4", "Cache Invalidation & Keeping Data Fresh", "Planned", "Why invalidation is hard—using TTLs, versioned keys, and CDC events to avoid stale reads."),
            ("4.5", "Distributed Locks (Redlock, etcd/ZooKeeper, Advisory Locks)", "Planned", "Letting only one server run a critical job at a time—and why you still need fencing tokens."),
        ],
    ),
    (
        "5. Messaging, Queues & Stream Processing",
        "How services talk without waiting on each other, absorb huge traffic bursts, and process live data streams in real time.",
        [
            ("5.1", "Task Queues (RabbitMQ / SQS) vs. Commit Logs (Kafka / Pulsar)", "Planned", "When to use a simple job queue vs. a replayable partitioned event log (Kafka, Apache Pulsar separated storage)."),
            ("5.2", "Kafka Internals (Partitions, Consumer Groups, Zero-Copy)", "Planned", "How Kafka moves millions of messages per second using sequential disk writes and sendfile."),
            ("5.3", "Delivery Guarantees (At-Most, At-Least, Exactly-Once)", "Planned", "Handling retries, duplicate messages, Dead-Letter Queues (DLQs), and idempotency keys."),
            ("5.4", "Backpressure & Queue-Based Load Leveling", "Planned", "Stopping fast senders from drowning slow workers during sudden traffic spikes."),
            ("5.5", "Real-Time Stream Processing (Flink, Windows, Watermarks)", "Planned", "Counting and joining live events with tumbling/sliding/session windows and late-data watermarks."),
            ("5.6", "Change Data Capture (CDC / Debezium)", "Planned", "Turning database WAL changes into reliable real-time streams for search, caches, and analytics."),
            ("5.7", "Workflow Orchestration Engines (Temporal / Step Functions)", "Suggested", "Running reliable multi-step or multi-day business workflows with durable state, timers, and automatic crash recovery."),
        ],
    ),
    (
        "6. Resilience & Fault Tolerance",
        "Designing systems that expect servers, networks, and dependencies to fail—and keep serving users smoothly anyway.",
        [
            ("6.1", "Failure Modes (Partial Failures, Cascading & Retry Storms)", "Planned", "How one slow downstream database can accidentally freeze every upstream service."),
            ("6.2", "Timeouts & Deadline Propagation", "Planned", "Setting strict time budgets so a request stops immediately once the caller has given up."),
            ("6.3", "Retries with Exponential Backoff & Full Jitter", "Planned", "Retrying safely without hammering a recovering server all at the exact same millisecond."),
            ("6.4", "Circuit Breakers & Bulkheads", "Planned", "Tripping open on failing dependencies and isolating thread/connection pools per service."),
            ("6.5", "Graceful Degradation & Multi-Region Active-Active", "Planned", "Serving cached/reduced results during outages and surviving a full cloud region failure."),
            ("6.6", "Chaos Engineering & Disaster Recovery Drills", "Planned", "Testing failures on purpose in production (Chaos Mesh) before real outages happen."),
            ("6.7", "Cell-Based Architecture & Blast-Radius Isolation", "Suggested", "Splitting a global service into independent cells (AWS/Slack style) so a bad deploy or poison pill hits 1% of users, not 100%."),
        ],
    ),
    (
        "7. Observability, Deployment & Operations",
        "How engineers see inside a live distributed system, find bugs in minutes, and ship new code safely to millions of users.",
        [
            ("7.1", "Metrics (Prometheus, Grafana, RED & USE Methods)", "Planned", "Tracking Rate, Errors, Duration, and machine saturation to spot trouble early."),
            ("7.2", "Structured Logging & Correlation IDs", "Planned", "Connecting log lines across 20 microservices with one shared request ID (ELK / OpenSearch)."),
            ("7.3", "Distributed Tracing (OpenTelemetry & Jaeger)", "Planned", "Following one user click across every service hop with W3C traceparent spans."),
            ("7.4", "SLIs, SLOs, Error Budgets & MTTD / MTTR", "Planned", "Measuring real user happiness, tracking Mean Time to Detect/Repair, and balancing features vs. reliability."),
            ("7.5", "Safe Deployments & Deep vs. Shallow Health Probes", "Planned", "Liveness/readiness probes, Blue-Green, Canary rollouts, Feature Flags, and automatic rollback if error rates jump."),
            ("7.6", "Autoscaling (HPA, Queue-Depth & Predictive Scaling)", "Planned", "Adding and removing servers automatically based on CPU, latency, or queue backlog."),
        ],
    ),
    (
        "8. Real-World HLD Case Studies (16 End-to-End Blueprints)",
        "Putting Pillars 1–7 together to design real production systems from scratch—the exact systems asked in senior interviews.",
        [
            ("8.1", "URL Shortener (TinyURL / Bitly)", "Planned", "Base62 keys, Key Generation Service, heavy read caching, and 301 vs. 302 redirects."),
            ("8.2", "Distributed Unique ID Generator (Snowflake / UUIDv7)", "Planned", "Generating millions of time-sorted unique 64-bit IDs per second without one central DB."),
            ("8.3", "Distributed Rate Limiter", "Planned", "Blocking abuse across global edge servers using Redis Lua sliding windows."),
            ("8.4", "Social Media News Feed (Twitter / Instagram)", "Planned", "Push vs. Pull fan-out, hybrid celebrity handling, and fast timeline caching."),
            ("8.5", "Real-Time Chat & Messaging (WhatsApp / Discord)", "Planned", "WebSocket gateways, online presence servers, message ordering, and offline delivery."),
            ("8.6", "Global Video Streaming (YouTube / Netflix)", "Planned", "Chunked uploads, parallel HLS/DASH video transcoding, and multi-tier CDN delivery."),
            ("8.7", "Ride-Hailing & Geo-Matching (Uber / Lyft)", "Planned", "Spatial indexes (Quadtree, S2, H3), live driver GPS updates, and fast rider matching."),
            ("8.8", "Flash Sale & High-Concurrency Ticketing (Ticketmaster)", "Planned", "Virtual waiting rooms, Redis stock holds, and preventing double-booking under spikes."),
            ("8.9", "Payment System & Financial Ledger (Stripe)", "Planned", "Double-entry accounting, strict idempotency keys, and zero-data-loss state machines."),
            ("8.10", "Cloud File Storage & Sync (Google Drive / Dropbox)", "Planned", "Splitting files into content-hashed chunks, delta sync, and real-time conflict handling."),
            ("8.11", "Web Crawler & Search Engine (Google Search)", "Planned", "Distributed crawl frontier, URL dedup (Bloom Filters), inverted index, and ranking."),
            ("8.12", "Distributed Key-Value Store (DynamoDB / Cassandra)", "Planned", "Consistent hashing ring, gossip membership, sloppy quorums, and LSM compaction."),
            ("8.13", "Scalable Notification System (Push, SMS, Email)", "Planned", "Priority queues, user preferences, rate caps, provider failover, and retry tracking."),
            ("8.14", "Distributed Job Scheduler & Cron", "Planned", "Running millions of delayed/recurring jobs reliably with leases and at-least-once safety."),
            ("8.15", "Collaborative Real-Time Editor (Google Docs / Notion)", "Suggested", "Conflict-free live multi-user typing using Operational Transformation (OT) vs. CRDTs, WebSockets, and version history."),
            ("8.16", "Ad Click Aggregator & Real-Time Metrics Pipeline", "Suggested", "Counting billions of events per second accurately using Kafka, Flink tumbling windows, dedup, and OLAP DBs (ClickHouse/Pinot)."),
        ],
    ),
]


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
    bf = SCRATCH / f"hld_{tag}.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    out = run_gdocs(f'gdocs mutate batch {DOC_ID} --file "{bf}" --tab {TAB_ID}')
    print(f"  [{tag}] ({len(ops)} reqs) OK: {out.strip()}", flush=True)


def main():
    # 1. Live dump t.n5w6y293ippa to get exact end index (preserve existing user text!)
    p0 = SCRATCH / "hld_live_0.json"
    dump_live(p0)
    doc0 = load_doc_json(p0)
    content0 = doc0.get("body", doc0).get("content", [])
    insert_at = content0[-1]["endIndex"] - 1
    print(f"Current tab end index: {insert_at}. Building 9-Pillar HLD Outline (72 topics) + Rule 60 table...", flush=True)

    # 2. Build text + placeholders
    blocks = []  # (kind, text)
    tables = []  # (rows, col_widths, hdr_rgb)

    blocks.append(("h1", "2. HLD: High-Level Design Master Outline & Catalog"))
    blocks.append(("para", "This tab is your complete High-Level Design (HLD) roadmap synced with the master Outline. It covers all 72 HLD topics across 9 pillars—from distributed systems math up to 16 real-world system designs and modern Data/AI/SaaS architectures. Topics already covered in 1.Fundamentals (Networking, Security & IAM, API Design, Architecture Styles & Patterns) are kept out so there is zero repetition."))

    blocks.append(("h2", "9-Pillar HLD Overview (72 Topics)"))
    blocks.append(("para", "Distributed Systems and Scaling Databases already have their own child tabs under 2. HLD. The other pillars are ready to become child tabs as we write each group of notes."))
    tables.append((HLD_OVERVIEW_ROWS, [48.0, 210.0, 150.0, 290.0], NAVY_RGB))
    blocks.append(("tbl_ph", f"__HLD_TBL_{len(tables) - 1}__"))

    blocks.append(("h2", "21-Step Study Note Standard (Rule 60)"))
    blocks.append(("para", "Every HLD note in this tab follows the 21 steps below in exact order. Each step specifies whether it uses a Diagram, a Table, or No diagram (Rules 45, 60 & 62)."))
    r60_rows = [["#", "Step", "Diagram?", "Description"]] + [[r[0], r[1], CANONICAL_MEDIA[int(r[0])], r[3]] for r in RULE60_STEPS]
    tables.append((r60_rows, [34.0, 170.0, 119.0, 375.0], NAVY_RGB))
    blocks.append(("tbl_ph", f"__HLD_TBL_{len(tables) - 1}__"))

    all_pillars = list(HLD_PILLARS) + [HLD_PILLAR_9]
    all_colors = list(PILLAR_COLORS) + [PILLAR_9_COLOR]

    for p_idx, (title, desc, rows_data) in enumerate(all_pillars):
        blocks.append(("h2", title))
        blocks.append(("para", desc))
        tbl_rows = [["#", "Topic", "Status", "What it covers in simple words"]] + [list(r) for r in rows_data]
        tables.append((tbl_rows, [44.0, 210.0, 74.0, 370.0], all_colors[p_idx]))
        blocks.append(("tbl_ph", f"__HLD_TBL_{len(tables) - 1}__"))

    leading_offset = 0 if insert_at == 1 else 1
    full_text = "" if insert_at == 1 else "\n"
    meta = []
    for kind, txt in blocks:
        rs = len(full_text)
        full_text += txt + "\n"
        re_end = len(full_text)
        meta.append((rs, re_end, kind))

    reqs = [{"insertText": {"location": {"index": insert_at, "tabId": TAB_ID}, "text": full_text}}]
    # Base reset
    reqs.append({
        "updateParagraphStyle": {
            "range": {"startIndex": insert_at + leading_offset, "endIndex": insert_at + len(full_text), "tabId": TAB_ID},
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
            "range": {"startIndex": insert_at + leading_offset, "endIndex": insert_at + len(full_text), "tabId": TAB_ID},
            "textStyle": {"bold": False, "italic": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}},
            "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
        }
    })
    for rs, re_end, kind in meta:
        s, e = insert_at + rs, insert_at + re_end
        if kind == "h1":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "namedStyleType": "HEADING_1",
                        "shading": {"backgroundColor": {"color": {"rgbColor": NAVY_RGB}}},
                        "spaceAbove": {"magnitude": 24, "unit": "PT"},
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
    send_raw(reqs, "outline_text")

    # 3. Live dump -> create all 9 tables (descending index, keeping Rule 44 blank line after each!)
    p1 = SCRATCH / "hld_live_1.json"
    dump_live(p1)
    doc1 = load_doc_json(p1)
    ph_locs = []
    for el in doc1.get("body", doc1).get("content", []):
        if "paragraph" not in el:
            continue
        txt = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"].get("elements", [])).strip()
        if txt.startswith("__HLD_TBL_") and txt.endswith("__"):
            t_idx = int(txt[len("__HLD_TBL_"):-2])
            ph_locs.append((el["startIndex"], el["endIndex"], t_idx))
    ph_locs.sort(key=lambda x: x[0], reverse=True)
    assert len(ph_locs) == len(tables), f"Found {len(ph_locs)} table placeholders, expected {len(tables)}"

    cr_reqs = []
    for s, e, t_idx in ph_locs:
        rows, _, _ = tables[t_idx]
        cr_reqs.append({"deleteContentRange": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID}}})
        cr_reqs.append({"insertTable": {"rows": len(rows), "columns": len(rows[0]), "location": {"index": s, "tabId": TAB_ID}}})
    send_raw(cr_reqs, "outline_tbl_create")

    # 4. Live dump -> populate cells, 698pt column widths, borders, padding, MIDDLE alignment, header & zebra bg
    p2 = SCRATCH / "hld_live_2.json"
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

    # Send in chunks of 400
    for ci in range(0, len(pop_reqs), 400):
        send_raw(pop_reqs[ci:ci + 400], f"outline_tbl_pop_{ci // 400}")

    # 5. Live dump -> Rule 50 cell text styling from exact live indices!
    p3 = SCRATCH / "hld_live_3.json"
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
        send_raw(style_reqs[ci:ci + 400], f"outline_tbl_style_{ci // 400}")

    print("HLD MASTER OUTLINE & 9-PILLAR CATALOG (72 TOPICS) COMPLETE IN t.n5w6y293ippa!", flush=True)


if __name__ == "__main__":
    main()
