import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
from claude_icon_tiles import arch_l_turn, render_icon_tile_specs

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

H2_BG_RGB = ne.H2_BG_RGB
H2_BORDER = ne.H2_BORDER
H2_TEXT_RGB = {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}
INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}

REL_H2 = "How the topics relate"

TAB_SPECS = [
    (
        "t.wtjk7egjht0y",
        "rel_p1_ds.png",
        arch_l_turn(
            [
                ("server", "blue", "1.1–1.2 Scale & USL", "Multi-node + math limits"),
                ("clock", "teal", "1.3–1.5 Latency & SLA", "p99, capacity, nines"),
                ("globe", "amber", "1.6–1.7 CAP & Consistency", "Split vs. normal rules"),
                ("database", "purple", "1.8 Clocks & Drift", "Lamport, Vector, TrueTime"),
            ],
            [
                ("shield", "green", "1.10 Raft / Paxos", "Safe cluster agreement"),
                ("key", "slate", "1.9 Quorums & Locks", "W+R>N + fencing tokens"),
            ],
            step_labels=["Needs speed", "Sets rules", "Orders events", "Votes", "Elects leader"],
            drop_col=3,
        ),
        "Why they are related: every distributed system starts by adding machines (1.1–1.2) to hit latency and uptime goals (1.3–1.5), which immediately forces trade-offs when networks split or clocks drift (1.6–1.8).",
        "How they connect: once you know your scaling limits and p99 latency targets, CAP and PACELC (1.6) pick your consistency model (1.7). To enforce that consistency across crashing nodes and drifting clocks (1.8), systems rely on quorums and fencing tokens (1.9) backed by Raft or Paxos consensus (1.10).",
    ),
    (
        "t.a1nop1g6zmy9",
        "rel_p2_ingress.png",
        arch_l_turn(
            [
                ("globe", "blue", "2.1–2.2 GeoDNS & CDN", "Anycast + Edge PoPs"),
                ("shield", "crimson", "2.7–2.8 Rate Limit & WAF", "429/503 + DDoS guard"),
                ("server", "teal", "2.3–2.4 L4/L7 & Hashing", "DSR, Envoy, P2C, Ring"),
                ("monitor", "green", "2.5 Health & Failover", "Probes + flap damping"),
            ],
            [
                ("server", "green", "Backend App Fleet", "Receives clean traffic"),
                ("key", "purple", "2.6 API Gateway / Mesh", "Auth, routing & mTLS"),
            ],
            step_labels=["Routes edge", "Filters abuse", "Balances load", "Enforces auth", "Serves"],
            drop_col=3,
        ),
        "Why they are related: every external user request crosses the exact same ingress pipeline—first hitting the global edge, then surviving abuse guards, and finally being balanced across healthy internal servers.",
        "How they connect: GeoDNS, Anycast, and CDNs (2.1–2.2) bring users to the nearest city PoP. Rate Limiting, Load Shedding, and WAF/DDoS protection (2.7–2.8) drop bad traffic at the gate. Layer 4/7 Load Balancers using DSR, P2C, or Consistent Hashing (2.3–2.4) spread clean requests across healthy backends watched by health checks (2.5) and API Gateways (2.6).",
    ),
    (
        "t.nrlv5aen8zu5",
        "rel_p3_db.png",
        arch_l_turn(
            [
                ("database", "blue", "3.1–3.2 Engine Choice", "SQL/NoSQL + B+/LSM"),
                ("server", "teal", "3.3–3.4 Replication", "Leader vs. Dynamo"),
                ("grid", "amber", "3.5–3.6 Sharding & Paging", "Split keys + cursors"),
                ("mail", "purple", "3.7 Saga & Outbox+CDC", "Cross-service sync"),
            ],
            [
                ("shield", "green", "3.9 Zero-Downtime DDL", "Safe live migrations"),
                ("globe", "slate", "3.8 S3 & Elasticsearch", "Blobs + full-text search"),
            ],
            step_labels=["Stores bytes", "Copies data", "Splits scale", "Syncs apps", "Evolves safely"],
            drop_col=3,
        ),
        "Why they are related: scaling data is a sequence—first you pick the right storage engine (3.1–3.2), then you copy data for reads and fault tolerance (3.3–3.4), and finally you split giant tables across machines (3.5–3.6).",
        "How they connect: choosing SQL vs. NoSQL and B+ Trees vs. LSM-Trees (3.1–3.2) determines how fast one node writes. Replication (3.3–3.4) scales reads and survives crashes, while Sharding and Distributed Pagination (3.5–3.6) remove single-node disk ceilings. Outbox/CDC Sagas (3.7) keep services, S3/Search (3.8), and live schema migrations (3.9) in sync.",
    ),
    (
        "t.p30lrnph23z8",
        "rel_p5_msg.png",
        arch_l_turn(
            [
                ("mail", "blue", "5.1–5.2 Queues & Kafka", "Task queues vs. Commit log"),
                ("shield", "teal", "5.3–5.4 Guarantees & Load", "At-least-once + Backpressure"),
                ("database", "amber", "5.6 CDC (Debezium)", "Streams DB WAL changes"),
                ("clock", "purple", "5.5 Flink Streaming", "Windows & watermarks"),
            ],
            [
                ("monitor", "green", "Real-Time Apps & Alerts", "Live dashboards & fraud"),
                ("key", "slate", "5.7 Temporal Workflows", "Durable multi-step jobs"),
            ],
            step_labels=["Publishes", "Protects", "Streams DB", "Aggregates", "Orchestrates"],
            drop_col=3,
        ),
        "Why they are related: asynchronous systems all rely on moving events safely from producers to consumers without losing messages or drowning slow workers.",
        "How they connect: you start by choosing a task queue or a Kafka/Kinesis commit log (5.1–5.2), then enforce delivery guarantees, DLQs, and backpressure (5.3–5.4) so spikes never crash consumers. CDC (5.6) streams database changes into Flink windows (5.5) for live analytics, while Workflow Engines like Temporal (5.7) coordinate long-running multi-step jobs.",
    ),
]


