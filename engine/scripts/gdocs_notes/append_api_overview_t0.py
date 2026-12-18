"""Append complete, universal-rules-compliant study note to API Overview & Communication Patterns (t.0).

Preserves all existing content at the top of t.0 and appends after it.
"""

import json
import re
import subprocess
import sys
import time
from pathlib import Path

DOC_ID = "1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0"
TAB_ID = "t.0"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
IMG_DIR = SCRATCH / "api_diagrams"

# Colors (Section 3.1 + Rules 83, 86, 87, 88)
NAVY_RGB = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
H2_BG_RGB = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
H2_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 4.5, "unit": "PT"},
}
CALLOUT_BG_RGB = {"red": 1.0, "green": 0.96862745, "blue": 0.8509804}
CALLOUT_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.70980394, "green": 0.32941177, "blue": 0.039215688}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 4, "unit": "PT"},
}
DIAG_READ_BG_RGB = {"red": 0.8784314, "green": 0.9490196, "blue": 0.99607843}  # #E0F2FE
DIAG_READ_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.00784314, "green": 0.5176471, "blue": 0.78039217}}},  # #0284C7
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 3.5, "unit": "PT"},
}
YELLOW_HEX = "#FFF59D"
BLUE_BRK_HEX = "#1D4ED8"
INDIGO_HEX = "#302E82"
CAPTION_HEX = "#596678"
HDR_HEX = "#475469"


def run_gdocs(args_str: str) -> str:
    cmd = f"gdocs {args_str}"
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd}\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    return res.stdout.strip()


def dump_live(out_path: Path):
    raw = run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID} --json")
    out_path.write_text(raw, encoding="utf-8")
    return json.loads(raw)


def para_text(el: dict) -> str:
    return "".join(
        r.get("textRun", {}).get("content", "")
        for r in el.get("paragraph", {}).get("elements", [])
    ).rstrip("\n")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


# ---------------------------------------------------------------------------
# Content Definition (Rule 82 Anatomy Before Action, Rule 83, 86, 87, 88)
# ---------------------------------------------------------------------------

OPS = []


def h1(text: str):
    OPS.append({
        "op": "heading",
        "text": text,
        "level": "1",
        "font_size": 22,
        "bold": True,
        "text_color": "#FFFFFF",
        "space_above": 30,
        "space_below": 14,
    })


def h2(text: str):
    OPS.append({
        "op": "heading",
        "text": text,
        "level": "2",
        "text_color": "#475469",
        "space_above": 22,
        "space_below": 10,
    })


def h3(text: str):
    OPS.append({
        "op": "heading",
        "text": text,
        "level": "3",
        "space_above": 12,
        "space_below": 6,
    })


def p(text: str, sb: int = 8, sa: int = 0):
    OPS.append({
        "op": "append",
        "text": text,
        "font_size": 11,
        "text_color": "#1E293B",
        "space_above": sb,
        "space_below": sa,
    })


def marker(tag: str):
    OPS.append({
        "op": "append",
        "text": tag,
        "font_size": 11,
        "alignment": "CENTER",
        "space_above": 6,
        "space_below": 2,
    })


def caption(text: str):
    OPS.append({
        "op": "append",
        "text": text,
        "font_size": 10,
        "italic": True,
        "text_color": CAPTION_HEX,
        "alignment": "CENTER",
        "space_above": 0,
        "space_below": 10,
    })


# Build the note content
h1("API Overview & Communication Patterns: Complete Study Guide")

