"""Rewrite all 7 SDLC tabs (0.1 - 0.7) in full 22-Step format with 11 Alex Xu diagrams & 5 tables each.

Enforces preflight_check + postpublish_verify (note_quality_gate.py) and auto-sizes all images
to the 500pt Landscape standard (480-520pt wide x <=285pt high, centered).
"""

import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sdlc_22step_data import ALL_SDLC_TABS
from note_quality_gate import preflight_check, postpublish_verify

DOC_ID = "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
IMG_DIR = SCRATCH / "sdlc_full_diagrams"

# Colors
NAVY_RGB = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
H2_BG_RGB = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
H2_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}}},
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
DIAG_READ_BG_RGB = {"red": 0.8784314, "green": 0.9490196, "blue": 0.99607843}
DIAG_READ_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.00784314, "green": 0.5176471, "blue": 0.78039217}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 3.5, "unit": "PT"},
}
CODE_BG_RGB = {"red": 0.9490196, "green": 0.9607843, "blue": 0.96862745}
CODE_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.05882353, "green": 0.45882353, "blue": 0.43137255}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 3, "unit": "PT"},
}
CELL_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.79607844, "green": 0.8352941, "blue": 0.88235295}}},
    "width": {"magnitude": 0.5, "unit": "PT"},
    "dashStyle": "SOLID",
}

YELLOW_HEX = "#FFF59D"
BLUE_BRK_HEX = "#1D4ED8"
INDIGO_HEX = "#302E82"
CAPTION_HEX = "#596678"
HDR_HEX = "#475469"

LEAD_INS = [
    "In real life:", "Step 1:", "Step 2:", "Step 3:", "Step 4:", "Step 5:", "Step 6:", "Step 7:",
    "First,", "Second,", "Third,", "Fourth,", "Fifth,", "Next,", "Finally,",
    "Why this matters so much:", "Key idea:", "In other words,", "Using it:",
    "Words you need:", "Why it was created:", "What came before:", "Timeline:",
    "Without ", "With ", "Stage-Link Tag:", "What it is NOT:",
]


def run_gdocs(args_str: str, retries: int = 5) -> str:
    for attempt in range(retries):
        res = subprocess.run(f"gdocs {args_str}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("rateLimitExceeded" in err or "Quota exceeded" in err or "429" in err) and attempt < retries - 1:
            wait_s = 25 * (attempt + 1)
            print(f"[rate-limit] Waiting {wait_s}s before retry ({attempt + 1}/{retries})...", flush=True)
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"gdocs failed: {err}")
    raise RuntimeError("gdocs failed after retries")


def dump_live(tab_id: str, path: Path):
    raw = run_gdocs(f"readonly dump-body {DOC_ID} --tab {tab_id} --json")
    path.write_text(raw, encoding="utf-8")
    return json.loads(raw)


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def make_raw_para_style(tab_id: str, start: int, end: int, shading_rgb=None, border_left=None, space_above=None, space_below=None):
    ps = {}
    fields = []
    if shading_rgb:
        ps["shading"] = {"backgroundColor": {"color": {"rgbColor": shading_rgb}}}
        fields.append("shading")
    if border_left:
        ps["borderLeft"] = border_left
        fields.append("borderLeft")
    if space_above is not None:
        ps["spaceAbove"] = {"magnitude": space_above, "unit": "PT"}
        fields.append("spaceAbove")
    if space_below is not None:
        ps["spaceBelow"] = {"magnitude": space_below, "unit": "PT"}
        fields.append("spaceBelow")
    return {
        "op": "raw",
        "raw_request": {
            "updateParagraphStyle": {
                "range": {"startIndex": start, "endIndex": end, "tabId": tab_id},
                "paragraphStyle": ps,
                "fields": ",".join(fields),
            }
        },
    }


