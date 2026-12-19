"""Split all remaining multi-tab / childTab Google Docs across Fundamentals:
1. 02. Operating Systems: migrate 0.1 childTab into existing 0.1 doc + link 1.7.1-1.7.7
2. 11. SDLC: split 0.1-0.7 tabs into 7 separate docs + link 1.1.1-1.1.7
3. 04. API: split 4 childTabs of 0.0 API - Overview into 0.2-0.5 docs + link 1.5.3, 1.5.4, 1.5.6
4. 08. Software Architecture & Principles: split childTabs of 0.2 & 0.3 into separate docs + link 1.2.1-1.3.2
"""

import json
import subprocess
import time
from pathlib import Path

from split_networking_tabs import migrate_tab, run_cmd, set_landscape, u16len

MASTER_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
MASTER_TAB_ID = "t.avot8g27g9t9"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
OUT_MAP = Path(__file__).resolve().parent / "split_remaining_docs_map.json"


def flatten_tabs(tabs: list[dict]) -> dict[str, dict]:
    out = {}
    for t in tabs:
        tid = t["tabProperties"]["tabId"]
        out[tid] = t
        if t.get("childTabs"):
            out.update(flatten_tabs(t["childTabs"]))
    return out


def is_doc_empty(doc_id: str) -> bool:
    d = json.loads(run_cmd(f"gdocs read {doc_id} --json"))
    body = d["tabs"][0]["documentTab"]["body"]["content"]
    txt = "".join(
        r.get("textRun", {}).get("content", "")
        for el in body
        if "paragraph" in el
        for r in el["paragraph"].get("elements", [])
    ).strip()
    return len(txt) == 0 and sum(1 for el in body if "table" in el) == 0


def ensure_and_migrate(folder_id: str, title: str, tab_data: dict, folder_cache: dict, existing_doc_id: str | None = None) -> str:
    if folder_id not in folder_cache:
        items = json.loads(run_cmd(f"gdrive readonly ls {folder_id} --max 100 --json"))
        folder_cache[folder_id] = {it["name"]: it["id"] for it in items}

    did = existing_doc_id or folder_cache[folder_id].get(title)
    if did:
        if is_doc_empty(did):
            migrate_tab(did, tab_data)
            print(f"[Migrated into existing] {title} ({did})", flush=True)
        else:
            print(f"[Exists & populated] {title} ({did})", flush=True)
    else:
        out = json.loads(run_cmd(f'gdocs mutate create --folder {folder_id} --pageless=false --title "{title}" --json'))
        did = out.get("document_id") or out.get("documentId") or out.get("id")
        set_landscape(did)
        migrate_tab(did, tab_data)
        print(f"[Created & migrated] {title} ({did})", flush=True)
        time.sleep(0.4)
    return did


