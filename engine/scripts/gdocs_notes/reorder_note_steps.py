import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json
from real_world_examples import REAL_WORLD_EXAMPLES

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
IMG_ROOT = SCRATCH / "icon_tile_231"

# Exact Claude Section 3.1 RGB tokens
H2_BG_RGB = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
H2_TEXT_RGB = {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}
H2_BORDER = {
    "color": {"color": {"rgbColor": H2_TEXT_RGB}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 4.5, "unit": "PT"},
}
CALLOUT_BG_RGB = {"red": 1.0, "green": 0.96862745, "blue": 0.8509804}
CALLOUT_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.70980394, "green": 0.32941177, "blue": 0.039215688}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 4, "unit": "PT"},
}
WORDS_BG_RGB = {"red": 0.9411765, "green": 0.972549, "blue": 1.0}
WORDS_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.11372549, "green": 0.30588236, "blue": 0.84705883}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 4, "unit": "PT"},
}
INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
CAP_RGB = {"red": 0.34901962, "green": 0.4, "blue": 0.47058824}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}
HEADER_BG = {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}
WHITE_RGB = {"red": 1.0, "green": 1.0, "blue": 1.0}
ZEBRA_BG = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}

# New step order mapping: (new_step_num, new_h2_title, old_step_num_or_None, png_filename)
NEW_ORDER = [
    (1, "1. The concept in detail", 1, "d01.png"),         # + merges old Step 7!
    (2, "2. Real-world example", None, "d02_realworld.png"),
    (3, "3. Where it fits in system design", 4, "d04.png"),
    (4, "4. Before you start: the basics", 6, "d06.png"),
    (5, "5. History and origin", 2, "d02.png"),
    (6, "6. Why it has this name", 3, "d03.png"),
    (7, "7. The problem it solves", 8, "d08.png"),
    (8, "8. Real-life analogy", 9, "d09.png"),
    (9, "9. Where you will use it", 5, "d05.png"),
]

RULE60_STEPS = [
    ("1", "The concept in detail", "Diagram", "The full idea in several explained paragraphs: what it is, how the parts work together, why you would choose it, and what it is not. It opens with why it matters and ends with a 'Key idea:' callout. It is a full explanation, not a short summary. The H1 name is only the title, not a step."),
    ("2", "Real-world example", "Diagram", "One familiar application broken down for a beginner: a words-you-need box, one user action walked step by step, what breaks without the concept and what changes with it, real products named honestly, and three 'what to notice' points (Rule 59)."),
    ("3", "Where it fits in system design", "Diagram", "The design level it belongs to (requirements, high-level design, application architecture, low-level design), with the current level highlighted."),
    ("4", "Before you start: the basics", "Diagram", "Plain definitions for beginners. Every term is explained before it is used."),
    ("5", "History and origin", "Diagram", "What existed before, the problem that hurt, a timeline (year, event, who), who invented it and where to read, and a 'please verify' line."),
    ("6", "Why it has this name", "Diagram", "A short version, a word breakdown (word, why, example), how the name connects to the core idea, and a caution about a misleading word."),
    ("7", "The problem it solves", "Diagram", "A detailed story, why it happens, and what the pattern changes."),
    ("8", "Real-life analogy", "Diagram", "An analogy from outside software and where it stops. It never repeats step 2."),
    ("9", "Where you will use it", "Diagram", "Real situations, frameworks, tools, typical jobs, how to recognise it, and an honest warning about where it is not the main choice."),
    ("10", "The parts", "Diagram", "Each component and its role, then each part in detail."),
    ("11", "How the parts cooperate", "Diagram", "A step-by-step flow."),
    ("12", "What happens inside the tools", "Diagram", "How real frameworks implement it behind the scenes."),
    ("13", "See it in code", "Diagram", "Sample code explained line by line, with a short trace of using it."),
    ("14", "Error handling and testing", "Diagram", "What can fail, how it fails safely, and the test layers, including negative tests."),
    ("15", "Going deeper", "Diagram", "Advanced points."),
    ("16", "Common beginner mistakes", "Diagram", "The mistakes and why they happen."),
    ("17", "Close relatives", "Diagram", "A comparison with similar patterns."),
    ("18", "When to use it and trade-offs", "Diagram", "A decision guide, benefits, costs and real tools."),
    ("19", "Questions an interviewer may ask", "Diagram", "Questions with answers."),
    ("20", "Check yourself", "Diagram", "Self-test questions with answers."),
    ("21", "References", "Diagram", "Books, articles, standards and documentation, numbered to match the inline citations (Rule 7)."),
]


