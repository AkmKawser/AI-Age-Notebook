"""Add and link all 0.0 <Topic> - Overview docs (12 Fundamentals + HLD + Projects)
and Operating Systems 0.1-0.7 separate doc links in System Design — Master Outline & Document Directory.
"""

import json
import subprocess
from pathlib import Path

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

FUNDAMENTALS_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
HLD_URL = "https://drive.google.com/drive/folders/1XPcF27WhZi1ICS4LjfC0CrJURQdPYAeq"
PROJECTS_URL = "https://drive.google.com/drive/folders/1XC3IeGRNmlFcJrBvbvqYcysurnk25cOh"

# (anchor_serial_before_which_to_insert_or_update, mode, serial, part, part_url, topic, topic_url, subtopic, subtopic_url, status)
OVERVIEW_SPECS = [
    ("1.0a", "insert_above", "1.0.0", "1. Fundamentals", FUNDAMENTALS_URL, "Data", "https://drive.google.com/drive/folders/1q92jyOGFQCjH13jBgL7Fk_iWo9osD91z", "0.0 Data - Overview", "https://docs.google.com/document/d/1j2BU6EDEr0qXDDlqVps3VkZVvqFjdFKfok9wNslFkDk/edit", "Written"),
    ("1.0.1", "insert_above", "1.0b.0", "1. Fundamentals", FUNDAMENTALS_URL, "Networking", "https://drive.google.com/drive/folders/1r8P6afpTqGoTVTfDsRq8cUzBV2SNgzEV", "0.0 Networking - Overview", "https://docs.google.com/document/d/1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg/edit", "Written"),
    ("1.1.1", "insert_above", "1.1.0", "1. Fundamentals", FUNDAMENTALS_URL, "SDLC", "https://drive.google.com/drive/folders/1GKVuoFVPCg3p7lcNwQZeMQTbON8n_DM9", "0.0 SDLC - Overview", "https://docs.google.com/document/d/1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8/edit", "Written"),
    ("1.2.1", "insert_above", "1.2.0", "1. Fundamentals", FUNDAMENTALS_URL, "Software Architecture & Principles", "https://drive.google.com/drive/folders/1SiIYTO-82YTY0KotK3i0Uvt0eVsRyEbm", "0.0 Software Architecture & Principles - Overview", "https://docs.google.com/document/d/1XrMioKJ1TpE71mQS-RQaEuKuEi1XGo6uXAir5GQxRQ8/edit", "Doc Created"),
    ("1.4", "insert_above", "1.4.0", "1. Fundamentals", FUNDAMENTALS_URL, "Security and IAM", "https://drive.google.com/drive/folders/1PWQzVeO_7LqKsc30I55XMsr9o18d3c0I", "0.0 Security and IAM - Overview", "https://docs.google.com/document/d/1VXGqTgVZV6illasdMG_l1jk0crKA1AeoCNWSYF60h4E/edit", "Written"),
    ("1.5.1", "insert_above", "1.5.0", "1. Fundamentals", FUNDAMENTALS_URL, "API", "https://drive.google.com/drive/folders/1YQxGv092XSDVBq7UTlzsgytZXa6aytMp", "0.0 API - Overview", "https://docs.google.com/document/d/1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0/edit", "Written"),
    ("1.5b.1", "insert_above", "1.5b.0", "1. Fundamentals", FUNDAMENTALS_URL, "Backend Communication Design Patterns", "https://drive.google.com/drive/folders/1TSQDCNvxhoB_HT893xm59V5OWsS_NOeQ", "0.0 Backend Communication Design Patterns - Overview", "https://docs.google.com/document/d/1QRIBhPubRxBDf1e40OAnn9p3TwiFrgeK5xqNhVn6_8I/edit", "Doc Created"),
    ("1.7.1", "insert_above", "1.7.0", "1. Fundamentals", FUNDAMENTALS_URL, "Operating Systems", "https://drive.google.com/drive/folders/1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "0.0 Operating Systems - Overview", "https://docs.google.com/document/d/1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0/edit", "Written"),
    ("1.8.1", "insert_above", "1.8.0", "1. Fundamentals", FUNDAMENTALS_URL, "Database", "https://drive.google.com/drive/folders/1lbW92UAHPUYrJmO79BK8Wd7snEHdah51", "0.0 Database - Overview", "https://docs.google.com/document/d/1jTUiBSlDKI_1WlcCwYsBa_hRqZfDBc6_0yQFfzU0mnI/edit", "Doc Created"),
    ("1.9", "insert_above", "1.9.0", "1. Fundamentals", FUNDAMENTALS_URL, "Frameworks, Frontend & Tech Stack", "https://drive.google.com/drive/folders/15F1OdWQ3i5ZHK7F-ci9yLyNTMPo7qQhl", "0.0 Frameworks, Frontend & Tech Stack - Overview", "https://docs.google.com/document/d/1ucxhmKQjyQIve7-09H7640NMla8CCBydbFL_VhYggnI/edit", "Doc Created"),
    ("1.12.1", "insert_above", "1.12.0", "1. Fundamentals", FUNDAMENTALS_URL, "Cloud Computing", "https://drive.google.com/drive/folders/1OolhgjAY5UJ8eWjA9_K7ss_hkInQ--0b", "0.0 Cloud Computing - Overview", "https://docs.google.com/document/d/1MtjaUkBRzzyHvypGchm-SQ9MtaR54cjkPSEi7w7RLNk/edit", "Doc Created"),
    ("1.14.1", "insert_above", "1.14.0", "1. Fundamentals", FUNDAMENTALS_URL, "Testing", "https://drive.google.com/drive/folders/14gFmRtYcnLUJEBEp5sZ78Y4cR-Xr_J3W", "0.0 Testing - Overview", "https://docs.google.com/document/d/1EC0wLvEJDLHOle2Bo7ym5YabZhhDr5-Ym_CTrXd2wkM/edit", "Doc Created"),
    ("2.0b", "update_row", "2.0b", "2. High-Level Design (HLD)", HLD_URL, "0.0 HLD - Overview", "https://docs.google.com/document/d/1dRZWx-1mmDmLb41epL-5bw4kcMsxQrO3ygBW9XFmUkY/edit", "9-Pillar HLD Roadmap & Relationship Map", "https://docs.google.com/document/d/1dRZWx-1mmDmLb41epL-5bw4kcMsxQrO3ygBW9XFmUkY/edit", "Written"),
    ("__END__", "insert_end", "3.0.0", "3. Projects", PROJECTS_URL, "Projects", PROJECTS_URL, "0.0 Projects - Overview", "https://docs.google.com/document/d/17Y_gEChR1se75zkflVool1hzxDBDVDODMGz7ILEYgc4/edit", "Doc Created"),
]


def run_gdocs(args_str: str) -> str:
    res = subprocess.run(f"gdocs {args_str}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"gdocs failed: {res.stderr or res.stdout}")
    return res.stdout.strip()


def dump_live():
    return json.loads(run_gdocs(f"readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def main():
    d0 = dump_live()
    body0 = d0.get("body", d0).get("content", [])
    tbl0 = [el for el in body0 if "table" in el][0]
    t_start = tbl0["startIndex"]
    rows0 = tbl0["table"]["tableRows"]

    existing_serials = {
        para_text(row["tableCells"][0]["content"][0]).strip(): ri
        for ri, row in enumerate(rows0)
    }

    # 1. Insert missing rows from bottom to top so row indices stay valid
    inserts = []
    for anchor, mode, serial, *_ in OVERVIEW_SPECS:
        if mode == "insert_above" and serial not in existing_serials and anchor in existing_serials:
            inserts.append((existing_serials[anchor], True, serial))
        elif mode == "insert_end" and serial not in existing_serials:
            inserts.append((len(rows0) - 1, False, serial))

    if inserts:
        # Sort descending by rowIndex
        inserts.sort(key=lambda x: x[0], reverse=True)
        ins_ops = []
        for ri, above, _ in inserts:
            ins_ops.append({
                "op": "raw",
                "raw_request": {
                    "insertTableRow": {
                        "tableCellLocation": {
                            "tableStartLocation": {"index": t_start, "tabId": TAB_ID},
                            "rowIndex": ri,
                            "columnIndex": 0,
                        },
                        "insertBelow": not above,
                    }
                },
            })
        p_ins = SCRATCH / "mo_ov_ins_rows.json"
        p_ins.write_text(json.dumps(ins_ops, indent=2), encoding="utf-8")
        run_gdocs(f"mutate batch {DOC_ID} -f \"{p_ins}\" --tab {TAB_ID}")
        print(f"[MasterOutline] Inserted {len(inserts)} overview row(s).", flush=True)

    # 2. Re-dump live and populate every target row in reverse index order
    d1 = dump_live()
    body1 = d1.get("body", d1).get("content", [])
    tbl1 = [el for el in body1 if "table" in el][0]
    rows1 = tbl1["table"]["tableRows"]

    # Map each spec to its target row index in rows1
    serial_to_ri = {
        para_text(row["tableCells"][0]["content"][0]).strip(): ri
        for ri, row in enumerate(rows1)
    }
    target_rows = []
    for anchor, mode, serial, part, part_url, topic, topic_url, subtopic, subtopic_url, status in OVERVIEW_SPECS:
        if serial in serial_to_ri:
            ri = serial_to_ri[serial]
        elif mode == "insert_above" and anchor in serial_to_ri:
            ri = serial_to_ri[anchor] - 1
        elif mode == "insert_end":
            ri = len(rows1) - 1
        else:
            print(f"[Warn] Could not locate row for {serial}", flush=True)
            continue
        target_rows.append((ri, serial, part, part_url, topic, topic_url, subtopic, subtopic_url, status))

    # Build cell edits from bottom row to top row, col 4 -> col 0
    cell_ops = []
    for ri, serial, part, part_url, topic, topic_url, subtopic, subtopic_url, status in sorted(target_rows, key=lambda x: x[0], reverse=True):
        row = rows1[ri]
        vals = [
            (serial, None, True),
            (part, part_url, False),
            (topic, topic_url, True),
            (subtopic, subtopic_url, False),
            (status, None, False),
        ]
        for ci in range(4, -1, -1):
            cell = row["tableCells"][ci]
            p0 = cell["content"][0]
            cs, ce = p0["startIndex"], p0["endIndex"]
            text, url, is_bold = vals[ci]
            if ce - 1 > cs:
                cell_ops.append({
                    "op": "raw",
                    "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce - 1, "tabId": TAB_ID}}},
                })
            cell_ops.append({
                "op": "raw",
                "raw_request": {"insertText": {"location": {"index": cs, "tabId": TAB_ID}, "text": text}},
            })
            ts = {
                "fontSize": {"magnitude": 10, "unit": "PT"},
                "weightedFontFamily": {"fontFamily": "Arial"},
                "bold": is_bold,
            }
            fields = "fontSize,weightedFontFamily,bold"
            if url:
                ts["link"] = {"url": url}
                fields += ",link"
            cell_ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTextStyle": {
                        "range": {"startIndex": cs, "endIndex": cs + u16len(text), "tabId": TAB_ID},
                        "textStyle": ts,
                        "fields": fields,
                    }
                },
            })

    p_cells = SCRATCH / "mo_ov_cells.json"
    p_cells.write_text(json.dumps(cell_ops, indent=2), encoding="utf-8")
    out = run_gdocs(f"mutate batch {DOC_ID} -f \"{p_cells}\" --tab {TAB_ID}")
    print(f"[MasterOutline] Updated {len(target_rows)} overview rows: {out}", flush=True)


if __name__ == "__main__":
    main()
