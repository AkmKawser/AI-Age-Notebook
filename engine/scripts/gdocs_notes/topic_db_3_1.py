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

TAB_ID = "t.nrlv5aen8zu5"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

HEADING_TITLE = "3.1 Choosing the Right Database (SQL vs. NoSQL Families)"
TOPIC_CODE = "3.1"
SLUG = "db_3_1"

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
    "ACID",
    "Relational (SQL)",
    "Key-Value",
    "Document",
    "Wide-Column",
    "Graph",
    "Time-Series",
    "Vector",
    "Polyglot Persistence",
    "access patterns",
]


def ensure_pillar3_catalog():
    """Append Pillar 3 Catalog Table below existing user text in t.nrlv5aen8zu5 if no tables exist yet."""
    pre_path = SCRATCH / "db_pre_catalog.json"
    pre_path.write_text(ne.run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID}"), encoding="utf-8")
    doc = ne.load_json(pre_path)
    body = doc.get("body", doc).get("content", [])
    tables = [el for el in body if "table" in el]
    if tables:
        print(f"[Catalog] Found {len(tables)} existing table(s) in {TAB_ID}. Skipping catalog creation.", flush=True)
        return

    insert_at = body[-1]["endIndex"] - 1
    _, _, rows_data = HLD_PILLARS[2]
    cat_rows = [["#", "Topic", "Status", "What it covers in simple words"]] + [list(r) for r in rows_data]

    b = ne.BatchNoteBuilder()
    b.add_h2("Pillar 3 Catalog: Scaling Databases & Distributed Storage (9 Topics)")
    b.add_body([
        ("This tab holds detailed study notes for every topic in ", False),
        ("3. Scaling Databases & Distributed Storage", True),
        (". Each topic follows the 21-step plain-English standard. Click any ", False),
        ("Written", True),
        (" topic below to jump straight to its note.", False),
    ])
    b.add_table(cat_rows, [44.0, 210.0, 74.0, 370.0])

    ops_file = SCRATCH / "db_catalog_ops.json"
    ops_file.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"[Catalog] Inserting Pillar 3 catalog at index {insert_at}...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{ops_file}" --index {insert_at} --tab {TAB_ID}'), flush=True)

    post_path = SCRATCH / "db_post_catalog.json"
    post_path.write_text(ne.run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID}"), encoding="utf-8")
    doc2 = ne.load_json(post_path)
    body2 = doc2.get("body", doc2).get("content", [])
    style_ops = []
    for el in body2:
        if "paragraph" in el:
            st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
            if st == "HEADING_2" and "Pillar 3 Catalog" in ne.para_text(el):
                style_ops.append(ne.make_raw_para_style(el["startIndex"], el["endIndex"], shading_rgb=ne.H2_BG_RGB, border_left=ne.H2_BORDER))
    if style_ops:
        sf = SCRATCH / "db_catalog_style_ops.json"
        sf.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{sf}" --tab {TAB_ID}'), flush=True)


