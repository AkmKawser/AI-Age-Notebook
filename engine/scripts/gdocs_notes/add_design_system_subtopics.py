"""Insert the 5 Design System [Front End] sub-subtopics (1.10.1–1.10.5) from the restored
Archived/0.FUNDAMENTALS/Design System [Front End]/Outline.md directly beneath row 1.10
in System Design — Master Outline & Document Directory (tab t.avot8g27g9t9).
"""

import json, subprocess, tempfile, os

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

LINK_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
BODY = {"red": 0.118, "green": 0.161, "blue": 0.231}
SLATE = {"red": 0.392, "green": 0.455, "blue": 0.545}
CONCEPT_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
CATALOG_TEAL = {"red": 0.051, "green": 0.580, "blue": 0.533}
OVERVIEW_INDIGO = {"red": 0.188, "green": 0.180, "blue": 0.510}

SUBTOPICS = [
    ("1.10.1", "0.1 Design Tokens & Visual Primitives (Taxonomy, WCAG Contrast, Style Dictionary, CSS Vars)", "Concept"),
    ("1.10.2", "0.2 Component Architecture & Composition (Atomic Design, Props API, Headless, Compound)", "Concept"),
    ("1.10.3", "0.3 State Management & Data Flow (Local, Global Client & Server State / TanStack Query)", "Concept"),
    ("1.10.4", "0.4 Accessibility (a11y) & Usability Engineering (WCAG 2.1/2.2, ARIA, Focus, Screen Readers)", "Concept"),
    ("1.10.5", "0.5 Packaging, Governance & Tooling (Storybook, Chromatic, Turborepo, Bundling, SemVer)", "Catalog"),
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


def find_110(data: dict):
    for el in data.get("content", []):
        tbl = el.get("table")
        if not tbl:
            continue
        for ri, row in enumerate(tbl.get("tableRows", [])):
            cells = [cell_info(c) for c in row.get("tableCells", [])]
            if cells and cells[0][0] == "1.10":
                return el["startIndex"], ri, cells, tbl
    raise RuntimeError("Row 1.10 not found")


def main() -> None:
    d0 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    t_start, ri_110, c_110, tbl0 = find_110(d0)
    existing = {cell_info(r["tableCells"][0])[0] for r in tbl0["tableRows"] if r.get("tableCells")}
    if any(code in existing for code, *_ in SUBTOPICS):
        print("Rows 1.10.x already exist; skipping.")
        return

    fund_url = c_110[1][1]
    doc_url = c_110[2][1]

    ins_reqs = [
        {"op": "raw", "raw_request": {"insertTableRow": {
            "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": ri_110, "columnIndex": 0},
            "insertBelow": True,
        }}}
        for _ in SUBTOPICS
    ]
    batch(ins_reqs)

    d1 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    _, ri_110, _, tbl1 = find_110(d1)
    fill_reqs = []

    for offset in reversed(range(len(SUBTOPICS))):
        code, title, ntype = SUBTOPICS[offset]
        row = tbl1["tableRows"][ri_110 + 1 + offset]
        vals = [code, "1. Fundamentals", "Frontend & Design System Fundamentals", title, ntype, "Planned"]
        links = [None, fund_url, doc_url, doc_url, None, None]
        for ci in reversed(range(6)):
            c_idx = row["tableCells"][ci]["content"][0]["startIndex"]
            txt = vals[ci]
            fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": TAB_ID}, "text": txt}}})
            if links[ci]:
                st = {"bold": False, "foregroundColor": {"color": {"rgbColor": LINK_BLUE}}, "link": {"url": links[ci]}, "underline": True}
                flds = "bold,foregroundColor,link,underline"
            elif ci == 4:
                fg = CATALOG_TEAL if ntype == "Catalog" else CONCEPT_BLUE
                st = {"bold": True, "foregroundColor": {"color": {"rgbColor": fg}}}
                flds = "bold,foregroundColor"
            elif ci == 5:
                st = {"bold": True, "foregroundColor": {"color": {"rgbColor": SLATE}}}
                flds = "bold,foregroundColor"
            else:
                st = {"bold": (ci == 0), "foregroundColor": {"color": {"rgbColor": BODY}}}
                flds = "bold,foregroundColor"
            fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": TAB_ID}, "textStyle": st, "fields": flds}}})

    # Update row 1.10 Note Type -> Overview (since it is now the parent landing row)
    nt_cell = tbl1["tableRows"][ri_110]["tableCells"][4]
    cs = nt_cell["content"][0]["startIndex"]
    ce = nt_cell["content"][-1]["endIndex"] - 1
    if ce > cs:
        fill_reqs.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce, "tabId": TAB_ID}}}})
    fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cs, "tabId": TAB_ID}, "text": "Overview"}}})
    fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs, "endIndex": cs + len("Overview"), "tabId": TAB_ID}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": OVERVIEW_INDIGO}}}, "fields": "bold,foregroundColor"}}})

    batch(fill_reqs)
    print(f"[DONE] Inserted {len(SUBTOPICS)} Design System sub-subtopics (1.10.1–1.10.5) & set 1.10 -> Overview!")


if __name__ == "__main__":
    main()