# Section 1
h2("1. Concept Buildup: From Zero to Scale")
p(
    "To understand why modern API architectures look the way they do, we will build one from zero to production scale one bottleneck at a time. "
    "Before any code runs, a system has two sides: a client application (the software running on a user's phone or web browser) and a database (a specialized storage program holding tables of users, orders, and balances). "
    "In an absolute beginner setup, you might try letting the client connect directly to the database. That immediately fails: every user would need your database password, anyone could delete entire tables, and changing a single column name would break every installed mobile app."
)
p(
    "Step 1: Introduce a single API Server (a dedicated backend program sitting between the client and the database). "
    "Inside this API Server lives a router (a lookup table mapping URLs like /orders to handler functions) and business validation logic (rules that check permissions and sanitize inputs). "
    "In other words, the API Server acts as a strict front desk so clients never touch raw database tables directly [1]."
)
p(
    "Step 2: Add an API Gateway and Load Balancer as traffic grows. "
    "When thousands of users arrive at once, one server runs out of CPU and memory. You run a cluster of identical API Servers, and place an API Gateway (a single smart entry door at the edge of your network) in front of them. "
    "Inside the API Gateway sit an authentication verifier (checking tokens before traffic enters), a rate limiter (blocking abusive bursts), and a load balancer (distributing requests evenly across healthy servers)."
)
p(
    "Step 3: Add a Cache (Redis) for repeated reads. "
    "Every time an API Server asks the primary database for the same product catalog, the database spends disk I/O repeating identical work. "
    "Inside the Data Tier, we place an in-memory cache (a ultra-fast RAM lookup store) beside the database so API Servers check RAM first and only hit disk on a cache miss."
)
p(
    "Step 4: Add a Message Queue for slow background work. "
    "Some API actions—such as generating a PDF invoice or sending 500 emails—take seconds instead of milliseconds. "
    "Instead of forcing the user's HTTP connection to freeze, the API Server writes a job ticket into a Message Queue (a durable waiting line holding event messages) and immediately replies 202 Accepted so background workers can process the heavy task asynchronously [2]."
)
marker("[[IMG_01]]")
caption("Diagram 1: Concept Buildup — From Single Client-Server to Edge Gateway, Compute Cluster, Cache, DB & Message Queue.")
p(
    "How to read Diagram 1: Start on the left at the User box (Web browser and Mobile app) and follow numbered blue arrow 1 (HTTPS / JSON) into the Edge / Ingress tier. "
    "At the API Gateway, traffic is first checked downward against the Auth & Rate Limit Policy box before following arrow 2 (Route) into the green API Servers cluster in the API Compute Tier. "
    "From API Servers, follow green arrow 3 (Read Fast) to Cache (Redis), the middle blue arrow (Persist) to Primary DB, and purple arrow 4 (Emit Event) into the Message Queue in the Data & Event Tier."
)

# Section 2
h2("2. What is an API? (First Principles & 3 Mental Models)")
p(
    "An Application Programming Interface (API) is a formal, machine-readable contract that defines how one piece of software asks another piece of software to do work or share data [1]. "
    "That is, just as a User Interface (UI) gives humans buttons and screens to click, an API gives computer programs predictable endpoints, request formats, and response guarantees."
)
p(
    "Why this matters so much: Without a formal contract, teams cannot deploy independently. Every time the backend database schema changes, frontend and mobile apps would crash. "
    "Three canonical mental models help make this concrete:"
)
p("First, the Restaurant Waiter Model: You (the client) do not walk into the kitchen (the database) to cook your own food. You read a menu (the API documentation), give an order to the waiter (the API), and receive a prepared dish (the response).")
p("Second, the Electrical Wall Socket Model: The power plant behind the wall can run on solar, hydro, or coal, and you never need to know which one. As long as the wall socket (the API contract) keeps the exact same shape and voltage, your laptop charger works.")
p("Third, the Legal Contract Model: Both sides agree on exact inputs, exact outputs, and exact error codes. If the client sends invalid input, the API rejects it predictably with a 400-series error instead of corrupting internal state.")
p(
    "Key idea: An API is a stability boundary that hides internal implementation complexity behind a clean, versioned contract, allowing backend and frontend teams to evolve independently."
)

# Section 3
h2("3. The 6 Core Capabilities of an API")
p(
    "In production systems, APIs do far more than simply return database rows. Every modern API platform relies on six core capabilities [1]:"
)
marker("[[TBL_01]]")
p(
    "In other words, an API is both a translator (bridging different programming languages and data formats) and a policy enforcer (ensuring only authorized, rate-limited requests reach core business logic)."
)

# Section 4
h2("4. Anatomy of an API Request & Response")
p(
    "Before two systems can exchange data, every HTTP API message follows a strict envelope structure—much like a physical postal letter that has an address on the outside and a message inside [1]."
)
p(
    "Every API Request has five parts: "
    "First, the Method or Verb (the action being requested, such as GET to read or POST to create). "
    "Second, the Endpoint or URI (the exact resource address, such as /v1/orders/42). "
    "Third, Headers (key-value metadata about the message itself, such as Authorization tokens or Content-Type). "
    "Fourth, Query or Path Parameters (filters or identifiers embedded in the URL, such as ?limit=20). "
    "Fifth, the Body or Payload (the actual JSON or binary data sent for creation or updates)."
)
p(
    "Every API Response has three parts: "
    "First, the Status Code (a 3-digit summary of what happened: 2xx for success, 4xx for client mistakes, 5xx for server failures). "
    "Second, Response Headers (metadata such as Cache-Control rules or X-Request-Id trace IDs). "
    "Third, the Response Body (the requested JSON data or a structured error object)."
)