def to_batch_ops(ops_spec: list[dict]) -> list[dict]:
    out = []
    for item in ops_spec:
        k = item["kind"]
        if k == "h1":
            out.append({"op": "heading", "text": item["text"], "level": "1", "font_size": 22, "bold": True, "text_color": "#FFFFFF", "space_above": 30, "space_below": 14})
        elif k == "h2":
            out.append({"op": "heading", "text": item["text"], "level": "2", "font_size": 14, "bold": True, "text_color": "#1F3B8A", "space_above": 22, "space_below": 10})
        elif k == "h3":
            out.append({"op": "heading", "text": item["text"], "level": "3", "font_size": 12, "bold": True, "text_color": INDIGO_HEX, "space_above": 12, "space_below": 4})
        elif k in ("p", "key_idea", "words", "diag_read", "tbl"):
            txt = item.get("text", item.get("tag", ""))
            out.append({"op": "append", "text": txt, "font_size": 11, "text_color": "#1E293B", "space_above": 0, "space_below": 8})
        elif k == "code":
            out.append({"op": "append", "text": "\v".join(item["lines"]), "font_family": "Consolas", "font_size": 9, "text_color": "#1F2937", "space_above": 4, "space_below": 10})
        elif k == "img":
            out.append({"op": "append", "text": item["tag"], "font_size": 11, "alignment": "CENTER", "space_above": 6, "space_below": 2})
        elif k == "cap":
            out.append({"op": "append", "text": item["text"], "font_size": 10, "italic": True, "text_color": CAPTION_HEX, "alignment": "CENTER", "space_above": 0, "space_below": 14})
    return out


