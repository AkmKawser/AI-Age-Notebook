"""Add Lenses 2, 3, 4, and 5 (Sections 5–8) with dedicated Alex Xu diagrams,
#E0F2FE How-to-read callouts, and plain-English step-by-step explanations
to all 12 remaining Overview Google Docs (01, 02, 03, 05–12, 3. Projects).
Also fixes 02. Operating Systems so Cross-Topic Connections sits cleanly
after bullet 5 of Section 2.
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams"

# (folder, key, doc_id, l2_sc, l2_how, l2_steps, l3_sc, l3_how, l3_steps, l4_sc, l4_how, l4_steps, l5_sc, l5_how, l5_steps)
DOCS = [
    (
        "01. Data", "01_data", "1a8JVatYJFv5XzLKvqWWqP0fsiOX8AyzGcBCYbPopB9g",
        "Imagine a mobile app uploads a user's profile JSON and photo—how do bytes transform from text into durable disk pages and back?",
        "How to read Diagram 3: Follow arrow 1 from Mobile App into Protobuf + zstd encoding, arrow 2 down into WAL + B-Tree storage, and arrow 3 left into a compact Response DTO.",
        [
            ("1. Encode & Validate (0.2):", " Text JSON is validated and serialized into compact binary wire bytes (Protobuf/Avro) and compressed with zstd."),
            ("2. Persist Safely (0.1):", " Writes append to the sequential Write-Ahead Log (WAL) and update B-Tree pages on SSD."),
            ("3. Return Clean DTO (0.2):", " Only required response fields are returned, stripping internal storage metadata."),
        ],
        "Imagine a client sends a malformed payload or a disk approaches 100% capacity—how does the data layer catch corruption early?",
        "How to read Diagram 4: Follow Incoming Traffic through Gate 1 (rejecting bad schemas with 400) and Core Handler (catching corrupt checksums and spilling cold data to S3).",
        [
            ("1. Gate 1 — Schema Reject (400):", " Invalid fields or oversized payloads fail immediately at the edge before touching storage."),
            ("2. Checksum & Spillover:", " CRC/checksum verification detects bit rot, while automated S3 tiering prevents disk-full outages."),
        ],
        "Imagine your dataset grows from 100 users to 10 million users—how do data formats and storage tiers evolve to control cost?",
        "How to read Diagram 5: Read Stage 1 (Raw JSON) -> Stage 2 (Protobuf + gzip) -> Stage 3 (Columnar + Tiered Storage) governed by FinOps guardrails.",
        [
            ("1. 100 Users (Raw JSON):", " Human-readable JSON keeps early debugging fast."),
            ("2. 10K Users (Protobuf + gzip):", " Binary encoding and compression cut bandwidth and storage by 60–80%."),
            ("3. 10M Users (Columnar + FinOps):", " Analytics move to Parquet/columnar formats and cold data moves to cheap object storage."),
        ],
        "Imagine you need to rename or add a field in an active data schema without breaking older mobile apps—how do you ship it safely?",
        "How to read Diagram 6: Follow Schema PR -> Backward Compatibility Check -> Dual-Write rollout -> Drain Old Format, with an error-spike safety loop.",
        [
            ("1. Schema PR & Compatibility Gate:", " CI blocks breaking field deletions or type changes before merge."),
            ("2. Dual-Write & Drain:", " Writers populate both old and new fields until all readers upgrade, with instant rollback if errors spike."),
        ],
    ),
    (
        "02. Operating Systems", "02_os", "1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0",
        "Imagine a backend reads a 10 MB file and sends it over a TCP socket—how does the OS kernel move those bytes without wasting CPU?",
        "How to read Diagram 3: Follow arrow 1 from User Buffer into the Kernel Socket, arrow 2 into Page Cache RAM, and arrow 3 out as a Zero-Copy Reply.",
        [
            ("1. Socket Buffer (0.1, 0.5):", " Incoming bytes land in kernel socket buffers before the application reads them."),
            ("2. Page Cache (0.3):", " Hot files stay cached in RAM so repeated reads avoid slow disk seeks."),
            ("3. Zero-Copy Sendfile:", " Kernel-to-NIC DMA transfers bypass user-space copying for maximum throughput."),
        ],
        "Imagine 10,000 connections arrive at once or two threads grab locks in opposite order—what breaks inside the OS?",
        "How to read Diagram 4: Gate 1 catches port/backlog exhaustion at the socket queue; Core Handler catches mutex deadlocks (0.4) and OOM Killer restarts.",
        [
            ("1. Backlog & Port Limits (0.1):", " Tuned SOMAXCONN and ephemeral port ranges prevent dropped SYN packets."),
            ("2. Deadlock & OOM Recovery (0.3, 0.4):", " Lock ordering, timeouts, and cgroup memory limits isolate crashes cleanly."),
        ],
        "Imagine traffic jumps from 100 to 10M concurrent sockets—why does one-thread-per-request collapse and how does epoll scale?",
        "How to read Diagram 5: Stage 1 (1 Thread/Req) -> Stage 2 (epoll Event Loop, 0.5) -> Stage 3 (Multi-Core Shards + FinOps).",
        [
            ("1. 100 Users (1 Thread/Req):", " Simple blocking threads work fine at low concurrency."),
            ("2. 10K Users (epoll, 0.5):", " Non-blocking event loops handle tens of thousands of sockets on one thread."),
            ("3. 10M Users (Multi-Core Shards):", " SO_REUSEPORT pins worker processes per CPU core for linear scaling."),
        ],
        "Imagine you tune Linux kernel sysctl limits (file descriptors, TCP buffers) for higher throughput—how do you roll it out safely?",
        "How to read Diagram 6: Kernel Tune PR -> Bench p99 -> Canary Node rollout, with instant Sysctl Rollback if latency spikes.",
        [
            ("1. Infra PR & Benchmark:", " Kernel parameter changes are versioned in IaC and tested under synthetic load."),
            ("2. Canary & Rollback:", " Apply to one canary node first and revert immediately if CPU or retransmits spike."),
        ],
    ),
    (
        "03. Networking", "03_networking", "1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg",
        "Imagine a browser opens your app over HTTPS—how does a packet get wrapped in DNS, TLS 1.3, and HTTP/3 frames?",
        "How to read Diagram 3: Follow arrow 1 from DNS + IP (0.18) through TLS 1.3 Frame (0.20), arrow 2 through LB -> Origin (0.23), and arrow 3 back over HTTP/3 QUIC (0.28).",
        [
            ("1. DNS & TLS Framing (0.18, 0.20):", " Domain resolves to the closest Anycast IP and encrypts payloads with TLS 1.3."),
            ("2. Load Balancer Routing (0.23):", " Edge LBs terminate TLS and forward requests over persistent backend connections."),
            ("3. HTTP/3 QUIC Reply (0.28):", " Multiplexed streams avoid head-of-line blocking on lossy mobile networks."),
        ],
        "Imagine a DNS record expires, a TLS certificate breaks, or an origin node goes dark—how does networking fail fast and reroute?",
        "How to read Diagram 4: Gate 1 rejects bad TLS certs/DNS timeouts; Core Handler detects dead origins via health checks and reroutes traffic.",
        [
            ("1. Edge Reject (DNS / TLS):", " Invalid certificates or expired handshakes fail immediately before reaching app servers."),
            ("2. Active Health Checks (0.23):", " Load balancers drain unhealthy backends in seconds so users never hit dead nodes."),
        ],
        "Imagine your app grows from one public IP to global users—how do CDN, L7 load balancers, and Anycast reduce latency and egress cost?",
        "How to read Diagram 5: Stage 1 (Single IP) -> Stage 2 (CDN + L7 LB, 0.23) -> Stage 3 (Anycast + Edge Caching).",
        [
            ("1. 100 Users (Single IP):", " Direct DNS A-record to one server."),
            ("2. 10K Users (CDN + L7 LB):", " Offloads static assets and distributes dynamic API calls."),
            ("3. 10M Users (Anycast + Edge):", " Routes users to the nearest PoP, cutting both p99 latency and origin egress bills."),
        ],
        "Imagine you update a DNS record or load balancer routing rule—how do you deploy network changes without causing a global outage?",
        "How to read Diagram 6: Route/DNS PR -> TLS Dry-Run -> Weighted 5% LB rollout, with Instant DNS/LB Revert on error spikes.",
        [
            ("1. Dry-Run & Low TTL:", " Lower DNS TTL ahead of changes and validate LB configs in staging."),
            ("2. Weighted Shift & Revert:", " Shift 5% of traffic first and flip weights back to 0% if 5xx rates climb."),
        ],
    ),
    (
        "05. Backend Communication Design Patterns", "05_bcp", "1QRIBhPubRxBDf1e40OAnn9p3TwiFrgeK5xqNhVn6_8I",
        "Imagine an order service triggers email, inventory, and live tracking—how does data move reliably across async patterns?",
        "How to read Diagram 3: Follow arrow 1 from HTTP 202 Request (0.2) into Outbox Row (0.11), arrow 2 into Kafka Event (0.7), and arrow 3 out via WebSockets/Webhooks (0.4, 0.6).",
        [
            ("1. Transactional Outbox (0.11):", " Saves the business record and outgoing event in one atomic DB transaction."),
            ("2. Event Bus Fan-Out (0.7):", " Kafka/RabbitMQ distributes events to independent consumers without blocking the caller."),
            ("3. Push & Webhooks (0.4, 0.6):", " Clients get live updates via WebSockets/SSE while partners receive signed webhooks."),
        ],
        "Imagine a downstream payment webhook hangs or a corrupt message keeps crashing a consumer—how do resiliency patterns stop cascading failure?",
        "How to read Diagram 4: Gate 1 enforces strict timeouts; Core Handler trips Circuit Breakers (0.11) and moves poison messages to a Dead Letter Queue (DLQ).",
        [
            ("1. Timeouts & Exponential Backoff (0.11):", " Prevents slow dependencies from exhausting worker threads."),
            ("2. Circuit Breaker & DLQ (0.11):", " Trips open during outages and isolates poison messages in a DLQ for inspection."),
        ],
        "Imagine your backend grows from 100 synchronous calls/sec to 10M async events/min—how do communication patterns evolve?",
        "How to read Diagram 5: Stage 1 (Sync REST) -> Stage 2 (Async Queue, 0.7) -> Stage 3 (Partitioned Event Bus + FinOps).",
        [
            ("1. 100 Users (Sync REST):", " Simple request/response works when traffic is low."),
            ("2. 10K Users (Async Queue):", " Queues absorb traffic spikes and smooth out slow background work."),
            ("3. 10M Users (Partitioned Bus):", " Partitioned Kafka topics scale consumers horizontally while controlling broker cost."),
        ],
        "Imagine you add a new field to an async Kafka event or webhook payload—how do you deploy it without breaking consumers?",
        "How to read Diagram 6: Event Schema PR -> Consumer Contract Test -> Shadow Topic verification, with Drain & Revert safety.",
        [
            ("1. Consumer-Driven Contracts:", " Verify every subscriber can parse the new event schema before publishing."),
            ("2. Shadow Topic & Revert:", " Test on a shadow topic first and roll back producers cleanly if consumer lag or DLQ spikes."),
        ],
    ),
    (
        "06. Database", "06_database", "1jTUiBSlDKI_1WlcCwYsBa_hRqZfDBc6_0yQFfzU0mnI",
        "Imagine an app updates an account balance—how does data travel from SQL through ACID locks, RAM buffers, and disk replicas?",
        "How to read Diagram 3: Follow arrow 1 from SQL Write (0.1) into ACID Lock + WAL (0.1), arrow 2 into Buffer Pool RAM, and arrow 3 to SSD + Read Replica.",
        [
            ("1. ACID Lock & WAL (0.1):", " Row locks guarantee isolation while sequential WAL writes guarantee crash durability."),
            ("2. Buffer Pool (RAM):", " Hot B-Tree pages stay in memory for sub-millisecond reads."),
            ("3. SSD & Replicas (0.1):", " Dirty pages flush asynchronously to SSD and stream to read replicas."),
        ],
        "Imagine two transactions deadlock or the primary database crashes—how does the database recover without losing committed data?",
        "How to read Diagram 4: Gate 1 aborts deadlocks and slow full scans; Core Handler replays the WAL and promotes a healthy replica.",
        [
            ("1. Deadlock Detection & Query Timeouts:", " Automatically rolls back one conflicting transaction so others proceed."),
            ("2. WAL Replay & Failover:", " Committed WAL entries survive power loss and replicas take over within seconds."),
        ],
        "Imagine your database grows from 1 GB to 10 TB and 100K queries/sec—how do indexes, replicas, caching, and sharding scale it?",
        "How to read Diagram 5: Stage 1 (Single DB) -> Stage 2 (Indexes + Replicas) -> Stage 3 (Sharding + Cache + FinOps).",
        [
            ("1. 100 Users (Single DB):", " One well-indexed Postgres/MySQL node handles early workloads."),
            ("2. 10K Users (Indexes + Read Replicas):", " Offload read-heavy queries to replicas and eliminate full table scans."),
            ("3. 10M Users (Sharding + Redis):", " Partition writes across shards and cache hot keys to control IOPS cost."),
        ],
        "Imagine you need to alter a 500M-row table schema in production—how do you migrate without locking the table?",
        "How to read Diagram 6: Migration PR -> Expand-Contract check -> Zero-Downtime online migration, with Snapshot Restore fallback.",
        [
            ("1. Expand-Contract Pattern:", " Add nullable columns first, backfill in batches, and drop old columns later."),
            ("2. Lock Timeouts & Snapshot:", " Enforce short lock_timeout in migrations and keep point-in-time recovery ready."),
        ],
    ),
    (
        "07. Security and IAM", "07_security", "18a-cHuwQOf_36V9vtx3LJ0xIgQLAKj12Q5wV5dECGyg",
        "Imagine a user logs in and accesses a protected resource—how do credentials turn into signed tokens, RBAC checks, and audit logs?",
        "How to read Diagram 3: Follow arrow 1 from Credentials (0.1) into Signed JWT (0.1), arrow 2 into RBAC Claims Check, and arrow 3 into Redacted Audit Log.",
        [
            ("1. Credential Verification (AuthN, 0.1):", " Passwords/OIDC proofs are verified and exchanged for a short-lived signed token."),
            ("2. RBAC / ABAC Policy (AuthZ, 0.1):", " Every service checks roles, scopes, and resource ownership."),
            ("3. Redacted Audit Trail:", " Sensitive actions are logged without ever writing raw secrets or tokens."),
        ],
        "Imagine an attacker replays an expired token, probes admin routes, or brute-forces logins—how does the security layer stop them?",
        "How to read Diagram 4: Gate 1 blocks expired/invalid JWTs (401); Core Handler blocks unauthorized roles (403) and rate-limits brute force.",
        [
            ("1. 401 vs 403 Early Exit:", " Reject unauthenticated requests at the gateway and unauthorized roles before business logic."),
            ("2. Rate Limiting & Key Rotation:", " Throttle login bursts and rotate compromised signing keys immediately."),
        ],
        "Imagine your system grows from one monolith to 50 microservices—how do auth and secret management scale?",
        "How to read Diagram 5: Stage 1 (Session Cookie) -> Stage 2 (Stateless JWT) -> Stage 3 (Edge WAF + KMS + FinOps).",
        [
            ("1. 100 Users (Session Cookie):", " Simple server-side sessions stored in DB or Redis."),
            ("2. 10K Users (Stateless JWT):", " Services verify signatures locally without hitting the auth DB on every hop."),
            ("3. 10M Users (Edge WAF + KMS):", " Automated bot mitigation, mTLS service mesh, and centralized KMS key rotation."),
        ],
        "Imagine you tighten an IAM policy or rotate a signing key—how do you deploy security changes without locking out valid users?",
        "How to read Diagram 6: Policy PR -> Secret Scan (SAST) -> Staging Auth Test, with instant Revoke & Rotate fallback.",
        [
            ("1. Automated Policy & Secret Scans:", " CI blocks leaked keys and overly broad wildcard IAM permissions."),
            ("2. Dual-Key Overlap:", " Publish new public keys before retiring old keys so active sessions stay valid."),
        ],
    ),
    (
        "08. Software Architecture & Principles", "08_arch", "1XrMioKJ1TpE71mQS-RQaEuKuEi1XGo6uXAir5GQxRQ8",
        "Imagine an order crosses API, domain logic, and persistence—how do clean architecture boundaries keep data decoupled?",
        "How to read Diagram 3: Follow arrow 1 from Domain Event (0.1) through Validated Entity (0.2), arrow 2 into Service Boundary (0.3), and arrow 3 back from Isolated Store (0.4).",
        [
            ("1. Domain Entities & Rules (0.2):", " Business invariants live in pure domain modules independent of frameworks."),
            ("2. Explicit Boundaries (0.3):", " Modules communicate through stable interfaces/DTOs instead of reaching into another's DB."),
            ("3. Isolated Storage (0.4):", " Each bounded context owns its own tables so schemas evolve independently."),
        ],
        "Imagine one slow module starts dragging down the entire application—how do architectural patterns contain the blast radius?",
        "How to read Diagram 4: Gate 1 catches tight coupling at build/edge; Core Handler uses Bulkhead Isolation (0.4) to stop cascading failures.",
        [
            ("1. Decouple Sync Chains:", " Replace deep synchronous call chains with async events where immediate consistency isn't needed."),
            ("2. Bulkhead Isolation (0.4):", " Separate thread pools and databases per critical domain so one failure stays local."),
        ],
        "Imagine your product grows from a 3-person startup to 100 engineers—how does architecture evolve without over-engineering?",
        "How to read Diagram 5: Stage 1 (Monolith, 0.4) -> Stage 2 (Modular Monolith) -> Stage 3 (Microservices + FinOps).",
        [
            ("1. 100 Users (Simple Monolith):", " Fastest iteration with zero distributed-network overhead."),
            ("2. 10K Users (Modular Monolith):", " Enforce clean module boundaries inside one deployable unit."),
            ("3. 10M Users (Selective Microservices):", " Extract only high-scale or independently deployed domains."),
        ],
        "Imagine you extract a new service from a monolith—how do you migrate live traffic safely?",
        "How to read Diagram 6: ADR / RFC (0.1) -> ArchUnit Gate -> Strangler Fig rollout, with Feature Flag Off instant revert.",
        [
            ("1. ADR & Dependency Gates (0.1):", " Document trade-offs and enforce module boundaries in CI."),
            ("2. Strangler Fig + Feature Flags:", " Route a small percentage to the new service and toggle back instantly if metrics degrade."),
        ],
    ),
    (
        "09. Frameworks, Frontend & Tech Stack", "09_frameworks", "1ucxhmKQjyQIve7-09H7640NMla8CCBydbFL_VhYggnI",
        "Imagine a user submits a dashboard form—how does data flow across frontend state, SSR/API, and backend ORM pools?",
        "How to read Diagram 3: Follow arrow 1 from UI State Form (0.2) into SSR / API Call (0.1), arrow 2 into ORM Model Pool (0.1), and arrow 3 back as Hydrated JSON (0.2).",
        [
            ("1. Frontend State & Validation (0.2):", " Design system components validate inputs and manage optimistic UI state."),
            ("2. Backend Runtime & ORM (0.1):", " Framework handlers deserialize payloads and reuse pooled DB connections."),
            ("3. Fast Hydration (0.2):", " Minimal JSON responses update the UI without full page reloads."),
        ],
        "Imagine a slow backend query starves the Node/Python worker pool or a frontend component throws—how do frameworks recover?",
        "How to read Diagram 4: Gate 1 catches UI validation errors; Core Handler isolates worker starvation and serves a Fallback Cached Shell.",
        [
            ("1. Error Boundaries & Validation:", " Catch bad inputs in the browser and isolate component crashes."),
            ("2. Async Worker Pools (0.1):", " Never block event loops with CPU-heavy work; enforce request timeouts."),
        ],
        "Imagine your frontend and backend scale from 100 users to 10M users—how do rendering and runtime choices evolve?",
        "How to read Diagram 5: Stage 1 (Single App) -> Stage 2 (CDN + Async Pool) -> Stage 3 (Edge SSR + BFF + FinOps).",
        [
            ("1. 100 Users (Single Full-Stack App):", " One framework ships UI and API together quickly."),
            ("2. 10K Users (CDN + Async Pool):", " Serve static bundles from CDN and tune backend worker concurrency."),
            ("3. 10M Users (Edge SSR + BFF):", " Cache rendered pages at the edge and use Backend-for-Frontend aggregation."),
        ],
        "Imagine you ship a major UI redesign or framework upgrade—how do you deploy without breaking live users?",
        "How to read Diagram 6: Component PR -> Bundle + E2E Test -> 1% Feature Flag rollout, with Instant Rollback.",
        [
            ("1. Bundle Size & E2E Gates:", " Catch regressions and bloated JavaScript bundles in CI."),
            ("2. Feature Flag Rollout:", " Enable new UI for 1% of users first and toggle off immediately on errors."),
        ],
    ),
    (
        "10. Testing", "10_testing", "1EC0wLvEJDLHOle2Bo7ym5YabZhhDr5-Ym_CTrXd2wkM",
        "Imagine a test suite runs on every pull request—how do test fixtures, Testcontainers, and k6 load streams validate data?",
        "How to read Diagram 3: Follow arrow 1 from Fixture Seed (0.1) into Testcontainer DB, arrow 2 into k6 Load Stream (0.1), and arrow 3 into a p99 Latency Report.",
        [
            ("1. Deterministic Fixtures (0.1):", " Seed clean, isolated test data so tests never flake on shared state."),
            ("2. Real Dependency Containers:", " Testcontainers spin up real Postgres/Redis instances for accurate integration checks."),
            ("3. Load Telemetry (0.1):", " k6 measures p50/p95/p99 latency and error rates under realistic concurrency."),
        ],
        "Imagine a PR introduces a subtle API contract break or a 5x latency regression—how do test gates catch it before production?",
        "How to read Diagram 4: Gate 1 catches unit/assert failures in seconds; Core Handler blocks contract mismatches and p99 SLA breaches.",
        [
            ("1. Fast Feedback Pyramid (0.1):", " Unit tests fail in seconds; contract tests catch breaking schema changes."),
            ("2. Performance Regression Gate:", " Automated k6 thresholds block merges if p99 latency exceeds budget."),
        ],
        "Imagine your engineering org scales from 10 tests to thousands of tests across 50 services—how do you keep CI fast and affordable?",
        "How to read Diagram 5: Stage 1 (Unit Suite) -> Stage 2 (Integration + CI) -> Stage 3 (Chaos + Soak Test + FinOps).",
        [
            ("1. 100 Users (Unit Suite):", " Fast local unit tests cover core logic."),
            ("2. 10K Users (Parallel CI + Contracts):", " Shard integration suites and use contract tests instead of brittle full-mesh E2E."),
            ("3. 10M Users (Chaos & Soak):", " Run nightly soak and chaos experiments in staging without blocking every PR."),
        ],
        "Imagine a test itself becomes flaky or a new feature needs verification—how do testing changes enter the pipeline?",
        "How to read Diagram 6: Test PR (0.1) -> Flake Check -> Staging k6 Gate -> Block Bad Release.",
        [
            ("1. Quarantine & De-Flake:", " Run new tests multiple times in CI to prove determinism."),
            ("2. Release Gatekeeper:", " Only green builds across correctness, security, and load gates advance to production."),
        ],
    ),
    (
        "11. SDLC", "11_sdlc", "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8",
        "Imagine an engineering idea becomes a live feature—how do artifacts flow from RFC to Git diff, CI image, and production telemetry?",
        "How to read Diagram 3: Follow arrow 1 from RFC & Ticket (0.3) into Git Diff & Artifact (0.4), arrow 2 into CI Build Image (0.5), and arrow 3 into Prod Telemetry (0.6).",
        [
            ("1. RFC & Spec Artifact (0.3):", " Design decisions and acceptance criteria are reviewed before code is written."),
            ("2. Immutable Build Artifact (0.4, 0.5):", " Every merged PR produces one signed container image tested once and promoted everywhere."),
            ("3. Closed-Loop Telemetry (0.6):", " Production logs, metrics, and postmortems feed back into the next planning cycle."),
        ],
        "Imagine a PR leaks an API key, fails CI tests, or triggers a 5xx spike in canary—how does SDLC stop bad releases?",
        "How to read Diagram 4: Gate 1 blocks lint/secret leaks (0.7); Core Handler halts failed CI builds (0.5) and auto-rolls back bad canaries (0.6).",
        [
            ("1. Shift-Left DevSecOps (0.7):", " Secret scanning and SAST run on every commit before human review."),
            ("2. Automated Canary Rollback (0.6):", " Error-budget alerts automatically revert unhealthy deployments in seconds."),
        ],
        "Imagine a team grows from 2 developers pushing manually to 200 developers deploying 50 times a day—how does SDLC scale?",
        "How to read Diagram 5: Stage 1 (Manual Deploy) -> Stage 2 (Automated CI/CD) -> Stage 3 (Multi-Region GitOps + FinOps).",
        [
            ("1. 100 Users (Manual Scripts):", " Fast for a solo founder, risky as soon as a team forms."),
            ("2. 10K Users (Automated CI/CD, 0.5):", " Standardized pipelines build, test, and deploy reproducibly."),
            ("3. 10M Users (GitOps & Progressive Delivery):", " Declarative multi-region rollouts with automated canary analysis."),
        ],
        "Imagine you ship a hotfix or feature change through the SDLC—what is the exact path from RFC to safe rollback?",
        "How to read Diagram 6: RFC + PR (0.3, 0.4) -> DevSecOps Scan (0.7) -> Canary 5% (0.5) -> Live Prod, with Auto-Rollback (0.6).",
        [
            ("1. Peer Review + DevSecOps (0.4, 0.7):", " Every change is reviewed for correctness and scanned for vulnerabilities."),
            ("2. Progressive Canary (0.5, 0.6):", " Expose 5% of traffic first and roll back automatically if SLOs degrade."),
        ],
    ),
    (
        "12. Cloud Computing", "12_cloud", "1MtjaUkBRzzyHvypGchm-SQ9MtaR54cjkPSEi7w7RLNk",
        "Imagine a request enters AWS/GCP—how does data travel through VPC subnets, ALB, Kubernetes pods, and managed RDS/S3?",
        "How to read Diagram 3: Follow arrow 1 from Ingress Packet (0.4) into VPC + ALB Route (0.2), arrow 2 into K8s Pod Memory (0.3), and arrow 3 into S3 / RDS Persist (0.2).",
        [
            ("1. VPC & Private Subnets (0.4):", " Public load balancers sit in DMZ subnets while app pods and databases stay private."),
            ("2. Kubernetes Pod Execution (0.1, 0.3):", " Containers process requests with CPU/memory limits and readiness probes."),
            ("3. Managed Persistence (0.2):", " RDS and S3 handle automated backups, encryption at rest, and durability."),
        ],
        "Imagine an entire Availability Zone goes offline or a container leaks memory—how does cloud infrastructure self-heal?",
        "How to read Diagram 4: Gate 1 isolates AZ outages via health checks; Core Handler restarts OOMKilled pods (0.3) and fails over Multi-AZ.",
        [
            ("1. Pod Self-Healing (0.3):", " Kubernetes liveness probes restart crashed containers automatically."),
            ("2. Multi-AZ Redundancy (0.2, 0.4):", " Workloads and databases span multiple AZs so one datacenter failure causes zero downtime."),
        ],
        "Imagine cloud traffic grows 100x—how do auto-scaling, spot instances, and FinOps keep performance high and bills predictable?",
        "How to read Diagram 5: Stage 1 (1 EC2 + RDS) -> Stage 2 (Auto-Scale K8s) -> Stage 3 (Multi-Region + FinOps Guardrails).",
        [
            ("1. 100 Users (Single VM + Managed DB):", " Minimal baseline cost while validating product-market fit."),
            ("2. 10K Users (HPA Auto-Scaling, 0.3):", " Pods scale up for daytime peaks and scale down at night."),
            ("3. 10M Users (Multi-Region + FinOps, 0.4):", " Reserved/Spot compute, S3 lifecycle rules, and $/request dashboards prevent bill shock."),
        ],
        "Imagine you modify a VPC security group or Kubernetes manifest—how do you apply cloud changes safely?",
        "How to read Diagram 6: Terraform PR (0.4) -> tfsec + Plan Gate -> Blue/Green Pod rollout, with tfstate Revert.",
        [
            ("1. Infrastructure as Code (0.4):", " Never click-ops production; review every Terraform diff and security scan in Git."),
            ("2. Blue/Green & State Revert:", " Shift traffic to new infrastructure only after health checks pass."),
        ],
    ),
    (
        "3. Projects", "13_projects", "17Y_gEChR1se75zkflVool1hzxDBDVDODMGz7ILEYgc4",
        "Imagine a FoodTown order or TinyLink click flows end-to-end—how does data move across all 14 project steps?",
        "How to read Diagram 3: Follow arrow 1 from Order Payload (Steps 1–3) into API + Redis (Steps 4–5), arrow 2 into Kafka + Shards (Steps 6–9), and arrow 3 back as Live WS + Receipt.",
        [
            ("1. Core MVP Path (Steps 1–5):", " Validate input at the API, cache hot reads in Redis, and persist orders in Postgres."),
            ("2. Scale-Out Path (Steps 6–9):", " Buffer bursts in Kafka, shard large tables, and serve images via S3 + CDN."),
            ("3. Real-Time Return (Steps 10–14):", " Push live driver/analytics updates over WebSockets while keeping idempotent receipts."),
        ],
        "Imagine a sudden flash sale hits FoodTown or an AZ crashes mid-checkout—how do the project blueprints survive?",
        "How to read Diagram 4: Gate 1 rejects bad inputs (400); Core Handler absorbs DB slowdowns via cache/queues and survives AZ crashes via Multi-AZ DR.",
        [
            ("1. Graceful Degradation (Steps 4–8):", " Rate limiters, Redis fallbacks, and queues keep checkout responsive under spikes."),
            ("2. Idempotency & Multi-AZ DR (Steps 11–12):", " Idempotency keys prevent double-charges and Multi-AZ failover preserves uptime."),
        ],
        "Imagine your project evolves from Day 1 MVP to 10M daily active users—how do Steps 1–14 layer complexity only when needed?",
        "How to read Diagram 5: Stage 1 (MVP, Steps 1–3) -> Stage 2 (Cache + LB, Steps 4–5) -> Stage 3 (Shards + K8s + FinOps, Steps 6–14).",
        [
            ("1. 100 Users (Steps 1–3):", " Single server, single DB, clean auth—ship fast."),
            ("2. 10K Users (Steps 4–5):", " Add Redis caching and a Load Balancer when DB/CPU bottlenecks appear."),
            ("3. 10M Users (Steps 6–14):", " Add sharding, Kafka, K8s, Multi-AZ DR, and FinOps cost controls."),
        ],
        "Imagine you ship a new feature in FoodTown or TinyLink—how do CI/CD, canary deploys, and monitoring protect production?",
        "How to read Diagram 6: Feature PR -> CI + k6 Load Gate -> Canary Deploy -> Live Prod, with Auto-Rollback + Alert.",
        [
            ("1. Automated CI + Load Gate (Step 13):", " Every PR passes unit, contract, and k6 load checks before merge."),
            ("2. Canary & Telemetry (Steps 13–14):", " Gradual rollout with p99/error alerts and instant rollback on regressions."),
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


def mutate(doc_id: str, tab_id: str, ops: list, tag: str) -> None:
    p = SCRATCH / f"l5_{tag}_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab {tab_id}')


def find_el_by_prefix(body: list, prefix: str) -> int | None:
    for el in body:
        if "paragraph" in el:
            txt = "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", [])).strip()
            if txt.startswith(prefix):
                return el["startIndex"]
    return None


def fix_os_cross_topic_placement(doc_id: str) -> None:
    """In 02. OS, move Cross-Topic Connections after bullet 5 if it sits before bullet 4."""
    d = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
    tab_id = d["tabs"][0]["tabProperties"]["tabId"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]
    ct_idx = find_el_by_prefix(body, "Cross-Topic Connections")
    b4_idx = find_el_by_prefix(body, "4. Read/write memory")
    if ct_idx is None or b4_idx is None or ct_idx > b4_idx:
        return
    # Delete the misplaced Cross-Topic heading + table (which ends right before b4_idx)
    ops = [{"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": ct_idx, "endIndex": b4_idx, "tabId": tab_id}}}}]
    mutate(doc_id, tab_id, ops, "osfix1")

    # Re-read and insert Cross-Topic Connections at the end of Section 2 (before any 5. Lens 2)
    d2 = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
    body2 = d2["tabs"][0]["documentTab"]["body"]["content"]
    l2_idx = find_el_by_prefix(body2, "5. Lens 2")
    ins_at = l2_idx if l2_idx is not None else (body2[-1]["endIndex"] - 1)
    hdr = "Cross-Topic Connections (2-Tier Standard)\n"
    mutate(doc_id, tab_id, [
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins_at, "tabId": tab_id}, "text": hdr}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins_at, "endIndex": ins_at + u16len(hdr), "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_3", "spaceAbove": {"magnitude": 10, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"insertTable": {"location": {"index": ins_at + u16len(hdr), "tabId": tab_id}, "rows": 2, "columns": 2}}},
    ], "osfix2")

    d3 = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
    body3 = d3["tabs"][0]["documentTab"]["body"]["content"]
    ct_new = find_el_by_prefix(body3, "Cross-Topic Connections")
    tbl = next(el for el in body3 if "table" in el and el["startIndex"] > ct_new)
    rows = [
        ("← Depends On (Incoming)", "01. Data — Binary buffers, memory pages, and file bytes managed by the OS kernel."),
        ("→ Feeds Into (Outgoing)", "03. Networking (sockets, epoll/kqueue), 06. Database (page cache & fsync), and 09. Frameworks (threads & event loops)."),
    ]
    ops3 = [
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl["startIndex"], "tabId": tab_id}, "columnIndices": [0], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 168, "unit": "PT"}}, "fields": "width,widthType"}}},
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl["startIndex"], "tabId": tab_id}, "columnIndices": [1], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 480, "unit": "PT"}}, "fields": "width,widthType"}}},
    ]
    for r_i in reversed(range(2)):
        for c_i in reversed(range(2)):
            c_idx = tbl["table"]["tableRows"][r_i]["tableCells"][c_i]["content"][0]["startIndex"]
            txt = rows[r_i][c_i]
            ops3.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": tab_id}, "text": txt}}})
            ops3.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 10.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (c_i == 0)}, "fields": "fontSize,weightedFontFamily,bold"}}})
    mutate(doc_id, tab_id, ops3, "osfix3")


def append_lens_section(doc_id: str, tab_id: str, ins_at: int, title: str, png: str, w_pt: float, h_pt: float, diag_num: int, scenario: str, how: str, steps: list) -> None:
    h_txt = f"\n{title}\n"
    sc_txt = scenario + "\n"
    im_txt = "\n"
    cap_txt = f"Diagram {diag_num}: {title.split('—', 1)[-1].strip()}.\n"
    hw_txt = how + "\n"
    b_str = "".join(b[0] + b[1] + "\n" for b in steps)
    full = h_txt + sc_txt + im_txt + cap_txt + hw_txt + b_str

    s_h = ins_at
    s_sc = s_h + u16len(h_txt)
    s_im = s_sc + u16len(sc_txt)
    s_cap = s_im + u16len(im_txt)
    s_hw = s_cap + u16len(cap_txt)
    s_bul = s_hw + u16len(hw_txt)
    b_len = u16len(b_str)

    ops = [
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins_at, "tabId": tab_id}, "text": full}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_h + 1, "endIndex": s_sc, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_sc, "endIndex": s_im, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 125, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_sc, "endIndex": s_im - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_im, "endIndex": s_cap, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_cap, "endIndex": s_hw, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_cap, "endIndex": s_hw - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,weightedFontFamily"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_hw, "endIndex": s_bul, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 125, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_hw, "endIndex": s_bul - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "backgroundColor": {"color": {"rgbColor": {"red": 0.8784, "green": 0.9490, "blue": 0.9961}}}}, "fields": "fontSize,weightedFontFamily,backgroundColor"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_hw, "endIndex": s_hw + u16len(f"How to read Diagram {diag_num}:"), "tabId": tab_id}, "textStyle": {"bold": True}, "fields": "bold"}}},
        {"op": "raw", "raw_request": {"createParagraphBullets": {"range": {"startIndex": s_bul, "endIndex": s_bul + b_len, "tabId": tab_id}, "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_bul, "endIndex": s_bul + b_len, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 125, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "lineSpacing,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_bul, "endIndex": s_bul + b_len - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
    ]
    cur = s_bul
    for b_bold, b_rest in steps:
        ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cur, "endIndex": cur + u16len(b_bold), "tabId": tab_id}, "textStyle": {"bold": True}, "fields": "bold"}}})
        cur += u16len(b_bold + b_rest + "\n")
    ops.append({"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": s_im, "tabId": tab_id}, "uri": f"{RAW_BASE}/{png}", "objectSize": {"width": {"magnitude": w_pt, "unit": "PT"}, "height": {"magnitude": h_pt, "unit": "PT"}}}}})
    mutate(doc_id, tab_id, ops, f"d{diag_num}")


def process_one(row: tuple) -> None:
    folder, key, doc_id, l2_sc, l2_how, l2_st, l3_sc, l3_how, l3_st, l4_sc, l4_how, l4_st, l5_sc, l5_how, l5_st = row
    if key == "02_os":
        fix_os_cross_topic_placement(doc_id)

    d = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
    tab_id = d["tabs"][0]["tabProperties"]["tabId"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]

    l2_start = find_el_by_prefix(body, "5. Lens 2")
    end_idx = body[-1]["endIndex"] - 1
    if l2_start is not None and end_idx > l2_start:
        mutate(doc_id, tab_id, [{"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": l2_start, "endIndex": end_idx, "tabId": tab_id}}}}], "del58")

    sections = [
        ("5. Lens 2 — Follow the Data", f"ov_{key}_lens2.png", 600.0, 319.0, 3, l2_sc, l2_how, l2_st),
        ("6. Lens 3 — Follow a Failure", f"ov_{key}_lens3.png", 600.0, 319.0, 4, l3_sc, l3_how, l3_st),
        ("7. Lens 4 — Follow Scale & Cost (10× → 100×)", f"ov_{key}_lens4.png", 600.0, 333.0, 5, l4_sc, l4_how, l4_st),
        ("8. Lens 5 — Follow a Code Change (Idea → Prod)", f"ov_{key}_lens5.png", 600.0, 319.0, 6, l5_sc, l5_how, l5_st),
    ]
    for sec in sections:
        d_cur = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
        ins_at = d_cur["tabs"][0]["documentTab"]["body"]["content"][-1]["endIndex"] - 1
        append_lens_section(doc_id, tab_id, ins_at, *sec)
        time.sleep(0.3)

    print(f"[Complete 5-Lens] {folder} ({doc_id})", flush=True)


def main() -> None:
    for row in DOCS:
        process_one(row)
        time.sleep(0.4)


if __name__ == "__main__":
    main()
