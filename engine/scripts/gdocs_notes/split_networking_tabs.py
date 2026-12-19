"""Split 0.0 Networking - Overview (0.1 - 0.6 tabs) into 6 separate Google Docs
inside 03. Networking (1r8P6afpTqGoTVTfDsRq8cUzBV2SNgzEV) in Pages -> Landscape mode,
migrating all paragraphs, styles, tables, and inline images from the live doc.
"""

import json
import subprocess
import time
from pathlib import Path

FOLDER_ID = "1r8P6afpTqGoTVTfDsRq8cUzBV2SNgzEV"
SRC_DOC_ID = "1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg"
MASTER_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
MASTER_TAB_ID = "t.avot8g27g9t9"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
OUT_MAP = Path(__file__).resolve().parent / "networking_docs_map.json"


def run_cmd(cmd: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("RATE_LIMIT_EXCEEDED" in err or "rateLimitExceeded" in err) and attempt < retries - 1:
            wait = 20 * (attempt + 1)
            print(f"[RateLimit] Waiting {wait}s...", flush=True)
            time.sleep(wait)
            continue
        raise RuntimeError(f"Command failed: {cmd}\n{err}")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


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
    p = SCRATCH / f"net_land_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab t.0')


def build_para_ops(tab_id: str, insert_idx: int, para: dict, inline_objs: dict, list_defs: dict) -> tuple[list[dict], int]:
    """Build insert/style ops for a paragraph at insert_idx. Returns (ops, new_idx)."""
    ops = []
    cur = insert_idx
    elems = para.get("elements", [])
    # Collect text runs and inline images in order
    text_buf = ""
    run_spans = []  # (rel_start, rel_end, textStyle)
    img_inserts = []  # (rel_offset, uri, width_pt, height_pt)

    for el in elems:
        if "textRun" in el:
            tr = el["textRun"]
            content = tr.get("content", "")
            if not content:
                continue
            s = u16len(text_buf)
            text_buf += content
            e = u16len(text_buf)
            ts = tr.get("textStyle", {})
            if ts and content != "\n":
                run_spans.append((s, e, ts))
        elif "inlineObjectElement" in el:
            oid = el["inlineObjectElement"].get("inlineObjectId")
            obj = inline_objs.get(oid, {}).get("inlineObjectProperties", {}).get("embeddedObject", {})
            uri = obj.get("imageProperties", {}).get("contentUri")
            sz = obj.get("size", {})
            w = sz.get("width", {}).get("magnitude", 500)
            h = sz.get("height", {}).get("magnitude", 260)
            if uri:
                img_inserts.append((u16len(text_buf), uri, w, h))

    if not text_buf.endswith("\n"):
        text_buf += "\n"

    # Insert text
    ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cur, "tabId": tab_id}, "text": text_buf}}})

    # Paragraph style
    ps = para.get("paragraphStyle", {})
    p_style = {}
    p_fields = []
    for k in ("namedStyleType", "alignment", "spaceAbove", "spaceBelow", "lineSpacing"):
        if k in ps:
            p_style[k] = ps[k]
            p_fields.append(k)
    if p_style:
        ops.append({
            "op": "raw",
            "raw_request": {
                "updateParagraphStyle": {
                    "range": {"startIndex": cur, "endIndex": cur + u16len(text_buf), "tabId": tab_id},
                    "paragraphStyle": p_style,
                    "fields": ",".join(p_fields),
                }
            },
        })

    # Bullet if present
    if "bullet" in para:
        lid = para["bullet"].get("listId")
        nl = para["bullet"].get("nestingLevel", 0)
        glyph_type = list_defs.get(lid, {}).get("listProperties", {}).get("nestingLevels", [{}])[0].get("glyphType")
        preset = "NUMBERED_DECIMAL_ALPHA_ROMAN" if glyph_type and glyph_type != "GLYPH_TYPE_UNSPECIFIED" else "BULLET_DISC_CIRCLE_SQUARE"
        ops.append({
            "op": "raw",
            "raw_request": {
                "createParagraphBullets": {
                    "range": {"startIndex": cur, "endIndex": cur + u16len(text_buf), "tabId": tab_id},
                    "bulletPreset": preset,
                }
            },
        })

    # Text styles per run (excluding trailing \n)
    max_text = cur + u16len(text_buf) - 1
    for rs, re, ts in run_spans:
        s_abs = cur + rs
        e_abs = min(cur + re, max_text)
        if e_abs <= s_abs:
            continue
        clean_ts = {}
        fields = []
        for k in ("bold", "italic", "underline", "strikethrough", "foregroundColor", "backgroundColor", "fontSize", "weightedFontFamily", "link"):
            if k in ts:
                if k == "link" and "url" not in ts[k]:
                    continue
                clean_ts[k] = ts[k]
                fields.append(k)
        if clean_ts:
            ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTextStyle": {
                        "range": {"startIndex": s_abs, "endIndex": e_abs, "tabId": tab_id},
                        "textStyle": clean_ts,
                        "fields": ",".join(fields),
                    }
                },
            })

    # Insert inline images in reverse offset order so offsets stay valid, advancing total length by len(img_inserts)
    for rel_off, uri, w, h in reversed(img_inserts):
        ops.append({
            "op": "raw",
            "raw_request": {
                "insertInlineImage": {
                    "location": {"index": cur + rel_off, "tabId": tab_id},
                    "uri": uri,
                    "objectSize": {
                        "width": {"magnitude": w, "unit": "PT"},
                        "height": {"magnitude": h, "unit": "PT"},
                    },
                }
            },
        })

    new_idx = cur + u16len(text_buf) + len(img_inserts)
    return ops, new_idx


