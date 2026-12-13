import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

H2_BG_RGB = ne.H2_BG_RGB
H2_BORDER = ne.H2_BORDER
H2_TEXT_RGB = {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}
CALLOUT_BG_RGB = ne.CALLOUT_BG_RGB
CALLOUT_BORDER = ne.CALLOUT_BORDER
INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}


def _p(*segs):
    return list(segs)


PILLAR_INTROS = [
    (
        "t.a1nop1g6zmy9",
        "Pillar 2 Catalog",
        "Pillar Overview: Understanding Traffic Ingress, Edge & Load Balancing",
        ["Traffic Ingress", "Edge", "Load Balancing", "PoPs", "rate limiting"],
        [
            _p(("Why this pillar matters so much:", True), (" When a user taps a button on their phone, their request does not magically teleport into your database. It must cross the public internet, survive bad bots and traffic spikes, and land on a healthy server in milliseconds. This pillar explains the three layers guarding that journey: ", False), ("Traffic Ingress", True), (", the ", False), ("Edge", True), (", and ", False), ("Load Balancing", True), (".", False)),
            _p(("First, ", True), ("What ", True), ("Traffic Ingress", True), (" Means (The Front Door of Your System):", True), (" In simple words, 'Ingress' is the entry gate where outside user traffic enters your private cloud network. Just like an airport terminal screens passengers before they reach the boarding gates, your ingress layer terminates HTTPS encryption, blocks abusive traffic with ", False), ("rate limiting", True), (", and inspects where each request belongs—before any internal server does expensive work.", False)),
            _p(("Second, ", True), ("What the ", True), ("Edge", True), (" Means (Servers Placed Close to Users Worldwide):", True), (" Instead of forcing a user in Tokyo to send packets across the Pacific Ocean to Virginia, companies place small proxy servers inside hundreds of local city data centers called ", False), ("PoPs", True), (" (Points of Presence). That outer ring of city servers is the ", False), ("Edge", True), (". It serves cached images in ~15 ms and blocks attackers before they ever reach your core servers.", False)),
            _p(("Third, ", True), ("What ", True), ("Load Balancing", True), (" Means (Spreading Work Evenly Across Healthy Servers):", True), (" Once traffic reaches your data center, you may have 50 or 500 identical backend servers waiting to help. A load balancer sits in front of them, checks which servers are healthy, and spreads incoming requests fairly so no single server melts while others sit idle.", False)),
            _p(("Key idea:", True), (" Traffic Ingress is your system's guarded front door, the Edge moves that front door into every user's city, and Load Balancing spreads arriving traffic smoothly across healthy backend servers.", False)),
        ],
    ),
    (
        "t.wtjk7egjht0y",
        "Pillar 1 Catalog",
        "Pillar Overview: Understanding Distributed Systems Foundations",
        ["Distributed System", "Foundations", "partial failure", "consensus", "clock drift"],
        [
            _p(("Why this pillar matters so much:", True), (" Almost every real-world system—from banking apps to video streaming—grows too big, too global, or too critical for one single computer. The moment your software runs across multiple computers connected by a network, the rules of programming change completely. This pillar teaches you the core laws of ", False), ("Distributed System", True), ("s before you design databases, caches, or queues.", False)),
            _p(("First, ", True), ("What a ", True), ("Distributed System", True), (" Is (Many Machines Acting as One):", True), (" A distributed system is a group of independent computers—each with its own CPU, RAM, disk, and clock—that talk by passing messages over a network so users experience one seamless app. In simple words, there is no shared memory between machines: every coordination step requires sending packets across cables that can be slow or break.", False)),
            _p(("Second, ", True), ("What ", True), ("Foundations", True), (" You Must Master (Time, Failures, and Agreement):", True), (" On one computer, either everything works or the whole box crashes. Across many computers, you face ", False), ("partial failure", True), (" (one server breaks while others keep running), ", False), ("clock drift", True), (" (two servers' clocks disagree on what time it is), and ", False), ("consensus", True), (" (how a cluster safely elects one leader without corrupting data).", False)),
            _p(("Third, ", True), ("How These 10 Topics Fit Together:", True), (" Topics 1.1–1.5 teach you scaling math, tail latency, capacity estimation, and availability nines. Topics 1.6–1.10 teach you CAP/PACELC trade-offs, consistency levels, clocks, quorums, and Raft/Paxos consensus—giving you the complete vocabulary used in every senior system design review.", False)),
            _p(("Key idea:", True), (" Distributed Systems Foundations explain why networks, clocks, and partial failures make multi-machine software tricky—and give you the exact math and consensus tools to keep data safe.", False)),
        ],
    ),
    (
        "t.nrlv5aen8zu5",
        "Pillar 3 Catalog",
        "Pillar Overview: Understanding Scaling Databases & Distributed Storage",
        ["Scaling Databases", "Distributed Storage", "replication", "sharding", "storage engine"],
        [
            _p(("Why this pillar matters so much:", True), (" ", False), ("Stateless", True), (" web servers (servers that do not save any user data or session memory on their own machine, so any box can handle any request) are easy to scale—you just add 10 more boxes behind a load balancer (a traffic distributor that spreads requests across healthy servers). Databases are the hard part, because they are ", False), ("stateful", True), (" (they hold your company's permanent saved data, like user accounts and bank balances)! When your database slows down or runs out of disk, your entire application freezes. This pillar teaches you how ", False), ("Scaling Databases", True), (" and ", False), ("Distributed Storage", True), (" work from disk bytes up to global clusters.", False)),
            _p(("First, ", True), ("What ", True), ("Scaling Databases", True), (" Means (Growing Reads, Writes, and Storage Safely):", True), (" A single database server eventually hits three walls: too many reads, too many writes, or too many terabytes of data. You solve reads using ", False), ("replication", True), (" (copying data to read-only follower servers), and you solve huge writes and storage using ", False), ("sharding", True), (" (splitting one giant table into smaller pieces across many servers).", False)),
            _p(("Second, ", True), ("What ", True), ("Distributed Storage", True), (" Means (Engines, Consistency, and Transactions):", True), (" Under the hood, every database uses a ", False), ("storage engine", True), (" (like B+ Trees for SQL or LSM-Trees for high-write NoSQL) to lay out bytes on SSDs. When data spans many servers, you also need distributed transactions (Saga / Outbox), object storage (S3) for big files, search indexes (Elasticsearch), and zero-downtime schema migrations.", False)),
            _p(("Key idea:", True), (" Scaling Databases means picking the right engine for your access patterns, scaling reads with replicas, scaling writes/storage with sharding, and keeping multi-node data consistent without downtime.", False)),
        ],
    ),
]


