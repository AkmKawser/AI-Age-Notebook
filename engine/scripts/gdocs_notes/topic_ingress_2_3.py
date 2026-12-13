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

HEADING_TITLE = "2.3 Layer 4 vs. Layer 7 Load Balancing & DSR"
TOPIC_CODE = "2.3"
SLUG = "ing_2_3"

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
    "Layer 4 (L4) load balancing",
    "Layer 7 (L7) load balancing",
    "Direct Server Return (DSR)",
    "TCP termination",
    "connection table",
    "IPVS",
    "Maglev",
    "Envoy",
    "asymmetric",
    "VIP (Virtual IP)",
]


def build_l4_l7_dsr_chart_svg():
    """Rule 66 Quantitative Comparison: Packet Throughput & Return Path (L7 Proxy vs. L4 NAT vs. L4 DSR)."""
    w, h = 1024, 560
    bars = [
        ("L4 DSR (Direct Server Return)", "Forwards IP/MAC; reply skips LB", 630, "#15803D", "10x+ (Wire-Speed Egress)"),
        ("L4 NAT (IPVS / NLB)", "Rewrites IP; reply returns via LB", 420, "#1D4ED8", "5x (Kernel Fast Path)"),
        ("L7 Reverse Proxy (Envoy / Nginx)", "Terminates TLS + parses HTTP", 180, "#B45309", "1x (Smart Routing Cost)"),
    ]
    parts = [
        f'<text x="{w/2}" y="44" text-anchor="middle" font-family=\'{FONT}\' font-size="24" font-weight="700" fill="#1E293B">'
        "Load Balancer Throughput: L7 Proxy vs. L4 NAT vs. L4 DSR</text>",
        f'<text x="{w/2}" y="72" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "Relative packets/bytes per second handled per CPU core before saturating the load balancer</text>",
    ]
    x0, y_start, row_h = 305, 138, 118
    for i, (label, sub, bw, col, mult) in enumerate(bars):
        cy = y_start + i * row_h
        parts.append(f'<text x="{x0 - 16}" y="{cy + 22}" text-anchor="end" font-family=\'{FONT}\' font-size="17" font-weight="700" fill="#1E293B">{label}</text>')
        parts.append(f'<text x="{x0 - 16}" y="{cy + 44}" text-anchor="end" font-family=\'{FONT}\' font-size="14" fill="#475569">{sub}</text>')
        parts.append(f'<rect x="{x0}" y="{cy + 4}" width="{bw}" height="44" rx="8" fill="{col}"/>')
        parts.append(f'<text x="{x0 + bw + 14}" y="{cy + 32}" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="{col}">{mult}</text>')
    return wrap_svg("\n".join(parts), w, h), w, h


