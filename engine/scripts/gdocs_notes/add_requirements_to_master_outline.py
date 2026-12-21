"""Insert rows 1.6.0-1.6.6 directly beneath row 1.6 in System Design — Master Outline & Document Directory
with clickable Google Doc hyperlinks and bold green 'Written' status.
"""

import json, subprocess, tempfile, os
from pathlib import Path

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

GREEN = {"red": 0.086, "green": 0.639, "blue": 0.290}
LINK_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
BODY = {"red": 0.118, "green": 0.161, "blue": 0.231}


def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout


def batch(reqs: list) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(reqs, f)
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


def find_16(data: dict) -> tuple[int, int, dict]:
    for el in data.get("content", []):
        tbl = el.get("table")
        if not tbl:
            continue
        for ri, row in enumerate(tbl.get("tableRows", [])):
            cells = [cell_text(c) for c in row.get("tableCells", [])]
            if cells and cells[0] == "1.6":
                return el["startIndex"], ri, tbl
    raise RuntimeError("Row 1.6 not found in Master Outline")


def main() -> None:
    map_path = Path(__file__).resolve().parent / "requirements_docs_map.json"
    entries = json.loads(map_path.read_text(encoding="utf-8"))

    # Pass 1: check if 1.6.0 already exists (idempotency guard)
    d0 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    t_start, ri_16, tbl0 = find_16(d0)
    existing_codes = {
        cell_text(r["tableCells"][0])
        for r in tbl0.get("tableRows", [])
        if r.get("tableCells")
    }
    if any(e["code"] in existing_codes for e in entries):
        print("Rows 1.6.x already exist; skipping insert.")
        return

    # Insert 7 rows right below row 1.6
    ins_reqs = [
        {"op": "raw", "raw_request": {"insertTableRow": {
            "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": ri_16, "columnIndex": 0},
            "insertBelow": True,
        }}}
        for _ in entries
    ]
    batch(ins_reqs)

    # Pass 2: live read (Rule 50) and populate rows ri_16+1 .. ri_16+7 in reverse order
    d1 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    _, ri_16, tbl1 = find_16(d1)
    fill_reqs = []
    for offset in reversed(range(len(entries))):
        e = entries[offset]
        row = tbl1["tableRows"][ri_16 + 1 + offset]
        url = f"https://docs.google.com/document/d/{e['doc_id']}/edit?tab=t.0"
        vals = [e["code"], "1. Fundamentals", "System Requirements", e["title"], "Written"]
        for ci in reversed(range(5)):
            c_idx = row["tableCells"][ci]["content"][0]["startIndex"]
            txt = vals[ci]
            fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": TAB_ID}, "text": txt}}})
            if ci == 3:
                style = {"bold": False, "foregroundColor": {"color": {"rgbColor": LINK_BLUE}}, "link": {"url": url}, "underline": True}
                fields = "bold,foregroundColor,link,underline"
            elif ci == 4:
                style = {"bold": True, "foregroundColor": {"color": {"rgbColor": GREEN}}}
                fields = "bold,foregroundColor"
            else:
                style = {"bold": (ci == 0), "foregroundColor": {"color": {"rgbColor": BODY}}}
                fields = "bold,foregroundColor"
            fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + len(txt), "tabId": TAB_ID}, "textStyle": style, "fields": fields}}})
    batch(fill_reqs)
    print(f"[DONE] Inserted {len(entries)} rows (1.6.0–1.6.6) into Master Outline!")


if __name__ == "__main__":
    main()
