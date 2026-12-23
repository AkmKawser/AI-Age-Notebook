"""Add all missing Udemy Fundamentals of Network Engineering topics (10 rows) directly
beneath their parent rows in System Design — Master Outline & Document Directory
(1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY, tab t.avot8g27g9t9).
"""

import json, subprocess, tempfile, os

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

FUND_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
LINK_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
BODY = {"red": 0.118, "green": 0.161, "blue": 0.231}
SLATE = {"red": 0.392, "green": 0.455, "blue": 0.545}
CONCEPT_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
CASE_AMBER = {"red": 0.706, "green": 0.325, "blue": 0.035}

# (parent_code, new_code, title, note_type)
ADDITIONS = [
    ("1.0.0.10", "1.0.0.10a", "0.0.10a Exposing Local Servers Publicly (Port Forwarding, NAT Traversal, ngrok & Cloudflare Tunnel)", "Concept"),
    ("1.0.4",    "1.0.4a",    "0.4a Layer 4 Proxy Segment Buffering (Pass-Through vs. Buffering Trade-Offs)", "Concept"),
    ("1.0.4.2",  "1.0.4.3",   "0.4.3 Network Access Control for Database Servers (Bind Address, ACLs, Security Groups & TLS)", "Concept"),
    ("1.0.5.1",  "1.0.5.2",   "0.5.2 Cost of Connection Establishment (TCP + TLS RTT Overhead, Keep-Alive & Pooling)", "Concept"),
    ("1.0.6.1",  "1.0.6.1a",  "0.6.1a Decrypting TLS in Wireshark (SSLKEYLOGFILE) & HTTP/2 Frame Inspection", "Concept"),
    ("1.0.6.1",  "1.0.6.1b",  "0.6.1b Inspecting Binary DB Wire Protocols on the Wire (MongoDB)", "Concept"),
    ("1.0.6.1",  "1.0.6.1c",  "0.6.1c Inspecting Streaming Protocols on the Wire (Server-Sent Events / SSE)", "Concept"),
    ("1.0.6.2",  "1.0.6.2a",  "0.6.2a Real-World Case: Postgres Failure Caused by a Cisco Router (TCP Issue)", "Case Study"),
    ("1.0.6.2",  "1.0.6.3",   "0.6.3 End-to-End Walkthrough: What Happens When You Click a Link (Capstone)", "Concept"),
    ("1.0.12",   "1.0.12a",   "0.12a Replacing TCP for Data Centers (DCTCP, Homa, RDMA/RoCE Alternatives)", "Concept"),
]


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


def find_main_table(data: dict):
    for el in data.get("content", []):
        tbl = el.get("table")
        if not tbl:
            continue
        rows = tbl.get("tableRows", [])
        if rows and len(rows[0].get("tableCells", [])) >= 6 and len(rows) > 100:
            return el["startIndex"], tbl
    raise RuntimeError("Main Master Outline table not found")


def main() -> None:
    d0 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    t_start, tbl0 = find_main_table(d0)
    rows0 = tbl0["tableRows"]

    code_to_row = {}
    for ri, row in enumerate(rows0):
        c0 = cell_info(row["tableCells"][0])[0]
        if c0:
            code_to_row[c0] = (ri, row)

    to_add = [item for item in ADDITIONS if item[1] not in code_to_row]
    if not to_add:
        print("All Networking rows already exist; skipping.")
        return

    # Save parent links before inserting
    parent_links = {}
    for parent_code, *_ in to_add:
        if parent_code not in code_to_row:
            raise RuntimeError(f"Parent code {parent_code} not found!")
        _, prow = code_to_row[parent_code]
        parent_links[parent_code] = (
            cell_info(prow["tableCells"][1])[1] or FUND_URL,
            cell_info(prow["tableCells"][2])[1],
        )

    # Sort descending by parent row index so inserts never shift earlier parent indices
    grouped = {}
    for item in to_add:
        grouped.setdefault(item[0], []).append(item)

    ins_reqs = []
    for pcode in sorted(grouped.keys(), key=lambda c: code_to_row[c][0], reverse=True):
        p_ri = code_to_row[pcode][0]
        for _ in grouped[pcode]:
            ins_reqs.append({"op": "raw", "raw_request": {"insertTableRow": {
                "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": p_ri, "columnIndex": 0},
                "insertBelow": True,
            }}})
    batch(ins_reqs)

    # Pass 2: Fresh live read (Rule 50) -> populate new blank rows below each parent
    d1 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    _, tbl1 = find_main_table(d1)
    rows1 = tbl1["tableRows"]

    code_to_ri1 = {}
    for ri, row in enumerate(rows1):
        c0 = cell_info(row["tableCells"][0])[0]
        if c0:
            code_to_ri1[c0] = ri

    fill_reqs = []
    # Process descending by row index to keep indices rock-solid
    for pcode in sorted(grouped.keys(), key=lambda c: code_to_ri1[c], reverse=True):
        p_ri = code_to_ri1[pcode]
        items = grouped[pcode]
        fund_url, sec_url = parent_links[pcode]
        for offset in reversed(range(len(items))):
            _, new_code, title, ntype = items[offset]
            row = rows1[p_ri + 1 + offset]
            vals = [new_code, "1. Fundamentals", "Networking", title, ntype, "Planned"]
            links = [None, fund_url, sec_url, None, None, None]
            for ci in reversed(range(6)):
                c_idx = row["tableCells"][ci]["content"][0]["startIndex"]
                txt = vals[ci]
                fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": TAB_ID}, "text": txt}}})
                if links[ci]:
                    st = {"bold": False, "foregroundColor": {"color": {"rgbColor": LINK_BLUE}}, "link": {"url": links[ci]}, "underline": True}
                    flds = "bold,foregroundColor,link,underline"
                elif ci == 4:
                    fg = CASE_AMBER if ntype == "Case Study" else CONCEPT_BLUE
                    st = {"bold": True, "foregroundColor": {"color": {"rgbColor": fg}}}
                    flds = "bold,foregroundColor"
                elif ci == 5:
                    st = {"bold": True, "foregroundColor": {"color": {"rgbColor": SLATE}}}
                    flds = "bold,foregroundColor"
                else:
                    st = {"bold": (ci == 0), "foregroundColor": {"color": {"rgbColor": BODY}}}
                    flds = "bold,foregroundColor"
                fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": TAB_ID}, "textStyle": st, "fields": flds}}})
    batch(fill_reqs)
    print(f"[DONE] Inserted {len(to_add)} missing Udemy Networking rows into Master Outline!")


if __name__ == "__main__":
    main()
