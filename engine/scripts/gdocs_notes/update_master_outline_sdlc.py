"""Add SDLC (1.1.1 - 1.1.7) to System Design — Master Outline & Document Directory (t.avot8g27g9t9)."""

import json
import subprocess
import time
from pathlib import Path

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

FUNDAMENTALS_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
SDLC_BASE = "https://docs.google.com/document/d/1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8/edit"
SDLC_DOC_URL = f"{SDLC_BASE}?tab=t.0"

SDLC_ROWS = [
    ("1.1.1", "1. Fundamentals", "SDLC", "0.1 SDLC Overview & Core Phases", f"{SDLC_BASE}?tab=t.0", "Written"),
    ("1.1.2", "1. Fundamentals", "SDLC", "0.2 SDLC Models & Methodologies (Waterfall, Agile, Scrum, Kanban, DevOps)", f"{SDLC_BASE}?tab=t.sh5bxr6wdkns", "Written"),
    ("1.1.3", "1. Fundamentals", "SDLC", "0.3 Requirements Engineering, RFCs & Architecture Design Docs (ADRs)", f"{SDLC_BASE}?tab=t.9ituyzama48", "Written"),
    ("1.1.4", "1. Fundamentals", "SDLC", "0.4 Version Control, Branching (Trunk-Based vs. GitFlow) & Code Review", f"{SDLC_BASE}?tab=t.ut5z67o80umo", "Written"),
    ("1.1.5", "1. Fundamentals", "SDLC", "0.5 Build, CI/CD & Release Management (Blue-Green, Canary, Rollbacks)", f"{SDLC_BASE}?tab=t.56kjz7h56nzd", "Written"),
    ("1.1.6", "1. Fundamentals", "SDLC", "0.6 Environments, 12-Factor Config, On-Call & Blameless Postmortems", f"{SDLC_BASE}?tab=t.8lcoe6prtxsp", "Written"),
    ("1.1.7", "1. Fundamentals", "SDLC", "0.7 SDLC Security (DevSecOps), Threat Modeling & Governance", f"{SDLC_BASE}?tab=t.k1ijchsth2c4", "Written"),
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
    d0 = dump_live(SCRATCH / "mo_sdlc_live0.json")
    body0 = d0.get("body", d0).get("content", [])
    tbl0 = [el for el in body0 if "table" in el][0]
    t_start = tbl0["startIndex"]
    rows0 = tbl0["table"]["tableRows"]

    sdlc_indices = [
        ri for ri, row in enumerate(rows0)
        if para_text(row["tableCells"][0]["content"][0]).strip() == "1.1"
        or para_text(row["tableCells"][0]["content"][0]).strip().startswith("1.1.")
    ]
    assert len(sdlc_indices) >= 1, "Could not find 1.1 SDLC row in Master Outline!"
    first_ri = sdlc_indices[0]
    needed_extra = len(SDLC_ROWS) - len(sdlc_indices)

    if needed_extra > 0:
        last_ri = sdlc_indices[-1]
        ins_row_ops = [
            {
                "op": "raw",
                "raw_request": {
                    "insertTableRow": {
                        "tableCellLocation": {
                            "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
                            "rowIndex": last_ri,
                            "columnIndex": 0,
                        },
                        "insertBelow": True,
                    }
                },
            }
            for _ in range(needed_extra)
        ]
        p_ins = SCRATCH / "mo_sdlc_insert_rows.json"
        p_ins.write_text(json.dumps(ins_row_ops, indent=2), encoding="utf-8")
        print(f"[MasterOutline] Inserting {needed_extra} rows below row {last_ri}...", flush=True)
        print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_ins}" --tab {TAB_ID}'), flush=True)
        time.sleep(1.5)

    d1 = dump_live(SCRATCH / "mo_sdlc_live1.json")
    body1 = d1.get("body", d1).get("content", [])
    tbl1 = [el for el in body1 if "table" in el][0]
    rows1 = tbl1["table"]["tableRows"]

    edits = []
    for offset, row_vals in enumerate(SDLC_ROWS):
        ri = first_ri + offset
        row = rows1[ri]
        col_texts = [row_vals[0], row_vals[1], row_vals[2], row_vals[3], row_vals[5]]
        for ci, new_txt in enumerate(col_texts):
            cp = row["tableCells"][ci]["content"][0]
            edits.append((cp["startIndex"], cp["endIndex"], new_txt))

    edits.sort(key=lambda x: x[0], reverse=True)
    text_ops = []
    for cs, ce, new_txt in edits:
        if ce - 1 > cs:
            text_ops.append({
                "op": "raw",
                "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce - 1, "tabId": TAB_ID}}},
            })
        text_ops.append({
            "op": "raw",
            "raw_request": {"insertText": {"location": {"index": cs, "tabId": TAB_ID}, "text": new_txt}},
        })

    p_txt = SCRATCH / "mo_sdlc_text_ops.json"
    p_txt.write_text(json.dumps(text_ops, indent=2), encoding="utf-8")
    print(f"[MasterOutline] Populating {len(SDLC_ROWS)} SDLC rows ({first_ri}..{first_ri + len(SDLC_ROWS) - 1})...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_txt}" --tab {TAB_ID}'), flush=True)
    time.sleep(1.5)

    d2 = dump_live(SCRATCH / "mo_sdlc_live2.json")
    body2 = d2.get("body", d2).get("content", [])
    tbl2 = [el for el in body2 if "table" in el][0]
    rows2 = tbl2["table"]["tableRows"]

    style_ops = []
    for offset, row_vals in enumerate(SDLC_ROWS):
        ri = first_ri + offset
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
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "url": SDLC_DOC_URL})
            elif ci == 3:
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "url": sub_url})
            elif ci == 4:
                style_ops.append({"op": "style", "start": cs, "end": ce, "bold": True, "font_size": 10, "text_color": "#0F756E"})

    p_st = SCRATCH / "mo_sdlc_style_ops.json"
    p_st.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(f"[MasterOutline] Applying {len(style_ops)} cell & link styles...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_st}" --tab {TAB_ID}'), flush=True)
    print("[MasterOutline] SDLC rows updated!", flush=True)


if __name__ == "__main__":
    main()
