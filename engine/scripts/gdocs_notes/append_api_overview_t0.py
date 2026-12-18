"""Finalize & style the appended study note on API Overview & Communication Patterns (t.0).

Idempotent: preserves all existing content at the top of t.0, cleans up any tail-misplaced tables
from a prior partial run, inserts all 4 tables inline at their exact section positions via raw
insertTable, populates & styles them (Rule 86 648pt Landscape), applies Section 3.1 / Rules 58,
64, 83, 87, 88 styles via raw_request, and embeds the 4 Alex Xu diagrams.
"""

import json
import re
import subprocess
import time
from pathlib import Path

DOC_ID = "1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0"
TAB_ID = "t.0"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
IMG_DIR = SCRATCH / "api_diagrams"

# Colors (Section 3.1 + Rules 83, 86, 87, 88)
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
DIAG_READ_BG_RGB = {"red": 0.8784314, "green": 0.9490196, "blue": 0.99607843}  # #E0F2FE
DIAG_READ_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.00784314, "green": 0.5176471, "blue": 0.78039217}}},  # #0284C7
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 3.5, "unit": "PT"},
}
YELLOW_HEX = "#FFF59D"
BLUE_BRK_HEX = "#1D4ED8"
INDIGO_HEX = "#302E82"
HDR_HEX = "#475469"

H1_TITLE = "API Overview & Communication Patterns: Complete Study Guide"

TABLES = [
    (
        "In production systems, APIs do far more than simply return database rows.",
        [
            ["Capability", "What It Does", "Concrete Example"],
            ["1. Data Access & Abstraction", "Exposes controlled CRUD operations without exposing raw database schemas or credentials.", "GET /v1/users/42 returns safe profile JSON without SQL access."],
            ["2. Business Logic Orchestration", "Executes multi-step workflows, validations, and atomic rules on the server.", "POST /v1/checkout reserves inventory, charges card, and creates order."],
            ["3. Polyglot Interoperability", "Lets services written in different languages talk using neutral JSON or Protobuf contracts.", "A Swift iOS app calling a Go microservice via REST or gRPC."],
            ["4. Third-Party Integration", "Packages internal capabilities as external products for partners or developers.", "Stripe Payment APIs, Twilio SMS APIs, or Google Maps APIs."],
            ["5. Security & Policy Guardrails", "Enforces authentication, authorization, input validation, and rate limits at the boundary.", "Rejecting requests missing a valid Bearer JWT or exceeding 100 req/min."],
            ["6. Async Event Dispatching", "Emits notifications or callbacks when state changes occur asynchronously.", "Stripe firing a payment.succeeded webhook to your backend."],
        ],
    ),
    (
        "Not every API is exposed to the open internet.",
        [
            ["Access Scope", "Who Calls It?", "Primary Priorities"],
            ["Private (Internal)", "Internal microservices, web/mobile apps owned by the same organization.", "Low latency, internal service discovery, zero-trust mTLS, rapid iteration."],
            ["Partner", "Selected external business partners under formal agreements.", "Strong OAuth2/mTLS auth, SLAs, strict backward compatibility, usage quotas."],
            ["Public (Open)", "External third-party developers and the general public.", "Developer experience, API keys, strict rate limiting, clear RFC 7807 errors."],
            ["Composite / Aggregator", "Frontend clients needing data from multiple backend services in one call.", "Reduced mobile round-trips, scatter-gather aggregation, BFF tailoring."],
        ],
    ),
    (
        "7. Multiplexing, Demultiplexing & Sidecar Proxy:",
        [
            ["Pattern", "Direction & Coupling", "Best Used For", "Key Trade-Off"],
            ["Request–Response (Sync)", "Client -> Server (blocking wait)", "Fast reads, CRUD writes, immediate validation", "Fails or times out on multi-second tasks."],
            ["Async 202 + Polling", "Client -> Server (job ticket)", "Reports, video encoding, batch imports", "Client must poll; slight delay before completion."],
            ["Long Polling", "Client -> Server (hanging GET)", "Legacy chat or notifications where WS is blocked", "Ties up server connection slots while waiting."],
            ["Server-Sent Events (SSE)", "Server -> Client (1-way HTTP stream)", "AI token streaming, live feeds, stock tickers", "Unidirectional only; browser connection limits on HTTP/1.1."],
            ["WebSockets", "Bidirectional (full-duplex TCP)", "Multiplayer gaming, collaborative editing, chat", "Stateful connections complicate horizontal scaling."],
            ["Webhooks (Reverse API)", "Provider -> Your Server (HTTP POST)", "Payment events, CI/CD triggers, async callbacks", "Requires public endpoint, HMAC verification, and retries."],
            ["Pub/Sub & Outbox", "Publisher -> Broker -> Subscribers", "Decoupled microservices, audit logs, event fan-out", "Eventual consistency; requires idempotent consumers."],
        ],
    ),
    (
        "The underlying HTTP version determines how many connections a browser opens",
        [
            ["Protocol", "Transport & Framing", "Multiplexing & Head-of-Line (HoL) Blocking", "API Impact"],
            ["HTTP/1.1", "Text-based over TCP", "1 request at a time per TCP connection; browsers open ~6 connections (HoL blocking).", "Requires domain sharding or bundling; cannot stream gRPC."],
            ["HTTP/2", "Binary framing over TCP", "True stream multiplexing over 1 TCP connection; still has TCP-level HoL blocking.", "Enables gRPC unary & bidirectional streaming; HPACK header compression."],
            ["HTTP/3 (QUIC)", "Binary over UDP (QUIC)", "Independent streams over UDP; packet loss in one stream does not stall others.", "Fastest mobile & high-packet-loss API performance; 0-RTT resumption."],
        ],
    ),
]