def insert_intro(tab_id: str, anchor_sub: str, intro_h2: str, highlights: list, paras: list):
    ne.TAB_ID = tab_id
    p0 = SCRATCH / f"intro_pre_{tab_id}.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    for el in body:
        if "paragraph" in el and ne.para_text(el).strip() == intro_h2:
            print(f"[{tab_id}] '{intro_h2}' already exists. Skipping.", flush=True)
            return

    cat_h2 = next((el for el in body if "paragraph" in el and anchor_sub in ne.para_text(el)), None)
    assert cat_h2 is not None, f"Could not find '{anchor_sub}' in {tab_id}"
    insert_at = cat_h2["startIndex"]
    print(f"[{tab_id}] Inserting '{intro_h2}' before '{anchor_sub}' at {insert_at}...", flush=True)

    full_text = intro_h2 + "\n"
    meta = [(0, len(full_text), "h2", None)]
    for segs in paras:
        rs = len(full_text)
        ptxt = "".join(s for s, _ in segs)
        full_text += ptxt + "\n"
        kind = "callout" if ptxt.startswith("Key idea:") else "body"
        meta.append((rs, len(full_text), kind, segs))

    reqs = [
        {"insertText": {"location": {"index": insert_at, "tabId": tab_id}, "text": full_text}},
        {
            "updateParagraphStyle": {
                "range": {"startIndex": insert_at, "endIndex": insert_at + len(full_text), "tabId": tab_id},
                "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "alignment": "START", "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}},
                "fields": "namedStyleType,alignment,spaceAbove,spaceBelow,shading,borderLeft",
            }
        },
        {
            "updateTextStyle": {
                "range": {"startIndex": insert_at, "endIndex": insert_at + len(full_text), "tabId": tab_id},
                "textStyle": {"bold": False, "italic": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}},
                "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
            }
        },
    ]

    for rs, re_end, kind, segs in meta:
        s, e = insert_at + rs, insert_at + re_end
        if kind == "h2":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": tab_id},
                    "paragraphStyle": {"namedStyleType": "HEADING_2", "shading": {"backgroundColor": {"color": {"rgbColor": H2_BG_RGB}}}, "borderLeft": H2_BORDER, "spaceAbove": {"magnitude": 20, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}},
                    "fields": "namedStyleType,shading,borderLeft,spaceAbove,spaceBelow",
                }
            })
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id},
                    "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": H2_TEXT_RGB}}},
                    "fields": "bold,foregroundColor",
                }
            })
        else:
            if kind == "callout":
                reqs.append({
                    "updateParagraphStyle": {
                        "range": {"startIndex": s, "endIndex": e, "tabId": tab_id},
                        "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": CALLOUT_BG_RGB}}}, "borderLeft": CALLOUT_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}},
                        "fields": "shading,borderLeft,spaceAbove,spaceBelow",
                    }
                })
            cur = s
            ptxt = ""
            for seg_txt, is_bold in segs:
                if is_bold and seg_txt:
                    reqs.append({
                        "updateTextStyle": {
                            "range": {"startIndex": cur, "endIndex": cur + len(seg_txt), "tabId": tab_id},
                            "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}},
                            "fields": "bold,foregroundColor",
                        }
                    })
                cur += len(seg_txt)
                ptxt += seg_txt
            if kind == "body":
                for phrase in highlights:
                    idx = ptxt.find(phrase)
                    if idx != -1:
                        reqs.append({
                            "updateTextStyle": {
                                "range": {"startIndex": s + idx, "endIndex": s + idx + len(phrase), "tabId": tab_id},
                                "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}},
                                "fields": "backgroundColor",
                            }
                        })

    ops = [{"op": "raw", "raw_request": r} for r in reqs]
    bf = SCRATCH / f"intro_ops_{tab_id}.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {tab_id}'), flush=True)


def main():
    for tab_id, anchor_sub, intro_h2, highlights, paras in PILLAR_INTROS:
        insert_intro(tab_id, anchor_sub, intro_h2, highlights, paras)
    print("ALL 3 PILLAR OVERVIEW INTROS INSERTED CLEANLY!", flush=True)


if __name__ == "__main__":
    main()
