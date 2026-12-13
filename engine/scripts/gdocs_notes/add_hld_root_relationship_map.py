import asyncio
import json
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
from claude_icon_tiles import FONT, wrap_svg
from replace_claude_relationship_graphs import render_rel_graph

DOC_ID = ne.DOC_ID
TAB_ID = "t.n5w6y293ippa"
SCRATCH = ne.SCRATCH
IMG_DIR = SCRATCH / "hld_root_rel_img"


def build_hld_pillars_graph():
    nodes = [
        ("ingress", 250, 56,  210, 46, "purple", "Traffic Ingress"),
        ("edge",    750, 56,  270, 46, "teal",   "Edge & Load Balancing"),
        ("db",      250, 216, 230, 46, "green",  "Scaling Databases"),
        ("cache",   750, 216, 300, 46, "amber",  "Distributed Caching & Locking"),
        ("storage", 250, 376, 240, 46, "green",  "Distributed Storage"),
        ("ds",      750, 376, 320, 46, "blue",   "Distributed Systems Foundations"),
    ]
    edges = [
        ("ingress", "edge",    "enters via",            False, 0),
        ("edge",    "cache",   "checks hot data",       False, 0),
        ("edge",    "db",      "routes writes",         False, 0),
        ("cache",   "db",      "miss / write-back",     False, 0),
        ("db",      "storage", "offloads blobs",        False, 0),
        ("ds",      "cache",   "governs locks",         True,  0),
        ("ds",      "db",      "governs CAP & quorums", True,  0),
        ("ds",      "storage", "governs durability",    True,  0),
    ]
    return render_rel_graph(nodes, edges, w=1024, h=440)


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
        await browser.close()
    # Rule 49: <= 410x285pt (2048px wide -> ~360 DPI gives ~409pt wide, ~176pt high)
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
    p0 = SCRATCH / "hld_rel_live_pre.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    if any("paragraph" in el and ne.para_text(el).strip() == "How the HLD Pillars Relate" for el in body):
        print("Relationship map already exists in 2. HLD. Skipping.", flush=True)
        return

    anchor = next((el for el in body if "paragraph" in el and ne.para_text(el).strip().startswith("21-Step Study Note Standard")), None)
    assert anchor is not None, "Could not find 21-Step Study Note Standard heading!"
    ins_idx = anchor["startIndex"]

    b = ne.BatchNoteBuilder()
    b.add_h2("How the HLD Pillars Relate")
    b.add_body([
        ("How a request flows across these core pillars: ", True),
        (
            "Every user request starts at Traffic Ingress (DNS routing and entry gateways), then passes through "
            "Edge & Load Balancing (edge caches and traffic splitters) to reach healthy servers. Those servers "
            "check Distributed Caching & Locking (fast in-memory caches and coordination locks) first; cache misses "
            "and writes flow into Scaling Databases (sharded and replicated SQL/NoSQL stores), which offload heavy "
            "files and search indexes to Distributed Storage (object stores like S3). Underneath all of them sit "
            "Distributed Systems Foundations (CAP, consistency, quorums, and durability rules) that govern how "
            "every layer stays accurate and fault-tolerant.",
            False,
        ),
    ])
    b.ops.append({"op": "append", "text": "[[HLD_REL_IMG]]", "alignment": "CENTER", "space_above": 6, "space_below": 2})
    b.add_diagram(
        1,
        "How Distributed Systems Foundations, Traffic Ingress, Edge & Load Balancing, Distributed Caching & Locking, Scaling Databases, and Distributed Storage connect in production.",
    )

    f_ops = SCRATCH / "hld_rel_insert_ops.json"
    f_ops.write_text(json.dumps(b.ops, indent=2), encoding="utf-8")
    print(f"[t.n5w6y293ippa] Inserting relationship section at {ins_idx}...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{f_ops}" --index {ins_idx} --tab {TAB_ID}'), flush=True)

    # Style H2 + replace [[HLD_REL_IMG]] placeholder
    p1 = SCRATCH / "hld_rel_live_post.json"
    ne.dump_live(p1)
    doc1 = ne.load_json(p1)
    body1 = doc1.get("body", doc1).get("content", [])

    h2_el = next((el for el in body1 if "paragraph" in el and ne.para_text(el).strip() == "How the HLD Pillars Relate"), None)
    img_el = next((el for el in body1 if "paragraph" in el and ne.para_text(el).strip() == "[[HLD_REL_IMG]]"), None)
    end_el = next((el for el in body1 if "paragraph" in el and ne.para_text(el).strip().startswith("21-Step Study Note Standard")), None)
    assert h2_el and img_el and end_el

    style_ops = [ne.make_raw_para_style(h2_el["startIndex"], h2_el["endIndex"], shading_rgb=ne.H2_BG_RGB, border_left=ne.H2_BORDER)]
    for el in body1:
        ps = el.get("startIndex", 0)
        pe = el.get("endIndex", 0)
        if ps <= h2_el["startIndex"] or ps >= end_el["startIndex"]:
            continue
        if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") != "NORMAL_TEXT":
            style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {
                "range": {"startIndex": ps, "endIndex": pe, "tabId": TAB_ID},
                "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                "fields": "namedStyleType,shading,borderLeft",
            }}})
    fs = SCRATCH / "hld_rel_style_ops.json"
    fs.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{fs}" --tab {TAB_ID}'), flush=True)

    img_s = img_el["startIndex"]
    ne.run_gdocs(f"mutate delete {DOC_ID} {img_s} {img_el['endIndex'] - 1} --confirm --tab {TAB_ID}")
    print(ne.run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png}" --index {img_s} --tab {TAB_ID}'), flush=True)
    print("COMPLETE: 2. HLD Relationship Map inserted!", flush=True)


if __name__ == "__main__":
    main()
