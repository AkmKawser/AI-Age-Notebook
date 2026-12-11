import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json
from enforce_rule45_media import CANONICAL_MEDIA

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

NAVY_RGB = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
SLATE_HDR = {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}
WHITE_RGB = {"red": 1.0, "green": 1.0, "blue": 1.0}
ZEBRA_BG = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
BORDER_RGB = {"red": 0.79607844, "green": 0.8352941, "blue": 0.88235295}

CELL_BORDER = {
    "color": {"color": {"rgbColor": BORDER_RGB}},
    "width": {"magnitude": 0.5, "unit": "PT"},
    "dashStyle": "SOLID",
}

OPT_ID_MAP = {
    "Choose...": "dropdownItem.choose",
    "Diagram": "dropdownItem.diagram",
    "Table": "dropdownItem.table",
    "No diagram": "dropdownItem.nodiagram",
}


def run_batch(raw_reqs: list, tag: str) -> bool:
    if not raw_reqs:
        return True
    ops = [{"op": "raw", "raw_request": r} for r in raw_reqs]
    bf = SCRATCH / f"fix_{tag}.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    res = subprocess.run(
        f'gdocs mutate batch {DOC_ID} --file "{bf}" --tab {TAB_ID}',
        shell=True,
        capture_output=True,
        text=True,
    )
    print(f"[{tag}] ({len(ops)} reqs) rc={res.returncode}: {res.stdout.strip()}", flush=True)
    if res.returncode != 0:
        print(f"  STDERR: {res.stderr.strip()}", file=sys.stderr, flush=True)
        return False
    return True


def fix_rule60_dropdowns(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])
    r60 = next(el for el in content[:10] if "table" in el)
    tbl_start = r60["startIndex"]
    rows = r60["table"]["tableRows"]
    assert len(rows) == 22

    # 1. Create the real Google Docs dropdown definition + insert 21 dropdown chips (descending!)
    reqs = [
        {
            "createDropdownDefinition": {
                "dropdownDefinition": {
                    "dropdownDefinitionId": "kix.iam_diagram_choice",
                    "dropdownDefinitionProperties": {
                        "title": "Diagram?",
                        "options": [
                            {
                                "optionId": "dropdownItem.choose",
                                "optionProperties": {
                                    "displayValue": "Choose...",
                                    "backgroundColor": {"color": {"rgbColor": {"red": 0.886, "green": 0.910, "blue": 0.941}}},
                                },
                            },
                            {
                                "optionId": "dropdownItem.diagram",
                                "optionProperties": {
                                    "displayValue": "Diagram",
                                    "backgroundColor": {"color": {"rgbColor": {"red": 0.863, "green": 0.988, "blue": 0.906}}},
                                },
                            },
                            {
                                "optionId": "dropdownItem.table",
                                "optionProperties": {
                                    "displayValue": "Table",
                                    "backgroundColor": {"color": {"rgbColor": {"red": 0.859, "green": 0.918, "blue": 0.996}}},
                                },
                            },
                            {
                                "optionId": "dropdownItem.nodiagram",
                                "optionProperties": {
                                    "displayValue": "No diagram",
                                    "backgroundColor": {"color": {"rgbColor": {"red": 1.0, "green": 0.894, "blue": 0.902}}},
                                },
                            },
                        ],
                    },
                }
            }
        }
    ]

    # Replace plain text in R21..R01 Col 2 with real interactive dropdown chips
    for step_num in range(21, 0, -1):
        cell2 = rows[step_num]["tableCells"][2]
        p0 = next(pe for pe in cell2["content"] if "paragraph" in pe)
        cs, ce = p0["startIndex"], p0["endIndex"] - 1
        if ce > cs:
            reqs.append({"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce, "tabId": TAB_ID}}})
        reqs.append({
            "insertDropdown": {
                "dropdownDefinitionId": "kix.iam_diagram_choice",
                "selectedOptionId": OPT_ID_MAP[CANONICAL_MEDIA[step_num]],
                "location": {"index": cs, "tabId": TAB_ID},
            }
        })

    # Style Rule 60 table header Navy #1F3B8A + exact [34, 170, 119, 375] = 698pt widths
    for c_idx, w_pt in enumerate([34.0, 170.0, 119.0, 375.0]):
        reqs.append({
            "updateTableColumnProperties": {
                "tableStartLocation": {"index": tbl_start, "tabId": TAB_ID},
                "columnIndices": [c_idx],
                "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}},
                "fields": "width,widthType",
            }
        })
    reqs.append({
        "updateTableCellStyle": {
            "tableRange": {
                "tableCellLocation": {"tableStartLocation": {"index": tbl_start, "tabId": TAB_ID}, "rowIndex": 0, "columnIndex": 0},
                "rowSpan": 1,
                "columnSpan": 4,
            },
            "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": NAVY_RGB}}},
            "fields": "backgroundColor",
        }
    })
    return run_batch(reqs, "rule60_dropdowns")


