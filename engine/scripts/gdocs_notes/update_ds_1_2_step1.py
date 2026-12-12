import asyncio
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
from claude_icon_tiles import FONT, render_icon_tile_specs, wrap_svg

TAB_ID = "t.wtjk7egjht0y"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
CAP_RGB = {"red": 0.34901962, "green": 0.4, "blue": 0.47058824}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}

HIGHLIGHT_PHRASES = [
    "Vertical Scaling (Scaling Up)",
    "Horizontal Scaling (Scaling Out)",
    "Amdahl's Law",
    "Universal Scalability Law (USL)",
    "serial fraction",
    "coherency delay",
    "retrograde scaling",
    "Single Point of Failure",
]


def build_amdahl_usl_graph_svg():
    """Plot Ideal Linear vs. Amdahl's Law (alpha=0.05) vs. USL (alpha=0.05, beta=0.002)."""
    w, h = 1024, 620
    # Plot box
    x0, y0 = 105, 520   # origin (N=0, C=0)
    pw, ph = 840, 410   # plot width & height
    n_max = 60.0
    y_max = 25.0

    def px(n):
        return x0 + (n / n_max) * pw

    def py(c):
        return y0 - (min(c, y_max) / y_max) * ph

    def amdahl(n, a=0.05):
        return 1.0 / (a + (1.0 - a) / n)

    def usl(n, a=0.05, b=0.002):
        return n / (1.0 + a * (n - 1.0) + b * n * (n - 1.0))

    parts = []
    # Title
    parts.append(
        f'<text x="{w/2}" y="44" text-anchor="middle" font-family=\'{FONT}\' font-size="25" font-weight="700" fill="#1E293B">'
        "Scaling Curves: Ideal Linear vs. Amdahl's Law vs. USL</text>"
    )
    parts.append(
        f'<text x="{w/2}" y="72" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">'
        "Example with 5% serial work (\u03b1 = 0.05) and 0.2% cross-node sync delay (\u03b2 = 0.002)</text>"
    )

    # Shaded Retrograde Scaling zone (N >= 22 to 60)
    n_star = math.sqrt((1.0 - 0.05) / 0.002)  # ~21.79
    x_star = px(n_star)
    parts.append(
        f'<rect x="{x_star:.1f}" y="{y0 - ph}" width="{x0 + pw - x_star:.1f}" height="{ph}" fill="#FFE4E6" opacity="0.45"/>'
    )
    parts.append(
        f'<text x="{(x_star + x0 + pw)/2:.1f}" y="{y0 - ph + 30}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#BE123C">'
        "Retrograde Scaling Zone (More Nodes = Less Speed)</text>"
    )

    # Grid lines + Y ticks
    for yv in [0, 5, 10, 15, 20, 25]:
        yy = py(yv)
        parts.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0+pw}" y2="{yy:.1f}" stroke="#E2E8F0" stroke-width="1.5"/>')
        parts.append(f'<text x="{x0 - 14}" y="{yy + 6:.1f}" text-anchor="end" font-family=\'{FONT}\' font-size="16" fill="#475569">{yv}x</text>')

    # X ticks
    for nv in [1, 10, 20, 30, 40, 50, 60]:
        xx = px(nv)
        parts.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y0-ph}" stroke="#E2E8F0" stroke-width="1.5"/>')
        parts.append(f'<text x="{xx:.1f}" y="{y0 + 28}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" fill="#475569">{nv}</text>')

    # Axes
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0+pw}" y2="{y0}" stroke="#1E293B" stroke-width="3"/>')
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0-ph}" stroke="#1E293B" stroke-width="3"/>')

    # Axis titles
    parts.append(f'<text x="{x0 + pw/2}" y="{h - 28}" text-anchor="middle" font-family=\'{FONT}\' font-size="18" font-weight="700" fill="#1E293B">Number of Servers / Cores (N)</text>')
    parts.append(
        f'<text x="34" y="{y0 - ph/2}" text-anchor="middle" font-family=\'{FONT}\' font-size="18" font-weight="700" fill="#1E293B" '
        f'transform="rotate(-90 34 {y0 - ph/2})">Effective Speedup C(N)</text>'
    )

    # Amdahl 1/alpha = 20x horizontal ceiling line
    y_ceil = py(20.0)
    parts.append(f'<line x1="{x0}" y1="{y_ceil:.1f}" x2="{x0+pw}" y2="{y_ceil:.1f}" stroke="#1D4ED8" stroke-width="2" stroke-dasharray="8 6"/>')
    parts.append(
        f'<text x="{x0 + 18}" y="{y_ceil - 10:.1f}" font-family=\'{FONT}\' font-size="15" font-weight="700" fill="#1D4ED8">'
        "Amdahl Ceiling: 1/\u03b1 = 20x max (never crosses)</text>"
    )

    # Ideal linear line (from N=1 to N=25 so it stays in plot box)
    parts.append(
        f'<line x1="{px(1):.1f}" y1="{py(1):.1f}" x2="{px(25):.1f}" y2="{py(25):.1f}" '
        'stroke="#64748B" stroke-width="3" stroke-dasharray="10 7"/>'
    )
    parts.append(
        f'<text x="{px(25) + 8:.1f}" y="{py(24.2):.1f}" font-family=\'{FONT}\' font-size="15" font-weight="700" fill="#475569">'
        "Ideal Linear (C = N)</text>"
    )

    # Amdahl curve
    am_pts = " ".join(f"{px(n):.1f},{py(amdahl(n)):.1f}" for n in range(1, 61))
    parts.append(f'<polyline points="{am_pts}" fill="none" stroke="#1D4ED8" stroke-width="4.5" stroke-linejoin="round"/>')
    parts.append(
        f'<text x="{px(58):.1f}" y="{py(amdahl(58)) - 12:.1f}" text-anchor="end" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#1D4ED8">'
        "Amdahl's Law (\u03b2 = 0)</text>"
    )

    # USL curve
    usl_pts = " ".join(f"{px(n):.1f},{py(usl(n)):.1f}" for n in range(1, 61))
    parts.append(f'<polyline points="{usl_pts}" fill="none" stroke="#BE123C" stroke-width="4.8" stroke-linejoin="round"/>')

    # Peak N* marker
    c_star = usl(n_star)
    cx_s, cy_s = px(n_star), py(c_star)
    parts.append(f'<line x1="{cx_s:.1f}" y1="{y0}" x2="{cx_s:.1f}" y2="{cy_s:.1f}" stroke="#BE123C" stroke-width="2.2" stroke-dasharray="5 5"/>')
    parts.append(f'<circle cx="{cx_s:.1f}" cy="{cy_s:.1f}" r="8" fill="#BE123C" stroke="#FFFFFF" stroke-width="2.5"/>')
    parts.append(
        f'<text x="{cx_s:.1f}" y="{cy_s - 18:.1f}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#BE123C">'
        f"Peak N* \u2248 22 ({c_star:.1f}x)</text>"
    )
    parts.append(
        f'<text x="{px(52):.1f}" y="{py(usl(52)) + 26:.1f}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#BE123C">'
        "USL (\u03b2 = 0.002)</text>"
    )

    return wrap_svg("\n".join(parts), w, h), w, h