# Section 5
h2("5. Access Scope Classification (Private, Partner, Public, Composite)")
p(
    "Not every API is exposed to the open internet. Architects classify APIs into four access scopes based on who is allowed to call them and how tightly coupled the callers are [1]:"
)
marker("[[TBL_02]]")

# Section 6
h2("6. Master Communication Topology: North–South vs. East–West Traffic")
p(
    "Inside a modern distributed system, network calls travel in two distinct directions. Understanding this split prevents you from putting public internet assumptions on internal service calls—or vice versa [1]."
)
p(
    "North–South Traffic (external clients talking to your backend edge) enters from untrusted devices on the public internet, passes through DNS, CDN, and an API Gateway, and requires strict authentication, TLS encryption, and rate limiting. "
    "East–West Traffic (internal microservices talking to one another inside your private network) stays behind the gateway, often uses high-speed binary gRPC or asynchronous message brokers, and optimizes for low latency and fault isolation [2]."
)
p(
    "When an internal service updates its own database and also needs to notify another service, writing to the database and publishing to a broker in two separate network calls can fail halfway (the dual-write problem). "
    "The Transactional Outbox Pattern solves this: inside one atomic database transaction, the Order Service saves the order row and inserts an event row into an Outbox Table (a local staging table inside the same database), and a relay worker reliably forwards that event to the Event Broker [3]."
)
marker("[[IMG_04]]")
caption("Diagram 2: North–South Client Ingress vs. East–West Service Communication & Transactional Outbox.")
p(
    "How to read Diagram 2: Start on the left at User and follow blue arrow 1 (North-South) into the API Gateway, which routes traffic into the Order Service inside the dashed Internal Backend Network. "
    "Notice two East-West paths from Order Service: purple arrow 2 (East-West gRPC) makes a direct synchronous call to Billing Service, while the green Atomic TX arrow writes to Orders DB (+ Outbox Table). "
    "Finally, follow purple arrow 3 (Relay Event) down to the Event Broker and green dashed arrow 4 (Async Event) delivering the event reliably to Billing Service."
)

# Section 7
h2("7. Backend Communication Patterns (Hussein Nasser Model)")
p(
    "Choosing the wrong communication pattern causes frozen UIs, wasted server sockets, or dropped real-time updates [2]. "
    "Let us walk through the core patterns from simplest to most specialized:"
)
p(
    "1. Synchronous Request–Response: The client sends a request and waits (blocks) until the server finishes and returns a response. Best for fast reads and immediate writes under a few hundred milliseconds."
)
p(
    "2. Asynchronous Request–Response (202 Accepted + Polling): When a task takes 10 seconds or 5 minutes (like video encoding or report generation), holding the HTTP connection open risks timeouts. "
    "The server drops the work into a Job Queue, immediately returns 202 Accepted with a jobId ticket, and lets the client check status later [2], [3]."
)
marker("[[IMG_02]]")
caption("Diagram 3: Synchronous Request–Response vs. Asynchronous 202 Accepted + Polling Sequence.")
p(
    "How to read Diagram 3: Read top to bottom along the three vertical lifelines (Client, API Server, Job Worker). "
    "Steps 1–2 show synchronous flow where POST /orders returns 200 OK immediately. "
    "Steps 3–7 show asynchronous flow: POST /reports causes the API Server to enqueue Job ID #42 to the Job Worker (step 4) and immediately reply 202 Accepted {jobId: 42} (step 5), after which the Client polls GET /jobs/42 (step 6) to fetch the finished URL (step 7)."
)
p(
    "3. Short Polling vs. Long Polling: In Short Polling, the client asks \"Any updates?\" every few seconds—simple, but wastes bandwidth with empty responses. "
    "In Long Polling (the Hanging GET), the server holds the client's request open until new data arrives or a timeout expires, cutting empty chatter at the cost of holding an open connection slot [2]."
)
p(
    "4. Server-Sent Events (SSE): The client opens one standard HTTP GET connection with Accept: text/event-stream, and the server pushes a continuous one-way stream of text events (ideal for live stock tickers, AI token streaming, or notifications) [2]."
)
p(
    "5. WebSockets: An HTTP 101 Upgrade handshake converts a standard HTTP connection into a persistent, full-duplex TCP tunnel where both client and server can push messages simultaneously at any millisecond (ideal for multiplayer games and real-time chat) [2], [3]."
)
marker("[[IMG_03]]")
caption("Diagram 4: Push & Callback Topologies — Server-Sent Events (SSE), WebSockets, and Outbound Webhooks.")
p(
    "How to read Diagram 4: Compare the three horizontal tiers from top to bottom. "
    "Tier 1 (SSE) opens a GET /stream request and receives one-way dashed green events from the SSE Server. "
    "Tier 2 (WebSockets) upgrades via HTTP 101 into a solid two-way full-duplex channel between Client App and WS Server. "
    "Tier 3 (Webhook) flips the direction: an external Provider API sends a signed POST /webhooks/pay callback (step 1) to your backend, which immediately replies 200 OK (step 2) before processing the event."
)
p(
    "6. Publish–Subscribe (Pub/Sub) & Event Streaming: Publishers emit events to a topic on a central Event Broker (such as Kafka or Google Pub/Sub) without knowing which downstream services are listening. Multiple subscribers consume independently at their own pace [3]."
)
p(
    "7. Multiplexing, Demultiplexing & Sidecar Proxy: Multiplexing combines many logical requests over one shared physical TCP connection (eliminating handshake overhead), whereas demultiplexing (such as a database connection pool) spreads incoming work across a fixed pool of backend connections. "
    "A Sidecar Proxy runs alongside each service container to handle TLS, retries, and observability transparently without changing application code [2]."
)
marker("[[TBL_03]]")

