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

TAB_ID = "t.wtjk7egjht0y"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

HEADING_TITLE = "1.1 What is a Distributed System?"
TOPIC_CODE = "1.1"
SLUG = "ds_1_1"

WORDS_BG_RGB = {"red": 0.9411765, "green": 0.972549, "blue": 1.0}
WORDS_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.11372549, "green": 0.30588236, "blue": 0.84705883}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 4, "unit": "PT"},
}
CAP_RGB = {"red": 0.34901962, "green": 0.4, "blue": 0.47058824}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}
BORDER_RGB = {"red": 0.79607844, "green": 0.8352941, "blue": 0.88235295}
CELL_BORDER = {
    "color": {"color": {"rgbColor": BORDER_RGB}},
    "width": {"magnitude": 0.5, "unit": "PT"},
    "dashStyle": "SOLID",
}

HIGHLIGHT_PHRASES = [
    "distributed system",
    "partial failure",
    "shared memory",
    "global clock",
    "8 Fallacies of Distributed Computing",
    "fault tolerance",
    "message passing",
    "single point of failure",
    "heartbeat",
    "idempotency",
]


def build_latency_scale_svg():
    """Rule 66 Quantitative Graph: RAM vs. SSD vs. Same-AZ Network vs. Cross-Continent Network."""
    w, h = 1024, 540
    bars = [
        ("Main Memory (RAM Read)", "~100 ns (0.0001 ms)", 22, "#15803D", "1x baseline"),
        ("NVMe SSD Random Read", "~100 \u00b5s (0.1 ms)", 180, "#0F766E", "1,000x slower"),
        ("Same-Region Network Hop", "~500 \u00b5s (0.5 ms)", 340, "#1D4ED8", "5,000x slower"),
        ("Cross-Continent Round Trip", "~150 ms", 650, "#BE123C", "1,500,000x slower"),
    ]
    parts = [
        f'<text x="{w/2}" y="44" text-anchor="middle" font-family=\'{FONT}\' font-size="24" font-weight="700" fill="#1E293B">'
        "Why Network Calls Change Everything: Speed Gap (Log Scale)</text>",
        f'<text x="{w/2}" y="72" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "Reading from RAM on 1 machine vs. sending a message across a network</text>",
    ]
    x0, y_start, row_h = 285, 130, 92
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
    """9 baseline Claude Icon-Tile PNGs + 1 Rule 66 latency scale graph."""
    return [
        (
            "d01_concept.png",
            arch_before_after(
                ("server", "amber", "Single Machine", "1 CPU, 1 RAM, 1 Clock"),
                ("warning", "amber", "Single Failure", "Box dies = whole app dies"),
                ("globe", "blue", "Message Network", "Independent nodes talk"),
                ("grid", "green", "Distributed Cluster", "Acts like 1 system"),
                before_lbl="Everything shares 1 memory space",
                after_lbl="Separate computers cooperate over network",
            ),
        ),
        (
            "d01b_latency_scale.png",
            build_latency_scale_svg(),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("phone", "blue", "Rider Phone", "Taps Request Ride"),
                    ("globe", "teal", "Edge Gateway", "Routes to nearest DC"),
                    ("server", "green", "Matching Service", "Picks nearby driver"),
                    ("database", "amber", "Trip Cluster", "Saves ride across 3 nodes"),
                ],
                edge_labels=["HTTPS", "Forwards", "Writes state"],
                return_loop=("Driver ETA shown", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("person", "crimson", "Global Users", "1M concurrent requests"),
                [
                    ("warning", "crimson", "1 Server Crashes", "Power supply dies"),
                    ("clock", "amber", "Far-Away Users", "300 ms ocean lag"),
                    ("database", "crimson", "Full Disk", "1 box cannot hold 50 TB"),
                ],
                edge_labels=["Takes all down", "Slow round-trip", "Hits hardware wall"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("person", "amber", "1 Solo Builder", "Everything in 1 head"),
                ("clock", "amber", "1 Pair of Hands", "Stops if sick"),
                ("grid", "green", "Remote Team", "Specialists in 3 cities"),
                ("mail", "blue", "Async Messages", "Walkie-talkies can drop"),
                before_lbl="Instant memory, zero communication lag",
                after_lbl="Can build skyscrapers, must handle dropped calls",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "Client", "Sends request"),
                    ("globe", "teal", "Coordinator", "Picks healthy nodes"),
                    ("server", "green", "Worker Node A", "Processes slice"),
                    ("database", "amber", "Replica Node B", "Confirms write"),
                ],
                [
                    ("shield", "green", "Success Reply", "Returned to client"),
                    ("monitor", "slate", "Heartbeats", "Watches dead nodes"),
                ],
                step_labels=["Routes", "Dispatches", "Replicates", "Logs health", "Confirms"],
                drop_col=3,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("server", "blue", "Node A Sends", "Puts msg on wire"),
                    ("globe", "amber", "Network Delay", "Can drop or reorder"),
                    ("server", "green", "Node B Acts", "Checks idempotency"),
                    ("clock", "purple", "Timeout Watch", "Retries if no ACK"),
                ],
                edge_labels=["TCP / RPC packet", "Unreliable wire", "ACK or timeout"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Cluster List", "3 node endpoints"),
                    ("globe", "teal", "RPC Call", "With 200ms timeout"),
                    ("warning", "amber", "Node 1 Dead", "Partial failure caught"),
                    ("shield", "green", "Node 2 Replies", "System stays up"),
                ],
                edge_labels=["Picks node", "Sends health check", "Fails over cleanly"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "Chaos Fault", "Drops 10% packets"),
                    ("globe", "teal", "3-Node Cluster", "Runs under partition"),
                    ("monitor", "amber", "Health Probes", "Verifies no data loss"),
                    ("shield", "green", "Safe Recovery", "Heals when link returns"),
                ],
                edge_labels=["Injects delay", "Tests timeout", "Checks consistency"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("warning", "amber", "Network Partition", "Cable cut in middle"),
                [
                    ("server", "green", "Side A (2 Nodes)", "Has majority quorum"),
                    ("shield_x", "crimson", "Side B (1 Node)", "Steps down safely"),
                    ("shield", "green", "Zero Split-Brain", "Only 1 side writes"),
                ],
                edge_labels=["Keeps serving", "Blocks stale writes", "Protects data"],
                problem=False,
            ),
        ),
    ]


