import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH


def cell_text(cell) -> str:
    return "".join(
        r.get("textRun", {}).get("content", "")
        for pe in cell.get("content", [])
        if "paragraph" in pe
        for r in pe["paragraph"].get("elements", [])
    ).strip()


def append_catalog_row(tab_id: str, table_idx: int, col_texts: list[str], tag: str):
    ne.TAB_ID = tab_id
    p = SCRATCH / f"add_attr_{tag}_{tab_id}.json"
    ne.dump_live(p)
    doc = ne.load_json(p)
    body = doc.get("body", doc).get("content", [])
    tables = [el for el in body if "table" in el]
    tbl_el = tables[table_idx]
    tbl = tbl_el["table"]
    rows = tbl["tableRows"]
    # Check if 1.11 already exists
    for r in rows:
        if cell_text(r["tableCells"][0]) == col_texts[0]:
            print(f"[{tab_id}] Row {col_texts[0]} already exists. Skipping row insert.", flush=True)
            return

    last_row_idx = len(rows) - 1
    tbl_start = tbl_el["startIndex"]
    ops1 = [{"op": "raw", "raw_request": {"insertTableRow": {
        "tableCellLocation": {
            "tableStartLocation": {"index": tbl_start, "tabId": tab_id},
            "rowIndex": last_row_idx,
            "columnIndex": 0,
        },
        "insertBelow": True,
    }}}]
    f1 = SCRATCH / f"add_row_{tag}_{tab_id}.json"
    f1.write_text(json.dumps(ops1, indent=2), encoding="utf-8")
    print(f"[{tab_id}] Inserting row below row {last_row_idx} in table {table_idx}...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{f1}" --tab {tab_id}'), flush=True)

    # Re-dump to get exact cell startIndex values of the new row
    p2 = SCRATCH / f"add_attr_{tag}_{tab_id}_post.json"
    ne.dump_live(p2)
    doc2 = ne.load_json(p2)
    body2 = doc2.get("body", doc2).get("content", [])
    tbl2 = [el for el in body2 if "table" in el][table_idx]["table"]
    new_row = tbl2["tableRows"][-1]

    ops2 = []
    # Insert highest cell index -> lowest so indices stay valid
    cells_desc = sorted(
        [(ci, new_row["tableCells"][ci]["content"][0]["startIndex"], col_texts[ci]) for ci in range(len(col_texts))],
        key=lambda x: x[1],
        reverse=True,
    )
    for ci, s_idx, txt in cells_desc:
        ops2.append({"op": "insert", "start": s_idx, "text": txt})
        style = {"op": "style", "start": s_idx, "end": s_idx + len(txt), "font_size": 10}
        if ci == 0:
            style["bold"] = True
            style["text_color"] = "#302E82"
        elif ci == 2:
            style["bold"] = True
            style["text_color"] = "#475469"
        else:
            style["bold"] = False
            style["text_color"] = "#202124"
        ops2.append(style)

    f2 = SCRATCH / f"fill_row_{tag}_{tab_id}.json"
    f2.write_text(json.dumps(ops2, indent=2), encoding="utf-8")
    print(f"[{tab_id}] Populating row {col_texts[0]}...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{f2}" --tab {tab_id}'), flush=True)


def add_attributes_section_to_ds():
    tab_id = "t.wtjk7egjht0y"
    ne.TAB_ID = tab_id
    p = SCRATCH / "ds_attr_pre.json"
    ne.dump_live(p)
    doc = ne.load_json(p)
    body = doc.get("body", doc).get("content", [])

    # 1. Update 10 Topics -> 11 Topics & Third, How These 10 Topics Fit Together
    ops_hdr = []
    for el in body:
        if "paragraph" not in el:
            continue
        t = ne.para_text(el)
        s = el["startIndex"]
        if t == "Pillar 1 Catalog: Distributed Systems Foundations (10 Topics)":
            pos = s + t.index("10 Topics")
            ops_hdr.append({"op": "delete-range", "start": pos, "end": pos + len("10 Topics")})
            ops_hdr.append({"op": "insert", "start": pos, "text": "11 Topics"})
        elif t.startswith("Third, How These 10 Topics Fit Together:"):
            new_p = (
                "Third, How These 11 Topics & 8 Core Attributes Fit Together: "
                "Every distributed system balances 8 core attributes: Consistency (all servers agree on the same data), "
                "Availability (the system still answers requests when parts fail), Partition Tolerance (keeping running when "
                "network cables break), Latency (how fast a single request finishes), Durability (saved data is never lost), "
                "Reliability (always doing the right job despite errors), Fault Tolerance (auto-recovering without human help), "
                "and Scalability (growing to handle more users). Topics 1.1–1.5 cover scaling math, latency, capacity, and "
                "availability; 1.6–1.10 cover CAP, consistency, clocks, quorums, and consensus; and 1.11 ties together "
                "Durability, Reliability, and Fault Tolerance."
            )
            ops_hdr.append({"op": "delete-range", "start": s, "end": el["endIndex"] - 1})
            ops_hdr.append({"op": "insert", "start": s, "text": new_p})
            ops_hdr.append({"op": "style", "start": s, "end": s + len("Third, How These 11 Topics & 8 Core Attributes Fit Together:"), "bold": True, "font_size": 11, "text_color": "#202124"})
            ops_hdr.append({"op": "style", "start": s + len("Third, How These 11 Topics & 8 Core Attributes Fit Together:"), "end": s + len(new_p), "bold": False, "font_size": 11, "text_color": "#202124"})

    # Apply highest-to-lowest
    if ops_hdr:
        # Sort delete/insert pairs? Actually 1814 is after 1291, so do 1814 first then 1291
        # Let's sort by start descending? Careful: style ops share start with insert. Easier: run in two tiny batches or reverse by paragraph!
        ops_hdr_sorted = []
        # Group by paragraph: 1814 first, then 1291
        p1814 = [o for o in ops_hdr if o["start"] >= 1800]
        p1291 = [o for o in ops_hdr if o["start"] < 1800]
        ops_hdr_sorted.extend(p1814)
        ops_hdr_sorted.extend(p1291)
        fh = SCRATCH / "ds_attr_hdr_ops.json"
        fh.write_text(json.dumps(ops_hdr_sorted, indent=2), encoding="utf-8")
        print("[t.wtjk7egjht0y] Updating Pillar Overview & Catalog count (10 -> 11)...", flush=True)
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{fh}" --tab {tab_id}'), flush=True)

    # 2. Append 1.11 to Table 0
    append_catalog_row(
        tab_id,
        0,
        [
            "1.11",
            "Durability, Reliability & Fault Tolerance (Redundancy, Backups & Failover)",
            "Planned",
            "How systems keep saved data safe from loss (durability), work correctly despite errors (reliability), and auto-recover from broken hardware or networks (fault tolerance).",
        ],
        "ds_cat",
    )

    # 3. Insert 'The 8 Core Distributed System Attributes (Quick Map)' before 'How the topics relate'
    p3 = SCRATCH / "ds_attr_pre_insert.json"
    ne.dump_live(p3)
    doc3 = ne.load_json(p3)
    body3 = doc3.get("body", doc3).get("content", [])
    already = any("paragraph" in el and ne.para_text(el).strip() == "The 8 Core Distributed System Attributes (Quick Map)" for el in body3)
    if already:
        print("[t.wtjk7egjht0y] Attributes section already present. Skipping insert.", flush=True)
        return

    rel_el = next((el for el in body3 if "paragraph" in el and ne.para_text(el).strip() == "How the topics relate"), None)
    assert rel_el is not None, "Could not find 'How the topics relate' in t.wtjk7egjht0y!"
    ins_idx = rel_el["startIndex"]

    b = ne.BatchNoteBuilder()
    b.add_h2("The 8 Core Distributed System Attributes (Quick Map)")
    b.add_body([
        ("Why these 8 attributes organize this whole pillar: ", True),
        (
            "Imagine a hotel room booking app with one app server and three database replicas (copies: db1, db2, db3). "
            "When User 1 books room r1 and User 2 checks if r1 is free at the exact same moment, every design choice "
            "you make—writing to 1 copy vs. all 3, reading from 1 copy vs. a quorum (majority vote), or adding backup "
            "servers—trades off among these 8 core attributes:",
            False,
        ),
    ])
    b.add_table(
        [
            ["Attribute", "Plain-English Meaning", "Key Mechanisms & Trade-offs", "Covered In"],
            [
                "Consistency",
                "Every node (server) sees the exact same data in the same order after an update.",
                "Strong consistency (linearizable via Raft/Paxos/locks; slower writes or reads) vs. Eventual consistency (async replication + gossip; fast but briefly stale). Quorum rule: R + W > N.",
                "1.6, 1.7, 1.9",
            ],
            [
                "Availability",
                "The system keeps answering user requests even when some servers crash or fail.",
                "Read/write from 1 or a quorum of replicas, redundancy (spare parts), load balancing (splitting traffic), and automatic failover (switching to a backup).",
                "1.5, 1.6, 1.11",
            ],
            [
                "Partition Tolerance",
                "The system keeps working even when a network failure splits servers into isolated groups.",
                "Unavoidable in real networks. Forces the CAP trade-off: reject writes to protect accuracy (CP) or allow stale reads to stay online (AP) until the network heals.",
                "1.6",
            ],
            [
                "Latency",
                "The time delay between sending a request and receiving the response.",
                "Driven by physical distance, network congestion, CPU work, and data size. Cut via caching, CDNs (edge servers near users), data localization, and async queues.",
                "1.3, 1.4",
            ],
            [
                "Durability",
                "Once data is saved, it is never lost or corrupted—even if disks or whole servers die.",
                "Multi-node replication (copying data to other servers), write-ahead logs (WAL, crash-safe journals), and off-site backups. Trades write speed for safety.",
                "1.5, 1.11",
            ],
            [
                "Reliability",
                "The system consistently produces the right result despite hardware, network, software, or human errors.",
                "Combines redundancy, fault tolerance, replication, load balancing, and strict error handling so behavior stays predictable under stress.",
                "1.5, 1.11",
            ],
            [
                "Fault Tolerance",
                "The system detects broken components and recovers automatically without human help.",
                "Heartbeating (periodic 'I am alive' pings), health checks, automatic failover (switching to backup), and failback (restoring the repaired server).",
                "1.10, 1.11",
            ],
            [
                "Scalability",
                "The system handles growing users and data without slowing down or breaking.",
                "Vertical scaling (bigger single machine; simple but hits hardware limits + single point of failure) vs. Horizontal scaling (more machines; parallel but needs coordination).",
                "1.2",
            ],
        ],
        [115, 225, 238, 120],
    )
    b.add_body([
        ("How Write & Read Choices Shape Consistency vs. Latency (Hotel Booking Example): ", True),
        (
            "With N = 3 database replicas (W = replicas waited on for a write, R = replicas checked for a read), "
            "you get Strong Consistency whenever (R + W) > N, and Eventual Consistency otherwise:",
            False,
        ),
    ])
    b.add_table(
        [
            ["Write / Read Strategy", "How It Works", "Attribute Trade-off"],
            [
                "Serial Sync Writes (W = 3)",
                "Server writes db1 -> waits for ack -> writes db2 -> waits -> writes db3 -> replies to user.",
                "Strongest durability & consistency, but very high write latency.",
            ],
            [
                "Serial Async / Parallel Async (W = 1 or k)",
                "Server writes db1 (or fires all 3 in parallel), gets 1 or k acks, replies immediately, updates rest in background.",
                "Low write latency & high availability, but briefly stale reads on other replicas.",
            ],
            [
                "Queue-Backed Writes (e.g., Kafka)",
                "Server writes event to a durable message queue and acks user; consumers update db1..db3 asynchronously.",
                "Lowest latency and highest write throughput; eventual consistency.",
            ],
            [
                "Read Quorum vs. 1 vs. All (R = 1, 2, or 3)",
                "Reading 1 replica is fastest (can be stale); reading all N is slowest; reading a quorum (R + W > N) balances both.",
                "Balances read latency against strong vs. eventual consistency.",
            ],
        ],
        [170, 308, 220],
    )

    f_ops = SCRATCH / "ds_attr_insert_ops.json"
    f_ops.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"[t.wtjk7egjht0y] Inserting 8 Attributes section at {ins_idx} ({len(b.ops)} ops)...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{f_ops}" --index {ins_idx} --tab {tab_id}'), flush=True)

    # 4. Style the new HEADING_2 and reset any inherited HEADING_2 on body paragraphs
    p4 = SCRATCH / "ds_attr_post_insert.json"
    ne.dump_live(p4)
    doc4 = ne.load_json(p4)
    body4 = doc4.get("body", doc4).get("content", [])
    s_el = next((el for el in body4 if "paragraph" in el and ne.para_text(el).strip() == "The 8 Core Distributed System Attributes (Quick Map)"), None)
    e_el = next((el for el in body4 if "paragraph" in el and ne.para_text(el).strip() == "How the topics relate"), None)
    assert s_el and e_el
    style_ops = [ne.make_raw_para_style(s_el["startIndex"], s_el["endIndex"], shading_rgb=ne.H2_BG_RGB, border_left=ne.H2_BORDER)]
    for el in body4:
        ps = el.get("startIndex", 0)
        pe = el.get("endIndex", 0)
        if ps <= s_el["startIndex"] or ps >= e_el["startIndex"]:
            continue
        if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") != "NORMAL_TEXT":
            style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {
                "range": {"startIndex": ps, "endIndex": pe, "tabId": tab_id},
                "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                "fields": "namedStyleType",
            }}})
    fs = SCRATCH / "ds_attr_style_ops.json"
    fs.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(f"[t.wtjk7egjht0y] Applying {len(style_ops)} H2/NORMAL_TEXT style ops...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{fs}" --tab {tab_id}'), flush=True)


def update_outline_and_hld_root():
    # 1. Outline. (t.avot8g27g9t9): find table containing 1.10 and append 1.11
    ne.TAB_ID = "t.avot8g27g9t9"
    po = SCRATCH / "outline_attr_pre.json"
    ne.dump_live(po)
    doc_o = ne.load_json(po)
    body_o = doc_o.get("body", doc_o).get("content", [])
    tables_o = [el for el in body_o if "table" in el]
    ds_tbl_idx = next(
        idx for idx, el in enumerate(tables_o)
        if any(cell_text(r["tableCells"][0]) == "1.10" for r in el["table"]["tableRows"])
    )
    append_catalog_row(
        "t.avot8g27g9t9",
        ds_tbl_idx,
        [
            "1.11",
            "Durability, Reliability & Fault Tolerance (Redundancy, Backups & Failover)",
            "Planned",
            "How systems keep saved data safe from loss (durability), work correctly despite errors (reliability), and auto-recover from broken hardware or networks (fault tolerance).",
        ],
        "outline_ds",
    )

    # 2. 2. HLD (t.n5w6y293ippa): update Row 1 Focus cell from 10 topics -> 11 topics + 8 attributes
    ne.TAB_ID = "t.n5w6y293ippa"
    ph = SCRATCH / "hld_root_attr_pre.json"
    ne.dump_live(ph)
    doc_h = ne.load_json(ph)
    body_h = doc_h.get("body", doc_h).get("content", [])
    tbl_h = [el for el in body_h if "table" in el][0]["table"]
    c3 = tbl_h["tableRows"][1]["tableCells"][3]["content"][0]
    s, e = c3["startIndex"], c3["endIndex"] - 1
    new_txt = "11 topics — Distributed basics, 8 system attributes (durability, reliability, fault tolerance), Amdahl/USL scaling, tail latency, CAP/PACELC, clocks, quorums, Raft/Paxos/ZAB, BFT vs. CFT."
    if cell_text(tbl_h["tableRows"][1]["tableCells"][3]) != new_txt:
        ops_h = [
            {"op": "delete-range", "start": s, "end": e},
            {"op": "insert", "start": s, "text": new_txt},
            {"op": "style", "start": s, "end": s + len(new_txt), "bold": False, "font_size": 10, "text_color": "#202124"},
        ]
        fh = SCRATCH / "hld_root_attr_ops.json"
        fh.write_text(json.dumps(ops_h, indent=2), encoding="utf-8")
        print("[t.n5w6y293ippa] Updating 2.1 Distributed Systems summary to 11 topics + 8 attributes...", flush=True)
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{fh}" --tab t.n5w6y293ippa'), flush=True)


def main():
    add_attributes_section_to_ds()
    update_outline_and_hld_root()
    print("ALL 8 DISTRIBUTED SYSTEM ATTRIBUTES + 1.11 ADDED CLEANLY!", flush=True)


if __name__ == "__main__":
    main()