# Section 8
h2("8. HTTP Transport Evolution (API Impact)")
p(
    "The underlying HTTP version determines how many connections a browser opens, whether one slow response stalls everything else, and how fast mobile users recover from packet loss [2], [3]. "
    "For deep TCP mechanics such as Nagle's algorithm and TLS 0-RTT handshake details, cross-reference the Networking study doc."
)
marker("[[TBL_04]]")
p(
    "Key idea: HTTP/2 unlocks binary multiplexing and gRPC streaming over a single TCP connection, while HTTP/3 replaces TCP with QUIC over UDP to eliminate transport-level head-of-line blocking on lossy mobile networks."
)

# Section 9
h2("9. References")
p("[1] System Design Repository Archive — API Architecture and Engineering: The Definitive Unified Guide (Parts 1 & 2).")
p("[2] Hussein Nasser — Fundamentals of Backend Engineering (Backend Communication Design Patterns, HTTP/1.1 vs. HTTP/2 vs. HTTP/3, Proxying).")
p("[3] System Design Repository Archive — API Communication Patterns: Taxonomy, Architectural Topologies & Protocol Mechanics (001).")

# Tables data
TABLES = {
    "[[TBL_01]]": [
        ["Capability", "What It Does", "Concrete Example"],
        ["1. Data Access & Abstraction", "Exposes controlled CRUD operations without exposing raw database schemas or credentials.", "GET /v1/users/42 returns safe profile JSON without SQL access."],
        ["2. Business Logic Orchestration", "Executes multi-step workflows, validations, and atomic rules on the server.", "POST /v1/checkout reserves inventory, charges card, and creates order."],
        ["3. Polyglot Interoperability", "Lets services written in different languages talk using neutral JSON or Protobuf contracts.", "A Swift iOS app calling a Go microservice via REST or gRPC."],
        ["4. Third-Party Integration", "Packages internal capabilities as external products for partners or developers.", "Stripe Payment APIs, Twilio SMS APIs, or Google Maps APIs."],
        ["5. Security & Policy Guardrails", "Enforces authentication, authorization, input validation, and rate limits at the boundary.", "Rejecting requests missing a valid Bearer JWT or exceeding 100 req/min."],
        ["6. Async Event Dispatching", "Emits notifications or callbacks when state changes occur asynchronously.", "Stripe firing a payment.succeeded webhook to your backend."],
    ],
    "[[TBL_02]]": [
        ["Access Scope", "Who Calls It?", "Primary Priorities"],
        ["Private (Internal)", "Internal microservices, web/mobile apps owned by the same organization.", "Low latency, internal service discovery, zero-trust mTLS, rapid iteration."],
        ["Partner", "Selected external business partners under formal agreements.", "Strong OAuth2/mTLS auth, SLAs, strict backward compatibility, usage quotas."],
        ["Public (Open)", "External third-party developers and the general public.", "Developer experience, API keys, strict rate limiting, clear RFC 7807 errors."],
        ["Composite / Aggregator", "Frontend clients needing data from multiple backend services in one call.", "Reduced mobile round-trips, scatter-gather aggregation, BFF tailoring."],
    ],
    "[[TBL_03]]": [
        ["Pattern", "Direction & Coupling", "Best Used For", "Key Trade-Off"],
        ["Request–Response (Sync)", "Client -> Server (blocking wait)", "Fast reads, CRUD writes, immediate validation", "Fails or times out on multi-second tasks."],
        ["Async 202 + Polling", "Client -> Server (job ticket)", "Reports, video encoding, batch imports", "Client must poll; slight delay before completion."],
        ["Long Polling", "Client -> Server (hanging GET)", "Legacy chat or notifications where WS is blocked", "Ties up server connection slots while waiting."],
        ["Server-Sent Events (SSE)", "Server -> Client (1-way HTTP stream)", "AI token streaming, live feeds, stock tickers", "Unidirectional only; browser connection limits on HTTP/1.1."],
        ["WebSockets", "Bidirectional (full-duplex TCP)", "Multiplayer gaming, collaborative editing, chat", "Stateful connections complicate horizontal scaling."],
        ["Webhooks (Reverse API)", "Provider -> Your Server (HTTP POST)", "Payment events, CI/CD triggers, async callbacks", "Requires public endpoint, HMAC verification, and retries."],
        ["Pub/Sub & Outbox", "Publisher -> Broker -> Subscribers", "Decoupled microservices, audit logs, event fan-out", "Eventual consistency; requires idempotent consumers."],
    ],
    "[[TBL_04]]": [
        ["Protocol", "Transport & Framing", "Multiplexing & Head-of-Line (HoL) Blocking", "API Impact"],
        ["HTTP/1.1", "Text-based over TCP", "1 request at a time per TCP connection; browsers open ~6 connections (HoL blocking).", "Requires domain sharding or bundling; cannot stream gRPC."],
        ["HTTP/2", "Binary framing over TCP", "True stream multiplexing over 1 TCP connection; still has TCP-level HoL blocking.", "Enables gRPC unary & bidirectional streaming; HPACK header compression."],
        ["HTTP/3 (QUIC)", "Binary over UDP (QUIC)", "Independent streams over UDP; packet loss in one stream does not stall others.", "Fastest mobile & high-packet-loss API performance; 0-RTT resumption."],
    ],
}