def migrate_tab(dst_doc_id: str, tab_data: dict):
    dt = tab_data["documentTab"]
    body = dt["body"]["content"]
    inline_objs = dt.get("inlineObjects", {})
    list_defs = dt.get("lists", {})

    # Phase 1: Insert all paragraphs & empty tables sequentially (tables first as placeholders, or step-by-step)
    # Using sequential batches: non-table paragraphs in batches, then each table cleanly via dump-body!
    cur_idx = 1
    batch_ops = []

    def flush_ops():
        nonlocal batch_ops, cur_idx
        if not batch_ops:
            return
        p = SCRATCH / f"mig_{dst_doc_id[:8]}.json"
        while batch_ops:
            p.write_text(json.dumps(batch_ops, indent=2), encoding="utf-8")
            try:
                run_cmd(f'gdocs mutate batch {dst_doc_id} -f "{p}" --tab t.0')
                break
            except RuntimeError as e:
                msg = str(e)
                import re
                m = re.search(r"Invalid requests\[(\d+)\]\.insertInlineImage", msg)
                if m and "forbidden" in msg.lower():
                    bad_i = int(m.group(1))
                    bad_op = batch_ops[bad_i]
                    loc = bad_op["raw_request"]["insertInlineImage"]["location"]
                    print(f"[Warn] Skipping forbidden image at idx {loc['index']}", flush=True)
                    # Replace forbidden image with 1-char space so all subsequent indices remain exact!
                    batch_ops[bad_i] = {"op": "raw", "raw_request": {"insertText": {"location": loc, "text": " "}}}
                    continue
                raise
        batch_ops = []

    for el in body:
        if "paragraph" in el:
            ops, cur_idx = build_para_ops("t.0", cur_idx, el["paragraph"], inline_objs, list_defs)
            batch_ops.extend(ops)
            if len(batch_ops) >= 250:
                flush_ops()
        elif "table" in el:
            flush_ops()
            tbl = el["table"]
            nrows = tbl["rows"]
            ncols = tbl["columns"]
            # Insert table at cur_idx
            p_ins = SCRATCH / f"mig_tbl_{dst_doc_id[:8]}.json"
            p_ins.write_text(json.dumps([{
                "op": "raw",
                "raw_request": {"insertTable": {"rows": nrows, "columns": ncols, "location": {"index": cur_idx, "tabId": "t.0"}}}
            }], indent=2), encoding="utf-8")
            run_cmd(f'gdocs mutate batch {dst_doc_id} -f "{p_ins}" --tab t.0')

            # Dump live doc to get exact cell startIndex values of the newly inserted last table
            live = json.loads(run_cmd(f"gdocs readonly dump-body {dst_doc_id} --tab t.0 --json"))
            live_tbl = [x for x in live.get("body", live).get("content", []) if "table" in x][-1]
            t_start = live_tbl["startIndex"]
            live_rows = live_tbl["table"]["tableRows"]

            # Populate cells in reverse order (row bottom->top, col right->left)
            t_ops = []
            # Column widths
            col_props = tbl.get("tableStyle", {}).get("tableColumnProperties", [])
            for ci, cp in enumerate(col_props):
                if "width" in cp:
                    t_ops.append({
                        "op": "raw",
                        "raw_request": {
                            "updateTableColumnProperties": {
                                "tableStartLocation": {"index": t_start, "tabId": "t.0"},
                                "columnIndices": [ci],
                                "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": cp["width"]},
                                "fields": "width,widthType",
                            }
                        },
                    })

            for ri in range(nrows - 1, -1, -1):
                src_cells = tbl["tableRows"][ri]["tableCells"]
                dst_cells = live_rows[ri]["tableCells"]
                for ci in range(ncols - 1, -1, -1):
                    cs_idx = dst_cells[ci]["content"][0]["startIndex"]
                    # Cell background color / padding
                    c_style = src_cells[ci].get("tableCellStyle", {})
                    upd_cs = {}
                    c_fields = []
                    for k in ("backgroundColor", "paddingTop", "paddingBottom", "paddingLeft", "paddingRight", "contentAlignment"):
                        if k in c_style:
                            upd_cs[k] = c_style[k]
                            c_fields.append(k)
                    if upd_cs:
                        t_ops.append({
                            "op": "raw",
                            "raw_request": {
                                "updateTableCellStyle": {
                                    "tableRange": {
                                        "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": "t.0"}, "rowIndex": ri, "columnIndex": ci},
                                        "rowSpan": 1,
                                        "columnSpan": 1,
                                    },
                                    "tableCellStyle": upd_cs,
                                    "fields": ",".join(c_fields),
                                }
                            },
                        })
                    # Cell text
                    src_paras = [p for p in src_cells[ci].get("content", []) if "paragraph" in p]
                    cell_text_parts = []
                    for sp in src_paras:
                        t_str = "".join(r.get("textRun", {}).get("content", "") for r in sp["paragraph"].get("elements", [])).rstrip("\n")
                        cell_text_parts.append((t_str, sp["paragraph"]))
                    full_cell = "\n".join(x[0] for x in cell_text_parts)
                    if full_cell:
                        t_ops.append({
                            "op": "raw",
                            "raw_request": {"insertText": {"location": {"index": cs_idx, "tabId": "t.0"}, "text": full_cell}},
                        })
                        # Apply run styles
                        p_off = 0
                        for t_str, sp_para in cell_text_parts:
                            r_off = 0
                            for el2 in sp_para.get("elements", []):
                                if "textRun" not in el2:
                                    continue
                                tr2 = el2["textRun"]
                                rc = tr2.get("content", "").rstrip("\n")
                                if not rc:
                                    continue
                                ts2 = tr2.get("textStyle", {})
                                clean_ts2 = {
                                    k: ts2[k]
                                    for k in ("bold", "italic", "foregroundColor", "backgroundColor", "fontSize", "weightedFontFamily", "link")
                                    if k in ts2 and (k != "link" or "url" in ts2[k])
                                }
                                if clean_ts2:
                                    t_ops.append({
                                        "op": "raw",
                                        "raw_request": {
                                            "updateTextStyle": {
                                                "range": {
                                                    "startIndex": cs_idx + p_off + r_off,
                                                    "endIndex": cs_idx + p_off + r_off + u16len(rc),
                                                    "tabId": "t.0",
                                                },
                                                "textStyle": clean_ts2,
                                                "fields": ",".join(clean_ts2.keys()),
                                            }
                                        },
                                    })
                                r_off += u16len(rc)
                            p_off += u16len(t_str) + 1

            p_top = SCRATCH / f"mig_tbl_fill_{dst_doc_id[:8]}.json"
            p_top.write_text(json.dumps(t_ops, indent=2), encoding="utf-8")
            run_cmd(f'gdocs mutate batch {dst_doc_id} -f "{p_top}" --tab t.0')

            # Refresh cur_idx after table
            live2 = json.loads(run_cmd(f"gdocs readonly dump-body {dst_doc_id} --tab t.0 --json"))
            live_body2 = live2.get("body", live2).get("content", [])
            cur_idx = live_body2[-1]["endIndex"] - 1

    flush_ops()


