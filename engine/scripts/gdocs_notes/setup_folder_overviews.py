"""Standardize 0.0 <Folder Name> - Overview Google Docs across all 12 Fundamentals folders.
Renames existing main overview docs and creates missing ones in Pages -> Landscape mode
under kawserreading@gmail.com.
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
OUT_MAP = Path(__file__).resolve().parent / "folder_overviews_map.json"

RENAMES = [
    ("1.Data", "1q92jyOGFQCjH13jBgL7Fk_iWo9osD91z", "1j2BU6EDEr0qXDDlqVps3VkZVvqFjdFKfok9wNslFkDk", "0.0 Data - Overview"),
    ("API", "1YQxGv092XSDVBq7UTlzsgytZXa6aytMp", "1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0", "0.0 API - Overview"),
    ("Networking", "1r8P6afpTqGoTVTfDsRq8cUzBV2SNgzEV", "1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg", "0.0 Networking - Overview"),
    ("Operating Systems", "1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0", "0.0 Operating Systems - Overview"),
    ("SDLC", "1GKVuoFVPCg3p7lcNwQZeMQTbON8n_DM9", "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8", "0.0 SDLC - Overview"),
    ("Security and IAM", "1PWQzVeO_7LqKsc30I55XMsr9o18d3c0I", "1VXGqTgVZV6illasdMG_l1jk0crKA1AeoCNWSYF60h4E", "0.0 Security and IAM - Overview"),
]

CREATES = [
    ("2. Backend Communication Design Patterns", "1TSQDCNvxhoB_HT893xm59V5OWsS_NOeQ", "0.0 Backend Communication Design Patterns - Overview"),
    ("Cloud Computing", "1OolhgjAY5UJ8eWjA9_K7ss_hkInQ--0b", "0.0 Cloud Computing - Overview"),
    ("Database", "1lbW92UAHPUYrJmO79BK8Wd7snEHdah51", "0.0 Database - Overview"),
    ("Frameworks, Frontend & Tech Stack", "15F1OdWQ3i5ZHK7F-ci9yLyNTMPo7qQhl", "0.0 Frameworks, Frontend & Tech Stack - Overview"),
    ("Software Architecture & Principles", "1SiIYTO-82YTY0KotK3i0Uvt0eVsRyEbm", "0.0 Software Architecture & Principles - Overview"),
    ("Testing", "14gFmRtYcnLUJEBEp5sZ78Y4cR-Xr_J3W", "0.0 Testing - Overview"),
]


def run_cmd(cmd: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("RATE_LIMIT_EXCEEDED" in err or "rateLimitExceeded" in err) and attempt < retries - 1:
            wait = 20 * (attempt + 1)
            print(f"[RateLimit] Waiting {wait}s before retry...", flush=True)
            time.sleep(wait)
            continue
        raise RuntimeError(f"Command failed: {cmd}\n{err}")


def set_landscape(doc_id: str):
    ops = [{
        "op": "raw",
        "raw_request": {
            "updateDocumentStyle": {
                "documentStyle": {
                    "pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}},
                    "marginTop": {"magnitude": 72, "unit": "PT"},
                    "marginBottom": {"magnitude": 72, "unit": "PT"},
                    "marginLeft": {"magnitude": 72, "unit": "PT"},
                    "marginRight": {"magnitude": 72, "unit": "PT"},
                },
                "fields": "pageSize,marginTop,marginBottom,marginLeft,marginRight",
                "tabId": "t.0",
            }
        },
    }]
    p = SCRATCH / f"ov_land_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab t.0')


def main():
    results = []
    for folder_name, folder_id, doc_id, new_title in RENAMES:
        run_cmd(f'gdocs mutate rename {doc_id} "{new_title}"')
        print(f"[Renamed] {folder_name}: {doc_id} -> {new_title}", flush=True)
        results.append({"folder": folder_name, "folder_id": folder_id, "doc_id": doc_id, "title": new_title, "action": "renamed"})
        time.sleep(0.3)

    for folder_name, folder_id, title in CREATES:
        existing = json.loads(run_cmd(f"gdrive readonly ls {folder_id} --max 50 --json"))
        by_name = {it["name"]: it["id"] for it in existing}
        if title in by_name:
            did = by_name[title]
            print(f"[Exists] {folder_name}: {title} ({did})", flush=True)
            action = "exists"
        else:
            out = json.loads(run_cmd(f'gdocs mutate create --folder {folder_id} --pageless=false --title "{title}" --json'))
            did = out.get("document_id") or out.get("documentId") or out.get("id")
            set_landscape(did)
            print(f"[Created] {folder_name}: {title} ({did})", flush=True)
            action = "created"
            time.sleep(0.3)
        results.append({"folder": folder_name, "folder_id": folder_id, "doc_id": did, "title": title, "action": action})

    OUT_MAP.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"[Saved] {OUT_MAP}")


if __name__ == "__main__":
    main()