def run_gdocs(cmd: str, max_retries: int = 5) -> str:
    for attempt in range(1, max_retries + 1):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        out = (res.stdout or "") + "\n" + (res.stderr or "")
        if res.returncode == 0:
            return res.stdout
        low = out.lower()
        if any(tok in low for tok in ("429", "ratelimit", "rate_limit", "quota", "user-rate", "too many requests")):
            print(f"    [Rate limit {attempt}/{max_retries}] sleeping 65s...", flush=True)
            time.sleep(65)
            continue
        if attempt < max_retries:
            print(f"    [Transient error {attempt}/{max_retries}]: {out.strip()[:180]} -> retry 15s", flush=True)
            time.sleep(15)
            continue
        raise RuntimeError(f"CMD failed: {cmd}\n{out}")
    raise RuntimeError(f"Exhausted retries: {cmd}")


def dump_live(out_path: Path):
    stdout = run_gdocs(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID}")
    out_path.write_text(stdout, encoding="utf-8")


def send_raw_batch(raw_reqs: list, tag: str):
    if not raw_reqs:
        return
    ops = [{"op": "raw", "raw_request": r} for r in raw_reqs]
    bf = SCRATCH / f"batch_{tag}.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    out = run_gdocs(f'gdocs mutate batch {DOC_ID} --file "{bf}" --tab {TAB_ID}')
    print(f"    [batch {tag}] {len(ops)} reqs OK", flush=True)


