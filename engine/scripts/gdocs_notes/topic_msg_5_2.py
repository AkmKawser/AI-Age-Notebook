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

TAB_ID = "t.p30lrnph23z8"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

HEADING_TITLE = "5.2 Kafka Internals (Partitions, Consumer Groups, Zero-Copy)"
TOPIC_CODE = "5.2"
SLUG = "msg_5_2"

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
    "Partition",
    "Offset",
    "Consumer Group",
    "Zero-Copy",
    "sendfile()",
    "OS Page Cache",
    "sequential disk I/O",
    "In-Sync Replicas (ISR)",
    "acks=all",
    "rebalance",
]


def ensure_pillar5_catalog():
    """Insert Pillar 5 H1 + Catalog Table at the top of t.p30lrnph23z8 if no tables exist yet."""
    pre_path = SCRATCH / "msg_pre_catalog.json"
    pre_path.write_text(ne.run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID}"), encoding="utf-8")
    doc = ne.load_json(pre_path)
    body = doc.get("body", doc).get("content", [])
    tables = [el for el in body if "table" in el]
    if tables:
        print(f"[Catalog] Found {len(tables)} existing table(s) in {TAB_ID}. Skipping catalog creation.", flush=True)
        return

    insert_at = body[-1]["endIndex"] - 1
    _, _, rows_data = HLD_PILLARS[4]
    cat_rows = [["#", "Topic", "Status", "What it covers in simple words"]] + [list(r) for r in rows_data]

    b = ne.BatchNoteBuilder()
    b.add_h1("5. Messaging, Queues & Stream Processing")
    b.add_h2("Pillar 5 Catalog: Messaging, Queues & Stream Processing (7 Topics)")
    b.add_body([
        ("This tab holds detailed study notes for every topic in ", False),
        ("5. Messaging, Queues & Stream Processing", True),
        (". Each topic follows the 21-step long-form plain-English standard. Click any ", False),
        ("Written", True),
        (" topic below to jump straight to its note.", False),
    ])
    b.add_table(cat_rows, [44.0, 210.0, 74.0, 370.0])

    ops_file = SCRATCH / "msg_catalog_ops.json"
    ops_file.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"[Catalog] Inserting Pillar 5 catalog at index {insert_at}...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{ops_file}" --index {insert_at} --tab {TAB_ID}'), flush=True)

    post_path = SCRATCH / "msg_post_catalog.json"
    post_path.write_text(ne.run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID}"), encoding="utf-8")
    doc2 = ne.load_json(post_path)
    body2 = doc2.get("body", doc2).get("content", [])
    style_ops = []
    for el in body2:
        if "paragraph" not in el:
            continue
        st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        txt = ne.para_text(el).strip()
        if st == "HEADING_1" and txt == "5. Messaging, Queues & Stream Processing":
            style_ops.append(ne.make_raw_para_style(el["startIndex"], el["endIndex"], shading_rgb=ne.NAVY_RGB))
        elif st == "HEADING_2" and "Pillar 5 Catalog" in txt:
            style_ops.append(ne.make_raw_para_style(el["startIndex"], el["endIndex"], shading_rgb=ne.H2_BG_RGB, border_left=ne.H2_BORDER))
    if style_ops:
        sf = SCRATCH / "msg_catalog_style_ops.json"
        sf.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{sf}" --tab {TAB_ID}'), flush=True)


def build_zerocopy_chart_svg():
    """Rule 66 Quantitative Comparison: Traditional 4-Copy I/O vs. Kafka Zero-Copy (sendfile) + Sequential Disk."""
    w, h = 1024, 580
    bars = [
        ("Kafka Zero-Copy (sendfile + Page Cache)", "2 DMA copies, 0 CPU copies, 2 switches", 630, "#15803D", "Millions msg/sec (NIC Speed)"),
        ("Traditional Broker (read + write)", "4 data copies, 4 context switches", 210, "#B45309", "~3x Slower (CPU & RAM Bound)"),
        ("Random Disk Seeking (Classic DB/Queue)", "B-Tree / random head seeks", 55, "#BE123C", "100x+ Slower on HDD"),
    ]
    parts = [
        f'<text x="{w/2}" y="44" text-anchor="middle" font-family=\'{FONT}\' font-size="24" font-weight="700" fill="#1E293B">'
        "Why Kafka Is So Fast: Zero-Copy & Sequential Disk I/O</text>",
        f'<text x="{w/2}" y="72" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "Relative throughput comparing OS sendfile() + sequential append vs. traditional user-space copying</text>",
    ]
    x0, y_start, row_h = 335, 140, 120
    for i, (label, sub, bw, col, mult) in enumerate(bars):
        cy = y_start + i * row_h
        parts.append(f'<text x="{x0 - 16}" y="{cy + 22}" text-anchor="end" font-family=\'{FONT}\' font-size="17" font-weight="700" fill="#1E293B">{label}</text>')
        parts.append(f'<text x="{x0 - 16}" y="{cy + 44}" text-anchor="end" font-family=\'{FONT}\' font-size="14" fill="#475569">{sub}</text>')
        parts.append(f'<rect x="{x0}" y="{cy + 4}" width="{bw}" height="44" rx="8" fill="{col}"/>')
        parts.append(f'<text x="{x0 + bw + 14}" y="{cy + 32}" font-family=\'{FONT}\' font-size="15" font-weight="700" fill="{col}">{mult}</text>')
    return wrap_svg("\n".join(parts), w, h), w, h


