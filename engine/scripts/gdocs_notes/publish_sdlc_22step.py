"""Rewrite all 7 SDLC tabs (0.1 - 0.7) in full 22-Step Zero-to-Scale + Zero-to-Advanced format.

Applies exact Section 3.1 + Rules 44, 58, 64, 83, 86, 87, 88, 92 formatting via Google Docs API.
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
IMG_DIR = SCRATCH / "sdlc_diagrams"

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


def set_landscape(tab_id: str):
    ops = [{
        "op": "raw",
        "raw_request": {
            "updateDocumentStyle": {
                "documentStyle": {
                    "pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}},
                    "marginTop": {"magnitude": 72, "unit": "PT"},
                    "marginBottom": {"magnitude": 72, "unit": "PT"},
                    "marginLeft": {"magnitude": 72, "unit": "PT"},
                    "marginRight": {"magnitude": 72, "unit": "PT"},
                },
                "fields": "pageSize,marginTop,marginBottom,marginLeft,marginRight",
                "tabId": tab_id,
            }
        },
    }]
    p = SCRATCH / f"sdlc22_land_{tab_id}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{p}" --tab {tab_id}')


def publish_tab(spec: dict):
    tab_id = spec["tab_id"]
    slug = spec["slug"]
    h1_title = spec["h1"]
    print(f"\n=== Rewriting {h1_title} ({tab_id}) [22-Step] ===", flush=True)

    # Check if already rewritten to 22-step (has "22. References" + inline image + 11pt on body)
    d0 = dump_live(tab_id, SCRATCH / f"{slug}22_live0.json")
    body0 = d0.get("body", d0).get("content", [])
    has_22 = any("paragraph" in el and para_text(el).strip() == "22. References" for el in body0)
    has_img = any("paragraph" in el and any("inlineObjectElement" in e for e in el["paragraph"].get("elements", [])) for el in body0)
    if has_22 and has_img:
        print(f"[{slug}] Already 22-step complete; skipping.", flush=True)
        return

    set_landscape(tab_id)

    # Clear old content cleanly
    end_idx0 = body0[-1]["endIndex"] - 1
    if end_idx0 > 1:
        run_gdocs(f"mutate delete {DOC_ID} 1 {end_idx0} --confirm --tab {tab_id}")
        time.sleep(1.5)

    # Pass 1: Insert all 22 steps
    batch_ops = to_batch_ops(spec["ops"])
    p1 = SCRATCH / f"{slug}22_pass1.json"
    p1.write_text(json.dumps(batch_ops, indent=2), encoding="utf-8")
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p1}" --tab {tab_id}'), flush=True)
    time.sleep(2.0)

    # Pass 2a: Replace [[TBL_01]] with inline raw insertTable
    d1 = dump_live(tab_id, SCRATCH / f"{slug}22_live1.json")
    body1 = d1.get("body", d1).get("content", [])
    tbl_marker = next(el for el in body1 if "paragraph" in el and para_text(el).strip() == "[[TBL_01]]")
    ts, te = tbl_marker["startIndex"], tbl_marker["endIndex"]
    run_gdocs(f"mutate delete {DOC_ID} {ts} {te - 1} --confirm --tab {tab_id}")
    rows_data = spec["table"]
    pt = SCRATCH / f"{slug}22_tbl_ins.json"
    pt.write_text(json.dumps([{"op": "raw", "raw_request": {"insertTable": {"rows": len(rows_data), "columns": len(rows_data[0]), "location": {"index": ts, "tabId": tab_id}}}}], indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{pt}" --tab {tab_id}')
    time.sleep(1.5)

    # Pass 2b: Populate table cells highest -> lowest
    d2 = dump_live(tab_id, SCRATCH / f"{slug}22_live2.json")
    body2 = d2.get("body", d2).get("content", [])
    tbl_el = [el for el in body2 if "table" in el][0]
    cell_inserts = []
    for r_idx, row in enumerate(tbl_el["table"]["tableRows"]):
        for c_idx, cell in enumerate(row["tableCells"]):
            cell_inserts.append((cell["content"][0]["startIndex"], rows_data[r_idx][c_idx]))
    cell_inserts.sort(key=lambda x: x[0], reverse=True)
    pi = SCRATCH / f"{slug}22_cells.json"
    pi.write_text(json.dumps([{"op": "raw", "raw_request": {"insertText": {"location": {"index": idx, "tabId": tab_id}, "text": txt}}} for idx, txt in cell_inserts], indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{pi}" --tab {tab_id}')
    time.sleep(1.5)

    # Pass 2c: Apply ALL explicit styles (11pt Arial body, H1/H2/H3, code boxes, callouts, blue brackets, yellow, 648pt table + borders)
    d3 = dump_live(tab_id, SCRATCH / f"{slug}22_live3.json")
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
        elif txt.startswith("Diagram 1:"):
            style_ops.append({"op": "style", "start": s, "end": s + u16len(txt), "italic": True, "font_size": 10, "text_color": CAPTION_HEX})
        elif txt != "[[IMG_01]]":
            # Explicit 11pt Arial on ALL NORMAL_TEXT body paragraphs (Rule 87)
            style_ops.append({"op": "style", "start": s, "end": s + u16len(txt), "font_family": "Arial", "font_size": 11, "text_color": "#1E293B"})

            if txt.startswith("Key idea:"):
                style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=CALLOUT_BG_RGB, border_left=CALLOUT_BORDER, space_above=4, space_below=10))
            elif txt.startswith("Words you need:"):
                style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=WORDS_BG_RGB, border_left=WORDS_BORDER, space_above=4, space_below=10))
            elif txt.startswith("How to read Diagram"):
                style_ops.append(make_raw_para_style(tab_id, s, e, shading_rgb=DIAG_READ_BG_RGB, border_left=DIAG_READ_BORDER, space_above=4, space_below=10))

            # Rule 83: Blue (#1D4ED8) parentheticals
            for m in re.finditer(r"\([^()]{2,}\)", txt):
                style_ops.append({"op": "style", "start": s + u16len(txt[:m.start()]), "end": s + u16len(txt[:m.end()]), "text_color": BLUE_BRK_HEX})

            # Rule 58: Yellow highlights (never in callouts/readers)
            if not txt.startswith(("Key idea:", "Words you need:", "How to read Diagram")):
                for phrase in spec["yellow"]:
                    idx = txt.find(phrase)
                    if idx != -1:
                        style_ops.append({"op": "style", "start": s + u16len(txt[:idx]), "end": s + u16len(txt[:idx + len(phrase)]), "bg_color": YELLOW_HEX})

            # Rule 64: Bold Indigo lead-ins
            for lbl in LEAD_INS:
                if txt.startswith(lbl):
                    style_ops.append({"op": "style", "start": s, "end": s + u16len(lbl), "bold": True, "text_color": INDIGO_HEX})

            m_dr = re.match(r"^How to read Diagram \d+:", txt)
            if m_dr:
                style_ops.append({"op": "style", "start": s, "end": s + u16len(m_dr.group(0)), "bold": True, "text_color": INDIGO_HEX})

    # Table styling (648pt widths, MIDDLE alignment, light-gray borders, 4pt padding)
    tbl3 = [el for el in body3 if "table" in el][0]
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
        style_ops.append({"op": "style-table", "table": 1, "row": r_idx, "row_span": 1, "col": 0, "col_span": ncols, "bg_color": bg_hex})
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

    ps = SCRATCH / f"{slug}22_styles.json"
    ps.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(f"[{slug}] Applying {len(style_ops)} style ops...", flush=True)
    run_gdocs(f'mutate batch {DOC_ID} -f "{ps}" --tab {tab_id}')
    time.sleep(2.0)

    # Pass 3: Embed Alex Xu diagram
    d4 = dump_live(tab_id, SCRATCH / f"{slug}22_live4.json")
    body4 = d4.get("body", d4).get("content", [])
    img_el = next(el for el in body4 if "paragraph" in el and para_text(el).strip() == "[[IMG_01]]")
    is_, ie = img_el["startIndex"], img_el["endIndex"]
    run_gdocs(f"mutate delete {DOC_ID} {is_} {ie - 1} --confirm --tab {tab_id}")
    png_path = IMG_DIR / spec["img_file"]
    run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png_path}" --index {is_} --tab {tab_id}')
    print(f"[{slug}] DONE 22-Step rewrite + diagram {spec['img_file']}", flush=True)
    time.sleep(6.0)


def main():
    for spec in ALL_SDLC_TABS:
        publish_tab(spec)
    print("\nALL 7 SDLC TABS REWRITTEN IN FULL 22-STEP FORMAT!", flush=True)


if __name__ == "__main__":
    main()