def extract_old_steps_1_to_9(dump_path: Path, topic_id: str):
    """Extract live blocks for old Steps 1..9 of topic_id, preserving exact text runs, callouts, tables, and captions."""
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])
    in_topic = False
    slice_start = None
    slice_end = None
    steps = {}
    cur_step = None

    for el in content:
        if "paragraph" in el:
            p = el["paragraph"]
            st = p.get("paragraphStyle", {}).get("namedStyleType", "")
            txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
            if st == "HEADING_1":
                if txt.startswith(topic_id + " "):
                    in_topic = True
                    continue
                elif in_topic:
                    break
            if not in_topic:
                continue
            if st == "HEADING_2":
                m = re.match(r"^(\d+)\.", txt)
                if m:
                    snum = int(m.group(1))
                    if snum == 1 and slice_start is None:
                        slice_start = el["startIndex"]
                    if snum == 10:
                        slice_end = el["startIndex"]
                        break
                    if 1 <= snum <= 9:
                        cur_step = snum
                        steps[cur_step] = []
                        continue
            if cur_step is not None:
                # Classify paragraph: image-only, caption, callout, or normal body
                has_img = any("inlineObjectElement" in e for e in p.get("elements", []))
                if has_img:
                    continue  # Images will be re-inserted cleanly from local Icon-Tile PNGs!
                if not txt:
                    continue  # Blank spacers after tables will be regenerated cleanly per Rule 44
                if txt.startswith("Diagram "):
                    steps[cur_step].append({"kind": "caption", "text": txt})
                    continue
                # Extract exact text runs (preserving bold indigo & yellow highlights!)
                runs = []
                for e in p.get("elements", []):
                    if "textRun" not in e:
                        continue
                    c = e["textRun"].get("content", "").replace("\n", "")
                    if not c:
                        continue
                    ts = e["textRun"].get("textStyle", {})
                    bold = bool(ts.get("bold", False))
                    bg = ts.get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
                    yellow = bool(bg and bg.get("red", 0) > 0.95 and bg.get("green", 0) > 0.9 and bg.get("blue", 0) < 0.75)
                    runs.append({"text": c, "bold": bold, "yellow": yellow})
                ps = p.get("paragraphStyle", {})
                pbg = ps.get("shading", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
                is_callout = bool(pbg and pbg.get("red", 0) > 0.95 and pbg.get("green", 0) > 0.93 and pbg.get("blue", 0) < 0.9)
                steps[cur_step].append({"kind": "callout" if is_callout else "para", "runs": runs})
        elif "table" in el and in_topic and cur_step is not None:
            rows = []
            for r in el["table"]["tableRows"]:
                row_cells = []
                for c in r["tableCells"]:
                    ct = "".join(
                        e.get("textRun", {}).get("content", "")
                        for pe in c["content"]
                        if "paragraph" in pe
                        for e in pe["paragraph"]["elements"]
                    ).strip()
                    row_cells.append(ct)
                rows.append(row_cells)
            steps[cur_step].append({"kind": "table", "rows": rows})

    assert slice_start is not None and slice_end is not None, f"{topic_id}: could not find Steps 1..9 slice!"
    assert slice_start > 84000, f"Safety guard: {topic_id} slice_start {slice_start} inside 1.1/1.2!"
    assert len(steps) == 9, f"{topic_id}: expected 9 old steps, got {sorted(steps.keys())}"
    return slice_start, slice_end, steps


def build_new_blocks(topic_id: str, old_steps: dict):
    """Build ordered list of blocks for new Steps 1..9 (merging old 7 into 1, adding Rule 59 Step 2, reordering 3..9)."""
    slug = topic_id.replace(".", "_")
    rwe = REAL_WORLD_EXAMPLES[topic_id]
    blocks = []
    tables = []
    images = []

    def add_caption_reindexed(old_cap: str, new_num: int):
        new_cap = re.sub(r"^Diagram\s+\d+:", f"Diagram {new_num}:", old_cap)
        blocks.append({"kind": "caption", "text": new_cap})

    for new_num, new_title, old_num, png_name in NEW_ORDER:
        blocks.append({"kind": "h2", "text": new_title})

        if new_num == 1:
            # Step 1 = old Step 1 (excluding its trailing Key idea callout) + old Step 7 merged + old Step 1's Key idea callout
            s1_items = old_steps[1]
            s7_items = old_steps[7]
            s1_key_ideas = [x for x in s1_items if x["kind"] == "callout"]
            s1_main = [x for x in s1_items if x["kind"] != "callout"]
            s1_cap = None
            for x in s1_main:
                if x["kind"] == "caption":
                    s1_cap = x["text"]
                elif x["kind"] == "table":
                    t_idx = len(tables)
                    tables.append(x["rows"])
                    blocks.append({"kind": "tbl_ph", "id": f"__REORD_TBL_{t_idx}__"})
                else:
                    blocks.append(x)

            # Merge old Step 7 ("What it means") cleanly into Step 1 (drop old d07 image/caption)
            merged_lead_done = False
            for x in s7_items:
                if x["kind"] == "caption":
                    continue
                elif x["kind"] == "table":
                    t_idx = len(tables)
                    tables.append(x["rows"])
                    blocks.append({"kind": "tbl_ph", "id": f"__REORD_TBL_{t_idx}__"})
                elif x["kind"] == "para":
                    runs = list(x["runs"])
                    if not merged_lead_done:
                        runs = [{"text": "What it means (and what it is not): ", "bold": True, "yellow": False}] + runs
                        merged_lead_done = True
                    blocks.append({"kind": "para", "runs": runs})
                elif x["kind"] == "callout":
                    blocks.append(x)

            # Place Diagram 1 + caption
            img_id = f"__REORD_IMG_{len(images)}__"
            images.append((img_id, IMG_ROOT / slug / png_name))
            blocks.append({"kind": "img_ph", "id": img_id})
            add_caption_reindexed(s1_cap or f"Diagram 1: Core concept of {topic_id}", 1)
            # End Step 1 with its Key idea callout (per Rule 60!)
            for ki in s1_key_ideas:
                blocks.append(ki)

        elif new_num == 2:
            # Brand-new Rule 59 Real-world example!
            blocks.append({"kind": "para", "runs": [{"text": rwe["app_intro"], "bold": False, "yellow": False}]})
            # Words you need box
            w_txt = rwe["words_box"]
            lead, rest = w_txt.split(": ", 1)
            blocks.append({"kind": "words_box", "runs": [
                {"text": lead + ": ", "bold": True, "yellow": False},
                {"text": rest, "bold": False, "yellow": False},
            ]})
            # Numbered walkthrough paragraphs
            for line in rwe["walkthrough"].split("\n"):
                if line.startswith("Walk through"):
                    blocks.append({"kind": "para", "runs": [{"text": line, "bold": True, "yellow": False}]})
                else:
                    blocks.append({"kind": "para", "runs": [{"text": line, "bold": False, "yellow": False}]})
            # Without and with
            ww = rwe["without_with"]
            blocks.append({"kind": "para", "runs": [
                {"text": "Without and with: ", "bold": True, "yellow": False},
                {"text": ww, "bold": False, "yellow": False},
            ]})
            # Real products, honestly
            blocks.append({"kind": "para", "runs": [
                {"text": "Real products, honestly: ", "bold": True, "yellow": False},
                {"text": rwe["real_products"], "bold": False, "yellow": False},
            ]})
            # Diagram 2 (brand new Icon-Tile PNG!)
            img_id = f"__REORD_IMG_{len(images)}__"
            images.append((img_id, IMG_ROOT / slug / png_name))
            blocks.append({"kind": "img_ph", "id": img_id})
            blocks.append({"kind": "caption", "text": rwe["diagram_caption"]})
            # What to notice (3 points with "That is," lines)
            for line in rwe["notice"].split("\n"):
                if line.startswith("What to notice"):
                    blocks.append({"kind": "para", "runs": [{"text": line, "bold": True, "yellow": False}]})
                else:
                    blocks.append({"kind": "para", "runs": [{"text": line, "bold": False, "yellow": False}]})

        else:
            # Steps 3..9: preserve exact content & tables from old_num, attach Icon-Tile PNG + renumbered Diagram N caption
            s_items = old_steps[old_num]
            cap_text = None
            for x in s_items:
                if x["kind"] == "caption":
                    cap_text = x["text"]
                elif x["kind"] == "table":
                    t_idx = len(tables)
                    tables.append(x["rows"])
                    blocks.append({"kind": "tbl_ph", "id": f"__REORD_TBL_{t_idx}__"})
                else:
                    blocks.append(x)
            img_id = f"__REORD_IMG_{len(images)}__"
            images.append((img_id, IMG_ROOT / slug / png_name))
            blocks.append({"kind": "img_ph", "id": img_id})
            add_caption_reindexed(cap_text or f"Diagram {new_num}: Conceptual diagram", new_num)

    return blocks, tables, images


def compute_col_widths(num_cols: int, total_pt: float = 698.0):
    if num_cols == 2:
        return [210.0, 488.0]
    if num_cols == 3:
        return [165.0, 175.0, 358.0]
    if num_cols == 4:
        return [60.0, 155.0, 95.0, 388.0]
    w = round(total_pt / num_cols, 1)
    ws = [w] * num_cols
    ws[-1] = round(total_pt - w * (num_cols - 1), 1)
    return ws


def insert_and_style_tables_at_placeholders(tables: list, prefix: str, tag: str, col_widths_override=None):
    """Rule 50 & Rule 56 two-pass table insertion + live-index styling."""
    if not tables:
        return
    # Pass 1: find all table placeholders in live doc
    p1 = SCRATCH / f"reord_p1_{tag}.json"
    dump_live(p1)
    doc = load_doc_json(p1)
    content = doc.get("body", doc).get("content", [])
    ph_locs = []
    for el in content:
        if "paragraph" not in el:
            continue
        txt = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"].get("elements", [])).strip()
        if txt.startswith(prefix) and txt.endswith("__"):
            t_idx = int(txt[len(prefix):-2])
            ph_locs.append((el["startIndex"], el["endIndex"], t_idx))
    ph_locs.sort(key=lambda x: x[0], reverse=True)
    assert len(ph_locs) == len(tables), f"{tag}: found {len(ph_locs)} table placeholders, expected {len(tables)}"

    # Replace each placeholder (highest index down) with empty table + blank line after (Rule 44)
    # Wait: insertTable at startIndex AFTER deleting placeholder text!
    raw_ins = []
    for s, e, t_idx in ph_locs:
        rows = tables[t_idx]
        nr, nc = len(rows), len(rows[0])
        # Delete placeholder text (keep trailing \n so it becomes the Rule 44 blank line after the table!)
        raw_ins.append({"deleteContentRange": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID}}})
        raw_ins.append({"insertTable": {"rows": nr, "columns": nc, "location": {"index": s, "tabId": TAB_ID}}})
    send_raw_batch(raw_ins, f"{tag}_tbl_create")

    # Pass 2: live dump -> populate cell text + set 698pt column widths (Rule 56)
    p2 = SCRATCH / f"reord_p2_{tag}.json"
    dump_live(p2)
    doc2 = load_doc_json(p2)
    content2 = doc2.get("body", doc2).get("content", [])
    # Find the newly inserted empty tables (near our ph_locs range)
    min_s = min(x[0] for x in ph_locs) - 5
    empty_tables = []
    for el in content2:
        if "table" not in el:
            continue
        if el["startIndex"] < min_s:
            continue
        t = el["table"]
        # Check if first cell is empty
        first_txt = "".join(
            e.get("textRun", {}).get("content", "")
            for pe in t["tableRows"][0]["tableCells"][0]["content"]
            if "paragraph" in pe
            for e in pe["paragraph"]["elements"]
        ).strip()
        if first_txt == "":
            empty_tables.append(el)
        if len(empty_tables) == len(tables):
            break
    assert len(empty_tables) == len(tables), f"{tag}: found {len(empty_tables)} empty tables, expected {len(tables)}"

    # Populate cells from highest index down + set column widths & row shading
    pop_reqs = []
    for tbl_el, rows in reversed(list(zip(empty_tables, tables))):
        tbl_start = tbl_el["startIndex"]
        nr, nc = len(rows), len(rows[0])
        widths = col_widths_override if col_widths_override else compute_col_widths(nc, 698.0)
        for c_idx, w_pt in enumerate(widths):
            pop_reqs.append({
                "updateTableColumnProperties": {
                    "tableStartLocation": {"index": tbl_start, "tabId": TAB_ID},
                    "columnIndices": [c_idx],
                    "tableColumnProperties": {
                        "widthType": "FIXED_WIDTH",
                        "width": {"magnitude": w_pt, "unit": "PT"},
                    },
                    "fields": "width,widthType",
                }
            })
        for r_idx in range(nr - 1, -1, -1):
            bg = HEADER_BG if r_idx == 0 else (WHITE_RGB if r_idx % 2 == 1 else ZEBRA_BG)
            pop_reqs.append({
                "updateTableCellStyle": {
                    "tableRange": {
                        "tableCellLocation": {
                            "tableStartLocation": {"index": tbl_start, "tabId": TAB_ID},
                            "rowIndex": r_idx,
                            "columnIndex": 0,
                        },
                        "rowSpan": 1,
                        "columnSpan": nc,
                    },
                    "tableCellStyle": {
                        "backgroundColor": {"color": {"rgbColor": bg}},
                        "paddingTop": {"magnitude": 4, "unit": "PT"},
                        "paddingBottom": {"magnitude": 4, "unit": "PT"},
                    },
                    "fields": "backgroundColor,paddingTop,paddingBottom",
                }
            })
            row_el = tbl_el["table"]["tableRows"][r_idx]
            for c_idx in range(nc - 1, -1, -1):
                cell_txt = rows[r_idx][c_idx]
                if not cell_txt:
                    continue
                first_p = next(pe for pe in row_el["tableCells"][c_idx]["content"] if "paragraph" in pe)
                pop_reqs.append({
                    "insertText": {
                        "location": {"index": first_p["startIndex"], "tabId": TAB_ID},
                        "text": cell_txt,
                    }
                })
    send_raw_batch(pop_reqs, f"{tag}_tbl_pop")

    # Pass 3 (Rule 50!): live dump -> style exact cell text runs from real indices
    p3 = SCRATCH / f"reord_p3_{tag}.json"
    dump_live(p3)
    doc3 = load_doc_json(p3)
    content3 = doc3.get("body", doc3).get("content", [])
    styled_tables = []
    for el in content3:
        if "table" not in el or el["startIndex"] < min_s:
            continue
        first_txt = "".join(
            e.get("textRun", {}).get("content", "")
            for pe in el["table"]["tableRows"][0]["tableCells"][0]["content"]
            if "paragraph" in pe
            for e in pe["paragraph"]["elements"]
        ).strip()
        if any(first_txt == rows[0][0] for rows in tables):
            styled_tables.append(el)
        if len(styled_tables) == len(tables):
            break

    style_reqs = []
    for tbl_el in styled_tables:
        for r_idx, row_el in enumerate(tbl_el["table"]["tableRows"]):
            for c_idx, cell_el in enumerate(row_el["tableCells"]):
                for pe in cell_el["content"]:
                    if "paragraph" not in pe:
                        continue
                    ps, pe_end = pe["startIndex"], pe["endIndex"] - 1
                    if pe_end <= ps:
                        continue
                    if r_idx == 0:
                        ts = {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": WHITE_RGB}}}
                    elif c_idx == 0:
                        ts = {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}}
                    else:
                        ts = {"bold": False, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}}
                    style_reqs.append({
                        "updateTextStyle": {
                            "range": {"startIndex": ps, "endIndex": pe_end, "tabId": TAB_ID},
                            "textStyle": ts,
                            "fields": "bold,fontSize,foregroundColor",
                        }
                    })
    send_raw_batch(style_reqs, f"{tag}_tbl_style")


