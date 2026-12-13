import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
from ingress_rule68_content import CONTENT

TAB_ID = "t.a1nop1g6zmy9"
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

HIGHLIGHTS = {
    "2.7": ["Token Bucket", "Sliding Window Counter", "HTTP 429 Too Many Requests", "Redis Lua script", "race condition", "Load shedding", "goodput collapse", "Retry-After", "fail-open", "LIFO"],
    "2.2": ["Content Delivery Network (CDN)", "Points of Presence (PoPs)", "cache hit", "Cache-Control", "Origin Shield", "Dynamic Site Acceleration (DSA)", "Edge Workers", "stale-while-revalidate", "thundering herd", "V8 isolates"],
    "2.3": ["Layer 4 (L4) load balancing", "Layer 7 (L7) load balancing", "Direct Server Return (DSR)", "TCP termination", "connection table", "IPVS", "Maglev", "Envoy", "asymmetric", "VIP (Virtual IP)"],
    "2.4": ["Round Robin", "Least Connections", "Power of Two Choices (P2C)", "Consistent Hashing", "Virtual Nodes (vnodes)", "hash(key) % N", "1/N", "herd effect", "hot spot", "Bounded-Load"],
}


def find_prose_slots(body: list):
    """Locate exact [del_start, del_end) prose-only ranges for Steps 1..20 of 2.7, 2.2, 2.3, 2.4."""
    slots = []  # (del_start, del_end, topic_code, step_num)
    cur_note = None
    cur_step = None
    step_els = []

    def flush_step():
        if cur_note not in CONTENT or cur_step not in CONTENT[cur_note] or not step_els:
            return
        # Collect leading P elements before first IMG, TBL, or CODE (or all P for step 4)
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
            slots.append((leading_p[0]["startIndex"], leading_p[-1]["endIndex"], cur_note, cur_step))

    for el in body:
        if "paragraph" in el:
            st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
            txt = ne.para_text(el).strip()
            if st == "HEADING_1":
                flush_step()
                cur_step = None
                step_els = []
                cur_note = txt[:3] if txt[:3] in CONTENT else None
            elif cur_note and st == "HEADING_2":
                flush_step()
                step_els = []
                m0 = txt.split(".")[0]
                cur_step = int(m0) if m0.isdigit() else None
            elif cur_note and cur_step is not None:
                step_els.append(el)
        elif "table" in el and cur_note and cur_step is not None:
            step_els.append(el)
    flush_step()
    return slots


def build_slot_reqs(del_start: int, del_end: int, paras: list, topic_code: str):
    full_text = "\n".join("".join(s for s, _ in segs) for segs in paras)
    meta = []
    pos = 0
    for idx_p, segs in enumerate(paras):
        rs = pos
        ptxt = "".join(s for s, _ in segs)
        pos += len(ptxt)
        re_end = pos + 1  # includes trailing \n (either between paras or the preserved final \n)
        meta.append((rs, re_end, segs))
        if idx_p < len(paras) - 1:
            pos += 1

    reqs = [
        {"deleteContentRange": {"range": {"startIndex": del_start, "endIndex": del_end - 1, "tabId": TAB_ID}}},
        {"insertText": {"location": {"index": del_start, "tabId": TAB_ID}, "text": full_text}},
        {
            "updateParagraphStyle": {
                "range": {"startIndex": del_start, "endIndex": del_start + len(full_text) + 1, "tabId": TAB_ID},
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

    hl_list = HIGHLIGHTS.get(topic_code, [])
    for rs, re_end, segs in meta:
        s, e = del_start + rs, del_start + re_end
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
        for phrase in hl_list:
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
    p0 = SCRATCH / "ing_rule68_pre.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    slots = find_prose_slots(body)
    print(f"Found {len(slots)} prose slots across 2.7, 2.2, 2.3, 2.4 (expected 80).", flush=True)
    assert len(slots) == 80, f"Expected 80 slots (4 notes x 20 steps), got {len(slots)}"

    # Descending startIndex so every earlier index remains untouched!
    slots.sort(key=lambda x: x[0], reverse=True)

    all_reqs = []
    for ds, de, tc, sn in slots:
        all_reqs.extend(build_slot_reqs(ds, de, CONTENT[tc][sn], tc))

    print(f"Total atomic API requests: {len(all_reqs)}. Sending in batches of <= 350...", flush=True)
    chunk_size = 350
    for ci in range(0, len(all_reqs), chunk_size):
        chunk = all_reqs[ci:ci + chunk_size]
        ops = [{"op": "raw", "raw_request": r} for r in chunk]
        bf = SCRATCH / f"ing_rule68_batch_{ci // chunk_size}.json"
        bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
        print(f"  Batch {ci // chunk_size + 1}: {len(ops)} reqs...", flush=True)
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {TAB_ID}'), flush=True)

    print("RULE 68 LONG-FORM EXPANSION COMPLETE FOR 2.7, 2.2, 2.3, 2.4!", flush=True)


if __name__ == "__main__":
    main()