YELLOW_PHRASES = [
    "stability boundary that hides internal implementation complexity",
    "Transactional Outbox Pattern",
    "202 Accepted",
    "HTTP/3 replaces TCP with QUIC over UDP",
]

LEAD_INS = [
    "Step 1:", "Step 2:", "Step 3:", "Step 4:",
    "First,", "Second,", "Third,", "Fourth,", "Fifth,",
    "Why this matters so much:", "Key idea:", "In other words,",
]


def run_gdocs(args_str: str) -> str:
    cmd = f"gdocs {args_str}"
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd}\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    return res.stdout.strip()


def dump_live(out_path: Path):
    raw = run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID} --json")
    out_path.write_text(raw, encoding="utf-8")
    return json.loads(raw)


def para_text(el: dict) -> str:
    return "".join(
        r.get("textRun", {}).get("content", "")
        for r in el.get("paragraph", {}).get("elements", [])
    ).rstrip("\n")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def make_raw_para_style(start: int, end: int, shading_rgb=None, border_left=None, space_above=None, space_below=None, alignment=None):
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
    if alignment:
        ps["alignment"] = alignment
        fields.append("alignment")
    return {
        "op": "raw",
        "raw_request": {
            "updateParagraphStyle": {
                "range": {"startIndex": start, "endIndex": end, "tabId": TAB_ID},
                "paragraphStyle": ps,
                "fields": ",".join(fields),
            }
        },
    }


