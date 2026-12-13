import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

TAB_ID = "t.wtjk7egjht0y"
ne.TAB_ID = TAB_ID
DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}

GRAPH_1_2_PARAS = [
    [
        ("How to read this graph (Beginner to Advanced):", True),
    ],
    [
        ("First (Beginner — The Axes and Dashed Line):", True),
        (" Look at the bottom axis (Number of Servers N, from 1 to 60) and the left axis (Effective Speedup C(N), from 0x to 25x). The gray dashed diagonal line shows the dream every beginner expects: Ideal Linear Scaling (10 servers = 10x speed, 20 servers = 20x speed).", False),
    ],
    [
        ("Second (Intermediate — Why the Blue Line Flattens and the Red Line Drops):", True),
        (" Follow the solid blue Amdahl's Law curve (\u03b1 = 0.05, \u03b2 = 0). Because 5% of every request must wait in one serial line, the blue curve bends and hits an invisible wall at 1/\u03b1 = 20x—even 1,000 servers never cross that dashed blue ceiling [1]. Now follow the solid red USL curve (\u03b1 = 0.05, \u03b2 = 0.002): it climbs up to Peak N* \u2248 22 servers (about 7.4x speed) and then bends downward into the pink Retrograde Scaling Zone, where 50 servers actually deliver less work than 22 [2].", False),
    ],
    [
        ("Third (Advanced — The Architectural Takeaway):", True),
        (" That downward bend happens because cross-node coherency delay grows quadratically as \u03b2N(N - 1)—every new server adds pairwise sync chatter with every existing server. Senior architects use this exact curve to know when to stop adding nodes to a shared cluster and instead split state into independent shards or cells (shrinking \u03b2 toward zero) [2].", False),
    ],
]

GRAPH_1_1_PARAS = [
    [
        ("How to read this graph (Beginner to Advanced):", True),
    ],
    [
        ("First (Beginner — The Four Bars):", True),
        (" Each horizontal bar shows how long it takes a computer to fetch one piece of data. On a single computer, reading from Main Memory (RAM) takes ~100 nanoseconds (the tiny green bar at the top—our 1x baseline).", False),
    ],
    [
        ("Second (Intermediate — The Hidden Jump Across the Network):", True),
        (" Look at how fast the time explodes even inside one building: reading from a fast NVMe SSD is 1,000x slower (~100 \u00b5s), and sending one network message to another server in the same cloud region is 5,000x slower (~500 \u00b5s). Crossing an ocean to another continent jumps to ~150 ms—1,500,000x slower than reading local RAM [2].", False),
    ],
    [
        ("Third (Advanced — Why This Forces Distributed Architecture):", True),
        (" Because a network hop is thousands to millions of times slower than RAM, you cannot treat remote method calls like local function calls (Fallacy #2: Latency is Zero [4]). Senior engineers design around this speed gap using batching, local caching, asynchronous queues, and placing regional replicas close to users.", False),
    ],
]

HIGHLIGHT_PHRASES = [
    "Ideal Linear Scaling",
    "1/\u03b1 = 20x",
    "Peak N* \u2248 22",
    "Retrograde Scaling Zone",
    "\u03b2N(N - 1)",
    "1x baseline",
    "5,000x slower",
    "1,500,000x slower",
]


def build_insert_reqs(insert_idx: int, paras: list):
    full_text = ""
    meta = []
    for segs in paras:
        rs = len(full_text)
        full_text += "".join(s for s, _ in segs) + "\n"
        meta.append((rs, len(full_text), segs))

    reqs = [
        {"insertText": {"location": {"index": insert_idx, "tabId": TAB_ID}, "text": full_text}},
        {
            "updateParagraphStyle": {
                "range": {"startIndex": insert_idx, "endIndex": insert_idx + len(full_text), "tabId": TAB_ID},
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
                "range": {"startIndex": insert_idx, "endIndex": insert_idx + len(full_text), "tabId": TAB_ID},
                "textStyle": {"bold": False, "italic": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}},
                "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
            }
        },
    ]

    for rs, re_end, segs in meta:
        s = insert_idx + rs
        cur = s
        ptxt = ""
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
            ptxt += seg_txt
        for phrase in HIGHLIGHT_PHRASES:
            idx = ptxt.find(phrase)
            if idx != -1:
                reqs.append({
                    "updateTextStyle": {
                        "range": {"startIndex": s + idx, "endIndex": s + idx + len(phrase), "tabId": TAB_ID},
                        "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}},
                        "fields": "backgroundColor",
                    }
                })
    return reqs


def main():
    p0 = SCRATCH / "ds_add_graph_expl_pre.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    # Check idempotency
    for el in body:
        if "paragraph" in el and "How to read this graph (Beginner to Advanced):" in ne.para_text(el):
            print("Graph explanations already exist! Skipping duplicate insert.")
            return

    targets = []
    for el in body:
        if "paragraph" not in el:
            continue
        txt = ne.para_text(el).strip()
        if txt.startswith("Diagram 1B: Mathematical Graph"):
            targets.append((el["endIndex"], "1.2", GRAPH_1_2_PARAS))
        elif txt.startswith("Diagram 2: Speed gap: why network hops"):
            targets.append((el["endIndex"], "1.1", GRAPH_1_1_PARAS))

    assert len(targets) == 2, f"Expected 2 graph caption targets, found {len(targets)}: {[t[1] for t in targets]}"
    # Sort descending by endIndex so earlier indices stay valid!
    targets.sort(key=lambda x: x[0], reverse=True)

    all_reqs = []
    for ins_idx, label, paras in targets:
        print(f"Inserting graph explanation for {label} at index {ins_idx}...", flush=True)
        all_reqs.extend(build_insert_reqs(ins_idx, paras))

    ops = [{"op": "raw", "raw_request": r} for r in all_reqs]
    bf = SCRATCH / "ds_add_graph_expl_ops.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {TAB_ID}'), flush=True)


if __name__ == "__main__":
    main()