def build_db_selector_map_svg():
    """Rule 66 Visual Matrix: 6 Database Families mapped by Workload, Scale, and Examples."""
    w, h = 1024, 620
    parts = [
        f'<text x="{w/2}" y="42" text-anchor="middle" font-family=\'{FONT}\' font-size="24" font-weight="700" fill="#1E293B">'
        "Database Family Selector Map: Match Access Pattern to Engine</text>",
        f'<text x="{w/2}" y="70" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "Pick the simplest engine that fits your queries, consistency, and write-scale needs</text>",
    ]

    cards = [
        (46,  104, "#DBEAFE", "#1D4ED8", "1. Relational (SQL)", "PostgreSQL, MySQL, Spanner", "Strict ACID + Joins", "Default for orders, money, users."),
        (366, 104, "#DCFCE7", "#15803D", "2. Key-Value", "Redis, DynamoDB (KV)", "O(1) Lookup by Key", "Sessions, caches, rate-limit counters."),
        (686, 104, "#FEF3C7", "#B45309", "3. Document", "MongoDB, Firestore", "Flexible JSON Trees", "Product catalogs, CMS, user profiles."),
        (46,  364, "#CCFBF1", "#0F766E", "4. Wide-Column", "Cassandra, ScyllaDB, HBase", "Massive Write Scale", "Chat history, IoT logs, activity feeds."),
        (366, 364, "#F3E8FF", "#7E22CE", "5. Graph", "Neo4j, Amazon Neptune", "Multi-Hop Links", "Social graphs, fraud rings, routes."),
        (686, 364, "#FFE4E6", "#BE123C", "6. Time-Series & Vector", "TimescaleDB, pgvector, Pinecone", "Metrics & AI Search", "Server telemetry, RAG embeddings."),
    ]
    for cx, cy, bg, st, title, tools, power, fit in cards:
        parts.append(f'<rect x="{cx}" y="{cy}" width="292" height="224" rx="14" fill="{bg}" stroke="{st}" stroke-width="3.2"/>')
        parts.append(f'<rect x="{cx + 18}" y="{cy + 18}" width="256" height="38" rx="8" fill="{st}"/>')
        parts.append(f'<text x="{cx + 146}" y="{cy + 43}" text-anchor="middle" font-family=\'{FONT}\' font-size="17" font-weight="700" fill="#FFFFFF">{title}</text>')
        parts.append(f'<text x="{cx + 146}" y="{cy + 88}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#1E293B">{power}</text>')
        parts.append(f'<text x="{cx + 146}" y="{cy + 132}" text-anchor="middle" font-family=\'{FONT}\' font-size="14" font-weight="700" fill="{st}">{tools}</text>')
        parts.append(f'<text x="{cx + 146}" y="{cy + 184}" text-anchor="middle" font-family=\'{FONT}\' font-size="14" fill="#334155">{fit}</text>')

    return wrap_svg("\n".join(parts), w, h), w, h


def get_diagram_specs():
    """9 baseline Claude Icon-Tile PNGs + 1 Rule 66 Database Family Selector Map."""
    return [
        (
            "d01_concept.png",
            arch_fanout(
                ("globe", "blue", "App Workload", "Pick by access pattern"),
                [
                    ("database", "blue", "SQL (ACID + Joins)", "Orders, payments, users"),
                    ("key", "green", "KV / Document", "Sessions, carts, catalogs"),
                    ("grid", "purple", "Wide-Col / Graph / Vec", "Logs, social links, AI"),
                ],
                edge_labels=["Strict invariants", "Fast key / JSON", "Massive scale / hops"],
                problem=False,
            ),
        ),
        (
            "d01b_db_selector.png",
            build_db_selector_map_svg(),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("phone", "blue", "Shopper App", "Browses & buys"),
                    ("database", "amber", "Document DB", "Reads product JSON"),
                    ("key", "green", "Redis (KV)", "Reads fast cart"),
                    ("shield", "blue", "PostgreSQL (SQL)", "Commits ACID payment"),
                ],
                edge_labels=["Views item", "Checks cart", "Pays safely"],
                return_loop=("Order confirmed", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("warning", "crimson", "Wrong DB Choice", "1 tool forced on all jobs"),
                [
                    ("tangle", "crimson", "Graph in SQL", "6-table recursive JOINs"),
                    ("clock", "amber", "Logs in SQL", "B-Tree index write stall"),
                    ("shield_x", "crimson", "Money in NoSQL (AP)", "Lost ACID balance invariants"),
                ],
                edge_labels=["Slow 2s queries", "Disk thrashing", "Double-spend risk"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("book", "amber", "1 Giant Swiss Knife", "Tries to saw & weld"),
                ("clock", "crimson", "Slow & Awkward", "Wrong tool for heavy jobs"),
                ("grid", "green", "Workshop Toolbox", "Right tool per material"),
                ("shield", "blue", "Fast & Clean Build", "Ledger, index, sticky notes"),
                before_lbl="Forcing 1 tool onto every job slows you down",
                after_lbl="Pick SQL for ledgers, KV for sticky notes, Graph for maps",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "API Service", "Receives user action"),
                    ("database", "blue", "Primary SQL DB", "Commits ACID order"),
                    ("mail", "teal", "Outbox / CDC", "Publishes order event"),
                    ("database", "amber", "Search / Vector DB", "Updates catalog index"),
                ],
                [
                    ("shield", "green", "Zero Drift", "All stores stay in sync"),
                    ("monitor", "slate", "Fast Reads", "Each tier serves its best query"),
                ],
                step_labels=["Writes", "Streams", "Indexes", "Monitors", "Serves"],
                drop_col=3,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("database", "blue", "SQL (B+ Tree + WAL)", "Enforces locks & schema"),
                    ("key", "green", "KV (Hash Table)", "O(1) RAM / partition lookup"),
                    ("grid", "teal", "Wide-Col (LSM-Tree)", "Sequential disk appends"),
                    ("globe", "purple", "Graph (Adjacency List)", "Direct pointer hops"),
                ],
                edge_labels=["Compare engines", "Disk vs RAM", "Pointer vs scan"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Domain Model", "Order vs. Cart vs. Feed"),
                    ("database", "blue", "SQL Transaction", "BEGIN -> UPDATE -> COMMIT"),
                    ("key", "green", "Redis HSET", "Updates cart in <1 ms"),
                    ("shield", "teal", "Clean Separation", "Right engine per query"),
                ],
                edge_labels=["Routes query", "Enforces ACID", "Caches hot state"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "Query Benchmark", "Tests p99 at 10x rows"),
                    ("database", "teal", "Candidate DB", "Runs real access patterns"),
                    ("monitor", "amber", "Cost & Ops Audit", "Checks backup + failover"),
                    ("shield", "green", "Validated Fit", "Zero surprise bottlenecks"),
                ],
                edge_labels=["Loads 100M rows", "Measures p99", "Verifies recovery"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("database", "blue", "PostgreSQL Core", "Start simple on 1 engine"),
                [
                    ("tag", "green", "JSONB Columns", "Replaces simple Document DB"),
                    ("clock", "teal", "Timescale / Partition", "Handles time-series data"),
                    ("bot", "purple", "pgvector Extension", "Adds AI vector search"),
                ],
                edge_labels=["Flexible docs", "Time windows", "Embeddings without new DB"],
                problem=False,
            ),
        ),
    ]