def reorder_one_topic(topic_id: str, dump_path: Path, dry_run: bool = False):
    print(f"\n=== Reordering Topic {topic_id} ===", flush=True)
    slice_start, slice_end, old_steps = extract_old_steps_1_to_9(dump_path, topic_id)
    blocks, tables, images = build_new_blocks(topic_id, old_steps)
    print(f"  Slice [{slice_start}:{slice_end}] -> {len(blocks)} blocks, {len(tables)} tables, {len(images)} images", flush=True)
    if dry_run:
        h2s = [b["text"] for b in blocks if b["kind"] == "h2"]
        print(f"  DRY-RUN H2s: {h2s}")
        return

    # 1. Build single combined string + exact local offsets for every block & run
    full_text = ""
    para_meta = []  # (rel_start, rel_end, block)
    run_meta = []   # (rel_start, rel_end, run_dict)
    for b in blocks:
        rs = len(full_text)
        if b["kind"] in ("h2", "caption"):
            full_text += b["text"] + "\n"
        elif b["kind"] in ("tbl_ph", "img_ph"):
            full_text += b["id"] + "\n"
        elif b["kind"] in ("para", "callout", "words_box"):
            for r in b["runs"]:
                rrs = len(full_text)
                full_text += r["text"]
                rre = len(full_text)
                if rre > rrs:
                    run_meta.append((rrs, rre, r))
            full_text += "\n"
        re_end = len(full_text)
        para_meta.append((rs, re_end, b))

    # 2. Delete old [slice_start, slice_end) + insert new full_text + apply all paragraph & text styles
    reqs = [
        {"deleteContentRange": {"range": {"startIndex": slice_start, "endIndex": slice_end, "tabId": TAB_ID}}},
        {"insertText": {"location": {"index": slice_start, "tabId": TAB_ID}, "text": full_text}},
    ]
    # Reset base style on entire inserted range first
    reqs.append({
        "updateParagraphStyle": {
            "range": {"startIndex": slice_start, "endIndex": slice_start + len(full_text), "tabId": TAB_ID},
            "paragraphStyle": {
                "namedStyleType": "NORMAL_TEXT",
                "alignment": "START",
                "spaceAbove": {"magnitude": 0, "unit": "PT"},
                "spaceBelow": {"magnitude": 8, "unit": "PT"},
            },
            "fields": "namedStyleType,alignment,spaceAbove,spaceBelow,shading,borderLeft",
        }
    })
    reqs.append({
        "updateTextStyle": {
            "range": {"startIndex": slice_start, "endIndex": slice_start + len(full_text), "tabId": TAB_ID},
            "textStyle": {
                "bold": False,
                "italic": False,
                "fontSize": {"magnitude": 11, "unit": "PT"},
                "foregroundColor": {"color": {"rgbColor": BODY_RGB}},
            },
            "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
        }
    })

    for rs, re_end, b in para_meta:
        s, e = slice_start + rs, slice_start + re_end
        if b["kind"] == "h2":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "namedStyleType": "HEADING_2",
                        "shading": {"backgroundColor": {"color": {"rgbColor": H2_BG_RGB}}},
                        "borderLeft": H2_BORDER,
                        "spaceAbove": {"magnitude": 22, "unit": "PT"},
                        "spaceBelow": {"magnitude": 10, "unit": "PT"},
                    },
                    "fields": "namedStyleType,shading,borderLeft,spaceAbove,spaceBelow",
                }
            })
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID},
                    "textStyle": {"foregroundColor": {"color": {"rgbColor": H2_TEXT_RGB}}},
                    "fields": "foregroundColor",
                }
            })
        elif b["kind"] == "callout":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "shading": {"backgroundColor": {"color": {"rgbColor": CALLOUT_BG_RGB}}},
                        "borderLeft": CALLOUT_BORDER,
                        "spaceAbove": {"magnitude": 4, "unit": "PT"},
                        "spaceBelow": {"magnitude": 10, "unit": "PT"},
                    },
                    "fields": "shading,borderLeft,spaceAbove,spaceBelow",
                }
            })
        elif b["kind"] == "words_box":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "shading": {"backgroundColor": {"color": {"rgbColor": WORDS_BG_RGB}}},
                        "borderLeft": WORDS_BORDER,
                        "spaceAbove": {"magnitude": 4, "unit": "PT"},
                        "spaceBelow": {"magnitude": 10, "unit": "PT"},
                    },
                    "fields": "shading,borderLeft,spaceAbove,spaceBelow",
                }
            })
        elif b["kind"] == "img_ph":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "alignment": "CENTER",
                        "spaceAbove": {"magnitude": 6, "unit": "PT"},
                        "spaceBelow": {"magnitude": 2, "unit": "PT"},
                    },
                    "fields": "alignment,spaceAbove,spaceBelow",
                }
            })
        elif b["kind"] == "caption":
            reqs.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "paragraphStyle": {
                        "alignment": "CENTER",
                        "spaceAbove": {"magnitude": 0, "unit": "PT"},
                        "spaceBelow": {"magnitude": 14, "unit": "PT"},
                    },
                    "fields": "alignment,spaceAbove,spaceBelow",
                }
            })
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID},
                    "textStyle": {
                        "italic": True,
                        "fontSize": {"magnitude": 10, "unit": "PT"},
                        "foregroundColor": {"color": {"rgbColor": CAP_RGB}},
                    },
                    "fields": "italic,fontSize,foregroundColor",
                }
            })

    # Re-apply exact bold indigo & yellow highlights (#FFF59D) on every preserved run!
    for rrs, rre, r in run_meta:
        s, e = slice_start + rrs, slice_start + rre
        if r.get("bold"):
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}},
                    "fields": "bold,foregroundColor",
                }
            })
        if r.get("yellow"):
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                    "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}},
                    "fields": "backgroundColor",
                }
            })

    slug = topic_id.replace(".", "_")
    send_raw_batch(reqs, f"{slug}_text")

    # 3. Insert & style all tables in Steps 1..9 (Rule 50 & Rule 56)
    insert_and_style_tables_at_placeholders(tables, "__REORD_TBL_", slug)

    # 4. Live dump -> replace all 9 image placeholders from highest index down
    p_img = SCRATCH / f"reord_img_{slug}.json"
    dump_live(p_img)
    doc_img = load_doc_json(p_img)
    content_img = doc_img.get("body", doc_img).get("content", [])
    img_map = dict(images)
    img_jobs = []
    for el in content_img:
        if "paragraph" not in el:
            continue
        txt = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"].get("elements", [])).strip()
        if txt in img_map:
            img_jobs.append((el["startIndex"], el["endIndex"], txt, img_map[txt]))
    img_jobs.sort(key=lambda x: x[0], reverse=True)
    assert len(img_jobs) == len(images), f"{topic_id}: found {len(img_jobs)} img placeholders, expected {len(images)}"

    for idx_i, (s, e, ph, png_path) in enumerate(img_jobs, 1):
        run_gdocs(f"gdocs mutate delete {DOC_ID} {s} {e - 1} --confirm --tab {TAB_ID}")
        run_gdocs(f'gdocs mutate insert-image-from-file {DOC_ID} "{png_path}" --index {s} --tab {TAB_ID}')
        print(f"    [{topic_id} img {idx_i}/{len(img_jobs)}] {png_path.name} @ {s} OK", flush=True)
        time.sleep(2.5)
    print(f"  TOPIC {topic_id} REORDER COMPLETE!", flush=True)


