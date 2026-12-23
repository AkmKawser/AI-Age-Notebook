import asyncio
import json
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
import audit_universal
from claude_icon_tiles import FONT, wrap_svg
from replace_claude_relationship_graphs import NODE_COLORS
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

DOC_ID = ne.DOC_ID
TAB_ID = "t.n5w6y293ippa"
SCRATCH = ne.SCRATCH
IMG_DIR = SCRATCH / "hld_root_rel_img"


def render_multiline_rel_graph(nodes, edges, w=1024, h=540):
    """3-layer Directed Relationship Graph supporting multi-line ('|') beginner-friendly edge labels."""
    arrow_parts = [
        '<defs><marker id="rel_ah" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="11" refX="11" refY="5.5" orient="auto">'
        '<path d="M0,1 L13,5.5 L0,10 Z" fill="#334155"/></marker></defs>'
    ]
    node_parts = []
    label_parts = []
    pos = {nid: (cx, cy, bw, bh) for nid, cx, cy, bw, bh, _, _ in nodes}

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
            start_y = ly - (len(lines) - 1) * 8 + 4
            tspans = "".join(
                f'<tspan x="{lx:.1f}" dy="{0 if i == 0 else 17}">{ln}</tspan>'
                for i, ln in enumerate(lines)
            )
            label_parts.append(
                f'<text x="{lx:.1f}" y="{start_y:.1f}" text-anchor="middle" font-family=\'{FONT}\' font-size="13.5" font-weight="700" '
                f'fill="#1E293B" paint-order="stroke" stroke="#FFFFFF" stroke-width="11" stroke-linejoin="round">{tspans}</text>'
            )

    for nid, cx, cy, bw, bh, col_key, label in nodes:
        fill, stroke, tcol = NODE_COLORS[col_key]
        node_parts.append(f'<rect x="{cx - bw/2:.1f}" y="{cy - bh/2:.1f}" width="{bw}" height="{bh}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="2.8"/>')
        node_parts.append(f'<text x="{cx}" y="{cy + 6}" text-anchor="middle" font-family=\'{FONT}\' font-size="16.5" font-weight="600" fill="{tcol}">{label}</text>')

    return wrap_svg("\n".join(arrow_parts + node_parts + label_parts), w, h), w, h


def build_hld_pillars_graph():
    nodes = [
        ("ingress", 240, 58,  210, 48, "purple", "Traffic Ingress"),
        ("edge",    760, 58,  270, 48, "teal",   "Edge & Load Balancing"),
        ("db",      240, 258, 230, 48, "green",  "Scaling Databases"),
        ("cache",   760, 258, 300, 48, "amber",  "Distributed Caching & Locking"),
        ("storage", 240, 458, 240, 48, "green",  "Distributed Storage"),
        ("ds",      760, 458, 320, 48, "blue",   "Distributed Systems Foundations"),
    ]
    edges = [
        ("ingress", "edge",    "uses",                              False, 0),
        ("edge",    "cache",   "sends requests|toward",             False, 0),
        ("edge",    "db",      "routes uncached|writes toward",     False, 0),
        ("cache",   "db",      "reduces read|load on",              False, 0),
        ("db",      "storage", "offloads large files|& search to",  False, 0),
        ("ds",      "cache",   "defines lock &|consistency rules for", True, 0),
        ("ds",      "db",      "defines CAP &|replication rules for",  True, 0),
        ("ds",      "storage", "defines durability &|fault rules for", True, 0),
    ]
    return render_multiline_rel_graph(nodes, edges, w=1024, h=540)


async def render_png() -> Path:
    from playwright.async_api import async_playwright
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    svg, w, h = build_hld_pillars_graph()
    out_png = IMG_DIR / "hld_pillars_rel_map.png"
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        await page.set_content(f"<!doctype html><html><body style='margin:0;background:#fff'>{svg}</body></html>")
        await page.screenshot(path=str(out_png), full_page=True)
        trim(out_png)
        await browser.close()
    im = Image.open(out_png)
    im.save(out_png, dpi=(365, 365))
    w_pt = im.width * 72.0 / 365.0
    h_pt = im.height * 72.0 / 365.0
    print(f"Rendered {out_png.name}: {im.width}x{im.height}px -> {w_pt:.1f}x{h_pt:.1f}pt", flush=True)
    assert w_pt <= 411 and h_pt <= 288
    return out_png


