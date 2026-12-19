"""Create 11 separate Google Docs (0.1 - 0.11) inside 2. Backend Communication Design Patterns folder
as kawserreading@gmail.com, set Pages -> Landscape, and link all 11 in Master Outline.
"""

import json
import subprocess
import time
from pathlib import Path

FOLDER_ID = "1TSQDCNvxhoB_HT893xm59V5OWsS_NOeQ"
FOLDER_URL = f"https://drive.google.com/drive/folders/{FOLDER_ID}"
FUNDAMENTALS_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
EXISTING_01_DOC_ID = "1tqwqFk6mdp-rYYOSMi4-n6AE7VeWebCbgaIb-2zj1EU"

MASTER_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
MASTER_TAB_ID = "t.avot8g27g9t9"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

TOPICS = [
    ("1.5b.1", "0.1 Request–Response Pattern (Anatomy & Mechanics)"),
    ("1.5b.2", "0.2 Synchronous vs. Asynchronous Workloads (202 Accepted & Fire-and-Forget)"),
    ("1.5b.3", "0.3 Short Polling vs. Long Polling (The Hanging GET)"),
    ("1.5b.4", "0.4 Push & WebSockets (Full-Duplex Bidirectional Streams)"),
    ("1.5b.5", "0.5 Server-Sent Events (SSE — Unidirectional HTTP Push)"),
    ("1.5b.6", "0.6 Webhooks (Reverse APIs & Outbound Event Callbacks)"),
    ("1.5b.7", "0.7 Publish–Subscribe (Pub/Sub), Competing Consumers & Event Streaming"),
    ("1.5b.8", "0.8 Multiplexing vs. Demultiplexing (HTTP/2 & Connection Pooling)"),
    ("1.5b.9", "0.9 Stateful vs. Stateless Backends"),
    ("1.5b.10", "0.10 Sidecar Pattern (Decoupled Infrastructure Proxy)"),
    ("1.5b.11", "0.11 Distributed Messaging & Resiliency (ECST, Transactional Outbox, Retries & Circuit Breaker)"),
]


def run_cmd(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout.strip()


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def set_landscape(doc_id: str):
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
                "tabId": "t.0",
            }
        },
    }]
    p = SCRATCH / f"bcp_land_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab t.0')


def main():
    # 1. Inspect existing docs in folder
    existing = json.loads(run_cmd(f"gdrive readonly ls {FOLDER_ID} --max 50 --json"))
    by_name = {it["name"]: it["id"] for it in existing}
    by_id = {it["id"]: it["name"] for it in existing}

    doc_ids = {}
    for code, title in TOPICS:
        if title in by_name:
            did = by_name[title]
            print(f"[Doc] Exists: {title} ({did})", flush=True)
        elif code == "1.5b.1" and EXISTING_01_DOC_ID in by_id:
            run_cmd(f'gdocs mutate rename {EXISTING_01_DOC_ID} "{title}"')
            did = EXISTING_01_DOC_ID
            print(f"[Doc] Renamed {EXISTING_01_DOC_ID} -> {title}", flush=True)
        else:
            out = json.loads(run_cmd(f'gdocs mutate create --folder {FOLDER_ID} --pageless=false --title "{title}" --json'))
            did = out.get("document_id") or out.get("documentId") or out.get("id")
            set_landscape(did)
            print(f"[Doc] Created: {title} ({did})", flush=True)
            time.sleep(0.8)
        doc_ids[code] = did

    # Save mapping for future 22-step authoring
    map_path = Path(__file__).resolve().parent / "bcp_docs_map.json"
    map_path.write_text(json.dumps({code: {"title": title, "doc_id": doc_ids[code]} for code, title in TOPICS}, indent=2), encoding="utf-8")
    print(f"[Map] Saved {map_path}", flush=True)

    # 2. Update Master Outline rows 1.5b.1 - 1.5b.11 with direct doc URLs & "Doc Created"
    raw = run_cmd(f"gdocs readonly dump-body {MASTER_DOC_ID} --tab {MASTER_TAB_ID} --json")
    d = json.loads(raw)
    body = d.get("body", d).get("content", [])
    tbl = [el for el in body if "table" in el][0]
    rows = tbl["table"]["tableRows"]

    row_by_code = {}
    for ri, row in enumerate(rows):
        c = para_text(row["tableCells"][0]["content"][0]).strip()
        if c.startswith("1.5b."):
            row_by_code[c] = ri

    # Update Status text ("Planned" -> "Doc Created") highest -> lowest
    edits = []
    for code, _ in TOPICS:
        ri = row_by_code[code]
        cp = rows[ri]["tableCells"][4]["content"][0]
        edits.append((cp["startIndex"], cp["endIndex"], "Doc Created"))
    edits.sort(key=lambda x: x[0], reverse=True)

    text_ops = []
    for cs, ce, txt in edits:
        if ce - 1 > cs:
            text_ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce - 1, "tabId": MASTER_TAB_ID}}}})
        text_ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cs, "tabId": MASTER_TAB_ID}, "text": txt}}})
    p_txt = SCRATCH / "mo_bcp_docs_txt.json"
    p_txt.write_text(json.dumps(text_ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {MASTER_DOC_ID} -f "{p_txt}" --tab {MASTER_TAB_ID}')
    time.sleep(1.5)

    # Re-dump and apply direct URLs on Col 2 (Folder URL) and Col 3 (Individual Doc URL) + Status style
    raw2 = run_cmd(f"gdocs readonly dump-body {MASTER_DOC_ID} --tab {MASTER_TAB_ID} --json")
    d2 = json.loads(raw2)
    body2 = d2.get("body", d2).get("content", [])
    tbl2 = [el for el in body2 if "table" in el][0]
    rows2 = tbl2["table"]["tableRows"]

    style_ops = []
    for code, _ in TOPICS:
        ri = row_by_code[code]
        row = rows2[ri]
        doc_url = f"https://docs.google.com/document/d/{doc_ids[code]}/edit?tab=t.0"
        for ci, url, color in [(1, FUNDAMENTALS_URL, None), (2, FOLDER_URL, None), (3, doc_url, None), (4, None, "#475469")]:
            cp = row["tableCells"][ci]["content"][0]
            cs = cp["startIndex"]
            ce = cs + u16len(para_text(cp))
            op = {"op": "style", "start": cs, "end": ce, "font_size": 10}
            if url:
                op["url"] = url
            if color:
                op["text_color"] = color
                op["bold"] = False
            style_ops.append(op)

    p_st = SCRATCH / "mo_bcp_docs_st.json"
    p_st.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {MASTER_DOC_ID} -f "{p_st}" --tab {MASTER_TAB_ID}')
    print("[MasterOutline] All 11 separate Google Docs linked cleanly!", flush=True)


if __name__ == "__main__":
    main()