def get_diagram_specs():
    """9 baseline Claude Icon-Tile PNGs + 1 Rule 66 L4/L7/DSR Throughput Chart."""
    return [
        (
            "d01_concept.png",
            arch_before_after(
                ("globe", "blue", "L4 Load Balancer", "Reads IP + Port only"),
                ("server", "green", "DSR Fast Return", "Reply skips LB straight out"),
                ("shield", "purple", "L7 Reverse Proxy", "Reads URL, Headers, Cookies"),
                ("server", "teal", "Smart Backend Pool", "/api -> Pod A, /img -> Pod B"),
                before_lbl="Layer 4 + DSR: maximum speed, zero HTTP parsing",
                after_lbl="Layer 7: terminates TLS & routes by HTTP content",
            ),
        ),
        (
            "d01b_l4_l7_dsr_chart.png",
            build_l4_l7_dsr_chart_svg(),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("phone", "blue", "Viewer Phone", "Streams 4K video"),
                    ("globe", "teal", "L4 DSR Switch", "Forwards tiny GET packet"),
                    ("server", "green", "Video Edge Node", "Holds VIP on loopback"),
                    ("phone", "green", "Direct Video Reply", "50 MB/s skips LB completely"),
                ],
                edge_labels=["Tiny request", "MAC rewrite", "Streams straight back"],
                return_loop=("LB never touches video bytes", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("warning", "crimson", "L7 Bottleneck", "100 Gbps video return"),
                [
                    ("clock", "crimson", "TLS + HTTP Parse", "Burns LB CPU on every byte"),
                    ("tangle", "crimson", "Return Traffic Choke", "All replies squeeze via LB"),
                    ("server", "amber", "Missed Routing Need", "L4 alone cannot read /api/v2"),
                ],
                edge_labels=["High CPU", "Saturates NIC", "Needs L4 + L7 tiers"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("mail", "blue", "L4 Mail Sorter", "Reads address on envelope"),
                ("door", "green", "DSR Side Exit", "Trucks leave via back gate"),
                ("book", "purple", "L7 Receptionist", "Opens letter, reads topic"),
                ("grid", "teal", "Specialist Desks", "Billing vs. Tech Support"),
                before_lbl="L4 + DSR: never opens envelope, replies exit directly",
                after_lbl="L7: opens envelope to route by exact request content",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "User Client", "Connects to 1.2.3.4:443"),
                    ("globe", "teal", "L4 Maglev / IPVS", "Hashes 5-tuple to L7"),
                    ("shield", "purple", "L7 Envoy Proxy", "Terminates TLS, reads /api"),
                    ("server", "green", "Backend Service", "Runs business logic"),
                ],
                [
                    ("monitor", "slate", "200 OK Response", "Goes back via Envoy"),
                    ("key", "blue", "X-Forwarded-For", "Preserves real client IP"),
                ],
                step_labels=["L4 hash", "L7 TLS", "Routes /api", "Returns", "Replies"],
                drop_col=3,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("globe", "blue", "Client -> VIP", "Dst IP = 203.0.113.10"),
                    ("server", "teal", "L4 DSR Rewrites MAC", "Keeps Src & Dst VIP intact"),
                    ("server", "green", "Backend lo:0 VIP", "Accepts packet & answers"),
                    ("browser", "green", "Direct Return", "Src=VIP -> Client (skips LB)"),
                ],
                edge_labels=["Hits LB", "L2 MAC / IPIP", "Replies directly"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Nginx L7 Config", "upstream api_pool"),
                    ("shield", "purple", "location /api/v1", "Routes to v1_servers"),
                    ("key", "teal", "location /auth", "Routes to auth_servers"),
                    ("server", "green", "Health + Headers", "Adds X-Real-IP"),
                ],
                edge_labels=["Parses path", "Matches prefix", "Forwards cleanly"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "wrk / k6 Load", "Simulates 500K TCP conns"),
                    ("globe", "teal", "L4 DSR + L7 Envoy", "Measures PPS & p99"),
                    ("warning", "amber", "ARP / Loopback Check", "Verifies no IP clash"),
                    ("shield", "green", "Graceful Drain", "Zero dropped requests"),
                ],
                edge_labels=["Saturates NIC", "Checks arptables", "Drains 1 node"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("globe", "blue", "Cloud Edge Tier", "Anycast -> L4 -> L7"),
                [
                    ("server", "green", "L4 Tier (Maglev)", "Scales to 100M+ PPS"),
                    ("shield", "purple", "L7 Tier (Envoy)", "TLS, WAF, gRPC, Canary"),
                    ("clock", "teal", "DSR for Media", "Zero LB egress bottleneck"),
                ],
                edge_labels=["Consistent 5-tuple", "Smart HTTP rules", "Wire-speed downloads"],
                problem=False,
            ),
        ),
    ]


