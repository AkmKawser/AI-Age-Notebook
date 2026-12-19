"""Standardize folder & document naming across The Notebook (Fundamentals, HLD, Projects),
create 0.0 Projects - Overview and Operating Systems 0.1-0.7 separate docs (Rule 96/97),
and link root Drive folders in Master Outline.
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
MASTER_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
MASTER_TAB_ID = "t.avot8g27g9t9"

# (id, new_name)
RENAMES = [
    # Fundamentals: folder 1.Data -> Data
    ("1q92jyOGFQCjH13jBgL7Fk_iWo9osD91z", "Data"),
    # Data
    ("1nM9ZCyLwKibkDOcLuYvNSVX7J45l2FFSFdBfnGcZXdM", "0.1 Data Serialization, Encoding & Compression"),
    # API
    ("1Q9fS4UbytNT5wmWJApUvnF0RgcPkZtIfVsx6__D1VH0", "0.1 API Collection (Core Mental Model & Fundamentals)"),
    # Cloud Computing
    ("1nKiacEMbbbRpAAnh0jW8QwMXU38HS9MwS6oZK5d70Lg", "0.1 Linux, Containers & Cloud Basics"),
    ("17l7Z4ksMfU4KOek_kWub0acIVqGjNK94qtj8zET4tLU", "0.2 AWS Core Services & Cloud Provider Map"),
    ("13PQV-njWip1uYwwjbH6AE2UPAigyYnbFge7oEMRnG4M", "0.3 Containers & Orchestration (Docker, Kubernetes & Tools)"),
    ("1xZtjqrK4C28xBTjWbtE1_CIUv-4lNS6SEMauJ8ZxL5s", "0.4 Cloud Fundamentals, IaC & FinOps"),
    # Database
    ("1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI", "0.1 Single-Node Database Fundamentals (SQL & ACID)"),
    # Frameworks, Frontend & Tech Stack
    ("19p1xvc54cTzRmdBTxolF1oezTDF4QTKamZoHQjRxG0Y", "0.1 Science of Backend Language Frameworks"),
    ("1sPeRsoNnr1bgwZJoFd5amaG9xxtD6uGcMpfXmQtXEuE", "0.2 Frontend & Design System Fundamentals"),
    ("1324TP0Ddn97tmI4bvRkkXQOVGVI_pyx5VhkEG6lpgR0", "0.3 Technology Stack Selection"),
    # Software Architecture & Principles
    ("1SxzJSuixNXHRsbFWQfgMoRJ4aaif8BduNH-GCHfAJg4", "0.1 System Requirements & SLA Thinking"),
    ("1wGZ5hVUlV5qhUde0p8dzkxc1EFZM0KqWG36YCzG0788", "0.2 Software Principles"),
    ("1Iv3bC7F_fAeaFgfPEOX4ZVgyrtI3-2DNI9uq1A6ZtO8", "0.3 Software Architecture and Modeling"),
    ("1_eMbYhKOQv-XKpoRPKChH9UYbxMplma6yAUJ4Tzz3o0", "0.4 Architecture Styles"),
    # Testing
    ("1UyspjMhlqqOSjb6vV-gC_yOthsm9BXHmL5uqkx444hU", "0.1 Testing & Load Testing for Backend Systems"),
    # 2. HLD
    ("1dRZWx-1mmDmLb41epL-5bw4kcMsxQrO3ygBW9XFmUkY", "0.0 HLD - Overview"),
    ("1-40t5YCmiSPNcqgeRs7SqSs2ksqkb6X1OhXXF384iyM", "2.10 Architecture (Chapter 1 Buildup)"),
    # Projects
    ("1hfMweC1KinPCvdBweqjDciGEOQ_aqRPIi7plHBDCn-U", "Step 10: Where Is My Food? Real-Time Tracking"),
    ("1WTgt5L52xijJm2DruhgMq-sIMRqvRT_RFOYk5IrJ5s0", "Step 11: Money. Payments, Idempotency and Hardening"),
    ("1CQQ0Eq6L9XxXiuGfbf9VHnRAU56zPY4UgtoYFgKF6uE", "Step 12: When Things Fail. Zones, Regions and Disaster Recovery"),
    ("1_N4pJbujHkD-m5aqmcDWRVO_Jnml84AMWIi76hLObQQ", "Step 13: Shipping Safely. CI/CD, Testing, Monitoring and Infrastructure as Code"),
    ("1ZWokeZKEMAptXO54T6-MB2poiv-BvoQvleDEruasQAo", "Step 14: Cost and Final Review. Cloud Cost Control and the Full Picture"),
]

# Create missing docs: (folder_id, title)
CREATES = [
    ("1XC3IeGRNmlFcJrBvbvqYcysurnk25cOh", "0.0 Projects - Overview"),
    ("1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "0.1 What Is a Server? (Hardware, OS Kernel, Ports & Request Lifecycle)"),
    ("1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "0.2 Processes, Threads, Context Switching & CPU Scheduling"),
    ("1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "0.3 Virtual Memory, Page Cache & Zero-Copy I/O"),
    ("1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "0.4 Concurrency, Locks, Mutexes & Deadlocks"),
    ("1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "0.5 Blocking vs. Non-Blocking I/O, epoll & Event Loops"),
    ("1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "0.6 Thread Pools, Async Workers & Server Capacity Limits"),
    ("1KO6p6AA4ihPY3T2S33o9syePQDgHHFsE", "0.7 Backend Socket Execution Patterns (Listener, Acceptor, Reader & Socket Sharding)"),
]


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
    p = SCRATCH / f"fix_land_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab t.0')


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def link_root_folders_in_master_outline():
    doc = json.loads(run_cmd(f"gdocs read {MASTER_DOC_ID} --json"))
    tab = next(t for t in doc["tabs"] if t["tabProperties"]["tabId"] == MASTER_TAB_ID)
    body = tab["documentTab"]["body"]["content"]
    # Check if already linked
    full_text = "".join(
        r.get("textRun", {}).get("content", "")
        for el in body[:8]
        if "paragraph" in el
        for r in el["paragraph"].get("elements", [])
    )
    if "Main Drive Folder:" in full_text:
        print("[MasterOutline] Root Drive folder links already present.")
        return

    # Insert right after "Master Hub Overview" paragraph (index of 3rd paragraph end or start)
    target_idx = None
    for el in body[:8]:
        if "paragraph" in el:
            txt = "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", [])).strip()
            if txt.startswith("This document is the single Master Outline"):
                target_idx = el["endIndex"]
                break
    if not target_idx:
        print("[MasterOutline] Could not find Master Hub Overview paragraph.")
        return

    line = (
        "Main Drive Folder: System Design (Root)  |  The Notebook  |  1. Fundamentals  |  2. HLD  |  Projects\n"
    )
    links = [
        ("System Design (Root)", "https://drive.google.com/drive/folders/1Am_toot7F1zKVB5rvvMPhuF_ewa3RnDR"),
        ("The Notebook", "https://drive.google.com/drive/folders/1c_UThjNvqRq1J-X69-JAXlpIv6uS2M1J"),
        ("1. Fundamentals", "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"),
        ("2. HLD", "https://drive.google.com/drive/folders/1XPcF27WhZi1ICS4LjfC0CrJURQdPYAeq"),
        ("Projects", "https://drive.google.com/drive/folders/1XC3IeGRNmlFcJrBvbvqYcysurnk25cOh"),
    ]
    ops = [
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": target_idx, "tabId": MASTER_TAB_ID}, "text": line}}},
        {
            "op": "raw",
            "raw_request": {
                "updateTextStyle": {
                    "range": {"startIndex": target_idx, "endIndex": target_idx + u16len(line) - 1, "tabId": MASTER_TAB_ID},
                    "textStyle": {
                        "fontSize": {"magnitude": 11, "unit": "PT"},
                        "weightedFontFamily": {"fontFamily": "Arial"},
                    },
                    "fields": "fontSize,weightedFontFamily",
                }
            },
        },
        {
            "op": "raw",
            "raw_request": {
                "updateTextStyle": {
                    "range": {"startIndex": target_idx, "endIndex": target_idx + u16len("Main Drive Folder:"), "tabId": MASTER_TAB_ID},
                    "textStyle": {"bold": True},
                    "fields": "bold",
                }
            },
        },
    ]
    for label, url in links:
        off = line.index(label)
        s = target_idx + u16len(line[:off])
        e = s + u16len(label)
        ops.append({
            "op": "raw",
            "raw_request": {
                "updateTextStyle": {
                    "range": {"startIndex": s, "endIndex": e, "tabId": MASTER_TAB_ID},
                    "textStyle": {"link": {"url": url}, "bold": True},
                    "fields": "link,bold",
                }
            },
        })
    p = SCRATCH / "master_root_links.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print("[MasterOutline]", run_cmd(f'gdocs mutate batch {MASTER_DOC_ID} -f "{p}" --tab {MASTER_TAB_ID}'))


def main():
    for item_id, new_name in RENAMES:
        run_cmd(f'gdocs mutate rename {item_id} "{new_name}"')
        print(f"[Renamed] {item_id} -> {new_name}", flush=True)
        time.sleep(0.5)

    created = []
    folder_cache = {}
    for folder_id, title in CREATES:
        if folder_id not in folder_cache:
            existing = json.loads(run_cmd(f"gdrive readonly ls {folder_id} --max 100 --json"))
            folder_cache[folder_id] = {it["name"]: it["id"] for it in existing}
        if title in folder_cache[folder_id]:
            did = folder_cache[folder_id][title]
            print(f"[Exists] {title} ({did})", flush=True)
        else:
            out = json.loads(run_cmd(f'gdocs mutate create --folder {folder_id} --pageless=false --title "{title}" --json'))
            did = out.get("document_id") or out.get("documentId") or out.get("id")
            set_landscape(did)
            print(f"[Created] {title} ({did})", flush=True)
            time.sleep(0.5)
        created.append({"folder_id": folder_id, "title": title, "doc_id": did})

    (Path(__file__).resolve().parent / "os_and_projects_docs_map.json").write_text(
        json.dumps(created, indent=2), encoding="utf-8"
    )
    link_root_folders_in_master_outline()


if __name__ == "__main__":
    main()
