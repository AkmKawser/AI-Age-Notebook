import asyncio
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
from claude_icon_tiles import (
    arch_linear,
    arch_fanout,
    arch_l_turn,
    arch_before_after,
    arch_grid4,
    render_icon_tile_specs,
)
from build_hld_outline_tab import HLD_PILLARS

# Target the Distributed Systems child tab under 2. HLD
TAB_ID = "t.wtjk7egjht0y"
ne.TAB_ID = TAB_ID

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

HEADING_TITLE = "1.2 Vertical vs. Horizontal Scaling (Amdahl's & USL)"
TOPIC_CODE = "1.2"
SLUG = "ds_1_2"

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
    "Vertical scaling (scaling up)",
    "Horizontal scaling (scaling out)",
    "Amdahl's Law",
    "Universal Scalability Law (USL)",
    "serial bottleneck",
    "coherency delay",
    "retrograde scaling",
    "stateless",
    "load balancer",
    "sweet spot",
]


def ensure_pillar1_catalog():
    """Insert Pillar 1 Catalog Table at the top of t.wtjk7egjht0y if no tables exist yet."""
    pre_path = SCRATCH / "ds_pre_catalog.json"
    ne.dump_live(pre_path)
    doc = ne.load_json(pre_path)
    body = doc.get("body", doc).get("content", [])
    tables = [el for el in body if "table" in el]
    if tables:
        print(f"[Catalog] Found {len(tables)} existing table(s) in {TAB_ID}. Skipping catalog creation.", flush=True)
        return

    insert_at = body[-1]["endIndex"] - 1
    _, desc, rows_data = HLD_PILLARS[0]
    cat_rows = [["#", "Topic", "Status", "What it covers in simple words"]] + [list(r) for r in rows_data]

    b = ne.BatchNoteBuilder()
    b.add_h2("Pillar 1 Catalog: Distributed Systems Foundations (10 Topics)")
    b.add_body([
        ("This tab holds detailed study notes for every topic in ", False),
        ("1. Distributed Systems Foundations", True),
        (". Each topic follows the 21-step plain-English standard. Click any ", False),
        ("Written", True),
        (" topic below to jump straight to its note.", False),
    ])
    b.add_table(cat_rows, [44.0, 210.0, 74.0, 370.0])

    ops_file = SCRATCH / "ds_catalog_ops.json"
    ops_file.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"[Catalog] Inserting Pillar 1 catalog at index {insert_at}...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{ops_file}" --index {insert_at} --tab {TAB_ID}'), flush=True)

    # Style H2 banner
    post_path = SCRATCH / "ds_post_catalog.json"
    ne.dump_live(post_path)
    doc2 = ne.load_json(post_path)
    body2 = doc2.get("body", doc2).get("content", [])
    style_ops = []
    for el in body2:
        if "paragraph" in el:
            st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
            if st == "HEADING_2" and "Pillar 1 Catalog" in ne.para_text(el):
                style_ops.append(ne.make_raw_para_style(el["startIndex"], el["endIndex"], shading_rgb=ne.H2_BG_RGB, border_left=ne.H2_BORDER))
    if style_ops:
        sf = SCRATCH / "ds_catalog_style_ops.json"
        sf.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{sf}" --tab {TAB_ID}'), flush=True)