YELLOW_PHRASES = [
    "stability boundary that hides internal implementation complexity",
    "Transactional Outbox Pattern",
    "202 Accepted",
    "HTTP/3 replaces TCP with QUIC over UDP",
]

LEAD_INS = [
    "Step 1:", "Step 2:", "Step 3:", "Step 4:",
    "First,", "Second,", "Third,", "Fourth,", "Fifth,",
    "Why this matters so much:", "Key idea:", "In other words,",
]


def make_table_op(tag: str, insert_idx: int) -> dict:
    data = TABLES[tag]
    nrows, ncols = len(data), len(data[0])
    col_w = round(648.0 / ncols, 1)
    col_widths = [col_w] * (ncols - 1) + [round(648.0 - col_w * (ncols - 1), 1)]
    cell_colors, cell_text_colors, cell_bold = [], [], []
    for r in range(nrows):
        if r == 0:
            cell_colors.append([""] * ncols)
            cell_text_colors.append([""] * ncols)
            cell_bold.append([True] * ncols)
        else:
            bg = "#FFFFFF" if r % 2 == 1 else "#F2F5FA"
            cell_colors.append([bg] * ncols)
            cell_text_colors.append([INDIGO_HEX] + ["#1E293B"] * (ncols - 1))
            cell_bold.append([True] + [False] * (ncols - 1))
    return {
        "op": "insert-table",
        "index": insert_idx,
        "table_data": data,
        "table_header_bold": True,
        "table_header_bg_color": HDR_HEX,
        "table_header_text_color": "#FFFFFF",
        "table_font_size": 10,
        "table_cell_colors": cell_colors,
        "table_cell_text_colors": cell_text_colors,
        "table_cell_bold": cell_bold,
        "table_col_widths": col_widths,
        "table_border_color": "#D0D7DE",
    }