NEW_STEP1_PARAGRAPHS = [
    [
        ("Why this matters so much:", True),
        (" Every system starts on a single computer. When traffic grows, that single computer runs out of CPU, memory, or network capacity. Understanding how capacity grows—and the exact mathematical reasons why adding hardware eventually stops helping—is the foundation of every High-Level Design decision.", False),
    ],
    [
        ("First, ", True),
        ("Vertical Scaling (Scaling Up)", True),
        (": Vertical scaling means keeping your entire system on one single machine and upgrading its internal hardware—more CPU cores, more RAM, faster NVMe disks, and higher network bandwidth. Because everything stays inside one operating system and one shared memory space, threads communicate at nanosecond RAM speeds without sending messages over a network, and there is zero distributed coordination overhead. ", False),
        ("However,", True),
        (" vertical scaling hits two hard walls: physical hardware limits (there is a largest machine any cloud or chipmaker can build) and non-linear cost (doubling top-tier hardware often costs 4x to 10x more, while leaving you with a ", False),
        ("Single Point of Failure", True),
        (").", False),
    ],
    [
        ("Second, ", True),
        ("Horizontal Scaling (Scaling Out)", True),
        (": Horizontal scaling means adding more independent machines side by side and splitting incoming work across all of them. Instead of relying on one giant box, each machine handles a slice of the traffic or data. This removes the single-machine hardware ceiling and gives you built-in fault tolerance—if one server crashes, the remaining servers keep serving requests. ", False),
        ("However,", True),
        (" moving from one machine to many introduces two hidden taxes that do not exist on a single box: network round-trips between machines and the cost of keeping shared state consistent across them.", False),
    ],
    [
        ("Third, ", True),
        ("Amdahl's Law", True),
        (" (The Serial Bottleneck Ceiling): Even if you add a thousand servers, your system cannot speed up infinitely. Every workload splits into two parts: a parallel fraction (1 - \u03b1) that can be divided cleanly across many workers, and a ", False),
        ("serial fraction", True),
        (" (\u03b1) that must run one step at a time in a single line (such as acquiring a global lock, writing to one single leader row, or merging final results). Amdahl's Law shows that maximum speedup is strictly S(N) = 1 / (\u03b1 + (1 - \u03b1) / N). As the number of machines N grows huge, (1 - \u03b1) / N shrinks toward zero, leaving a permanent ceiling of 1 / \u03b1. That is, if even 5% of your request must wait in a single serial line (\u03b1 = 0.05), even a million servers can never make your system more than 20x faster [1].", False),
    ],
    [
        ("Fourth, the ", True),
        ("Universal Scalability Law (USL)", True),
        (" (Coherency Delay & Retrograde Scaling): Amdahl's Law still sounds too optimistic because it assumes servers never talk to each other (\u03b2 = 0). In real distributed systems, servers often must coordinate and sync shared state (cache invalidation, leader election, distributed locks, or replication). Dr. Neil Gunther's Universal Scalability Law models this with a second penalty term: C(N) = N / (1 + \u03b1(N - 1) + \u03b2N(N - 1)) [2]. ", False),
        ("First is contention (\u03b1(N - 1)):", True),
        (" waiting in line for shared serial resources, which flattens your throughput curve. ", False),
        ("Second is coherency delay (\u03b2N(N - 1)):", True),
        (" the point-to-point chatter needed for N nodes to agree on shared data. Notice that N(N - 1) grows quadratically (like N\u00b2) because every new server has to talk to every existing server. Past a critical sweet spot N* = \u221a((1 - \u03b1) / \u03b2), that cross-node sync chatter eats more time than the new server contributes—so adding another machine makes total system throughput drop (", False),
        ("retrograde scaling", True),
        (") [2].", False),
    ],
    [
        ("What this is NOT:", True),
        (" Scaling is not a substitute for fixing inefficient algorithms, missing database indexes, or chatty network calls. Throwing extra hardware at wasteful code simply hits the Amdahl ceiling and USL drop-off much earlier and at a much higher cloud bill.", False),
    ],
]


