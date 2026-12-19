"""Rename the 12 Fundamentals Drive folders to 01.-12. in dependency order,
reorder the 1. Fundamentals topic groups in Master Outline (preserving all serials,
links, sub-topics, and statuses), and update folder_overviews_map.json.
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

FOLDER_RENAMES = [
    ("1q92jyOGFQCjH13jBgL7Fk_iWo9osD91z", "01. Data"),
    ("1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "02. Operating Systems"),
    ("1r8P6afpTqGoTVTfDsRq8cUzBV2SNgzEV", "03. Networking"),
    ("1YQxGv092XSDVBq7UTlzsgytZXa6aytMp", "04. API"),
    ("1TSQDCNvxhoB_HT893xm59V5OWsS_NOeQ", "05. Backend Communication Design Patterns"),
    ("1lbW92UAHPUYrJmO79BK8Wd7snEHdah51", "06. Database"),
    ("1PWQzVeO_7LqKsc30I55XMsr9o18d3c0I", "07. Security and IAM"),
    ("1SiIYTO-82YTY0KotK3i0Uvt0eVsRyEbm", "08. Software Architecture & Principles"),
    ("15F1OdWQ3i5ZHK7F-ci9yLyNTMPo7qQhl", "09. Frameworks, Frontend & Tech Stack"),
    ("14gFmRtYcnLUJEBEp5sZ78Y4cR-Xr_J3W", "10. Testing"),
    ("1GKVuoFVPCg3p7lcNwQZeMQTbON8n_DM9", "11. SDLC"),
    ("1OolhgjAY5UJ8eWjA9_K7ss_hkInQ--0b", "12. Cloud Computing"),
]


def topic_group_rank(serial: str, topic: str) -> tuple[int, str]:
    """Return (01..12 rank, original serial) for 1. Fundamentals rows."""
    s = serial.strip()
    t = topic.strip()
    if s in ("1.0.0", "1.0a", "1.0b") or t == "Data":
        return (1, s)
    if s.startswith("1.7.") or t == "Operating Systems":
        return (2, s)
    if s == "1.0b.0" or s.startswith("1.0.") or t == "Networking":
        return (3, s)
    if s.startswith("1.5.") or s == "1.16" or "API" in t:
        return (4, s)
    if s.startswith("1.5b.") or "Backend Communication" in t:
        return (5, s)
    if s.startswith("1.8.") or "Database" in t:
        return (6, s)
    if s.startswith("1.4") or "Security" in t:
        return (7, s)
    if s.startswith("1.2.") or s.startswith("1.3.") or s in ("1.6", "1.17") or "Software" in t or "System Requirements" in t or "Tab 14" in t:
        return (8, s)
    if s.startswith("1.9") or s in ("1.10", "1.11") or "Framework" in t or "Frontend" in t or "Technology Stack" in t:
        return (9, s)
    if s.startswith("1.14.") or "Testing" in t:
        return (10, s)
    if s.startswith("1.1.") or t == "SDLC":
        return (11, s)
    if s.startswith(("1.12.", "1.15.", "1.18.", "1.19.")) or "Cloud" in t:
        return (12, s)
    return (99, s)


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


def extract_cell_runs(cell: dict) -> list[tuple[str, str | None, bool]]:
    """Return list of (text, link_url_or_None, bold) runs for cell's first paragraph (or merged paragraphs)."""
    runs = []
    for p in cell.get("content", []):
        if "paragraph" not in p:
            continue
        for el in p["paragraph"].get("elements", []):
            tr = el.get("textRun")
            if not tr:
                continue
            txt = tr.get("content", "")
            if txt == "\n":
                continue
            txt = txt.rstrip("\n")
            if not txt:
                continue
            ts = tr.get("textStyle", {})
            url = ts.get("link", {}).get("url")
            bold = bool(ts.get("bold", False))
            runs.append((txt, url, bold))
    return runs


