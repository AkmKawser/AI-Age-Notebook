"""Add missing Udemy course topics (1.7.7 Backend Socket Execution Patterns, 1.8.1 SQL/ACID/COUNT(*) Perf) to Master Outline."""

import json
import subprocess
import time
from pathlib import Path

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

FUNDAMENTALS_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
OS_DOC_URL = "https://docs.google.com/document/d/1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0/edit?tab=t.0"
DB_DOC_URL = "https://docs.google.com/document/d/1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI/edit?tab=t.0"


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
    d0 = dump_live(SCRATCH / "mo_miss_live0.json")
    body0 = d0.get("body", d0).get("content", [])
    tbl0 = [el for el in body0 if "table" in el][0]
    t_start = tbl0["startIndex"]
    rows0 = tbl0["table"]["tableRows"]

    has_177 = any(para_text(r["tableCells"][0]["content"][0]).strip() == "1.7.7" for r in rows0)
    if not has_177:
        ri_176 = next(ri for ri, r in enumerate(rows0) if para_text(r["tableCells"][0]["content"][0]).strip() == "1.7.6")
        p_ins = SCRATCH / "mo_miss_ins177.json"
        p_ins.write_text(json.dumps([{
            "op": "raw",
            "raw_request": {
                "insertTableRow": {
                    "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": ri_176, "columnIndex": 0},
                    "insertBelow": True,
                }
            },
        }], indent=2), encoding="utf-8")
        run_gdocs(f'mutate batch {DOC_ID} -f "{p_ins}" --tab {TAB_ID}')
        time.sleep(1.5)

    d1 = dump_live(SCRATCH / "mo_miss_live1.json")
    body1 = d1.get("body", d1).get("content", [])
    tbl1 = [el for el in body1 if "table" in el][0]
    rows1 = tbl1["table"]["tableRows"]

    ri_177 = next(ri for ri, r in enumerate(rows1) if para_text(r["tableCells"][0]["content"][0]).strip() in ("1.7.7", ""))
    # Find exact row right after 1.7.6
    ri_176 = next(ri for ri, r in enumerate(rows1) if para_text(r["tableCells"][0]["content"][0]).strip() == "1.7.6")
    ri_177 = ri_176 + 1
    ri_18 = next(ri for ri, r in enumerate(rows1) if para_text(r["tableCells"][0]["content"][0]).strip() in ("1.8", "1.8.1"))

    targets = [
        (ri_177, ("1.7.7", "1. Fundamentals", "Operating Systems & Concurrency Basics", "0.7 Backend Socket Execution Patterns (Listener, Acceptor, Reader & Socket Sharding)", "Planned"), OS_DOC_URL),
        (ri_18, ("1.8.1", "1. Fundamentals", "Single-Node Database Fundamentals (SQL & ACID)", "0.1 SQL, ACID, Indexing & Query Performance (incl. SELECT COUNT(*) Impact)", "Planned"), DB_DOC_URL),
    ]

    edits = []
    for ri, vals, _ in targets:
        row = rows1[ri]
        for ci, txt in enumerate(vals):
            cp = row["tableCells"][ci]["content"][0]
            edits.append((cp["startIndex"], cp["endIndex"], txt))
    edits.sort(key=lambda x: x[0], reverse=True)

    text_ops = []
    for cs, ce, txt in edits:
        if ce - 1 > cs:
            text_ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce - 1, "tabId": TAB_ID}}}})
        text_ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cs, "tabId": TAB_ID}, "text": txt}}})
    p_txt = SCRATCH / "mo_miss_txt.json"
    p_txt.write_text(json.dumps(text_ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{p_txt}" --tab {TAB_ID}')
    time.sleep(1.5)

    d2 = dump_live(SCRATCH / "mo_miss_live2.json")
    body2 = d2.get("body", d2).get("content", [])
    tbl2 = [el for el in body2 if "table" in el][0]
    rows2 = tbl2["table"]["tableRows"]

    style_ops = []
    for ri, _, doc_url in targets:
        row = rows2[ri]
        bg_hex = "#F2F5FA" if ri % 2 == 0 else "#FFFFFF"
        style_ops.append({"op": "style-table", "table": 1, "row": ri, "row_span": 1, "col": 0, "col_span": 5, "bg_color": bg_hex})
        for ci in range(5):
            cp = row["tableCells"][ci]["content"][0]
            cs = cp["startIndex"]
            ce = cs + u16len(para_text(cp))
            if ci == 0:
                style_ops.append({"op": "style", "start": cs, "end": ce, "bold": True, "font_size": 10, "text_color": "#302E82"})
            elif ci == 1:
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "url": FUNDAMENTALS_URL})
            elif ci == 2:
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "url": doc_url})
            elif ci == 3:
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "text_color": "#1E293B"})
            elif ci == 4:
                style_ops.append({"op": "style", "start": cs, "end": ce, "bold": True, "font_size": 10, "text_color": "#B5540A"})

    p_st = SCRATCH / "mo_miss_st.json"
    p_st.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{p_st}" --tab {TAB_ID}')
    print("[MasterOutline] Added 1.7.7 and 1.8.1!", flush=True)


if __name__ == "__main__":
    main()