def update_master_links(serial_updates: dict[str, tuple[str | None, str, str | None]]):
    """serial_updates: serial -> (new_subtopic_text_or_None, url, new_status_or_None)"""
    raw = run_cmd(f"gdocs readonly dump-body {MASTER_DOC_ID} --tab {MASTER_TAB_ID} --json")
    d = json.loads(raw)
    body = d.get("body", d).get("content", [])
    tbl = [el for el in body if "table" in el][0]
    rows = tbl["table"]["tableRows"]

    ops = []
    for ri in range(len(rows) - 1, 0, -1):
        row = rows[ri]
        c0 = "".join(r.get("textRun", {}).get("content", "") for p in row["tableCells"][0]["content"] if "paragraph" in p for r in p["paragraph"].get("elements", [])).strip()
        if c0 not in serial_updates:
            continue
        new_sub, url, new_status = serial_updates[c0]
        # Status column (4) first (reverse col order)
        if new_status:
            sc = row["tableCells"][4]
            scs, sce = sc["content"][0]["startIndex"], sc["content"][-1]["endIndex"]
            if sce - 1 > scs:
                ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": scs, "endIndex": sce - 1, "tabId": MASTER_TAB_ID}}}})
            ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": scs, "tabId": MASTER_TAB_ID}, "text": new_status}}})
            ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTextStyle": {
                        "range": {"startIndex": scs, "endIndex": scs + u16len(new_status), "tabId": MASTER_TAB_ID},
                        "textStyle": {"fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}},
                        "fields": "fontSize,weightedFontFamily",
                    }
                },
            })
        # Sub-Topic column (3)
        cell = row["tableCells"][3]
        cs, ce = cell["content"][0]["startIndex"], cell["content"][-1]["endIndex"]
        cur_txt = "".join(r.get("textRun", {}).get("content", "") for p in cell["content"] if "paragraph" in p for r in p["paragraph"].get("elements", [])).strip()
        target_txt = new_sub or cur_txt
        if new_sub and new_sub != cur_txt:
            if ce - 1 > cs:
                ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce - 1, "tabId": MASTER_TAB_ID}}}})
            ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cs, "tabId": MASTER_TAB_ID}, "text": target_txt}}})
        if target_txt:
            ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTextStyle": {
                        "range": {"startIndex": cs, "endIndex": cs + u16len(target_txt), "tabId": MASTER_TAB_ID},
                        "textStyle": {"fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "link": {"url": url}},
                        "fields": "fontSize,weightedFontFamily,link",
                    }
                },
            })

    if ops:
        p = SCRATCH / "mo_split_remaining.json"
        p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
        out = run_cmd(f'gdocs mutate batch {MASTER_DOC_ID} -f "{p}" --tab {MASTER_TAB_ID}')
        print(f"[MasterOutline] Updated {len(serial_updates)} rows: {out}", flush=True)


