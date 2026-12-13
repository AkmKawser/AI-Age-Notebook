import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
from claude_icon_tiles import FONT, render_icon_tile_specs, wrap_svg

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

NODE_COLORS = {
    "purple": ("#F3E8FF", "#7C3AED", "#5B21B6"),
    "teal":   ("#CCFBF1", "#0F766E", "#115E59"),
    "blue":   ("#DBEAFE", "#1D4ED8", "#1E40AF"),
    "amber":  ("#FEF3C7", "#B45309", "#92400E"),
    "green":  ("#DCFCE7", "#15803D", "#166534"),
}


def render_rel_graph(nodes, edges, w=1024, h=640):
    """3-layer Directed Relationship Graph: arrows -> nodes -> top-layer labels with white halos."""
    arrow_parts = [
        '<defs><marker id="rel_ah" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="11" refX="11" refY="5.5" orient="auto">'
        '<path d="M0,1 L13,5.5 L0,10 Z" fill="#334155"/></marker></defs>'
    ]
    node_parts = []
    label_parts = []

    pos = {nid: (cx, cy, bw, bh) for nid, cx, cy, bw, bh, _, _ in nodes}

    # Layer 1: Arrows; collect labels for Layer 3 (topmost!)
    for src, dst, label, dashed, curve_dx in edges:
        sx, sy, sw, sh = pos[src]
        dx, dy, dw, dh = pos[dst]
        if abs(dy - sy) >= 60:
            x1 = sx + (curve_dx * 0.2 if curve_dx else 0)
            y1 = sy + sh / 2 if dy > sy else sy - sh / 2
            x2 = dx + (curve_dx * 0.2 if curve_dx else 0)
            y2 = dy - dh / 2 - 3 if dy > sy else dy + dh / 2 + 3
        else:
            x1 = sx + sw / 2 if dx > sx else sx - sw / 2
            y1 = sy
            x2 = dx - dw / 2 - 3 if dx > sx else dx + dw / 2 + 3
            y2 = dy

        da = 'stroke-dasharray="6 5"' if dashed else ""
        if curve_dx:
            mx = (x1 + x2) / 2 + curve_dx
            my = (y1 + y2) / 2
            arrow_parts.append(
                f'<path d="M{x1:.1f},{y1:.1f} Q{mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}" '
                f'fill="none" stroke="#334155" stroke-width="2.6" {da} marker-end="url(#rel_ah)"/>'
            )
            lx = 0.25 * x1 + 0.5 * mx + 0.25 * x2
            ly = 0.25 * y1 + 0.5 * my + 0.25 * y2
        else:
            arrow_parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="#334155" stroke-width="2.6" {da} marker-end="url(#rel_ah)"/>'
            )
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2

        if label:
            label_parts.append(
                f'<text x="{lx:.1f}" y="{ly + 5:.1f}" text-anchor="middle" font-family=\'{FONT}\' font-size="14.5" font-weight="700" '
                f'fill="#1E293B" paint-order="stroke" stroke="#FFFFFF" stroke-width="11" stroke-linejoin="round">{label}</text>'
            )

    # Layer 2: Node boxes (crisp, high-legibility 16.5px text)
    for nid, cx, cy, bw, bh, col_key, label in nodes:
        fill, stroke, tcol = NODE_COLORS[col_key]
        node_parts.append(f'<rect x="{cx - bw/2:.1f}" y="{cy - bh/2:.1f}" width="{bw}" height="{bh}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="2.8"/>')
        node_parts.append(f'<text x="{cx}" y="{cy + 6}" text-anchor="middle" font-family=\'{FONT}\' font-size="16.5" font-weight="600" fill="{tcol}">{label}</text>')

    return wrap_svg("\n".join(arrow_parts + node_parts + label_parts), w, h), w, h