def build_note():
    b = ne.BatchNoteBuilder()
    b.add_h1(HEADING_TITLE)

    # 1. The concept in detail (Rule 65 deep conceptual + Rule 66 extra graph)
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Why this matters so much:", True),
        (" Almost every modern app you use—search engines, banking apps, video streaming, and ride-hailing—runs across dozens or thousands of computers at the same time. Before you can design any of those systems, you must understand what happens the moment your software stops living inside one computer and splits across a network [1][2].", False),
    ])
    b.add_body([
        ("First, ", True),
        ("What a Distributed System Actually Is (Many Computers, One Illusion):", True),
        (" A ", False),
        ("distributed system", True),
        (" is a group of independent computers (called nodes) connected over a network that work together so that, to the user, the whole group looks and acts like one single machine [1]. Inside the system, every node has its own CPU, its own RAM, its own disk, and its own internal clock. None of the nodes can peek directly into another node's memory—they can only cooperate by sending messages to each other over network cables or fiber.", False),
    ])
    b.add_body([
        ("Second, ", True),
        ("Why One Computer Is Not Enough (Three Core Drivers):", True),
        (" Engineers do not make systems distributed for fun—distributed systems are much harder to build. We split work across many machines for three strict reasons. ", False),
        ("First is scale:", True),
        (" one machine eventually runs out of CPU cores, RAM, or disk space. ", False),
        ("Second is fault tolerance:", True),
        (" if your whole app lives on one server and its power supply fails, your entire business goes offline (a ", False),
        ("single point of failure", True),
        ("). With many machines, another machine takes over immediately. ", False),
        ("Third is physical distance:", True),
        (" light in fiber-optic cables still takes ~150 milliseconds to cross an ocean, so placing servers in multiple regions keeps responses fast for users everywhere [2].", False),
    ])
    b.add_body([
        ("Third, ", True),
        ("Why Distributed Systems Are Fundamentally Harder (No Shared Memory, No Global Clock, Partial Failure):", True),
        (" On a single computer, two parts of your program share the same RAM (reading in ~100 nanoseconds) and obey the same CPU clock. If the computer crashes, everything stops together cleanly. In a distributed system, ", False),
        ("shared memory", True),
        (" is gone—every message travels over a network that is thousands to millions of times slower than RAM. There is also no ", False),
        ("global clock", True),
        (": two servers' clocks can drift apart by milliseconds, making it hard to know which user clicked first. Worst of all is ", False),
        ("partial failure", True),
        (": one server or one network cable can break while the rest keep running, leaving you unsure whether a message was lost, delayed, or already processed [2][3].", False),
    ])
    b.add_body([
        ("Fourth, ", True),
        ("The 8 Fallacies of Distributed Computing:", True),
        (" Early engineers at Sun Microsystems documented eight false assumptions people make when moving from one computer to a network [4]. Beginners often assume the network is always reliable, latency is zero, bandwidth is infinite, the network is secure, topology never changes, there is only one administrator, sending data costs nothing, and every machine is identical. Every real distributed system must be designed assuming the exact opposite: packets get dropped, links slow down, attackers sniff traffic, and servers reboot unexpectedly [4].", False),
    ])
    b.add_body([
        ("What this is NOT:", True),
        (" Running two browser tabs or splitting code into separate folders on one laptop is not a distributed system. A true distributed system involves physically independent processes communicating strictly by ", False),
        ("message passing", True),
        (" over an unreliable network [1].", False),
    ])
    b.add_diagram(1, "Single machine (shared memory, single failure) vs. distributed cluster (message passing, fault tolerance).")
    b.add_diagram(2, "Speed gap: why network hops are 5,000x to 1,500,000x slower than reading local RAM.")
    b.add_callout("Key idea:", "A distributed system trades the simplicity of one machine for scale, fault tolerance, and global speed—forcing you to handle slow networks, drifting clocks, and partial failures.")

    # 2. Real-world example (Diagram -> IMG_03)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("Node", True),
        (" = one individual server in a cluster. ", False),
        ("Heartbeat", True),
        (" = a tiny 'I am alive' ping a server sends every few seconds. ", False),
        ("Idempotency", True),
        (" = making sure retrying the same request twice does not charge or book a user twice.", False),
    ])
    b.add_body([
        ("Think of ordering a ride in Uber or Lyft. Let us trace one user action step by step:", False),
    ])
    b.add_bullets([
        [("Step 1:", True), (" You tap 'Request Ride' on your phone in Dhaka or London.", False)],
        [("Step 2:", True), (" Your request hits the nearest regional edge gateway so network travel stays short.", False)],
        [("Step 3:", True), (" The matching service node finds nearby drivers and writes your trip to a 3-node database cluster.", False)],
        [("Step 4:", True), (" Even if one database node crashes mid-request, the other two nodes confirm the trip and return your driver's ETA in under a second.", False)],
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" If Uber ran on one giant server in Virginia, a single hardware crash would strand millions of riders worldwide, and users in Asia would wait extra hundreds of milliseconds on every tap. ", False),
        ("What changes with it:", True),
        (" With nodes spread across regions and replicated clusters, one dead server is barely a blip. Real platforms like Uber, Netflix, and Google Search run thousands of cooperating nodes using heartbeats, timeouts, and retries [2][3].", False),
    ])
    b.add_body([("What to notice:", True)])
    b.add_bullets([
        [("First,", True), (" your phone talks to one logical 'Uber app', even though dozens of separate servers handled your tap.", False)],
        [("Second,", True), (" if your phone's network drops right after tapping, it retries safely only because the server uses ", False), ("idempotency", True), (".", False)],
        [("Third,", True), (" regional servers keep latency low for local users while syncing trip records safely.", False)],
    ])
    b.add_diagram(3, "Ride-hailing flow: regional gateway, matching server, and replicated trip cluster acting as one system.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("Distributed Systems Foundations sit at the very base of ", False),
        ("High-Level Design (HLD)", True),
        ("—every caching, database, and messaging choice builds on these rules.", False),
    ])
    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does Distributed Systems Live Here?"],
            ["Requirements & SLA", "Set uptime (99.99%), global latency targets, and data durability goals.", "Defines why you distribute"],
            ["High-Level Design (HLD)", "Design multi-node clusters, replication, partitioning, and failure recovery.", "YES — Foundation of all HLD"],
            ["Application Architecture", "Add timeouts, retries, idempotency keys, and stateless handlers.", "Handles partial failures"],
            ["Low-Level Design (LLD)", "Implement thread pools, async sockets, and serialization classes.", "Local node execution"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Before diving deeper, keep these four simple building blocks in mind:", False),
    ])
    b.add_bullets([
        [("Process & Node:", True), (" A process is a running program; a node is a computer running one or more processes in your cluster.", False)],
        [("Latency vs. Bandwidth:", True), (" Latency is how long one message takes to arrive (speed); bandwidth is how much data can travel per second (pipe width).", False)],
        [("Synchronous vs. Asynchronous Call:", True), (" Synchronous means waiting until the reply comes back; asynchronous means sending a message and continuing other work.", False)],
        [("Replication:", True), (" Keeping copies of the same data on multiple nodes so no single crash loses data [2].", False)],
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("Distributed computing evolved from early military/university networks in the 1970s into today's global cloud data centers [1][2][4].", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Who / Where"],
            ["1978", "Showed physical clocks cannot stay synced and introduced logical Lamport timestamps.", "Leslie Lamport (Time, Clocks) [1]"],
            ["1987", "Coined the famous quote on how one unseen computer crashing can break your whole system.", "Leslie Lamport"],
            ["1994", "Published the 8 Fallacies of Distributed Computing that trip up new engineers.", "Peter Deutsch & James Gosling (Sun) [4]"],
            ["2000s–Present", "Cloud computing and commodity server clusters made distributed systems the default.", "Google, Amazon, Modern Cloud [2]"],
        ],
        [105.0, 353.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Exact wording of Lamport's 1987 email quote and early Sun Microsystems internal notes can vary slightly across reprints, though [1] and [4] are the canonical references.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("Each word in 'distributed system' describes a specific physical reality.", False),
    ])
    b.add_table(
        [
            ["Term", "Why It Is Called That", "Quick Example"],
            ["Distributed", "Data and work are spread across many separate computers.", "3 database nodes in 3 racks."],
            ["System", "All those computers coordinate to behave as one unified service.", "Users see 1 website, not 50 IPs."],
            ["Partial Failure", "Only part of the system breaks while the rest keeps running.", "1 node crashes; 2 keep serving."],
            ["Message Passing", "Nodes share info by sending packets, not sharing RAM.", "HTTP, gRPC, or TCP messages."],
        ],
        [155.0, 303.0, 240.0],
    )
    b.add_callout("Caution:", "Do not confuse 'multi-threaded' with 'distributed'. Multi-threaded code runs multiple threads inside one computer's shared RAM; distributed code runs across separate computers over a network.")

    # 7. The problem it solves (Diagram -> IMG_04)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("Relying on a single server creates three fatal traps as soon as your product succeeds. ", False),
        ("First,", True),
        (" one machine has a hard physical limit on CPU, RAM, and disk. ", False),
        ("Second,", True),
        (" one hardware failure or maintenance reboot causes 100% downtime. ", False),
        ("Third,", True),
        (" users far away from that one server suffer high network lag. Distributed systems solve all three by spreading load, replicating data, and placing nodes close to users—at the cost of handling network failures cleanly [2][3].", False),
    ])
    b.add_diagram(4, "Three single-server walls: hardware crashes, ocean latency, and storage limits.")

    # 8. Real-life analogy (Diagram -> IMG_05)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Compare a solo house builder to a multi-city construction team. One solo builder remembers every measurement in their own head and never miscommunicates—but they only have two hands, and if they catch a cold, building stops completely. A team of 20 specialists in different cities can build a skyscraper fast and keep going if one person is sick—but they must coordinate by walkie-talkie, where static, dropped calls, and time-zone mix-ups can cause confusion unless they follow strict checklists.", False),
    ])
    b.add_diagram(5, "Solo builder (instant memory, stops if sick) vs. remote team (huge scale, walkie-talkies can drop).")
    b.add_callout("Where the analogy breaks:", "Human workers can improvise when a walkie-talkie cuts out, whereas software nodes follow rigid rules and will corrupt data unless you explicitly code timeouts, retries, and consensus.")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("You meet distributed systems whenever one machine is too small, too slow, or too risky [2][3].", False),
    ])
    b.add_table(
        [
            ["Use Case", "Why It Must Be Distributed", "Real Tools"],
            ["High-Traffic Web Apps", "Millions of requests per second exceed 1 server's CPU.", "Nginx, Envoy, Kubernetes"],
            ["Always-On Databases", "Data must survive disk, rack, or data-center crashes.", "PostgreSQL Replicas, Cassandra, Spanner"],
            ["Global Content Delivery", "Users expect videos and pages in <50 ms anywhere.", "Cloudflare, CloudFront, Fastly"],
            ["Big Data & Streaming", "Petabytes of logs cannot fit or process on 1 box.", "Apache Kafka, Apache Flink, Spark"],
        ],
        [175.0, 313.0, 210.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("Every distributed system is built from five fundamental building blocks [1][2].", False),
    ])
    b.add_table(
        [
            ["Part", "Role in the Cluster", "Why It Matters"],
            ["Compute / Worker Nodes", "Run application logic on independent machines.", "Provide parallel CPU and RAM."],
            ["Network & RPC / Messaging", "Carry requests and state updates between nodes.", "Replaces single-machine shared RAM."],
            ["Storage & Replicas", "Keep durable copies of data across multiple nodes.", "Prevents data loss on crash."],
            ["Failure Detector (Heartbeats)", "Spots when a node stops responding.", "Triggers failover or rerouting."],
            ["Coordinator / Consensus", "Helps nodes agree on leaders, locks, and order.", "Prevents split-brain corruption."],
        ],
        [185.0, 273.0, 240.0],
    )

    # 11. How the parts cooperate (Diagram -> IMG_06)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("Here is how those five parts turn an unreliable network into a reliable user experience:", False),
    ])
    b.add_bullets([
        [("First,", True), (" the client sends a request to a coordinator or load balancer.", False)],
        [("Second,", True), (" the coordinator checks recent ", False), ("heartbeats", True), (" and routes work to a healthy worker node.", False)],
        [("Third,", True), (" the worker processes the task and replicates important state to at least one backup node.", False)],
        [("Fourth,", True), (" once the backup confirms, the system sends a clean success reply back to the client.", False)],
    ])
    b.add_diagram(6, "Cooperation flow: coordinator routes by heartbeat, worker replicates state, and client gets a safe reply.")

    # 12. What happens inside the tools (Diagram -> IMG_07)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Inside real distributed frameworks, every network call assumes things can go wrong at any microsecond [2]. ", False),
        ("First,", True),
        (" Node A sends an RPC packet and starts a strict ", False),
        ("timeout", True),
        (" timer. ", False),
        ("Second,", True),
        (" the packet might get delayed or dropped on the wire, or Node B might process it and crash before sending the acknowledgment (ACK). ", False),
        ("Third,", True),
        (" when the timer expires without an ACK, Node A retries with an ", False),
        ("idempotency", True),
        (" key so Node B safely ignores duplicates instead of repeating the action.", False),
    ])
    b.add_diagram(7, "Inside a distributed RPC: timeouts, unreliable network wires, ACKs, and idempotent retries.")

    # 13. See it in code (Diagram -> IMG_08)
    b.add_h2("13. See it in code")
    b.add_body([
        ("Here is a simple Python failover pattern showing how a client handles ", False),
        ("partial failure", True),
        (" across three nodes with timeouts:", False),
    ])
    b.add_code([
        "NODES = ['http://node-1:8080', 'http://node-2:8080', 'http://node-3:8080']",
        "",
        "def call_with_failover(nodes, request_id, timeout_ms=200):",
        "    for node in nodes:",
        "        try:",
        "            resp = send_rpc(node, payload={'id': request_id}, timeout=timeout_ms)",
        "            if resp.ok:",
        "                return resp.data",
        "        except TimeoutError:",
        "            continue  # Partial failure: try the next healthy node",
        "    raise RuntimeError('All nodes unreachable')",
    ])
    b.add_bullets([
        [("Line 1–2:", True), (" Lists three independent nodes—no single machine is trusted alone.", False)],
        [("Line 3–6:", True), (" Sends ", False), ("request_id", True), (" (for ", False), ("idempotency", True), (") with a strict 200 ms timeout so a dead node never hangs the caller forever.", False)],
        [("Line 9–10:", True), (" Catches ", False), ("partial failure", True), (" cleanly and moves to Node 2, keeping the overall system available.", False)],
    ])
    b.add_diagram(8, "Failover in code: Node 1 times out, so the client cleanly fails over to Node 2 using the same request ID.")

    # 14. Error handling and testing (Diagram -> IMG_09)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Unit tests on one laptop never catch distributed bugs because localhost never drops packets or splits a cluster. ", False),
        ("First,", True),
        (" test ", False),
        ("partial failure", True),
        (" by killing one node mid-write and checking that no confirmed data disappears. ", False),
        ("Second,", True),
        (" inject artificial network delays and packet loss (Chaos testing) to prove timeouts and retries do not overload recovering nodes. ", False),
        ("Third,", True),
        (" verify that when a cut network link heals, nodes reconcile cleanly without duplicate charges or split-brain data.", False),
    ])
    b.add_diagram(9, "Chaos testing: inject packet drops into a 3-node cluster and verify safe recovery.")

    # 15. Going deeper (Diagram -> IMG_10)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("The trickiest event in any distributed system is a ", False),
        ("network partition", True),
        ("—when a cluster splits into two isolated groups that can both still run, but cannot talk to each other [2]. If both sides keep accepting writes, you get ", False),
        ("split-brain", True),
        (" data corruption. Senior designs prevent this using a ", False),
        ("majority quorum", True),
        (": in a 3-node cluster, only the side with at least 2 connected nodes can accept writes, while the minority side safely refuses writes until the network heals [2].", False),
    ])
    b.add_diagram(10, "Surviving a network partition: the majority side serves writes while the minority side steps down.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Watch out for these four classic traps when moving from single-machine thinking to distributed systems [2][4]:", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Breaks", "How to Fix It"],
            ["No timeouts on network calls", "One frozen server hangs all callers until the whole fleet runs out of threads.", "Always set strict connect and read timeouts."],
            ["Retrying without idempotency", "A lost ACK causes a retry that charges a credit card twice.", "Attach a unique idempotency key to every write."],
            ["Trusting wall-clock timestamps", "Server A's clock can be 50 ms behind Server B's, scrambling event order.", "Use logical clocks, sequence numbers, or single-leader order."],
            ["Assuming 'either all up or all down'", "Real clusters suffer partial failures where half a rack is slow.", "Design health checks, quorums, and graceful degradation."],
        ],
        [185.0, 273.0, 240.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("People often mix up 'distributed' with these closely related terms:", False),
    ])
    b.add_table(
        [
            ["Term", "What It Means", "How It Differs"],
            ["Concurrent System", "Multiple tasks making progress on 1 machine.", "Can share RAM; does not require a network."],
            ["Parallel System", "Multiple CPU cores solving 1 math job at the exact same instant.", "Focused on speed; usually tight local hardware."],
            ["Microservices", "Splitting business features into separate deployable services.", "One architectural style of distributed system."],
            ["Decentralized System", "No single owner or central coordinator (e.g., Bitcoin).", "Distributed systems usually have one organization operating them."],
        ],
        [165.0, 273.0, 260.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Never distribute prematurely—every network hop adds latency, cost, and operational complexity [2][3].", False),
    ])
    b.add_table(
        [
            ["Approach", "Big Benefits", "Hidden Costs", "Best For"],
            ["Single Machine (Monolith + 1 DB)", "Zero network lag, simple debugging, ACID transactions.", "Hard hardware ceiling, Single Point of Failure.", "Early startups, internal tools, low-traffic apps."],
            ["Distributed System (Multi-Node)", "High fault tolerance, huge scale, low global latency.", "Partial failures, network latency, consistency trade-offs.", "Growing apps, global products, high-availability APIs."],
        ],
        [170.0, 185.0, 185.0, 158.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("Interviewers ask foundational questions to check whether you truly understand network reality.", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["What makes distributed systems harder than single-node systems?", "Three things: no shared memory (slow message passing), no global clock (time drift), and partial failures where some nodes break while others keep running [1][2]."],
            ["Name 3 of the 8 Fallacies of Distributed Computing.", "1) The network is reliable, 2) Latency is zero, 3) Bandwidth is infinite (plus security, topology, single admin, zero transport cost, homogeneous network) [4]."],
            ["How do you know if a remote server crashed or is just slow?", "You cannot tell for sure from one timeout—that is why systems use heartbeats, strict timeouts, and idempotent retries."],
            ["Should every app start as a distributed microservice cluster?", "No. Start simple on one well-structured machine with a backup replica, and distribute only when scale, availability, or geography demands it."],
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
            ["1. What is a 'partial failure'?", "When one server or network link fails while the rest of the cluster keeps running."],
            ["2. Why can't Server A and Server B just compare their local clocks to order events?", "Because computer clocks drift apart, so Server B's clock might be ahead or behind Server A's."],
            ["3. Why is idempotency required when retrying over a network?", "Because a lost acknowledgment means the server may have already processed the first request."],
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
            ["[1]", "Leslie Lamport, 'Time, Clocks, and the Ordering of Events in a Distributed System' (CACM, 1978)", "Foundational definition of message-passing systems and why physical clocks cannot be trusted alone."],
            ["[2]", "Martin Kleppmann, Designing Data-Intensive Applications (O'Reilly, 2017), Chapter 8", "The Trouble with Distributed Systems: partial failures, unreliable networks, and unreliable clocks."],
            ["[3]", "Maarten van Steen & Andrew S. Tanenbaum, Distributed Systems (4th Edition)", "Core principles of transparency, scalability, fault tolerance, and message-based architectures."],
            ["[4]", "L. Peter Deutsch & James Gosling, 'The 8 Fallacies of Distributed Computing' (Sun Microsystems, 1994)", "The eight false assumptions engineers make about networks."],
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
        catalog_row_idx=1,
        build_note_fn=build_note,
        diagram_specs=diagram_specs_for_engine,
        svg_wrap_fn=lambda t, b: "",
        expected_tables=11,
    )

    apply_post_styles_and_highlights(HEADING_TITLE)
    print(f"COMPLETE: {HEADING_TITLE} in {TAB_ID}!", flush=True)


if __name__ == "__main__":
    main()