def add_rule60_top_table():
    """Insert Rule 60 21-Step Table at index 1 of t.gxuw2zdfib3o (before Catalog)."""
    print("\n=== Adding Rule 60 21-Step Table at top of t.gxuw2zdfib3o ===", flush=True)
    hdr = "21-Step Study Note Standard (Rule 60)\n"
    intro = "Every note in this tab follows the 21 steps below in exact order. Change the 'Diagram?' column at any time to control whether a step gets a Diagram, Table, or No diagram (Rules 45 & 60).\n"
    ph = "__RULE60_TBL_0__\n"
    full = hdr + intro + ph
    reqs = [
        {"insertText": {"location": {"index": 1, "tabId": TAB_ID}, "text": full}},
        {
            "updateParagraphStyle": {
                "range": {"startIndex": 1, "endIndex": 1 + len(hdr), "tabId": TAB_ID},
                "paragraphStyle": {
                    "namedStyleType": "HEADING_2",
                    "shading": {"backgroundColor": {"color": {"rgbColor": H2_BG_RGB}}},
                    "borderLeft": H2_BORDER,
                    "spaceAbove": {"magnitude": 12, "unit": "PT"},
                    "spaceBelow": {"magnitude": 8, "unit": "PT"},
                },
                "fields": "namedStyleType,shading,borderLeft,spaceAbove,spaceBelow",
            }
        },
        {
            "updateTextStyle": {
                "range": {"startIndex": 1, "endIndex": len(hdr), "tabId": TAB_ID},
                "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": H2_TEXT_RGB}}},
                "fields": "bold,foregroundColor",
            }
        },
        {
            "updateParagraphStyle": {
                "range": {"startIndex": 1 + len(hdr), "endIndex": 1 + len(hdr) + len(intro), "tabId": TAB_ID},
                "paragraphStyle": {
                    "namedStyleType": "NORMAL_TEXT",
                    "spaceAbove": {"magnitude": 0, "unit": "PT"},
                    "spaceBelow": {"magnitude": 8, "unit": "PT"},
                },
                "fields": "namedStyleType,spaceAbove,spaceBelow",
            }
        },
    ]
    send_raw_batch(reqs, "rule60_hdr")
    rows = [["#", "Step", "Diagram?", "Description"]] + [list(r) for r in RULE60_STEPS]
    insert_and_style_tables_at_placeholders([rows], "__RULE60_TBL_", "rule60_top", col_widths_override=[36.0, 150.0, 82.0, 430.0])
    print("RULE 60 21-STEP TABLE ADDED AT TOP OF TAB!", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topics", nargs="*", default=[], help="Topics to reorder (processed highest-index down)")
    ap.add_argument("--dump-file", default=None)
    ap.add_argument("--add-rule60-table", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    # Always sort topics in reverse order (2.10 down to 1.3) so higher indices never shift lower ones
    order_rank = {t: i for i, t in enumerate(["1.3", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10"])}
    topics = sorted(args.topics, key=lambda t: order_rank[t], reverse=True)

    cur_dump = Path(args.dump_file) if args.dump_file else (SCRATCH / "reord_live_start.json")
    if not args.dump_file and topics:
        dump_live(cur_dump)

    for idx_t, t in enumerate(topics):
        if idx_t > 0 and not args.dry_run:
            # Because we go strictly highest-index down, earlier topics' indices are untouched,
            # so cur_dump remains 100% valid for lower topics!
            pass
        reorder_one_topic(t, cur_dump, dry_run=args.dry_run)

    if args.add_rule60_table and not args.dry_run:
        add_rule60_top_table()


if __name__ == "__main__":
    main()