def build_p1_ds_graph():
    """Logical flow: Distributed Systems -> Scaling/Latency/Capacity -> CAP/Consistency -> Clocks/Quorums -> Consensus."""
    nodes = [
        ("ds",    512, 42,  250, 46, "blue",   "Distributed Systems"),
        ("scale", 200, 158, 250, 46, "blue",   "Scaling (Amdahl & USL)"),
        ("lat",   512, 158, 230, 46, "teal",   "Tail Latency (p99)"),
        ("capm",  824, 158, 220, 46, "teal",   "Capacity & SLA Math"),
        ("avail", 200, 276, 250, 46, "teal",   "Availability & RPO/RTO"),
        ("cap",   512, 276, 230, 46, "purple", "CAP & PACELC"),
        ("cons",  512, 394, 240, 46, "purple", "Consistency Models"),
        ("clk",   824, 394, 240, 46, "amber",  "Clocks & Ordering"),
        ("quor",  330, 512, 250, 46, "green",  "Quorums & Fencing"),
        ("raft",  700, 512, 250, 46, "green",  "Raft / Paxos / BFT"),
    ]
    edges = [
        ("ds", "scale", "grows via", False, 0),
        ("ds", "lat", "adds network", False, 0),
        ("ds", "capm", "sized by", False, 0),
        ("scale", "avail", "improves", False, 0),
        ("avail", "cap", "forces choice", False, 0),
        ("lat", "cap", "drives", False, 0),
        ("cap", "cons", "selects", False, 0),
        ("cons", "clk", "needs order", False, 0),
        ("cons", "quor", "enforced by", False, 0),
        ("clk", "raft", "supports", False, 0),
        ("quor", "raft", "used inside", False, 0),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=564)


def build_p2_ingress_graph():
    """Logical packet flow from user to backend: GeoDNS -> Edge CDN / WAF -> Rate Limit / Gateway -> L4/L7 -> Hashing -> Health."""
    nodes = [
        ("dns",  512, 42,  240, 46, "blue",   "GeoDNS & Anycast"),
        ("cdn",  260, 162, 250, 46, "blue",   "CDNs & Edge Workers"),
        ("waf",  764, 162, 250, 46, "amber",  "DDoS, WAF & Bots"),
        ("rate", 260, 282, 270, 46, "amber",  "Rate Limit & Shedding"),
        ("gw",   764, 282, 250, 46, "purple", "API Gateway vs. Mesh"),
        ("lb",   512, 402, 250, 46, "teal",   "L4 vs. L7 & DSR"),
        ("hash", 260, 522, 270, 46, "teal",   "P2C & Consistent Hash"),
        ("hlth", 764, 522, 250, 46, "green",  "Health & Failover"),
    ]
    edges = [
        ("dns", "cdn", "routes to nearest", False, 0),
        ("dns", "waf", "scrubbed by", False, 0),
        ("cdn", "rate", "enforces quota", False, 0),
        ("waf", "gw", "passes clean", False, 0),
        ("rate", "lb", "protects", False, 0),
        ("gw", "lb", "runs on L7", True, 0),
        ("lb", "hash", "picks backend", False, 0),
        ("lb", "hlth", "checks", False, 0),
        ("hlth", "hash", "updates pool", False, 0),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=574)


def build_p3_db_graph():
    """Logical storage flow: SQL vs. NoSQL -> Storage Engines -> Replication -> Sharding -> Sagas/Search/Migrations."""
    nodes = [
        ("db",   280, 42,  240, 46, "blue",   "SQL vs. NoSQL"),
        ("eng",  744, 42,  250, 46, "blue",   "B+ Trees vs. LSM"),
        ("rep",  280, 164, 250, 46, "teal",   "Leader Replication"),
        ("dyn",  744, 164, 250, 46, "teal",   "Dynamo Leaderless"),
        ("shd",  280, 286, 260, 46, "purple", "Sharding & Hot Keys"),
        ("pag",  744, 286, 270, 46, "purple", "Scatter-Gather & Paging"),
        ("saga", 210, 412, 250, 46, "amber",  "2PC vs. Saga + CDC"),
        ("s3",   540, 412, 240, 46, "green",  "S3 & Elasticsearch"),
        ("mig",  845, 412, 220, 46, "green",  "Live Migrations"),
    ]
    edges = [
        ("db", "eng", "built on", False, 0),
        ("db", "rep", "scales reads", False, 0),
        ("rep", "dyn", "alternative to", True, 0),
        ("rep", "shd", "outgrows into", False, 0),
        ("shd", "pag", "requires", False, 0),
        ("shd", "saga", "forces", False, 0),
        ("saga", "s3", "syncs to", False, 0),
        ("eng", "mig", "evolves via", False, 75),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=470)


