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

HEADING_TITLE = "1.6 CAP & PACELC Theorems"
TOPIC_CODE = "1.6"
SLUG = "ds_1_6"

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
    "CAP Theorem",
    "PACELC Theorem",
    "Linearizability",
    "Partition Tolerance",
    "CP (Consistency over Availability)",
    "AP (Availability over Consistency)",
    "PC/EC",
    "PA/EL",
    "split-brain",
    "quorum",
]


def build_pacelc_frontier_svg():
    """Rule 66 Visual Chart: CAP + PACELC Decision Tree & 4 Real-World Quadrants."""
    w, h = 1024, 620
    parts = [
        f'<text x="{w/2}" y="42" text-anchor="middle" font-family=\'{FONT}\' font-size="24" font-weight="700" fill="#1E293B">'
        "CAP + PACELC Decision Map: Partition Mode vs. Normal Mode</text>",
        f'<text x="{w/2}" y="70" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "Every distributed database picks a trade-off on both branches (Abadi, 2012)</text>",
    ]

    # Top Root Box: Network State
    parts.append('<rect x="332" y="96" width="360" height="58" rx="10" fill="#1E3A8A"/>')
    parts.append(f'<text x="512" y="132" text-anchor="middle" font-family=\'{FONT}\' font-size="19" font-weight="700" fill="#FFFFFF">Is There a Network Partition (P)?</text>')

    # Branch Arrows
    parts.append('<line x1="412" y1="154" x2="256" y2="216" stroke="#BE123C" stroke-width="4"/>')
    parts.append('<line x1="612" y1="154" x2="768" y2="216" stroke="#15803D" stroke-width="4"/>')
    parts.append(f'<rect x="248" y="166" width="128" height="28" rx="6" fill="#FFE4E6"/><text x="312" y="185" text-anchor="middle" font-family=\'{FONT}\' font-size="14" font-weight="700" fill="#BE123C">YES (PAC)</text>')
    parts.append(f'<rect x="648" y="166" width="128" height="28" rx="6" fill="#DCFCE7"/><text x="712" y="185" text-anchor="middle" font-family=\'{FONT}\' font-size="14" font-weight="700" fill="#15803D">NO / ELSE (ELC)</text>')

    # Left Branch: Partition (A vs C)
    parts.append('<rect x="66" y="216" width="380" height="54" rx="10" fill="#FFF1F2" stroke="#BE123C" stroke-width="3"/>')
    parts.append(f'<text x="256" y="249" text-anchor="middle" font-family=\'{FONT}\' font-size="17" font-weight="700" fill="#BE123C">P: Choose Availability (A) or Consistency (C)</text>')

    # Right Branch: Normal (L vs C)
    parts.append('<rect x="578" y="216" width="380" height="54" rx="10" fill="#F0FDF4" stroke="#15803D" stroke-width="3"/>')
    parts.append(f'<text x="768" y="249" text-anchor="middle" font-family=\'{FONT}\' font-size="17" font-weight="700" fill="#15803D">E: Choose Latency (L) or Consistency (C)</text>')

    # 4 PACELC Quadrants at Bottom
    quads = [
        (56,  "#DBEAFE", "#1D4ED8", "PC / EC", "Strict Both Modes", "Spanner, HBase, Zookeeper", "Refuses stale reads; waits for sync."),
        (292, "#FEF3C7", "#B45309", "PC / EL", "Safe Split, Fast Normal", "MongoDB (default), PNUTS", "Consistent on split; fast local reads."),
        (528, "#CCFBF1", "#0F766E", "PA / EL", "Always Fast & Up", "Cassandra, DynamoDB (default)", "Never blocks; eventual consistency."),
        (764, "#F3E8FF", "#7E22CE", "PA / EC", "Up on Split, Strict Normal", "Cosmos DB (bounded), MongoDB*", "Rare hybrid; configurable quorums."),
    ]
    for qx, bg, st, code, title, ex, desc in quads:
        parts.append(f'<rect x="{qx}" y="316" width="204" height="252" rx="12" fill="{bg}" stroke="{st}" stroke-width="3.2"/>')
        parts.append(f'<rect x="{qx + 32}" y="334" width="140" height="36" rx="8" fill="{st}"/>')
        parts.append(f'<text x="{qx + 102}" y="359" text-anchor="middle" font-family=\'{FONT}\' font-size="18" font-weight="700" fill="#FFFFFF">{code}</text>')
        parts.append(f'<text x="{qx + 102}" y="400" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#1E293B">{title}</text>')
        parts.append(f'<text x="{qx + 102}" y="446" text-anchor="middle" font-family=\'{FONT}\' font-size="14" font-weight="700" fill="{st}">{ex}</text>')
        parts.append(f'<text x="{qx + 102}" y="512" text-anchor="middle" font-family=\'{FONT}\' font-size="14" fill="#334155">{desc}</text>')

    # Connectors to quadrants
    parts.append('<line x1="170" y1="270" x2="158" y2="316" stroke="#94A3B8" stroke-width="2.5" stroke-dasharray="6 4"/>')
    parts.append('<line x1="340" y1="270" x2="394" y2="316" stroke="#94A3B8" stroke-width="2.5" stroke-dasharray="6 4"/>')
    parts.append('<line x1="680" y1="270" x2="630" y2="316" stroke="#94A3B8" stroke-width="2.5" stroke-dasharray="6 4"/>')
    parts.append('<line x1="860" y1="270" x2="866" y2="316" stroke="#94A3B8" stroke-width="2.5" stroke-dasharray="6 4"/>')

    return wrap_svg("\n".join(parts), w, h), w, h