def get_diagram_specs():
    """9 Claude Icon-Tile PNG specs for Rule 45 Diagram steps: 1, 2, 7, 8, 11, 12, 13, 14, 15."""
    return [
        (
            "d01_concept.png",
            arch_before_after(
                ("server", "amber", "1 Giant Machine", "Vertical (Scale Up)"),
                ("warning", "amber", "Hardware Ceiling", "Hits max CPU / RAM"),
                ("globe", "blue", "Load Balancer", "Splits traffic"),
                ("grid", "green", "Many Small Servers", "Horizontal (Scale Out)"),
                before_lbl="Upgrade 1 box until it maxes out",
                after_lbl="Add more boxes side by side",
            ),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("phone", "blue", "Shopper Phone", "Clicks Checkout"),
                    ("globe", "teal", "Load Balancer", "Picks free server"),
                    ("server", "green", "Web Server #12", "Handles order"),
                    ("database", "amber", "Order Database", "Saves purchase"),
                ],
                edge_labels=["HTTPS request", "Forwards", "Writes row"],
                return_loop=("Receipt returned", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("person", "crimson", "100K Users", "Flash Sale Spike"),
                [
                    ("server", "crimson", "Single Server", "CPU 100% frozen"),
                    ("warning", "amber", "Serial Queue", "Amdahl limit hits"),
                    ("tangle", "crimson", "Sync Storm", "USL slowdown"),
                ],
                edge_labels=["Floods 1 box", "Waits on lock", "Servers fight"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("person", "amber", "1 Super-Fast Chef", "Vertical Scaling"),
                ("clock", "amber", "Still 1 Oven", "Serial bottleneck"),
                ("grid", "green", "10 Line Cooks", "Horizontal Scaling"),
                ("tangle", "blue", "Kitchen Talk", "USL coherency cost"),
                before_lbl="Faster hands, same single stove",
                after_lbl="More cooks, but too many bump elbows",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "Client App", "Sends request"),
                    ("globe", "teal", "Load Balancer", "Checks health"),
                    ("server", "green", "App Server Pool", "Runs stateless work"),
                    ("database", "amber", "Shared Store", "Redis / DB state"),
                ],
                [
                    ("shield", "green", "Fast Reply", "Under 50 ms"),
                    ("monitor", "slate", "Metrics", "Watches CPU & p99"),
                ],
                step_labels=["Routes", "Forwards", "Reads state", "Logs latency", "Returns OK"],
                drop_col=3,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("server", "blue", "Parallel Part (1-a)", "Speeds up cleanly"),
                    ("lock", "amber", "Serial Part (a)", "Amdahl ceiling"),
                    ("tangle", "crimson", "Coherency (b)", "USL sync chatter"),
                    ("monitor", "green", "True Throughput", "Peaks then drops"),
                ],
                edge_labels=["Add N servers", "Wait on lock", "Cross-node sync"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Inputs (N, a, b)", "Servers & delays"),
                    ("clock", "amber", "Amdahl Math", "1 / (a + (1-a)/N)"),
                    ("tangle", "purple", "USL Penalty", "+ b * N * (N - 1)"),
                    ("monitor", "green", "Peak N*", "Finds best size"),
                ],
                edge_labels=["Reads params", "Caps speedup", "Adds sync cost"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "Load Generator", "1x to 10x traffic"),
                    ("globe", "teal", "Cluster Under Test", "4 -> 8 -> 16 nodes"),
                    ("monitor", "amber", "USL Curve Fit", "Finds alpha & beta"),
                    ("shield", "green", "Safe Capacity", "Stops before peak"),
                ],
                edge_labels=["Sends QPS", "Measures RPS", "Spots drop-off"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("database", "amber", "Shared Lock / DB", "Hidden serial spot"),
                [
                    ("server", "green", "Shard 1", "Owns keys A-H"),
                    ("server", "green", "Shard 2", "Owns keys I-P"),
                    ("server", "green", "Shard 3", "Owns keys Q-Z"),
                ],
                edge_labels=["Split state", "Cut chatter (b)", "Restore linear growth"],
                problem=False,
            ),
        ),
    ]


