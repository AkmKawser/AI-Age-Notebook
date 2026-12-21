"""Publish 1.6.7 — 0.7 Technology Stack Selection (1324TP0Ddn97tmI4bvRkkXQOVGVI_pyx5VhkEG6lpgR0)
using the brand-new Rule 106 9-Section Catalog Note Standard (zero filler!) and 100% Universal-Rule compliance:
  Rules 44, 50, 54, 56, 58, 64, 83, 86, 88, 100, 101, 102, 103, 104, 106.
"""

import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_requirements_series as rs

DOC_ID = "1324TP0Ddn97tmI4bvRkkXQOVGVI_pyx5VhkEG6lpgR0"


def build_items() -> tuple[str, list[dict]]:
    title = "0.7 Technology Stack Selection"
    subtitle = "1. Fundamentals  ·  System Requirements  ·  9-Section Catalog Note (Rule 106)"
    items = [
        {"kind": "h1", "text": f"{title}\v{subtitle}"},
        {"kind": "p", "text": "Catalog Reference & Decision Matrix (Rule 106) — structured comparison tables, real trade-offs, selection rules, anti-patterns, and an ADR template covering all 6 stack layers. Synthesizes 100% of the restored archive guide Technology_Stack_Selection_Guide.md [1]."},

        {"kind": "h2", "text": "1. Scope & Quick-Jump Index"},
        {"kind": "p", "text": "Technology selection is not about picking the newest, trendiest tool—it is constraint satisfaction and risk management. Evaluate every problem across 5 engineering dimensions (I/O vs. CPU workload, Data relationships & access patterns, Latency/Throughput SLA, Developer velocity vs. type safety, and Total Cost of Ownership) before picking tools."},
        {"kind": "tbl", "widths": [155, 295, 198], "rows": [
            ["Section", "What You Will Find", "Best Used When"],
            ["2. Visual Landscape", "All 6 stack layers & major tools at a glance", "Starting any new system design"],
            ["3. Master Matrix", "Side-by-side layer comparison (Pros, Limits, Cost)", "Shortlisting 2–3 options fast"],
            ["4. Layer Deep-Dives", "Backend, DB, Cache, Messaging, Frontend, Cloud", "Comparing specific technologies"],
            ["5. Decision Tree", "If X → Pick Y rules + PoC/ADR workflow", "System design interviews & RFCs"],
            ["6. Starter Combos", "Proven Solo MVP, Growth SaaS & Enterprise stacks", "Picking a cohesive whole stack"],
            ["7. Selection Traps", "RDD, premature microservices, one-DB fallacy", "Sanity-checking an RFC"],
        ]},

        {"kind": "h2", "text": "2. Visual Landscape Map"},
        {"kind": "img", "file": "ts_01_landscape.png", "w": 500, "h": 207, "cap": "Diagram 1: Full-Stack Technology Landscape (6 Core Layers)"},
        {"kind": "diag_read", "text": "How to read Diagram 1: Scan top row (Frontend → Backend → API/Events) and bottom row (Cache, Database, Hosting) as six independent decision layers."},
        {"kind": "desc", "text": "Diagram 1 Description: This catalog map groups the entire software stack into six selectable layers: Layer 1 Frontend (React, Vue, Svelte), Layer 2 Backend (Go, Java, Node.js, Python, Rust), Layer 3 API/Events (REST, gRPC, Kafka, SQS), Layer 4 Cache (Redis, Memcached), Layer 5 Database (PostgreSQL, MongoDB, DynamoDB), and Layer 6 Hosting (PaaS, Cloud Run, Kubernetes). Takeaway: satisfy each layer's real constraints independently rather than copying hype."},

        {"kind": "h2", "text": "3. Master Comparison Matrix (5-Dimension Evaluation)"},
        {"kind": "tbl", "widths": [132, 168, 178, 170], "rows": [
            ["Stack Layer", "Key Options", "Primary Constraint Driver", "Default Safe Pick"],
            ["Backend Runtime", "Go, Java/Kotlin, Node/TS, Python, Rust", "I/O vs. CPU, GC pauses, hiring pool", "Go or Java / Node.js"],
            ["Primary Database", "Postgres, MySQL, Mongo, Dynamo, Cassandra", "ACID vs. write scale, joins, schema", "PostgreSQL (RDS / Cloud SQL)"],
            ["Cache Layer", "Redis, Memcached, Caffeine (in-process)", "Sub-ms reads, TTL, shared vs. local", "Redis (distributed) / Caffeine"],
            ["API & Messaging", "REST, gRPC, Kafka, Pulsar, RabbitMQ, SQS", "Sync vs. async, replay vs. task queue", "REST (public) / gRPC / SQS"],
            ["Frontend / Mobile", "React/Next, Vue/Nuxt, Svelte, Flutter, RN", "SEO/SSR, bundle size, team skill", "React + Next.js (TypeScript)"],
            ["Cloud & Hosting", "PaaS, Serverless/CaaS, K8s, Cloud IaaS", "Ops headcount, burstiness, compliance", "Render / Cloud Run → ECS/K8s"],
        ]},

        {"kind": "h2", "text": "4. Category Deep-Dive Tables"},
        {"kind": "p", "text": "Layer 1 — Programming Language & Backend Runtime:"},
        {"kind": "tbl", "widths": [112, 168, 194, 174], "rows": [
            ["Runtime", "Best Suited For", "Key Advantages", "Trade-Offs / Avoid When"],
            ["Go", "Microservices, cloud-native, high-throughput APIs", "Fast compile, low memory, goroutines & channels", "Verbose errors, simpler OOP abstractions"],
            ["Java / Kotlin (JVM)", "Enterprise, fintech, large modular systems", "Mature ecosystem, Java 21 virtual threads, great profiling", "Higher initial RAM, JVM warm-up, boilerplate"],
            ["Node.js / TypeScript", "Real-time I/O, B2B SaaS, full-stack teams", "Non-blocking event loop, huge npm, shared FE/BE types", "Blocks on heavy CPU; async/npm churn"],
            ["Python (FastAPI/Django)", "AI/ML backends, data science, internal tools", "Fastest dev velocity, dominant AI/ML ecosystem", "Higher latency, GIL hurdles, higher CPU cost"],
            ["Rust", "Infra, game engines, crypto, OS utilities", "Zero-cost speed, memory safety, no GC pauses", "Steep borrow-checker curve, smaller hiring pool"],
        ]},
        {"kind": "p", "text": "Layer 2 — Database Layer (SQL vs. NoSQL vs. Specialized):"},
        {"kind": "tbl", "widths": [112, 152, 206, 178], "rows": [
            ["Category", "Primary Tools", "When to Choose", "When to Avoid"],
            ["Relational (RDBMS)", "PostgreSQL, MySQL, CockroachDB", "ACID transactions, complex joins, foreign keys, finance", ">100k writes/s on 1 node without sharding"],
            ["Document Store", "MongoDB, DocumentDB", "Semi-structured catalogs, rapid schema evolution", "Heavy multi-table transactional joins"],
            ["Wide-Column", "Cassandra, ScyllaDB, DynamoDB", "Massive horizontal writes (IoT/feeds), multi-region", "Dynamic ad-hoc queries & cross-partition txns"],
            ["In-Memory Store", "Redis, Memcached, Dragonfly", "Sessions, locks, caching, leaderboards, rate limits", "Primary durable store without persistence plan"],
            ["Search Engine", "Elasticsearch, OpenSearch, Meilisearch", "Full-text autocomplete, facets, fuzzy search, logs", "Authoritative source of truth for money"],
        ]},
        {"kind": "p", "text": "Layer 3 — Caching, Layer 4 — Messaging, Layer 5 — Frontend & Layer 6 — Hosting:"},
        {"kind": "tbl", "widths": [128, 158, 198, 164], "rows": [
            ["Sub-Layer", "Primary Tools", "Ideal Scenario & Benefit", "Key Trade-Off"],
            ["In-Process Cache", "Caffeine (Java), Go Cache, lru-cache", "Microsecond static lookups; zero network hop", "Per-pod RAM; drift across replicas"],
            ["Distributed Cache", "Redis, Memcached", "Shared state across 100s of pods; rich structures", "1–3ms network hop; invalidation complexity"],
            ["Sync RPC (Internal)", "gRPC (HTTP/2 + Protobuf)", "Low-latency microservice-to-microservice calls", "Binary payloads; harder browser debugging"],
            ["Sync Web API", "REST (JSON / HTTP)", "Public web/mobile APIs; universal tooling", "Over/under-fetching; verbose JSON"],
            ["Commit Log Stream", "Kafka, Pulsar, Redpanda", "Event sourcing, CDC, replayable audit trails", "Higher operational complexity than SQS"],
            ["Task Queue", "RabbitMQ, AWS SQS, NATS", "Async workers, DLQs, fan-out/topic routing", "Ephemeral delivery; not a replay log"],
            ["Web Frontend", "React/Next, Vue/Nuxt, SvelteKit", "SSR/SSG/ISR (Next), clean SFC (Vue), tiny JS (Svelte)", "Hydration overhead / ecosystem size"],
            ["Mobile Cross-Plat", "Flutter, React Native", "Single codebase for iOS + Android", "Native bridge debugging for edge APIs"],
            ["Hosting & Ops", "PaaS (Render/Fly), Cloud Run, K8s", "Zero-ops MVP → scale-to-zero → full orchestration", "Unit cost at scale vs. DevOps headcount"],
        ]},

        {"kind": "h2", "text": "5. Decision Tree (If X → Pick Y)"},
        {"kind": "img", "file": "ts_02_decision_tree.png", "w": 500, "h": 207, "cap": "Diagram 2: Decision Tree — Choosing Your Stack by Stage"},
        {"kind": "diag_read", "text": "How to read Diagram 2: Start at the top 5-Dimension Vector box, then follow the branch matching your current stage (MVP, SaaS, or High Scale) down to the ADR lock."},
        {"kind": "desc", "text": "Diagram 2 Description: This decision tree maps system constraints directly to recommended stacks. MVP projects prioritize velocity (Next.js + FastAPI/Node + Postgres + PaaS). Balanced Growth SaaS shifts to strong typing & caching (React + Go/Spring Boot + Postgres + Redis + Cloud Run). High Scale / Low Latency adopts binary RPC, distributed streaming, and orchestrated containers (Go/Rust/Java + gRPC + sharded DB + Kafka + Kubernetes). Lock every major choice with a 1-page PoC and ADR."},
        {"kind": "code", "text": (
            "# ADR-001: Primary Relational Database (Template from Archive)\n"
            "  Status: Accepted  |  Drivers: ACID, 5k->25k TPS, JSONB, Team Skill\n"
            "  Options: 1) PostgreSQL (RDS)  2) MySQL (Aurora)  3) MongoDB\n"
            "  Chosen: PostgreSQL — ACID + native JSONB + PgBouncer pooling\n"
            "  Trade-Off: Manual sharding/partitioning needed past ~30k writes/s"
        )},

        {"kind": "h2", "text": "6. Recommended Real-World Combos"},
        {"kind": "img", "file": "ts_03_combos.png", "w": 500, "h": 196, "cap": "Diagram 3: Proven Starter Combos Across Growth Stages"},
        {"kind": "diag_read", "text": "How to read Diagram 3: Follow left to right as your product grows—start with Solo MVP and promote individual layers only when telemetry demands it."},
        {"kind": "desc", "text": "Diagram 3 Description: This progression chart shows three battle-tested technology combinations. Solo MVP ($0–$50/mo) pairs TypeScript + Next.js + Supabase for maximum speed with minimal ops. Growth SaaS adds dedicated backend reliability (Go/Java + PostgreSQL + Redis + Cloud Run/ECS). Enterprise / High Scale introduces multi-region Kubernetes, Kafka event streaming, and polyglot databases. Takeaway: never start on the far right before traffic justifies the operational tax."},

        {"kind": "h2", "text": "7. Common Selection Traps & Anti-Patterns"},
        {"kind": "tbl", "widths": [182, 232, 234], "rows": [
            ["Anti-Pattern", "Why It Hurts", "Better Approach"],
            ["Resume-Driven Dev (RDD)", "Picks hype tools that don't fit requirements", "Score options on the 5-Dimension Vector"],
            ["Premature Microservices", "15 services × 5 languages kill small teams", "Start as a clean modular monolith"],
            ["One-DB-Fits-All Fallacy", "Forces joins in Mongo or metrics in Postgres", "Add specialized stores only for clear gaps"],
            ["Ignoring Team Competency", "Choosing Rust for an all-Python team tanks velocity", "Weight hiring pool & existing mastery heavily"],
            ["Multi-Cloud Overkill", "Months wasted abstracting AWS/GCP unnecessarily", "Stay pragmatic unless compliance requires it"],
        ]},

        {"kind": "h2", "text": "8. Quick Interview Comparison Q&A"},
        {"kind": "tbl", "widths": [230, 418], "rows": [
            ["Comparison Question", "Crisp Interview Answer"],
            ["Go vs. Java vs. Node.js?", "Go = low-RAM concurrency; Java = enterprise maturity & libraries; Node/TS = fast I/O + shared full-stack types."],
            ["Postgres vs. MongoDB vs. DynamoDB?", "Postgres for ACID/joins; Mongo for flexible documents; DynamoDB for massive horizontal KV writes at predictable latency."],
            ["Kafka vs. RabbitMQ / SQS?", "Kafka = durable replayable commit log (CDC/streaming); RabbitMQ/SQS = task queues with DLQ & worker routing."],
            ["gRPC vs. REST?", "gRPC (HTTP/2 + Protobuf) for fast internal RPC; REST (JSON) for public web/mobile APIs."],
            ["PaaS vs. Cloud Run vs. K8s?", "PaaS for fastest MVP; Cloud Run for stateless scale-to-zero; K8s for complex multi-service control."],
        ]},

        {"kind": "h2", "text": "9. Official Docs & References"},
        {"kind": "p", "text": "[1] Restored Archive Guide — Archived/0.FUNDAMENTALS/Select Technology Stack/Technology_Stack_Selection_Guide.md (5-Dimension Vector, 6 Layer Matrices, Anti-Patterns & ADR-001)."},
        {"kind": "p", "text": "[2] Cross-links: 1.6.5 BRD, PRD, SRS, RFCs & ADRs · 1.15.11 Domain, DNS & Web Hosting (Hosting & Cost Catalog) · 2.3.1 Choosing the Right Database (SQL vs. NoSQL)."},
    ]
    return title, items


if __name__ == "__main__":
    title, items = build_items()
    code_lines = {
        "# ADR-001: Primary Relational Database (Template from Archive)",
        "  Status: Accepted  |  Drivers: ACID, 5k->25k TPS, JSONB, Team Skill",
        "  Options: 1) PostgreSQL (RDS)  2) MySQL (Aurora)  3) MongoDB",
        "  Chosen: PostgreSQL — ACID + native JSONB + PgBouncer pooling",
        "  Trade-Off: Manual sharding/partitioning needed past ~30k writes/s",
    }
    rs._write_doc(DOC_ID, title, items, ["constraint satisfaction", "risk management", "Resume-Driven Development", "never start on the far right"], code_lines)
    print(f"[DONE CATALOG] {title} ({DOC_ID})", flush=True)