def get_diagram_specs():
    """9 baseline Claude Icon-Tile PNGs + 1 Rule 66 PACELC Decision Map."""
    return [
        (
            "d01_concept.png",
            arch_before_after(
                ("server", "blue", "CP Mode", "Refuses stale reads"),
                ("shield", "blue", "Zero Stale Data", "Blocks minority side"),
                ("server", "green", "AP Mode", "Always answers"),
                ("clock", "amber", "Eventual Sync", "Reconciles after heal"),
                before_lbl="During a partition: protect truth (CP)",
                after_lbl="During a partition: stay online (AP)",
            ),
        ),
        (
            "d01b_pacelc_map.png",
            build_pacelc_frontier_svg(),
        ),
        (
            "d02_realworld.png",
            arch_linear(
                [
                    ("phone", "blue", "Bank Customer", "Checks ATM balance"),
                    ("warning", "crimson", "Cut Fiber Link", "Data centers split"),
                    ("database", "amber", "Minority Node", "Cannot verify latest"),
                    ("shield_x", "crimson", "CP Refusal", "Shows Try Again Later"),
                ],
                edge_labels=["Read balance", "Sync blocked", "Blocks stale read"],
                return_loop=("Protects bank money", 4),
                numbered=True,
            ),
        ),
        (
            "d07_problem.png",
            arch_fanout(
                ("warning", "crimson", "Network Partition", "Node A & B cannot talk"),
                [
                    ("database", "blue", "Write X=5 on A", "A updates locally"),
                    ("database", "amber", "Read X on B", "B only has X=1"),
                    ("tangle", "crimson", "Impossible Choice", "Either lie or block"),
                ],
                edge_labels=["Client 1 writes", "Client 2 reads", "Cannot have both C+A"],
                problem=True,
            ),
        ),
        (
            "d08_analogy.png",
            arch_before_after(
                ("book", "blue", "CP Notary", "Phone line dead? Wait!"),
                ("shield", "blue", "Exact Ledger", "Zero double-booking"),
                ("mail", "green", "AP Chalkboard", "Write note anyway"),
                ("tangle", "amber", "Merge Later", "Two notes may clash"),
                before_lbl="Never guess when phone is dead",
                after_lbl="Keep taking orders, fix clashes tonight",
            ),
        ),
        (
            "d11_cooperate.png",
            arch_l_turn(
                [
                    ("browser", "blue", "Client Write", "Sends key=v2"),
                    ("server", "teal", "Leader Node", "Logs v2 locally"),
                    ("database", "green", "Follower #1", "Replicates v2"),
                    ("warning", "crimson", "Follower #2", "Link broken"),
                ],
                [
                    ("shield", "green", "Quorum Commit", "2 of 3 agree -> OK"),
                    ("monitor", "slate", "Client ACK", "Safe linearizable write"),
                ],
                step_labels=["Writes", "Replicates", "Timeout", "Quorum met", "Replies OK"],
                drop_col=2,
            ),
        ),
        (
            "d12_internals.png",
            arch_grid4(
                [
                    ("server", "blue", "Sync Quorum (W+R>N)", "Waits for replicas"),
                    ("clock", "amber", "Higher Latency (EC)", "Cross-AZ round-trip"),
                    ("server", "green", "Local Read/Write (EL)", "Replies from 1 node"),
                    ("tangle", "purple", "Async Replication", "Background sync later"),
                ],
                edge_labels=["PACELC: EC path", "Compare modes", "PACELC: EL path"],
            ),
        ),
        (
            "d13_code.png",
            arch_linear(
                [
                    ("flask", "blue", "Quorum Config", "N=3, W=2, R=2"),
                    ("globe", "teal", "Write Request", "Sends to all 3"),
                    ("shield", "green", "2 ACKs Back", "CP succeeds safely"),
                    ("warning", "crimson", "Only 1 ACK", "CP rejects to stay true"),
                ],
                edge_labels=["Checks mode", "Broadcasts", "Enforces C over A"],
                numbered=True,
            ),
        ),
        (
            "d14_testing.png",
            arch_linear(
                [
                    ("bot", "blue", "Jepsen / Chaos", "Cuts network link"),
                    ("database", "teal", "3-Node DB", "Runs reads & writes"),
                    ("monitor", "amber", "History Checker", "Scans for stale reads"),
                    ("shield", "green", "CAP Verified", "Matches CP or AP spec"),
                ],
                edge_labels=["Blocks packets", "Records responses", "Audits invariants"],
                numbered=True,
            ),
        ),
        (
            "d15_deeper.png",
            arch_fanout(
                ("globe", "blue", "Global App", "Multi-region traffic"),
                [
                    ("shield", "blue", "Payments -> PC/EC", "Strict balance truth"),
                    ("clock", "green", "Feed Likes -> PA/EL", "Fast & always up"),
                    ("key", "purple", "Per-Feature Tunable", "Pick C/A/L per table"),
                ],
                edge_labels=["Never lose money", "Never lag feed", "Best of both worlds"],
                problem=False,
            ),
        ),
    ]