def main():
    h1_title = "API Overview & Communication Patterns: Complete Study Guide"
    live0 = dump_live(SCRATCH / "api_t0_live0.json")
    body0 = live0.get("body", live0).get("content", [])
    already_appended = any("paragraph" in el and para_text(el).strip() == h1_title for el in body0)

    if not already_appended:
        print(f"[API t.0] Starting Pass 1 append to {DOC_ID} (tab {TAB_ID})...", flush=True)
        b1_path = SCRATCH / "api_t0_pass1_ops.json"
        b1_path.write_text(json.dumps(OPS, indent=2), encoding="utf-8")
        print(run_gdocs(f'mutate batch {DOC_ID} -f "{b1_path}" --tab {TAB_ID}'), flush=True)
        time.sleep(2.0)
    else:
        print(f"[API t.0] Pass 1 H1 already present; resuming from Pass 2...", flush=True)

    # Pass 2a: Dump live doc, find appended section starting at our H1
    live1 = dump_live(SCRATCH / "api_t0_live1.json")
    body = live1.get("body", live1).get("content", [])

    start_el_idx = None
    for i, el in enumerate(body):
        if "paragraph" in el and para_text(el).strip() == h1_title:
            start_el_idx = i
            break
    assert start_el_idx is not None, "Could not find appended H1 in live doc!"
    sec = body[start_el_idx:]

    # Collect table placeholders (replace highest -> lowest via mutate batch insert-table)
    tbl_tasks = []
    for el in sec:
        if "paragraph" in el:
            t = para_text(el).strip()
            if t in TABLES:
                tbl_tasks.append((el["startIndex"], el["endIndex"], t))

    if tbl_tasks:
        tbl_tasks.sort(key=lambda x: x[0], reverse=True)
        for s, e, tag in tbl_tasks:
            run_gdocs(f"mutate delete {DOC_ID} {s} {e - 1} --confirm --tab {TAB_ID}")
            tbl_op_path = SCRATCH / f"api_t0_tbl_{tag.strip('[]')}.json"
            tbl_op_path.write_text(json.dumps([make_table_op(tag, s)], indent=2), encoding="utf-8")
            print(run_gdocs(f'mutate batch {DOC_ID} -f "{tbl_op_path}" --tab {TAB_ID}'), flush=True)
            print(f"[API t.0] Inserted & populated {tag} at {s}", flush=True)
            time.sleep(1.5)

    # Pass 2c: Dump live doc to style paragraphs, blue brackets, yellow highlights, lead-ins, and table alignment
    live3 = dump_live(SCRATCH / "api_t0_live3.json")
    body3 = live3.get("body", live3).get("content", [])
    start_el_idx3 = next(i for i, el in enumerate(body3) if "paragraph" in el and para_text(el).strip() == h1_title)
    sec3 = body3[start_el_idx3:]

    style_ops = []

    # 1. Paragraph & inline styles in sec3
    for el in sec3:
        if "paragraph" in el:
            s, e = el["startIndex"], el["endIndex"]
            ps = el["paragraph"].get("paragraphStyle", {})
            st = ps.get("namedStyleType", "")
            txt = para_text(el)
            if not txt:
                continue

            if st == "HEADING_1":
                style_ops.append({
                    "op": "updateParagraphStyle",
                    "start": s,
                    "end": e,
                    "shading": {"backgroundColor": {"color": {"rgbColor": NAVY_RGB}}},
                    "spaceAbove": 30,
                    "spaceBelow": 14,
                })
            elif st == "HEADING_2":
                style_ops.append({
                    "op": "updateParagraphStyle",
                    "start": s,
                    "end": e,
                    "shading": {"backgroundColor": {"color": {"rgbColor": H2_BG_RGB}}},
                    "borderLeft": H2_BORDER,
                    "spaceAbove": 22,
                    "spaceBelow": 10,
                })
            elif txt.startswith("Key idea:"):
                style_ops.append({
                    "op": "updateParagraphStyle",
                    "start": s,
                    "end": e,
                    "shading": {"backgroundColor": {"color": {"rgbColor": CALLOUT_BG_RGB}}},
                    "borderLeft": CALLOUT_BORDER,
                    "spaceAbove": 4,
                    "spaceBelow": 10,
                })
            elif txt.startswith("How to read Diagram"):
                style_ops.append({
                    "op": "updateParagraphStyle",
                    "start": s,
                    "end": e,
                    "shading": {"backgroundColor": {"color": {"rgbColor": DIAG_READ_BG_RGB}}},
                    "borderLeft": DIAG_READ_BORDER,
                    "spaceAbove": 4,
                    "spaceBelow": 10,
                })
                # Bold the "How to read Diagram N:" prefix
                m_dr = re.match(r"^How to read Diagram \d+:", txt)
                if m_dr:
                    style_ops.append({
                        "op": "style",
                        "start": s,
                        "end": s + u16len(m_dr.group(0)),
                        "bold": True,
                        "text_color": INDIGO_HEX,
                    })

            # Inline styles on NORMAL_TEXT (Rule 83 blue brackets, Rule 58 yellow, Rule 64 lead-ins)
            if st == "NORMAL_TEXT" and not txt.startswith("Diagram ") and not txt.startswith("[["):
                # Rule 83: Blue (#1D4ED8) parentheticals
                for m in re.finditer(r"\([^()]{2,}\)", txt):
                    bs = s + u16len(txt[:m.start()])
                    be = s + u16len(txt[:m.end()])
                    style_ops.append({"op": "style", "start": bs, "end": be, "text_color": BLUE_BRK_HEX})

                # Rule 58: Yellow highlights (never inside Key idea or How to read)
                if not txt.startswith("Key idea:") and not txt.startswith("How to read Diagram"):
                    for phrase in YELLOW_PHRASES:
                        idx = txt.find(phrase)
                        if idx != -1:
                            ys = s + u16len(txt[:idx])
                            ye = s + u16len(txt[:idx + len(phrase)])
                            style_ops.append({"op": "style", "start": ys, "end": ye, "bg_color": YELLOW_HEX})

                # Rule 64: Bold Indigo lead-ins
                for lbl in LEAD_INS:
                    if txt.startswith(lbl):
                        style_ops.append({
                            "op": "style",
                            "start": s,
                            "end": s + u16len(lbl),
                            "bold": True,
                            "text_color": INDIGO_HEX,
                        })

    # 2. Table cell vertical alignment (MIDDLE) via raw updateTableCellStyle if needed
    sec3_tables = [el for el in sec3 if "table" in el]
    for tbl_el in sec3_tables:
        t_start = tbl_el["startIndex"]
        style_ops.append({
            "op": "raw",
            "request": {
                "updateTableCellStyle": {
                    "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
                    "tableCellStyle": {"contentAlignment": "MIDDLE"},
                    "fields": "contentAlignment",
                }
            },
        })

    st_path = SCRATCH / "api_t0_style_ops.json"
    st_path.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(f"[API t.0] Applying {len(style_ops)} paragraph/text styles...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{st_path}" --tab {TAB_ID}'), flush=True)
    time.sleep(2.0)

    # Pass 3: Insert 4 Alex Xu diagrams highest -> lowest
    live4 = dump_live(SCRATCH / "api_t0_pre_images.json")
    body4 = live4.get("body", live4).get("content", [])
    start_el_idx4 = next(i for i, el in enumerate(body4) if "paragraph" in el and para_text(el).strip() == h1_title)
    sec4 = body4[start_el_idx4:]

    img_map = {
        "[[IMG_01]]": "api_01_buildup_gateway.png",
        "[[IMG_02]]": "api_02_sync_vs_async.png",
        "[[IMG_03]]": "api_03_realtime_and_webhook.png",
        "[[IMG_04]]": "api_04_boundaries_and_outbox.png",
    }
    img_tasks = []
    for el in sec4:
        if "paragraph" in el:
            t = para_text(el).strip()
            if t in img_map:
                img_tasks.append((el["startIndex"], el["endIndex"], t))
    assert len(img_tasks) == len(img_map), f"Expected {len(img_map)} image markers, found {len(img_tasks)}"

    img_tasks.sort(key=lambda x: x[0], reverse=True)
    for s, e, tag in img_tasks:
        png_path = IMG_DIR / img_map[tag]
        run_gdocs(f"mutate delete {DOC_ID} {s} {e - 1} --confirm --tab {TAB_ID}")
        run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png_path}" --index {s} --tab {TAB_ID}')
        print(f"[API t.0] Embedded {tag} -> {img_map[tag]} at {s}", flush=True)
        time.sleep(2.0)

    print("[API t.0] DONE! All content, tables, styles, and diagrams appended cleanly.", flush=True)


if __name__ == "__main__":
    main()
