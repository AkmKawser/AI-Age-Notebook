"""Migrate Master Index Google Doc -> Colorful, Formula-Driven Native Google Sheet.

Creates 6 clean tabs inside spreadsheet 1xuh09LYh2aAujbwUbKl9THtWlonRdUy7eJOEFJuChrk:
  0. Dashboard       (live KPI formulas, Pillar summary table, Drive folders, Deferred notice)
  1. Fundamentals    (227 rows, 7 wide cols, clickable HYPERLINKs, colors, filters, dropdowns)
  2. HLD             (86 rows, 7 wide cols, clickable HYPERLINKs, colors, filters, dropdowns)
  3. Projects        (1 row, 7 wide cols, clickable HYPERLINKs, colors, filters, dropdowns)
  4. Source Links    (courses & book references with clickable URLs)
  5. Case Studies    (46+ interview problems, category headers, Done/Planned coloring)
"""
import json
import subprocess
from pathlib import Path

SHEET_ID = "1xuh09LYh2aAujbwUbKl9THtWlonRdUy7eJOEFJuChrk"
STATE = Path("engine/state")

def run_cli(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        print("CMD FAILED:", cmd)
        print("STDOUT:", res.stdout[:600])
        print("STDERR:", res.stderr[:600])
        raise RuntimeError(f"CLI failed ({res.returncode}): {cmd}")
    return res.stdout

def cell_to_val(cell, as_hyperlink=True):
    """Extract cell text, converting the first hyperlink to =HYPERLINK("url","text") if requested."""
    parts = []
    first_url = ""
    for p in cell.get("content", []):
        for el in p.get("paragraph", {}).get("elements", []):
            tr = el.get("textRun", {})
            txt = tr.get("content", "")
            u = tr.get("textStyle", {}).get("link", {}).get("url", "")
            if u and not first_url:
                first_url = u
            parts.append(txt)
    full = "".join(parts).strip().replace("\n", " ")
    if as_hyperlink and first_url and full:
        esc_u = first_url.replace('"', '""')
        esc_t = full.replace('"', '""')
        return f'=HYPERLINK("{esc_u}","{esc_t}")'
    return full

def rgb(hx):
    hx = hx.lstrip("#")
    return {
        "red": int(hx[0:2], 16) / 255.0,
        "green": int(hx[2:4], 16) / 255.0,
        "blue": int(hx[4:6], 16) / 255.0,
    }

def load_tables(fname):
    b = json.loads((STATE / fname).read_text(encoding="utf-8-sig"))
    content = b.get("content", b.get("body", {}).get("content", []))
    return [el["table"] for el in content if "table" in el]

def main():
    outline_tbl = load_tables("_mig_outline.json")[2]
    fund_rows, hld_rows, proj_rows = [], [], []
    all_raw = outline_tbl["tableRows"][1:]
    print(f"Total outline data rows parsed: {len(all_raw)}")
    for idx, r in enumerate(all_raw):
        cells = r["tableCells"]
        row_vals = [
            cell_to_val(cells[0], as_hyperlink=True),
            cell_to_val(cells[1], as_hyperlink=True),
            cell_to_val(cells[2], as_hyperlink=False),
            cell_to_val(cells[3], as_hyperlink=False),
            cell_to_val(cells[4], as_hyperlink=False),
            cell_to_val(cells[5], as_hyperlink=False),
            cell_to_val(cells[6], as_hyperlink=False),
        ]
        if idx < 227:
            fund_rows.append(row_vals)
        elif idx < 313:
            hld_rows.append(row_vals)
        else:
            proj_rows.append(row_vals)
    print(f"Split -> Fundamentals: {len(fund_rows)}, HLD: {len(hld_rows)}, Projects: {len(proj_rows)}")

    src_tbls = load_tables("_mig_sources.json")
    src_header = [cell_to_val(c, as_hyperlink=False) for c in src_tbls[0]["tableRows"][0]["tableCells"]]
    src_rows = [
        [cell_to_val(c, as_hyperlink=(ci in (1, 2))) for ci, c in enumerate(r["tableCells"])]
        for r in src_tbls[0]["tableRows"][1:]
    ]
    print(f"Source Links: {len(src_rows)} rows, cols={len(src_header)}")

    case_tbls = load_tables("_mig_cases.json")
    case_header = [cell_to_val(c, as_hyperlink=False) for c in case_tbls[0]["tableRows"][0]["tableCells"]]
    case_rows = [
        [cell_to_val(c, as_hyperlink=(ci == 2)) for ci, c in enumerate(r["tableCells"])]
        for r in case_tbls[0]["tableRows"][1:]
    ]
    print(f"Case Studies: {len(case_rows)} rows, cols={len(case_header)}")

    run_cli(f'gsheets mutate rename-sheet {SHEET_ID} --sheet-id 0 --title "Dashboard"')
    tab_specs = [
        ("1. Fundamentals", "#1D4ED8"),
        ("2. HLD", "#6D28D9"),
        ("4. Projects", "#0F766E"),
        ("Source Links", "#B45309"),
        ("Case Studies", "#BE123C"),
    ]
    for title, _ in tab_specs:
        run_cli(f'gsheets mutate add-sheet {SHEET_ID} --title "{title}"')

    info = json.loads(run_cli(f'gsheets readonly list-sheets {SHEET_ID} --json'))
    sids = {}
    items = info.get("sheets", info) if isinstance(info, dict) else info
    for it in items:
        props = it.get("properties", it)
        sids[props.get("title")] = props.get("sheetId")
    print("Sheet IDs:", sids)

    outline_hdr = ["Sub-Topic", "Sub-Sub-Topic", "Note Type", "Status", "Added On", "System Design?", "Standards Sync"]

    dash_data = [
        ["SYSTEM DESIGN — MASTER OUTLINE & DOCUMENT DIRECTORY", "", "", "", "", "", ""],
        ["Live Cloud Dashboard  ·  Google Sheets is the Single Source of Truth  ·  Auto-Updates When You Edit Any Row", "", "", "", "", "", ""],
        ["", "", "", "", "", "", ""],
        ["TOTAL TOPICS", "WRITTEN", "PLANNED", "SYNCED (LATEST STD)", "NEEDS UPDATE", "PROGRESS %", "DEFERRED TRACKS"],
        [
            "=SUM(B9:B11)",
            "=SUM(C9:C11)",
            "=SUM(D9:D11)",
            "=SUM(E9:E11)",
            "=SUM(F9:F11)",
            "=IF(A5>0, B5/A5, 0)",
            "AI · ML · LLD · Mobile",
        ],
        ["", "", "", "", "", "", ""],
        ["PILLAR BREAKDOWN (LIVE FORMULAS)", "", "", "", "", "", ""],
        ["Pillar / Tab", "Total", "Written", "Planned", "Synced", "Needs Update", "Drive Folder"],
        [
            "1. Fundamentals",
            "=COUNTA('1. Fundamentals'!B2:B500)",
            "=COUNTIF('1. Fundamentals'!D2:D500,\"Written\")",
            "=COUNTIF('1. Fundamentals'!D2:D500,\"Planned\")",
            "=COUNTIF('1. Fundamentals'!G2:G500,\"Synced\")",
            "=COUNTIF('1. Fundamentals'!G2:G500,\"Needs Update\")",
            '=HYPERLINK("https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx","Open Folder ↗")',
        ],
        [
            "2. High-Level Design (HLD)",
            "=COUNTA('2. HLD'!B2:B500)",
            "=COUNTIF('2. HLD'!D2:D500,\"Written\")",
            "=COUNTIF('2. HLD'!D2:D500,\"Planned\")",
            "=COUNTIF('2. HLD'!G2:G500,\"Synced\")",
            "=COUNTIF('2. HLD'!G2:G500,\"Needs Update\")",
            '=HYPERLINK("https://drive.google.com/drive/folders/1XPcF27WhZi1ICS4LjfC0CrJURQdPYAeq","Open Folder ↗")',
        ],
        [
            "4. Real-World Projects",
            "=COUNTA('4. Projects'!B2:B500)",
            "=COUNTIF('4. Projects'!D2:D500,\"Written\")",
            "=COUNTIF('4. Projects'!D2:D500,\"Planned\")",
            "=COUNTIF('4. Projects'!G2:G500,\"Synced\")",
            "=COUNTIF('4. Projects'!G2:G500,\"Needs Update\")",
            '=HYPERLINK("https://drive.google.com/drive/folders/1smzvfLnXhZn5iasg7U_yMVq8ZPX4-Do3","Open Folder ↗")',
        ],
        [
            "TOTAL",
            "=SUM(B9:B11)",
            "=SUM(C9:C11)",
            "=SUM(D9:D11)",
            "=SUM(E9:E11)",
            "=SUM(F9:F11)",
            "",
        ],
        ["", "", "", "", "", "", ""],
        ["DEFERRED TRACKS (NOT STARTED YET)", "", "", "", "", "", ""],
        ["AI System Design  ·  ML System Design  ·  Low-Level Design (LLD)  ·  Mobile System Design — will be added later as separate tabs.", "", "", "", "", "", ""],
        ["", "", "", "", "", "", ""],
        ["ACTIVE STANDARDS (GOLD STANDARD SAMPLES)", "", "", "", "", "", ""],
        ["Note Standard (9-Section)", '=HYPERLINK("https://docs.google.com/document/d/1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI/edit","ACID Transactions — 9-Section Note ↗")', "", "Slide Standard (Zero-GIF)", '=HYPERLINK("https://docs.google.com/presentation/d/1dHz1ugS-pgINOxOJ-GozZYmcGmbDXosfiX0grIR1BBs/present","ACID Transactions — 26-Slide Deck ↗")', "", ""],
    ]

    batch_ops = [
        {"op": "write", "range": "'Dashboard'!A1", "data": dash_data},
        {"op": "write", "range": "'1. Fundamentals'!A1", "data": [outline_hdr] + fund_rows},
        {"op": "write", "range": "'2. HLD'!A1", "data": [outline_hdr] + hld_rows},
        {"op": "write", "range": "'4. Projects'!A1", "data": [outline_hdr] + proj_rows},
        {"op": "write", "range": "'Source Links'!A1", "data": [src_header] + src_rows},
        {"op": "write", "range": "'Case Studies'!A1", "data": [case_header] + case_rows},
    ]
    ops_path = STATE / "_sheet_values.json"
    ops_path.write_text(json.dumps(batch_ops, ensure_ascii=False), encoding="utf-8")
    print("Uploading all values via gsheets mutate batch...")
    run_cli(f'gsheets mutate batch {SHEET_ID} -f "{ops_path}"')

    reqs = []

    def grid(sid, r0, r1, c0, c1):
        return {"sheetId": sid, "startRowIndex": r0, "endRowIndex": r1, "startColumnIndex": c0, "endColumnIndex": c1}

    def fmt_cell(sid, r0, r1, c0, c1, bg=None, fg=None, bold=None, italic=None, fs=None, align=None, valign="MIDDLE", wrap="WRAP", num_fmt=None):
        cell_fmt = {"verticalAlignment": valign, "wrapStrategy": wrap}
        fields = ["userEnteredFormat.verticalAlignment", "userEnteredFormat.wrapStrategy"]
        if bg:
            cell_fmt["backgroundColor"] = rgb(bg); fields.append("userEnteredFormat.backgroundColor")
        tf = {"fontFamily": "Roboto"}
        if fg: tf["foregroundColor"] = rgb(fg)
        if bold is not None: tf["bold"] = bold
        if italic is not None: tf["italic"] = italic
        if fs is not None: tf["fontSize"] = fs
        cell_fmt["textFormat"] = tf; fields.append("userEnteredFormat.textFormat")
        if align:
            cell_fmt["horizontalAlignment"] = align; fields.append("userEnteredFormat.horizontalAlignment")
        if num_fmt:
            cell_fmt["numberFormat"] = num_fmt; fields.append("userEnteredFormat.numberFormat")
        reqs.append({"repeatCell": {"range": grid(sid, r0, r1, c0, c1), "cell": {"userEnteredFormat": cell_fmt}, "fields": ",".join(fields)}})

    def col_w(sid, c, px):
        reqs.append({"updateDimensionProperties": {"range": {"sheetId": sid, "dimension": "COLUMNS", "startIndex": c, "endIndex": c+1}, "properties": {"pixelSize": px}, "fields": "pixelSize"}})

    def row_h(sid, r0, r1, px):
        reqs.append({"updateDimensionProperties": {"range": {"sheetId": sid, "dimension": "ROWS", "startIndex": r0, "endIndex": r1}, "properties": {"pixelSize": px}, "fields": "pixelSize"}})

    def merge(sid, r0, r1, c0, c1):
        reqs.append({"mergeCells": {"range": grid(sid, r0, r1, c0, c1), "mergeType": "MERGE_ALL"}})

    def borders(sid, r0, r1, c0, c1, col="#CBD5E1"):
        b = {"style": "SOLID", "color": rgb(col)}
        reqs.append({"updateBorders": {"range": grid(sid, r0, r1, c0, c1), "top": b, "bottom": b, "left": b, "right": b, "innerHorizontal": b, "innerVertical": b}})

    def tab_color(sid, hx):
        reqs.append({"updateSheetProperties": {"properties": {"sheetId": sid, "tabColor": rgb(hx)}, "fields": "tabColor"}})

    def cond_eq(sid, r0, r1, c0, c1, val, bg, fg, bold=True):
        reqs.append({"addConditionalFormatRule": {"rule": {
            "ranges": [grid(sid, r0, r1, c0, c1)],
            "booleanRule": {
                "condition": {"type": "TEXT_EQ", "values": [{"userEnteredValue": val}]},
                "format": {"backgroundColor": rgb(bg), "textFormat": {"foregroundColor": rgb(fg), "bold": bold}},
            },
        }, "index": 0}})

    tab_color(sids["Dashboard"], "#0F172A")
    for title, hx in tab_specs:
        tab_color(sids[title], hx)

    d = sids["Dashboard"]
    merge(d, 0, 1, 0, 7); fmt_cell(d, 0, 1, 0, 7, bg="#0F172A", fg="#FFFFFF", bold=True, fs=16, align="CENTER")
    merge(d, 1, 2, 0, 7); fmt_cell(d, 1, 2, 0, 7, bg="#1E293B", fg="#FDE047", bold=True, fs=10, align="CENTER")
    row_h(d, 0, 1, 44); row_h(d, 1, 2, 26); row_h(d, 3, 4, 28); row_h(d, 4, 5, 44)
    kpi_colors = [("#0F172A", "#E2E8F0"), ("#0F766E", "#CCFBF1"), ("#475569", "#F1F5F9"),
                  ("#15803D", "#DCFCE7"), ("#B91C1C", "#FEE2E2"), ("#3730A3", "#EEF2FF"), ("#B45309", "#FEF3C7")]
    for ci, (hbg, vbg) in enumerate(kpi_colors):
        fmt_cell(d, 3, 4, ci, ci+1, bg=hbg, fg="#FFFFFF", bold=True, fs=9, align="CENTER")
        fmt_cell(d, 4, 5, ci, ci+1, bg=vbg, fg=hbg, bold=True, fs=(10 if ci == 6 else 18), align="CENTER",
                 num_fmt=({"type": "PERCENT", "pattern": "0.0%"} if ci == 5 else None))
    borders(d, 3, 5, 0, 7, "#94A3B8")
    merge(d, 6, 7, 0, 7); fmt_cell(d, 6, 7, 0, 7, bg="#EEF2FF", fg="#3730A3", bold=True, fs=11, align="LEFT")
    fmt_cell(d, 7, 8, 0, 7, bg="#0F172A", fg="#FFFFFF", bold=True, fs=10, align="CENTER")
    for r in (8, 9, 10):
        fmt_cell(d, r, r+1, 0, 7, bg=("#FFFFFF" if r % 2 == 0 else "#F8FAFC"), fg="#1E293B", bold=False, fs=10, align="CENTER")
        fmt_cell(d, r, r+1, 0, 1, bg=("#FFFFFF" if r % 2 == 0 else "#F8FAFC"), fg="#0F172A", bold=True, fs=10, align="LEFT")
    fmt_cell(d, 11, 12, 0, 7, bg="#E2E8F0", fg="#0F172A", bold=True, fs=10, align="CENTER")
    fmt_cell(d, 11, 12, 0, 1, bg="#E2E8F0", fg="#0F172A", bold=True, fs=10, align="LEFT")
    borders(d, 7, 12, 0, 7, "#94A3B8")
    merge(d, 13, 14, 0, 7); fmt_cell(d, 13, 14, 0, 7, bg="#FEF3C7", fg="#92400E", bold=True, fs=10, align="LEFT")
    merge(d, 14, 15, 0, 7); fmt_cell(d, 14, 15, 0, 7, bg="#FFFBEB", fg="#78350F", italic=True, fs=9.5, align="LEFT")
    borders(d, 13, 15, 0, 7, "#F59E0B")
    merge(d, 16, 17, 0, 7); fmt_cell(d, 16, 17, 0, 7, bg="#CCFBF1", fg="#0F766E", bold=True, fs=10, align="LEFT")
    fmt_cell(d, 17, 18, 0, 1, bg="#F8FAFC", fg="#0F172A", bold=True, fs=9.5, align="LEFT")
    merge(d, 17, 18, 1, 3); fmt_cell(d, 17, 18, 1, 3, bg="#FFFFFF", fg="#1D4ED8", bold=True, fs=9.5, align="LEFT")
    fmt_cell(d, 17, 18, 3, 4, bg="#F8FAFC", fg="#0F172A", bold=True, fs=9.5, align="LEFT")
    merge(d, 17, 18, 4, 7); fmt_cell(d, 17, 18, 4, 7, bg="#FFFFFF", fg="#1D4ED8", bold=True, fs=9.5, align="LEFT")
    borders(d, 16, 18, 0, 7, "#0F766E")
    for ci, px in enumerate([210, 120, 120, 145, 130, 120, 150]):
        col_w(d, ci, px)

    for title, nrows, hdr_hex in [
        ("1. Fundamentals", len(fund_rows) + 1, "#1D4ED8"),
        ("2. HLD", len(hld_rows) + 1, "#6D28D9"),
        ("4. Projects", len(proj_rows) + 1, "#0F766E"),
    ]:
        sid = sids[title]
        fmt_cell(sid, 0, 1, 0, 7, bg=hdr_hex, fg="#FFFFFF", bold=True, fs=9.5, align="CENTER")
        row_h(sid, 0, 1, 32)
        fmt_cell(sid, 1, nrows, 0, 7, bg="#FFFFFF", fg="#1E293B", fs=9, align="LEFT")
        fmt_cell(sid, 1, nrows, 2, 7, bg="#FFFFFF", fg="#1E293B", fs=9, align="CENTER")
        for ci, px in enumerate([200, 390, 95, 95, 130, 105, 125]):
            col_w(sid, ci, px)
        borders(sid, 0, nrows, 0, 7, "#CBD5E1")
        reqs.append({"updateSheetProperties": {"properties": {"sheetId": sid, "gridProperties": {"frozenRowCount": 1}}, "fields": "gridProperties.frozenRowCount"}})
        reqs.append({"setBasicFilter": {"filter": {"range": grid(sid, 0, nrows, 0, 7)}}})
        cond_eq(sid, 1, nrows, 6, 7, "Synced", "#DCFCE7", "#15803D", True)
        cond_eq(sid, 1, nrows, 6, 7, "Needs Update", "#FEE2E2", "#B91C1C", True)
        cond_eq(sid, 1, nrows, 3, 4, "Written", "#CCFBF1", "#0F766E", True)
        cond_eq(sid, 1, nrows, 3, 4, "Planned", "#F1F5F9", "#475569", False)
        cond_eq(sid, 1, nrows, 5, 6, "Yes", "#DBEAFE", "#1D4ED8", True)
        for col_i, vals in [(3, ["Written", "Doc Created", "Planned"]), (5, ["Yes", "No"]), (6, ["Synced", "Needs Update", "—"])]:
            reqs.append({"setDataValidation": {
                "range": grid(sid, 1, nrows, col_i, col_i+1),
                "rule": {"condition": {"type": "ONE_OF_LIST", "values": [{"userEnteredValue": v} for v in vals]}, "showCustomUi": True, "strict": False},
            }})
        reqs.append({"addBanding": {"bandedRange": {
            "range": grid(sid, 0, nrows, 0, 7),
            "rowProperties": {"headerColor": rgb(hdr_hex), "firstBandColor": rgb("#FFFFFF"), "secondBandColor": rgb("#F8FAFC")},
        }}})

    ss = sids["Source Links"]
    sr_n = len(src_rows) + 1
    fmt_cell(ss, 0, 1, 0, len(src_header), bg="#B45309", fg="#FFFFFF", bold=True, fs=9.5, align="CENTER")
    fmt_cell(ss, 1, sr_n, 0, len(src_header), bg="#FFFFFF", fg="#1E293B", fs=9, align="LEFT")
    borders(ss, 0, sr_n, 0, len(src_header), "#CBD5E1")
    for ci, px in enumerate([160, 290, 260, 320]):
        if ci < len(src_header): col_w(ss, ci, px)
    reqs.append({"updateSheetProperties": {"properties": {"sheetId": ss, "gridProperties": {"frozenRowCount": 1}}, "fields": "gridProperties.frozenRowCount"}})

    cs = sids["Case Studies"]
    cr_n = len(case_rows) + 1
    fmt_cell(cs, 0, 1, 0, len(case_header), bg="#BE123C", fg="#FFFFFF", bold=True, fs=9.5, align="CENTER")
    fmt_cell(cs, 1, cr_n, 0, len(case_header), bg="#FFFFFF", fg="#1E293B", fs=9, align="LEFT")
    borders(cs, 0, cr_n, 0, len(case_header), "#CBD5E1")
    for ci, px in enumerate([50, 55, 290, 65, 65, 65, 90, 230, 125]):
        if ci < len(case_header): col_w(cs, ci, px)
    reqs.append({"updateSheetProperties": {"properties": {"sheetId": cs, "gridProperties": {"frozenRowCount": 1}}, "fields": "gridProperties.frozenRowCount"}})
    cond_eq(cs, 1, cr_n, 6, 7, "Done", "#DCFCE7", "#15803D", True)
    cond_eq(cs, 1, cr_n, 6, 7, "Planned", "#F1F5F9", "#475569", False)

    raw_path = STATE / "_sheet_format.json"
    raw_path.write_text(json.dumps({"requests": reqs}, ensure_ascii=False), encoding="utf-8")
    print(f"Applying {len(reqs)} executive formatting requests via raw-batch...")
    run_cli(f'gsheets mutate raw-batch {SHEET_ID} -f "{raw_path}"')
    print(f"DONE! URL: https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit")

if __name__ == "__main__":
    main()