def build_note():
    b = ne.BatchNoteBuilder()
    b.add_h1(HEADING_TITLE)

    # 1. The concept in detail (Diagram)
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Every growing app hits the same wall: one day, too many users show up at once and your server slows down. You have two main ways to grow. ", False),
        ("First,", True),
        (" ", False),
        ("Vertical scaling (scaling up)", True),
        (" means buying a bigger, stronger computer—more CPU cores, more RAM, and faster disks inside one box. ", False),
        ("Second,", True),
        (" ", False),
        ("Horizontal scaling (scaling out)", True),
        (" means adding more normal-sized computers side by side and sharing the work across all of them.", False),
    ])
    b.add_body([
        ("At first, adding more servers feels like magic: two servers handle twice the users, and four servers handle four times the users. ", False),
        ("However,", True),
        (" two famous math laws explain why that dream stops early. ", False),
        ("First is Amdahl's Law:", True),
        (" even if most of your work runs in parallel, any single step that must wait in one line (a ", False),
        ("serial bottleneck", True),
        (", like one database lock) puts a hard ceiling on your total speed [1]. ", False),
        ("Second is the Universal Scalability Law (USL):", True),
        (" real clusters also pay a ", False),
        ("coherency delay", True),
        ("—servers wasting time talking to each other to stay in sync. Once sync chatter grows bigger than the work itself, adding another server actually makes your system ", False),
        ("slower", True),
        (" (", False),
        ("retrograde scaling", True),
        (") [2].", False),
    ])
    b.add_body([
        ("What this is ", False),
        ("not", True),
        (": scaling is not a free fix for slow code or unindexed database queries. Always fix wasteful code on one machine before throwing ten machines at the problem.", False),
    ])
    b.add_diagram(1, "Vertical scaling upgrades one big box until it hits hardware limits; horizontal scaling spreads traffic across many smaller boxes.")
    b.add_callout("Key idea:", "Scale up when you want simplicity and speed for one machine; scale out when you need fault tolerance and room to grow—but watch out for Amdahl's serial ceiling and USL's sync tax.")

    # 2. Real-world example (Diagram)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("Load Balancer", True),
        (" = a traffic cop that sends each incoming user click to an available server. ", False),
        ("Stateless", True),
        (" = a server that does not keep your shopping cart in its own private memory, so any server can help you. ", False),
        ("Throughput", True),
        (" = how many requests your system finishes each second.", False),
    ])
    b.add_body([
        ("Think of an online store like Shopify or Amazon during a big holiday sale. Let us walk through one user action step by step:", False),
    ])
    b.add_bullets([
        [("Step 1:", True), (" A shopper taps 'Place Order' on their phone.", False)],
        [("Step 2:", True), (" The ", False), ("load balancer", True), (" sees 12 healthy web servers and picks Web Server #12 because it is the least busy.", False)],
        [("Step 3:", True), (" Because the web servers are ", False), ("stateless", True), (", Web Server #12 handles the cart right away and writes the order to the shared database.", False)],
        [("Step 4:", True), (" The receipt goes back to the shopper's phone in under 100 milliseconds.", False)],
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" If the store relied on one giant vertical server, a sudden 10x traffic spike would fill all CPU and RAM, freezing checkout for every shopper at once—and a single hardware crash would take the whole store offline. ", False),
        ("What changes with it:", True),
        (" With horizontal web servers behind a load balancer, the team adds 20 more boxes before the sale and removes them afterward. Real stores like Amazon, Shopify, and Netflix run thousands of stateless app servers this way, while carefully splitting their databases so USL sync chatter does not stall checkout [2][3].", False),
    ])
    b.add_body([
        ("What to notice:", True),
    ])
    b.add_bullets([
        [("First,", True), (" stateless web servers scale out almost linearly because they do not need to talk to each other.", False)],
        [("Second,", True), (" the shared order database is the ", False), ("serial bottleneck", True), (" (Amdahl's Law) if every checkout locks the same inventory row.", False)],
        [("Third,", True), (" adding too many chatty cache or database nodes that constantly sync with one another triggers USL ", False), ("retrograde scaling", True), (".", False)],
    ])
    b.add_diagram(2, "Holiday flash sale: a load balancer spreads stateless checkout requests across many web servers.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("Scaling choices sit right at the heart of ", False),
        ("High-Level Design (HLD)", True),
        (", because they decide how many machines you run, how much your cloud bill costs, and where your bottlenecks will appear under load.", False),
    ])
    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does Scaling & USL Live Here?"],
            ["Requirements & SLA", "Decide target users, peak QPS, budget, and uptime goals (e.g., 99.99%).", "Sets the targets"],
            ["High-Level Design (HLD)", "Choose vertical vs. horizontal tiers, load balancers, sharding, and capacity math.", "YES — Core HLD Decision"],
            ["Application Architecture", "Keep services stateless, avoid shared in-memory locks, and batch DB calls.", "Supports scaling out"],
            ["Low-Level Design (LLD)", "Write thread-safe code, connection pools, and lock-free data structures.", "Reduces Amdahl serial time"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Before looking at formulas, make sure these four everyday terms feel crystal clear:", False),
    ])
    b.add_bullets([
        [("CPU, RAM & Disk (Vertical Resources):", True), (" CPU is the brain that runs math, RAM is the fast desk where active data sits, and Disk is the filing cabinet for permanent files.", False)],
        [("Node / Instance:", True), (" One single server (physical machine or cloud virtual machine) in your system.", False)],
        [("Serial vs. Parallel Work:", True), (" Parallel work can be split across 10 workers at once (like painting 10 rooms). Serial work must happen one after another in one line (like 10 people using one bathroom).", False)],
        [("Contention & Coherency:", True), (" Contention means waiting in line for a shared resource (Amdahl's a). Coherency means servers spending time sending sync messages to agree on the latest data (USL's b) [2].", False)],
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("For decades, hardware got faster every two years, so teams simply bought one bigger server. Once single-CPU clock speeds hit heat limits in the mid-2000s, the whole industry had to master horizontal scaling—and rediscover two classic math laws [1][2].", False),
    ])
    b.add_table(
        [
            ["Year", "Event", "Who / Where"],
            ["1967", "Published Amdahl's Law showing serial code caps parallel speedup.", "Gene Amdahl (AFIPS Conference) [1]"],
            ["1993", "Introduced the Universal Scalability Law (USL) adding coherency delay.", "Dr. Neil J. Gunther [2]"],
            ["2003–2007", "CPU clock speeds stalled due to heat; multi-core and cloud clusters took over.", "Intel / AWS EC2 Era"],
            ["2007–Present", "Web giants proved horizontal scaling + USL capacity modeling at massive scale.", "Amazon, Google, Netflix [3]"],
        ],
        [95.0, 363.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Exact year of early internal cloud adoption varies by company, but Gene Amdahl's 1967 paper [1] and Neil Gunther's 1993 USL paper [2] are the primary sources.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("These names come directly from how engineers draw server racks on a whiteboard—and from the two scientists who wrote the math.", False),
    ])
    b.add_table(
        [
            ["Word / Term", "Why It Is Called That", "Quick Example"],
            ["Vertical (Scale Up)", "On a diagram, one box grows taller/bigger vertically.", "Upgrading from 4 vCPUs to 64 vCPUs."],
            ["Horizontal (Scale Out)", "On a diagram, new boxes line up side by side horizontally.", "Going from 2 web servers to 20 web servers."],
            ["Amdahl's Law", "Named after computer architect Gene Amdahl (1967) [1].", "10% serial code caps max speedup at 10x forever."],
            ["USL (Universal)", "Applies to both hardware threads and distributed server clusters [2].", "Adding node #17 drops total throughput."],
        ],
        [165.0, 293.0, 240.0],
    )
    b.add_callout("Caution:", "Do not confuse 'scaling' with 'performance tuning'. Scaling means adding capacity to handle more load; performance tuning means making one request faster.")

    # 7. The problem it solves (Diagram)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("Imagine a fast-growing app running on one strong server. At 1,000 users per second, everything feels snappy. At 10,000 users per second, CPU hits 100%, requests pile up, and timeouts cascade. ", False),
        ("First,", True),
        (" vertical scaling rescues you fast without changing any code—until you hit the largest machine your cloud provider sells (or the price goes astronomical). ", False),
        ("Second,", True),
        (" horizontal scaling removes that ceiling by adding many cheap boxes—but if every box still fights over one shared lock or constantly broadcasts state updates, Amdahl's serial wait and USL's sync chatter choke the whole cluster [2][4]. Knowing both laws lets you scale cleanly without wasting money.", False),
    ])
    b.add_diagram(3, "Why blind scaling fails: one box hits a ceiling, while chatty clusters choke on locks and sync traffic.")

    # 8. Real-life analogy (Diagram)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Think of a busy restaurant kitchen. ", False),
        ("Vertical scaling", True),
        (" is hiring one world-champion chef who chops twice as fast. They are amazing, there is zero confusion, and they never argue—but one person still only has two hands and one stove. ", False),
        ("Horizontal scaling", True),
        (" is hiring 10 line cooks. Now 10 burgers cook at once! ", False),
        ("However,", True),
        (" if all 10 cooks must share one tiny cash register (", False),
        ("Amdahl's serial bottleneck", True),
        (") and keep shouting across the kitchen to ask who took the last tomato (", False),
        ("USL coherency delay", True),
        ("), hiring cook #15 actually slows the whole kitchen down because everyone is bumping elbows.", False),
    ])
    b.add_diagram(4, "Kitchen analogy: one super-chef hits a two-hand limit; too many cooks bump elbows talking.")
    b.add_callout("Where the analogy breaks:", "Human cooks get tired and make random mistakes, whereas software servers can scale almost infinitely as long as you split data cleanly (sharding) and remove shared locks.")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("Different layers of your system prefer vertical or horizontal scaling for very different reasons [3][4].", False),
    ])
    b.add_table(
        [
            ["Layer / Workload", "Best First Choice", "Why"],
            ["Stateless Web / API Servers", "Horizontal", "Easy to add/remove boxes behind a load balancer; almost zero sync chatter."],
            ["Primary SQL Database (Early)", "Vertical", "Avoids distributed joins and sharding complexity until you truly outgrow 1 box."],
            ["Huge Databases (10+ TB)", "Horizontal (Sharding)", "One machine's disk and write throughput eventually run out."],
            ["ML Training / Video Encoding", "Vertical (GPU) + Horizontal", "Needs big GPUs per job, plus many workers for separate jobs."],
        ],
        [195.0, 155.0, 348.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("To model scaling like a senior engineer, you only need four moving parts from Amdahl's Law and USL [1][2].", False),
    ])
    b.add_table(
        [
            ["Part / Symbol", "Plain-English Meaning", "What Happens When It Grows"],
            ["N (Workers / Nodes)", "Number of servers or CPU cores.", "Increases raw capacity, up to a limit."],
            ["alpha / a (Contention)", "Share of work that must wait in one single line.", "Caps max speedup at 1 / a (Amdahl's Law)."],
            ["beta / b (Coherency)", "Extra delay for nodes to sync/talk to each other.", "Causes throughput to peak and then drop (USL)."],
            ["C(N) (Capacity)", "Effective speedup with N nodes.", "Tells you the exact sweet spot N* before waste begins."],
        ],
        [155.0, 253.0, 290.0],
    )

    # 11. How the parts cooperate (Diagram)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("Here is how a well-scaled horizontal system keeps ", False),
        ("a", True),
        (" (serial waiting) and ", False),
        ("b", True),
        (" (sync chatter) tiny while serving users fast:", False),
    ])
    b.add_bullets([
        [("First,", True), (" the client sends a request to the load balancer.", False)],
        [("Second,", True), (" the load balancer routes it to any healthy stateless server—no server talks to another server.", False)],
        [("Third,", True), (" the server reads or writes only the needed slice of shared state (for example, a Redis key or sharded DB row).", False)],
        [("Fourth,", True), (" metrics track CPU and p99 latency, and the reply returns to the user in milliseconds.", False)],
    ])
    b.add_diagram(5, "Clean horizontal flow: stateless servers avoid talking to each other, keeping USL coherency near zero.")

    # 12. What happens inside the tools (Diagram)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Under the hood, USL combines three forces into one formula [2]: ", False),
        ("C(N) = N / (1 + a*(N - 1) + b*N*(N - 1))", True),
        (". ", False),
        ("First,", True),
        (" the numerator ", False),
        ("N", True),
        (" is ideal linear growth. ", False),
        ("Second,", True),
        (" ", False),
        ("a*(N - 1)", True),
        (" is Amdahl's serial waiting line—it flattens the curve into a ceiling. ", False),
        ("Third,", True),
        (" ", False),
        ("b*N*(N - 1)", True),
        (" grows with the ", False),
        ("square", True),
        (" of N because every node pairs up to sync with every other node! That quadratic term is why ", False),
        ("retrograde scaling", True),
        (" happens and why throughput drops past the ", False),
        ("sweet spot", True),
        (" ", False),
        ("N* = sqrt((1 - a) / b)", True),
        (" [2].", False),
    ])
    b.add_diagram(6, "Inside USL: parallel work pushes throughput up, serial waiting flattens it, and sync chatter pulls it back down.")

    # 13. See it in code (Diagram)
    b.add_h2("13. See it in code")
    b.add_body([
        ("You can test Amdahl's Law and USL in 10 lines of Python before buying cloud servers. Let us trace what each line does:", False),
    ])
    b.add_code([
        "import math",
        "",
        "def amdahl_speedup(n: int, alpha: float) -> float:",
        "    return 1.0 / (alpha + (1.0 - alpha) / n)",
        "",
        "def usl_throughput(n: int, alpha: float, beta: float) -> float:",
        "    return n / (1.0 + alpha * (n - 1) + beta * n * (n - 1))",
        "",
        "def usl_peak_nodes(alpha: float, beta: float) -> float:",
        "    return math.sqrt((1.0 - alpha) / beta)",
        "",
        "# Example: 5% serial work (alpha=0.05), 0.2% sync chatter (beta=0.002)",
        "for nodes in [1, 10, 22, 40, 60]:",
        "    print(nodes, round(amdahl_speedup(nodes, 0.05), 2), round(usl_throughput(nodes, 0.05, 0.002), 2))",
    ])
    b.add_bullets([
        [("Line 1:", True), (" ", False), ("amdahl_speedup", True), (" assumes zero sync cost (beta = 0). At alpha = 0.05, speedup can never pass 1 / 0.05 = 20x.", False)],
        [("Line 2:", True), (" ", False), ("usl_throughput", True), (" adds the quadratic sync cost ", False), ("beta * n * (n - 1)", True), (".", False)],
        [("Line 3:", True), (" ", False), ("usl_peak_nodes", True), (" computes ", False), ("N* = sqrt(0.95 / 0.002) = 21.8", True), ("—so 22 servers is the peak; 40 or 60 servers actually deliver ", False), ("less", True), (" total work than 22!", False)],
    ])
    b.add_diagram(7, "Running the USL calculator: throughput peaks at N* = 22 nodes and drops if you keep adding nodes.")

    # 14. Error handling and testing (Diagram)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("How do real teams find their ", False),
        ("a", True),
        (" and ", False),
        ("b", True),
        (" numbers before an outage? ", False),
        ("First,", True),
        (" run controlled load tests (using k6 or Locust) at 4, 8, 16, and 32 servers while watching Requests Per Second (RPS) and p99 latency. ", False),
        ("Second,", True),
        (" fit the measured RPS points to the USL curve to spot whether throughput is flattening (Amdahl) or bending downward (USL) [2]. ", False),
        ("Third,", True),
        (" set autoscaler max-node caps slightly below ", False),
        ("N*", True),
        (" so an autoscaler never panics and scales your cluster past the cliff into retrograde failure.", False),
    ])
    b.add_diagram(8, "Load testing pipeline: measure RPS across cluster sizes, fit USL, and cap autoscaling before the drop-off.")

    # 15. Going deeper (Diagram)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Once you see a USL curve bending down, how do you push ", False),
        ("N*", True),
        (" higher? You attack ", False),
        ("a", True),
        (" and ", False),
        ("b", True),
        (" directly [2][4]:", False),
    ])
    b.add_bullets([
        [("Cut alpha (serial waits):", True), (" Replace global locks with per-user or per-shard locks, and move slow work (emails, PDFs) onto async queues.", False)],
        [("Cut beta (sync chatter):", True), (" Split one giant shared cluster into independent shards or ", False), ("cells", True), (" so nodes only talk within their own small group, shrinking ", False), ("b", True), (" close to zero.", False)],
    ])
    b.add_diagram(9, "Breaking the USL ceiling: sharding eliminates cross-node chatter so each shard scales cleanly.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Avoid these four traps that catch almost every beginner during system design interviews and real launches.", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Hurts", "What to Do Instead"],
            ["Assuming 2x servers = 2x speed", "Ignores serial locks (Amdahl) and sync traffic (USL).", "Measure throughput at 2x and check for diminishing returns."],
            ["Scaling out before fixing slow queries", "100 app servers all hammering 1 unindexed DB table just DDoS your own DB.", "Profile and fix slow queries and add caching first."],
            ["Setting autoscaler max-nodes too high", "During a spike, autoscaling past N* makes the cluster slower, not faster.", "Cap max nodes below your tested USL peak N*."],
            ["Keeping session state in server RAM", "Forces sticky sessions and breaks clean horizontal scaling.", "Keep app servers stateless; put sessions in Redis."],
        ],
        [195.0, 263.0, 240.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("Scaling laws often get mixed up with related capacity concepts. Here is how they differ [1][2][4]:", False),
    ])
    b.add_table(
        [
            ["Concept", "What It Measures", "Key Difference From USL"],
            ["Amdahl's Law", "Max speedup with fixed problem size.", "Special case of USL where sync delay b = 0 [1]."],
            ["Gustafson's Law", "Speedup when problem size grows with N.", "Optimistic view; ignores cross-node coherency delay."],
            ["Little's Law", "L = lambda * W (items in system = rate * time).", "Measures queue depth and wait time, not node count."],
            ["Elasticity", "Speed of adding/removing nodes automatically.", "Operational feature; USL is the math limit of those nodes."],
        ],
        [155.0, 243.0, 300.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Use this decision table whenever you need to choose between scaling up one machine or scaling out to many.", False),
    ])
    b.add_table(
        [
            ["Dimension", "Vertical Scaling (Scale Up)", "Horizontal Scaling (Scale Out)"],
            ["Code Complexity", "Simple — zero code or network changes.", "Higher — needs load balancer, stateless design, health checks."],
            ["Hardware Limit", "Hits a hard ceiling (biggest cloud VM).", "Virtually unlimited if state is partitioned cleanly."],
            ["Fault Tolerance", "Single Point of Failure (1 box dies = outage).", "High — other boxes keep serving if 1 box crashes."],
            ["Cost Curve", "Cheap at first, then super-expensive for top-tier boxes.", "Pay-as-you-go with commodity boxes; elastic autoscaling."],
        ],
        [140.0, 269.0, 289.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("Senior interviewers love testing whether you understand why adding servers eventually stops helping.", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["When would you scale vertically before horizontally?", "Early on or for a single primary SQL database under ~10 TB: it avoids sharding complexity and distributed bugs until you outgrow one box."],
            ["If 10% of a request is serial, what is the max speedup?", "By Amdahl's Law, 1 / 0.10 = 10x—even with a million servers [1]."],
            ["Why can adding more servers actually reduce total throughput?", "USL coherency delay (b*N*(N-1)) grows quadratically as nodes sync state, eventually outweighing extra CPU capacity [2]."],
            ["How do you prevent USL retrograde scaling in a cluster?", "Make app servers stateless (b -> 0) and shard stateful databases into independent cells so nodes rarely sync across the whole fleet."],
        ],
        [248.0, 450.0],
    )

    # 20. Check yourself (Table)
    b.add_h2("20. Check yourself")
    b.add_body([
        ("Try answering these three quick checks in your head before reading the right column.", False),
    ])
    b.add_table(
        [
            ["Self-Test Question", "Answer"],
            ["1. What is the difference between Amdahl's alpha and USL's beta?", "Alpha is waiting in one serial line (contention); beta is nodes spending time talking/syncing with each other (coherency)."],
            ["2. Why must web servers be stateless to scale out smoothly?", "So any server can handle any user request without syncing session memory with other servers."],
            ["3. What happens if an autoscaler adds nodes past USL peak N*?", "Total throughput drops and latency spikes because sync overhead exceeds new capacity."],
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
            ["[1]", "Gene M. Amdahl, 'Validity of the single processor approach to achieving large scale computing capabilities' (AFIPS, 1967)", "Original formulation of Amdahl's Law and serial bottleneck limits."],
            ["[2]", "Dr. Neil J. Gunther, 'A Simple Capacity Model of Massively Parallel Transaction Systems' (CMG, 1993) & Guerrilla Capacity Planning", "The Universal Scalability Law (USL), contention (alpha), coherency (beta), and peak N*."],
            ["[3]", "Martin Kleppmann, Designing Data-Intensive Applications (O'Reilly, 2017), Chapter 1", "Scalability, throughput, latency percentiles, and shared-nothing vs. shared-memory trade-offs."],
            ["[4]", "Alex Xu, System Design Interview — An Insider's Guide (Vol. 1, Chapter 1)", "Practical walkthrough of vertical vs. horizontal scaling, load balancers, and stateless web tiers."],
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
    # 1. Rule 56: Ensure EVERY table in the tab has 5pt/8pt padding, 0.5pt #CBD5E1 borders, MIDDLE alignment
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

    # 2. Find our 1.2 section for Words-you-need blue box + Rule 58 yellow highlights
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
            # Rule 58 yellow highlights on non-heading normal paragraphs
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
    ensure_pillar1_catalog()

    # Render 9 Claude Icon-Tile PNGs into SCRATCH / sec_ds_1_2_imgs
    img_dir = SCRATCH / f"sec_{SLUG}_imgs"
    specs = get_diagram_specs()
    asyncio.run(render_icon_tile_specs(specs, img_dir))

    # Run note_engine pipeline (skipping its internal 1120x740 render by patching render_svg_specs!)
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
