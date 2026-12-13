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

HEADING_TITLE = "2.4 Load-Balancing Algorithms & Consistent Hashing"
TOPIC_CODE = "2.4"
SLUG = "ing_2_4"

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
    "Round Robin",
    "Least Connections",
    "Power of Two Choices (P2C)",
    "Consistent Hashing",
    "Virtual Nodes (vnodes)",
    "hash(key) % N",
    "1/N",
    "herd effect",
    "hot spot",
    "Bounded-Load",
]


def build_hashing_remap_svg():
    """Rule 66 Quantitative Comparison: Keys Moved on Cluster Resize (Modulo vs. Consistent Hashing)."""
    w, h = 1024, 580
    bars = [
        ("Modulo Hashing (hash(k) % 10 -> 11)", "~91% of keys move!", 610, "#BE123C", "91% Cache Miss Storm"),
        ("Consistent Hashing (10 -> 11 nodes)", "Only ~9% (1/N) move", 92, "#15803D", "9% Moved (91% Safe)"),
        ("Consistent Hashing + 150 vnodes", "~9% move + <5% skew", 92, "#0F766E", "9% Moved + Smooth Balance"),
    ]
    parts = [
        f'<text x="{w/2}" y="44" text-anchor="middle" font-family=\'{FONT}\' font-size="24" font-weight="700" fill="#1E293B">'
        "Cluster Resize Impact: Modulo Hashing vs. Consistent Hashing</text>",
        f'<text x="{w/2}" y="72" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "Percentage of cached keys remapped when adding 1 new server to a 10-node cluster</text>",
    ]
    x0, y_start, row_h = 330, 140, 120
    for i, (label, sub, bw, col, mult) in enumerate(bars):
        cy = y_start + i * row_h
        parts.append(f'<text x="{x0 - 16}" y="{cy + 22}" text-anchor="end" font-family=\'{FONT}\' font-size="17" font-weight="700" fill="#1E293B">{label}</text>')
        parts.append(f'<text x="{x0 - 16}" y="{cy + 44}" text-anchor="end" font-family=\'{FONT}\' font-size="14" fill="#475569">{sub}</text>')
        parts.append(f'<rect x="{x0}" y="{cy + 4}" width="{bw}" height="44" rx="8" fill="{col}"/>')
        parts.append(f'<text x="{x0 + bw + 14}" y="{cy + 32}" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="{col}">{mult}</text>')
    return wrap_svg("\n".join(parts), w, h), w, h


