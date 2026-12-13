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

TAB_ID = "t.a1nop1g6zmy9"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

HEADING_TITLE = "2.2 CDNs & Edge Caching (PoPs, Origin Shield, DSA, Edge Workers)"
TOPIC_CODE = "2.2"
SLUG = "ing_2_2"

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
    "Content Delivery Network (CDN)",
    "Points of Presence (PoPs)",
    "cache hit",
    "Cache-Control",
    "Origin Shield",
    "Dynamic Site Acceleration (DSA)",
    "Edge Workers",
    "stale-while-revalidate",
    "thundering herd",
    "V8 isolates",
]


def build_cdn_latency_svg():
    """Rule 66 Quantitative Graph: Page/API Load Time (Direct Origin vs. DSA vs. Edge Cache Hit)."""
    w, h = 1024, 560
    bars = [
        ("Edge PoP Cache Hit", "~15 ms (Local PoP)", 48, "#15803D", "25x faster"),
        ("Origin Shield Hit (Regional)", "~45 ms (Collapsed Miss)", 135, "#0F766E", "8x faster"),
        ("DSA Dynamic API (Uncached)", "~160 ms (Pre-warmed TCP)", 310, "#1D4ED8", "2.4x faster"),
        ("Direct Origin Across Ocean", "~380 ms (Cold TCP + TLS)", 640, "#BE123C", "1x slow baseline"),
    ]
    parts = [
        f'<text x="{w/2}" y="44" text-anchor="middle" font-family=\'{FONT}\' font-size="24" font-weight="700" fill="#1E293B">'
        "CDN Latency Breakdown: Edge Hit vs. Origin Shield vs. DSA</text>",
        f'<text x="{w/2}" y="72" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "End-to-end user response time for a distant user (e.g., Tokyo user -> US-East origin)</text>",
    ]
    x0, y_start, row_h = 285, 130, 96
    for i, (label, time_str, bw, col, mult) in enumerate(bars):
        cy = y_start + i * row_h
        parts.append(
            f'<text x="{x0 - 16}" y="{cy + 22}" text-anchor="end" font-family=\'{FONT}\' font-size="17" font-weight="700" fill="#1E293B">{label}</text>'
        )
        parts.append(
            f'<text x="{x0 - 16}" y="{cy + 44}" text-anchor="end" font-family=\'{FONT}\' font-size="14" fill="#475569">{time_str}</text>'
        )
        parts.append(f'<rect x="{x0}" y="{cy + 4}" width="{bw}" height="42" rx="8" fill="{col}"/>')
        parts.append(
            f'<text x="{x0 + bw + 14}" y="{cy + 31}" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="{col}">{mult}</text>'
        )
    return wrap_svg("\n".join(parts), w, h), w, h


