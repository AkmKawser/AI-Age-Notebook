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
            lines = label.split("|")
            start_y = ly - (len(lines) - 1) * 7.5 + 4
            tspans = "".join(
                f'<tspan x="{lx:.1f}" dy="{0 if i == 0 else 16}">{ln}</tspan>'
                for i, ln in enumerate(lines)
            )
            label_parts.append(
                f'<text x="{lx:.1f}" y="{start_y:.1f}" text-anchor="middle" font-family=\'{FONT}\' font-size="13" font-weight="700" '
                f'fill="#1E293B" paint-order="stroke" stroke="#FFFFFF" stroke-width="11" stroke-linejoin="round">{tspans}</text>'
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
        ("ds",    512, 46,  250, 46, "blue",   "Distributed Systems"),
        ("scale", 185, 176, 250, 46, "blue",   "Scaling (Amdahl & USL)"),
        ("lat",   512, 176, 230, 46, "teal",   "Tail Latency (p99)"),
        ("capm",  839, 176, 220, 46, "teal",   "Capacity & SLA Math"),
        ("avail", 185, 310, 250, 46, "teal",   "Availability & RPO/RTO"),
        ("cap",   512, 310, 230, 46, "purple", "CAP & PACELC"),
        ("cons",  512, 444, 240, 46, "purple", "Consistency Models"),
        ("clk",   839, 444, 240, 46, "amber",  "Clocks & Ordering"),
        ("quor",  310, 578, 250, 46, "green",  "Quorums & Fencing"),
        ("raft",  710, 578, 250, 46, "green",  "Raft / Paxos / BFT"),
    ]
    edges = [
        ("ds", "scale", "grows to handle|more users via", False, 0),
        ("ds", "lat", "introduces network|delays to", False, 0),
        ("ds", "capm", "must be sized|upfront using", False, 0),
        ("scale", "avail", "increases uptime|& supports", False, 0),
        ("avail", "cap", "creates trade-offs|under", False, 0),
        ("lat", "cap", "guides normal-mode|choices in", False, 0),
        ("cap", "cons", "determines which|guarantees fit in", False, 0),
        ("cons", "clk", "needs event|timestamps from", False, 0),
        ("cons", "quor", "is enforced across|replicas by", False, 0),
        ("clk", "raft", "helps order log|entries inside", False, 0),
        ("quor", "raft", "forms the voting|core of", False, 0),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=632)


def build_p2_ingress_graph():
    """Logical packet flow from user to backend: GeoDNS -> Edge CDN / WAF -> Rate Limit / Gateway -> L4/L7 -> Hashing -> Health."""
    nodes = [
        ("dns",  512, 46,  240, 46, "blue",   "GeoDNS & Anycast"),
        ("cdn",  250, 178, 250, 46, "blue",   "CDNs & Edge Workers"),
        ("waf",  774, 178, 250, 46, "amber",  "DDoS, WAF & Bots"),
        ("rate", 250, 312, 270, 46, "amber",  "Rate Limit & Shedding"),
        ("gw",   774, 312, 250, 46, "purple", "API Gateway vs. Mesh"),
        ("lb",   512, 446, 250, 46, "teal",   "L4 vs. L7 & DSR"),
        ("hash", 250, 580, 270, 46, "teal",   "P2C & Consistent Hash"),
        ("hlth", 774, 580, 250, 46, "green",  "Health & Failover"),
    ]
    edges = [
        ("dns", "cdn", "routes users to|the closest", False, 0),
        ("dns", "waf", "sends incoming|traffic through", False, 0),
        ("cdn", "rate", "blocks abuse|early using", False, 0),
        ("waf", "gw", "forwards clean|traffic to", False, 0),
        ("rate", "lb", "protects backend|servers behind", False, 0),
        ("gw", "lb", "performs routing|on top of", True, 0),
        ("lb", "hash", "picks a healthy|server using", False, 0),
        ("lb", "hlth", "monitors server|health via", False, 0),
        ("hlth", "hash", "removes dead|servers from", False, 0),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=634)


def build_p3_db_graph():
    """Logical storage flow: SQL vs. NoSQL -> Storage Engines -> Replication -> Sharding -> Sagas/Search/Migrations."""
    nodes = [
        ("db",   270, 46,  240, 46, "blue",   "SQL vs. NoSQL"),
        ("eng",  754, 46,  250, 46, "blue",   "B+ Trees vs. LSM"),
        ("rep",  270, 184, 250, 46, "teal",   "Leader Replication"),
        ("dyn",  754, 184, 250, 46, "teal",   "Dynamo Leaderless"),
        ("shd",  270, 322, 260, 46, "purple", "Sharding & Hot Keys"),
        ("pag",  754, 322, 270, 46, "purple", "Scatter-Gather & Paging"),
        ("saga", 200, 464, 250, 46, "amber",  "2PC vs. Saga + CDC"),
        ("s3",   535, 464, 240, 46, "green",  "S3 & Elasticsearch"),
        ("mig",  850, 464, 220, 46, "green",  "Live Migrations"),
    ]
    edges = [
        ("db", "eng", "stores rows on|disk using", False, 0),
        ("db", "rep", "scales read|traffic using", False, 0),
        ("rep", "dyn", "is a single-leader|alternative to", True, 0),
        ("rep", "shd", "grows beyond one|machine via", False, 0),
        ("shd", "pag", "creates multi-shard|queries needing", False, 0),
        ("shd", "saga", "splits cross-shard|writes into", False, 0),
        ("saga", "s3", "streams committed|changes into", False, 0),
        ("eng", "mig", "changes schema|safely using", False, 85),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=520)


def build_p5_msg_graph():
    """Logical event flow: CDC / Queues & Commit Logs -> Kafka / Backpressure -> Delivery Guarantees -> Flink / Temporal."""
    nodes = [
        ("cdc",  250, 46,  230, 46, "purple", "CDC (Debezium)"),
        ("qlog", 740, 46,  270, 46, "blue",   "Queues vs. Commit Logs"),
        ("kaf",  250, 186, 240, 46, "blue",   "Kafka Internals"),
        ("bp",   740, 186, 270, 46, "teal",   "Backpressure & Leveling"),
        ("del",  495, 326, 270, 46, "teal",   "Delivery Guarantees"),
        ("flk",  250, 466, 260, 46, "purple", "Flink Stream Windows"),
        ("tmp",  740, 466, 260, 46, "green",  "Temporal Workflows"),
    ]
    edges = [
        ("cdc", "kaf", "streams database|changes into", False, 0),
        ("qlog", "kaf", "is implemented|at scale by", False, 0),
        ("qlog", "bp", "absorbs traffic|spikes via", False, 0),
        ("kaf", "del", "achieves reliable|delivery via", False, 0),
        ("bp", "del", "works|alongside", True, 0),
        ("kaf", "flk", "feeds real-time|event streams into", False, -65),
        ("del", "flk", "protects stateful|math inside", False, 0),
        ("del", "tmp", "supports long-running|jobs in", False, 0),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=522)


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