def get_diagram_specs():
    """9 baseline Claude Icon-Tile PNGs + 1 Rule 66 Hashing Remap Graph."""
    return [
        (
            "d01_concept.png",
            arch_before_after(
                ("globe", "amber", "Modulo (key % N)", "Add 1 node -> 91% remap"),
                ("warning", "crimson", "Cache Miss Storm", "DB crushed on resize"),
                ("grid", "blue", "Hash Ring + Vnodes", "Servers placed on 0..2^32"),
                ("shield", "green", "Only 1/N Keys Move", "91% cache stays intact"),
                before_lbl="Modulo hashing: adding 1 server invalidates almost everything",
                after_lbl="Consistent hashing + vnodes: smooth balance & minimal moves",
            ),
        ),
        (
            "d01b_hashing_remap.png",
            build_hashing_remap_svg(),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("phone", "blue", "User Profile Read", "Requests user_42"),
                    ("globe", "teal", "Edge Router", "Hashes user_42 on ring"),
                    ("server", "green", "Cache Node #3", "Holds user_42 in RAM"),
                    ("shield", "green", "99% Cache Hit", "DB never touched"),
                ],
                edge_labels=["GET /user/42", "Clockwise lookup", "Instant RAM hit"],
                return_loop=("Node #4 joins -> user_42 stays on #3", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("warning", "crimson", "Naive Balancing", "Blind Round Robin / % N"),
                [
                    ("clock", "crimson", "Slow Node Piled On", "Round Robin ignores lag"),
                    ("tangle", "amber", "Herd Effect", "20 LBs all pick 1 free node"),
                    ("database", "crimson", "90% Cache Wipeout", "hash(k) % N on node crash"),
                ],
                edge_labels=["Equal slices", "Simultaneous rush", "Every key shifts"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("person", "amber", "Modulo Coat Check", "Renumber all 100 hooks"),
                ("tangle", "crimson", "Chaos on Shift Change", "Every coat moves hooks"),
                ("clock", "blue", "Clock-Face Ring", "Walk clockwise to next hook"),
                ("shield", "green", "1 Hook Added", "Only neighbors share a few"),
                before_lbl="Modulo: adding 1 hook forces 90% of coats to move",
                after_lbl="Clock-face ring: only 1/N neighbors adjust cleanly",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "API Request", "Key = 'order_99'"),
                    ("globe", "teal", "P2C / Hash Router", "Picks 2 random or ring"),
                    ("server", "green", "Target Node B", "Checks local cache / load"),
                    ("database", "amber", "Shared DB", "Only called on rare miss"),
                ],
                [
                    ("shield", "green", "Balanced Fleet", "Even CPU & high hit rate"),
                    ("monitor", "slate", "Vnode Ring Map", "Updates cleanly on deploy"),
                ],
                step_labels=["Hashes", "Routes", "Hits cache", "Watches skew", "Replies"],
                drop_col=3,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("key", "blue", "Hash(vnode_id)", "150 points per physical node"),
                    ("grid", "teal", "Sorted Ring Array", "Binary search O(log V)"),
                    ("server", "green", "Walk Clockwise", "Finds first live vnode"),
                    ("shield", "purple", "Bounded Load Check", "Skips if > 1.25x avg"),
                ],
                edge_labels=["Places vnodes", "Looks up key", "Guards hot key"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Add Node + Vnodes", "bisect.insort on ring"),
                    ("key", "teal", "Hash Request Key", "h = md5/sha256 int"),
                    ("clock", "amber", "bisect_left(ring, h)", "O(log V) clockwise hit"),
                    ("shield", "green", "Wrap Around % len", "Returns physical server"),
                ],
                edge_labels=["Builds ring", "Computes point", "Finds next vnode"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "100K Key Sim", "Tests skewed + hot keys"),
                    ("globe", "teal", "Ring (10 -> 11 nodes)", "Counts moved keys"),
                    ("monitor", "amber", "Std-Dev Load Check", "Verifies vnodes < 5% skew"),
                    ("shield", "green", "P2C Herd Test", "Zero thundering-herd spikes"),
                ],
                edge_labels=["Runs sim", "Measures moves", "Validates balance"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("globe", "blue", "Celebrity Hot Key", "1 key gets 40% traffic"),
                [
                    ("shield", "green", "Bounded-Load Ring", "Caps node at 1.25x avg [3]"),
                    ("server", "teal", "Salted Sub-Keys", "key#1..#5 spreads 5 ways"),
                    ("clock", "purple", "Local L1 Cache", "Absorbs reads at every LB"),
                ],
                edge_labels=["Spills safely", "Splits hot key", "Zero single-node melt"],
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
        (" A load balancer sits in front of dozens or thousands of backend servers and decides—for every single request—which server gets the work. Picking a naive algorithm can leave half your fleet overloaded while the other half sits idle, or wipe out 90% of your in-memory caches every time a server restarts [1][2].", False),
    ])
    b.add_body([
        ("First, ", True),
        ("Stateless Load-Balancing Algorithms (Round Robin, Least Connections, and Power of Two Choices):", True),
        (" When any backend server can handle any request equally, ", False),
        ("Round Robin", True),
        (" (and Weighted Round Robin for mixed server sizes) simply rotates through the list in order—fast and zero-state, but blind to slow requests. ", False),
        ("Least Connections", True),
        (" picks whichever server currently has the fewest active requests, protecting slow servers from piling up [1]. However, checking every server across 50 distributed load balancers creates a ", False),
        ("herd effect", True),
        (" where all 50 load balancers rush the same newly idle server at once. ", False),
        ("Power of Two Choices (P2C)", True),
        (" solves this mathematically: pick 2 random servers, compare their active connections, and send the request to the less busy one—cutting worst-case overload exponentially with almost zero coordination [2].", False),
    ])
    b.add_body([
        ("Second, ", True),
        ("Why Stateful / Cache Routing Breaks With ", True),
        ("hash(key) % N", True),
        (":", True),
        (" When backends hold local caches or shards (like Redis nodes), you want the same key (`user_42`) to land on the same server every time. Beginners try ", False),
        ("hash(key) % N", True),
        (" (where N is the server count). That works until one server crashes or you scale from 10 to 11 servers: changing N changes the modulo for almost every key, forcing ~90% of all keys to move to new servers at once and triggering a massive cache-miss storm [1][3].", False),
    ])
    b.add_body([
        ("Third, ", True),
        ("Consistent Hashing", True),
        (" (The Hash Ring That Moves Only ", True),
        ("1/N", True),
        (" Keys):", True),
        (" ", False),
        ("Consistent Hashing", True),
        (" maps both server names and request keys onto the same circular number ring (0 to `2^32 - 1`) [3]. To find which server owns a key, you hash the key to a point on the circle and walk clockwise until you hit the first server. When a server joins or leaves, only the keys sitting in that one small slice between it and its neighbor move—roughly ", False),
        ("1/N", True),
        (" of keys—leaving the other 90%+ completely untouched [1][3].", False),
    ])
    b.add_body([
        ("Fourth, ", True),
        ("Virtual Nodes (vnodes)", True),
        (" and ", True),
        ("Bounded-Load", True),
        (" Protection:", True),
        (" With only 5–10 physical servers on a ring, random hashing can place two servers close together, giving one server a giant 40% slice (", False),
        ("hot spot", True),
        ("). Placing 100–200 ", False),
        ("Virtual Nodes (vnodes)", True),
        (" per physical server spreads each machine evenly around the circle, keeping load variance under ~5% and allowing weighted hardware sizes [1][3]. Adding Google's ", False),
        ("Bounded-Load", True),
        (" rule caps any node at `1.25x` average load and spills excess requests to the next clockwise node [4].", False),
    ])
    b.add_body([
        ("What this is NOT:", True),
        (" Consistent Hashing is not a replacement for ", False),
        ("Power of Two Choices (P2C)", True),
        (" on stateless web servers—if your servers do not hold local cache or partition state, P2C + Least Connections balances CPU far better than hashing.", False),
    ])
    b.add_diagram(1, "Modulo hashing invalidates ~91% of keys on resize; Consistent Hashing + Virtual Nodes moves only ~1/N.")
    b.add_diagram(2, "Cluster Resize Impact: comparing key movement when adding 1 server to a 10-node cluster.")
    b.add_body([("How to read this graph (Beginner to Advanced):", True)])
    b.add_body([
        ("First (Beginner — The Red Bar vs. Green Bars):", True),
        (" Suppose you have 10 cache servers holding 1,000,000 user profiles, and you add 1 new server (making 11). The red bar shows naive ", False),
        ("hash(key) % N", True),
        (": 91% of all keys (910,000 keys!) suddenly map to a different server, causing a giant cache-miss storm on your database.", False),
    ])
    b.add_body([
        ("Second (Intermediate — Why Consistent Hashing Shrinks Movement to 9%):", True),
        (" The green bar shows ", False),
        ("Consistent Hashing", True),
        (": only `1/11` (~9%) of keys move onto the new server, leaving 91% of cached data warm and untouched [3]. Adding ", False),
        ("150 Virtual Nodes (vnodes)", True),
        (" per server (teal bar) keeps that tiny 9% move rate while also eliminating uneven slice sizes (<5% skew).", False),
    ])
    b.add_body([
        ("Third (Advanced — Hot Keys Beyond Uniform Hashing):", True),
        (" Even with 150 vnodes, one viral celebrity key can still overload its single owner node. Senior systems layer ", False),
        ("Bounded-Load", True),
        (" consistent hashing (spilling past 1.25x average load) or salted sub-keys on top of the ring [4].", False),
    ])
    b.add_callout("Key idea:", "Use Power of Two Choices (P2C) + Least Connections for stateless app servers, and use Consistent Hashing with Virtual Nodes (plus Bounded Loads) for caches and sharded stores.")

    # 2. Real-world example (Diagram -> IMG_03)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("Hash Ring", True),
        (" = a circular number line from 0 to 4.29 billion where both servers and keys live. ", False),
        ("Cache Locality", True),
        (" = sending requests for the same item to the same server so it stays hot in RAM. ", False),
        ("Skew", True),
        (" = uneven traffic where one server works much harder than its neighbors.", False),
    ])
    b.add_body([
        ("Think of a distributed session/profile cache (like Discord or DynamoDB/Memcached) serving millions of active users. Let us trace one request:", False),
    ])
    b.add_bullets([
        [("Step 1:", True), (" A mobile app requests profile data for ", False), ("user_42", True), (".", False)],
        [("Step 2:", True), (" The edge router hashes `user_42` onto the Consistent Hash Ring and walks clockwise to hit ", False), ("Cache Node #3", True), (".", False)],
        [("Step 3:", True), (" Node #3 has `user_42` warm in RAM and replies in <1 ms—without touching the database.", False)],
        [("Step 4:", True), (" Five minutes later, Node #4 is added for extra capacity: only ~1/N of keys shift to Node #4, so `user_42` stays right on Node #3!", False)],
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" If the router used `hash(user_id) % N`, adding Node #4 would scramble 90% of user-to-server mappings immediately, flooding the underlying SQL database with millions of simultaneous cache misses. ", False),
        ("What changes with it:", True),
        (" Real platforms like Amazon DynamoDB, Apache Cassandra, Discord, and Google Maglev use ", False),
        ("Consistent Hashing", True),
        (" + ", False),
        ("Virtual Nodes (vnodes)", True),
        (" for stateful partitions, while Envoy/Nginx use ", False),
        ("Power of Two Choices (P2C)", True),
        (" for stateless microservices [2][3][4].", False),
    ])
    b.add_body([("What to notice:", True)])
    b.add_bullets([
        [("First,", True), (" consistent hashing preserves ", False), ("cache locality", True), (" during autoscaling and node crashes.", False)],
        [("Second,", True), (" virtual nodes prevent one lucky/unlucky server from owning half the ring.", False)],
        [("Third,", True), (" stateless services do not need hashing—P2C balances CPU even better.", False)],
    ])
    b.add_diagram(3, "Profile cache on a hash ring: user_42 stays on Cache Node #3 even when Node #4 joins the cluster.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("Load-balancing algorithms and consistent hashing live inside ", False),
        ("High-Level Design (HLD)", True),
        (" traffic routers, distributed caches, and sharded databases.", False),
    ])
    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does Algorithm / Hashing Live Here?"],
            ["Requirements & SLA", "Decide stateless vs. sticky/cached routing and hot-key tolerance.", "Shapes algorithm choice"],
            ["High-Level Design (HLD)", "Choose P2C/Least-Conn for app pods, Consistent Hashing for caches/DBs.", "YES — Core Routing HLD"],
            ["Application Architecture", "Configure Envoy/Nginx LB policies or Redis/Memcached client rings.", "Wires routing policies"],
            ["Low-Level Design (LLD)", "Implement sorted vnode binary search (`bisect`) and bounded-load checks.", "Implements ring math"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Make sure these four simple ideas feel clear:", False),
    ])
    b.add_bullets([
        [("Hash Function:", True), (" A fast math formula (like MurmurHash or SHA-256) that turns any string (`user_42`) into a predictable random-looking number.", False)],
        [("Modulo (%):", True), (" Remainder after division (`17 % 10 = 7`). Fast, but fragile when the divisor `N` changes.", False)],
        [("Stateless vs. Stateful Tier:", True), (" Stateless servers hold no per-user data (any box can answer); stateful caches/DBs hold specific keys on specific boxes.", False)],
        [("Herd Effect:", True), (" Dozens of load balancers all picking the exact same 'least loaded' server at the same millisecond [2].", False)],
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("Consistent Hashing was invented at MIT in 1997 to keep web caches from melting during server changes, then powered Dynamo, Cassandra, and Maglev [1][3][4].", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Who / Where"],
            ["1997", "Invented Consistent Hashing to minimize key remapping in web caches.", "David Karger et al. (MIT) [3]"],
            ["2007", "Amazon Dynamo popularized Virtual Nodes (vnodes) on a 128-bit ring.", "Amazon Dynamo Paper [1]"],
            ["2011–2016", "Power of Two Choices (P2C) adopted in Nginx, Envoy, and Finagle.", "Mitzenmacher / Envoy / Twitter [2]"],
            ["2017", "Bounded-Load Consistent Hashing solved viral hot keys with 1.25x caps.", "Vahab Mirrokni et al. (Google) [4]"],
        ],
        [105.0, 353.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Karger et al. (STOC 1997) [3] and Mirrokni et al. (2017) [4] are the primary mathematical papers.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("Each name describes how it picks a server:", False),
    ])
    b.add_table(
        [
            ["Name", "Why It Is Called That", "Quick Picture"],
            ["Round Robin", "Passes the turn in a circle, one server after another.", "1 -> 2 -> 3 -> 1 -> 2 -> 3."],
            ["Power of Two Choices", "Sampling just *2* random nodes beats picking 1 by huge math margin.", "Pick 2 random, take quieter one [2]."],
            ["Consistent Hashing", "Keys stay *consistently* mapped to the same node when N changes.", "Only ~1/N keys move [3]."],
            ["Virtual Nodes", "1 physical box pretends to be 150 *virtual* points on the ring.", "Smooths out ring gaps."],
        ],
        [165.0, 293.0, 240.0],
    )
    b.add_callout("Caution:", "Do not confuse 'Consistent Hashing' with 'Strong Consistency' (CAP Theorem)! Consistent Hashing is about *routing stability* when servers join/leave, not database replication guarantees.")

    # 7. The problem it solves (Diagram -> IMG_04)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("Two separate failures wreck naive traffic routing [1][2][3]. ", False),
        ("First,", True),
        (" blind Round Robin piles heavy work onto already-slow servers, while global Least Connections triggers a ", False),
        ("herd effect", True),
        (" across distributed proxies. ", False),
        ("Second,", True),
        (" ", False),
        ("hash(key) % N", True),
        (" causes catastrophic 90% cache invalidation on every deploy or node crash. P2C + Consistent Hashing eliminate both failures cleanly.", False),
    ])
    b.add_diagram(4, "Three naive routing failures: blind Round Robin, Least-Connections herd rushes, and Modulo % N cache wipeouts.")

    # 8. Real-life analogy (Diagram -> IMG_05)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Think of a coat-check room with 10 numbered hooks (`hook = ticket % 10`). If a carpenter adds hook #11 and you switch the rule to `ticket % 11`, almost every single coat in the room has to be moved to a new hook! Instead, imagine hanging coats around a clock face (", False),
        ("Consistent Hashing", True),
        (") and always walking clockwise to the next hook. If you add one new hook at 4 o'clock, only the few coats between 3 and 4 o'clock move—every other coat stays right where it is!", False),
    ])
    b.add_diagram(5, "Clock-face coat check: adding 1 new hook only moves neighbors instead of shuffling 90% of coats.")
    b.add_callout("Where the analogy breaks:", "Physical coats only sit on 1 hook, whereas digital data on a hash ring can easily be replicated to the next 2 clockwise nodes for fault tolerance.")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("Match each algorithm to the exact layer where it shines [1][2][4]:", False),
    ])
    b.add_table(
        [
            ["System / Tier", "Best Algorithm", "Real Tools"],
            ["Stateless Web / Microservice Pods", "Power of Two Choices (P2C) + Least Requests", "Envoy, Linkerd, Nginx"],
            ["Distributed Cache (Redis / Memcached)", "Consistent Hashing + Vnodes", "Twemproxy, Ketama, Redis Clients"],
            ["Sharded NoSQL / Storage Rings", "Consistent Hashing + Vnodes + Replication", "Cassandra, DynamoDB, Riak"],
            ["L4 Edge Load Balancers", "Maglev Consistent Hashing (5-tuple)", "Google Maglev, Meta Katran [4]"],
        ],
        [195.0, 213.0, 290.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("Five building blocks make a production Consistent Hashing ring work smoothly [3][4]:", False),
    ])
    b.add_table(
        [
            ["Part", "Role", "Why It Matters"],
            ["Uniform Hash Function", "Maps keys and node IDs onto [0, 2^32 - 1].", "Prevents clustering (e.g., MurmurHash3 / SHA-256)."],
            ["Virtual Nodes (vnodes)", "Places 100–200 markers per physical machine.", "Keeps shard sizes within ~5% of each other [1]."],
            ["Sorted Ring + Binary Search", "Stores vnode positions in a sorted array.", "Finds owner in O(log V) microseconds."],
            ["Replication Factor (N)", "Copies key to next N-1 clockwise physical nodes.", "Survives node crashes with zero data loss."],
            ["Bounded-Load Cap", "Skips node if load > 1.25x cluster average.", "Stops viral hot keys from melting 1 box [4]."],
        ],
        [175.0, 273.0, 250.0],
    )

    # 11. How the parts cooperate (Diagram -> IMG_06)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("Watch how a request flows through a Consistent Hashing router:", False),
    ])
    b.add_bullets([
        [("First,", True), (" the client sends a request for `order_99`.", False)],
        [("Second,", True), (" the router hashes `order_99` and uses binary search to find the next clockwise virtual node (`Node B`).", False)],
        [("Third,", True), (" Node B serves `order_99` from RAM (or fetches from DB on a rare cold miss).", False)],
        [("Fourth,", True), (" health monitors update the ring cleanly if a node joins or leaves—moving only ~1/N keys.", False)],
    ])
    b.add_diagram(6, "Consistent hashing lookup: key hashes onto the ring, lands on Node B, and stays warm even as nodes scale.")

    # 12. What happens inside the tools (Diagram -> IMG_07)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Under the hood, a consistent hashing client does NOT draw a picture of a circle—it keeps a simple sorted list of integers in memory [3]: ", False),
        ("First,", True),
        (" for each server `S`, it hashes `'S#0'`, `'S#1'`, ..., `'S#149'` into 150 integer positions and sorts them. ", False),
        ("Second,", True),
        (" on every request key, it hashes the key to integer `h` and runs binary search (`O(log V)`) to grab the first position `>= h` (wrapping to index `0` if past the end). ", False),
        ("Third,", True),
        (" if ", False),
        ("Bounded-Load", True),
        (" is enabled and that server's active connections exceed `1.25x` average, it steps to the next distinct physical server [4].", False),
    ])
    b.add_diagram(7, "Inside the ring: 150 vnodes per server in a sorted array, O(log V) binary search, and bounded-load overflow.")

    # 13. See it in code (Diagram -> IMG_08)
    b.add_h2("13. See it in code")
    b.add_body([
        ("Here is a complete, working Consistent Hashing Ring with ", False),
        ("Virtual Nodes (vnodes)", True),
        (" in 14 lines of Python:", False),
    ])
    b.add_code([
        "import bisect, hashlib",
        "",
        "class HashRing:",
        "    def __init__(self, nodes, vnodes=150):",
        "        self.ring, self.owner = [], {}",
        "        for n in nodes:",
        "            for v in range(vnodes):",
        "                h = int(hashlib.md5(f'{n}#{v}'.encode()).hexdigest(), 16)",
        "                bisect.insort(self.ring, h)",
        "                self.owner[h] = n",
        "",
        "    def get_node(self, key: str) -> str:",
        "        h = int(hashlib.md5(key.encode()).hexdigest(), 16)",
        "        idx = bisect.bisect_left(self.ring, h) % len(self.ring)",
        "        return self.owner[self.ring[idx]]",
    ])
    b.add_bullets([
        [("Lines 6–10:", True), (" Creates 150 virtual node points per physical server and keeps `self.ring` sorted.", False)],
        [("Lines 12–15:", True), (" Hashes the key, uses `bisect_left` in `O(log V)` time, and wraps around `% len(self.ring)` cleanly.", False)],
    ])
    b.add_diagram(8, "Python HashRing trace: insort places 150 vnodes per server; bisect_left finds the clockwise owner in O(log V).")

    # 14. Error handling and testing (Diagram -> IMG_09)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Before shipping a load-balancing or hashing layer, run three targeted simulations:", False),
    ])
    b.add_bullets([
        [("First,", True), (" simulate 100,000 keys on 10 -> 11 nodes and assert that moved keys stay around ~9% (never >15%).", False)],
        [("Second,", True), (" measure key distribution standard deviation across servers—with 150 vnodes, skew should stay under 5%.", False)],
        [("Third,", True), (" test a ", False), ("hot spot", True), (" (one key getting 40% of traffic) to confirm ", False), ("Bounded-Load", True), (" or salting prevents single-node overload [4].", False)],
    ])
    b.add_diagram(9, "Validation suite: verify ~1/N key movement, <5% vnode skew, and hot-key spillover.")

    # 15. Going deeper (Diagram -> IMG_10)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("What if one viral celebrity user gets 40% of all reads? Standard Consistent Hashing maps that single key to ONE node, creating a ", False),
        ("hot spot", True),
        (" [4]. Senior systems fix this in three ways: ", False),
        ("First,", True),
        (" ", False),
        ("Bounded-Load", True),
        (" Consistent Hashing caps every server at `1.25x` average load and spills overflow clockwise [4]. ", False),
        ("Second,", True),
        (" ", False),
        ("key salting", True),
        (" splits hot keys (`celeb#1`..`celeb#5`) across 5 nodes. ", False),
        ("Third,", True),
        (" a tiny local L1 cache inside each gateway absorbs the hottest reads before hitting the ring.", False),
    ])
    b.add_diagram(10, "Defeating celebrity hot keys: Bounded-Load 1.25x cap, salted sub-keys, and local L1 gateway cache.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Avoid these four common load-balancing and hashing mistakes:", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Hurts", "Better Fix"],
            ["Using hash(key) % N for caches", "Adding/removing 1 server invalidates ~90% of cached keys.", "Use Consistent Hashing with Virtual Nodes [3]."],
            ["Using Consistent Hashing with only 1 point/node", "Random gaps give one server 3x more keys than another.", "Add 100–200 Virtual Nodes per physical server."],
            ["Using Round Robin for unequal-cost queries", "Fast and slow requests pile up unevenly; slow servers stall.", "Use Least Connections or Power of Two Choices (P2C) [2]."],
            ["Ignoring celebrity hot keys on a hash ring", "1 viral key melts 1 cache server while 19 others are idle.", "Add Bounded-Load (1.25x cap) or key salting [4]."],
        ],
        [195.0, 253.0, 250.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("How Consistent Hashing compares to other routing and partitioning methods:", False),
    ])
    b.add_table(
        [
            ["Method", "How It Works", "When It Beats Ring Hashing"],
            ["Rendezvous (HRW) Hashing", "Scores every node with `hash(key, node)` and picks max.", "Simpler code, zero ring state; great for <100 nodes."],
            ["Maglev Hashing", "Precomputes a fixed lookup table (e.g., 65,537 slots).", "O(1) array lookup (faster than binary search) [4]."],
            ["Directory / Lookup Service", "Stores exact `key -> shard_id` map in ZooKeeper/etcd.", "Allows manual hot-tenant placement without hash math."],
            ["Jump Consistent Hash", "Zero-memory formula mapping key to `0..N-1`.", "Only works when nodes are numbered sequentially and removed from the end."],
        ],
        [175.0, 263.0, 260.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Compare the major load-balancing algorithms side by side:", False),
    ])
    b.add_table(
        [
            ["Algorithm", "State Needed", "Load Balance Quality", "Best Use Case"],
            ["Round Robin", "None (just index)", "Poor if request costs vary.", "Homogeneous, uniform stateless APIs."],
            ["Least Connections", "Active conn count", "Great, but herd risk across many LBs.", "Single-LB pools with variable query times."],
            ["Power of Two Choices (P2C)", "Sample 2 random nodes", "Near-optimal with zero herd effect [2].", "Multi-LB Envoy / microservice fleets."],
            ["Consistent Hashing + Vnodes", "Sorted ring in RAM", "Preserves 1/N cache locality on resize.", "Redis/Memcached, sharded stores, L4 Maglev."],
        ],
        [175.0, 145.0, 198.0, 180.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("Consistent Hashing and P2C appear in almost every distributed cache, KV-store, and LB interview:", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["Why does hash(key) % N break when scaling a cache cluster?", "Changing N changes the modulo result for nearly every key (~91% on 10->11 nodes), causing a massive cache-miss stampede on the database. Consistent Hashing moves only ~1/N keys [1][3]."],
            ["Why do we need Virtual Nodes (vnodes) on a Consistent Hash Ring?", "With few physical nodes, random positions leave huge gaps and uneven load. Placing 100–200 vnodes per machine smooths key distribution (<5% skew) and supports weighted server sizes [1][3]."],
            ["What is Power of Two Choices (P2C), and why does Envoy use it?", "Instead of scanning every server (slow + herd effect), P2C picks 2 random servers and sends the request to the one with fewer active connections—giving near-optimal balance at O(1) cost [2]."],
            ["How do you handle a celebrity hot key in Consistent Hashing?", "Use Bounded-Load Consistent Hashing (capping nodes at 1.25x average load and spilling clockwise) or salt the hot key across N copies [4]."],
        ],
        [248.0, 450.0],
    )

    # 20. Check yourself (Table)
    b.add_h2("20. Check yourself")
    b.add_body([
        ("Test your understanding before moving to health checks & failover:", False),
    ])
    b.add_table(
        [
            ["Self-Test Question", "Answer"],
            ["1. Roughly what fraction of keys move when 1 server is added to a 20-node Consistent Hash Ring?", "About 1/21 (~4.8%) of keys move."],
            ["2. Which algorithm avoids the 'herd effect' across 50 independent Envoy proxies?", "Power of Two Choices (P2C) [2]."],
            ["3. What time complexity does `bisect_left` take to look up a key on a vnode ring?", "O(log V), where V is the total number of virtual nodes."],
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
            ["[1]", "Alex Xu, System Design Interview — An Insider's Guide (Vol. 1, Chapter 5: Design Consistent Hashing)", "Modulo % N failure, hash ring, virtual nodes, and key movement math."],
            ["[2]", "Envoy Proxy Docs & Michael Mitzenmacher, 'The Power of Two Choices in Randomized Load Balancing'", "P2C algorithm, avoiding herd effects, and O(1) distributed load balancing."],
            ["[3]", "David Karger et al., 'Consistent Hashing and Random Trees' (ACM STOC, 1997)", "Original proof of 1/N key movement and virtual node balance."],
            ["[4]", "Vahab Mirrokni et al., 'Consistent Hashing with Bounded Loads' (Google Research, 2017)", "1.25x load cap spillover to defeat hot keys while keeping locality."],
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
        catalog_row_idx=4,
        build_note_fn=build_note,
        diagram_specs=diagram_specs_for_engine,
        svg_wrap_fn=lambda t, b: "",
        expected_tables=11,
    )

    apply_post_styles_and_highlights(HEADING_TITLE)
    print(f"COMPLETE: {HEADING_TITLE} in {TAB_ID}!", flush=True)


if __name__ == "__main__":
    main()