def update_master_outline(doc_map: list[dict]):
    raw = run_cmd(f"gdocs readonly dump-body {MASTER_DOC_ID} --tab {TAB_ID if False else MASTER_TAB_ID} --json")
    d = json.loads(raw)
    body = d.get("body", d).get("content", [])
    tbl = [el for el in body if "table" in el][0]
    rows = tbl["table"]["tableRows"]

    serial_to_url = {f"1.0.{i+1}": (item["title"], f"https://docs.google.com/document/d/{item['doc_id']}/edit") for i, item in enumerate(doc_map)}
    ops = []
    for ri in range(len(rows) - 1, 0, -1):
        row = rows[ri]
        c0 = "".join(r.get("textRun", {}).get("content", "") for p in row["tableCells"][0]["content"] if "paragraph" in p for r in p["paragraph"].get("elements", [])).strip()
        if c0 in serial_to_url:
            title, url = serial_to_url[c0]
            cell = row["tableCells"][3]
            p0 = cell["content"][0]
            cs, ce = p0["startIndex"], cell["content"][-1]["endIndex"]
            if ce - 1 > cs:
                ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce - 1, "tabId": MASTER_TAB_ID}}}})
            ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cs, "tabId": MASTER_TAB_ID}, "text": title}}})
            ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTextStyle": {
                        "range": {"startIndex": cs, "endIndex": cs + u16len(title), "tabId": MASTER_TAB_ID},
                        "textStyle": {"fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "link": {"url": url}},
                        "fields": "fontSize,weightedFontFamily,link",
                    }
                },
            })
    p = SCRATCH / "mo_net_links.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    out = run_cmd(f'gdocs mutate batch {MASTER_DOC_ID} -f "{p}" --tab {MASTER_TAB_ID}')
    print(f"[MasterOutline] Updated 1.0.1-1.0.6 links: {out}", flush=True)


def main():
    src = json.loads(run_cmd(f"gdocs read {SRC_DOC_ID} --json"))
    tabs = src.get("tabs", [])[:6]
    existing = json.loads(run_cmd(f"gdrive readonly ls {FOLDER_ID} --max 50 --json"))
    by_name = {it["name"]: it["id"] for it in existing}

    doc_map = []
    for tab in tabs:
        title = tab["tabProperties"]["title"]
        if title in by_name:
            did = by_name[title]
            print(f"[Doc] Exists: {title} ({did})", flush=True)
        else:
            out = json.loads(run_cmd(f'gdocs mutate create --folder {FOLDER_ID} --pageless=false --title "{title}" --json'))
            did = out.get("document_id") or out.get("documentId") or out.get("id")
            set_landscape(did)
            print(f"[Doc] Created: {title} ({did})", flush=True)
            migrate_tab(did, tab)
            print(f"[Migrated] {title} ({did})", flush=True)
            time.sleep(0.5)
        doc_map.append({"title": title, "doc_id": did})

    OUT_MAP.write_text(json.dumps(doc_map, indent=2), encoding="utf-8")
    update_master_outline(doc_map)


if __name__ == "__main__":
    main()