def insert_rel_for_tab(tab_id: str, img_fname: str, why_txt: str, how_txt: str, img_dir: Path):
    ne.TAB_ID = tab_id
    p0 = SCRATCH / f"rel_pre_{tab_id}.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    for el in body:
        if "paragraph" in el and ne.para_text(el).strip() == REL_H2:
            print(f"[{tab_id}] '{REL_H2}' already exists. Skipping.", flush=True)
            return

    # Find first table (the Pillar Catalog) and insert right after its Rule 44 blank line
    tbl_idx = next(i for i, el in enumerate(body) if "table" in el)
    insert_at = body[tbl_idx + 1]["endIndex"]
    print(f"[{tab_id}] Inserting '{REL_H2}' + {img_fname} after Catalog table at index {insert_at}...", flush=True)

    intro = "The topics in this pillar are not isolated. Most solve a problem created by an earlier topic, or work together in one end-to-end architecture."
    lines = [
        ("h2", REL_H2),
        ("body", intro),
        ("img_ph", "[[IMG_REL]]"),
        ("labeled", why_txt),
        ("labeled", how_txt),
    ]

    full_text = ""
    meta = []
    for kind, txt in lines:
        rs = len(full_text)
        full_text += txt + "\n"
        meta.append((rs, len(full_text), kind, txt))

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

    for rs, re_end, kind, txt in meta:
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
        elif kind == "img_ph":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": tab_id},
                    "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}},
                    "fields": "alignment,spaceAbove,spaceBelow",
                }
            })
        elif kind == "labeled":
            colon_idx = txt.find(":")
            if colon_idx != -1:
                reqs.append({
                    "updateTextStyle": {
                        "range": {"startIndex": s, "endIndex": s + colon_idx + 1, "tabId": tab_id},
                        "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}},
                        "fields": "bold,foregroundColor",
                    }
                })

    ops = [{"op": "raw", "raw_request": r} for r in reqs]
    bf = SCRATCH / f"rel_ops_{tab_id}.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {tab_id}'), flush=True)

    # Re-dump live and replace [[IMG_REL]] with PNG
    p1 = SCRATCH / f"rel_pre_img_{tab_id}.json"
    ne.dump_live(p1)
    doc1 = ne.load_json(p1)
    body1 = doc1.get("body", doc1).get("content", [])
    ph = next((el for el in body1 if "paragraph" in el and ne.para_text(el).strip() == "[[IMG_REL]]"), None)
    assert ph is not None, f"Missing [[IMG_REL]] in {tab_id}"
    ps, pe = ph["startIndex"], ph["endIndex"]
    ne.run_gdocs(f"mutate delete {DOC_ID} {ps} {pe - 1} --confirm --tab {tab_id}")
    png = img_dir / img_fname
    ne.run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png}" --index {ps} --tab {tab_id}')
    print(f"[{tab_id}] Inserted {img_fname} cleanly at {ps}!", flush=True)


def main():
    img_dir = SCRATCH / "rel_maps_imgs"
    specs = [(fname, svg_tuple) for _, fname, svg_tuple, _, _ in TAB_SPECS]
    asyncio.run(render_icon_tile_specs(specs, img_dir))

    for tab_id, fname, _, why_txt, how_txt in TAB_SPECS:
        insert_rel_for_tab(tab_id, fname, why_txt, how_txt, img_dir)

    print("ALL 4 RELATIONSHIP DIAGRAMS INSERTED CLEANLY!", flush=True)


if __name__ == "__main__":
    main()