def get_diagram_specs():
    """9 baseline Claude Icon-Tile PNGs + 1 Rule 66 Zero-Copy Throughput Chart."""
    return [
        (
            "d01_concept.png",
            arch_fanout(
                ("mail", "blue", "Topic: orders", "Split into 3 Partitions"),
                [
                    ("database", "green", "Partition 0 (P0)", "Append-only [0, 1, 2...]"),
                    ("database", "teal", "Partition 1 (P1)", "Append-only [0, 1, 2...]"),
                    ("server", "purple", "Consumer Group A", "1 consumer per partition"),
                ],
                edge_labels=["hash(key) % 3", "hash(key) % 3", "Reads via sendfile()"],
                problem=False,
            ),
        ),
        (
            "d01b_zerocopy_io.png",
            build_zerocopy_chart_svg(),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("phone", "blue", "Ride App Event", "driver_99 GPS ping"),
                    ("globe", "teal", "Kafka Producer", "Hashes driver_99 -> P2"),
                    ("database", "amber", "Broker Partition 2", "Appends to Page Cache"),
                    ("server", "green", "2 Consumer Groups", "Pricing + Map read same P2"),
                ],
                edge_labels=["Every 3s", "Sequential write", "Independent offsets"],
                return_loop=("Zero interference between teams", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("warning", "crimson", "Classic Queue Trap", "Deletes msg on read + 4x copy"),
                [
                    ("shield_x", "crimson", "Only 1 Team Reads", "Analytics & Billing fight"),
                    ("clock", "crimson", "CPU Copy Overhead", "Disk -> Kernel -> App -> NIC"),
                    ("tangle", "amber", "No Replay History", "Buggy deploy loses events"),
                ],
                edge_labels=["Message popped", "4 memory copies", "Cannot rewind offset"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("mail", "amber", "Paper Sticky Note", "Thrown away after 1 person reads"),
                ("clock", "crimson", "Slow Re-Typing", "Clerk copies note 4 times"),
                ("book", "green", "Numbered Ledger Book", "Pages stay for 7 days (Offsets)"),
                ("shield", "blue", "Photocopy Chute", "Slides straight to desk (Zero-Copy)"),
                before_lbl="Classic queue: 1 reader deletes note; slow copying",
                after_lbl="Kafka log: numbered pages let many teams read at wire speed",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "Producer App", "Batches 500 events"),
                    ("server", "teal", "Partition Leader", "Writes local log + Cache"),
                    ("database", "purple", "2 ISR Followers", "Replicate & ACK leader"),
                    ("server", "green", "Consumer Group", "Pulls from offset 410"),
                ],
                [
                    ("shield", "green", "Commits Offset 411", "Saves progress to __consumer_offsets"),
                    ("monitor", "slate", "Zero Data Loss", "acks=all confirmed"),
                ],
                step_labels=["Produces", "Replicates", "Serves", "Commits", "Tracks"],
                drop_col=3,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("database", "blue", "Disk Segment (.log)", "Append-only sequential bytes"),
                    ("server", "teal", "OS Page Cache (RAM)", "Hot segments stay in kernel"),
                    ("globe", "green", "sendfile() Syscall", "DMA directly Cache -> NIC"),
                    ("shield", "purple", "NIC Socket Buffer", "Zero user-space CPU copies"),
                ],
                edge_labels=["Sequential write", "Kernel-only path", "DMA wire transfer"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Producer Config", "acks='all', key=user_id"),
                    ("database", "teal", "Topic: orders (P=3)", "Routes key -> Partition 1"),
                    ("server", "green", "Consumer Group", "auto_offset_reset='earliest'"),
                    ("shield", "purple", "Manual Commit", "commit() only after DB save"),
                ],
                edge_labels=["Guarantees order", "Polls batch", "At-least-once safe"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "Kill 1 Broker", "Tests Leader election"),
                    ("database", "teal", "ISR Takes Over", "Follower becomes Leader"),
                    ("warning", "amber", "Consumer Lag Spike", "Triggers cooperative rebalance"),
                    ("shield", "green", "Zero Lost Offsets", "Verified acks=all + min.isr=2"),
                ],
                edge_labels=["Chaos fault", "Auto-failover", "Audits every offset"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("globe", "blue", "Consumer Rebalance", "Pod #4 joins Group"),
                [
                    ("shield", "green", "Cooperative Sticky", "Moves only 1 partition, no pause"),
                    ("clock", "amber", "Consumer Lag Metric", "Offsets behind = alert signal"),
                    ("key", "purple", "Log Compaction", "Keeps latest value per key forever"),
                ],
                edge_labels=["Zero stop-the-world", "Triggers autoscaler", "Acts like changelog DB"],
                problem=False,
            ),
        ),
    ]


