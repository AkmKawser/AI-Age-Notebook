import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
from claude_icon_tiles import (
    FONT,
    arch_linear,
    arch_fanout,
    arch_l_turn,
    arch_before_after,
    arch_grid4,
    render_icon_tile_specs,
    wrap_svg,
)
from build_hld_outline_tab import HLD_PILLARS

TAB_ID = "t.a1nop1g6zmy9"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

HEADING_TITLE = "2.7 Distributed Rate Limiting & Load Shedding"
TOPIC_CODE = "2.7"
SLUG = "ing_2_7"

WORDS_BG_RGB = {"red": 0.9411765, "green": 0.972549, "blue": 1.0}
WORDS_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.11372549, "green": 0.30588236, "blue": 0.84705883}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 4, "unit": "PT"},
}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}
BORDER_RGB = {"red": 0.79607844, "green": 0.8352941, "blue": 0.88235295}
CELL_BORDER = {
    "color": {"color": {"rgbColor": BORDER_RGB}},
    "width": {"magnitude": 0.5, "unit": "PT"},
    "dashStyle": "SOLID",
}

HIGHLIGHT_PHRASES = [
    "Token Bucket",
    "Sliding Window Counter",
    "HTTP 429 Too Many Requests",
    "Redis Lua script",
    "race condition",
    "Load shedding",
    "goodput collapse",
    "Retry-After",
    "fail-open",
    "LIFO",
]


def ensure_pillar2_catalog():
    """Insert Pillar 2 H1 + Catalog Table at the top of t.a1nop1g6zmy9 if no tables exist yet."""
    pre_path = SCRATCH / "ing_pre_catalog.json"
    pre_path.write_text(ne.run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID}"), encoding="utf-8")
    doc = ne.load_json(pre_path)
    body = doc.get("body", doc).get("content", [])
    tables = [el for el in body if "table" in el]
    if tables:
        print(f"[Catalog] Found {len(tables)} existing table(s) in {TAB_ID}. Skipping catalog creation.", flush=True)
        return

    insert_at = body[-1]["endIndex"] - 1
    _, desc, rows_data = HLD_PILLARS[1]
    cat_rows = [["#", "Topic", "Status", "What it covers in simple words"]] + [list(r) for r in rows_data]

    b = ne.BatchNoteBuilder()
    b.add_h1("2. Traffic Ingress, Edge & Load Balancing")
    b.add_h2("Pillar 2 Catalog: Traffic Ingress, Edge & Load Balancing (8 Topics)")
    b.add_body([
        ("This tab holds detailed study notes for every topic in ", False),
        ("2. Traffic Ingress, Edge & Load Balancing", True),
        (". Each topic follows the 21-step plain-English standard. Click any ", False),
        ("Written", True),
        (" topic below to jump straight to its note.", False),
    ])
    b.add_table(cat_rows, [44.0, 210.0, 74.0, 370.0])

    ops_file = SCRATCH / "ing_catalog_ops.json"
    ops_file.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"[Catalog] Inserting Pillar 2 catalog at index {insert_at}...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{ops_file}" --index {insert_at} --tab {TAB_ID}'), flush=True)

    # Style H1 & H2 banners
    post_path = SCRATCH / "ing_post_catalog.json"
    ne.dump_live(post_path)
    doc2 = ne.load_json(post_path)
    body2 = doc2.get("body", doc2).get("content", [])
    style_ops = []
    for el in body2:
        if "paragraph" not in el:
            continue
        st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        txt = ne.para_text(el).strip()
        if st == "HEADING_1" and txt == "2. Traffic Ingress, Edge & Load Balancing":
            style_ops.append(ne.make_raw_para_style(el["startIndex"], el["endIndex"], shading_rgb=ne.NAVY_RGB))
        elif st == "HEADING_2" and "Pillar 2 Catalog" in txt:
            style_ops.append(ne.make_raw_para_style(el["startIndex"], el["endIndex"], shading_rgb=ne.H2_BG_RGB, border_left=ne.H2_BORDER))
    if style_ops:
        sf = SCRATCH / "ing_catalog_style_ops.json"
        sf.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{sf}" --tab {TAB_ID}'), flush=True)


