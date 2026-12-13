import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

TAB_ID = "t.p30lrnph23z8"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
WORDS_BG_RGB = {"red": 0.9411765, "green": 0.972549, "blue": 1.0}
WORDS_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.11372549, "green": 0.30588236, "blue": 0.84705883}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 4, "unit": "PT"},
}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}

HIGHLIGHTS = [
    "Partition", "Offset", "Consumer Group", "Zero-Copy", "sendfile()",
    "OS Page Cache", "sequential disk I/O", "In-Sync Replicas (ISR)", "acks=all", "rebalance",
]


def _p(*segs):
    return list(segs)


STEPS_PROSE = {
    1: [
        _p(("Why this matters so much:", True), (" Traditional message queues slow down when millions of events arrive per second, and they delete each message the moment one worker reads it. Apache Kafka powers real-time pipelines at LinkedIn, Uber, Netflix, and banks because three internal mechanisms—", False), ("Partition", True), ("ed commit logs, ", False), ("Consumer Group", True), ("s, and ", False), ("Zero-Copy", True), (" disk-to-network streaming—let it move millions of messages per second on ordinary hard drives without losing data [1][2].", False)),
        _p(("First, ", True), ("Append-Only ", True), ("Partition", True), ("ed Commit Logs and ", True), ("Offset", True), ("s:", True), (" A Kafka topic (a named event stream like `orders`) is split into multiple numbered ", False), ("Partition", True), ("s (`P0`, `P1`, `P2`) spread across different broker servers [1][2]. Each partition is an append-only log file on disk: new messages are always added to the very end and given a sequential integer ", False), ("Offset", True), (" (`0, 1, 2, 3...`, like numbered pages in a diary). Unlike a classic queue, reading a message does NOT erase it! Messages stay on disk for a retention window (for example, 7 days), letting teams rewind and replay history anytime.", False)),
        _p(("Second, ", True), ("Partition Keys and Parallel Ordering:", True), (" When a producer (an app sending events) publishes a message, it can attach a key such as `user_42`. Kafka runs `hash(key) % num_partitions` so every event for `user_42` lands in the exact same partition in strict time order, while different users spread across all partitions for parallel speed [1][2].", False)),
        _p(("Third, ", True), ("Consumer Group", True), ("s (Queues + Pub/Sub in One Model):", True), (" Every reading app joins a named ", False), ("Consumer Group", True), (" (like `billing-workers` or `analytics-workers`). Inside ONE group, Kafka assigns each partition to at most one consumer at a time—scaling up to `P` parallel workers with zero duplicate work. Across DIFFERENT groups, each group tracks its own independent ", False), ("Offset", True), (" bookmark, so two teams read the exact same stream at their own pace without interfering [1][2].", False)),
        _p(("Fourth, ", True), ("Zero-Copy", True), (" (", True), ("sendfile()", True), (") and ", True), ("Sequential Disk I/O", True), (":", True), (" How does disk-backed Kafka run as fast as RAM? Two OS tricks explain it [1][3]. First, appending to the end of a file is ", False), ("sequential disk I/O", True), (" (writing in one straight line instead of jumping randomly around a disk), which goes straight into the ", False), ("OS Page Cache", True), (" (spare RAM the Linux kernel uses to keep recent disk files hot). Second, traditional servers copy bytes 4 times across kernel and app memory. Kafka uses Linux's ", False), ("sendfile()", True), (" ", False), ("Zero-Copy", True), (" syscall (a direct request to the OS kernel), which hands bytes straight from Page Cache to the network card via DMA (Direct Memory Access—hardware moving bytes without bothering the CPU) [1][3].", False)),
        _p(("Fifth, ", True), ("Replication and ", True), ("In-Sync Replicas (ISR)", True), (":", True), (" Each partition has one Leader broker and `N-1` Follower brokers copying its log. Followers that are completely caught up belong to the ", False), ("In-Sync Replicas (ISR)", True), (" set. Setting ", False), ("acks=all", True), (" with `min.insync.replicas=2` ensures a write is only confirmed after at least two healthy brokers safely store it [2][4].", False)),
        _p(("What this is NOT:", True), (" Kafka is not a SQL database (you cannot run `SELECT * WHERE email = ...` without scanning), and it is not built for millions of tiny per-user queues.", False)),
    ],
    2: [
        _p(("Words you need:", True), (" ", False), ("Broker", True), (" = one Kafka server storing partition files on disk. ", False), ("Consumer Lag", True), (" = how many messages behind the latest offset a consumer group currently is. ", False), ("Retention", True), (" = how long (e.g., 7 days) Kafka keeps messages before deleting old segments.", False)),
        _p(("Let us walk through ", False), ("two real-world examples", True), (" so you see Partitions, Consumer Groups, and Zero-Copy in action.", False)),
        _p(("Example 1 — Ride-Hailing GPS & Surge Pricing (Uber):", True), (" ", False), ("Step 1:", True), (" Driver #99's phone emits a GPS ping every 3 seconds. ", False), ("Step 2:", True), (" The Producer sets `key = driver_99`, hashing it to `Partition 2` so Driver #99's route stays in exact time order. ", False), ("Step 3:", True), (" The Broker appends the batch sequentially into its ", False), ("OS Page Cache", True), (" and copies it to ISR followers. ", False), ("Step 4:", True), (" Two separate Consumer Groups (`live-map` and `surge-pricing`) both read `Partition 2` independently via ", False), ("Zero-Copy", True), ("—so heavy pricing math never slows down the rider's live map!", False)),
        _p(("Example 2 — E-Commerce Bug Replay (Shopify / Amazon):", True), (" Suppose the `email-receipts` group ships a bug at 2:00 PM that breaks receipt formatting for 30 minutes. Because Kafka keeps messages for 7 days, the team fixes the bug at 2:30 PM, resets `email-receipts`'s ", False), ("Offset", True), (" back to 2:00 PM, and replays every missed order cleanly—without touching `warehouse-shipping`!", False)),
        _p(("What breaks without it:", True), (" Classic queues erase messages after 1 read, forcing duplicate queues per team and making bug replay impossible. ", False), ("What changes with it:", True), (" LinkedIn, Uber, and Netflix process trillions of daily events with full replayability [1][2].", False)),
        _p(("What to notice:", True), (" ", False), ("First,", True), (" keys guarantee per-entity order. ", False), ("Second,", True), (" separate Consumer Groups never block each other. ", False), ("Third,", True), (" offsets turn bug recovery into rewinding a bookmark.", False)),
    ],
    3: [
        _p(("Kafka sits at the asynchronous event backbone of ", False), ("High-Level Design (HLD)", True), (", decoupling fast user-facing APIs from slower downstream workers, search indexers, and real-time analytics.", False)),
        _p(("In simple words, whenever one user click (like placing an order) must trigger five downstream jobs—email, inventory, search, fraud, and analytics—Kafka lets the API publish one event and return `200 OK` immediately while every downstream service reads at its own speed.", False)),
        _p(("For example, an online store writes the order to Postgres, publishes an `OrderPlaced` event to Kafka, and returns the receipt in 30 ms while slower email and warehouse systems consume that event asynchronously.", False)),
    ],
    4: [
        _p(("Before diving deeper into Kafka's internals, make sure these four foundational terms feel crystal clear—every concept in this note builds on them.", False)),
        _p(("First, Topic vs. Partition:", True), (" A Topic is a named stream (like `payments`), whereas a ", False), ("Partition", True), (" is one ordered physical shard on disk. Think of a Topic as a highway and Partitions as parallel lanes—more lanes let more cars drive side by side.", False)),
        _p(("Second, Offset:", True), (" A permanently increasing number (`0, 1, 2...`) on each record in a partition. Each Consumer Group saves its current offset bookmark so restarts resume cleanly without losing their place.", False)),
        _p(("Third, Producer vs. Consumer:", True), (" Producers push batched events into partitions; Consumers pull batches from partitions at their own safe pace (pull-based flow control).", False)),
        _p(("Fourth, Broker & Syscall:", True), (" A Broker is one Kafka server. A syscall (system call) is simply a request a program sends to the Linux operating system kernel to read disk or send network packets [2][3].", False)),
    ],
    5: [
        _p(("Apache Kafka was created at LinkedIn around 2010–2011 because existing enterprise queues (like ActiveMQ) choked on random disk seeks when tracking billions of daily page views and clicks.", False)),
        _p(("In simple words, Jay Kreps, Neha Narkhede, and Jun Rao threw out traditional queue deletion and built a distributed commit log directly on top of the Linux ", False), ("OS Page Cache", True), (" and ", False), ("sendfile()", True), ("—and later replaced ZooKeeper with Kafka's built-in KRaft consensus [2][4].", False)),
    ],
    6: [
        _p(("Jay Kreps named the system after writer Franz Kafka because it was 'a system optimized for writing'—and every internal term describes its physical log mechanics.", False)),
        _p(("In other words, knowing why a ", False), ("Partition", True), (", ", False), ("Offset", True), (", or ", False), ("Zero-Copy", True), (" has its name gives you an instant mental map of how bytes flow through the broker.", False)),
    ],
    7: [
        _p(("Traditional message queues were built for low-volume task delivery, not massive multi-team event streaming. When traffic hits hundreds of thousands of events per second, classic queues hit three painful walls [1][2].", False)),
        _p(("First, Destructive Reads:", True), (" Classic queues delete each message as soon as one worker reads it—so if Billing, Fraud, and Analytics all need the same event, you must duplicate it into three separate queues. ", False), ("Second, No Replayability:", True), (" If a consumer deploys a bug, the lost messages are gone forever.", False)),
        _p(("Third, Memory-Copy & Context-Switch Bottlenecks:", True), (" A context switch happens every time the CPU pauses your app to jump into the OS kernel and back. Copying every message 4 times across kernel/user space and seeking randomly across disk burns CPU and stalls under backlogs. Kafka's partitioned log + ", False), ("Zero-Copy", True), (" solves all three at once [1][3].", False)),
        _p(("For example, during a Black Friday traffic spike, a classic queue that swaps to slow random disk can freeze producers completely, whereas Kafka keeps writing sequentially at hundreds of megabytes per second.", False)),
    ],
    8: [
        _p(("Compare a traditional queue to a kitchen spike of paper sticky notes: the moment one cook grabs a note and cooks the burger, the note goes in the trash—nobody else can read it, and if 3 departments need the order, a clerk must re-type it 3 times!", False)),
        _p(("Now think of Kafka as a row of ", False), ("numbered ledger books", True), (" (", False), ("Partition", True), ("s), where every event is written on the next numbered line (", False), ("Offset", True), (") and kept for 7 days.", False)),
        _p(("Team A can read line #500 while Team B reads line #200 without erasing each other's pages—and a smooth photocopy chute (", False), ("Zero-Copy", True), (") slides pages straight to the delivery trucks without anyone re-typing a single word!", False)),
        _p(("For example, if a new Analytics team joins the company on Friday, they can read Monday's pages from line #0 without asking the Billing team for a copy.", False)),
    ],
    9: [
        _p(("Kafka shines whenever you have high-volume event streams, multiple independent consumers, or need strict per-key ordering with multi-day replayability [1][2].", False)),
        _p(("For example, Netflix uses Kafka for live playback telemetry, Uber uses it for driver GPS & surge pricing, and banks use it for Change Data Capture (CDC) and real-time fraud detection.", False)),
    ],
    10: [
        _p(("Five cooperating internal components power every Kafka cluster [2][4]: Producers (which batch and hash keys), Brokers (which store sequential log segments in ", False), ("OS Page Cache", True), ("), ", False), ("In-Sync Replicas (ISR)", True), (" (which protect against crashes), Consumer Groups (which pull and bookmark offsets), and the KRaft Controller (which manages cluster metadata).", False)),
        _p(("In simple words, Producers push batched bytes, Brokers append them sequentially, and Consumer Groups pull batches while saving their offset bookmarks.", False)),
    ],
    11: [
        _p(("Let us trace a single event from the Producer's memory all the way to a Consumer Group's committed offset.", False)),
        _p(("First,", True), (" the Producer buffers events briefly (`linger.ms=5`) into a compressed batch and sends it to the ", False), ("Partition", True), (" Leader broker. ", False), ("Second,", True), (" the Leader appends the batch sequentially into its ", False), ("OS Page Cache", True), (" and waits for its ", False), ("In-Sync Replicas (ISR)", True), (" followers to copy and confirm (`acks=all`).", False)),
        _p(("Third,", True), (" a Consumer inside `billing-group` pulls from the Leader, receiving bytes straight from Page Cache via ", False), ("sendfile()", True), (". ", False), ("Fourth,", True), (" after saving the order to its database, the consumer commits ", False), ("Offset", True), (" `411` into Kafka's `__consumer_offsets` topic—so a restart never loses its place [2].", False)),
        _p(("For example, if the consumer pod crashes right before committing `411`, the next pod resumes at `410` and re-processes safely using an idempotent database insert.", False)),
    ],
    12: [
        _p(("Why does ", False), ("Zero-Copy", True), (" (", False), ("sendfile()", True), (") make such an enormous speed difference inside a Linux broker [1][3]?", False)),
        _p(("In a standard server, sending bytes from disk to the network performs four data copies and four CPU context switches: (1) Disk -> Kernel Page Cache via DMA (hardware transfer), (2) Kernel -> App User-Space RAM (CPU copy), (3) App RAM -> Kernel Socket Buffer (CPU copy), and (4) Socket Buffer -> Network Card via DMA.", False)),
        _p(("With Kafka's ", False), ("sendfile()", True), (" syscall, steps 2 and 3 vanish completely! The broker tells the Linux kernel to stream bytes straight from the ", False), ("OS Page Cache", True), (" to the network card via DMA. When consumers are caught up, those bytes are ALREADY hot in RAM—so the disk isn't even touched and CPU usage stays tiny [1][3]!", False)),
        _p(("For example, one mid-sized Kafka broker can saturate a 10 Gbps network card serving 10 different Consumer Groups simultaneously from the exact same cached Page Cache bytes.", False)),
    ],
    13: [
        _p(("Here is a production-safe Python Producer + Consumer pattern showing ", False), ("acks=all", True), (", key-based partition ordering, and manual offset commits after database writes.", False)),
        _p(("Notice why we turn OFF auto-commit (`enable_auto_commit=False`): if you auto-commit every 5 seconds before your database write finishes and the pod crashes, you silently lose messages! Always commit manually after your idempotent DB save succeeds.", False)),
    ],
    14: [
        _p(("Distributed brokers fail, disks fill up, and consumers crash mid-batch—so testing failure recovery is essential before launch [2][4].", False)),
        _p(("First, Test Broker Failover:", True), (" Kill one partition Leader broker mid-stream and verify that an ISR follower takes over cleanly within seconds with zero lost `acks=all` messages (requires `replication.factor >= 3` and `min.insync.replicas = 2`).", False)),
        _p(("Second, Test Consumer ", True), ("rebalance", True), (" & Poison Pills:", True), (" Scale consumer pods up and down to verify Cooperative Sticky Rebalancing moves partitions without freezing the whole group, and route corrupted/unparseable events to a Dead-Letter Topic (a side quarantine topic for bad records) so one bad JSON message never blocks a partition forever!", False)),
        _p(("Third, Monitor Consumer Lag:", True), (" Alert whenever Consumer Lag grows steadily—it is your earliest warning that consumers are slower than producers or stuck on a slow database.", False)),
    ],
    15: [
        _p(("Two senior-level Kafka features turn it from a simple pipe into a stateful backbone: Cooperative Sticky Rebalancing and Log Compaction [2][4].", False)),
        _p(("First, Stop-the-World vs. Cooperative Sticky ", True), ("rebalance", True), (":", True), (" Older Kafka versions paused *every* consumer in a group whenever one pod restarted ('eager rebalance'). Modern Cooperative Sticky Rebalancing only revokes and moves the few partitions needed by the new pod—keeping 90% of consumers running with zero pause.", False)),
        _p(("Second, Log Compaction:", True), (" Instead of deleting events after 7 days, a compacted topic keeps at least the *latest* value for every key forever—turning a Kafka topic into a durable changelog that new services can replay from offset `0` to rebuild their local cache or database!", False)),
        _p(("For example, a `user-profiles` compacted topic lets a brand-new Search service spin up and replay every user's latest profile cleanly without querying the primary SQL database.", False)),
    ],
    16: [
        _p(("Most Kafka outages come from misconfiguring partition counts, replication durability (`acks`), or consumer auto-commits.", False)),
        _p(("In simple words, never run `acks=1` on financial data, never add more consumers than partitions inside one group, and never leave `enable_auto_commit=True` when writing to a database.", False)),
    ],
    17: [
        _p(("Kafka's partitioned commit-log design inspired several cloud-native siblings—each trading operational control vs. managed simplicity [1][2].", False)),
        _p(("For example, AWS Kinesis Data Streams uses the same partitioned-shard model as a managed AWS service, whereas RabbitMQ and SQS use classic destructive queues when you only need simple 1-to-1 job dispatch.", False)),
    ],
    18: [
        _p(("Kafka is a powerhouse for high-throughput, replayable streams—but overkill for a tiny background email queue.", False)),
        _p(("Use this comparison to decide cleanly between Kafka's partitioned log and simpler managed queues.", False)),
    ],
    19: [
        _p(("Senior interviewers love testing whether you actually understand *why* Kafka is fast (sequential I/O + Page Cache + `sendfile()` Zero-Copy) and how Consumer Groups scale.", False)),
        _p(("Practice explaining these four answers out loud in plain, beginner-friendly English.", False)),
    ],
    20: [
        _p(("Test your mastery of Kafka internals with these three quick checks before moving on—if you can explain why `sendfile()` skips user-space memory and why 10 consumers cannot speed up a 4-partition topic, you are ready!", False)),
    ],
}