def build_note():
    b = ne.BatchNoteBuilder()
    b.add_h1(HEADING_TITLE)

    # 1. The concept in detail (Rule 65 + Rule 68 long-form + Rule 66 graph + walkthrough)
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Why this matters so much:", True),
        (" Traditional message queues slow down when millions of events arrive per second, and they delete each message the moment one worker reads it. Apache Kafka powers real-time pipelines at LinkedIn, Uber, Netflix, and banks because three internal mechanisms—", False),
        ("Partition", True),
        ("ed commit logs, ", False),
        ("Consumer Group", True),
        ("s, and ", False),
        ("Zero-Copy", True),
        (" disk-to-network streaming—let it move millions of messages per second on ordinary disks without losing data [1][2].", False),
    ])
    b.add_body([
        ("First, ", True),
        ("Append-Only ", True),
        ("Partition", True),
        ("ed Commit Logs and ", True),
        ("Offset", True),
        ("s:", True),
        (" A Kafka topic (like `orders`) is not a single queue—it is split into multiple numbered ", False),
        ("Partition", True),
        ("s (`P0`, `P1`, `P2`) spread across different broker servers [1][2]. Each partition is a strict, append-only log file on disk: new messages are always added to the very end and assigned a sequential integer ", False),
        ("Offset", True),
        (" (`0, 1, 2, 3...`). Unlike a classic queue, reading a message does NOT delete it! Messages stay on disk for a configured retention window (for example, 7 days), allowing consumers to rewind and replay history anytime. In other words, a Kafka partition behaves like a numbered, append-only diary rather than a disappearing sticky-note pile.", False),
    ])
    b.add_body([
        ("Second, ", True),
        ("Partition Keys and Parallel Ordering:", True),
        (" When a producer sends an event, it can attach a key (such as `user_42`). Kafka hashes the key (`hash(key) % num_partitions`) so every single event for `user_42` always lands in the exact same partition in strict chronological order, while different users spread evenly across all partitions for parallel speed [1][2]. If no key is provided, Kafka batches and distributes messages round-robin for maximum throughput.", False),
    ])
    b.add_body([
        ("Third, ", True),
        ("Consumer Group", True),
        ("s (Combining Queues and Pub/Sub in One Design):", True),
        (" Every reading application joins a named ", False),
        ("Consumer Group", True),
        (" (such as `billing-workers` or `analytics-workers`). Inside ONE Consumer Group, Kafka guarantees that each partition is read by at most one consumer instance at a time—preventing duplicate work and scaling horizontally up to `P` consumers [1][2]. Meanwhile, across DIFFERENT Consumer Groups, every group maintains its own independent ", False),
        ("Offset", True),
        (" pointer—so `billing-workers` and `analytics-workers` can read the exact same events at completely different speeds without slowing each other down!", False),
    ])
    b.add_body([
        ("Fourth, ", True),
        ("Zero-Copy", True),
        (" (", True),
        ("sendfile()", True),
        (") and ", True),
        ("Sequential Disk I/O", True),
        (":", True),
        (" Beginners often wonder how a disk-backed system like Kafka runs as fast as RAM. Two OS tricks explain it [1][3]. First, appending to the end of a file is ", False),
        ("sequential disk I/O", True),
        (", which is orders of magnitude faster than random disk seeks and goes straight into the ", False),
        ("OS Page Cache", True),
        (" (kernel RAM). Second, when a consumer reads, a traditional server copies data 4 times (Disk -> Kernel -> App RAM -> Kernel Socket -> NIC). Kafka calls Linux's ", False),
        ("sendfile()", True),
        (" ", False),
        ("Zero-Copy", True),
        (" syscall, which streams bytes straight from the OS Page Cache to the network card via DMA—zero CPU copies and zero user-space overhead [1][3].", False),
    ])
    b.add_body([
        ("Fifth, ", True),
        ("Replication and ", True),
        ("In-Sync Replicas (ISR)", True),
        (":", True),
        (" Every partition has one Leader broker (handling all reads/writes) and `N-1` Follower brokers copying its log [2][4]. Followers that stay caught up belong to the ", False),
        ("In-Sync Replicas (ISR)", True),
        (" set. Setting producer ", False),
        ("acks=all", True),
        (" with `min.insync.replicas=2` guarantees that a write is only confirmed after at least two healthy brokers safely store it—protecting against data loss even if a broker crashes mid-write.", False),
    ])
    b.add_body([
        ("What this is NOT:", True),
        (" Kafka is not a SQL database (you cannot run `SELECT * WHERE email = ...` without scanning partitions), and it is not built for millions of separate per-user queues—that belongs to RabbitMQ or SQS.", False),
    ])
    b.add_diagram(1, "Kafka architecture: a topic splits into ordered partitions with offsets, read in parallel by Consumer Groups.")
    b.add_diagram(2, "Zero-Copy & Sequential Disk I/O: why Kafka's sendfile() + OS Page Cache runs ~3x faster than traditional brokers.")
    b.add_body([("How to read this graph (Beginner to Advanced):", True)])
    b.add_body([
        ("First (Beginner — The Three Throughput Bars):", True),
        (" Each bar shows how much event data a server can push per second before hitting hardware limits. The bottom red bar represents traditional random disk seeking (jumping around a hard drive for individual rows), which is slow.", False),
    ])
    b.add_body([
        ("Second (Intermediate — Traditional 4-Copy vs. Kafka Zero-Copy):", True),
        (" The middle amber bar represents a normal message broker reading bytes from kernel memory into Java/Python application memory and then copying them back out to the network socket (4 memory copies + 4 context switches). The top green bar shows Kafka's ", False),
        ("Zero-Copy", True),
        (" (", False),
        ("sendfile()", True),
        (") + ", False),
        ("OS Page Cache", True),
        (": bytes never even enter the JVM application heap—they go straight from Page Cache to the network card, saturating network bandwidth effortlessly [1][3].", False),
    ])
    b.add_body([
        ("Third (Advanced — Why TLS Breaks Zero-Copy):", True),
        (" Remember one senior-level nuance: ", False),
        ("sendfile()", True),
        (" only works when the broker sends raw unencrypted bytes straight from Page Cache to the socket. If you enable TLS encryption on the Kafka broker, the CPU must encrypt bytes in user/TLS space—so brokers trade a bit of CPU for encryption while still benefiting from sequential disk I/O and batching [2][3].", False),
    ])
    b.add_callout("Key idea:", "Kafka achieves massive scale by combining partitioned append-only logs (sequential disk I/O), independent Consumer Groups (1 partition per consumer), and Linux sendfile() Zero-Copy streaming from OS Page Cache.")

    # 2. Real-world example (Diagram -> IMG_03)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("Broker", True),
        (" = one Kafka server storing partition files. ", False),
        ("Consumer Lag", True),
        (" = how many messages behind the latest offset a consumer group currently is. ", False),
        ("Retention", True),
        (" = how long (e.g., 7 days) Kafka keeps messages on disk before deleting old segments.", False),
    ])
    b.add_body([
        ("Let us walk through ", False),
        ("two real-world examples", True),
        (" showing how Partitions, Consumer Groups, and Zero-Copy work together in production.", False),
    ])
    b.add_body([
        ("Example 1 — Ride-Hailing GPS & Surge Pricing (Uber):", True),
        (" ", False),
        ("Step 1:", True),
        (" Driver #99's phone emits a GPS location event every 3 seconds. ", False),
        ("Step 2:", True),
        (" The Kafka Producer sets `key = driver_99`, hashing it consistently to `Partition 2` so all of Driver #99's coordinates stay in exact time order. ", False),
        ("Step 3:", True),
        (" The Broker appends the batch sequentially into its ", False),
        ("OS Page Cache", True),
        (" and replicates to ISR followers. ", False),
        ("Step 4:", True),
        (" Two completely separate Consumer Groups (`live-map-service` and `surge-pricing-service`) both read `Partition 2` independently using ", False),
        ("Zero-Copy", True),
        ("—so a slow analytics job never delays the live rider map!", False),
    ])
    b.add_body([
        ("Example 2 — E-Commerce Order Replay After a Bug (Shopify / Amazon):", True),
        (" Suppose the `email-receipts` Consumer Group deploys a bug at 2:00 PM that silently drops formatting for 30 minutes. Because Kafka retains messages on disk for 7 days, the team fixes the bug at 2:30 PM, resets `email-receipts`'s ", False),
        ("Offset", True),
        (" back to 2:00 PM, and replays every missed order cleanly—without touching `warehouse-shipping` or `fraud-detection`!", False),
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" A traditional queue deletes messages after 1 consumer reads them, forcing fragile fan-out copies for every new microservice and making bug replay impossible. ", False),
        ("What changes with it:", True),
        (" LinkedIn, Uber, and Netflix run trillions of daily events through Kafka partitions with full replayability [1][2].", False),
    ])
    b.add_body([
        ("What to notice:", True),
        (" ", False),
        ("First,", True),
        (" partition keys guarantee strict per-entity order. ", False),
        ("Second,", True),
        (" separate Consumer Groups never block each other. ", False),
        ("Third,", True),
        (" offsets make bug recovery as simple as rewinding a tape.", False),
    ])
    b.add_diagram(3, "Uber GPS stream: key hashing keeps driver_99 ordered in Partition 2 while two Consumer Groups read independently.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("Kafka sits at the asynchronous event backbone of ", False),
        ("High-Level Design (HLD)", True),
        (", decoupling fast user-facing APIs from slower downstream workers, search indexers, and real-time analytics.", False),
    ])
    b.add_body([
        ("In simple words, whenever a user action (like placing an order or uploading a video) needs to trigger five downstream updates—email, inventory, search, fraud, and analytics—Kafka lets the API publish one event and return `200 OK` immediately while every downstream service reads at its own pace.", False),
    ])

    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does Kafka Internals Live Here?"],
            ["Requirements & SLA", "Define event throughput (events/sec), ordering per key, and retention.", "Drives partition count & ISR"],
            ["High-Level Design (HLD)", "Place Kafka topics/partitions between producers and consumer groups.", "YES — Core Event Backbone"],
            ["Application Architecture", "Choose partition keys, acks=all, and manual offset commits.", "Prevents duplicates & data loss"],
            ["Low-Level Design (LLD)", "Tune producer linger.ms, batch.size, and consumer poll loops.", "Optimizes throughput & latency"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Before diving into Kafka's internals, make sure these four building blocks feel completely clear.", False),
    ])
    b.add_body([
        ("First, Topic vs. Partition:", True),
        (" A Topic is a named stream (like `payments` or `clicks`), whereas a ", False),
        ("Partition", True),
        (" is one ordered physical shard of that topic living on a broker disk. Think of a Topic as a highway and Partitions as its parallel lanes—more lanes let more cars drive side by side.", False),
    ])
    b.add_body([
        ("Second, Offset:", True),
        (" A permanently increasing integer (`0, 1, 2, ...`) assigned to each message inside a partition. Each Consumer Group saves its current offset (e.g., 'I finished up to #410') so if a consumer pod restarts, it resumes cleanly at #411.", False),
    ])
    b.add_body([
        ("Third, Producer vs. Consumer:", True),
        (" Producers push batches of events into partitions; Consumers pull batches from partitions at their own speed (pull-based backpressure!).", False),
    ])
    b.add_body([
        ("Fourth, Broker:", True),
        (" One server in the Kafka cluster that stores partition segments on disk and serves produce/fetch network requests [2].", False),
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("Apache Kafka was created at LinkedIn around 2010–2011 because existing enterprise message queues (like ActiveMQ) could not handle billions of daily activity-tracking events without choking on random disk I/O.", False),
    ])
    b.add_body([
        ("In simple words, Jay Kreps, Neha Narkhede, and Jun Rao threw out traditional queue deletion and designed a distributed commit log built directly on top of the Linux ", False),
        ("OS Page Cache", True),
        (" and ", False),
        ("sendfile()", True),
        ("—and later replaced ZooKeeper with Kafka's built-in Raft-based KRaft metadata consensus [2][4].", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Who / Where"],
            ["2011", "Open-sourced Kafka for high-throughput activity logs & Page Cache I/O.", "Jay Kreps, Neha Narkhede, Jun Rao (LinkedIn) [2]"],
            ["2014–2016", "Introduced Kafka Connect, Streams, and Consumer Group coordinator.", "Apache Kafka / Confluent"],
            ["2017", "Added Exactly-Once Semantics (EOS) via idempotent producers & transactions.", "Apache Kafka 0.11 [2]"],
            ["2022–Present", "KRaft mode replaced ZooKeeper with built-in Raft metadata quorum.", "Apache Kafka 3.3+ / 4.0 [4]"],
        ],
        [105.0, 353.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Exact release dates vary slightly across Apache minor versions, while [2] and [4] are the primary technical references.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("Jay Kreps famously named the system after author Franz Kafka because it was 'a system optimized for writing'—and every internal term inside Kafka describes its physical log mechanics.", False),
    ])
    b.add_body([
        ("In other words, knowing why a ", False),
        ("Partition", True),
        (", ", False),
        ("Offset", True),
        (", or ", False),
        ("Zero-Copy", True),
        (" has its name gives you an instant mental map of how bytes move through the broker.", False),
    ])
    b.add_table(
        [
            ["Term", "Why It Is Called That", "Quick Picture"],
            ["Kafka", "Named after writer Franz Kafka ('optimized for writing').", "Append-only log writer [2]."],
            ["Partition", "Literally partitions (splits) one topic into parallel lanes.", "12 partitions = up to 12 parallel consumers."],
            ["Offset", "The byte/record offset position from the start of the log.", "Bookmark #410 in a diary."],
            ["Zero-Copy", "Zero CPU copies through user-space application memory.", "OS Page Cache -> NIC directly [3]."],
        ],
        [155.0, 303.0, 240.0],
    )
    b.add_callout("Caution:", "Do not confuse Kafka's 'Consumer Group' limit with total cluster throughput. Within ONE Consumer Group, having 20 consumers on a 10-partition topic leaves 10 consumers completely idle—because at most 1 consumer per partition is allowed inside a group!")

    # 7. The problem it solves (Diagram -> IMG_04)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("Traditional message queues (like RabbitMQ or JMS) were built for low-volume task delivery, not massive multi-team event streaming. When traffic grows to hundreds of thousands of events per second, classic queues hit three walls [1][2].", False),
    ])
    b.add_body([
        ("First, Destructive Reads:", True),
        (" Classic queues delete each message as soon as one worker acknowledges it—meaning if Billing, Fraud, and Analytics all need the same order event, you must duplicate the message into three separate queues. ", False),
        ("Second, No Replayability:", True),
        (" If a consumer deploys a bug and corrupts its state, the messages are already gone forever.", False),
    ])
    b.add_body([
        ("Third, Memory-Copy Bottlenecks:", True),
        (" Copying every message four times across kernel/user space and seeking randomly across disk burns CPU and stalls when slow consumers build up a backlog. Kafka's partitioned commit log + ", False),
        ("Zero-Copy", True),
        (" solves all three at once [1][3].", False),
    ])
    b.add_diagram(4, "Why classic queues struggle at scale: destructive 1-team reads, 4x memory copy overhead, and zero replay history.")

    # 8. Real-life analogy (Diagram -> IMG_05)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Compare a traditional queue to a kitchen spike of paper sticky notes: the moment one cook grabs a sticky note and cooks the burger, the note goes in the trash—nobody else can ever read it again, and if you want 3 departments to know about the order, a clerk has to re-type the note 3 times!", False),
    ])
    b.add_body([
        ("Now think of Kafka as a set of ", False),
        ("numbered ledger books", True),
        (" (", False),
        ("Partition", True),
        ("s) sitting on a desk, where every new event is written on the next numbered line (", False),
        ("Offset", True),
        (") and kept for 7 days. Team A can be reading line #500 while Team B is reading line #200 without ever erasing each other's pages—and a smooth photocopy chute (", False),
        ("Zero-Copy", True),
        (") slides pages straight out to the delivery trucks without anyone re-typing a single word!", False),
    ])
    b.add_diagram(5, "Ledger book analogy: numbered pages stay readable for many teams, while Zero-Copy slides pages straight out.")
    b.add_callout("Where the analogy breaks:", "Physical ledger books take up shelf space and cannot replicate across 3 servers automatically in milliseconds like Kafka's ISR followers.")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("Kafka shines whenever you have high-volume event streams, multiple independent consumers, or need strict per-key ordering with replayability [1][2].", False),
    ])
    b.add_body([
        ("For example, Netflix uses Kafka for real-time playback telemetry, Uber uses it for driver GPS & surge pricing, and banks use it for Change Data Capture (CDC) and fraud-detection pipelines.", False),
    ])
    b.add_table(
        [
            ["Use Case", "Why Kafka Internals Fit", "Key Feature Used"],
            ["Real-Time Activity & Clickstreams", "Millions of events/sec with low disk overhead.", "Batching + Sequential I/O + Zero-Copy [1]"],
            ["Event-Driven Microservices", "One event feeds Billing, Search, Fraud, Notifications.", "Multiple Consumer Groups + Offsets"],
            ["Change Data Capture (CDC)", "Preserves exact DB mutation order per primary key.", "Partition Key Hashing + Log Compaction"],
            ["Stream Processing Pipelines", "Feeds Flink/Spark with replayable checkpoints.", "Offset Rewind + Retention"],
        ],
        [185.0, 273.0, 240.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("Five core internal components work together inside every Kafka cluster [2][4]: Producers, Topics/Partitions, Brokers (with OS Page Cache), Consumer Groups (with `__consumer_offsets`), and the KRaft Metadata Controller.", False),
    ])
    b.add_body([
        ("In simple words, Producers push batched bytes, Brokers append them sequentially and replicate to ISR followers, and Consumer Groups pull batches while saving their offset bookmarks.", False),
    ])
    b.add_table(
        [
            ["Component", "Internal Role", "Why It Matters"],
            ["Producer + Partitioner", "Batches records, compresses (lz4/zstd), hashes key.", "Cuts network calls & keeps key order."],
            ["Broker + Log Segments", "Stores .log & .index files sequentially in Page Cache.", "Turns disk into high-speed stream [1]."],
            ["ISR Replication", "Leader + Followers keep partition copies synced.", "Zero data loss with acks=all [2]."],
            ["Consumer Group Coordinator", "Assigns partitions & triggers rebalance on join/leave.", "Balances work cleanly across pods."],
            ["KRaft Controller", "Raft quorum managing cluster metadata & leaders.", "Replaces ZooKeeper cleanly [4]."],
        ],
        [180.0, 268.0, 250.0],
    )

    # 11. How the parts cooperate (Diagram -> IMG_06)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("Let us trace a single event from the Producer's memory all the way to a Consumer Group's committed offset.", False),
    ])
    b.add_body([
        ("First,", True),
        (" the Producer buffers events for `linger.ms=5` into a compressed batch and sends it to the ", False),
        ("Partition", True),
        (" Leader broker. ", False),
        ("Second,", True),
        (" the Leader appends the batch sequentially into its ", False),
        ("OS Page Cache", True),
        (" and waits for its ", False),
        ("In-Sync Replicas (ISR)", True),
        (" followers to fetch and confirm (`acks=all`).", False),
    ])
    b.add_body([
        ("Third,", True),
        (" a Consumer inside `billing-group` polls the Leader, receiving bytes straight from Page Cache via ", False),
        ("sendfile()", True),
        (". ", False),
        ("Fourth,", True),
        (" after saving the order to its database, the consumer commits ", False),
        ("Offset", True),
        (" `411` into Kafka's internal `__consumer_offsets` topic—so a restart never loses its place [2].", False),
    ])
    b.add_diagram(6, "End-to-end Kafka cooperation: Producer batches -> Leader + ISR commit -> Consumer polls & saves offset.")

    # 12. What happens inside the tools (Diagram -> IMG_07)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Why does ", False),
        ("Zero-Copy", True),
        (" (", False),
        ("sendfile()", True),
        (") make such an enormous difference inside a Linux broker [1][3]?", False),
    ])
    b.add_body([
        ("In a standard web server, sending a file from disk to the network does four copies: (1) Disk -> Kernel Page Cache (DMA), (2) Kernel -> Application User-Space Buffer (CPU copy), (3) Application -> Kernel Socket Buffer (CPU copy), and (4) Socket Buffer -> Network Card (DMA)—wasting CPU cycles and polluting CPU caches.", False),
    ])
    b.add_body([
        ("With Kafka's ", False),
        ("sendfile()", True),
        (", steps 2 and 3 vanish completely! The broker asks the Linux kernel to pass a descriptor directly from the ", False),
        ("OS Page Cache", True),
        (" to the NIC's DMA engine. If a consumer is caught up, the hot bytes are ALREADY sitting in Page Cache RAM—so the disk isn't even touched, and the CPU barely breaks a sweat [1][3]!", False),
    ])
    b.add_diagram(7, "Inside Linux Zero-Copy: sendfile() streams bytes from OS Page Cache straight to the NIC with zero CPU copies.")

    # 13. See it in code (Diagram -> IMG_08)
    b.add_h2("13. See it in code")
    b.add_body([
        ("Here is a safe production Producer + Consumer pattern in Python (`confluent-kafka` / `kafka-python` style) showing ", False),
        ("acks=all", True),
        (", key-based partition ordering, and manual offset commits after database writes.", False),
    ])
    b.add_body([
        ("Notice why we turn OFF auto-commit (`enable.auto.commit=False`): if you auto-commit every 5 seconds before your database save finishes and the pod crashes, you silently lose messages!", False),
    ])
    b.add_code([
        "# 1. Safe Producer (key guarantees per-user partition order)",
        "producer = KafkaProducer(bootstrap_servers=['b1:9092'], acks='all', compression_type='lz4')",
        "producer.send('orders', key=b'user_42', value=b'{\"order_id\": 901}')",
        "",
        "# 2. Safe Consumer Group (manual commit AFTER DB write)",
        "consumer = KafkaConsumer('orders', group_id='billing-group', enable_auto_commit=False)",
        "for msg in consumer:",
        "    save_to_postgres_idempotent(msg.value)  # Deduplicated by order_id",
        "    consumer.commit()  # Only advance offset after durable DB save!",
    ])
    b.add_bullets([
        [("Lines 2–3:", True), (" Sets `acks='all'` (ISR durability) and `key=b'user_42'` so all of user 42's events stay strictly ordered in one partition.", False)],
        [("Lines 6–9:", True), (" Joins `billing-group` with manual commits—ensuring a crash before `save_to_postgres_idempotent` causes a safe redelivery instead of silent data loss.", False)],
    ])
    b.add_diagram(8, "Code trace: acks=all + key routing on produce; idempotent DB write + manual offset commit on consume.")

    # 14. Error handling and testing (Diagram -> IMG_09)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("Distributed brokers fail, disks fill up, and consumers crash mid-batch—so testing failure recovery is essential before launch [2][4].", False),
    ])
    b.add_body([
        ("First, Test Broker Failover:", True),
        (" Kill one partition Leader broker mid-stream and verify that an ISR follower takes over cleanly within seconds with zero lost `acks=all` messages (requires `replication.factor >= 3` and `min.insync.replicas = 2`).", False),
    ])
    b.add_body([
        ("Second, Test Consumer ", True),
        ("rebalance", True),
        (" & Poison Pills:", True),
        (" Scale consumer pods up/down to check that Cooperative Sticky Rebalancing moves partitions without freezing the whole group, and route corrupted/unparseable events to a Dead-Letter Topic (DLT) so one bad JSON record never blocks an entire partition forever!", False),
    ])
    b.add_diagram(9, "Chaos & reliability checks: kill a broker to verify ISR failover, and test rebalance + poison-pill DLT handling.")

    # 15. Going deeper (Diagram -> IMG_10)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Two senior-level Kafka features turn it from a simple pipe into a stateful backbone: Cooperative Sticky Rebalancing and Log Compaction [2][4].", False),
    ])
    b.add_body([
        ("First, Stop-the-World vs. Cooperative Sticky ", True),
        ("rebalance", True),
        (":", True),
        (" Older Kafka versions paused *every* consumer in a group whenever one pod restarted ('eager rebalance'). Modern Cooperative Sticky Rebalancing only revokes and moves the few partitions needed by the new pod—keeping 90% of consumers running with zero pause.", False),
    ])
    b.add_body([
        ("Second, Log Compaction:", True),
        (" Instead of deleting events after 7 days, a compacted topic keeps at least the *latest* value for every key forever—turning a Kafka topic into a durable changelog that new services can replay from offset `0` to rebuild their local cache or database!", False),
    ])
    b.add_diagram(10, "Advanced Kafka: Cooperative Sticky Rebalancing avoids group pauses, lag metrics drive scaling, and Log Compaction preserves latest state per key.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Most Kafka outages come from misconfiguring partition counts, replication durability (`acks`), or consumer auto-commits.", False),
    ])
    b.add_body([
        ("In simple words, never run `acks=1` on financial data, never add more consumers than partitions inside one group, and never leave `enable.auto.commit=True` when writing to a database.", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Hurts", "Production Fix"],
            ["Adding 20 consumers to a 6-partition topic", "14 consumers sit 100% idle doing nothing.", "Keep partitions >= max expected consumer pods per group."],
            ["Leaving enable.auto.commit=True", "Offset commits before DB write finishes -> silent data loss on crash.", "Commit offsets manually only AFTER DB write succeeds."],
            ["Using acks=1 with important data", "Leader crashes before follower copies -> confirmed message vanishes.", "Use replication.factor=3, min.insync.replicas=2, acks=all."],
            ["Letting 1 poison-pill message block partition", "Consumer crashes in infinite retry loop at the same offset.", "Send unparseable records to a Dead-Letter Topic (DLT)."],
        ],
        [195.0, 253.0, 250.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("Kafka's partitioned commit-log design inspired several cloud-native siblings—each trading control vs. managed simplicity [1][2].", False),
    ])
    b.add_table(
        [
            ["System", "Similarity to Kafka", "Key Difference"],
            ["AWS Kinesis Data Streams", "Partitioned shards, retention, offsets (sequence numbers).", "Fully managed AWS service; billed per shard/hour."],
            ["Apache Pulsar", "Topics, partitions, consumer groups, retention.", "Separates stateless Brokers from BookKeeper storage nodes."],
            ["RabbitMQ / Amazon SQS", "Handles async messaging between services.", "Traditional queues (deletes after ACK); no multi-day replay."],
            ["Redis Streams", "Append-only log with consumer groups & IDs.", "In-memory speed; best for smaller datasets fitting in RAM."],
        ],
        [175.0, 253.0, 270.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Kafka is a powerhouse for high-throughput, replayable streams—but overkill for a tiny background email queue.", False),
    ])
    b.add_table(
        [
            ["Dimension", "Kafka Strengths", "Trade-Offs / When Not to Use"],
            ["Throughput & Scale", "Millions of msg/sec via Zero-Copy & partitions.", "Overkill for <100 jobs/sec (SQS/RabbitMQ is simpler)."],
            ["Multi-Consumer Replay", "Multiple groups read & rewind independently.", "Needs retention disk planning for multi-day logs."],
            ["Ordering", "Strict order *within one partition* (per key).", "No global total order across different partitions."],
            ["Operations", "KRaft removed ZooKeeper, simplifying clusters.", "Still heavier to tune/monitor than managed SQS."],
        ],
        [155.0, 268.0, 275.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("Senior interviewers love testing whether you actually understand *why* Kafka is fast and how Consumer Groups scale.", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["Why is Kafka so fast even though it writes every message to disk?", "Two reasons: 1) Sequential append-only disk I/O + OS Page Cache avoids slow random disk seeks, and 2) Linux sendfile() Zero-Copy streams bytes from Page Cache directly to the NIC with zero CPU copies [1][3]."],
            ["Can 10 consumers in the same Consumer Group read from a 4-partition topic?", "No—at most 4 consumers will work (1 per partition), and the other 6 will sit idle. To scale to 10 consumers, the topic needs at least 10 partitions [1][2]."],
            ["How do you guarantee ordering for a user's events AND zero data loss?", "Set the message key to user_id (so all of that user's events hash to the same partition) and configure acks=all with min.insync.replicas=2 [2]."],
            ["What happens if one consumer pod crashes?", "Its heartbeats stop, the Group Coordinator triggers a rebalance, and another healthy pod in that group takes over its partitions starting from the last committed offset."],
        ],
        [248.0, 450.0],
    )

    # 20. Check yourself (Table)
    b.add_h2("20. Check yourself")
    b.add_body([
        ("Test your mastery of Kafka internals with these three quick checks before moving on:", False),
    ])
    b.add_table(
        [
            ["Self-Test Question", "Answer"],
            ["1. Does reading a message in Kafka delete it from the partition?", "No—messages stay on disk until the retention time/size limit expires, tracked by each Consumer Group's offset."],
            ["2. What does Zero-Copy (sendfile) eliminate?", "The two unnecessary CPU copies between Kernel Space and User-Space Application Memory [3]."],
            ["3. Why do two different microservices use different Consumer Group IDs on the same topic?", "So each microservice receives all events independently with its own offset, instead of splitting messages between them."],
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
            ["[1]", "Martin Kleppmann, Designing Data-Intensive Applications (O'Reilly, 2017), Chapter 11", "Partitioned logs, consumer groups, offsets, sequential I/O, and stream processing."],
            ["[2]", "Jay Kreps, Neha Narkhede, Jun Rao, 'Kafka: a Distributed Messaging System for Log Processing' (NetDB, 2011) & Apache Kafka Docs", "Original Kafka architecture, Page Cache, ISR replication, and Consumer Groups."],
            ["[3]", "Linux Programmer's Manual (`sendfile(2)`) & Kafka Efficiency Docs", "Zero-Copy DMA transfer from kernel Page Cache to network socket."],
            ["[4]", "KIP-500 / Apache Kafka KRaft Architecture Documentation", "Replacing ZooKeeper with Raft-based metadata consensus and ISR durability."],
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
    ensure_pillar5_catalog()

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