def build_goodput_graph_svg():
    """Rule 66 Graph: Goodput Collapse (Unprotected) vs. Protected Plateau (Rate Limiting + Load Shedding)."""
    w, h = 1024, 600
    x0, y0 = 110, 505
    pw, ph = 830, 385

    def px(load):
        return x0 + (load / 200.0) * pw

    def py(goodput):
        return y0 - (goodput / 120.0) * ph

    parts = [
        f'<text x="{w/2}" y="42" text-anchor="middle" font-family=\'{FONT}\' font-size="24" font-weight="700" fill="#1E293B">'
        "Goodput Under Overload: Unprotected vs. Load Shedding</text>",
        f'<text x="{w/2}" y="70" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "Why dropping excess requests (429 / 503) keeps healthy traffic fast instead of crashing everyone</text>",
    ]

    # Shaded Overload Zone (Load > 100% capacity)
    x_cap = px(100)
    parts.append(f'<rect x="{x_cap:.1f}" y="{y0 - ph}" width="{x0 + pw - x_cap:.1f}" height="{ph}" fill="#FFE4E6" opacity="0.45"/>')
    parts.append(
        f'<text x="{(x_cap + x0 + pw)/2:.1f}" y="{y0 - ph + 30}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#BE123C">'
        "Overload Zone (Incoming Load > 100% Capacity)</text>"
    )

    # Grid lines
    for yv in [0, 25, 50, 75, 100]:
        yy = py(yv)
        parts.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0+pw}" y2="{yy:.1f}" stroke="#E2E8F0" stroke-width="1.5"/>')
        parts.append(f'<text x="{x0 - 14}" y="{yy + 6:.1f}" text-anchor="end" font-family=\'{FONT}\' font-size="15" fill="#475569">{yv}%</text>')
    for xv in [0, 50, 100, 150, 200]:
        xx = px(xv)
        parts.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y0-ph}" stroke="#E2E8F0" stroke-width="1.5"/>')
        parts.append(f'<text x="{xx:.1f}" y="{y0 + 28}" text-anchor="middle" font-family=\'{FONT}\' font-size="15" fill="#475569">{xv}%</text>')

    # Axes
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0+pw}" y2="{y0}" stroke="#1E293B" stroke-width="3"/>')
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0-ph}" stroke="#1E293B" stroke-width="3"/>')
    parts.append(f'<text x="{x0 + pw/2}" y="{h - 26}" text-anchor="middle" font-family=\'{FONT}\' font-size="18" font-weight="700" fill="#1E293B">Incoming Request Rate (% of Server Capacity)</text>')
    parts.append(f'<text x="34" y="{y0 - ph/2}" text-anchor="middle" font-family=\'{FONT}\' font-size="18" font-weight="700" fill="#1E293B" transform="rotate(-90 34 {y0 - ph/2})">Useful Completed Work (Goodput)</text>')

    # Capacity vertical line
    parts.append(f'<line x1="{x_cap:.1f}" y1="{y0}" x2="{x_cap:.1f}" y2="{y0-ph}" stroke="#64748B" stroke-width="2.2" stroke-dasharray="7 5"/>')

    # Protected Plateau (Green): climbs 0->100%, stays steady at ~98% up to 200%
    prot_pts = " ".join([
        f"{px(0):.1f},{py(0):.1f}",
        f"{px(95):.1f},{py(95):.1f}",
        f"{px(105):.1f},{py(98):.1f}",
        f"{px(200):.1f},{py(98):.1f}",
    ])
    parts.append(f'<polyline points="{prot_pts}" fill="none" stroke="#15803D" stroke-width="5" stroke-linejoin="round"/>')
    parts.append(f'<text x="{px(155):.1f}" y="{py(98) - 14:.1f}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#15803D">With Rate Limit + Load Shedding (Steady 98%)</text>')

    # Unprotected Collapse (Crimson): climbs 0->100%, then crashes toward ~5% (queues + timeouts + retries)
    unprot_pts = " ".join([
        f"{px(0):.1f},{py(0):.1f}",
        f"{px(95):.1f},{py(95):.1f}",
        f"{px(105):.1f},{py(92):.1f}",
        f"{px(125):.1f},{py(48):.1f}",
        f"{px(150):.1f},{py(15):.1f}",
        f"{px(200):.1f},{py(4):.1f}",
    ])
    parts.append(f'<polyline points="{unprot_pts}" fill="none" stroke="#BE123C" stroke-width="4.8" stroke-linejoin="round"/>')
    parts.append(f'<text x="{px(162):.1f}" y="{py(15) + 28:.1f}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#BE123C">No Protection (Goodput Collapses to ~0%)</text>')

    return wrap_svg("\n".join(parts), w, h), w, h