def build_p5_msg_graph():
    """Logical event flow: CDC / Queues & Commit Logs -> Kafka / Backpressure -> Delivery Guarantees -> Flink / Temporal."""
    nodes = [
        ("cdc",  260, 42,  230, 46, "purple", "CDC (Debezium)"),
        ("qlog", 730, 42,  270, 46, "blue",   "Queues vs. Commit Logs"),
        ("kaf",  260, 168, 240, 46, "blue",   "Kafka Internals"),
        ("bp",   730, 168, 270, 46, "teal",   "Backpressure & Leveling"),
        ("del",  495, 294, 270, 46, "teal",   "Delivery Guarantees"),
        ("flk",  260, 420, 260, 46, "purple", "Flink Stream Windows"),
        ("tmp",  730, 420, 260, 46, "green",  "Temporal Workflows"),
    ]
    edges = [
        ("cdc", "kaf", "streams into", False, 0),
        ("qlog", "kaf", "implemented by", False, 0),
        ("qlog", "bp", "protects via", False, 0),
        ("kaf", "del", "enforces", False, 0),
        ("bp", "del", "pairs with", True, 0),
        ("kaf", "flk", "feeds", False, -55),
        ("del", "flk", "guarantees", False, 0),
        ("del", "tmp", "orchestrated by", False, 0),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=478)


TABS = [
    ("t.wtjk7egjht0y", "rel_p1_ds.png", build_p1_ds_graph),
    ("t.a1nop1g6zmy9", "rel_p2_ingress.png", build_p2_ingress_graph),
    ("t.nrlv5aen8zu5", "rel_p3_db.png", build_p3_db_graph),
    ("t.p30lrnph23z8", "rel_p5_msg.png", build_p5_msg_graph),
]


def replace_rel_image(tab_id: str, png_path: Path):
    ne.TAB_ID = tab_id
    p0 = SCRATCH / f"rel_replace_pre_{tab_id}.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    in_rel = False
    img_el = None
    for el in body:
        if "paragraph" not in el:
            continue
        st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        txt = ne.para_text(el).strip()
        if st == "HEADING_2" and txt == "How the topics relate":
            in_rel = True
            continue
        if in_rel and any("inlineObjectElement" in e for e in el["paragraph"].get("elements", [])):
            img_el = el
            break
        if in_rel and st in ("HEADING_1", "HEADING_2"):
            break

    assert img_el is not None, f"Could not find existing relationship image in {tab_id}"
    s, e = img_el["startIndex"], img_el["endIndex"]
    print(f"[{tab_id}] Replacing relationship image at [{s}, {e - 1}) with {png_path.name}...", flush=True)
    ne.run_gdocs(f"mutate delete {DOC_ID} {s} {e - 1} --confirm --tab {tab_id}")
    ne.run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png_path}" --index {s} --tab {tab_id}')
    print(f"[{tab_id}] Replaced cleanly!", flush=True)


def main():
    img_dir = SCRATCH / "rel_maps_claude_imgs"
    specs = [(fname, fn()) for _, fname, fn in TABS]
    asyncio.run(render_icon_tile_specs(specs, img_dir))

    for tab_id, fname, _ in TABS:
        replace_rel_image(tab_id, img_dir / fname)

    print("ALL 4 LOGICAL-FLOW RELATIONSHIP GRAPHS REPLACED!", flush=True)


if __name__ == "__main__":
    main()