def main():
    png = asyncio.run(render_png())
    ne.TAB_ID = TAB_ID
    p0 = SCRATCH / "hld_rel_live_pre2.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    # Delete existing 'How the HLD Pillars Relate' block up to '21-Step Study Note Standard' if present
    old_s = next((el for el in body if "paragraph" in el and ne.para_text(el).strip() == "How the HLD Pillars Relate"), None)
    anchor = next((el for el in body if "paragraph" in el and ne.para_text(el).strip().startswith("21-Step Study Note Standard")), None)
    assert anchor is not None, "Could not find 21-Step Study Note Standard heading!"
    if old_s is not None:
        print(f"[t.n5w6y293ippa] Replacing old relationship section [{old_s['startIndex']}, {anchor['startIndex']})...", flush=True)
        ne.run_gdocs(f"mutate delete {DOC_ID} {old_s['startIndex']} {anchor['startIndex']} --confirm --tab {TAB_ID}")
        p0 = SCRATCH / "hld_rel_live_postdel.json"
        ne.dump_live(p0)
        doc = ne.load_json(p0)
        body = doc.get("body", doc).get("content", [])
        anchor = next((el for el in body if "paragraph" in el and ne.para_text(el).strip().startswith("21-Step Study Note Standard")), None)

    ins_idx = anchor["startIndex"]
    b = ne.BatchNoteBuilder()
    b.add_h2("How the HLD Pillars Relate")
    b.add_body([
        ("The big picture: ", True),
        (
            "These six core pillars do not live in separate boxes. Together, they form the complete path of a single user "
            "request from a phone or laptop all the way down to permanent disk storage—and the foundational rules that keep "
            "every step safe.",
            False,
        ),
    ])
    b.add_diagram(
        1,
        "How Traffic Ingress, Edge & Load Balancing, Distributed Caching & Locking, Scaling Databases, Distributed Storage, and Distributed Systems Foundations connect in a real system.",
    )
    b.add_body([
        ("Why they are related: ", True),
        (
            "When millions of users open an app at once, one server and one database would crash immediately. Each pillar "
            "solves a bottleneck created by the pillar before it, while Distributed Systems Foundations supplies the shared "
            "rules (like consistency, replication, and failure recovery) that every layer depends on.",
            False,
        ),
    ])
    b.add_body([
        ("First, Traffic Ingress & Edge & Load Balancing (The Front Door): ", True),
        (
            "Every request enters at Traffic Ingress (the system's front door, including DNS routing and API gateways). "
            "From there, it immediately passes into Edge & Load Balancing (nearby edge servers and traffic splitters that "
            "pick healthy backend machines so no single server gets overwhelmed).",
            False,
        ),
    ])
    b.add_body([
        ("Second, Distributed Caching & Locking (The Fast Memory Shortcut): ", True),
        (
            "Before bothering a busy database, servers check Distributed Caching & Locking (ultra-fast RAM stores like "
            "Redis that hold popular data, plus locks that stop two users from editing the same item at the same time). "
            "If the data is in cache, the user gets a reply in milliseconds; if it is missing, the request falls through "
            "to Scaling Databases.",
            False,
        ),
    ])
    b.add_body([
        ("Third, Scaling Databases & Distributed Storage (Permanent Memory): ", True),
        (
            "New writes and cache misses go to Scaling Databases (structured databases split across many machines via "
            "sharding and replication so they never run out of space or speed). Because regular databases are expensive for "
            "huge files, Scaling Databases moves photos, videos, logs, and search indexes into Distributed Storage (cheap, "
            "massive object and search stores like Amazon S3 and Elasticsearch).",
            False,
        ),
    ])
    b.add_body([
        ("Fourth, Distributed Systems Foundations (The Rules Underneath Everything): ", True),
        (
            "Notice the dashed arrows rising from Distributed Systems Foundations at the bottom right. This pillar teaches "
            "the core math and safety rules—such as CAP theorem trade-offs, quorums (majority voting), consensus, and "
            "durability (never losing saved data)—that keep locks safe in Caching, keep copies accurate in Databases, and "
            "keep files intact in Distributed Storage even when servers or networks fail.",
            False,
        ),
    ])

    f_ops = SCRATCH / "hld_rel_insert_ops2.json"
    f_ops.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"[t.n5w6y293ippa] Inserting updated relationship section at {ins_idx}...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{f_ops}" --index {ins_idx} --tab {TAB_ID}'), flush=True)

    p1 = SCRATCH / "hld_rel_live_post2.json"
    ne.dump_live(p1)
    doc1 = ne.load_json(p1)
    body1 = doc1.get("body", doc1).get("content", [])

    h2_el = next((el for el in body1 if "paragraph" in el and ne.para_text(el).strip() == "How the HLD Pillars Relate"), None)
    img_el = next((el for el in body1 if "paragraph" in el and ne.para_text(el).strip() == "[[IMG_01]]"), None)
    end_el = next((el for el in body1 if "paragraph" in el and ne.para_text(el).strip().startswith("21-Step Study Note Standard")), None)
    assert h2_el and img_el and end_el

    style_ops = [ne.make_raw_para_style(h2_el["startIndex"], h2_el["endIndex"], shading_rgb=ne.H2_BG_RGB, border_left=ne.H2_BORDER)]
    for el in body1:
        ps = el.get("startIndex", 0)
        pe = el.get("endIndex", 0)
        if ps <= h2_el["startIndex"] or ps >= end_el["startIndex"]:
            continue
        if "paragraph" in el:
            style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {
                "range": {"startIndex": ps, "endIndex": pe, "tabId": TAB_ID},
                "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                "fields": "namedStyleType,shading,borderLeft",
            }}})
    fs = SCRATCH / "hld_rel_style_ops2.json"
    fs.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{fs}" --tab {TAB_ID}'), flush=True)

    img_s = img_el["startIndex"]
    ne.run_gdocs(f"mutate delete {DOC_ID} {img_s} {img_el['endIndex'] - 1} --confirm --tab {TAB_ID}")
    print(ne.run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png}" --index {img_s} --tab {TAB_ID}'), flush=True)

    audit_universal.audit_after_edit(TAB_ID, auto_fix=True)
    print("COMPLETE: Beginner-friendly 2. HLD Relationship Map + Detailed Explanation inserted & audited!", flush=True)


if __name__ == "__main__":
    main()