def get_diagram_specs():
    """9 baseline Claude Icon-Tile PNGs + 1 Rule 66 Goodput Graph."""
    return [
        (
            "d01_concept.png",
            arch_before_after(
                ("bot", "crimson", "Traffic Flood", "10x burst hits app"),
                ("warning", "crimson", "Goodput Collapse", "All users time out"),
                ("shield", "blue", "Rate Limiter + Shed", "Blocks excess early"),
                ("server", "green", "Healthy Servers", "100% capacity stays fast"),
                before_lbl="Without protection: queues choke everyone",
                after_lbl="With 429 + 503 shedding: healthy users stay fast",
            ),
        ),
        (
            "d01b_goodput_graph.png",
            build_goodput_graph_svg(),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("bot", "crimson", "Runaway Client", "Loops 5,000 req/s"),
                    ("globe", "blue", "API Gateway", "Runs Redis Lua check"),
                    ("shield_x", "crimson", "429 Too Many", "Stops burst at edge"),
                    ("server", "green", "Checkout API", "Serves real shoppers fast"),
                ],
                edge_labels=["Hits edge", "Bucket empty", "Protects core"],
                return_loop=("Retry-After: 5s", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("person", "crimson", "1 Buggy Script", "100K requests/min"),
                [
                    ("server", "crimson", "App Threads Full", "CPU 100% stuck"),
                    ("database", "crimson", "DB Pool Exhausted", "Connections time out"),
                    ("warning", "amber", "Paying Users Fail", "Collateral outage"),
                ],
                edge_labels=["Floods API", "Starves DB", "Hurts everyone"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("door", "amber", "Unchecked Door", "Entire crowd rushes in"),
                ("warning", "crimson", "Kitchen Frozen", "Zero dishes served"),
                ("ticket", "blue", "Velvet Rope + Cap", "5 tokens per minute"),
                ("shield", "green", "Calm Dining Room", "Every table served fast"),
                before_lbl="Too many inside = nobody gets food",
                after_lbl="Bouncer caps entry so kitchen stays at peak",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "API Client", "Sends request"),
                    ("globe", "teal", "Edge Gateway", "Extracts key + IP"),
                    ("database", "purple", "Redis Lua", "Atomic token check"),
                    ("server", "green", "Backend Service", "Runs if allowed"),
                ],
                [
                    ("shield", "green", "200 OK + Headers", "X-RateLimit-Remaining"),
                    ("monitor", "slate", "429 Counter", "Logs blocked spikes"),
                ],
                step_labels=["Hits edge", "Lua EVAL", "Allowed", "Logs metric", "Replies"],
                drop_col=3,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("key", "blue", "Read Bucket", "Tokens + last_ts"),
                    ("clock", "amber", "Refill Math", "Add elapsed * rate"),
                    ("shield", "green", "Atomic Deduct", "1 token in single Lua"),
                    ("database", "purple", "Write Back + TTL", "Expire idle keys"),
                ],
                edge_labels=["1 Lua script", "No race condition", "Save & return"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Lua Script", "KEYS[1] = user_123"),
                    ("clock", "amber", "Refill Tokens", "min(cap, old + dt*rate)"),
                    ("shield", "green", "tokens >= 1", "Decrement & allow"),
                    ("shield_x", "crimson", "tokens < 1", "Return 0 -> HTTP 429"),
                ],
                edge_labels=["Runs atomically", "Checks balance", "Enforces quota"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "Burst Test (k6)", "Sends 2x limit at :59s"),
                    ("globe", "teal", "Gateway + Redis", "Tests window edges"),
                    ("warning", "amber", "Redis Timeout", "Tests fail-open path"),
                    ("shield", "green", "Verified Safe", "Zero 500s on outage"),
                ],
                edge_labels=["Boundary spike", "Kills Redis", "Checks graceful fallback"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("globe", "blue", "Overloaded Server", "Queue age > 200 ms"),
                [
                    ("shield", "green", "Critical: Checkout", "Always admitted"),
                    ("clock", "amber", "Normal: Search", "LIFO freshest first"),
                    ("shield_x", "crimson", "Low: Analytics", "Shed immediately (503)"),
                ],
                edge_labels=["Tier 1 protected", "Drops stale waits", "Shed early at edge"],
                problem=False,
            ),
        ),
    ]