def build_note():
    b = ne.BatchNoteBuilder()
    b.add_h1(HEADING_TITLE)

    # 1. The concept in detail (Rule 65 deep conceptual + Rule 66 selector map + walkthrough)
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Why this matters so much:", True),
        (" Picking the wrong database is one of the hardest mistakes to undo in a live system. Once terabytes of production data are stored inside the wrong engine, migrating later takes months of risky dual-writing. Every database is built around a specific on-disk data structure and consistency model—so understanding the major database families lets you match your ", False),
        ("access patterns", True),
        (" to the right engine from day one [1][2].", False),
    ])
    b.add_body([
        ("First, ", True),
        ("Relational (SQL)", True),
        (" Databases (Tables, Joins, and ", True),
        ("ACID", True),
        (" Guarantees):", True),
        (" Relational databases (like PostgreSQL and MySQL) store data in fixed rows and columns linked by foreign keys, usually backed by B+ Tree indexes on disk [1]. Their superpower is ", False),
        ("ACID", True),
        (" transactions—all-or-nothing updates across multiple rows and tables—plus flexible ad-hoc SQL queries and joins. Their trade-off is that enforcing strict schemas and cross-node transactions makes horizontal sharding harder once a single primary node hits its write ceiling [1][2].", False),
    ])
    b.add_body([
        ("Second, ", True),
        ("The Four Classic NoSQL Families (", True),
        ("Key-Value", True),
        (", ", True),
        ("Document", True),
        (", ", True),
        ("Wide-Column", True),
        (", ", True),
        ("Graph", True),
        ("):", True),
        (" NoSQL databases drop arbitrary joins and rigid schemas to unlock massive scale or specialized speed [1][3]. ", False),
        ("Key-Value", True),
        (" stores (Redis, DynamoDB) act like giant distributed hash maps—ultra-fast O(1) reads/writes when you know the exact key. ", False),
        ("Document", True),
        (" stores (MongoDB, Firestore) group nested JSON objects together so one read fetches a whole item without joins. ", False),
        ("Wide-Column", True),
        (" stores (Cassandra, ScyllaDB) write sequentially via LSM-Trees and partition sparse rows across hundreds of nodes for huge write throughput. ", False),
        ("Graph", True),
        (" databases (Neo4j) store direct pointers between connected entities so 5-hop relationship traversals stay fast instead of exploding into slow SQL joins [1][3].", False),
    ])
    b.add_body([
        ("Third, ", True),
        ("Modern Specialized Families (", True),
        ("Time-Series", True),
        (" and ", True),
        ("Vector", True),
        (" Databases):", True),
        (" ", False),
        ("Time-Series", True),
        (" engines (TimescaleDB, InfluxDB) optimize for append-only timestamped metrics—compressing repeating numbers 10x and dropping expired time partitions instantly. ", False),
        ("Vector", True),
        (" databases (pgvector, Pinecone, Milvus) store high-dimensional AI embeddings and use approximate nearest-neighbor indexes (like HNSW) to find 'semantically similar' items in milliseconds [4].", False),
    ])
    b.add_body([
        ("Fourth, ", True),
        ("Polyglot Persistence", True),
        (" (Using Multiple Engines Wisely):", True),
        (" Large systems rarely force every feature into one database; instead they practice ", False),
        ("Polyglot Persistence", True),
        ("—putting money in SQL, sessions in Key-Value, and search in Elasticsearch—while keeping the total number of engines small enough that engineers can still back up, monitor, and operate them safely [1][2].", False),
    ])
    b.add_body([
        ("What this is NOT:", True),
        (" Choosing NoSQL does NOT mean 'SQL is slow or outdated'. Modern PostgreSQL handles millions of rows, JSONB documents, and vector extensions cleanly; you only add a specialized NoSQL engine when your specific write scale, latency, or data shape clearly outgrows SQL.", False),
    ])
    b.add_diagram(1, "Matching access patterns to database families: SQL for ACID, KV/Document for fast objects, Wide-Column/Graph/Vector for specialized scale.")
    b.add_diagram(2, "Database Family Selector Map: all 6 major database families with their superpowers, tools, and best-fit workloads.")
    b.add_body([("How to read this graph (Beginner to Advanced):", True)])
    b.add_body([
        ("First (Beginner — The Six Colored Cards):", True),
        (" Each card represents one database family. Read the top banner for the family name, the bold line for its main superpower (like 'Strict ACID + Joins' or 'O(1) Lookup by Key'), and the bottom line for where beginners use it.", False),
    ])
    b.add_body([
        ("Second (Intermediate — Top Row vs. Bottom Row):", True),
        (" The top row covers 90% of everyday web apps: start with ", False),
        ("Relational (SQL)", True),
        (" as your default, add ", False),
        ("Key-Value", True),
        (" (Redis) for hot caches/sessions, or pick ", False),
        ("Document", True),
        (" when items are self-contained JSON trees. Move to the bottom row only when you hit specialized workloads: massive append writes (", False),
        ("Wide-Column", True),
        ("), deep social/fraud links (", False),
        ("Graph", True),
        ("), or telemetry/AI search (", False),
        ("Time-Series & Vector", True),
        (") [1][4].", False),
    ])
    b.add_body([
        ("Third (Advanced — Consolidation vs. Sprawl):", True),
        (" Notice PostgreSQL appears in card 1 and ", False),
        ("pgvector", True),
        (" / TimescaleDB appear in card 6. Senior architects avoid unnecessary database sprawl—extending one rock-solid SQL cluster until traffic genuinely forces a dedicated distributed NoSQL store [2].", False),
    ])
    b.add_callout("Key idea:", "Start with Relational (SQL) for strict ACID truth and flexible queries; add Key-Value, Document, Wide-Column, Graph, Time-Series, or Vector engines only when your concrete access patterns demand them.")

    # 2. Real-world example (Diagram -> IMG_03)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("Schema", True),
        (" = the fixed column blueprint a SQL table enforces before saving data. ", False),
        ("Join", True),
        (" = combining rows from two tables (e.g., Users + Orders) during a query. ", False),
        ("Embedding", True),
        (" = a list of numbers representing the meaning of text or an image for AI search.", False),
    ])
    b.add_body([
        ("Think of an online store like Amazon or Shopify. Let us walk through one shopper's journey across three different databases:", False),
    ])
    b.add_bullets([
        [("Step 1:", True), (" You open a sneaker page; the product catalog service fetches the nested shoe sizes, colors, and specs from a ", False), ("Document", True), (" store (MongoDB) in one read.", False)],
        [("Step 2:", True), (" You tap 'Add to Cart'; your temporary cart saves into a ", False), ("Key-Value", True), (" store (Redis) in under 1 millisecond.", False)],
        [("Step 3:", True), (" You tap 'Pay Now'; the order and inventory deduction run inside an ", False), ("ACID", True), (" transaction in ", False), ("Relational (SQL)", True), (" (PostgreSQL) so two buyers never buy the last pair.", False)],
        [("Step 4:", True), (" Your receipt appears immediately, and an async event updates your analytics and recommendations.", False)],
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" If you stored high-churn shopping carts in SQL, millions of temporary cart clicks would bloat your main transactional database; conversely, if you stored final payments in an AP Key-Value store without transactions, money and stock counts could drift out of sync. ", False),
        ("What changes with it:", True),
        (" Real platforms like Amazon, Uber, and Shopify use ", False),
        ("Polyglot Persistence", True),
        ("—keeping financial ledgers in SQL/NewSQL, hot carts in Redis/DynamoDB, and catalog search in specialized indexes [1][2].", False),
    ])
    b.add_body([("What to notice:", True)])
    b.add_bullets([
        [("First,", True), (" each database owns the exact slice of data matching its strength.", False)],
        [("Second,", True), (" money and inventory always stay in an ", False), ("ACID", True), (" store.", False)],
        [("Third,", True), (" temporary high-speed state (carts, sessions) lives in fast Key-Value memory.", False)],
    ])
    b.add_diagram(3, "E-commerce Polyglot Persistence: Document DB for catalog, Redis KV for cart, and PostgreSQL SQL for ACID checkout.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("Choosing the right database is one of the first major decisions in ", False),
        ("High-Level Design (HLD)", True),
        (", right after estimating QPS and storage size.", False),
    ])
    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does DB Selection Live Here?"],
            ["Requirements & SLA", "Define data size, read/write ratio, consistency, and query patterns.", "Inputs to the choice"],
            ["High-Level Design (HLD)", "Pick SQL vs. NoSQL families and plan replication/sharding boundaries.", "YES — Core Storage HLD"],
            ["Application Architecture", "Design Outbox/CDC sync between primary DB and search/cache tiers.", "Keeps polyglot DBs in sync"],
            ["Low-Level Design (LLD)", "Write table schemas, partition keys, and repository queries.", "Implements the data model"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Four foundational terms make every database comparison crystal clear:", False),
    ])
    b.add_bullets([
        [("OLTP vs. OLAP:", True), (" OLTP handles fast live user transactions (checkout, login); OLAP runs heavy analytics scans over millions of historical rows [1].", False)],
        [("Structured vs. Unstructured Data:", True), (" Structured fits neatly into fixed SQL tables; semi-structured (JSON) has varying fields per item; unstructured (videos/PDFs) belongs in Object Storage (S3).", False)],
        [("Read-Heavy vs. Write-Heavy:", True), (" Read-heavy apps (news feeds, catalogs) love caches and replicas; write-heavy apps (IoT logs, metrics) favor LSM-tree Wide-Column or Time-Series engines [1].", False)],
        [("Schema-on-Write vs. Schema-on-Read:", True), (" SQL checks column types when you save; Document DBs let you save flexible JSON and validate when your code reads it.", False)],
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("Databases evolved from 1970s relational theory to 2000s NoSQL scale, and now modern NewSQL and Vector engines [1][2].", False),
    ])
    b.add_table(
        [
            ["Era / Year", "Milestone", "Who / Where"],
            ["1970", "Invented the Relational Model (SQL tables & normalization).", "Edgar F. Codd (IBM) [1]"],
            ["2006–2009", "Bigtable, Dynamo, and MongoDB launched the NoSQL wave for web scale.", "Google, Amazon, 10gen [1][3]"],
            ["2012–2017", "Google Spanner & CockroachDB blended SQL ACID with horizontal scale (NewSQL).", "Google / Modern Cloud [2]"],
            ["2023–Present", "Vector DBs & pgvector surged to power AI embeddings and RAG search.", "AI / Vector DB Ecosystem [4]"],
        ],
        [105.0, 353.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Exact release dates vary slightly across early internal papers vs. public cloud launches, while Codd (1970) and Kleppmann (2017) [1] are canonical.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("Each database family is named after the shape in which it stores your data.", False),
    ])
    b.add_table(
        [
            ["Family Name", "Why It Is Called That", "Quick Visual"],
            ["Relational (SQL)", "Tables relate to each other via foreign keys.", "Users table <-> Orders table."],
            ["NoSQL", "Originally 'Not Only SQL' — non-relational engines.", "Key-Value, Document, Wide-Column, Graph."],
            ["Wide-Column", "Each row can have thousands of dynamic, sparse columns.", "Cassandra partition + clustering keys."],
            ["Vector DB", "Stores data as mathematical vectors (arrays of floats).", "[0.12, -0.84, 0.45, ...] for AI meaning."],
        ],
        [155.0, 303.0, 240.0],
    )
    b.add_callout("Caution:", "Do not assume 'NoSQL' means 'no schema ever'. In production, even Document databases still enforce application-level schemas (like JSON Schema or Mongoose) so bad data does not corrupt your app.")

    # 7. The problem it solves (Diagram -> IMG_04)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("Forcing one database to handle every workload creates painful bottlenecks [1][2]. Storing a 5-hop social friend graph in SQL forces slow recursive JOINs; writing 100,000 IoT sensor ticks per second into a single B-Tree SQL table thrashes disk; and putting bank transfers into an eventually consistent AP store risks losing money. Knowing the six families lets you avoid square-peg-in-round-hole failures.", False),
    ])
    b.add_diagram(4, "Why one database fails all jobs: recursive SQL joins, B-Tree write stalls, and missing ACID invariants.")

    # 8. Real-life analogy (Diagram -> IMG_05)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Imagine building a house using only a giant Swiss Army knife—technically it has a tiny saw and screwdriver, but cutting beams with it takes all day. A real carpenter keeps a toolbox: a ledger book for strict receipts (", False),
        ("SQL", True),
        ("), sticky notes on the fridge for instant reminders (", False),
        ("Key-Value", True),
        ("), labeled file folders for project specs (", False),
        ("Document", True),
        ("), and a pinboard with yarn connecting clues (", False),
        ("Graph", True),
        (").", False),
    ])
    b.add_diagram(5, "Toolbox analogy: use the right storage shape for each job instead of forcing one tool onto everything.")
    b.add_callout("Where the analogy breaks:", "Physical tools sit quietly in a box at zero cost, whereas every extra database engine in production requires backups, monitoring, upgrades, and on-call expertise.")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("Use this quick map in interviews and real projects to pick the right store [1][3][4]:", False),
    ])
    b.add_table(
        [
            ["Workload", "Recommended Family", "Real Databases"],
            ["Payments, Bookings, User Accounts", "Relational (SQL) / NewSQL", "PostgreSQL, MySQL, Google Spanner, CockroachDB"],
            ["Hot Cache, Sessions, Rate Limits", "Key-Value", "Redis, Memcached, Amazon DynamoDB"],
            ["CMS, Product Catalogs, Mobile State", "Document", "MongoDB, Firebase Firestore"],
            ["IoT Logs, Chat History, Metrics", "Wide-Column / Time-Series", "Cassandra, ScyllaDB, TimescaleDB"],
            ["Social Friends, Fraud Rings, AI RAG", "Graph / Vector", "Neo4j, pgvector, Pinecone, Milvus"],
        ],
        [195.0, 175.0, 328.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("Five questions determine which database family fits your system [1][2]:", False),
    ])
    b.add_table(
        [
            ["Decision Axis", "What to Ask", "How It Points Your Choice"],
            ["Data Shape", "Tables, nested JSON, key->blob, or connected nodes?", "SQL vs. Document vs. KV vs. Graph."],
            ["Consistency Need", "Must every read see the latest write (ACID)?", "SQL / NewSQL vs. AP NoSQL."],
            ["Read vs. Write Ratio", "100x reads, or 100K writes/sec?", "B+ Tree + Cache vs. LSM Wide-Column."],
            ["Query Flexibility", "Unknown ad-hoc filters/joins, or known key lookups?", "SQL vs. KV / Wide-Column."],
            ["Data Volume & Sharding", "Fits on 1–2 TB node, or 50+ TB global?", "Single SQL + replicas vs. sharded NoSQL/NewSQL."],
        ],
        [165.0, 263.0, 270.0],
    )

    # 11. How the parts cooperate (Diagram -> IMG_06)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("When a system uses ", False),
        ("Polyglot Persistence", True),
        (", how do two databases stay in sync without losing writes? ", False),
        ("First,", True),
        (" the API writes the source of truth into the primary SQL database inside an ", False),
        ("ACID", True),
        (" transaction (plus an Outbox row). ", False),
        ("Second,", True),
        (" a Change Data Capture (CDC) stream reads the write-ahead log and updates downstream Search or Vector databases asynchronously. ", False),
        ("Third,", True),
        (" both stores stay consistent without fragile dual-writes.", False),
    ])
    b.add_diagram(6, "Keeping Polyglot DBs in sync: primary SQL commits ACID truth, Outbox/CDC streams updates to Search/Vector DBs.")

    # 12. What happens inside the tools (Diagram -> IMG_07)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Under the hood, each family's speed comes from how it organizes bytes in RAM and on disk [1][3]: ", False),
        ("SQL", True),
        (" uses B+ Trees and a Write-Ahead Log (WAL) for fast indexed reads and crash-safe transactions; ", False),
        ("Key-Value", True),
        (" hashes keys directly to RAM slots or shard partitions; ", False),
        ("Wide-Column", True),
        (" appends writes sequentially into LSM-Tree MemTables + SSTables for blistering write speed; and ", False),
        ("Graph", True),
        (" stores direct memory/disk pointers (index-free adjacency) so hops never scan full tables.", False),
    ])
    b.add_diagram(7, "Storage internals: B+ Trees for SQL, hash slots for KV, LSM-Trees for Wide-Column, and direct pointers for Graph.")

    # 13. See it in code (Diagram -> IMG_08)
    b.add_h2("13. See it in code")
    b.add_body([
        ("Look how cleanly two different access patterns map to SQL vs. Key-Value in Python:", False),
    ])
    b.add_code([
        "# 1. Strict ACID Checkout in PostgreSQL (SQL)",
        "with pg_conn.transaction():",
        "    pg_conn.execute('UPDATE inventory SET qty = qty - 1 WHERE sku = %s AND qty > 0', (sku,))",
        "    pg_conn.execute('INSERT INTO orders (user_id, sku) VALUES (%s, %s)', (uid, sku))",
        "",
        "# 2. Fast Ephemeral Cart in Redis (Key-Value)",
        "redis_client.hset(f'cart:{uid}', sku, 1)",
        "redis_client.expire(f'cart:{uid}', 86400)  # Auto-clean after 24h",
    ])
    b.add_bullets([
        [("Lines 2–4:", True), (" SQL wraps inventory + order creation in one atomic ", False), ("ACID", True), (" transaction—either both succeed or both roll back.", False)],
        [("Lines 7–8:", True), (" Redis Key-Value updates the temporary shopping cart in RAM in <1 ms with an automatic 24-hour expiration.", False)],
    ])
    b.add_diagram(8, "Code trace: SQL protects money/stock atomically, while Redis KV handles ultra-fast temporary carts.")

    # 14. Error handling and testing (Diagram -> IMG_09)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Before committing to a database choice, benchmark it with realistic production data sizes [1][2]. ", False),
        ("First,", True),
        (" load 10x your expected Day-1 row count and measure p99 query latency—many queries look fast on 1,000 rows and collapse at 100 million rows. ", False),
        ("Second,", True),
        (" test backup restoration and node failover drills so you know your Recovery Time Objective (RTO) works in real life.", False),
    ])
    b.add_diagram(9, "Database validation: benchmark p99 at 10x data volume and test failover recovery before launch.")

    # 15. Going deeper (Diagram -> IMG_10)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Senior engineers avoid premature ", False),
        ("Polyglot Persistence", True),
        (" sprawl [2]. A single well-tuned PostgreSQL cluster already gives you ", False),
        ("JSONB", True),
        (" for flexible documents, table partitioning / TimescaleDB for time-series metrics, and ", False),
        ("pgvector", True),
        (" for AI embeddings—meaning you can ship fast on ONE battle-tested database and split out specialized stores only when scale truly demands it.", False),
    ])
    b.add_diagram(10, "Keep it simple first: PostgreSQL handles relational tables, JSONB documents, time-series, and pgvector AI search.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Watch out for these four common database selection traps:", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Hurts", "Better Approach"],
            ["Picking NoSQL 'because web scale'", "Gives up ACID joins and forces painful app-level joins later.", "Default to SQL (Postgres/MySQL) unless you have a concrete bottleneck."],
            ["Running 5 databases on Day 1", "Multiplies DevOps, backups, and partial-failure sync bugs.", "Start with 1–2 engines (e.g., Postgres + Redis)."],
            ["Using Wide-Column for ad-hoc filters", "Cassandra requires knowing your exact query keys up front.", "Model partition keys strictly around known queries—or use SQL."],
            ["Storing 50 MB blobs/videos inside SQL", "Bloats backups and kills buffer-pool RAM cache.", "Store files in S3 Object Storage and save only the URL in DB."],
        ],
        [185.0, 263.0, 250.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("How these database families relate to broader storage systems:", False),
    ])
    b.add_table(
        [
            ["System", "Role", "Difference From Operational DBs"],
            ["Data Warehouse (BigQuery / Snowflake)", "Columnar OLAP analytics.", "Optimized for huge analytical scans, not 5 ms user clicks [1]."],
            ["Search Engine (Elasticsearch)", "Inverted-index full-text search.", "Great for fuzzy text & facets; not a primary source of truth."],
            ["Object Storage (Amazon S3)", "Immutable file/blob storage.", "Cheap, infinite durability for images/videos, not row queries."],
            ["NewSQL (Spanner / CockroachDB)", "Distributed SQL with ACID.", "Combines SQL transactions with horizontal multi-node sharding [2]."],
        ],
        [205.0, 193.0, 300.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Compare the top families side by side:", False),
    ])
    b.add_table(
        [
            ["Family", "Strength", "Main Trade-Off", "Typical Scale Limit"],
            ["Relational (SQL)", "ACID, joins, rich queries.", "Harder horizontal write sharding.", "Very high with read replicas / NewSQL."],
            ["Key-Value", "Sub-ms O(1) speed, trivial sharding.", "No complex queries or joins.", "Virtually unlimited horizontal scale."],
            ["Document", "Flexible schema, fast nested reads.", "Cross-document joins are slow.", "Horizontal sharding built in."],
            ["Wide-Column", "Huge write throughput, always up.", "Eventual consistency; rigid query keys.", "Petabyte / global multi-region."],
        ],
        [140.0, 185.0, 193.0, 180.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("Expect these follow-ups whenever you pick a database on a whiteboard:", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["Why would you choose PostgreSQL over MongoDB (or vice versa)?", "Pick PostgreSQL when data is relational, needs multi-row ACID transactions, or has evolving ad-hoc queries. Pick MongoDB when objects are self-contained JSON trees with varying fields and you need easy horizontal sharding [1]."],
            ["When does a Graph DB beat SQL?", "When queries traverse 3+ relationship hops (like friends-of-friends or fraud rings), where SQL joins multiply latency exponentially."],
            ["Why not store product images directly inside PostgreSQL?", "Large binary files bloat DB backups and evict hot index pages from RAM; store them in S3 and keep only the URL in SQL."],
            ["What is Polyglot Persistence, and what is its biggest risk?", "Using different DBs for different workloads (e.g., SQL + Redis + Elasticsearch). The risk is keeping them synchronized and operating multiple systems—solved via Outbox + CDC."],
        ],
        [248.0, 450.0],
    )

    # 20. Check yourself (Table)
    b.add_h2("20. Check yourself")
    b.add_body([
        ("Test your understanding before moving to storage engine internals:", False),
    ])
    b.add_table(
        [
            ["Self-Test Question", "Answer"],
            ["1. Which database family is best for financial ledgers and ticket inventory?", "Relational (SQL) or NewSQL, because of strict ACID transactions."],
            ["2. Why do Wide-Column stores like Cassandra handle massive write bursts so well?", "They append writes sequentially to LSM-Trees and shard partitions cleanly across nodes without a single write leader."],
            ["3. What kind of database powers AI semantic similarity search (RAG)?", "A Vector Database (like pgvector, Pinecone, or Milvus) using HNSW nearest-neighbor indexes [4]."],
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
            ["[1]", "Martin Kleppmann, Designing Data-Intensive Applications (O'Reilly, 2017), Chapters 2 & 3", "Relational vs. Document vs. Graph data models, OLTP vs. OLAP, and storage engines."],
            ["[2]", "Alex Xu, System Design Interview — An Insider's Guide (Vol. 1 & 2)", "Practical SQL vs. NoSQL selection, polyglot persistence, and database scaling."],
            ["[3]", "Pramod J. Sadalage & Martin Fowler, NoSQL Distilled (Addison-Wesley, 2012)", "The four NoSQL families, aggregate-oriented data, and Polyglot Persistence."],
            ["[4]", "pgvector & Pinecone Technical Guides, 'Hierarchical Navigable Small World (HNSW) & Vector Search'", "High-dimensional embeddings and approximate nearest-neighbor indexing."],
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
    ensure_pillar3_catalog()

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