def get_diagram_specs():
    """9 baseline Claude Icon-Tile PNGs + 1 Rule 66 CDN Latency Graph."""
    return [
        (
            "d01_concept.png",
            arch_before_after(
                ("person", "amber", "Global Users", "Cross 10,000 km ocean"),
                ("server", "crimson", "1 Origin Server", "380 ms lag + overloaded"),
                ("globe", "blue", "Edge PoPs + Shield", "Serves local + collapses misses"),
                ("shield", "green", "Fast & Calm Origin", "15 ms hits, 95% less load"),
                before_lbl="Direct to origin: slow TLS & heavy traffic",
                after_lbl="CDN edge + Origin Shield: fast everywhere",
            ),
        ),
        (
            "d01b_cdn_latency.png",
            build_cdn_latency_svg(),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("phone", "blue", "Viewer Phone", "Opens video feed"),
                    ("globe", "teal", "Local Edge PoP", "Serves thumbnails in 15ms"),
                    ("shield", "purple", "Origin Shield", "Caches missed chunks"),
                    ("database", "amber", "Origin Storage", "Only 1 fetch per chunk"),
                ],
                edge_labels=["HTTPS GET", "Cache miss ->", "Collapsed fetch"],
                return_loop=("Instant playback", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("warning", "crimson", "Cache Expires", "200 PoPs miss at once"),
                [
                    ("server", "crimson", "Origin CPU 100%", "200x duplicate fetches"),
                    ("database", "crimson", "DB Saturated", "Rebuilds same page"),
                    ("clock", "amber", "Users Time Out", "Thundering herd outage"),
                ],
                edge_labels=["Storm hits origin", "Locks queries", "Slow responses"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("person", "amber", "Every Shopper", "Drives to main factory"),
                ("clock", "crimson", "4-Hour Trip", "Highway & dock jammed"),
                ("grid", "green", "Neighborhood Stores", "10 min walk (Edge PoPs)"),
                ("server", "blue", "Regional Warehouse", "Restocks stores (Shield)"),
                before_lbl="Everyone drives to 1 factory = slow + jammed",
                after_lbl="Local stores + regional warehouse = instant pickup",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "User Browser", "Requests /app.js"),
                    ("globe", "teal", "Nearest PoP", "Checks local SSD/RAM"),
                    ("shield", "purple", "Origin Shield", "Checks central cache"),
                    ("server", "amber", "Origin Server", "Sends file + headers"),
                ],
                [
                    ("clock", "green", "PoP Stores Copy", "Uses s-maxage TTL"),
                    ("monitor", "slate", "Fast 200 OK", "Next user gets 15 ms hit"),
                ],
                step_labels=["Miss", "Miss", "Fetches", "Caches", "Serves"],
                drop_col=3,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("globe", "blue", "Edge TLS Termination", "1-RTT close to user"),
                    ("bot", "purple", "Edge Worker (V8)", "Auth / A-B in <1 ms"),
                    ("server", "teal", "Pre-Warmed TCP", "Skips origin handshake"),
                    ("shield", "green", "Smart Middle-Mile", "Fastest backbone route"),
                ],
                edge_labels=["DSA step 1", "Runs at edge", "Forwards fast"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Origin Header", "s-maxage=60, swr=300"),
                    ("globe", "teal", "PoP Cache", "Fresh for 60s"),
                    ("clock", "amber", "61s–360s Stale", "Serves instant + refreshes"),
                    ("shield", "green", "Zero Lag Spike", "User never waits on miss"),
                ],
                edge_labels=["Sets policy", "Serves fast", "Background revalidate"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "Synthetic Probes", "Tests 20 global cities"),
                    ("globe", "teal", "Edge PoPs", "Checks HIT/MISS header"),
                    ("warning", "amber", "Purge / Stale Test", "Verifies instant clear"),
                    ("shield", "green", "Cache Hit > 95%", "Origin stays under 5%"),
                ],
                edge_labels=["Measures TTFB", "Audits CF-Cache-Status", "Confirms fresh data"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("key", "purple", "Cache Key Design", "URL + Vary + Cookie?"),
                [
                    ("shield", "green", "Versioned Assets", "app.a8f3.js (1-yr TTL)"),
                    ("clock", "amber", "Vary: Accept-Encoding", "Separate gzip vs brotli"),
                    ("shield_x", "crimson", "Never Cache Private", "Cache-Control: private"),
                ],
                edge_labels=["Immutable forever", "Safe compression", "Zero user data leaks"],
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
        (" Even the fastest backend server in Virginia cannot beat the speed of light—a packet still takes ~150–380 milliseconds to travel across an ocean, set up TCP + TLS, and return. Worse, if millions of global users all fetch images, scripts, and API responses directly from your origin, your bandwidth bill explodes and your origin crashes. CDNs and edge caching solve both physics and scale by moving data and lightweight logic right next to the user [1][2].", False),
    ])
    b.add_body([
        ("First, ", True),
        ("What a ", True),
        ("Content Delivery Network (CDN)", True),
        (" and ", True),
        ("Points of Presence (PoPs)", True),
        (" Are:", True),
        (" A CDN is a worldwide fleet of reverse-proxy servers placed inside hundreds of ", False),
        ("Points of Presence (PoPs)", True),
        (" located in major cities across every continent [1]. Instead of connecting across the globe to your origin data center, a user's browser connects to a PoP in their own city—often just 10–20 ms away. That single shift cuts TCP and TLS handshake time dramatically before a single byte of your page is even sent.", False),
    ])
    b.add_body([
        ("Second, ", True),
        ("How Edge Caching Works (Hits, Misses, ", True),
        ("Cache-Control", True),
        (", and Purging):", True),
        (" When a PoP receives a request, it checks its local RAM and NVMe SSD cache. On a ", False),
        ("cache hit", True),
        (", the PoP returns the stored file immediately without ever contacting your origin. On a cache miss, the PoP fetches the file from your origin, reads your ", False),
        ("Cache-Control", True),
        (" HTTP headers (such as ", False),
        ("s-maxage=3600", True),
        (" for shared CDN TTL and ", False),
        ("stale-while-revalidate", True),
        (" to serve slightly old copies instantly while refreshing in the background), and stores it for the next user [1][3].", False),
    ])
    b.add_body([
        ("Third, ", True),
        ("Origin Shield", True),
        (" (Stopping Cache-Miss Storms):", True),
        (" Having 200 independent PoPs creates a hidden danger: when a popular file's TTL expires (or a brand-new file is requested globally), all 200 PoPs suffer a cache miss at the exact same second and hammer your origin simultaneously—a ", False),
        ("thundering herd", True),
        (" [2][4]. An ", False),
        ("Origin Shield", True),
        (" solves this by placing one dedicated central caching layer directly in front of your origin. Now, all 200 PoPs fetch from the Origin Shield, which collapses 200 misses into ", False),
        ("one", True),
        (" single origin request [2].", False),
    ])
    b.add_body([
        ("Fourth, ", True),
        ("Dynamic Site Acceleration (DSA)", True),
        (" (Speeding Up Uncacheable Requests):", True),
        (" Personalized pages, live search, and checkout APIs cannot be cached for everyone. ", False),
        ("Dynamic Site Acceleration (DSA)", True),
        (" still makes those dynamic requests 2x–3x faster using three techniques: terminating TLS at the nearby edge PoP, reusing pre-warmed persistent TCP connections between PoP and origin (skipping slow handshakes), and routing packets over private, uncongested middle-mile internet paths [1][2].", False),
    ])
    b.add_body([
        ("Fifth, ", True),
        ("Edge Workers", True),
        (" (Running Code Milliseconds From the User):", True),
        (" Modern CDNs also let you run small JavaScript/Wasm functions—called ", False),
        ("Edge Workers", True),
        (" (using ultra-fast ", False),
        ("V8 isolates", True),
        (" that boot in <1 ms)—right inside every PoP [2]. Edge Workers handle JWT token checks, A/B test routing, geo-redirects, and header rewrites at the edge before requests ever consume origin CPU.", False),
    ])
    b.add_body([
        ("What this is NOT:", True),
        (" A CDN is not a primary source-of-truth database—you never store mutable bank balances or uncoordinated inventory counters at 200 PoPs. It is a read-optimized edge proxy, accelerator, and lightweight gatekeeper.", False),
    ])
    b.add_diagram(1, "Direct origin vs. CDN: Edge PoPs serve users in 15 ms while Origin Shield collapses cache-miss storms.")
    b.add_diagram(2, "CDN Latency Breakdown: comparing Edge Cache Hit, Origin Shield Hit, DSA Dynamic API, and Direct Origin.")
    b.add_body([("How to read this graph (Beginner to Advanced):", True)])
    b.add_body([
        ("First (Beginner — The Four Latency Bars):", True),
        (" Each bar shows how long a distant user (for example, in Tokyo) waits for a response from a US-East origin. Going straight to the origin (red bar at the bottom) takes ~380 ms because every TCP and TLS handshake has to cross the Pacific Ocean.", False),
    ])
    b.add_body([
        ("Second (Intermediate — How Edge Layers Cut Time):", True),
        (" Even for uncacheable dynamic APIs, ", False),
        ("Dynamic Site Acceleration (DSA)", True),
        (" (blue bar) drops latency to ~160 ms by ending TLS locally and reusing warm connections. If the local PoP misses but the ", False),
        ("Origin Shield", True),
        (" has it (teal bar), response drops to ~45 ms. On a local ", False),
        ("Edge PoP Cache Hit", True),
        (" (green bar), response drops to ~15 ms—25x faster than hitting the origin [1][2].", False),
    ])
    b.add_body([
        ("Third (Advanced — Bandwidth & Tail-Latency Shielding):", True),
        (" Beyond raw speed, offloading 90–98% of static and semi-static traffic to PoPs + Origin Shield slashes origin egress bills and prevents TCP packet loss over long ocean links from inflating your p99 tail latency.", False),
    ])
    b.add_callout("Key idea:", "Place Edge PoPs close to users for 15 ms cache hits, add an Origin Shield to collapse miss storms, use DSA for uncacheable APIs, and run Edge Workers for sub-millisecond routing and auth.")

    # 2. Real-world example (Diagram -> IMG_03)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("TTL (Time to Live)", True),
        (" = how many seconds a CDN keeps a cached file before checking the origin again. ", False),
        ("Cache Purge", True),
        (" = telling all PoPs to delete an old file right away. ", False),
        ("TTFB", True),
        (" = Time to First Byte, how fast the first piece of a response reaches the user.", False),
    ])
    b.add_body([
        ("Think of watching a trending show on Netflix or YouTube. Let us trace one user action step by step:", False),
    ])
    b.add_bullets([
        [("Step 1:", True), (" You open the app on your phone and tap play on a new episode.", False)],
        [("Step 2:", True), (" Your phone connects to the nearest city ", False), ("Edge PoP", True), (", which serves the show's poster thumbnail and first video segments in ~15 ms (", False), ("cache hit", True), (").", False)],
        [("Step 3:", True), (" If a rare 4K video segment is not in your city's PoP yet, the PoP asks the regional ", False), ("Origin Shield", True), ("—which already cached it from another city's request a minute ago!", False)],
        [("Step 4:", True), (" Only if the Origin Shield also misses does a single request go back to origin cloud storage (S3), saving 99% of origin load.", False)],
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" Without Edge PoPs and Origin Shield, 10 million viewers clicking play at 8:00 PM would stream terabits per second directly from one central data center, saturating ocean fiber and buffering for everyone. ", False),
        ("What changes with it:", True),
        (" Real platforms like Netflix (Open Connect), YouTube, and Cloudflare serve >95% of video bytes and web assets from local edge caches, while using ", False),
        ("Edge Workers", True),
        (" and ", False),
        ("DSA", True),
        (" to keep personalized home feeds snappy [1][2].", False),
    ])
    b.add_body([("What to notice:", True)])
    b.add_bullets([
        [("First,", True), (" video chunks and hashed JS/CSS files are immutable, so they can be cached for months with zero stale-data risk.", False)],
        [("Second,", True), (" Origin Shield turns 200 regional misses into 1 origin fetch.", False)],
        [("Third,", True), (" personalized 'Continue Watching' API calls still travel faster thanks to DSA's pre-warmed connections.", False)],
    ])
    b.add_diagram(3, "Streaming video & thumbnails: local PoP serves hits in 15 ms; Origin Shield absorbs regional misses.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("CDNs sit at the outermost edge of ", False),
        ("High-Level Design (HLD)", True),
        (", right after DNS resolves the user to the nearest PoP.", False),
    ])
    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does CDN / Edge Caching Live Here?"],
            ["Requirements & SLA", "Set global TTFB (<50 ms) and origin bandwidth cost budgets.", "Drives edge placement"],
            ["High-Level Design (HLD)", "Place CDN PoPs, Origin Shield, DSA, and Edge Workers in front of origin.", "YES — Core Edge HLD"],
            ["Application Architecture", "Set Cache-Control headers, hashed asset URLs, and purge webhooks.", "Controls freshness & keys"],
            ["Low-Level Design (LLD)", "Write Edge Worker JS/Wasm handlers and Surrogate-Key headers.", "Implements edge logic"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Keep these four simple concepts clear before designing an edge caching layer:", False),
    ])
    b.add_bullets([
        [("Origin Server:", True), (" Your main backend servers or cloud storage bucket (e.g., S3) that hold the master copy of your files.", False)],
        [("Cache Hit vs. Cache Miss:", True), (" A hit means the PoP already has the file; a miss means it must fetch from Shield or Origin first.", False)],
        [("Pull CDN vs. Push CDN:", True), (" Pull CDNs fetch files automatically on first user miss (most common); Push CDNs require you to pre-upload huge files.", False)],
        [("Cache Key:", True), (" The unique lookup string (usually host + path + query) the CDN uses to decide if two requests match the same cached file.", False)],
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("CDNs began in the late 1990s to stop 'flash crowds' from crashing news websites, then evolved into programmable global edge clouds [1][2].", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Who / Where"],
            ["1998", "Founded Akamai after Tim Berners-Lee challenged MIT to solve web congestion.", "Tom Leighton & Danny Lewin (Akamai)"],
            ["2010–2014", "Cloudflare & Fastly brought instant purging, Anycast routing, and SaaS CDNs.", "Cloudflare, Fastly, AWS CloudFront [2]"],
            ["2017", "Launched V8-isolate Edge Workers (serverless code inside every PoP).", "Cloudflare Workers [2]"],
            ["2020s–Present", "Edge compute, Origin Shield, and DSA became standard for all global apps.", "Modern Edge Platforms [1][4]"],
        ],
        [105.0, 353.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Exact launch months vary slightly by vendor, while RFC 9111 (HTTP Caching) [3] and [1][2] are the primary technical references.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("Each term describes exactly where in the network the work happens:", False),
    ])
    b.add_table(
        [
            ["Term", "Why It Is Called That", "Quick Picture"],
            ["CDN", "Content Delivery Network — delivers content across a network of caches.", "Copies static/media files worldwide."],
            ["PoP", "Point of Presence — a physical rack of edge servers in a city.", "Tokyo PoP, London PoP, Mumbai PoP."],
            ["Origin Shield", "Shields your origin from 200 PoPs missing at the same time.", "1 central cache layer before origin."],
            ["DSA", "Dynamic Site Acceleration — speeds up uncacheable dynamic pages.", "Smart routing + warm TCP pools."],
        ],
        [145.0, 303.0, 250.0],
    )
    b.add_callout("Caution:", "Do not confuse 'Cache-Control: no-cache' with 'do not store'. In HTTP [3], 'no-cache' means 'you may store it, but must check with origin before serving'; 'no-store' means 'never save it anywhere'.")

    # 7. The problem it solves (Diagram -> IMG_04)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("Without a CDN and Origin Shield, every user image, script, and API request travels across continents to one origin data center. When a popular asset's cache expires—or when a viral post goes live—all 200 global PoPs can miss at once and send a massive wave of duplicate requests straight into your origin CPU and database, causing a ", False),
        ("thundering herd", True),
        (" outage [2][4]. Edge caching + Origin Shield absorbs that storm cleanly.", False),
    ])
    b.add_diagram(4, "The thundering herd problem: 200 PoPs missing at once can crush an unshielded origin.")

    # 8. Real-life analogy (Diagram -> IMG_05)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Think of buying milk. Without a CDN, every single person in the country drives 4 hours to the one main dairy factory—jamming the highway and freezing the loading dock. With a CDN, neighborhood corner stores (", False),
        ("Edge PoPs", True),
        (") stock milk 10 minutes from your house. And instead of 200 corner stores all driving to the dairy factory at 6:00 AM, a regional warehouse (", False),
        ("Origin Shield", True),
        (") makes one bulk trip and restocks all local stores.", False),
    ])
    b.add_diagram(5, "Corner store analogy: local PoPs give 10-minute pickup, while a regional warehouse shields the factory.")
    b.add_callout("Where the analogy breaks:", "Physical milk spoils and takes trucks to move, whereas digital files copy in milliseconds and can be deleted globally in <1 second with an instant cache purge.")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("Match each type of traffic to the right CDN feature [1][2]:", False),
    ])
    b.add_table(
        [
            ["Traffic Type", "CDN Feature to Use", "Real Tools"],
            ["Images, Video, JS/CSS Bundles", "Edge PoP Caching + Long TTL + Hash URLs", "Cloudflare, CloudFront, Fastly"],
            ["Heavy Global Misses / Viral Media", "Origin Shield + Request Collapsing", "CloudFront Origin Shield, Cloudflare Tiered Cache"],
            ["Uncacheable APIs & Checkout", "Dynamic Site Acceleration (DSA)", "Cloudflare Argo, Akamai Ion"],
            ["JWT Auth, A/B Tests, Redirects", "Edge Workers (Serverless Compute)", "Cloudflare Workers, Lambda@Edge, Fastly Compute"],
        ],
        [185.0, 263.0, 250.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("Five core pieces make up a modern CDN edge architecture [1][2][3]:", False),
    ])
    b.add_table(
        [
            ["Part", "Role", "Why It Matters"],
            ["Anycast DNS / Edge Router", "Routes user to the nearest healthy PoP.", "Cuts initial network distance."],
            ["Edge PoP Cache (RAM/NVMe)", "Stores hot objects in 200+ cities.", "Delivers ~15 ms cache hits."],
            ["Origin Shield", "Centralized tier-2 cache in front of origin.", "Collapses 200 misses into 1 fetch [2]."],
            ["Edge Worker Runtime", "Runs lightweight JS/Wasm in <1 ms.", "Handles auth/routing at edge."],
            ["Purge / Invalidation Bus", "Broadcasts delete commands globally in <1 s.", "Fixes stale data when urgent."],
        ],
        [180.0, 268.0, 250.0],
    )

    # 11. How the parts cooperate (Diagram -> IMG_06)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("Follow the exact path of a file request through a tiered CDN:", False),
    ])
    b.add_bullets([
        [("First,", True), (" the user's browser sends ", False), ("GET /app.js", True), (" to the nearest city PoP.", False)],
        [("Second,", True), (" if the PoP misses, it forwards the request to the ", False), ("Origin Shield", True), (" instead of going straight to origin.", False)],
        [("Third,", True), (" if the Shield also misses, it fetches once from the Origin Server, reading ", False), ("Cache-Control: s-maxage", True), (".", False)],
        [("Fourth,", True), (" both the Shield and the PoP save a copy and return ", False), ("200 OK", True), ("—so the next million users get 15 ms hits!", False)],
    ])
    b.add_diagram(6, "Tiered CDN flow: PoP miss checks Origin Shield before touching origin, then both layers cache the response.")

    # 12. What happens inside the tools (Diagram -> IMG_07)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Inside a modern edge PoP running ", False),
        ("Dynamic Site Acceleration (DSA)", True),
        (" and ", False),
        ("Edge Workers", True),
        (" [1][2]: ", False),
        ("First,", True),
        (" TLS terminates right at the PoP in 1 round-trip instead of crossing the ocean. ", False),
        ("Second,", True),
        (" an Edge Worker runs inside a sandboxed ", False),
        ("V8 isolate", True),
        (" (zero container cold start) to check auth or rewrite headers in <1 ms. ", False),
        ("Third,", True),
        (" the PoP forwards uncacheable requests over a ", False),
        ("pre-warmed persistent TCP pool", True),
        (" along the fastest middle-mile backbone route straight to your origin.", False),
    ])
    b.add_diagram(7, "Inside a modern PoP: local TLS termination, <1 ms V8 isolate Edge Worker, warm TCP pool, and smart middle-mile routing.")

    # 13. See it in code (Diagram -> IMG_08)
    b.add_h2("13. See it in code")
    b.add_body([
        ("You control edge caching right from your origin's HTTP headers [3]—plus an optional Edge Worker snippet:", False),
    ])
    b.add_code([
        "# 1. Origin HTTP Response Headers (RFC 9111)",
        "Cache-Control: public, max-age=60, s-maxage=3600, stale-while-revalidate=300",
        "Surrogate-Key: product-42 category-shoes",
        "",
        "# 2. Private User Endpoint (NEVER cache on shared CDN!)",
        "Cache-Control: private, no-store",
    ])
    b.add_bullets([
        [("Line 2:", True), (" ", False), ("max-age=60", True), (" caches in the user's browser for 1 minute, while ", False), ("s-maxage=3600", True), (" tells the CDN PoPs to cache for 1 hour. ", False), ("stale-while-revalidate=300", True), (" lets the CDN serve a slightly expired copy instantly while refreshing silently in the background [3].", False)],
        [("Line 3:", True), (" ", False), ("Surrogate-Key", True), (" tags cached pages so you can purge every page mentioning `product-42` in one API call.", False)],
        [("Line 6:", True), (" ", False), ("private, no-store", True), (" guarantees bank balances or user profiles are NEVER stored in shared PoPs.", False)],
    ])
    b.add_diagram(8, "Header lifecycle: s-maxage keeps PoPs fresh, while stale-while-revalidate eliminates user-facing miss spikes.")

    # 14. Error handling and testing (Diagram -> IMG_09)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Never launch a CDN rule without testing two dangerous edge cases [2][3]: ", False),
        ("First,", True),
        (" inspect ", False),
        ("CF-Cache-Status", True),
        (" / ", False),
        ("X-Cache", True),
        (" headers from multiple regions to confirm static routes return `HIT` and private `/api/me` routes return `BYPASS` or `DYNAMIC` (zero accidental PII caching!). ", False),
        ("Second,", True),
        (" test ", False),
        ("stale-if-error", True),
        (" so if your origin goes down for 5 minutes, the CDN safely keeps serving the last known good page instead of showing a 502 error.", False),
    ])
    b.add_diagram(9, "CDN verification pipeline: test global HIT ratios, purge speed, and zero private-data leaks.")

    # 15. Going deeper (Diagram -> IMG_10)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Senior engineers pay close attention to ", False),
        ("Cache Key Design", True),
        (" [1][3]. If your cache key includes noisy query parameters like `?utm_source=fb` or `?fbclid=...`, every single ad click misses the cache and hits origin! Strip marketing query params at the edge, include ", False),
        ("Vary: Accept-Encoding", True),
        (" so gzip and Brotli copies do not collide, and use content-hashed filenames (`app.a8f3c.js`) for 1-year immutable caching.", False),
    ])
    b.add_diagram(10, "Smart Cache Keys: versioned immutable assets, normalized encoding, and strict private-route exclusion.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Avoid these four costly CDN mistakes in real deployments:", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Hurts", "How to Fix It"],
            ["Caching responses that contain Set-Cookie or PII", "Leaks User A's private page to User B!", "Always send Cache-Control: private, no-store on user-specific routes."],
            ["Including ?utm_source= in Cache Key", "Drops cache hit rate from 98% to 5%.", "Strip tracking query params at the Edge Worker / CDN rule."],
            ["Short TTL without Origin Shield", "Every expiry triggers 200 simultaneous origin hits.", "Enable Origin Shield + stale-while-revalidate [2][3]."],
            ["Using 1-year TTL on unversioned /app.js", "Users stay stuck on broken old JavaScript.", "Use content hashes (/app.a8f3c.js) + short TTL on index.html."],
        ],
        [195.0, 253.0, 250.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("How CDNs compare to other caching and routing layers:", False),
    ])
    b.add_table(
        [
            ["Layer", "Where It Lives", "Key Difference From CDN"],
            ["Browser Cache", "Inside user's Chrome/Safari.", "Only serves 1 user; hard to purge remotely."],
            ["CDN Edge PoP", "200+ global cities.", "Serves millions of users; instant global purge."],
            ["Redis / Memcached", "Inside your origin data center.", "Caches DB objects/JSON, not global HTTP/media bytes."],
            ["Reverse Proxy (Nginx)", "In front of your app servers.", "Single-region; lacks global Anycast PoPs & middle-mile DSA."],
        ],
        [165.0, 213.0, 320.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Compare CDN strategies so you pick the right mix of cost, speed, and freshness:", False),
    ])
    b.add_table(
        [
            ["Strategy", "Big Benefits", "Trade-Off / Cost", "Best For"],
            ["Standard Edge Caching", "Huge origin offload (90%+), 15 ms hits.", "Stale data risk if TTL/purge misconfigured.", "Images, video, JS/CSS, public pages."],
            ["Origin Shield", "Prevents miss storms on origin.", "Adds ~10–30 ms on rare cold misses.", "Large multi-PoP sites & video streaming [2]."],
            ["DSA (Dynamic)", "2x–3x faster uncacheable APIs.", "Paid add-on; does not reduce origin CPU.", "Global SaaS APIs, checkout, live search [1]."],
            ["Edge Workers", "Sub-ms auth/routing at edge.", "Strict CPU/memory limits (no heavy DB joins).", "JWT verify, A/B testing, bot checks [2]."],
        ],
        [155.0, 185.0, 178.0, 180.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("CDN internals and Origin Shield are classic senior HLD follow-up questions:", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["How does a CDN speed up *uncacheable* dynamic API calls?", "Through Dynamic Site Acceleration (DSA): terminating TLS at a nearby PoP, keeping pre-warmed TCP pools to origin, and routing over fast middle-mile paths [1][2]."],
            ["What problem does Origin Shield solve?", "Without it, 200 global PoPs missing on the same expired key send 200 simultaneous requests to origin. Origin Shield collapses them into 1 origin fetch [2][4]."],
            ["How do you update a CSS/JS file immediately if it has a 1-year CDN TTL?", "Give the bundle a content-hash filename (app.a8f3c.js) and keep index.html on a short TTL or purge index.html on deploy."],
            ["What is the difference between max-age and s-maxage?", "max-age controls browser + CDN caching, while s-maxage overrides it specifically for shared caches like CDNs [3]."],
        ],
        [248.0, 450.0],
    )

    # 20. Check yourself (Table)
    b.add_h2("20. Check yourself")
    b.add_body([
        ("Check your understanding before moving to the next topic:", False),
    ])
    b.add_table(
        [
            ["Self-Test Question", "Answer"],
            ["1. What does stale-while-revalidate do?", "Lets the CDN serve a slightly expired copy in 15 ms while quietly fetching a fresh copy from origin in the background [3]."],
            ["2. Why should user profile JSON return Cache-Control: private, no-store?", "So a shared CDN PoP never caches User A's private data and accidentally serves it to User B."],
            ["3. Why do Edge Workers use V8 isolates instead of full Docker containers?", "V8 isolates boot in under 1 millisecond with tiny memory overhead, letting every PoP run code without cold-start lag [2]."],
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
            ["[1]", "Alex Xu, System Design Interview — An Insider's Guide (Vol. 1, Chapter 1 & CDN Design)", "CDN PoPs, pull vs. push caching, TTLs, and invalidation."],
            ["[2]", "Cloudflare Learning Center & Workers Docs, 'Tiered Cache, Argo Smart Routing & V8 Isolates'", "Origin Shield (Tiered Cache), DSA middle-mile routing, and Edge Workers."],
            ["[3]", "IETF RFC 9111, 'HTTP Caching' (2022)", "Official specification for Cache-Control, s-maxage, private, no-store, and stale-while-revalidate."],
            ["[4]", "AWS CloudFront Developer Guide, 'Using CloudFront Origin Shield'", "Collapsing multi-region cache misses and protecting origin servers from thundering herds."],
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
        catalog_row_idx=2,
        build_note_fn=build_note,
        diagram_specs=diagram_specs_for_engine,
        svg_wrap_fn=lambda t, b: "",
        expected_tables=11,
    )

    apply_post_styles_and_highlights(HEADING_TITLE)
    print(f"COMPLETE: {HEADING_TITLE} in {TAB_ID}!", flush=True)


if __name__ == "__main__":
    main()