def main():
    img_dir = SCRATCH / "sec_ds_1_2_imgs"
    graph_fname = "d01b_amdahl_usl_graph.png"
    asyncio.run(render_icon_tile_specs([(graph_fname, build_amdahl_usl_graph_svg())], img_dir))

    # 1. Live dump t.wtjk7egjht0y
    p0 = SCRATCH / "ds_1_2_step1_pre.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    # Locate 1.2 H1 -> 1. The concept in detail (H2) -> Diagram 1 image paragraph
    in_1_2 = False
    h2_idx = None
    img1_idx = None
    for i, el in enumerate(body):
        if "paragraph" not in el:
            continue
        txt = ne.para_text(el).strip()
        if txt == "1.2 Vertical vs. Horizontal Scaling (Amdahl's & USL)":
            in_1_2 = True
            continue
        if in_1_2 and h2_idx is None and txt == "1. The concept in detail":
            h2_idx = i
            continue
        if h2_idx is not None and any("inlineObjectElement" in e for e in el["paragraph"].get("elements", [])):
            img1_idx = i
            break

    assert h2_idx is not None and img1_idx is not None and img1_idx > h2_idx + 1, f"Unexpected indices h2={h2_idx}, img1={img1_idx}"
    del_start = body[h2_idx + 1]["startIndex"]
    del_end = body[img1_idx]["startIndex"]  # keep Diagram 1 untouched!
    print(f"Replacing old Step 1 prose range [{del_start}, {del_end}) with deep Rule 65 prose + Rule 66 Amdahl/USL graph...", flush=True)

    # Build text + style requests at del_start
    lines = []
    meta = []  # (start_off, end_off, kind, segs_or_none)
    full_text = ""
    for segs in NEW_STEP1_PARAGRAPHS:
        rs = len(full_text)
        txt = "".join(s for s, _ in segs)
        full_text += txt + "\n"
        re_end = len(full_text)
        meta.append((rs, re_end, "body", segs))

    # Add graph placeholder + caption right after the 6 conceptual paragraphs
    g_rs = len(full_text)
    full_text += "[[IMG_GRAPH]]\n"
    meta.append((g_rs, len(full_text), "img_ph", None))

    c_rs = len(full_text)
    cap_txt = "Diagram 1B: Mathematical Graph — Ideal Linear Scaling vs. Amdahl's Law (1/\u03b1 ceiling) vs. Universal Scalability Law (USL peak N* and retrograde scaling drop)."
    full_text += cap_txt + "\n"
    meta.append((c_rs, len(full_text), "caption", None))

    reqs = [
        {"deleteContentRange": {"range": {"startIndex": del_start, "endIndex": del_end, "tabId": TAB_ID}}},
        {"insertText": {"location": {"index": del_start, "tabId": TAB_ID}, "text": full_text}},
        {
            "updateParagraphStyle": {
                "range": {"startIndex": del_start, "endIndex": del_start + len(full_text), "tabId": TAB_ID},
                "paragraphStyle": {
                    "namedStyleType": "NORMAL_TEXT",
                    "alignment": "START",
                    "spaceAbove": {"magnitude": 0, "unit": "PT"},
                    "spaceBelow": {"magnitude": 8, "unit": "PT"},
                },
                "fields": "namedStyleType,alignment,spaceAbove,spaceBelow,shading,borderLeft",
            }
        },
        {
            "updateTextStyle": {
                "range": {"startIndex": del_start, "endIndex": del_start + len(full_text), "tabId": TAB_ID},
                "textStyle": {"bold": False, "italic": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}},
                "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
            }
        },
    ]

    for rs, re_end, kind, segs in meta:
        s, e = del_start + rs, del_start + re_end
        if kind == "body":
            cur = s
            para_txt = ""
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
                para_txt += seg_txt
            for phrase in HIGHLIGHT_PHRASES:
                idx = para_txt.find(phrase)
                if idx != -1:
                    reqs.append({
                        "updateTextStyle": {
                            "range": {"startIndex": s + idx, "endIndex": s + idx + len(phrase), "tabId": TAB_ID},
                            "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}},
                            "fields": "backgroundColor",
                        }
                    })
        elif kind == "img_ph":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 2, "unit": "PT"}},
                    "fields": "alignment,spaceAbove,spaceBelow",
                }
            })
        elif kind == "caption":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 14, "unit": "PT"}},
                    "fields": "alignment,spaceAbove,spaceBelow",
                }
            })
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID},
                    "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": CAP_RGB}}},
                    "fields": "italic,fontSize,foregroundColor",
                }
            })

    ops = [{"op": "raw", "raw_request": r} for r in reqs]
    bf = SCRATCH / "ds_1_2_step1_ops.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {TAB_ID}'), flush=True)

    # 2. Live dump -> replace [[IMG_GRAPH]] with d01b_amdahl_usl_graph.png
    p1 = SCRATCH / "ds_1_2_step1_pre_img.json"
    ne.dump_live(p1)
    doc1 = ne.load_json(p1)
    body1 = doc1.get("body", doc1).get("content", [])
    ph = next((el for el in body1 if "paragraph" in el and ne.para_text(el).strip() == "[[IMG_GRAPH]]"), None)
    assert ph is not None, "Could not find [[IMG_GRAPH]] placeholder!"
    ps, pe = ph["startIndex"], ph["endIndex"]
    ne.run_gdocs(f"mutate delete {DOC_ID} {ps} {pe - 1} --confirm --tab {TAB_ID}")
    png = img_dir / graph_fname
    ne.run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png}" --index {ps} --tab {TAB_ID}')
    print(f"Inserted {graph_fname} at index {ps}!", flush=True)


if __name__ == "__main__":
    main()