def main():
    p0 = SCRATCH / "msg_5_2_r68_pre.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    # Locate prose slots inside 5.2 (Steps 1..20)
    slots = []
    in_5_2 = False
    cur_step = None
    step_els = []

    def flush():
        if not in_5_2 or cur_step not in STEPS_PROSE or not step_els:
            return
        leading_p = []
        for el in step_els:
            if "table" in el:
                break
            p = el.get("paragraph", {})
            has_img = any("inlineObjectElement" in e for e in p.get("elements", []))
            is_code = any(r.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily") == "Consolas" for r in p.get("elements", []))
            if has_img or is_code:
                break
            leading_p.append(el)
        if leading_p:
            slots.append((leading_p[0]["startIndex"], leading_p[-1]["endIndex"], cur_step))

    for el in body:
        if "paragraph" in el:
            st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
            txt = ne.para_text(el).strip()
            if st == "HEADING_1":
                flush()
                cur_step = None
                step_els = []
                in_5_2 = (txt[:3] == "5.2")
            elif in_5_2 and st == "HEADING_2":
                flush()
                step_els = []
                m0 = txt.split(".")[0]
                cur_step = int(m0) if m0.isdigit() else None
            elif in_5_2 and cur_step is not None:
                step_els.append(el)
        elif "table" in el and in_5_2 and cur_step is not None:
            step_els.append(el)
    flush()

    assert len(slots) == 20, f"Expected 20 prose slots in 5.2, got {len(slots)}"
    slots.sort(key=lambda x: x[0], reverse=True)

    reqs = []
    for ds, de, sn in slots:
        paras = STEPS_PROSE[sn]
        full_text = "\n".join("".join(s for s, _ in segs) for segs in paras)
        meta = []
        pos = 0
        for idx_p, segs in enumerate(paras):
            rs = pos
            ptxt = "".join(s for s, _ in segs)
            pos += len(ptxt)
            meta.append((rs, pos + 1, segs))
            if idx_p < len(paras) - 1:
                pos += 1

        reqs.extend([
            {"deleteContentRange": {"range": {"startIndex": ds, "endIndex": de - 1, "tabId": TAB_ID}}},
            {"insertText": {"location": {"index": ds, "tabId": TAB_ID}, "text": full_text}},
            {
                "updateParagraphStyle": {
                    "range": {"startIndex": ds, "endIndex": ds + len(full_text) + 1, "tabId": TAB_ID},
                    "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "alignment": "START", "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}},
                    "fields": "namedStyleType,alignment,spaceAbove,spaceBelow,shading,borderLeft",
                }
            },
            {
                "updateTextStyle": {
                    "range": {"startIndex": ds, "endIndex": ds + len(full_text), "tabId": TAB_ID},
                    "textStyle": {"bold": False, "italic": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}},
                    "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
                }
            },
        ])
        for rs, re_end, segs in meta:
            s, e = ds + rs, ds + re_end
            ptxt = "".join(t for t, _ in segs)
            if ptxt.strip().startswith("Words you need:"):
                reqs.append({
                    "updateParagraphStyle": {
                        "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                        "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": WORDS_BG_RGB}}}, "borderLeft": WORDS_BORDER},
                        "fields": "shading,borderLeft",
                    }
                })
            cur = s
            for seg_txt, is_bold in segs:
                if is_bold and seg_txt:
                    reqs.append({
                        "updateTextStyle": {
                            "range": {"startIndex": cur, "endIndex": cur + len(seg_txt), "tabId": TAB_ID},
                            "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}},
                            "fields": "bold,foregroundColor",
                        }
                    })
                cur += len(seg_txt)
            for phrase in HIGHLIGHTS:
                idx = ptxt.find(phrase)
                if idx != -1:
                    reqs.append({
                        "updateTextStyle": {
                            "range": {"startIndex": s + idx, "endIndex": s + idx + len(phrase), "tabId": TAB_ID},
                            "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}},
                            "fields": "backgroundColor",
                        }
                    })

    ops = [{"op": "raw", "raw_request": r} for r in reqs]
    bf = SCRATCH / "msg_5_2_r68_ops.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(f"[5.2] Sending {len(ops)} Rule 68/70 expansion ops...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {TAB_ID}'), flush=True)


if __name__ == "__main__":
    main()