def build_note():
    b = ne.BatchNoteBuilder()
    b.add_h1(HEADING_TITLE)

    # 1. The concept in detail (Rule 65 + Rule 66 + walkthrough)
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Why this matters so much:", True),
        (" Every large system needs a front door that spreads millions of user connections across healthy backend servers. How that front door inspects traffic decides your maximum throughput, latency, and routing smarts. Choosing between Layer 4, Layer 7, and Direct Server Return (DSR) is the core architectural decision of traffic ingress [1][2].", False),
    ])
    b.add_body([
        ("First, ", True),
        ("Layer 4 (L4) load balancing", True),
        (" (Transport-Layer Packet Forwarding):", True),
        (" An L4 load balancer works at OSI Layer 4 (TCP/UDP). It only reads the IP addresses and port numbers on each packet—it never decrypts TLS and never looks inside the HTTP message [1]. Using a kernel-level ", False),
        ("connection table", True),
        (" (or consistent hashing in tools like ", False),
        ("IPVS", True),
        (" and Google ", False),
        ("Maglev", True),
        ("), it maps the same TCP connection's packets to the same backend server at near wire speed [2].", False),
    ])
    b.add_body([
        ("Second, ", True),
        ("Layer 7 (L7) load balancing", True),
        (" (Application-Layer Smart Proxying):", True),
        (" An L7 load balancer (like ", False),
        ("Envoy", True),
        (", Nginx, or HAProxy) works at OSI Layer 7 (HTTP/gRPC). It performs full ", False),
        ("TCP termination", True),
        (" and TLS decryption, reads the URL path (`/api/orders` vs. `/images/logo.png`), HTTP headers, cookies, and JWT tokens, and opens a separate backend connection to forward the request [1]. That lets L7 do smart path routing, canary splits, header injection, and rate limiting—at the cost of extra CPU and memory.", False),
    ])
    b.add_body([
        ("Third, ", True),
        ("Direct Server Return (DSR)", True),
        (" (Solving the Asymmetric Bandwidth Bottleneck):", True),
        (" In normal L4 NAT or L7 proxying, every response byte from the backend must travel *back through the load balancer* to reach the user. Because responses (videos, images, JSON) are often 10x–100x larger than tiny `GET` requests, the load balancer's outbound network card becomes a bottleneck [2][3]. With ", False),
        ("Direct Server Return (DSR)", True),
        (", the L4 load balancer forwards the incoming packet without changing the destination ", False),
        ("VIP (Virtual IP)", True),
        (" (rewriting only the Layer-2 MAC address or wrapping in IPIP). The backend server accepts the packet on a hidden loopback interface and sends the huge response ", False),
        ("straight back to the user", True),
        ("—an ", False),
        ("asymmetric", True),
        (" triangle path that bypasses the load balancer completely [2][3].", False),
    ])
    b.add_body([
        ("Fourth, ", True),
        ("Combining L4 and L7 in Production:", True),
        (" Modern cloud architectures rarely pick just one: they place a fast ", False),
        ("Layer 4 (L4) load balancing", True),
        (" fleet (Maglev/NLB) at the outermost edge to absorb massive packet rates and scale horizontally, which then feeds a fleet of ", False),
        ("Layer 7 (L7) load balancing", True),
        (" proxies (Envoy/ALB) that handle TLS and smart HTTP routing [2][4].", False),
    ])
    b.add_body([
        ("What this is NOT:", True),
        (" L4 load balancing is not able to route `/v1` vs. `/v2` URLs or terminate TLS, and DSR does not work with L7 HTTP inspection because L7 must hold open the TCP connection to read and write HTTP replies.", False),
    ])
    b.add_diagram(1, "Layer 4 + DSR (wire-speed packet forwarding, replies skip LB) vs. Layer 7 (TLS termination and smart HTTP routing).")
    b.add_diagram(2, "Load Balancer Throughput: comparing L7 Reverse Proxy, L4 NAT, and L4 Direct Server Return (DSR).")
    b.add_body([("How to read this graph (Beginner to Advanced):", True)])
    b.add_body([
        ("First (Beginner — The Three Bars):", True),
        (" Each bar compares how many packets and bytes per second one load-balancer CPU core can push before maxing out. L7 (amber) is the 1x baseline because it has to decrypt TLS and parse HTTP text.", False),
    ])
    b.add_body([
        ("Second (Intermediate — Why L4 and DSR Jump Ahead):", True),
        (" Dropping HTTP parsing and running in the Linux kernel (", False),
        ("L4 NAT", True),
        (", blue bar) immediately gives ~5x higher throughput because it only rewrites packet headers. Turning on ", False),
        ("Direct Server Return (DSR)", True),
        (" (green bar) jumps to 10x+ because the load balancer never touches the massive outbound response bytes at all [2][3].", False),
    ])
    b.add_body([
        ("Third (Advanced — Asymmetric Scaling):", True),
        (" In video streaming or file downloads where requests are 500 bytes and replies are 50 MB, DSR lets a tiny 2-node L4 tier feed 200 backend edge servers without ever saturating the load balancer's egress NIC [3].", False),
    ])
    b.add_callout("Key idea:", "Use L4 (and DSR for heavy media) when you need maximum packet speed; use L7 when you need TLS termination, URL/header routing, retries, and observability; stack L4 -> L7 at massive scale.")

    # 2. Real-world example (Diagram -> IMG_03)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("5-Tuple", True),
        (" = (Source IP, Source Port, Dest IP, Dest Port, Protocol) that uniquely identifies one TCP connection. ", False),
        ("VIP (Virtual IP)", True),
        (" = the single public IP address shared by the load balancer and DSR backends. ", False),
        ("TLS Termination", True),
        (" = decrypting HTTPS at the proxy so backend services receive plain HTTP.", False),
    ])
    b.add_body([
        ("Think of a global video streaming platform like Netflix or YouTube. Let us trace one viewer hitting play:", False),
    ])
    b.add_bullets([
        [("Step 1:", True), (" Your phone sends a tiny 400-byte request for a 4K video chunk to the platform's public ", False), ("VIP (Virtual IP)", True), (".", False)],
        [("Step 2:", True), (" An ", False), ("L4 DSR", True), (" switch hashes the 5-tuple, rewrites the Layer-2 MAC address, and forwards that tiny packet to Video Edge Server #19.", False)],
        [("Step 3:", True), (" Video Edge Server #19 has the same VIP configured on its hidden loopback interface (`lo:0`), so it accepts the packet cleanly.", False)],
        [("Step 4:", True), (" Server #19 streams 20 MB of video chunks directly back to your phone over the router—never passing back through the L4 load balancer!", False)],
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" If 20 million viewers' 4K video streams all had to return through a central L7 proxy, the load balancer's outbound network cards would melt long before the video servers ran out of disk! ", False),
        ("What changes with it:", True),
        (" Meanwhile, for small API calls like `/api/watchlist` or `/login`, the same platform uses an ", False),
        ("Envoy", True),
        (" L7 proxy to terminate TLS, check auth headers, and route by URL path [2][3].", False),
    ])
    b.add_body([("What to notice:", True)])
    b.add_bullets([
        [("First,", True), (" DSR shines whenever outbound replies are huge compared to tiny inbound requests.", False)],
        [("Second,", True), (" L7 shines whenever you need to inspect URLs, headers, cookies, or gRPC frames.", False)],
        [("Third,", True), (" real architectures use both L4 and L7 together.", False)],
    ])
    b.add_diagram(3, "4K video streaming with L4 DSR: tiny request enters via LB, massive video stream returns straight to the viewer.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("L4, L7, and DSR sit right at the data-center front door in ", False),
        ("High-Level Design (HLD)", True),
        (".", False),
    ])
    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does L4 / L7 / DSR Live Here?"],
            ["Requirements & SLA", "Determine PPS, Gbps egress, and HTTP routing/auth needs.", "Decides L4 vs. L7 vs. DSR"],
            ["High-Level Design (HLD)", "Place L4 Maglev/NLB and L7 Envoy/ALB tiers in front of services.", "YES — Core Ingress HLD"],
            ["Application Architecture", "Trust X-Forwarded-For headers and support graceful connection draining.", "Works behind L7 proxies"],
            ["Low-Level Design (LLD)", "Configure keep-alive pools, eBPF/IPVS rules, and loopback ARP flags.", "Tunes kernel & proxy settings"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Keep these four networking basics in mind:", False),
    ])
    b.add_bullets([
        [("OSI Layer 4 vs. Layer 7:", True), (" Layer 4 is Transport (TCP/UDP ports & packets); Layer 7 is Application (HTTP URLs, headers, JSON) [1].", False)],
        [("NAT (Network Address Translation):", True), (" Rewriting the IP address on a packet so it reaches a private backend server.", False)],
        [("MAC Address (Layer 2):", True), (" The physical hardware address used inside one local data-center rack/subnet.", False)],
        [("Symmetric vs. Asymmetric Routing:", True), (" Symmetric means request and reply cross the same proxy; asymmetric (DSR) means the reply takes a direct shortcut home [3].", False)],
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("Load balancing evolved from hardware appliances to Linux kernel IPVS, and then cloud-scale software L4/L7 stacks [2][3].", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Who / Where"],
            ["1998", "Linux Virtual Server (LVS / IPVS) brought L4 NAT and DSR to Linux kernels.", "Wensong Zhang (LVS)"],
            ["2004–2008", "Nginx & HAProxy popularized high-concurrency software L7 reverse proxies.", "Igor Sysoev / Willy Tarreau"],
            ["2016", "Google published Maglev (consistent-hashing software L4 load balancer).", "Google [3]"],
            ["2016–Present", "Envoy became the cloud-native L7 proxy standard for APIs and service meshes.", "Lyft / CNCF [2]"],
        ],
        [105.0, 353.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Exact commit months vary slightly across open-source releases, while [2] and [3] are the primary architectural papers.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("Each name tells you which OSI layer it reads—or which path the reply packet takes:", False),
    ])
    b.add_table(
        [
            ["Term", "Why It Is Called That", "Quick Picture"],
            ["Layer 4 (L4)", "Operates at OSI Layer 4 (TCP/UDP).", "Reads IP + Port only."],
            ["Layer 7 (L7)", "Operates at OSI Layer 7 (HTTP/gRPC).", "Reads URL, Headers, Cookies."],
            ["DSR (Direct Server Return)", "The backend *server returns* the reply *directly* to the client.", "Triangle path skipping LB [3]."],
            ["VIP (Virtual IP)", "A shared IP not tied to one physical NIC.", "Floats across LB & DSR nodes."],
        ],
        [165.0, 293.0, 240.0],
    )
    b.add_callout("Caution:", "Do not assume L4 is 'always faster in every way'—because L4 keeps one long TCP connection glued to one backend, it cannot multiplex individual HTTP/2 requests across different pods the way L7 Envoy does [2].")

    # 7. The problem it solves (Diagram -> IMG_04)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("Using only L7 proxies for huge media downloads burns massive CPU on TLS encryption and chokes the proxy's outbound network card; conversely, using only L4 makes it impossible to route `/api` vs. `/static` or terminate TLS centrally [1][2]. Understanding L4, L7, and DSR lets you put wire-speed packet forwarding where raw bandwidth rules, and smart HTTP proxying where application logic rules.", False),
    ])
    b.add_diagram(4, "The ingress dilemma: L7 chokes on 100 Gbps media replies, while L4 alone cannot inspect HTTP paths.")

    # 8. Real-life analogy (Diagram -> IMG_05)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Imagine a huge office building. An ", False),
        ("L4 load balancer", True),
        (" is a fast mailroom clerk who only glances at the room number on the outside of each sealed envelope and tosses it down the chute—super fast! With ", False),
        ("DSR", True),
        (", when the room sends back a 50-pound box, it ships straight out the building's back loading dock without squeezing back through the tiny mailroom desk. An ", False),
        ("L7 proxy", True),
        (" is an expert receptionist who opens the envelope, reads the letter inside, and routes 'Billing' vs. 'Support' to different teams.", False),
    ])
    b.add_diagram(5, "Office analogy: L4 clerk routes sealed envelopes (DSR exits out the back); L7 receptionist reads inside.")
    b.add_callout("Where the analogy breaks:", "Mailroom clerks cannot re-encrypt letters, whereas L7 proxies decrypt TLS, inspect HTTP headers, and re-encrypt to backends in microseconds.")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("Pick the exact layer matching your protocol and bandwidth shape [1][2][3]:", False),
    ])
    b.add_table(
        [
            ["Workload", "Best Load Balancer", "Real Tools"],
            ["Video Streaming, CDNs, File Downloads", "L4 with DSR", "IPVS (DR mode), Google Maglev, Katran (eBPF)"],
            ["REST / GraphQL / gRPC Microservices", "L7 Reverse Proxy", "Envoy, Nginx, HAProxy, AWS ALB"],
            ["Ultra-High Scale Edge (10M+ PPS)", "L4 -> L7 Two-Tier Stack", "AWS NLB / Maglev -> Envoy"],
            ["Databases / TCP Protocols (Redis, Postgres)", "L4 TCP Load Balancer", "HAProxy TCP mode, AWS NLB"],
        ],
        [195.0, 185.0, 318.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("Five core mechanisms make L4, L7, and DSR work reliably [2][3]:", False),
    ])
    b.add_table(
        [
            ["Part", "Role", "Why It Matters"],
            ["Virtual IP (VIP)", "Public entry IP announced via BGP/Anycast.", "Single address for clients."],
            ["Connection / Hash Table", "Maps 5-tuple to chosen backend.", "Keeps TCP packets on 1 server [3]."],
            ["TLS Terminator (L7)", "Decrypts HTTPS using edge certificates.", "Enables HTTP path/header rules."],
            ["Loopback VIP + ARP Suppression (DSR)", "Lets backend accept VIP packets silently.", "Prevents IP conflict on LAN."],
            ["X-Forwarded-For Header (L7)", "Passes real client IP to backend.", "Needed for logs and rate limits."],
        ],
        [185.0, 263.0, 250.0],
    )

    # 11. How the parts cooperate (Diagram -> IMG_06)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("Watch how a two-tier ", False),
        ("L4 -> L7", True),
        (" cloud ingress handles an API request cleanly:", False),
    ])
    b.add_bullets([
        [("First,", True), (" the client connects to the public VIP, hitting the ", False), ("L4 Maglev / IPVS", True), (" tier.", False)],
        [("Second,", True), (" L4 hashes the 5-tuple and forwards packets to a healthy ", False), ("Envoy", True), (" L7 proxy.", False)],
        [("Third,", True), (" Envoy terminates TLS, reads `/api/orders`, injects `X-Forwarded-For`, and picks an Orders pod.", False)],
        [("Fourth,", True), (" the Orders pod returns `200 OK` back through Envoy to the client.", False)],
    ])
    b.add_diagram(6, "Two-tier cloud ingress: L4 distributes TCP connections across L7 Envoy proxies, which route by HTTP path.")

    # 12. What happens inside the tools (Diagram -> IMG_07)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Inside ", False),
        ("Direct Server Return (DSR)", True),
        (", the packet trick is surprisingly simple [3]: ", False),
        ("First,", True),
        (" the client sends a packet with ", False),
        ("Src=Client_IP, Dst=VIP", True),
        (". ", False),
        ("Second,", True),
        (" the L4 LB leaves both IP addresses untouched and swaps only the Layer-2 MAC address (or wraps in an IPIP tunnel) to send it to Backend #3. ", False),
        ("Third,", True),
        (" Backend #3 has the VIP bound to `lo:0` (with ARP disabled so it never steals traffic on the switch), accepts the packet, and sends the reply with ", False),
        ("Src=VIP, Dst=Client_IP", True),
        (" straight out the router—so the client sees the exact VIP it expects!", False),
    ])
    b.add_diagram(7, "Inside DSR: L4 forwards without changing Src/Dst IPs; backend replies with Src=VIP straight to the client.")

    # 13. See it in code (Diagram -> IMG_08)
    b.add_h2("13. See it in code")
    b.add_body([
        ("Here is how Nginx configures an ", False),
        ("L7", True),
        (" reverse proxy to route different URL paths and preserve the real client IP:", False),
    ])
    b.add_code([
        "upstream api_v1   { server 10.0.1.10:8080; server 10.0.1.11:8080; }",
        "upstream auth_svc { server 10.0.2.20:9000; }",
        "",
        "server {",
        "    listen 443 ssl http2;",
        "    location /api/v1/ { proxy_pass http://api_v1;  proxy_set_header X-Real-IP $remote_addr; }",
        "    location /auth/   { proxy_pass http://auth_svc; proxy_set_header X-Real-IP $remote_addr; }",
        "}",
    ])
    b.add_bullets([
        [("Lines 1–2:", True), (" Define separate backend server pools for `/api/v1/` and `/auth/`.", False)],
        [("Line 5:", True), (" Terminates TLS (`ssl http2`) at the L7 proxy so it can inspect the HTTP path.", False)],
        [("Lines 6–7:", True), (" Routes by URL prefix and forwards the real user IP in `X-Real-IP`.", False)],
    ])
    b.add_diagram(8, "L7 Nginx config trace: terminates TLS, inspects URL path, and routes to matching backend pools.")

    # 14. Error handling and testing (Diagram -> IMG_09)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Always test two subtle failure modes before going live with L4/DSR or L7 [2][3]: ", False),
        ("First,", True),
        (" for DSR, verify `arp_ignore=1` and `arp_announce=2` on backend Linux nodes—otherwise a backend will answer ARP requests for the VIP and hijack traffic away from the load balancer! ", False),
        ("Second,", True),
        (" test ", False),
        ("graceful connection draining", True),
        (" during deploys so in-flight HTTP requests finish cleanly before a backend pod shuts down.", False),
    ])
    b.add_diagram(9, "Ingress testing: benchmark PPS, verify DSR ARP suppression, and test zero-drop connection draining.")

    # 15. Going deeper (Diagram -> IMG_10)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("At Facebook/Meta and Google scale, even kernel IPVS is too slow—so they run ", False),
        ("eBPF / XDP", True),
        (" (like Meta's Katran) or DPDK (", False),
        ("Maglev", True),
        (") directly inside the network-card driver before the Linux kernel even allocates a socket buffer [3]. Combined with consistent hashing, even if one L4 load balancer reboots, the other L4 nodes route existing TCP connections to the exact same backends without dropping sessions!", False),
    ])
    b.add_diagram(10, "Hyper-scale stack: Anycast BGP -> eBPF/Maglev L4 (consistent hash + DSR for media) -> Envoy L7.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Avoid these four common load-balancer mistakes:", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Breaks", "Fix"],
            ["Forgetting ARP suppression on DSR backends", "Backends steal the VIP on the LAN switch, bypassing LB.", "Configure arp_ignore=1, arp_announce=2 on Linux lo:0."],
            ["Trying to route by URL path on an L4 LB", "L4 cannot decrypt TLS or read HTTP paths.", "Use an L7 proxy (Envoy / ALB / Nginx) for path/header routing."],
            ["Not forwarding X-Forwarded-For on L7", "Every user looks like the LB's internal IP in logs & rate limiters.", "Inject X-Forwarded-For / Proxy Protocol."],
            ["Terminating long gRPC streams on L4 only", "HTTP/2 multiplexes 1000 RPCs over 1 TCP socket -> uneven load.", "Use L7 gRPC-aware load balancing (Envoy) [2]."],
        ],
        [195.0, 253.0, 250.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("How L4, L7, and DSR compare to related routing tools:", False),
    ])
    b.add_table(
        [
            ["Component", "Role", "Difference From L4/L7 LB"],
            ["GeoDNS / Anycast", "Picks which *data center* a user hits.", "Operates globally before packets reach a data center's LB."],
            ["API Gateway", "L7 proxy + Auth + Rate Limit + Billing.", "Specialized L7 edge with developer/API features."],
            ["Service Mesh (Istio)", "L7 sidecars inside Kubernetes.", "Handles east-west service-to-service traffic, not just ingress."],
            ["Proxy Protocol", "Small TCP header carrying real client IP.", "Lets an L4 LB pass the client's IP to an L7 proxy without NAT loss."],
        ],
        [165.0, 233.0, 300.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Compare L4 NAT, L4 DSR, and L7 side by side:", False),
    ])
    b.add_table(
        [
            ["Feature", "L4 NAT (IPVS / NLB)", "L4 DSR (Maglev / Katran)", "L7 Proxy (Envoy / ALB)"],
            ["Inspects HTTP / URLs?", "No", "No", "Yes (paths, headers, cookies)"],
            ["Terminates TLS?", "No (passthrough)", "No (backend terminates)", "Yes (central certs)"],
            ["Return Path", "Through LB", "Direct to client (skips LB)", "Through LB"],
            ["Throughput / CPU Cost", "High / Low CPU", "Highest (10x+ egress) / Lowest CPU", "Lower / Higher CPU"],
        ],
        [155.0, 165.0, 194.0, 184.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("Interviewers love testing whether you know *why* L4, L7, and DSR behave differently:", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["When would you choose Layer 4 over Layer 7?", "Choose L4 for non-HTTP TCP protocols (databases, gaming), ultra-high PPS, or TLS passthrough. Choose L7 when you need URL/header routing, Canary splits, WAF, or HTTP/2 gRPC request-level balancing [1][2]."],
            ["Explain Direct Server Return (DSR) and when you need it.", "In DSR, the L4 LB forwards inbound packets without changing the VIP, and the backend replies straight to the client—bypassing the LB on the return path. You use it for video/media downloads where egress bandwidth dwarfs ingress [3]."],
            ["Why does HTTP/2 or gRPC break simple L4 load balancing?", "HTTP/2 multiplexes thousands of requests onto one long-lived TCP connection. L4 pins that whole connection to 1 pod, leaving newly scaled pods idle—so you need L7 request-level balancing [2]."],
            ["How does a backend know the user's real IP behind an L7 proxy?", "The L7 proxy appends the client's IP to the X-Forwarded-For HTTP header (or uses Proxy Protocol at L4)."],
        ],
        [248.0, 450.0],
    )

    # 20. Check yourself (Table)
    b.add_h2("20. Check yourself")
    b.add_body([
        ("Verify your grasp before moving to load-balancing algorithms:", False),
    ])
    b.add_table(
        [
            ["Self-Test Question", "Answer"],
            ["1. Can you use DSR together with L7 HTTP path routing?", "No—L7 must terminate the TCP connection to read HTTP and send the reply back."],
            ["2. Why must DSR backends configure the VIP on lo:0 with ARP suppression?", "So they accept packets addressed to the VIP without advertising it on the local switch."],
            ["3. Which tier handles TLS certificates in an L4 -> L7 cloud stack?", "The L7 proxy tier (like Envoy or AWS ALB)."],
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
            ["[1]", "Alex Xu, System Design Interview & NGINX Load Balancing Guide", "Layer 4 vs. Layer 7 load balancing, TLS termination, and HTTP routing."],
            ["[2]", "Matt Klein (Lyft/Envoy), 'Introduction to Modern Network Load Balancing and Proxying'", "L4 vs. L7 trade-offs, HTTP/2 multiplexing, Envoy, and two-tier ingress."],
            ["[3]", "Daniel E. Eisenbud et al., 'Maglev: A Fast and Reliable Software Network Load Balancer' (Google NSDI, 2016)", "Consistent-hashing software L4 load balancing, GRE/DSR, and wire-speed forwarding."],
            ["[4]", "Meta Engineering, 'Katran: A High Performance Layer 4 Load Balancer' (eBPF/XDP)", "Kernel-bypass L4 packet forwarding and DSR at hyperscale."],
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
        catalog_row_idx=3,
        build_note_fn=build_note,
        diagram_specs=diagram_specs_for_engine,
        svg_wrap_fn=lambda t, b: "",
        expected_tables=11,
    )

    apply_post_styles_and_highlights(HEADING_TITLE)
    print(f"COMPLETE: {HEADING_TITLE} in {TAB_ID}!", flush=True)


if __name__ == "__main__":
    main()
