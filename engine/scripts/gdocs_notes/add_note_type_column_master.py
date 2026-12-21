"""Add the 'Note Type' column (Col 4, right before Status) to the Master Outline index table
(1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY, tab t.avot8g27g9t9), classify EVERY row
into one of the 5 canonical Rule 108 values (Overview, Concept, Catalog, Case Study, Project),
and rebalance all 6 columns strictly to 648pt Landscape.
"""

import json, subprocess, tempfile, os

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

WIDTHS = [54, 92, 126, 226, 72, 78]  # Sum = 648pt

HDR_RGB = {"red": 0.2784, "green": 0.3294, "blue": 0.4118}
ZEBRA_RGB = {"red": 0.9490, "green": 0.9608, "blue": 0.9804}
WHITE = {"red": 1.0, "green": 1.0, "blue": 1.0}
CELL_BORDER = {"color": {"color": {"rgbColor": {"red": 0.7961, "green": 0.8353, "blue": 0.8824}}}, "width": {"magnitude": 0.5, "unit": "PT"}, "dashStyle": "SOLID"}

TYPE_COLORS = {
    "Overview":   {"red": 0.188, "green": 0.180, "blue": 0.510},  # Indigo
    "Concept":    {"red": 0.067, "green": 0.333, "blue": 0.800},  # Blue
    "Catalog":    {"red": 0.051, "green": 0.580, "blue": 0.533},  # Teal
    "Case Study": {"red": 0.706, "green": 0.325, "blue": 0.035},  # Amber
    "Project":    {"red": 0.518, "green": 0.173, "blue": 0.529},  # Purple
}

CATALOG_CODES = {
    "1.6.7", "1.5.2", "1.12.4", "1.18.8", "2.3.1", "2.5.1", "1.15.11",
    "1.19.1", "1.19.2", "1.19.3", "1.19.4", "1.19.5", "1.19.6", "1.19.7", "1.19.8", "1.19.9",
    "1.15.2", "1.18.7", "1.18.9", "1.18.10", "1.16",
    "1.2.1", "1.2.2", "1.17",
    "1.8.6", "1.8.17", "1.8.18",
}

def classify(code: str, part: str, sec: str, title: str) -> str:
    low_t = title.lower()
    low_p = part.lower()
    if "overview" in low_t and (code.endswith(".0") or title.startswith("0.0 ")):
        return "Overview"
    if code.startswith("2.8."):
        return "Case Study"
    if code.startswith("3.") or "project" in low_p:
        return "Project"
    if code in CATALOG_CODES:
        return "Catalog"
    if any(k in low_t for k in ("vs. gcp", "service map", "stack selection", "dialect map", "practical sql lab")):
        return "Catalog"
    return "Concept"

def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout

def batch(reqs: list) -> None:
    for i in range(0, len(reqs), 120):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(reqs[i:i + 120], f)
            tmp = f.name
        try:
            print(run(f'gdocs mutate batch {DOC_ID} --file "{tmp}" --tab {TAB_ID}'))
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)

def cell_text(cell: dict) -> str:
    return "".join(
        r.get("textRun", {}).get("content", "")
        for el in cell.get("content", [])
        if el.get("paragraph")
        for r in el["paragraph"].get("elements", [])
    ).strip()

def find_main_table(data: dict):
    for el in data.get("content", []):
        tbl = el.get("table")
        if not tbl:
            continue
        rows = tbl.get("tableRows", [])
        if rows and len(rows[0].get("tableCells", [])) >= 5 and len(rows) > 100:
            return el["startIndex"], tbl
    raise RuntimeError("Main Master Outline table not found")

def main() -> None:
    d0 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    t_start, tbl0 = find_main_table(d0)
    hdr0 = [cell_text(c) for c in tbl0["tableRows"][0]["tableCells"]]
    print("Current header:", hdr0, "rows:", len(tbl0["tableRows"]))
    if "Note Type" in hdr0:
        print("Column 'Note Type' already exists; skipping insert.")
        return

    # Pass 1: Insert column right before Status (insertLeft on Col 4)
    batch([{"op": "raw", "raw_request": {"insertTableColumn": {
        "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": 0, "columnIndex": 4},
        "insertRight": False,
    }}}])

    # Pass 2: Live read (Rule 50) -> populate Col 4 + rebalance all 6 cols to 648pt
    d1 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    t_start, tbl1 = find_main_table(d1)
    rows = tbl1["tableRows"]

    reqs = []
    for ci, w_pt in enumerate(WIDTHS):
        reqs.append({"op": "raw", "raw_request": {"updateTableColumnProperties": {
            "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
            "columnIndices": [ci],
            "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}},
            "fields": "width,widthType",
        }}})

    reqs.append({"op": "raw", "raw_request": {"updateTableCellStyle": {
        "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
        "tableCellStyle": {"contentAlignment": "MIDDLE", "borderTop": CELL_BORDER, "borderBottom": CELL_BORDER, "borderLeft": CELL_BORDER, "borderRight": CELL_BORDER},
        "fields": "contentAlignment,borderTop,borderBottom,borderLeft,borderRight",
    }}})

    counts = {}
    for ri in reversed(range(len(rows))):
        cell = rows[ri]["tableCells"][4]
        c_idx = cell["content"][0]["startIndex"]
        bg = HDR_RGB if ri == 0 else (ZEBRA_RGB if ri % 2 == 0 else WHITE)
        reqs.append({"op": "raw", "raw_request": {"updateTableCellStyle": {
            "tableRange": {"tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": ri, "columnIndex": 4}, "rowSpan": 1, "columnSpan": 1},
            "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}},
            "fields": "backgroundColor",
        }}})
        if ri == 0:
            txt = "Note Type"
            fg = WHITE
        else:
            code = cell_text(rows[ri]["tableCells"][0])
            part = cell_text(rows[ri]["tableCells"][1])
            sec = cell_text(rows[ri]["tableCells"][2])
            title = cell_text(rows[ri]["tableCells"][3])
            txt = classify(code, part, sec, title)
            counts[txt] = counts.get(txt, 0) + 1
            fg = TYPE_COLORS[txt]
        reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": TAB_ID}, "text": txt}}})
        reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {
            "range": {"startIndex": c_idx, "endIndex": c_idx + len(txt), "tabId": TAB_ID},
            "textStyle": {"fontSize": {"magnitude": 9.0, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": True, "foregroundColor": {"color": {"rgbColor": fg}}},
            "fields": "fontSize,weightedFontFamily,bold,foregroundColor",
        }}})

    batch(reqs)
    print(f"[DONE] Added 'Note Type' column and classified {sum(counts.values())} rows: {counts}")


if __name__ == "__main__":
    main()