def main():
    # 1. Clean up any misplaced tables after "9. References" from prior partial run
    live0 = dump_live(SCRATCH / "api_t0_clean0.json")
    body0 = live0.get("body", live0).get("content", [])
    ref3_idx = None
    for i, el in enumerate(body0):
        if "paragraph" in el and "[3] System Design Repository Archive" in para_text(el):
            ref3_idx = i
            break
    assert ref3_idx is not None, "Could not find [3] Reference in t.0!"

    if ref3_idx + 1 < len(body0):
        tail_start = body0[ref3_idx + 1]["startIndex"]
        tail_end = body0[-1]["endIndex"] - 1
        if tail_end > tail_start:
            print(f"[API t.0] Cleaning up tail range {tail_start}..{tail_end} after References...", flush=True)
            run_gdocs(f"mutate delete {DOC_ID} {tail_start} {tail_end} --confirm --tab {TAB_ID}")
            time.sleep(1.5)

    # 2. Insert all 4 tables inline at their exact target paragraphs (highest index -> lowest)
    live1 = dump_live(SCRATCH / "api_t0_live_pre_tbl.json")
    body1 = live1.get("body", live1).get("content", [])
    h1_idx = next(i for i, el in enumerate(body1) if "paragraph" in el and para_text(el).strip() == H1_TITLE)
    sec1 = body1[h1_idx:]

    existing_tables = [el for el in sec1 if "table" in el]
    if len(existing_tables) == 0:
        tbl_inserts = []
        for anchor_prefix, rows_data in TABLES:
            for j, el in enumerate(sec1):
                if "paragraph" in el and para_text(el).startswith(anchor_prefix):
                    # Insert right after this paragraph (at el['endIndex'])
                    tbl_inserts.append((el["endIndex"], len(rows_data), len(rows_data[0]), anchor_prefix))
                    break
        assert len(tbl_inserts) == len(TABLES), f"Matched {len(tbl_inserts)}/4 table anchors"
        tbl_inserts.sort(key=lambda x: x[0], reverse=True)
        raw_tbl_ops = [
            {
                "op": "raw",
                "raw_request": {
                    "insertTable": {
                        "rows": nrows,
                        "columns": ncols,
                        "location": {"index": idx, "tabId": TAB_ID},
                    }
                },
            }
            for idx, nrows, ncols, _ in tbl_inserts
        ]
        p_tbl = SCRATCH / "api_t0_raw_insert_tables.json"
        p_tbl.write_text(json.dumps(raw_tbl_ops, indent=2), encoding="utf-8")
        print("[API t.0] Inserting 4 inline tables via raw insertTable...", flush=True)
        print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_tbl}" --tab {TAB_ID}'), flush=True)
        time.sleep(2.0)

    # 3. Populate all 4 tables (highest startIndex -> lowest)
    live2 = dump_live(SCRATCH / "api_t0_live_pop_tbl.json")
    body2 = live2.get("body", live2).get("content", [])
    h1_idx2 = next(i for i, el in enumerate(body2) if "paragraph" in el and para_text(el).strip() == H1_TITLE)
    sec2 = body2[h1_idx2:]
    sec2_tables = [el for el in sec2 if "table" in el]
    assert len(sec2_tables) == 4, f"Expected 4 tables in sec2, got {len(sec2_tables)}"

    # Check if already populated
    first_cell_txt = para_text(sec2_tables[0]["table"]["tableRows"][0]["tableCells"][0]["content"][0]).strip()
    if not first_cell_txt:
        cell_inserts = []
        for tbl_el, (_, rows_data) in zip(sec2_tables, TABLES):
            for r_idx, row in enumerate(tbl_el["table"]["tableRows"]):
                for c_idx, cell in enumerate(row["tableCells"]):
                    c_start = cell["content"][0]["startIndex"]
                    cell_inserts.append((c_start, rows_data[r_idx][c_idx]))
        cell_inserts.sort(key=lambda x: x[0], reverse=True)
        ins_ops = [
            {
                "op": "raw",
                "raw_request": {
                    "insertText": {
                        "location": {"index": idx, "tabId": TAB_ID},
                        "text": txt,
                    }
                },
            }
            for idx, txt in cell_inserts
        ]
        p_ins = SCRATCH / "api_t0_cell_inserts.json"
        p_ins.write_text(json.dumps(ins_ops, indent=2), encoding="utf-8")
        print(f"[API t.0] Populating {len(ins_ops)} table cells...", flush=True)
        print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_ins}" --tab {TAB_ID}'), flush=True)
        time.sleep(2.0)

    # 4. Apply all paragraph styles, text styles, table column widths (648pt), cell colors, middle alignment
    live3 = dump_live(SCRATCH / "api_t0_live_style.json")
    body3 = live3.get("body", live3).get("content", [])
    h1_idx3 = next(i for i, el in enumerate(body3) if "paragraph" in el and para_text(el).strip() == H1_TITLE)
    sec3 = body3[h1_idx3:]

    style_ops = []
    for el in sec3:
        if "paragraph" not in el:
            continue
        s, e = el["startIndex"], el["endIndex"]
        ps = el["paragraph"].get("paragraphStyle", {})
        st = ps.get("namedStyleType", "")
        txt = para_text(el)
        if not txt:
            continue

        if st == "HEADING_1":
            style_ops.append(make_raw_para_style(s, e, shading_rgb=NAVY_RGB, space_above=30, space_below=14))
        elif st == "HEADING_2":
            style_ops.append(make_raw_para_style(s, e, shading_rgb=H2_BG_RGB, border_left=H2_BORDER, space_above=22, space_below=10))
        elif txt.startswith("Key idea:"):
            style_ops.append(make_raw_para_style(s, e, shading_rgb=CALLOUT_BG_RGB, border_left=CALLOUT_BORDER, space_above=4, space_below=10))
        elif txt.startswith("How to read Diagram"):
            style_ops.append(make_raw_para_style(s, e, shading_rgb=DIAG_READ_BG_RGB, border_left=DIAG_READ_BORDER, space_above=4, space_below=10))
            m_dr = re.match(r"^How to read Diagram \d+:", txt)
            if m_dr:
                style_ops.append({"op": "style", "start": s, "end": s + u16len(m_dr.group(0)), "bold": True, "text_color": INDIGO_HEX})

        if st == "NORMAL_TEXT" and not txt.startswith("Diagram ") and not txt.startswith("[["):
            for m in re.finditer(r"\([^()]{2,}\)", txt):
                bs = s + u16len(txt[:m.start()])
                be = s + u16len(txt[:m.end()])
                style_ops.append({"op": "style", "start": bs, "end": be, "text_color": BLUE_BRK_HEX})

            if not txt.startswith("Key idea:") and not txt.startswith("How to read Diagram"):
                for phrase in YELLOW_PHRASES:
                    idx = txt.find(phrase)
                    if idx != -1:
                        ys = s + u16len(txt[:idx])
                        ye = s + u16len(txt[:idx + len(phrase)])
                        style_ops.append({"op": "style", "start": ys, "end": ye, "bg_color": YELLOW_HEX})

            for lbl in LEAD_INS:
                if txt.startswith(lbl):
                    style_ops.append({"op": "style", "start": s, "end": s + u16len(lbl), "bold": True, "text_color": INDIGO_HEX})

    # Style all 4 tables via raw requests + global 1-indexed table numbers
    all_doc_tables = [el for el in body3 if "table" in el]
    sec3_tables = [el for el in sec3 if "table" in el]
    for tbl_el in sec3_tables:
        global_tbl_num = all_doc_tables.index(tbl_el) + 1
        t_start = tbl_el["startIndex"]
        ncols = len(tbl_el["table"]["tableRows"][0]["tableCells"])
        col_w = round(648.0 / ncols, 1)
        for c_i in range(ncols):
            w_pt = col_w if c_i < ncols - 1 else round(648.0 - col_w * (ncols - 1), 1)
            style_ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTableColumnProperties": {
                        "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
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
                    "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
                    "tableCellStyle": {"contentAlignment": "MIDDLE"},
                    "fields": "contentAlignment",
                }
            },
        })
        for r_idx, row in enumerate(tbl_el["table"]["tableRows"]):
            bg_hex = HDR_HEX if r_idx == 0 else ("#F2F5FA" if r_idx % 2 == 0 else "#FFFFFF")
            style_ops.append({
                "op": "style-table",
                "table": global_tbl_num,
                "row": r_idx,
                "row_span": 1,
                "col": 0,
                "col_span": ncols,
                "bg_color": bg_hex,
            })
            for c_idx, cell in enumerate(row["tableCells"]):
                c_para = cell["content"][0]
                cs = c_para["startIndex"]
                ctext = para_text(c_para)
                if ctext:
                    if r_idx == 0:
                        style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ctext), "bold": True, "font_size": 10, "text_color": "#FFFFFF"})
                    elif c_idx == 0:
                        style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ctext), "bold": True, "font_size": 10, "text_color": INDIGO_HEX})
                    else:
                        style_ops.append({"op": "style", "start": cs, "end": cs + u16len(ctext), "font_size": 10, "text_color": "#1E293B"})

    p_st = SCRATCH / "api_t0_style_ops_v2.json"
    p_st.write_text(json.dumps(style_ops, indent=2), encoding="utf-8")
    print(f"[API t.0] Applying {len(style_ops)} paragraph/text/table style ops...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{p_st}" --tab {TAB_ID}'), flush=True)
    time.sleep(2.0)

    # 5. Embed 4 Alex Xu diagrams highest -> lowest
    live4 = dump_live(SCRATCH / "api_t0_pre_images.json")
    body4 = live4.get("body", live4).get("content", [])
    h1_idx4 = next(i for i, el in enumerate(body4) if "paragraph" in el and para_text(el).strip() == H1_TITLE)
    sec4 = body4[h1_idx4:]

    img_map = {
        "[[IMG_01]]": "api_01_buildup_gateway.png",
        "[[IMG_02]]": "api_02_sync_vs_async.png",
        "[[IMG_03]]": "api_03_realtime_and_webhook.png",
        "[[IMG_04]]": "api_04_boundaries_and_outbox.png",
    }
    img_tasks = []
    for el in sec4:
        if "paragraph" in el:
            t = para_text(el).strip()
            if t in img_map:
                img_tasks.append((el["startIndex"], el["endIndex"], t))

    if img_tasks:
        img_tasks.sort(key=lambda x: x[0], reverse=True)
        for s, e, tag in img_tasks:
            png_path = IMG_DIR / img_map[tag]
            run_gdocs(f"mutate delete {DOC_ID} {s} {e - 1} --confirm --tab {TAB_ID}")
            run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png_path}" --index {s} --tab {TAB_ID}')
            print(f"[API t.0] Embedded {tag} -> {img_map[tag]} at {s}", flush=True)
            time.sleep(2.0)

    print("[API t.0] DONE! All tables, styles, and diagrams applied cleanly.", flush=True)


if __name__ == "__main__":
    main()