def fix_all_tables(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])
    tbls = [el for el in content if "table" in el]
    print(f"Auditing & upgrading all {len(tbls)} tables in t.gxuw2zdfib3o...", flush=True)

    reqs = []
    fixed_widths = 0
    fixed_hdr_bg = 0
    fixed_hdr_txt = 0

    for t_idx, el in enumerate(tbls):
        t = el["table"]
        tbl_start = el["startIndex"]
        rows = t["tableRows"]
        nr = len(rows)
        nc = len(rows[0]["tableCells"])

        # 1. Width: ensure EVERY table spans 698.0pt full page width!
        cols = t.get("tableStyle", {}).get("tableColumnProperties", [])
        old_ws = [col.get("width", {}).get("magnitude", 0) or 0 for col in cols]
        wsum = sum(old_ws)
        if wsum < 695.0 or len(old_ws) != nc:
            if len(old_ws) == nc and wsum > 100:
                scale = 698.0 / wsum
                new_ws = [round(w * scale, 1) for w in old_ws]
                new_ws[-1] = round(698.0 - sum(new_ws[:-1]), 1)
            else:
                w_each = round(698.0 / nc, 1)
                new_ws = [w_each] * nc
                new_ws[-1] = round(698.0 - w_each * (nc - 1), 1)
            for c_i, w_pt in enumerate(new_ws):
                reqs.append({
                    "updateTableColumnProperties": {
                        "tableStartLocation": {"index": tbl_start, "tabId": TAB_ID},
                        "columnIndices": [c_i],
                        "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}},
                        "fields": "width,widthType",
                    }
                })
            fixed_widths += 1

        # 2. Clean cell padding (8pt L/R, 5pt T/B), MIDDLE vertical alignment, and crisp #CBD5E1 borders on ALL tables
        reqs.append({
            "updateTableCellStyle": {
                "tableRange": {
                    "tableCellLocation": {"tableStartLocation": {"index": tbl_start, "tabId": TAB_ID}, "rowIndex": 0, "columnIndex": 0},
                    "rowSpan": nr,
                    "columnSpan": nc,
                },
                "tableCellStyle": {
                    "paddingTop": {"magnitude": 5, "unit": "PT"},
                    "paddingBottom": {"magnitude": 5, "unit": "PT"},
                    "paddingLeft": {"magnitude": 8, "unit": "PT"},
                    "paddingRight": {"magnitude": 8, "unit": "PT"},
                    "contentAlignment": "MIDDLE",
                    "borderTop": CELL_BORDER,
                    "borderBottom": CELL_BORDER,
                    "borderLeft": CELL_BORDER,
                    "borderRight": CELL_BORDER,
                },
                "fields": "paddingTop,paddingBottom,paddingLeft,paddingRight,contentAlignment,borderTop,borderBottom,borderLeft,borderRight",
            }
        })

        # 3. Fix missing header background (5 tables in 1.2) + zebra rows
        r0_bg = rows[0]["tableCells"][0].get("tableCellStyle", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
        if not r0_bg:
            reqs.append({
                "updateTableCellStyle": {
                    "tableRange": {
                        "tableCellLocation": {"tableStartLocation": {"index": tbl_start, "tabId": TAB_ID}, "rowIndex": 0, "columnIndex": 0},
                        "rowSpan": 1,
                        "columnSpan": nc,
                    },
                    "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": SLATE_HDR}}},
                    "fields": "backgroundColor",
                }
            })
            for r_i in range(1, nr):
                bg = WHITE_RGB if r_i % 2 == 1 else ZEBRA_BG
                reqs.append({
                    "updateTableCellStyle": {
                        "tableRange": {
                            "tableCellLocation": {"tableStartLocation": {"index": tbl_start, "tabId": TAB_ID}, "rowIndex": r_i, "columnIndex": 0},
                            "rowSpan": 1,
                            "columnSpan": nc,
                        },
                        "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}},
                        "fields": "backgroundColor",
                    }
                })
            fixed_hdr_bg += 1

        # 4. Ensure Row 0 header text is ALWAYS Bold White 10pt (fixes 1.2, 1.3, and any black-on-dark headers!)
        r0_runs = [e.get("textRun", {}).get("textStyle", {}) for pe in rows[0]["tableCells"][0]["content"] if "paragraph" in pe for e in pe["paragraph"]["elements"] if e.get("textRun", {}).get("content", "").strip()]
        r0_white = bool(r0_runs and r0_runs[0].get("bold") and r0_runs[0].get("foregroundColor", {}).get("color", {}).get("rgbColor", {}).get("red", 0) > 0.9)
        if not r0_white:
            for cell in rows[0]["tableCells"]:
                for pe in cell["content"]:
                    if "paragraph" in pe and pe["endIndex"] - 1 > pe["startIndex"]:
                        reqs.append({
                            "updateTextStyle": {
                                "range": {"startIndex": pe["startIndex"], "endIndex": pe["endIndex"] - 1, "tabId": TAB_ID},
                                "textStyle": {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": WHITE_RGB}}},
                                "fields": "bold,fontSize,foregroundColor",
                            }
                        })
            fixed_hdr_txt += 1

        # Also fix Col 0 bold indigo on the 5 unstyled 1.2 tables
        if not r0_bg:
            for r_i in range(1, nr):
                for c_i, cell in enumerate(rows[r_i]["tableCells"]):
                    for pe in cell["content"]:
                        if "paragraph" in pe and pe["endIndex"] - 1 > pe["startIndex"]:
                            ts = (
                                {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}}
                                if c_i == 0
                                else {"bold": False, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}}
                            )
                            reqs.append({
                                "updateTextStyle": {
                                    "range": {"startIndex": pe["startIndex"], "endIndex": pe["endIndex"] - 1, "tabId": TAB_ID},
                                    "textStyle": ts,
                                    "fields": "bold,fontSize,foregroundColor",
                                }
                            })

    print(f"Prepared {len(reqs)} table polish requests (widths fixed={fixed_widths}, hdr_bg fixed={fixed_hdr_bg}, hdr_txt fixed={fixed_hdr_txt}).", flush=True)
    # Chunk into batches of 450 requests to stay well within Google Docs batch limits
    chunk_size = 450
    for start in range(0, len(reqs), chunk_size):
        ok = run_batch(reqs[start:start + chunk_size], f"all_tables_{start // chunk_size}")
        if not ok:
            sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-file", required=True)
    ap.add_argument("--skip-dropdowns", action="store_true")
    args = ap.parse_args()
    dp = Path(args.dump_file)

    # Run all-table polish FIRST (pure style requests, zero index shifts!)
    fix_all_tables(dp)
    # Then replace plain text in Rule 60 Col 2 with real interactive dropdown chips!
    if not args.skip_dropdowns:
        ok = fix_rule60_dropdowns(dp)
        if not ok:
            print("WARNING: createDropdownDefinition/insertDropdown rejected by Docs API — inspect stderr above.", file=sys.stderr)
            sys.exit(1)
    print("ALL TABLES & DROPDOWNS FIXED!", flush=True)


if __name__ == "__main__":
    main()