def reorder_master_outline():
    raw = run_cmd(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json")
    d = json.loads(raw)
    body = d.get("body", d).get("content", [])
    tbl = [el for el in body if "table" in el][0]
    rows = tbl["table"]["tableRows"]

    # Collect all rows belonging to 1. Fundamentals (preserving exact row indices)
    fund_indices = []
    fund_rows_data = []
    for ri in range(1, len(rows)):
        row = rows[ri]
        c0 = "".join(t for t, _, _ in extract_cell_runs(row["tableCells"][0])).strip()
        c1 = "".join(t for t, _, _ in extract_cell_runs(row["tableCells"][1])).strip()
        c2 = "".join(t for t, _, _ in extract_cell_runs(row["tableCells"][2])).strip()
        if c1 == "1. Fundamentals":
            fund_indices.append(ri)
            row_runs = [extract_cell_runs(row["tableCells"][ci]) for ci in range(5)]
            fund_rows_data.append((topic_group_rank(c0, c2)[0], ri, row_runs))

    if not fund_indices:
        print("[MasterOutline] No 1. Fundamentals rows found.")
        return

    # Stable sort by (new_group_rank 1..12, original_row_index)
    sorted_rows = sorted(fund_rows_data, key=lambda x: (x[0], x[1]))

    # Write back into fund_indices from bottom row to top row
    ops = []
    for target_ri, (_, _, row_runs) in sorted(zip(fund_indices, sorted_rows), key=lambda p: p[0], reverse=True):
        row = rows[target_ri]
        for ci in range(4, -1, -1):
            cell = row["tableCells"][ci]
            p_first = cell["content"][0]
            p_last = cell["content"][-1]
            cs = p_first["startIndex"]
            ce = p_last["endIndex"]
            if ce - 1 > cs:
                ops.append({
                    "op": "raw",
                    "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce - 1, "tabId": TAB_ID}}},
                })
            runs = row_runs[ci]
            full_txt = "".join(t for t, _, _ in runs)
            if not full_txt:
                continue
            ops.append({
                "op": "raw",
                "raw_request": {"insertText": {"location": {"index": cs, "tabId": TAB_ID}, "text": full_txt}},
            })
            # Base style for whole cell
            ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTextStyle": {
                        "range": {"startIndex": cs, "endIndex": cs + u16len(full_txt), "tabId": TAB_ID},
                        "textStyle": {"fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}},
                        "fields": "fontSize,weightedFontFamily",
                    }
                },
            })
            # Per-run link & bold
            cur = cs
            for txt, url, bold in runs:
                rlen = u16len(txt)
                if url or bold:
                    ts = {"bold": bold}
                    fields = "bold"
                    if url:
                        ts["link"] = {"url": url}
                        fields += ",link"
                    ops.append({
                        "op": "raw",
                        "raw_request": {
                            "updateTextStyle": {
                                "range": {"startIndex": cur, "endIndex": cur + rlen, "tabId": TAB_ID},
                                "textStyle": ts,
                                "fields": fields,
                            }
                        },
                    })
                cur += rlen

    p = SCRATCH / "mo_reorder_all.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    out = run_cmd(f'gdocs mutate batch {DOC_ID} -f "{p}" --tab {TAB_ID}')
    print(f"[MasterOutline] Reordered {len(fund_indices)} rows ({len(ops)} ops): {out}", flush=True)


def main():
    for fid, new_name in FOLDER_RENAMES:
        run_cmd(f'gdocs mutate rename {fid} "{new_name}"')
        print(f"[Folder] {fid} -> {new_name}", flush=True)
        time.sleep(0.4)

    # Update folder_overviews_map.json if present
    ov_path = Path(__file__).resolve().parent / "folder_overviews_map.json"
    if ov_path.exists():
        id_to_name = dict(FOLDER_RENAMES)
        data = json.loads(ov_path.read_text(encoding="utf-8"))
        for item in data:
            if item.get("folder_id") in id_to_name:
                item["folder"] = id_to_name[item["folder_id"]]
        ov_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    reorder_master_outline()


if __name__ == "__main__":
    main()
