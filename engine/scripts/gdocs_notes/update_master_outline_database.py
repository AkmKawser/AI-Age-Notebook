"""Update Master Outline (1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY, tab t.avot8g27g9t9)
with the complete Database Fundamentals & Scaling series (1.8.0–1.8.22):
  - Keeps 1.8.0 (0.0 Database - Overview) intact
  - Updates 1.8.1 to 0.1 DBMS Foundations...
  - Inserts rows 1.8.2–1.8.22 directly beneath 1.8.1 with clickable Doc links and 'Doc Created' status
"""

import json, subprocess, tempfile, os
from pathlib import Path

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

DB_FOLDER_URL = "https://drive.google.com/drive/folders/1lbW92UAHPUYrJmO79BK8Wd7snEHdah51"
FUND_FOLDER_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
LINK_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
BODY = {"red": 0.118, "green": 0.161, "blue": 0.231}
AMBER = {"red": 0.706, "green": 0.325, "blue": 0.035}


def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def batch(reqs: list) -> None:
    for i in range(0, len(reqs), 100):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(reqs[i:i + 100], f)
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


def find_row(data: dict, code: str) -> tuple[int, int, dict]:
    for el in data.get("content", []):
        tbl = el.get("table")
        if not tbl:
            continue
        for ri, row in enumerate(tbl.get("tableRows", [])):
            cells = [cell_text(c) for c in row.get("tableCells", [])]
            if cells and cells[0] == code:
                return el["startIndex"], ri, tbl
    raise RuntimeError(f"Row {code} not found")


def main() -> None:
    map_path = Path(__file__).resolve().parent / "database_docs_map.json"
    entries = json.loads(map_path.read_text(encoding="utf-8"))
    to_insert = [e for e in entries if e["code"] not in ("1.8.0", "1.8.1")]
    entry_01 = next(e for e in entries if e["code"] == "1.8.1")

    d0 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    t_start, ri_181, tbl0 = find_row(d0, "1.8.1")
    existing_codes = {cell_text(r["tableCells"][0]) for r in tbl0["tableRows"] if r.get("tableCells")}

    if "1.8.2" in existing_codes:
        print("Rows 1.8.2+ already exist; skipping insert.")
        return

    ins_reqs = [
        {"op": "raw", "raw_request": {"insertTableRow": {
            "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": ri_181, "columnIndex": 0},
            "insertBelow": True,
        }}}
        for _ in to_insert
    ]
    batch(ins_reqs)

    d1 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    _, ri_181, tbl1 = find_row(d1, "1.8.1")
    fill_reqs = []

    for offset in reversed(range(len(to_insert))):
        e = to_insert[offset]
        row = tbl1["tableRows"][ri_181 + 1 + offset]
        url = f"https://docs.google.com/document/d/{e['doc_id']}/edit?tab=t.0"
        vals = [e["code"], "1. Fundamentals", "Database", e["title"], "Doc Created"]
        links = [None, FUND_FOLDER_URL, DB_FOLDER_URL, url, None]
        for ci in reversed(range(5)):
            c_idx = row["tableCells"][ci]["content"][0]["startIndex"]
            txt = vals[ci]
            fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": TAB_ID}, "text": txt}}})
            if links[ci]:
                style = {"bold": False, "foregroundColor": {"color": {"rgbColor": LINK_BLUE}}, "link": {"url": links[ci]}, "underline": True}
                fields = "bold,foregroundColor,link,underline"
            elif ci == 4:
                style = {"bold": True, "foregroundColor": {"color": {"rgbColor": AMBER}}}
                fields = "bold,foregroundColor"
            else:
                style = {"bold": (ci == 0), "foregroundColor": {"color": {"rgbColor": BODY}}}
                fields = "bold,foregroundColor"
            fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": TAB_ID}, "textStyle": style, "fields": fields}}})

    row_181 = tbl1["tableRows"][ri_181]
    url_01 = f"https://docs.google.com/document/d/{entry_01['doc_id']}/edit?tab=t.0"
    updates_181 = [
        (4, "Doc Created", None, True, AMBER),
        (3, entry_01["title"], url_01, False, LINK_BLUE),
        (2, "Database", DB_FOLDER_URL, False, LINK_BLUE),
    ]
    for ci, new_txt, link_url, is_bold, fg in updates_181:
        cell = row_181["tableCells"][ci]
        cs = cell["content"][0]["startIndex"]
        ce = cell["content"][-1]["endIndex"] - 1
        if ce > cs:
            fill_reqs.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce, "tabId": TAB_ID}}}})
        fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cs, "tabId": TAB_ID}, "text": new_txt}}})
        if link_url:
            st = {"bold": False, "foregroundColor": {"color": {"rgbColor": fg}}, "link": {"url": link_url}, "underline": True}
            flds = "bold,foregroundColor,link,underline"
        else:
            st = {"bold": is_bold, "foregroundColor": {"color": {"rgbColor": fg}}}
            flds = "bold,foregroundColor"
        fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs, "endIndex": cs + u16len(new_txt), "tabId": TAB_ID}, "textStyle": st, "fields": flds}}})

    batch(fill_reqs)
    print("[DONE] Master Outline updated with Database 1.8.0–1.8.22!")


if __name__ == "__main__":
    main()