def resize_tab_images_to_500pt(tab_id: str):
    """Resize every image on tab_id to 500pt Landscape standard (480-520pt wide, <=285pt tall, centered)."""
    imgs = json.loads(run_gdocs(f"readonly list-images {DOC_ID} --json"))
    tab_imgs = [im for im in imgs if im.get("tab_id") == tab_id]
    body_json = dump_live(tab_id, SCRATCH / f"resize_{tab_id}.json")
    body = body_json.get("body", body_json).get("content", [])

    tasks = []
    for im in tab_imgs:
        w, h = float(im.get("width_pt", 0)), float(im.get("height_pt", 0))
        if 480.0 <= w <= 520.0 and h <= 285.0:
            continue
        obj_id = im["object_id"]
        uri = im["uri"]
        scale = min(500.0 / w, 280.0 / h)
        new_w, new_h = round(w * scale, 1), round(h * scale, 1)
        for el in body:
            if "paragraph" in el:
                for run in el["paragraph"].get("elements", []):
                    ioe = run.get("inlineObjectElement")
                    if ioe and ioe.get("inlineObjectId") == obj_id:
                        tasks.append((run["startIndex"], uri, new_w, new_h))
                        break

    if not tasks:
        return
    tasks.sort(key=lambda x: x[0], reverse=True)
    ops = []
    for idx, uri, new_w, new_h in tasks:
        ops.extend([
            {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": idx, "endIndex": idx + 1, "tabId": tab_id}}}},
            {"op": "raw", "raw_request": {"insertInlineImage": {"uri": uri, "location": {"index": idx, "tabId": tab_id}, "objectSize": {"width": {"magnitude": new_w, "unit": "PT"}, "height": {"magnitude": new_h, "unit": "PT"}}}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": idx, "endIndex": idx + 2, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 2, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
        ])
    p_res = SCRATCH / f"resize_ops_{tab_id}.json"
    p_res.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{p_res}" --tab {tab_id}')
    print(f"[{tab_id}] Resized {len(tasks)} image(s) to 500pt Landscape standard", flush=True)


def publish_tab(spec: dict):
    tab_id = spec["tab_id"]
    slug = spec["slug"]
    h1_title = spec["h1"]

    # 0. Pre-flight Quality Gate (Rule 94)
    preflight_check(spec["ops"])

    # Skip if already passes live check (11 imgs + 5 tbls)
    if postpublish_verify(DOC_ID, tab_id, check_pdf_landscape=False, expected_22_steps=True):
        print(f"[{slug}] Already passes full 11-img / 5-tbl gate; skipping.", flush=True)
        return

    print(f"\n=== Publishing {h1_title} ({tab_id}) [22-Step + 11 Diagrams + 5 Tables] ===", flush=True)

    d0 = dump_live(tab_id, SCRATCH / f"{slug}_full_live0.json")
    body0 = d0.get("body", d0).get("content", [])
    end_idx0 = body0[-1]["endIndex"] - 1
    if end_idx0 > 1:
        run_gdocs(f"mutate delete {DOC_ID} 1 {end_idx0} --confirm --tab {tab_id}")
        time.sleep(1.5)

    # Pass 1: Insert all 22 steps + markers
    batch_ops = to_batch_ops(spec["ops"])
    p1 = SCRATCH / f"{slug}_full_pass1.json"
    p1.write_text(json.dumps(batch_ops, indent=2), encoding="utf-8")
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p1}" --tab {tab_id}'), flush=True)
    time.sleep(2.0)

    # Pass 2a: Replace [[TBL_01]]..[[TBL_05]] highest -> lowest via raw insertTable
    d1 = dump_live(tab_id, SCRATCH / f"{slug}_full_live1.json")
    body1 = d1.get("body", d1).get("content", [])
    tables_map = spec["tables_map"]
    tbl_tasks = []
    for el in body1:
        if "paragraph" in el:
            t = para_text(el).strip()
            if t in tables_map:
                tbl_tasks.append((el["startIndex"], el["endIndex"], t))
    assert len(tbl_tasks) == len(tables_map), f"Expected {len(tables_map)} table markers, found {len(tbl_tasks)}"
    tbl_tasks.sort(key=lambda x: x[0], reverse=True)

    for ts, te, tag in tbl_tasks:
        rows_data = tables_map[tag]
        run_gdocs(f"mutate delete {DOC_ID} {ts} {te - 1} --confirm --tab {tab_id}")
        pt = SCRATCH / f"{slug}_{tag.strip('[]')}_ins.json"
        pt.write_text(json.dumps([{"op": "raw", "raw_request": {"insertTable": {"rows": len(rows_data), "columns": len(rows_data[0]), "location": {"index": ts, "tabId": tab_id}}}}], indent=2), encoding="utf-8")
        run_gdocs(f'mutate batch {DOC_ID} -f "{pt}" --tab {tab_id}')
        time.sleep(1.0)

    # Pass 2b: Populate all 5 tables highest -> lowest
    d2 = dump_live(tab_id, SCRATCH / f"{slug}_full_live2.json")
    body2 = d2.get("body", d2).get("content", [])
    live_tables = [el for el in body2 if "table" in el]
    ordered_tags = sorted(tables_map.keys())
    assert len(live_tables) == len(ordered_tags), f"Expected {len(ordered_tags)} tables, got {len(live_tables)}"

    cell_inserts = []
    for tbl_el, tag in zip(live_tables, ordered_tags):
        rows_data = tables_map[tag]
        for r_idx, row in enumerate(tbl_el["table"]["tableRows"]):
            for c_idx, cell in enumerate(row["tableCells"]):
                cell_inserts.append((cell["content"][0]["startIndex"], rows_data[r_idx][c_idx]))
    cell_inserts.sort(key=lambda x: x[0], reverse=True)
    pi = SCRATCH / f"{slug}_full_cells.json"
    pi.write_text(json.dumps([{"op": "raw", "raw_request": {"insertText": {"location": {"index": idx, "tabId": tab_id}, "text": txt}}} for idx, txt in cell_inserts], indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{pi}" --tab {tab_id}')
    time.sleep(1.5)

    # Pass 2c: Style all paragraphs, callouts, code boxes, blue brackets, yellow highlights, and 5 tables (648pt)
    d3 = dump_live(tab_id, SCRATCH / f"{slug}_full_live3.json")
    body3 = d3.get("body", d3).get("content", [])
    style_ops = []
    code_set = {"\n".join(it["lines"]) for it in spec["ops"] if it["kind"] == "code"}

    for el in body3:
        if "paragraph" not in el:
            continue
        s, e = el["startIndex"], el["endIndex"]
        st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        txt = para_text(el)
        if not txt:
            continue

        if st == "HEADING_1":
            style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=NAVY_RGB, space_above=30, space_below=14))
            style_ops.append({"op": "style", "start": s, "end": s + u16len(txt), "bold": True, "font_size": 22, "text_color": "#FFFFFF"})
        elif st == "HEADING_2":
            style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=H2_BG_RGB, border_left=H2_BORDER, space_above=22, space_below=10))
            style_ops.append({"op": "style", "start": s, "end": s + u16len(txt), "bold": True, "font_size": 14, "text_color": "#1F3B8A"})
        elif st == "HEADING_3":
            style_ops.append({"op": "style", "start": s, "end": s + u16len(txt), "bold": True, "font_size": 12, "text_color": INDIGO_HEX})
        elif txt.replace("\x0b", "\n") in code_set:
            style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=CODE_BG_RGB, border_left=CODE_BORDER, space_above=4, space_below=10))
            style_ops.append({"op": "style", "start": s, "end": s + u16len(txt), "font_family": "Consolas", "font_size": 9, "text_color": "#1F2937"})
        elif re.match(r"^Diagram \d+:", txt):
            style_ops.append({"op": "style", "start": s, "end": s + u16len(txt), "italic": True, "font_size": 10, "text_color": CAPTION_HEX})
        elif not re.fullmatch(r"\[\[IMG_\d+\]\]", txt):
            style_ops.append({"op": "style", "start": s, "end": s + u16len(txt), "font_family": "Arial", "font_size": 11, "text_color": "#1E293B"})
            if txt.startswith("Key idea:"):
                style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=CALLOUT_BG_RGB, border_left=CALLOUT_BORDER, space_above=4, space_below=10))
            elif txt.startswith("Words you need:"):
                style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=WORDS_BG_RGB, border_left=WORDS_BORDER, space_above=4, space_below=10))
            elif txt.startswith("How to read Diagram"):
                style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=DIAG_READ_BG_RGB, border_left=DIAG_READ_BORDER, space_above=4, space_below=10))

            for m in re.finditer(r"\([^()]{2,}\)", txt):
                style_ops.append({"op": "style", "start": s + u16len(txt[:m.start()]), "end": s + u16len(txt[:m.end()]), "text_color": BLUE_BRK_HEX})

            if not txt.startswith(("Key idea:", "Words you need:", "How to read Diagram")):
                for phrase in spec["yellow"]:
                    idx = txt.find(phrase)
                    if idx != -1:
                        style_ops.append({"op": "style", "start": s + u16len(txt[:idx]), "end": s + u16len(txt[:idx + len(phrase)]), "bg_color": YELLOW_HEX})

            for lbl in LEAD_INS:
                if txt.startswith(lbl):
                    style_ops.append({"op": "style", "start": s, "end": s + u16len(lbl), "bold": True, "text_color": INDIGO_HEX})

            m_dr = re.match(r"^How to read Diagram \d+:", txt)
            if m_dr:
                style_ops.append({"op": "style", "start": s, "end": s + u16len(m_dr.group(0)), "bold": True, "text_color": INDIGO_HEX})

    for tbl_idx, tbl3 in enumerate([el for el in body3 if "table" in el], 1):
        t3_start = tbl3["startIndex"]
        ncols = len(tbl3["table"]["tableRows"][0]["tableCells"])
        col_w = round(648.0 / ncols, 1)
        for c_i in range(ncols):
            w_pt = col_w if c_i < ncols - 1 else round(648.0 - col_w * (ncols - 1), 1)
            style_ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTableColumnProperties": {
                        "tableStartLocation": {"index": t3_start, "tabId": tab_id},
                        "columnIndices": [c_i],
                        "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}},
                        "fields": "width,widthType",
                    }
                },
            })
        style_ops.append({
            "op": "raw",
            "raw_request": {
                "updateTableCellStyle": {
                    "tableStartLocation": {"index": t3_start, "tabId": tab_id},
                    "tableCellStyle": {
                        "contentAlignment": "MIDDLE",
                        "borderTop": CELL_BORDER,
                        "borderBottom": CELL_BORDER,
                        "borderLeft": CELL_BORDER,
                        "borderRight": CELL_BORDER,
                        "paddingTop": {"magnitude": 4, "unit": "PT"},
                        "paddingBottom": {"magnitude": 4, "unit": "PT"},
                        "paddingLeft": {"magnitude": 6, "unit": "PT"},
                        "paddingRight": {"magnitude": 6, "unit": "PT"},
                    },
                    "fields": "contentAlignment,borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight",
                }
            },
        })
        for r_idx, row in enumerate(tbl3["table"]["tableRows"]):
            bg_hex = HDR_HEX if r_idx == 0 else ("#F2F5FA" if r_idx % 2 == 0 else "#FFFFFF")
            style_ops.append({"op": "style-table", "table": tbl_idx, "row": r_idx, "row_span": 1, "col": 0, "col_span": ncols, "bg_color": bg_hex})
            for c_idx, cell in enumerate(row["tableCells"]):
                cp = cell["content"][0]
                cs = cp["startIndex"]
                ct = para_text(cp)
                if ct:
                    if r_idx == 0:
                        style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ct), "bold": True, "font_size": 10, "text_color": "#FFFFFF"})
                    elif c_idx == 0:
                        style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ct), "bold": True, "font_size": 10, "text_color": INDIGO_HEX})
                    else:
                        style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ct), "font_size": 10, "text_color": "#1E293B"})

    ps = SCRATCH / f"{slug}_full_styles.json"
    ps.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(f"[{slug}] Applying {len(style_ops)} style ops...", flush=True)
    run_gdocs(f'mutate batch {DOC_ID} -f "{ps}" --tab {tab_id}')
    time.sleep(2.0)

    # Pass 3: Embed all 11 Alex Xu diagrams highest -> lowest
    d4 = dump_live(tab_id, SCRATCH / f"{slug}_full_live4.json")
    body4 = d4.get("body", d4).get("content", [])
    imgs_map = spec["imgs_map"]
    img_tasks = []
    for el in body4:
        if "paragraph" in el:
            t = para_text(el).strip()
            if t in imgs_map:
                img_tasks.append((el["startIndex"], el["endIndex"], t))
    assert len(img_tasks) == len(imgs_map), f"Expected {len(imgs_map)} image markers, found {len(img_tasks)}"
    img_tasks.sort(key=lambda x: x[0], reverse=True)

    for idx, (is_, ie, tag) in enumerate(img_tasks, 1):
        run_gdocs(f"mutate delete {DOC_ID} {is_} {ie - 1} --confirm --tab {tab_id}")
        png_path = IMG_DIR / imgs_map[tag]
        run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png_path}" --index {is_} --tab {tab_id}')
        print(f"[{slug}] Embedded [{idx}/{len(img_tasks)}] {tag} -> {imgs_map[tag]}", flush=True)
        time.sleep(2.0)

    # Pass 4: Auto-resize all 11 images to 500pt Landscape standard
    resize_tab_images_to_500pt(tab_id)
    time.sleep(3.0)

    # Pass 5: Live post-publish verification (Rule 94)
    ok = postpublish_verify(DOC_ID, tab_id, check_pdf_landscape=True, expected_22_steps=True)
    assert ok, f"[{slug}] Post-publish gate failed!"


def main():
    for spec in ALL_SDLC_TABS:
        publish_tab(spec)
    print("\nALL 7 SDLC TABS UPDATED & GATE-VERIFIED (11 DIAGRAMS + 5 TABLES EACH)!", flush=True)


if __name__ == "__main__":
    main()