def main():
    folder_cache = {}
    results = {}
    serial_updates = {}

    # 1. 02. Operating Systems (migrate 0.1 childTab into existing 0.1 doc + link 1.7.1-1.7.7)
    os_src = json.loads(run_cmd("gdocs read 1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0 --json"))
    os_tabs = flatten_tabs(os_src["tabs"])
    os_01_id = ensure_and_migrate(
        "1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE",
        "0.1 What Is a Server? (Hardware, OS Kernel, Ports & Request Lifecycle)",
        os_tabs["t.z91p1ttsjsp5"],
        folder_cache,
        existing_doc_id="1qf7s4bktvW0s5ckfR3jr0sns2Tf_n9ctQBMu-8NTg-o",
    )
    results["os_01"] = os_01_id
    os_links = [
        ("1.7.1", "1qf7s4bktvW0s5ckfR3jr0sns2Tf_n9ctQBMu-8NTg-o", "Written"),
        ("1.7.2", "1EHV1z1bwAAsOE6Sgn7XJGj1muj2lnTd7Cnh9oSyCHxI", "Doc Created"),
        ("1.7.3", "1YlUM5HvMNq5YOJHiYQRTuk6UGKhFwxW56D_T_y-TfGc", "Doc Created"),
        ("1.7.4", "1-NjIO5La29TWi6e-u1Yg_k6E7gt5eaMIhbNTW-nLsgM", "Doc Created"),
        ("1.7.5", "11eTs4rlS_ySlBTe3kYo9tJWp1HTbO5rk0zgYL7GvG_g", "Doc Created"),
        ("1.7.6", "1i0tp-W703Z2Nn3pFDc5nUz2NPYAx3GPmJTeD-JtQQeg", "Doc Created"),
        ("1.7.7", "1W04TFv6W5DLb2-_IiWiznU3cl2qpNMKD2lESO8uyIwc", "Doc Created"),
    ]
    for ser, did, st in os_links:
        serial_updates[ser] = (None, f"https://docs.google.com/document/d/{did}/edit", st)

    # 2. 11. SDLC (0.1-0.7)
    sdlc_src = json.loads(run_cmd("gdocs read 1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8 --json"))
    sdlc_tabs = flatten_tabs(sdlc_src["tabs"])
    sdlc_specs = [
        ("1.1.1", "t.0", "0.1 SDLC Overview & Core Phases"),
        ("1.1.2", "t.sh5bxr6wdkns", "0.2 SDLC Models & Methodologies"),
        ("1.1.3", "t.9ituyzama48", "0.3 Requirements, RFCs & ADRs"),
        ("1.1.4", "t.ut5z67o80umo", "0.4 Version Control & Code Review"),
        ("1.1.5", "t.56kjz7h56nzd", "0.5 Build, CI/CD & Release Management"),
        ("1.1.6", "t.8lcoe6prtxsp", "0.6 Environments, Config & Postmortems"),
        ("1.1.7", "t.k1ijchsth2c4", "0.7 SDLC Security (DevSecOps)"),
    ]
    results["sdlc"] = {}
    for ser, tid, title in sdlc_specs:
        did = ensure_and_migrate("1GKVuoFVPCg3p7lcNwQZeMQTbON8n_DM9", title, sdlc_tabs[tid], folder_cache)
        results["sdlc"][title] = did
        serial_updates[ser] = (None, f"https://docs.google.com/document/d/{did}/edit", "Written")

    # 3. 04. API (4 childTabs of 0.0 API - Overview)
    api_src = json.loads(run_cmd("gdocs read 1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0 --json"))
    api_tabs = flatten_tabs(api_src["tabs"])
    api_specs = [
        (None, "t.ydrnnjiseoul", "0.2 API Outline"),
        ("1.5.4", "t.qx3ctt9a4h26", "0.3 How to Design API"),
        ("1.5.3", "t.zga07mjwv1v3", "0.4 REST API"),
        ("1.5.6", "t.un62xqdakewt", "0.5 Security, Governance & Observability"),
    ]
    results["api"] = {}
    for ser, tid, title in api_specs:
        did = ensure_and_migrate("1YQxGv092XSDVBq7UTlzsgytZXa6aytMp", title, api_tabs[tid], folder_cache)
        results["api"][title] = did
        if ser:
            serial_updates[ser] = (None, f"https://docs.google.com/document/d/{did}/edit", "Written")

    # 4. 08. Software Architecture & Principles (childTabs of 0.2 & 0.3)
    sp_src = json.loads(run_cmd("gdocs read 1wGZ5hVUlV5qhUde0p8dzkxc1EFZM0KqWG36YCzG0788 --json"))
    sp_tabs = flatten_tabs(sp_src["tabs"])
    sp_specs = [
        ("1.3.1", "t.emlxpmuo7ww2", "0.2a Separation of Concerns"),
        (None, "t.v719gvw2pqo6", "0.2b Twitter Image Collection"),
        ("1.3.2", "t.dsudvtct0j5z", "0.2c Coupling and Cohesion"),
    ]
    results["software_principles"] = {}
    for ser, tid, title in sp_specs:
        did = ensure_and_migrate("1SiIYTO-82YTY0KotK3i0Uvt0eVsRyEbm", title, sp_tabs[tid], folder_cache)
        results["software_principles"][title] = did
        if ser:
            serial_updates[ser] = (None, f"https://docs.google.com/document/d/{did}/edit", "Written")

    sa_src = json.loads(run_cmd("gdocs read 1Iv3bC7F_fAeaFgfPEOX4ZVgyrtI3-2DNI9uq1A6ZtO8 --json"))
    sa_tabs = flatten_tabs(sa_src["tabs"])
    sa_specs = [
        (None, "t.kwv5o0f517fb", "0.3a Architecture Diagrams & Images"),
        ("1.2.1", "t.mv6efnva8362", "0.3b Architecture Styles"),
        ("1.2.2", "t.qginaqrgq6rn", "0.3c Architecture Patterns"),
        ("1.2.3", "t.lu46wt2ovzr", "0.3d Architecture Modeling"),
    ]
    results["software_architecture"] = {}
    for ser, tid, title in sa_specs:
        did = ensure_and_migrate("1SiIYTO-82YTY0KotK3i0Uvt0eVsRyEbm", title, sa_tabs[tid], folder_cache)
        results["software_architecture"][title] = did
        if ser:
            serial_updates[ser] = (None, f"https://docs.google.com/document/d/{did}/edit", "Written")

    OUT_MAP.write_text(json.dumps(results, indent=2), encoding="utf-8")
    update_master_links(serial_updates)


if __name__ == "__main__":
    main()
