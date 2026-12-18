"""Update API rows (1.5.1 - 1.5.6) in System Design — Master Outline & Document Directory (t.avot8g27g9t9)."""

import json
import subprocess
import time
from pathlib import Path

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

FUNDAMENTALS_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
API_DOC_BASE = "https://docs.google.com/document/d/1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0/edit"
API_T0_URL = f"{API_DOC_BASE}?tab=t.0"

API_ROWS = [
    ("1.5.1", "1. Fundamentals", "API Overview & Communication Patterns", "API Overview & Communication Patterns (Core Mental Model, Patterns & Transport)", f"{API_T0_URL}#heading=h.ajjz59qo3ui3", "Written"),
    ("1.5.2", "1. Fundamentals", "API Overview & Communication Patterns", "API Paradigms & Protocol Selection", None, "Planned"),
    ("1.5.3", "1. Fundamentals", "API Overview & Communication Patterns", "Rest API", f"{API_DOC_BASE}?tab=t.zga07mjwv1v3", "Migrated"),
    ("1.5.4", "1. Fundamentals", "API Overview & Communication Patterns", "How to design api", f"{API_DOC_BASE}?tab=t.qx3ctt9a4h26", "Migrated"),
    ("1.5.5", "1. Fundamentals", "API Overview & Communication Patterns", "Edge Infrastructure, Gateway & Resiliency", None, "Planned"),
    ("1.5.6", "1. Fundamentals", "API Overview & Communication Patterns", "Security, Governance & Observability", f"{API_DOC_BASE}?tab=t.un62xqdakewt", "Migrated"),
]


def run_gdocs(args_str: str) -> str:
    res = subprocess.run(f"gdocs {args_str}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"gdocs failed: {res.stderr or res.stdout}")
    return res.stdout.strip()


def dump_live(path: Path):
    raw = run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID} --json")
    path.write_text(raw, encoding="utf-8")
    return json.loads(raw)


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def main():
    d0 = dump_live(SCRATCH / "mo_live0.json")
    body0 = d0.get("body", d0).get("content", [])
    tbl0 = [el for el in body0 if "table" in el][0]
    t_start = tbl0["startIndex"]

    # Check how many 1.5.x rows currently exist
    rows0 = tbl0["table"]["tableRows"]
    api_row_indices = [
        ri for ri, row in enumerate(rows0)
        if para_text(row["tableCells"][0]["content"][0]).strip().startswith("1.5.")
    ]
    assert len(api_row_indices) >= 1, "No 1.5.x rows found!"
    first_api_ri = api_row_indices[0]
    needed_extra = len(API_ROWS) - len(api_row_indices)

    if needed_extra > 0:
        last_api_ri = api_row_indices[-1]
        ins_row_ops = [
            {
                "op": "raw",
                "raw_request": {
                    "insertTableRow": {
                        "tableCellLocation": {
                            "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
                            "rowIndex": last_api_ri,
                            "columnIndex": 0,
                        },
                        "insertBelow": True,
                    }
                },
            }
            for _ in range(needed_extra)
        ]
        p_ins = SCRATCH / "mo_insert_rows.json"
        p_ins.write_text(json.dumps(ins_row_ops, indent=2), encoding="utf-8")
        print(f"[MasterOutline] Inserting {needed_extra} rows below row {last_api_ri}...", flush=True)
        print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_ins}" --tab {TAB_ID}'), flush=True)
        time.sleep(1.5)

    # Re-dump live doc, clear existing text in target 6 rows (highest -> lowest) and insert new text
    d1 = dump_live(SCRATCH / "mo_live1.json")
    body1 = d1.get("body", d1).get("content", [])
    tbl1 = [el for el in body1 if "table" in el][0]
    rows1 = tbl1["table"]["tableRows"]

    edits = []
    for offset, row_vals in enumerate(API_ROWS):
        ri = first_api_ri + offset
        row = rows1[ri]
        col_texts = [row_vals[0], row_vals[1], row_vals[2], row_vals[3], row_vals[5]]
        for ci, new_txt in enumerate(col_texts):
            cp = row["tableCells"][ci]["content"][0]
            cs, ce = cp["startIndex"], cp["endIndex"]
            edits.append((cs, ce, new_txt))

    edits.sort(key=lambda x: x[0], reverse=True)
    text_ops = []
    for cs, ce, new_txt in edits:
        if ce - 1 > cs:
            text_ops.append({
                "op": "raw",
                "raw_request": {
                    "deleteContentRange": {
                        "range": {"startIndex": cs, "endIndex": ce - 1, "tabId": TAB_ID}
                    }
                },
            })
        text_ops.append({
            "op": "raw",
            "raw_request": {
                "insertText": {
                    "location": {"index": cs, "tabId": TAB_ID},
                    "text": new_txt,
                }
            },
        })

    p_txt = SCRATCH / "mo_text_ops.json"
    p_txt.write_text(json.dumps(text_ops, indent=2), encoding="utf-8")
    print(f"[MasterOutline] Updating 30 cells in rows {first_api_ri}..{first_api_ri + len(API_ROWS) - 1}...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_txt}" --tab {TAB_ID}'), flush=True)
    time.sleep(1.5)

    # Re-dump to apply formatting, links, alternating row colors, and status color
    d2 = dump_live(SCRATCH / "mo_live2.json")
    body2 = d2.get("body", d2).get("content", [])
    tbl2 = [el for el in body2 if "table" in el][0]
    rows2 = tbl2["table"]["tableRows"]

    style_ops = []
    for offset, row_vals in enumerate(API_ROWS):
        ri = first_api_ri + offset
        row = rows2[ri]
        bg_hex = "#F2F5FA" if ri % 2 == 0 else "#FFFFFF"
        style_ops.append({
            "op": "style-table",
            "table": 1,
            "row": ri,
            "row_span": 1,
            "col": 0,
            "col_span": 5,
            "bg_color": bg_hex,
        })
        sub_url = row_vals[4]
        status_txt = row_vals[5]
        for ci in range(5):
            cp = row["tableCells"][ci]["content"][0]
            cs = cp["startIndex"]
            ctxt = para_text(cp)
            ce = cs + u16len(ctxt)
            if ci == 0:
                style_ops.append({"op": "style", "start": cs, "end": ce, "bold": True, "font_size": 10, "text_color": "#302E82"})
            elif ci == 1:
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "url": FUNDAMENTALS_URL})
            elif ci == 2:
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "url": API_T0_URL})
            elif ci == 3:
                if sub_url:
                    style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "url": sub_url})
                else:
                    style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "text_color": "#1E293B"})
            elif ci == 4:
                if status_txt == "Written":
                    style_ops.append({"op": "style", "start": cs, "end": ce, "bold": True, "font_size": 10, "text_color": "#0F756E"})
                elif status_txt == "Planned":
                    style_ops.append({"op": "style", "start": cs, "end": ce, "bold": True, "font_size": 10, "text_color": "#B5540A"})
                else:
                    style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "text_color": "#475469"})

    p_st = SCRATCH / "mo_style_ops.json"
    p_st.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(f"[MasterOutline] Applying {len(style_ops)} cell & link styles...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_st}" --tab {TAB_ID}'), flush=True)
    print("[MasterOutline] DONE!", flush=True)


if __name__ == "__main__":
    main()