def build_note():
    b = ne.BatchNoteBuilder()
    b.add_h1(HEADING_TITLE)

    # 1. The concept in detail (Rule 65 deep conceptual + Rule 66 graph + walkthrough)
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Why this matters so much:", True),
        (" Every public API or web service has finite CPU, memory, and database connections. Without traffic guards, a single buggy client loop, traffic spike, or bot storm can exhaust your servers in seconds and knock out every healthy user. Distributed rate limiting and load shedding are the two complementary shields that keep your system stable under extreme pressure [1][2].", False),
    ])
    b.add_body([
        ("First, ", True),
        ("What Rate Limiting Is (Fairness and Quota Enforcement at the Gate):", True),
        (" Rate limiting counts how many requests a specific caller (identified by user ID, API key, or IP address) sends within a time window. Once that caller crosses their allowed quota, the gateway immediately rejects extra requests with ", False),
        ("HTTP 429 Too Many Requests", True),
        (" and a ", False),
        ("Retry-After", True),
        (" header, without forwarding the work to your application servers or database [1].", False),
    ])
    b.add_body([
        ("Second, ", True),
        ("The Five Rate-Limiting Algorithms (How Counters Behave):", True),
        (" Engineers choose among five algorithms depending on memory and burstiness [1][2]. ", False),
        ("Token Bucket", True),
        (" holds up to N tokens and refills at a steady rate—allowing short bursts while enforcing a long-term average. ", False),
        ("Leaky Bucket", True),
        (" queues requests and drains them at a strict constant pace, smoothing spiky traffic. ", False),
        ("Fixed Window Counter", True),
        (" resets a simple counter every minute—tiny in memory, but vulnerable to a 2x spike right across the minute boundary (e.g., 100 requests at 12:00:59 and 100 at 12:01:01). ", False),
        ("Sliding Window Log", True),
        (" stores every request timestamp for exact accuracy at high RAM cost. ", False),
        ("Sliding Window Counter", True),
        (" blends the current and previous fixed windows with a weighted average, giving smooth boundary protection using only two numbers [1].", False),
    ])
    b.add_body([
        ("Third, ", True),
        ("Why Distributed Rate Limiting Is Hard (Shared State and Race Conditions):", True),
        (" If you run 20 gateway servers behind a load balancer, storing counters in each gateway's local RAM fails because a caller can hit 20 different boxes and get 20x the limit. Storing counters in a shared Redis cluster fixes visibility—but introduces a classic ", False),
        ("race condition", True),
        (": two gateways reading 'count = 9' at the same microsecond both think they are #10 and both allow the request. Running the read-check-increment inside a single atomic ", False),
        ("Redis Lua script", True),
        (" eliminates the race condition in one network round-trip [1][3].", False),
    ])
    b.add_body([
        ("Fourth, ", True),
        ("Load Shedding (Protecting the Server From Total Collapse):", True),
        (" Rate limiting stops *individual callers* who exceed their fair share, whereas ", False),
        ("Load shedding", True),
        (" protects the *server itself* when legitimate total traffic from millions of normal users exceeds capacity [4]. Instead of letting queues grow until every request times out—causing ", False),
        ("goodput collapse", True),
        (" where servers burn 100% CPU on expired requests—load shedding drops low-priority work early with HTTP 503 and processes remaining queues ", False),
        ("LIFO", True),
        (" (newest requests first) so callers who have not timed out yet get fast answers [4].", False),
    ])
    b.add_body([
        ("What this is NOT:", True),
        (" Rate limiting is not a full volumetric L3/L4 DDoS scrubbing firewall (which blocks massive packet floods at the network edge before TCP even completes), nor is it a replacement for scaling your slow database queries.", False),
    ])
    b.add_diagram(1, "Without guards, traffic bursts cause goodput collapse; rate limiting and load shedding keep core servers fast.")
    b.add_diagram(2, "Goodput curve under overload: why dropping excess requests (429/503) keeps healthy work steady at 98%.")
    b.add_body([("How to read this graph (Beginner to Advanced):", True)])
    b.add_body([
        ("First (Beginner — The Axes):", True),
        (" The bottom axis shows how much traffic is arriving compared to what your servers can handle (100% = full capacity). The left axis shows Goodput—how much *useful* work actually finishes on time before users give up.", False),
    ])
    b.add_body([
        ("Second (Intermediate — Why the Red Line Crashes):", True),
        (" Up to 100% load, both lines climb together. The moment traffic crosses into the pink Overload Zone (>100%), the unprotected red line collapses toward 0%! Why? Because requests sit in long queues, time out after 30 seconds, trigger client retries, and waste 100% of server CPU on dead requests. Meanwhile, the green line (with rate limiting and load shedding) rejects excess requests in <1 ms and keeps serving ~98% useful work [4].", False),
    ])
    b.add_body([
        ("Third (Advanced — Work Conservation & Retry Amplification):", True),
        (" Unprotected overload turns into a death spiral because retry storms multiply incoming load while garbage collection and context-switching steal CPU. Dropping excess work at the outermost edge (cheap 429/503) plus ", False),
        ("LIFO", True),
        (" queue ordering ensures every CPU cycle inside the core cluster goes toward requests that can still succeed within their deadline [4].", False),
    ])
    b.add_callout("Key idea:", "Use distributed rate limiting (Token Bucket / Sliding Window in atomic Redis Lua) to enforce fair per-caller quotas, and use load shedding (priority tiers + LIFO) to save the whole system during massive global spikes.")

    # 2. Real-world example (Diagram -> IMG_03)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("Burst", True),
        (" = a sudden short spike of many requests in 1–2 seconds. ", False),
        ("HTTP 429", True),
        (" = standard status code telling a client 'Slow down, you hit your limit'. ", False),
        ("Fail-open", True),
        (" = letting traffic through safely if the rate-limiter Redis itself has a brief hiccup, instead of breaking the whole website.", False),
    ])
    b.add_body([
        ("Think of an online payment API like Stripe or a concert ticketing gateway. Let us walk through one traffic spike step by step:", False),
    ])
    b.add_bullets([
        [("Step 1:", True), (" One merchant deploys a buggy script that accidentally loops 5,000 checkout API calls per second.", False)],
        [("Step 2:", True), (" Each request hits the API Gateway, which runs a ", False), ("Redis Lua script", True), (" checking that merchant's ", False), ("Token Bucket", True), (" (100 req/s limit).", False)],
        [("Step 3:", True), (" After the first 100 calls, the bucket hits zero. The gateway immediately returns ", False), ("HTTP 429 Too Many Requests", True), (" with ", False), ("Retry-After", True), (": 5s.", False)],
        [("Step 4:", True), (" All other merchants' checkout requests pass straight through to the healthy servers at normal 40 ms speed.", False)],
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" Without edge rate limiting, that single buggy merchant's 5,000 req/s flood would fill every app thread and database connection pool, taking down payments for thousands of innocent businesses. ", False),
        ("What changes with it:", True),
        (" Real platforms like Stripe, Cloudflare, and GitHub isolate every API key's quota at the edge and attach ", False),
        ("X-RateLimit-Remaining", True),
        (" headers so well-behaved clients slow down automatically [1][2].", False),
    ])
    b.add_body([("What to notice:", True)])
    b.add_bullets([
        [("First,", True), (" rejecting excess calls at the edge costs almost zero CPU compared to running database queries.", False)],
        [("Second,", True), (" the ", False), ("Retry-After", True), (" header prevents aggressive retry loops.", False)],
        [("Third,", True), (" if a global flash sale hits 100,000 different users at once (each within their own quota), ", False), ("Load shedding", True), (" steps in to drop non-critical analytics calls first.", False)],
    ])
    b.add_diagram(3, "Payment API spike: gateway blocks one runaway script with HTTP 429 so normal merchants stay fast.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("Rate limiting sits at the ", False),
        ("High-Level Design (HLD)", True),
        (" ingress layer (API Gateway / Edge), while load shedding lives inside both gateways and core services.", False),
    ])
    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does Rate Limiting / Shedding Live Here?"],
            ["Requirements & SLA", "Define fair usage tiers (Free vs. Pro) and critical vs. droppable features.", "Sets quotas and priority tiers"],
            ["High-Level Design (HLD)", "Place distributed rate limiters at Edge/Gateway + Redis + shedding rules.", "YES — Core Ingress HLD"],
            ["Application Architecture", "Add middleware returning 429/503, Retry-After headers, and LIFO queues.", "Enforces per-service shedding"],
            ["Low-Level Design (LLD)", "Implement Token Bucket / Lua script and thread-pool concurrency limits.", "Implements exact math"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Four quick terms make every rate-limiting discussion effortless:", False),
    ])
    b.add_bullets([
        [("Quota / Limit Key:", True), (" What you group requests by—usually user_id, api_key, ip_address, or route (e.g., /login).", False)],
        [("HTTP 429 vs. HTTP 503:", True), (" 429 means 'You (caller) sent too many requests'; 503 means 'We (server) are overloaded right now'.", False)],
        [("Atomic Operation:", True), (" A step (like Redis Lua) that runs start-to-finish without another request sneaking in halfway.", False)],
        [("Goodput vs. Throughput:", True), (" Throughput counts all responses (including timed-out errors); goodput counts only successful, useful responses [4].", False)],
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("Token Bucket and Leaky Bucket began in 1980s telecom networks to keep router wires from overflowing, then evolved into cloud API gateways and SRE load shedding [1][4].", False),
    ])
    b.add_table(
        [
            ["Era / Year", "Milestone", "Who / Where"],
            ["1986–1990", "Leaky Bucket & Token Bucket created for ATM/packet network traffic shaping.", "Jonathan Turner / Telecom Standards"],
            ["2012", "RFC 6585 standardized HTTP 429 Too Many Requests.", "IETF HTTP Working Group"],
            ["2016", "Google SRE Book formalized overload, goodput collapse, and graceful load shedding.", "Google SRE [4]"],
            ["2017–Present", "Stripe & Cloudflare popularized Redis Lua distributed limiters & global edge quotas.", "Stripe Engineering / Cloudflare [2][3]"],
        ],
        [105.0, 353.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Exact early telecom patent/paper dates vary slightly, while RFC 6585 (2012) and Google SRE (2016) [4] are primary references.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("The names come straight from physical water buckets and electrical power grids.", False),
    ])
    b.add_table(
        [
            ["Term", "Why It Is Called That", "Quick Picture"],
            ["Rate Limiting", "Caps the *rate* (requests per second/minute) a caller can send.", "100 requests per minute per API key."],
            ["Token Bucket", "A bucket fills with tokens; each request spends 1 token.", "Allows bursts up to bucket size."],
            ["Leaky Bucket", "Water pours in fast, leaks out of a bottom hole at fixed speed.", "Smooths spiky traffic."],
            ["Load Shedding", "Borrowed from power grids dropping non-essential neighborhoods to prevent blackouts.", "Drop analytics so checkout stays up [4]."],
        ],
        [155.0, 303.0, 240.0],
    )
    b.add_callout("Caution:", "Do not treat Rate Limiting and Load Shedding as synonyms. Rate limiting enforces *per-caller* fairness; load shedding protects *global server health* even when every caller is obeying their quota.")

    # 7. The problem it solves (Diagram -> IMG_04)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("When a service has no rate limiter or load shedder, one noisy neighbor or flash crowd fills up server worker threads and exhausts the database connection pool. Once queues grow longer than client timeouts, servers waste 100% of their CPU processing requests that callers have already canceled—while paying users suffer cascading 504 timeouts [4]. Rate limiting stops abusive callers at the gate, and load shedding keeps core queues short and fast.", False),
    ])
    b.add_diagram(4, "Cascade of an unprotected spike: 1 buggy script starves app threads, DB pools, and innocent users.")

    # 8. Real-life analogy (Diagram -> IMG_05)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Think of a popular restaurant with a small kitchen. If there is no host at the front door, 200 hungry guests rush inside at once, crowd the aisles, and yell orders—the kitchen freezes and nobody gets food (", False),
        ("goodput collapse", True),
        ("). Putting a host outside with a velvet rope (", False),
        ("Rate Limiting", True),
        (") caps how many guests enter per minute, while temporarily pausing complex side-orders during rush hour (", False),
        ("Load Shedding", True),
        (") guarantees every seated table gets hot food on time.", False),
    ])
    b.add_diagram(5, "Restaurant analogy: velvet rope + ticket cap keeps the kitchen running smoothly at peak speed.")
    b.add_callout("Where the analogy breaks:", "A restaurant host works at one physical door, whereas cloud APIs have dozens of gateway servers worldwide that must share one distributed counter in Redis.")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("You apply rate limiting and shedding at multiple layers depending on the threat [1][2][4]:", False),
    ])
    b.add_table(
        [
            ["Layer", "Protection Type", "Real Tools"],
            ["CDN / Edge PoPs", "IP-based burst limits & bot throttling before origin.", "Cloudflare, AWS WAF, Fastly"],
            ["API Gateway", "Per-API-key & per-user Token Bucket / Sliding Window.", "Kong, Envoy, AWS API Gateway + Redis"],
            ["Core Microservices", "Adaptive concurrency limits & priority load shedding (503).", "Envoy Adaptive Concurrency, Netflix Concurrency Limits"],
            ["Login / OTP Endpoints", "Strict brute-force lockouts (e.g., 5 tries / 15 min).", "Redis Sliding Window + CAPTCHA"],
        ],
        [165.0, 293.0, 240.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("Five building blocks power a production distributed rate limiter and load shedder [1][3]:", False),
    ])
    b.add_table(
        [
            ["Component", "Role", "Why It Matters"],
            ["Rule Config Store", "Holds quotas (e.g., Free=60/min, Pro=6,000/min).", "Allows instant updates without redeploy."],
            ["Gateway Middleware", "Extracts key (user_id / IP) and enforces allow/429.", "Stops bad traffic before app logic runs."],
            ["Redis + Lua Script", "Stores counters/timestamps and updates atomically.", "Prevents race conditions across gateways."],
            ["Local In-Memory Cache", "Short fallback / hot-key cache if Redis slows down.", "Enables fast fail-open resilience."],
            ["Priority Shedder", "Tracks queue age / CPU and drops low-tier calls.", "Prevents goodput collapse under overload [4]."],
        ],
        [170.0, 278.0, 250.0],
    )

    # 11. How the parts cooperate (Diagram -> IMG_06)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("Here is the exact request path through a distributed rate limiter:", False),
    ])
    b.add_bullets([
        [("First,", True), (" the client sends an API call to any Edge Gateway.", False)],
        [("Second,", True), (" the gateway extracts the quota key (e.g., ", False), ("api_key:merch_42", True), (") and invokes the ", False), ("Redis Lua script", True), (".", False)],
        [("Third,", True), (" if tokens remain, Redis decrements 1 token and the gateway forwards the request to the backend service.", False)],
        [("Fourth,", True), (" the response returns with ", False), ("X-RateLimit-Remaining", True), (" headers—or ", False), ("HTTP 429", True), (" if empty—while metrics track blocked spikes.", False)],
    ])
    b.add_diagram(6, "End-to-end flow: gateway extracts key, Redis Lua checks atomically, and metrics log 429 blocks.")

    # 12. What happens inside the tools (Diagram -> IMG_07)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Why does every senior design use a ", False),
        ("Redis Lua script", True),
        (" instead of separate ", False),
        ("GET", True),
        (" and ", False),
        ("SET", True),
        (" commands [1][3]? Redis executes Lua scripts single-threadedly from start to finish with zero interruptions. Inside one Lua call, Redis reads ", False),
        ("(tokens, last_refill_ts)", True),
        (", computes elapsed seconds * refill_rate, caps at bucket capacity, subtracts 1 if >= 1, writes the new state with a TTL so idle keys auto-clean, and returns allow/deny—all in one atomic ~0.5 ms round-trip.", False),
    ])
    b.add_diagram(7, "Inside Redis Lua: read, refill by elapsed time, atomic deduct, and auto-expire TTL in one single step.")

    # 13. See it in code (Diagram -> IMG_08)
    b.add_h2("13. See it in code")
    b.add_body([
        ("Here is the actual ", False),
        ("Token Bucket", True),
        (" Lua logic used inside Redis by production gateways:", False),
    ])
    b.add_code([
        "-- KEYS[1] = bucket key, ARGV = [capacity, refill_per_sec, now_sec]",
        "local cap = tonumber(ARGV[1])",
        "local rate = tonumber(ARGV[2])",
        "local now = tonumber(ARGV[3])",
        "local data = redis.call('HMGET', KEYS[1], 'tokens', 'ts')",
        "local tokens = tonumber(data[1]) or cap",
        "local last_ts = tonumber(data[2]) or now",
        "tokens = math.min(cap, tokens + (now - last_ts) * rate)",
        "if tokens < 1 then return 0 end",
        "redis.call('HMSET', KEYS[1], 'tokens', tokens - 1, 'ts', now)",
        "redis.call('EXPIRE', KEYS[1], math.ceil(cap / rate) * 2)",
        "return 1",
    ])
    b.add_bullets([
        [("Lines 5–7:", True), (" Loads saved tokens and timestamp (defaulting to a full bucket for brand-new callers).", False)],
        [("Line 8:", True), (" Refills tokens based on elapsed time without ever running a background timer!", False)],
        [("Lines 9–12:", True), (" Denies (`0` -> ", False), ("HTTP 429", True), (") if < 1 token; otherwise deducts 1, sets TTL cleanup, and returns `1`.", False)],
    ])
    b.add_diagram(8, "Redis Lua Token Bucket trace: lazy time-based refill, atomic check, and clean 429 or 200 decision.")

    # 14. Error handling and testing (Diagram -> IMG_09)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("What happens if your Redis rate-limiter cluster itself times out? Always decide between ", False),
        ("fail-open", True),
        (" (let requests through using a local fallback limit so a Redis blip never takes down your whole product) vs. fail-closed (block requests—only for ultra-sensitive auth/payment endpoints) [1][2]. For testing, ", False),
        ("First,", True),
        (" send a 2x boundary spike across minute `:59` and `:01` using k6 to verify your window algorithm. ", False),
        ("Second,", True),
        (" kill Redis mid-test to prove your gateway fails open cleanly in <5 ms without returning HTTP 500s.", False),
    ])
    b.add_diagram(9, "Testing pipeline: verify boundary bursts and Redis outage fail-open behavior before production.")

    # 15. Going deeper (Diagram -> IMG_10)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("At massive scale, checking Redis on every single request can itself become a bottleneck, and global load shedding needs smarter rules [4]. ", False),
        ("First,", True),
        (" gateways batch-sync counters with Redis every 50–100 ms in local memory (trading tiny precision for 10x higher throughput). ", False),
        ("Second,", True),
        (" adaptive load shedding (like Envoy/Google's CoDel) watches ", False),
        ("queue wait time", True),
        (" rather than static CPU%: if requests wait >200 ms, it sheds low-priority tiers immediately and serves remaining queues ", False),
        ("LIFO", True),
        (" [4].", False),
    ])
    b.add_diagram(10, "Priority load shedding: protect Tier 1 checkout, serve normal search LIFO, and shed low-priority analytics.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Avoid these four common traps when building rate limiters:", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Fails", "Production Fix"],
            ["Storing counters in gateway RAM only", "Each of 20 servers counts separately -> 20x limit leak.", "Centralize counters in Redis + Lua (or batch-sync)."],
            ["Using Fixed Window without awareness", "2x burst at :59s and :01s slips past the cap.", "Use Token Bucket or Sliding Window Counter [1]."],
            ["Failing closed on Redis timeout", "A 1-second Redis hiccup blocks 100% of paying users.", "Fail-open with a generous local emergency cap."],
            ["Using FIFO queues during overload", "Oldest requests time out right as they finish; everyone fails.", "Use short queues + LIFO + early 503 load shedding [4]."],
        ],
        [185.0, 263.0, 250.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("How rate limiting and load shedding compare to related traffic guards:", False),
    ])
    b.add_table(
        [
            ["Mechanism", "Primary Goal", "How It Differs"],
            ["Rate Limiting (429)", "Enforce fair per-caller quotas.", "Tracks per-user/API-key rates [1]."],
            ["Load Shedding (503)", "Keep overloaded server healthy.", "Drops low-priority work regardless of caller [4]."],
            ["Circuit Breaker", "Stop calling a *failing downstream* dependency.", "Protects downstream services from retry storms."],
            ["Backpressure", "Tell upstream producers to slow down.", "Flow control inside async pipelines (Kafka/TCP)."],
        ],
        [170.0, 248.0, 280.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Compare the top rate-limiting algorithms to pick the right one for your traffic:", False),
    ])
    b.add_table(
        [
            ["Algorithm", "Memory / Key", "Burst Handling", "Best For"],
            ["Token Bucket", "Tiny (2 numbers)", "Allows controlled bursts up to cap.", "General public APIs (Stripe, AWS) [1][2]."],
            ["Leaky Bucket", "Queue size", "Zero bursts; strictly smooth output.", "Protecting fragile downstream DBs."],
            ["Fixed Window", "Tiny (1 integer)", "2x spike risk at window edges.", "Simple internal quotas where slight bursts are OK."],
            ["Sliding Window Counter", "Tiny (2 numbers)", "Smooths boundary spikes (~99.9% exact).", "High-scale edge gateways (Cloudflare) [1]."],
        ],
        [155.0, 115.0, 214.0, 214.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("Rate limiting is one of the top 5 most-asked HLD interview questions:", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["How do you prevent race conditions in a Redis rate limiter?", "Put the read, refill/check, and increment inside a single Redis Lua script so it executes atomically without interleaving [1][3]."],
            ["What is the difference between Rate Limiting and Load Shedding?", "Rate limiting rejects specific callers who exceed their quota (HTTP 429). Load shedding drops excess or low-priority traffic when the server itself is overloaded (HTTP 503) to prevent goodput collapse [4]."],
            ["What happens if Redis goes down?", "Most APIs fail-open with a local in-memory fallback limit so a Redis outage does not take down the entire business."],
            ["Why is Sliding Window Counter preferred over Sliding Window Log at scale?", "Sliding Window Log stores every timestamp in memory (expensive for millions of users), whereas Sliding Window Counter needs only two integers per key [1]."],
        ],
        [248.0, 450.0],
    )

    # 20. Check yourself (Table)
    b.add_h2("20. Check yourself")
    b.add_body([
        ("Test your understanding before moving to the next topic:", False),
    ])
    b.add_table(
        [
            ["Self-Test Question", "Answer"],
            ["1. Which HTTP status code should a rate limiter return, and with what header?", "HTTP 429 Too Many Requests, along with a Retry-After header."],
            ["2. Why does an overloaded FIFO queue cause goodput to drop toward zero?", "By the time a request reaches the front of a long FIFO queue, its caller has already timed out—so the server wastes CPU on dead work [4]."],
            ["3. Why does Token Bucket not need a background cron job to refill tokens?", "It calculates elapsed time lazily on the next incoming request: (now - last_ts) * rate."],
        ],
        [268.0, 430.0],
    )

    # 21. References (Table - Rule 7)
    b.add_h2("21. References")
    b.add_body([
        ("Primary sources cited inline throughout this note:", False),
    ])
    b.add_table(
        [
            ["Ref #", "Source / Author", "What It Covers"],
            ["[1]", "Alex Xu, System Design Interview — An Insider's Guide (Vol. 1, Chapter 4: Design a Rate Limiter)", "Token Bucket, Leaky Bucket, Fixed/Sliding Windows, and distributed Redis synchronization."],
            ["[2]", "Brandur Leach, 'Scaling your API with rate limiters' (Stripe Engineering Blog, 2017)", "Production Token Buckets, concurrent request limiters, and load shedding at Stripe."],
            ["[3]", "Redis Documentation, 'Programmability with Lua & Rate Limiting Patterns'", "Atomic read-modify-write execution using EVAL/EVALSHA Lua scripts."],
            ["[4]", "Betsy Beyer et al., Site Reliability Engineering (O'Reilly / Google, 2016), Chapter 22: Addressing Cascading Failures", "Overload, goodput collapse, LIFO queue management, and graceful load shedding."],
        ],
        [60.0, 318.0, 320.0],
    )

    return b


def apply_post_styles_and_highlights(heading_title: str):
    """Apply Rule 56 MIDDLE alignment + padding on all tables, Rule 59 blue Words-you-need box, and Rule 58 yellow highlights."""
    p = SCRATCH / f"post_style_{SLUG}.json"
    ne.dump_live(p)
    doc = ne.load_json(p)
    body = doc.get("body", doc).get("content", [])

    reqs = []
    for el in body:
        if "table" not in el:
            continue
        ts = el["startIndex"]
        rows = el["table"].get("tableRows", [])
        if not rows:
            continue
        nr = len(rows)
        nc = len(rows[0].get("tableCells", []))
        reqs.append({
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

    sec_start = None
    for i, el in enumerate(body):
        if "paragraph" in el and ne.para_text(el).strip() == heading_title:
            sec_start = i
            break
    if sec_start is not None:
        for el in body[sec_start:]:
            if "paragraph" not in el:
                continue
            txt = ne.para_text(el)
            s_el = el["startIndex"]
            if txt.strip().startswith("Words you need:"):
                reqs.append({
                    "updateParagraphStyle": {
                        "range": {"startIndex": s_el, "endIndex": el["endIndex"], "tabId": TAB_ID},
                        "paragraphStyle": {
                            "shading": {"backgroundColor": {"color": {"rgbColor": WORDS_BG_RGB}}},
                            "borderLeft": WORDS_BORDER,
                        },
                        "fields": "shading,borderLeft",
                    }
                })
            st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
            if st in ("NORMAL_TEXT", "") and not txt.strip().startswith(("Key idea:", "Caution:", "Where the analogy breaks:", "Diagram ")):
                for phrase in HIGHLIGHT_PHRASES:
                    idx = txt.find(phrase)
                    if idx != -1:
                        reqs.append({
                            "updateTextStyle": {
                                "range": {"startIndex": s_el + idx, "endIndex": s_el + idx + len(phrase), "tabId": TAB_ID},
                                "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}},
                                "fields": "backgroundColor",
                            }
                        })

    if reqs:
        ops = [{"op": "raw", "raw_request": r} for r in reqs]
        bf = SCRATCH / f"post_style_{SLUG}_ops.json"
        bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
        print(f"[{TOPIC_CODE}] Applying {len(ops)} Rule 56/58/59 polish ops...", flush=True)
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {TAB_ID}'), flush=True)


def main():
    ensure_pillar2_catalog()

    img_dir = SCRATCH / f"sec_{SLUG}_imgs"
    specs = get_diagram_specs()
    asyncio.run(render_icon_tile_specs(specs, img_dir))

    async def noop_render(*args, **kwargs):
        return None
    ne.render_svg_specs = noop_render

    diagram_specs_for_engine = [(fname, "", "") for fname, _ in specs]
    ne.run_topic_pipeline(
        slug=SLUG,
        heading_title=HEADING_TITLE,
        topic_code=TOPIC_CODE,
        catalog_table_idx=0,
        catalog_row_idx=7,
        build_note_fn=build_note,
        diagram_specs=diagram_specs_for_engine,
        svg_wrap_fn=lambda t, b: "",
        expected_tables=11,
    )

    apply_post_styles_and_highlights(HEADING_TITLE)
    print(f"COMPLETE: {HEADING_TITLE} in {TAB_ID}!", flush=True)


if __name__ == "__main__":
    main()
