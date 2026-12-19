"""Add Backend Communication Design Patterns (1.5b.1 - 1.5b.11) to Master Outline (t.avot8g27g9t9)."""

import json
import subprocess
import time
from pathlib import Path

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

FUNDAMENTALS_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
BCP_DOC_URL = "https://docs.google.com/document/d/1tqwqFk6mdp-rYYOSMi4-n6AE7VeWebCbgaIb-2zj1EU/edit?tab=t.0"

BCP_ROWS = [
    ("1.5b.1", "1. Fundamentals", "Backend Communication Design Patterns", "0.1 Request–Response Pattern (Anatomy & Mechanics)", "Planned"),
    ("1.5b.2", "1. Fundamentals", "Backend Communication Design Patterns", "0.2 Synchronous vs. Asynchronous Workloads (202 Accepted & Fire-and-Forget)", "Planned"),
    ("1.5b.3", "1. Fundamentals", "Backend Communication Design Patterns", "0.3 Short Polling vs. Long Polling (The Hanging GET)", "Planned"),
    ("1.5b.4", "1. Fundamentals", "Backend Communication Design Patterns", "0.4 Push & WebSockets (Full-Duplex Bidirectional Streams)", "Planned"),
    ("1.5b.5", "1. Fundamentals", "Backend Communication Design Patterns", "0.5 Server-Sent Events (SSE — Unidirectional HTTP Push)", "Planned"),
    ("1.5b.6", "1. Fundamentals", "Backend Communication Design Patterns", "0.6 Webhooks (Reverse APIs & Outbound Event Callbacks)", "Planned"),
    ("1.5b.7", "1. Fundamentals", "Backend Communication Design Patterns", "0.7 Publish–Subscribe (Pub/Sub), Competing Consumers & Event Streaming", "Planned"),
    ("1.5b.8", "1. Fundamentals", "Backend Communication Design Patterns", "0.8 Multiplexing vs. Demultiplexing (HTTP/2 & Connection Pooling)", "Planned"),
    ("1.5b.9", "1. Fundamentals", "Backend Communication Design Patterns", "0.9 Stateful vs. Stateless Backends", "Planned"),
    ("1.5b.10", "1. Fundamentals", "Backend Communication Design Patterns", "0.10 Sidecar Pattern (Decoupled Infrastructure Proxy)", "Planned"),
    ("1.5b.11", "1. Fundamentals", "Backend Communication Design Patterns", "0.11 Distributed Messaging & Resiliency (ECST, Transactional Outbox, Retries & Circuit Breaker)", "Planned"),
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
    d0 = dump_live(SCRATCH / "mo_bcp_live0.json")
    body0 = d0.get("body", d0).get("content", [])
    tbl0 = [el for el in body0 if "table" in el][0]
    t_start = tbl0["startIndex"]
    rows0 = tbl0["table"]["tableRows"]

    existing_bcp = [
        ri for ri, row in enumerate(rows0)
        if para_text(row["tableCells"][0]["content"][0]).strip().startswith("1.5b.")
    ]
    if existing_bcp:
        first_ri = existing_bcp[0]
        needed_extra = len(BCP_ROWS) - len(existing_bcp)
        anchor_ri = existing_bcp[-1]
    else:
        api_last = [
            ri for ri, row in enumerate(rows0)
            if para_text(row["tableCells"][0]["content"][0]).strip().startswith("1.5.")
        ][-1]
        first_ri = api_last + 1
        needed_extra = len(BCP_ROWS)
        anchor_ri = api_last

    if needed_extra > 0:
        ins_row_ops = [
            {
                "op": "raw",
                "raw_request": {
                    "insertTableRow": {
                        "tableCellLocation": {
                            "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
                            "rowIndex": anchor_ri,
                            "columnIndex": 0,
                        },
                        "insertBelow": True,
                    }
                },
            }
            for _ in range(needed_extra)
        ]
        p_ins = SCRATCH / "mo_bcp_insert_rows.json"
        p_ins.write_text(json.dumps(ins_row_ops, indent=2), encoding="utf-8")
        print(f"[MasterOutline] Inserting {needed_extra} rows below row {anchor_ri}...", flush=True)
        print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_ins}" --tab {TAB_ID}'), flush=True)
        time.sleep(1.5)

    d1 = dump_live(SCRATCH / "mo_bcp_live1.json")
    body1 = d1.get("body", d1).get("content", [])
    tbl1 = [el for el in body1 if "table" in el][0]
    rows1 = tbl1["table"]["tableRows"]

    edits = []
    for offset, row_vals in enumerate(BCP_ROWS):
        ri = first_ri + offset
        row = rows1[ri]
        for ci, new_txt in enumerate(row_vals):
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

    p_txt = SCRATCH / "mo_bcp_text_ops.json"
    p_txt.write_text(json.dumps(text_ops, indent=2), encoding="utf-8")
    print(f"[MasterOutline] Populating {len(BCP_ROWS)} rows ({first_ri}..{first_ri + len(BCP_ROWS) - 1})...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_txt}" --tab {TAB_ID}'), flush=True)
    time.sleep(1.5)

    d2 = dump_live(SCRATCH / "mo_bcp_live2.json")
    body2 = d2.get("body", d2).get("content", [])
    tbl2 = [el for el in body2 if "table" in el][0]
    rows2 = tbl2["table"]["tableRows"]

    style_ops = []
    for offset, _ in enumerate(BCP_ROWS):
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
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "url": BCP_DOC_URL})
            elif ci == 3:
                style_ops.append({"op": "style", "start": cs, "end": ce, "font_size": 10, "text_color": "#1E293B"})
            elif ci == 4:
                style_ops.append({"op": "style", "start": cs, "end": ce, "bold": True, "font_size": 10, "text_color": "#B5540A"})

    p_st = SCRATCH / "mo_bcp_style_ops.json"
    p_st.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(f"[MasterOutline] Applying {len(style_ops)} cell & link styles...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_st}" --tab {TAB_ID}'), flush=True)
    print("[MasterOutline] Backend Communication Design Patterns rows updated!", flush=True)


if __name__ == "__main__":
    main()
