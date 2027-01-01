"""Apply the 2-Tier Cross-Topic Relationship Standard (Rule 97) to all Google Docs Overviews:
- Tier 1: Update Diagram 1 with Cross-Topic Bridge PNG + add a clean 2-row
  'Cross-Topic Connections' table (Depends On / Feeds Into) in all 14 folder Overviews
  (01.-12. Fundamentals + 3. Projects).
- Tier 2: Add the Global 'System-Wide Cross-Topic Map' (ov_hld_global_map.png) to
  0.0 HLD - Overview (1dRZWx-1mmDmLb41epL-5bw4kcMsxQrO3ygBW9XFmUkY).
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams"
HLD_DOC_ID = "1dRZWx-1mmDmLb41epL-5bw4kcMsxQrO3ygBW9XFmUkY"

# (folder, doc_id, diag1_png, diag1_w, diag1_h, depends_on, feeds_into)
OVERVIEWS = [
    (
        "01. Data",
        "1a8JVatYJFv5XzLKvqWWqP0fsiOX8AyzGcBCYbPopB9g",
        "ov_01_data_map.png", 600.0, 264.0,
        "Client & App Payloads — JSON objects, media uploads, and domain events that need compact representation.",
        "04. API (wire payloads, DTOs), 05. Backend Communication Patterns (event schemas), and 06. Database (WAL & disk pages).",
    ),
    (
        "02. Operating Systems",
        "1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0",
        "ov_02_os_map.png", 600.0, 469.0,
        "01. Data — Binary buffers, memory pages, and file bytes managed by the OS kernel.",
        "03. Networking (sockets, epoll/kqueue), 06. Database (page cache & fsync), and 09. Frameworks (threads & event loops).",
    ),
    (
        "03. Networking",
        "1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg",
        "ov_03_networking_map.png", 600.0, 469.0,
        "02. Operating Systems — Kernel TCP/IP stack, socket queues, and non-blocking I/O (epoll).",
        "04. API (HTTPS, Load Balancers), 05. Backend Communication Patterns (WebSockets, gRPC), and 07. Security & IAM (TLS/mTLS).",
    ),
    (
        "04. API",
        "1NrS0ZWeRtBGtZZlkju5IhkX0YF-_dIvE30GNH6sgLiA",
        "ov_04_api_map.png", 600.0, 264.0,
        "01. Data (JSON/Protobuf) and 03. Networking (DNS, TCP, TLS, Load Balancers) to carry requests safely.",
        "05. Backend Communication Patterns (async jobs & webhooks), 07. Security & IAM (JWT/RBAC at the gateway), and 10. Testing (contract tests).",
    ),
    (
        "05. Backend Communication Design Patterns",
        "1QRIBhPubRxBDf1e40OAnn9p3TwiFrgeK5xqNhVn6_8I",
        "ov_05_bcp_map.png", 600.0, 264.0,
        "02. Operating Systems (async I/O), 03. Networking (HTTP/2, WebSockets), and 04. API (contracts & 202 Accepted).",
        "06. Database (Transactional Outbox), 08. Software Architecture (event-driven decoupling), and 2.5 HLD Messaging & Queues.",
    ),
    (
        "06. Database",
        "1jTUiBSlDKI_1WlcCwYsBa_hRqZfDBc6_0yQFfzU0mnI",
        "ov_06_database_map.png", 600.0, 264.0,
        "01. Data (encoding & compression) and 02. Operating Systems (virtual memory page cache, SSD fsync).",
        "2.3 HLD Scaling Databases (sharding & replication), 2.4 HLD Distributed Caching (Redis), and 3. Projects.",
    ),
    (
        "07. Security and IAM",
        "18a-cHuwQOf_36V9vtx3LJ0xIgQLAKj12Q5wV5dECGyg",
        "ov_07_security_map.png", 600.0, 264.0,
        "03. Networking (TLS 1.3, HTTPS) and 04. API (API Gateway auth middleware & headers).",
        "11. SDLC (DevSecOps & secret scanning), 12. Cloud Computing (IAM least privilege), and all HLD pillars.",
    ),
    (
        "08. Software Architecture & Principles",
        "1XrMioKJ1TpE71mQS-RQaEuKuEi1XGo6uXAir5GQxRQ8",
        "ov_08_arch_map.png", 600.0, 264.0,
        "04. API (service contracts), 05. Backend Communication Patterns (async boundaries), and 06. Database (data ownership).",
        "09. Frameworks & Tech Stack (code structure) and 2.1–2.8 HLD (evolving monoliths into distributed systems).",
    ),
    (
        "09. Frameworks, Frontend & Tech Stack",
        "1ucxhmKQjyQIve7-09H7640NMla8CCBydbFL_VhYggnI",
        "ov_09_frameworks_map.png", 600.0, 264.0,
        "02. Operating Systems (event loops vs. thread pools), 04. API (REST/GraphQL), and 08. Software Architecture (clean boundaries).",
        "10. Testing (unit/integration suites), 11. SDLC (CI builds), and 3. Projects (building FoodTown & TinyLink).",
    ),
    (
        "10. Testing",
        "1EC0wLvEJDLHOle2Bo7ym5YabZhhDr5-Ym_CTrXd2wkM",
        "ov_10_testing_map.png", 600.0, 264.0,
        "04. API (OpenAPI contracts), 06. Database (Testcontainers), and 09. Frameworks (app services under test).",
        "11. SDLC (CI/CD quality gates), 12. Cloud Computing (canary & load verification), and 2.6 HLD Resilience (chaos testing).",
    ),
    (
        "11. SDLC",
        "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8",
        "ov_11_sdlc_map.png", 600.0, 264.0,
        "07. Security & IAM (DevSecOps checks), 08. Software Architecture (RFCs/ADRs), and 10. Testing (automated CI gates).",
        "12. Cloud Computing (deploying containers to Kubernetes/AWS) and 2.7 HLD Observability, Deployment & Operations.",
    ),
    (
        "12. CI/CD & Deployment",
        "1WkfDTwRrOznKPdpYIyuPozaSOr7Jdt-ASE2K0ZXESR4",
        "ov_12_cicd_map.png", 600.0, 264.0,
        "10. Testing (unit, contract, and k6 load gates) and 11. SDLC (Agile sprint increments ready to ship).",
        "13. DevOps & SRE (IaC, DevSecOps, monitoring) and 14. Cloud Computing (Kubernetes, AWS, and hosting targets).",
    ),
    (
        "13. DevOps & SRE",
        "1MEGXO9gh20BgcF_6vlXitxiVbo51yk1Ew3HkvqCr8qE",
        "ov_13_devops_map.png", 600.0, 264.0,
        "12. CI/CD & Deployment (build artifacts and release triggers) and 07. Security & IAM (least-privilege policies).",
        "14. Cloud Computing (AWS/GCP/Kubernetes execution) and 2.7 HLD Observability, Deployment & Operations.",
    ),
    (
        "14. Cloud Computing",
        "1MtjaUkBRzzyHvypGchm-SQ9MtaR54cjkPSEi7w7RLNk",
        "ov_12_cloud_map.png", 600.0, 264.0,
        "12. CI/CD & Deployment (automated releases), 13. DevOps & SRE (IaC, DevSecOps, SLOs), and 03. Networking (VPCs, DNS).",
        "2.2–2.7 HLD Pillars (multi-AZ scaling, auto-scaling, FinOps) and 3. Projects (production deployment).",
    ),
    (
        "3. Projects",
        "17Y_gEChR1se75zkflVool1hzxDBDVDODMGz7ILEYgc4",
        "ov_13_projects_map.png", 600.0, 264.0,
        "All 12 Fundamentals Pillars (01–12) and all 9 HLD Pillars (2.1–2.9).",
        "End-to-End System Design Mastery (FoodTown, TinyLink, and production interview blueprints).",
    ),
]


def run_cmd(cmd: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("RATE_LIMIT_EXCEEDED" in err or "rateLimitExceeded" in err or "502" in err or "connectex" in err) and attempt < retries - 1:
            wait = (20 if "rate" in err.lower() else 3) * (attempt + 1)
            print(f"[Retry] Waiting {wait}s...", flush=True)
            time.sleep(wait)
            continue
        raise RuntimeError(f"Command failed: {cmd}\n{err}")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def mutate(doc_id: str, tab_id: str, ops: list, tag: str) -> None:
    p = SCRATCH / f"ct_{tag}_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_cmd(f'gdocs mutate batch {doc_id} -f "{p}" --tab {tab_id}')


def find_el_by_prefix(body: list, prefix: str) -> int | None:
    for el in body:
        if "paragraph" in el:
            txt = "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", [])).strip()
            if txt.startswith(prefix):
                return el["startIndex"]
    return None


def update_overview_doc(folder: str, doc_id: str, d1_png: str, d1_w: float, d1_h: float, depends_on: str, feeds_into: str) -> None:
    d = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
    tab_id = d["tabs"][0]["tabProperties"]["tabId"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]

    imgs = [
        (el["startIndex"], el["endIndex"])
        for el in body
        if "paragraph" in el
        for r in el["paragraph"].get("elements", [])
        if "inlineObjectElement" in r
    ]
    ct_start = find_el_by_prefix(body, "Cross-Topic Connections")
    sec4_start = find_el_by_prefix(body, "4. ")
    end_idx = body[-1]["endIndex"] - 1

    # Step 1: Remove old Cross-Topic Connections section if present, insert new heading + 2x2 table, and replace Diagram 1
    ops = []
    if ct_start is not None:
        del_end = sec4_start if (sec4_start is not None and sec4_start > ct_start) else end_idx
        ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": ct_start, "endIndex": del_end, "tabId": tab_id}}}})
        ins_at = ct_start
    else:
        ins_at = sec4_start if sec4_start is not None else end_idx

    hdr = "Cross-Topic Connections (2-Tier Standard)\n"
    ops.extend([
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins_at, "tabId": tab_id}, "text": hdr}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins_at, "endIndex": ins_at + u16len(hdr), "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_3", "spaceAbove": {"magnitude": 10, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"insertTable": {"location": {"index": ins_at + u16len(hdr), "tabId": tab_id}, "rows": 2, "columns": 2}}},
    ])

    if imgs:
        d1s, d1e = imgs[0]
        ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": d1s, "endIndex": d1e - 1, "tabId": tab_id}}}})
        ops.append({"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": d1s, "tabId": tab_id}, "uri": f"{RAW_BASE}/{d1_png}", "objectSize": {"width": {"magnitude": d1_w, "unit": "PT"}, "height": {"magnitude": d1_h, "unit": "PT"}}}}})

    mutate(doc_id, tab_id, ops, "s1")

    # Step 2: Read doc to locate the newly inserted 2x2 table and populate + style cells
    d2 = json.loads(run_cmd(f"gdocs readonly read {doc_id} --json"))
    body2 = d2["tabs"][0]["documentTab"]["body"]["content"]
    ct_idx = find_el_by_prefix(body2, "Cross-Topic Connections")
    tbl_el = next(el for el in body2 if "table" in el and el["startIndex"] > ct_idx)
    tbl_start = tbl_el["startIndex"]

    rows = [
        ("← Depends On (Incoming)", depends_on),
        ("→ Feeds Into (Outgoing)", feeds_into),
    ]
    ops2 = [
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl_start, "tabId": tab_id}, "columnIndices": [0], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 168, "unit": "PT"}}, "fields": "width,widthType"}}},
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl_start, "tabId": tab_id}, "columnIndices": [1], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 480, "unit": "PT"}}, "fields": "width,widthType"}}},
    ]
    # Populate from bottom-right to top-left so earlier indices stay valid!
    for r_i in reversed(range(2)):
        for c_i in reversed(range(2)):
            cell_idx = tbl_el["table"]["tableRows"][r_i]["tableCells"][c_i]["content"][0]["startIndex"]
            txt = rows[r_i][c_i]
            ops2.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": cell_idx, "tabId": tab_id}, "text": txt}}})
            style = {"fontSize": {"magnitude": 10.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (c_i == 0)}
            ops2.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cell_idx, "endIndex": cell_idx + u16len(txt), "tabId": tab_id}, "textStyle": style, "fields": "fontSize,weightedFontFamily,bold"}}})

    mutate(doc_id, tab_id, ops2, "s2")
    print(f"[Updated Tier 1] {folder} ({doc_id})", flush=True)


def update_hld_global_map() -> None:
    d = json.loads(run_cmd(f"gdocs readonly read {HLD_DOC_ID} --json"))
    tab_id = d["tabs"][0]["tabProperties"]["tabId"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]

    existing = find_el_by_prefix(body, "System-Wide Cross-Topic Map")
    lenses_idx = find_el_by_prefix(body, "The 5 System Design Lenses")
    if lenses_idx is None:
        raise RuntimeError("Could not find 'The 5 System Design Lenses' in 0.0 HLD - Overview")

    ops = []
    if existing is not None:
        ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": existing, "endIndex": lenses_idx, "tabId": tab_id}}}})
        ins_at = existing
    else:
        ins_at = lenses_idx

    h_txt = "System-Wide Cross-Topic Map (All 12 Fundamentals → HLD → Projects)\n"
    im_txt = "\n"
    cap_txt = "Diagram (Tier 2 Global Map): How all 12 Fundamentals pillars connect to each other and converge into 2. HLD and 3. Projects.\n"
    how_txt = (
        "How to read this Global Map: Read top to bottom across three Fundamentals layers—Layer 1 (Data, OS, Networking) "
        "powers Layer 2 (API, Backend Communication, Security), which combines with Layer 3 (Database, Architecture, Stack, Testing, SDLC, Cloud) "
        "to build distributed systems in 2. High-Level Design (HLD) and 3. Projects.\n"
    )
    full = h_txt + im_txt + cap_txt + how_txt

    s_h = ins_at
    s_im = s_h + u16len(h_txt)
    s_cap = s_im + u16len(im_txt)
    s_how = s_cap + u16len(cap_txt)
    s_end = s_how + u16len(how_txt)

    ops.extend([
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins_at, "tabId": tab_id}, "text": full}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_h, "endIndex": s_im, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_im, "endIndex": s_cap, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_cap, "endIndex": s_how, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_cap, "endIndex": s_how - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,weightedFontFamily"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_how, "endIndex": s_end, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 125, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_how, "endIndex": s_end - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "backgroundColor": {"color": {"rgbColor": {"red": 0.8784, "green": 0.9490, "blue": 0.9961}}}}, "fields": "fontSize,weightedFontFamily,backgroundColor"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_how, "endIndex": s_how + u16len("How to read this Global Map:"), "tabId": tab_id}, "textStyle": {"bold": True}, "fields": "bold"}}},
        {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": s_im, "tabId": tab_id}, "uri": f"{RAW_BASE}/ov_hld_global_map.png", "objectSize": {"width": {"magnitude": 648, "unit": "PT"}, "height": {"magnitude": 432, "unit": "PT"}}}}},
    ])
    mutate(HLD_DOC_ID, tab_id, ops, "hld")
    print(f"[Updated Tier 2] 0.0 HLD - Overview ({HLD_DOC_ID})", flush=True)


def main() -> None:
    for row in OVERVIEWS:
        update_overview_doc(*row)
        time.sleep(0.4)
    update_hld_global_map()


if __name__ == "__main__":
    main()
