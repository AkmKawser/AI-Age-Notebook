"""Insert the 7 Architecture Styles sub-subtopics (1.2.1.1–1.2.1.7) directly beneath row 1.2.1
in System Design — Master Outline & Document Directory (tab t.avot8g27g9t9).
"""

import json, subprocess, tempfile, os

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

LINK_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
BODY = {"red": 0.118, "green": 0.161, "blue": 0.231}
SLATE = {"red": 0.392, "green": 0.455, "blue": 0.545}
CONCEPT_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}

SUBTOPICS = [
    ("1.2.1.1", "Monolithic Architecture"),
    ("1.2.1.2", "Layered / 3-Tier Architecture"),
    ("1.2.1.3", "Microservices Architecture"),
    ("1.2.1.4", "Event-Driven Architecture (EDA)"),
    ("1.2.1.5", "Space-Based Architecture"),
    ("1.2.1.6", "Service-Based Architecture"),
    ("1.2.1.7", "Modular Monolith"),
]


def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def batch(reqs: list) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(reqs, f)
        tmp = f.name
    try:
        print(run(f'gdocs mutate batch {DOC_ID} --file "{tmp}" --tab {TAB_ID}'))
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def cell_info(cell: dict):
    txt, links = [], []
    for el in cell.get("content", []):
        p = el.get("paragraph")
        if p:
            for r in p.get("elements", []):
                tr = r.get("textRun")
                if tr:
                    txt.append(tr.get("content", ""))
                    u = tr.get("textStyle", {}).get("link", {}).get("url")
                    if u:
                        links.append(u)
    return "".join(txt).strip(), (links[0] if links else None)


def find_121(data: dict):
    for el in data.get("content", []):
        tbl = el.get("table")
        if not tbl:
            continue
        for ri, row in enumerate(tbl.get("tableRows", [])):
            cells = [cell_info(c) for c in row.get("tableCells", [])]
            if cells and cells[0][0] == "1.2.1":
                return el["startIndex"], ri, cells, tbl
    raise RuntimeError("Row 1.2.1 not found")


def main() -> None:
    d0 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    t_start, ri_121, c_121, tbl0 = find_121(d0)
    existing = {cell_info(r["tableCells"][0])[0] for r in tbl0["tableRows"] if r.get("tableCells")}
    if any(code in existing for code, _ in SUBTOPICS):
        print("Rows 1.2.1.x already exist; skipping.")
        return

    fund_url = c_121[1][1]
    sec_url = c_121[2][1]
    doc_url = c_121[3][1] or sec_url

    ins_reqs = [
        {"op": "raw", "raw_request": {"insertTableRow": {
            "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": ri_121, "columnIndex": 0},
            "insertBelow": True,
        }}}
        for _ in SUBTOPICS
    ]
    batch(ins_reqs)

    d1 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    _, ri_121, _, tbl1 = find_121(d1)
    fill_reqs = []
    for offset in reversed(range(len(SUBTOPICS))):
        code, title = SUBTOPICS[offset]
        row = tbl1["tableRows"][ri_121 + 1 + offset]
        vals = [code, "1. Fundamentals", "Software Architecture and Modeling", title, "Concept", "Planned"]
        links = [None, fund_url, sec_url, doc_url, None, None]
        for ci in reversed(range(6)):
            c_idx = row["tableCells"][ci]["content"][0]["startIndex"]
            txt = vals[ci]
            fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": TAB_ID}, "text": txt}}})
            if links[ci]:
                st = {"bold": False, "foregroundColor": {"color": {"rgbColor": LINK_BLUE}}, "link": {"url": links[ci]}, "underline": True}
                flds = "bold,foregroundColor,link,underline"
            elif ci == 4:
                st = {"bold": True, "foregroundColor": {"color": {"rgbColor": CONCEPT_BLUE}}}
                flds = "bold,foregroundColor"
            elif ci == 5:
                st = {"bold": True, "foregroundColor": {"color": {"rgbColor": SLATE}}}
                flds = "bold,foregroundColor"
            else:
                st = {"bold": (ci == 0), "foregroundColor": {"color": {"rgbColor": BODY}}}
                flds = "bold,foregroundColor"
            fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": TAB_ID}, "textStyle": st, "fields": flds}}})
    batch(fill_reqs)
    print(f"[DONE] Inserted {len(SUBTOPICS)} Architecture Styles sub-subtopics (1.2.1.1–1.2.1.7)!")


if __name__ == "__main__":
    main()