def build_note():
    b = ne.BatchNoteBuilder()
    b.add_h1(HEADING_TITLE)

    # 1. The concept in detail (Rule 65 deep conceptual + Rule 66 PACELC map + walkthrough)
    b.add_h2("1. The concept in detail")
    b.add_body([
        ("Why this matters so much:", True),
        (" Whenever you copy data onto more than one server, two physical realities collide: network cables can break, and sending messages across cities takes time. The ", False),
        ("CAP Theorem", True),
        (" and the ", False),
        ("PACELC Theorem", True),
        (" are the two fundamental laws that tell you what your database must sacrifice when networks break—and what it still has to trade off even when the network is completely healthy [1][3].", False),
    ])
    b.add_body([
        ("First, ", True),
        ("What CAP's Three Letters Actually Mean:", True),
        (" Published by Eric Brewer and proven by Seth Gilbert and Nancy Lynch, the ", False),
        ("CAP Theorem", True),
        (" defines three strict properties for any shared data store [1]. ", False),
        ("C is Consistency (", True),
        ("Linearizability", True),
        ("):", True),
        (" every read anywhere in the cluster must return the most recent completed write (or an error)—behaving as if there were only one single copy of the data. ", False),
        ("A is Availability:", True),
        (" every request sent to a non-crashing node must receive a valid non-error response (not a timeout or 'try again'). ", False),
        ("P is ", True),
        ("Partition Tolerance", True),
        (":", True),
        (" the system continues operating even when network messages between nodes are arbitrarily dropped or delayed [1][2].", False),
    ])
    b.add_body([
        ("Second, ", True),
        ("Why 'CA' Is a Myth and You Must Pick CP or AP:", True),
        (" Real networks always suffer occasional broken switches, cloud region glitches, or fiber cuts—so ", False),
        ("Partition Tolerance", True),
        (" (P) is not optional. Now picture a partition splitting Node A and Node B so they cannot talk. A client writes a new value to Node A, and another client immediately reads from Node B. Node B faces an unavoidable binary fork [1][2]. ", False),
        ("Option 1 is ", True),
        ("CP (Consistency over Availability)", True),
        (":", True),
        (" Node B refuses the read with an error because it cannot reach Node A to verify the latest value, protecting truth at the cost of downtime. ", False),
        ("Option 2 is ", True),
        ("AP (Availability over Consistency)", True),
        (":", True),
        (" Node B answers immediately with its own older copy, keeping the app online at the cost of stale data.", False),
    ])
    b.add_body([
        ("Third, ", True),
        ("What CAP Leaves Out (Normal Healthy Operations):", True),
        (" CAP only describes what happens during a rare network partition [3]. For 99.9% of the week, your network cables are healthy and nodes talk freely. Yet even with zero partitions, you still face a painful trade-off: waiting for every replica across the country to confirm a write guarantees fresh data, but slows down every user click. Answering from the nearest local replica is super fast, but risks another user briefly reading yesterday's state.", False),
    ])
    b.add_body([
        ("Fourth, ", True),
        ("The ", True),
        ("PACELC Theorem", True),
        (" (The Complete Picture):", True),
        (" In 2012, Daniel Abadi extended CAP into PACELC [3]. Read the acronym in two halves: ", False),
        ("PAC", True),
        (" means 'if there is a Partition (P), choose Availability (A) or Consistency (C)'. ", False),
        ("ELC", True),
        (" means 'Else (E)—when the network is healthy—choose Latency (L) or Consistency (C)' [3]. That gives four real-world database designs: ", False),
        ("PC/EC", True),
        (" (strict truth always, e.g., Google Spanner), ", False),
        ("PA/EL", True),
        (" (fast and always up, e.g., Cassandra/DynamoDB defaults), ", False),
        ("PC/EL", True),
        (" (fast normal reads, strict during splits), and ", False),
        ("PA/EC", True),
        (" (stays up on splits, strict during normal traffic).", False),
    ])
    b.add_body([
        ("What this is NOT:", True),
        (" CAP 'Consistency' is NOT the same as ACID 'Consistency' (checking foreign keys or non-negative balances)—CAP C specifically means ", False),
        ("Linearizability", True),
        (" (all nodes see the same latest write) [2]. Likewise, CAP 'Availability' means 100% of non-failing nodes must answer every request, not '99.9% uptime'.", False),
    ])
    b.add_diagram(1, "The CAP fork during a network partition: CP refuses stale reads while AP stays online and syncs later.")
    b.add_diagram(2, "CAP + PACELC Decision Map: choosing A vs. C during a partition (PAC) and L vs. C during normal traffic (ELC).")
    b.add_body([
        ("How to read this graph (Beginner to Advanced):", True),
    ])
    b.add_body([
        ("First (Beginner — The Two Branches):", True),
        (" Start at the dark blue box at the top asking whether the network is broken (Partition P). Follow the red left branch (YES) for rare outage moments, and follow the green right branch (NO / ELSE) for normal everyday traffic.", False),
    ])
    b.add_body([
        ("Second (Intermediate — The Four Colored Cards):", True),
        (" Every real database picks one choice from the left branch and one choice from the right branch, landing in one of the four bottom cards. For example, ", False),
        ("PC/EC", True),
        (" (blue) chooses Consistency both times—so it never returns stale data, even if it has to block requests or wait for cross-region sync. Meanwhile, ", False),
        ("PA/EL", True),
        (" (teal) chooses Availability during outages and low Latency during normal traffic—so it always replies fast from the nearest node [3].", False),
    ])
    b.add_body([
        ("Third (Advanced — Per-Workload Tuning):", True),
        (" Modern databases are not locked into one card forever. Systems like DynamoDB, Cassandra, and Cosmos DB let you tune quorum levels (", False),
        ("W + R > N", True),
        (") per request—acting ", False),
        ("PC/EC", True),
        (" for money transfers and ", False),
        ("PA/EL", True),
        (" for social likes inside the exact same system [2][3].", False),
    ])
    b.add_callout("Key idea:", "Network partitions always happen, so pick CP (truth) or AP (uptime) for outages—and use PACELC to decide whether normal traffic prioritizes speed (L) or freshness (C).")

    # 2. Real-world example (Diagram -> IMG_03)
    b.add_h2("2. Real-world example")
    b.add_body([
        ("Words you need:", True),
        (" ", False),
        ("Replica", True),
        (" = a backup server holding a copy of your data. ", False),
        ("Stale Read", True),
        (" = reading an old value after a newer write already happened somewhere else. ", False),
        ("Quorum", True),
        (" = getting a majority of servers to agree before saying 'Success'.", False),
    ])
    b.add_body([
        ("Think of an online banking app (like Chase or Stripe) during a fiber-cable cut between two cloud data centers. Let us walk through one customer action step by step:", False),
    ])
    b.add_bullets([
        [("Step 1:", True), (" You transfer $500 out of your checking account in Data Center A.", False)],
        [("Step 2:", True), (" A construction crew accidentally cuts the fiber cable linking Data Center A and Data Center B.", False)],
        [("Step 3:", True), (" One second later, you open the ATM near Data Center B and tap 'Check Balance'.", False)],
        [("Step 4:", True), (" Because Data Center B cannot reach Data Center A to confirm the $500 transfer, a CP banking system refuses the request with 'Service temporarily unavailable' rather than showing the old $500.", False)],
    ])
    b.add_body([
        ("What breaks without it:", True),
        (" If a bank chose AP during that split, Data Center B would happily show the old balance, letting someone withdraw the same $500 twice! ", False),
        ("What changes with it:", True),
        (" By choosing ", False),
        ("PC/EC", True),
        (" for account balances (like Google Spanner or CockroachDB), the bank guarantees zero double-spending. Meanwhile, for non-critical features like 'view your profile bio' or 'like a social post', apps like Instagram or Amazon's shopping cart choose ", False),
        ("PA/EL", True),
        (" (Cassandra/DynamoDB) so the page always loads instantly [2][3].", False),
    ])
    b.add_body([("What to notice:", True)])
    b.add_bullets([
        [("First,", True), (" the exact same outage demands CP for bank balances and AP for social feeds.", False)],
        [("Second,", True), (" during normal healthy hours (99.9% of the time), PACELC asks whether your app can afford an extra 40 ms to sync across regions.", False)],
        [("Third,", True), (" CP never returns wrong data, even if it has to say 'Try again later'.", False)],
    ])
    b.add_diagram(3, "Banking ATM during a fiber cut: CP refuses to show an unverified balance to prevent double-spending.")

    # 3. Where it fits in system design (Table)
    b.add_h2("3. Where it fits in system design")
    b.add_body([
        ("CAP and PACELC are core ", False),
        ("High-Level Design (HLD)", True),
        (" database and replication decisions—made before writing a single line of SQL.", False),
    ])
    b.add_table(
        [
            ["Design Level", "What Happens Here", "Does CAP / PACELC Live Here?"],
            ["Requirements & SLA", "Decide whether stale reads or brief downtime is worse for the business.", "Drives the CP vs. AP choice"],
            ["High-Level Design (HLD)", "Pick database family, replication mode, and quorum rules (PC/EC vs. PA/EL).", "YES — Core HLD Decision"],
            ["Application Architecture", "Build retry UX, conflict resolution, and 'eventually synced' UI states.", "Handles AP / EL trade-offs"],
            ["Low-Level Design (LLD)", "Set per-query consistency flags (e.g., LOCAL_QUORUM vs. ONE).", "Implements the choice in code"],
        ],
        [170.0, 358.0, 170.0],
    )

    # 4. Before you start: the basics (No diagram)
    b.add_h2("4. Before you start: the basics")
    b.add_body([
        ("Make sure these four simple ideas feel clear before comparing databases:", False),
    ])
    b.add_bullets([
        [("Network Partition:", True), (" A break in the network where Group A and Group B are both alive, but messages between them drop or time out.", False)],
        [("Linearizability:", True), (" Once a write succeeds, every read anywhere immediately sees that new value (or a newer one) [2].", False)],
        [("Eventual Consistency:", True), (" If no new writes arrive, all replicas will eventually catch up and hold the same value—but briefly may disagree.", False)],
        [("Round-Trip Latency:", True), (" The time for a message to travel from Node A to Node B and back with an acknowledgment.", False)],
    ])

    # 5. History and origin (Table)
    b.add_h2("5. History and origin")
    b.add_body([
        ("CAP started as a practical rule of thumb in 2000 and was later expanded into PACELC in 2012 to explain everyday latency trade-offs [1][3].", False),
    ])
    b.add_table(
        [
            ["Year", "Milestone", "Who / Where"],
            ["2000", "Proposed the CAP Conjecture at the PODC conference.", "Eric Brewer (UC Berkeley) [1]"],
            ["2002", "Formally proved the CAP Theorem using asynchronous network models.", "Seth Gilbert & Nancy Lynch (MIT) [1]"],
            ["2012", "Published 'CAP Twelve Years Later' clarifying partitions and PACELC.", "Eric Brewer & Daniel Abadi [3][4]"],
            ["2017–Present", "Google Spanner & modern NewSQL popularized tunable PC/EC + PA/EL designs.", "Kleppmann / Cloud DB Era [2]"],
        ],
        [105.0, 353.0, 240.0],
    )
    b.add_body([
        ("Please verify:", True),
        (" Brewer's 2000 keynote slides and Abadi's 2012 IEEE Computer paper [3] are the authoritative sources for exact dates and definitions.", False),
    ])

    # 6. Why it has this name (Table)
    b.add_h2("6. Why it has this name")
    b.add_body([
        ("Both acronyms are direct checklists of the letters you must balance.", False),
    ])
    b.add_table(
        [
            ["Acronym", "Letter Breakdown", "What It Reminds You"],
            ["CAP", "Consistency, Availability, Partition Tolerance", "When P happens, pick C or A [1]."],
            ["PACELC", "Partition -> A or C; Else -> Latency or Consistency", "What happens during splits AND normal time [3]."],
            ["CP / AP", "Consistency-first / Availability-first", "Shorthand for outage behavior."],
            ["EC / EL", "Else Consistency / Else Latency", "Shorthand for normal healthy traffic."],
        ],
        [145.0, 303.0, 250.0],
    )
    b.add_callout("Caution:", "Do not label a database blindly as 'CA'. Single-node Postgres is not distributed; the moment you add a replica across a network, partitions are possible so you must choose CP or AP.")

    # 7. The problem it solves (Diagram -> IMG_04)
    b.add_h2("7. The problem it solves")
    b.add_body([
        ("Without CAP and PACELC, teams buy a distributed database expecting it to be simultaneously 100% consistent, 100% available, and ultra-fast across continents. Physics forbids all three at once [1][3]. When a partition splits Node A and Node B, a write on A cannot magically teleport to B. CAP forces engineers to decide up front—before a real outage—whether returning stale data or refusing requests is safer for their users.", False),
    ])
    b.add_diagram(4, "Why CAP is unavoidable: during a partition, Node B cannot know about Node A's write—so it must either block or risk stale data.")

    # 8. Real-life analogy (Diagram -> IMG_05)
    b.add_h2("8. Real-life analogy")
    b.add_body([
        ("Imagine two ticket offices in different cities selling the last seat on a train, connected by one phone line. If the phone line goes dead (a partition): ", False),
        ("First,", True),
        (" a ", False),
        ("CP", True),
        (" office hangs up a 'Temporarily Closed' sign until the phone works again—nobody ever double-books the last seat. ", False),
        ("Second,", True),
        (" an ", False),
        ("AP", True),
        (" office keeps selling tickets onto a chalkboard and sorts out any double-bookings tonight when the phone comes back.", False),
    ])
    b.add_diagram(5, "Ticket office analogy: CP closes the window when the phone dies; AP keeps selling and reconciles later.")
    b.add_callout("Where the analogy breaks:", "Humans can call a customer to apologize for a double-booked seat, whereas financial ledgers and inventory databases need automated conflict rules (LWW, CRDTs, or compensating refunds).")

    # 9. Where you will use it (Table)
    b.add_h2("9. Where you will use it")
    b.add_body([
        ("Real systems match each workload to the right PACELC quadrant [2][3]:", False),
    ])
    b.add_table(
        [
            ["Workload", "PACELC Choice", "Real-World Tools"],
            ["Bank Balances & Inventory", "PC / EC", "Google Spanner, CockroachDB, PostgreSQL Sync"],
            ["Distributed Locks & Leader Election", "PC / EC", "etcd, Apache ZooKeeper, Consul"],
            ["Social Feeds, Likes & View Counts", "PA / EL", "Apache Cassandra, Amazon DynamoDB (default)"],
            ["Session Caches & User Profiles", "PC / EL or PA / EL", "MongoDB (configurable), Redis Cluster"],
        ],
        [195.0, 145.0, 358.0],
    )

    # 10. The parts (Table)
    b.add_h2("10. The parts")
    b.add_body([
        ("Five core mechanisms work together to enforce your CAP/PACELC choice [1][2]:", False),
    ])
    b.add_table(
        [
            ["Mechanism", "Role", "How It Affects CAP / PACELC"],
            ["Write Quorum (W)", "Minimum replicas that must confirm a write.", "Higher W improves C, raises Latency (L)."],
            ["Read Quorum (R)", "Minimum replicas queried on a read.", "If W + R > N, reads overlap latest write (CP)."],
            ["Leader / Majority Raft", "Only majority side accepts writes.", "Prevents split-brain (CP) [2]."],
            ["Async Replication", "Leader replies immediately, syncs later.", "Low Latency (EL), risks stale reads."],
            ["Conflict Resolution", "Merges divergent writes after partition heals.", "Required by AP systems (LWW / CRDTs)."],
        ],
        [175.0, 263.0, 260.0],
    )

    # 11. How the parts cooperate (Diagram -> IMG_06)
    b.add_h2("11. How the parts cooperate")
    b.add_body([
        ("Watch how a 3-node ", False),
        ("CP", True),
        (" cluster handles a broken link without corrupting data:", False),
    ])
    b.add_bullets([
        [("First,", True), (" a client sends a write to the Leader.", False)],
        [("Second,", True), (" the Leader forwards the write to Follower #1 and Follower #2.", False)],
        [("Third,", True), (" Follower #2's network cable is broken, so it never answers—but Follower #1 confirms!", False)],
        [("Fourth,", True), (" 2 out of 3 nodes agree (a majority ", False), ("quorum", True), ("), so the Leader commits safely and replies OK to the client.", False)],
    ])
    b.add_diagram(6, "3-node quorum commit: even with Follower #2 unreachable, 2 of 3 nodes form a majority and keep CP working.")

    # 12. What happens inside the tools (Diagram -> IMG_07)
    b.add_h2("12. What happens inside the tools")
    b.add_body([
        ("Inside tunable databases like Cassandra or DynamoDB, PACELC's normal-mode choice (", False),
        ("EC vs. EL", True),
        (") comes down to one setting [2][3]. On the ", False),
        ("EC", True),
        (" path, the coordinator waits for a ", False),
        ("quorum", True),
        (" of replicas to answer across racks or regions before returning—adding network latency but guaranteeing fresh reads. On the ", False),
        ("EL", True),
        (" path, the coordinator writes to one local node and replies immediately in <2 ms, replicating to other nodes asynchronously in the background.", False),
    ])
    b.add_diagram(7, "Inside PACELC: EC waits for a synchronous quorum (higher latency, strict truth); EL replies from 1 local node (fast, async sync).")

    # 13. See it in code (Diagram -> IMG_08)
    b.add_h2("13. See it in code")
    b.add_body([
        ("Here is how a quorum-based storage router enforces ", False),
        ("CP", True),
        (" vs. ", False),
        ("AP", True),
        (" in Python:", False),
    ])
    b.add_code([
        "def write_record(replicas, key, val, mode='CP'):",
        "    acks = 0",
        "    for node in replicas:  # N = 3 replicas",
        "        if try_send(node, key, val, timeout_ms=50):",
        "            acks += 1",
        "    quorum = (len(replicas) // 2) + 1  # 2 of 3",
        "    if mode == 'CP' and acks < quorum:",
        "        raise UnavailableError('Partition detected: refusing write to protect C')",
        "    return {'ok': acks >= 1, 'acks': acks}",
    ])
    b.add_bullets([
        [("Line 1–5:", True), (" Attempts to send the write to all 3 replicas with a strict 50 ms timeout.", False)],
        [("Line 6–8:", True), (" In ", False), ("CP", True), (" mode, if fewer than 2 replicas confirm (e.g., during a partition), it raises an error instead of risking ", False), ("split-brain", True), (".", False)],
        [("Line 9:", True), (" In ", False), ("AP", True), (" mode, even 1 reachable replica succeeds immediately and syncs later.", False)],
    ])
    b.add_diagram(8, "Quorum code trace: 2 ACKs pass CP safely; 1 ACK triggers a safe CP rejection.")

    # 14. Error handling and testing (Diagram -> IMG_09)
    b.add_h2("14. Error handling and testing")
    b.add_body([
        ("How do engineers verify a database actually honors its CAP claims? ", False),
        ("First,", True),
        (" run fault-injection tools (like Jepsen) that deliberately sever network links between nodes while hammering the cluster with reads and writes [2]. ", False),
        ("Second,", True),
        (" record every client operation and its timestamps, then check whether any read ever returned stale data (", False),
        ("Linearizability", True),
        (" violation). ", False),
        ("Third,", True),
        (" heal the partition and verify AP nodes converge cleanly without silently dropping writes.", False),
    ])
    b.add_diagram(9, "Jepsen-style verification: inject network cuts, record operations, and audit consistency invariants.")

    # 15. Going deeper (Diagram -> IMG_10)
    b.add_h2("15. Going deeper")
    b.add_body([
        ("Real senior architectures rarely force an entire company into one global CAP bucket. ", False),
        ("Instead,", True),
        (" they split by feature [2][3]: payment ledgers and inventory locks run on ", False),
        ("PC/EC", True),
        (" databases, while activity feeds, analytics counters, and product catalogs run on ", False),
        ("PA/EL", True),
        (" stores. Even better, tunable databases let each individual query choose ", False),
        ("QUORUM", True),
        (" (strict) vs. ", False),
        ("LOCAL_ONE", True),
        (" (ultra-fast).", False),
    ])
    b.add_diagram(10, "Per-feature PACELC: strict PC/EC for money, fast PA/EL for social feeds.")

    # 16. Common beginner mistakes (Table)
    b.add_h2("16. Common beginner mistakes")
    b.add_body([
        ("Avoid these four classic CAP/PACELC misunderstandings in interviews:", False),
    ])
    b.add_table(
        [
            ["Mistake", "Why It Is Wrong", "Correct Mental Model"],
            ["Claiming 'My system is CA'", "Networks always partition eventually; CA is impossible across nodes.", "Always classify distributed stores as CP or AP (and PACELC)."],
            ["Confusing CAP C with ACID C", "ACID C means schema/balance constraints; CAP C means Linearizability.", "CAP C = every read sees the latest write [2]."],
            ["Thinking CP means 'always offline'", "CP only blocks writes/reads on the minority side during a partition.", "With a majority quorum, CP stays 100% up on the majority side."],
            ["Ignoring normal-mode latency", "CAP says nothing about healthy networks.", "Use PACELC to reason about Latency vs. Consistency every day [3]."],
        ],
        [185.0, 263.0, 250.0],
    )

    # 17. Close relatives (Table)
    b.add_h2("17. Close relatives")
    b.add_body([
        ("How CAP and PACELC relate to other distributed guarantees:", False),
    ])
    b.add_table(
        [
            ["Model / Law", "Focus", "Relation to CAP / PACELC"],
            ["BASE (Basically Available, Soft state, Eventually consistent)", "AP / EL philosophy.", "Describes the opposite end of strict ACID."],
            ["FLP Impossibility", "Consensus in async networks.", "Theoretical root behind why partitions force hard choices."],
            ["Consistency Spectrum", "Linearizable -> Causal -> Eventual.", "Explains finer shades of C beyond binary CP/AP."],
            ["Quorums (W + R > N)", "Voting math across replicas.", "The practical knob that tunes PACELC in Dynamo/Cassandra."],
        ],
        [205.0, 213.0, 280.0],
    )

    # 18. When to use it and trade-offs (Table)
    b.add_h2("18. When to use it and trade-offs")
    b.add_body([
        ("Use this quick comparison when picking your database mode:", False),
    ])
    b.add_table(
        [
            ["Dimension", "CP / EC (Consistency First)", "AP / EL (Availability & Speed First)"],
            ["During Partition", "Minority side returns error; zero stale reads.", "All nodes stay writable; replicas diverge briefly."],
            ["Normal Latency", "Higher (waits for quorum / cross-AZ sync).", "Ultra-low (local node replies immediately)."],
            ["Conflict Handling", "None needed — single linear order.", "Must resolve conflicts later (LWW, CRDTs)."],
            ["Best Use Cases", "Payments, banking, seat booking, auth locks.", "Feeds, metrics, shopping carts, caches, likes."],
        ],
        [140.0, 279.0, 279.0],
    )

    # 19. Questions an interviewer may ask (Table)
    b.add_h2("19. Questions an interviewer may ask")
    b.add_body([
        ("CAP and PACELC come up in almost every senior system design interview:", False),
    ])
    b.add_table(
        [
            ["Interview Question", "Strong Plain-English Answer"],
            ["Why can't a distributed database be CA?", "Because network partitions (P) are inevitable in real networks. When a partition happens, you must choose either Consistency (CP) or Availability (AP) [1]."],
            ["Why did PACELC replace CAP as a more useful model?", "CAP only describes rare network outages. PACELC adds 'Else Latency vs. Consistency' to describe the everyday speed vs. freshness trade-off when the network is healthy [3]."],
            ["Which would you pick for a ticket-booking system vs. a Twitter feed?", "Ticket booking needs PC/EC so two people never buy the same seat. A Twitter feed works great on PA/EL because seeing a tweet 2 seconds late is harmless."],
            ["How do Dynamo-style databases switch between CP and AP?", "By tuning W and R quorums: W + R > N enforces overlap for strong consistency, while W=1, R=1 optimizes for low latency and high availability [2]."],
        ],
        [248.0, 450.0],
    )

    # 20. Check yourself (Table)
    b.add_h2("20. Check yourself")
    b.add_body([
        ("Check your grasp of CAP and PACELC:", False),
    ])
    b.add_table(
        [
            ["Self-Test Question", "Answer"],
            ["1. What does the 'E' in PACELC stand for?", "Else — meaning normal operation when there is NO network partition [3]."],
            ["2. In a 3-node CP cluster, if 1 node disconnects, can the other 2 still serve writes?", "Yes! Because 2 of 3 form a majority quorum; only the isolated 1-node minority stops serving."],
            ["3. Why is Google Spanner classified as PC/EC?", "It prioritizes Consistency both during partitions (PC) and during normal operations (EC) [3]."],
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
            ["[1]", "Seth Gilbert & Nancy Lynch, 'Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services' (ACM SIGACT News, 2002)", "Formal proof of the CAP Theorem and definitions of Linearizability, Availability, and Partitions."],
            ["[2]", "Martin Kleppmann, Designing Data-Intensive Applications (O'Reilly, 2017), Chapter 9", "Linearizability, CAP critique, quorums, and distributed consensus."],
            ["[3]", "Daniel J. Abadi, 'Consistency Tradeoffs in Modern Distributed Database System Design' (IEEE Computer, 2012)", "Original formulation of the PACELC Theorem (PC/EC, PA/EL, PC/EL, PA/EC)."],
            ["[4]", "Eric Brewer, 'CAP Twelve Years Later: How the Rules Have Changed' (IEEE Computer, 2012)", "Clarifying why CA is misleading and how systems recover after partitions heal."],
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
        catalog_row_idx=6,
        build_note_fn=build_note,
        diagram_specs=diagram_specs_for_engine,
        svg_wrap_fn=lambda t, b: "",
        expected_tables=11,
    )

    apply_post_styles_and_highlights(HEADING_TITLE)
    print(f"COMPLETE: {HEADING_TITLE} in {TAB_ID}!", flush=True)


if __name__ == "__main__":
    main()
