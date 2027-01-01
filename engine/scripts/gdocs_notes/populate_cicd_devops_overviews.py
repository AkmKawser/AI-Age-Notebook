"""Populate 0.0 CI/CD & Deployment - Overview and 0.0 DevOps & SRE - Overview
with full Rule 97 compliance (Directory table, Diagram 1 + Cross-Topic Bridges,
Cross-Topic Connections table, and all 5 Lenses with #E0F2FE callouts).
Also updates 11. SDLC Overview (0.1-0.2 only), 14. Cloud Computing Overview title/bridges,
and 0.0 HLD - Overview Tier 2 Global Map.
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)
RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams"

CICD_OV = "1WkfDTwRrOznKPdpYIyuPozaSOr7Jdt-ASE2K0ZXESR4"
DEVOPS_OV = "1MEGXO9gh20BgcF_6vlXitxiVbo51yk1Ew3HkvqCr8qE"
SDLC_OV = "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8"
CLOUD_OV = "1MtjaUkBRzzyHvypGchm-SQ9MtaR54cjkPSEi7w7RLNk"
HLD_OV = "1dRZWx-1mmDmLb41epL-5bw4kcMsxQrO3ygBW9XFmUkY"

CICD_SUBTOPICS = [
    ("1", "0.1 Version Control, Git Workflows & Code Review", "https://docs.google.com/document/d/11sDS2l1ZWSMDvAWpRo9xjg5MqK-TM4ShWJmdCaZHfbA/edit"),
    ("2", "0.2 CI Pipelines & Build Automation", "https://docs.google.com/document/d/1x5kv3UcMYdJOK9uhvP-yknV6BTLjaWaNYJICKWmZoLA/edit"),
    ("3", "0.3 CD & Deployment Strategies", "https://docs.google.com/document/d/1CmmN_dR3V0C9nINCEziAe3SXMJir8QIZEarbyrqeohA/edit"),
    ("4", "0.4 Environments, Config & Release Governance", "https://docs.google.com/document/d/1lJj_pUHLQPkJPBMB7M13FrkK9ZYBY_-jpkHzguyQewg/edit"),
]

DEVOPS_SUBTOPICS = [
    ("1", "0.1 DevOps Foundations, Linux & Automation Scripting", "https://docs.google.com/document/d/124OQ8VRcm1fZm3t_XC2ls720suQYsuKwYoHWfqrXYfI/edit"),
    ("2", "0.2 Infrastructure as Code & Configuration Management", "https://docs.google.com/document/d/1Enrhg2sYvckpHJg5XO9pMjQ2cstTAEbTaMfhiRH97xU/edit"),
    ("3", "0.3 DevSecOps, Secrets & Supply Chain Security", "https://docs.google.com/document/d/1iXFsp-a_a2Ja_6NOsgGYU0brWuIOmpmnhbb7-yCQ2qk/edit"),
    ("4", "0.4 Observability, Monitoring, Incidents & Postmortems", "https://docs.google.com/document/d/1ONoW8NJJ14jrlZXV2K9xq3CIDFm5ucc_7WqzX2kUL4s/edit"),
]


def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout.strip()


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def mutate(doc_id: str, tab_id: str, ops: list, tag: str) -> None:
    p = SCRATCH / f"pop_{tag}_{doc_id[:8]}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run(f'gdocs mutate batch {doc_id} -f "{p}" --tab {tab_id}')
    p.unlink(missing_ok=True)


def build_full_overview(
    doc_id: str,
    title: str,
    intro: str,
    subtopics: list,
    diag1_png: str,
    how1: str,
    why_rel: str,
    depends_on: str,
    feeds_into: str,
    lenses: list,
) -> None:
    d = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    tab_id = d["tabs"][0]["tabProperties"]["tabId"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]
    end_idx = body[-1]["endIndex"] - 1
    if end_idx > 1:
        mutate(doc_id, tab_id, [{"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end_idx, "tabId": tab_id}}}}], "clr")

    # Insert Title + Sec 1 + Directory Table
    t_txt = f"{title}\n"
    h1_txt = "1. Sub-Topic Overview & Directory\n"
    intro_txt = f"{intro}\n"
    mutate(doc_id, tab_id, [
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": 1, "tabId": tab_id}, "text": t_txt + h1_txt + intro_txt}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": 1, "endIndex": 1 + u16len(t_txt), "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_1"}, "fields": "namedStyleType"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": 1 + u16len(t_txt), "endIndex": 1 + u16len(t_txt + h1_txt), "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 12, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": 1 + u16len(t_txt + h1_txt), "endIndex": u16len(t_txt + h1_txt + intro_txt), "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
        {"op": "raw", "raw_request": {"insertTable": {"location": {"index": 1 + u16len(t_txt + h1_txt + intro_txt), "tabId": tab_id}, "rows": 1 + len(subtopics), "columns": 3}}},
    ], "top")

    d2 = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    tbl = next(el for el in d2["tabs"][0]["documentTab"]["body"]["content"] if "table" in el)
    ops_tbl = [
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl["startIndex"], "tabId": tab_id}, "columnIndices": [0], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 48, "unit": "PT"}}, "fields": "width,widthType"}}},
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl["startIndex"], "tabId": tab_id}, "columnIndices": [1], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 480, "unit": "PT"}}, "fields": "width,widthType"}}},
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl["startIndex"], "tabId": tab_id}, "columnIndices": [2], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 120, "unit": "PT"}}, "fields": "width,widthType"}}},
    ]
    all_rows = [("#", "Sub-Topic Document", "Open")] + [(n, name, "Document") for n, name, _ in subtopics]
    for r_i in reversed(range(len(all_rows))):
        for c_i in reversed(range(3)):
            c_idx = tbl["table"]["tableRows"][r_i]["tableCells"][c_i]["content"][0]["startIndex"]
            txt = all_rows[r_i][c_i]
            ops_tbl.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": tab_id}, "text": txt}}})
            ts = {"fontSize": {"magnitude": 10.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (r_i == 0)}
            fields = "fontSize,weightedFontFamily,bold"
            if r_i > 0 and c_i == 2:
                ts["link"] = {"url": subtopics[r_i - 1][2]}
                fields += ",link"
            ops_tbl.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": tab_id}, "textStyle": ts, "fields": fields}}})
    mutate(doc_id, tab_id, ops_tbl, "dir")

    # Sections 2, 3, Cross-Topic Connections
    d3 = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    ins = d3["tabs"][0]["documentTab"]["body"]["content"][-1]["endIndex"] - 1
    h2 = "\n2. Relationship Map\n"
    im = "\n"
    cap = f"Diagram 1: {title.split('—')[0].replace('0.0', '').strip()} — Relationship Map & Cross-Topic Bridges.\n"
    hw1 = f"{how1}\n"
    h3 = "\n3. Relationship Map Explanation\n"
    why = f"{why_rel}\n"
    ct_h = "\nCross-Topic Connections (2-Tier Standard)\n"
    full = h2 + im + cap + hw1 + h3 + why + ct_h
    s_h2 = ins
    s_im = s_h2 + u16len(h2)
    s_cap = s_im + u16len(im)
    s_hw1 = s_cap + u16len(cap)
    s_h3 = s_hw1 + u16len(hw1)
    s_why = s_h3 + u16len(h3)
    s_ct = s_why + u16len(why)
    s_end = s_ct + u16len(ct_h)

    mutate(doc_id, tab_id, [
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins, "tabId": tab_id}, "text": full}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_h2 + 1, "endIndex": s_im, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_im, "endIndex": s_cap, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER"}, "fields": "alignment"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_cap, "endIndex": s_hw1, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_cap, "endIndex": s_hw1 - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,weightedFontFamily"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_hw1, "endIndex": s_h3 - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "backgroundColor": {"color": {"rgbColor": {"red": 0.8784, "green": 0.9490, "blue": 0.9961}}}}, "fields": "fontSize,weightedFontFamily,backgroundColor"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_hw1, "endIndex": s_hw1 + u16len("How to read Diagram 1:"), "tabId": tab_id}, "textStyle": {"bold": True}, "fields": "bold"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_h3 + 1, "endIndex": s_why, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_why, "endIndex": s_ct - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_ct + 1, "endIndex": s_end, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_3", "spaceAbove": {"magnitude": 10, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
        {"op": "raw", "raw_request": {"insertTable": {"location": {"index": s_end, "tabId": tab_id}, "rows": 2, "columns": 2}}},
        {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": s_im, "tabId": tab_id}, "uri": f"{RAW_BASE}/{diag1_png}", "objectSize": {"width": {"magnitude": 600, "unit": "PT"}, "height": {"magnitude": 264, "unit": "PT"}}}}},
    ], "sec23")

    d4 = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    tbl_ct = [el for el in d4["tabs"][0]["documentTab"]["body"]["content"] if "table" in el][1]
    ops_ct = [
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl_ct["startIndex"], "tabId": tab_id}, "columnIndices": [0], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 168, "unit": "PT"}}, "fields": "width,widthType"}}},
        {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": tbl_ct["startIndex"], "tabId": tab_id}, "columnIndices": [1], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": 480, "unit": "PT"}}, "fields": "width,widthType"}}},
    ]
    ct_rows = [("← Depends On (Incoming)", depends_on), ("→ Feeds Into (Outgoing)", feeds_into)]
    for r_i in reversed(range(2)):
        for c_i in reversed(range(2)):
            c_idx = tbl_ct["table"]["tableRows"][r_i]["tableCells"][c_i]["content"][0]["startIndex"]
            txt = ct_rows[r_i][c_i]
            ops_ct.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": tab_id}, "text": txt}}})
            ops_ct.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 10.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (c_i == 0)}, "fields": "fontSize,weightedFontFamily,bold"}}})
    mutate(doc_id, tab_id, ops_ct, "ct")

    # Append all 5 Lenses
    for l_title, png, w_pt, h_pt, diag_num, sc, how, steps in lenses:
        dc = json.loads(run(f"gdocs readonly read {doc_id} --json"))
        ins_at = dc["tabs"][0]["documentTab"]["body"]["content"][-1]["endIndex"] - 1
        lh = f"\n{l_title}\n"
        lsc = sc + "\n"
        lim = "\n"
        lcap = f"Diagram {diag_num}: {l_title.split('—', 1)[-1].strip()}.\n"
        lhw = how + "\n"
        lb = "".join(b[0] + b[1] + "\n" for b in steps)
        lfull = lh + lsc + lim + lcap + lhw + lb
        sh = ins_at
        ssc = sh + u16len(lh)
        sim = ssc + u16len(lsc)
        scap = sim + u16len(lim)
        shw = scap + u16len(lcap)
        sbul = shw + u16len(lhw)
        blen = u16len(lb)
        ops_l = [
            {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins_at, "tabId": tab_id}, "text": lfull}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": sh + 1, "endIndex": ssc, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ssc, "endIndex": sim - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": sim, "endIndex": scap, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER"}, "fields": "alignment"}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": scap, "endIndex": shw, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": scap, "endIndex": shw - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,weightedFontFamily"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": shw, "endIndex": sbul - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "backgroundColor": {"color": {"rgbColor": {"red": 0.8784, "green": 0.9490, "blue": 0.9961}}}}, "fields": "fontSize,weightedFontFamily,backgroundColor"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": shw, "endIndex": shw + u16len(f"How to read Diagram {diag_num}:"), "tabId": tab_id}, "textStyle": {"bold": True}, "fields": "bold"}}},
            {"op": "raw", "raw_request": {"createParagraphBullets": {"range": {"startIndex": sbul, "endIndex": sbul + blen, "tabId": tab_id}, "bulletPreset": "BULLET_DISC_CIRCLE_SQUARE"}}},
            {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": sbul, "endIndex": sbul + blen - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}},
        ]
        cur = sbul
        for b_bold, b_rest in steps:
            ops_l.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cur, "endIndex": cur + u16len(b_bold), "tabId": tab_id}, "textStyle": {"bold": True}, "fields": "bold"}}})
            cur += u16len(b_bold + b_rest + "\n")
        ops_l.append({"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": sim, "tabId": tab_id}, "uri": f"{RAW_BASE}/{png}", "objectSize": {"width": {"magnitude": w_pt, "unit": "PT"}, "height": {"magnitude": h_pt, "unit": "PT"}}}}})
        mutate(doc_id, tab_id, ops_l, f"l{diag_num}")
        time.sleep(0.3)
    print(f"[Populated Overview] {title} ({doc_id})", flush=True)


# 1. Populate 12. CI/CD & Deployment Overview
build_full_overview(
    CICD_OV,
    "0.0 12. CI/CD & Deployment — Overview & Relationship Map",
    "This folder covers the automated software delivery pipeline from Git commits and pull requests through CI build/test gates, CD release strategies (Rolling, Blue/Green, Canary), and environment parity (0.1–0.4).",
    CICD_SUBTOPICS,
    "ov_12_cicd_map.png",
    "How to read Diagram 1: Follow left to right from 0.1 Version Control & Code Review to 0.2 CI Pipelines and 0.3–0.4 CD & Environments, with incoming bridges from 10. Testing · 11. SDLC and outgoing bridges to 13. DevOps · 14. Cloud.",
    "Why they are related: Code changes enter through Git workflows (0.1), trigger automated CI builds and test gates (0.2), and deploy across staging and production using safe release strategies (0.3) and strict environment parity (0.4).",
    "10. Testing (unit, contract, and k6 load gates) and 11. SDLC (Agile sprint increments ready to ship).",
    "13. DevOps & SRE (IaC, DevSecOps, monitoring) and 14. Cloud Computing (Kubernetes, AWS, and hosting targets).",
    [
        ("4. Lens 1 — Follow a Commit From Git PR to Canary Production", "ov_12_cicd_flow.png", 600.0, 469.0, 2,
         "Imagine a developer opens a pull request for a checkout fix—how does it travel safely from Git to live users?",
         "How to read Diagram 2: Start at Developer Opens PR (0.1). Arrow 1 runs CI Build & Tests (0.2), arrow 2 promotes to Staging (0.4), and arrows 3–4 roll out Canary 5% (0.3) with Auto-Rollback.",
         [("1. PR & Code Review (0.1):", " Branch protection and peer review validate logic before merge."),
          ("2. CI Build & Artifact (0.2):", " Automated tests pass and produce one immutable Docker/build artifact."),
          ("3. Canary & Rollback (0.3, 0.4):", " Traffic shifts to 5% canary first with instant revert if errors spike.")]),
        ("5. Lens 2 — Follow the Data", "ov_12_cicd_lens2.png", 600.0, 319.0, 3,
         "Imagine source code becomes a running production container—how do commits turn into signed artifacts and live traffic?",
         "How to read Diagram 3: Follow arrow 1 from Git Commit (0.1) to CI Build + Test (0.2), arrow 2 to Artifact Registry, and arrow 3 to Canary Live (0.3).",
         [("1. Commit to Artifact (0.1, 0.2):", " Git SHA tags every build artifact so every release is traceable."),
          ("2. Promote Without Rebuilding (0.3, 0.4):", " The exact same tested artifact moves from staging to production.")]),
        ("6. Lens 3 — Follow a Failure", "ov_12_cicd_lens3.png", 600.0, 319.0, 4,
         "Imagine a merge conflict, failing CI test, or canary 5xx spike occurs—how does CI/CD block bad releases?",
         "How to read Diagram 4: Gate 1 catches merge conflicts; Core Handler blocks CI test failures (0.2) and triggers Canary Rollback (0.3).",
         [("1. Pre-Merge Gate (0.1, 0.2):", " Failing unit or contract tests block the PR before reaching main."),
          ("2. Canary Auto-Rollback (0.3):", " Health checks revert traffic to the previous stable version in seconds.")]),
        ("7. Lens 4 — Follow Scale & Cost (10× → 100×)", "ov_12_cicd_lens4.png", 600.0, 333.0, 5,
         "Imagine your team scales from 1 deploy/week to 100 deploys/day—how do CI/CD pipelines stay fast and affordable?",
         "How to read Diagram 5: Stage 1 (Manual FTP) -> Stage 2 (GitHub Actions) -> Stage 3 (Parallel CI + Canary + FinOps).",
         [("1. 100 Users (Manual):", " Simple manual deploys work for a solo prototype."),
          ("2. 10K–10M Users (Parallel CI + Canary):", " Build caching, test sharding, and automated canaries keep cycle time low.")]),
        ("8. Lens 5 — Follow a Code Change (Idea → Prod)", "ov_12_cicd_lens5.png", 600.0, 319.0, 6,
         "Imagine you update a CI workflow or deployment strategy itself—how do you roll out pipeline changes safely?",
         "How to read Diagram 6: PR Review (0.1) -> CI Matrix (0.2) -> Blue/Green (0.3) -> Live Prod, with Instant Revert.",
         [("1. Pipeline-as-Code (0.1, 0.2):", " CI/CD YAML files live in Git and pass matrix tests before merging."),
          ("2. Blue/Green Cutover (0.3):", " Switch traffic cleanly with zero downtime and instant fallback.")]),
    ],
)

# 2. Populate 13. DevOps & SRE Overview
build_full_overview(
    DEVOPS_OV,
    "0.0 13. DevOps & SRE — Overview & Relationship Map",
    "This folder covers infrastructure automation, Infrastructure as Code (Terraform/Ansible), DevSecOps supply-chain security, and SRE observability, alerting, and postmortems (0.1–0.4).",
    DEVOPS_SUBTOPICS,
    "ov_13_devops_map.png",
    "How to read Diagram 1: Follow left to right from 0.1–0.2 Automation & IaC through 0.3 DevSecOps to 0.4 SRE & Telemetry, with incoming bridge from 12. CI/CD & Deployment and outgoing bridges to 14. Cloud · 2.7 HLD.",
    "Why they are related: DevOps automates servers and infrastructure via code (0.1, 0.2), secures secrets and artifacts with DevSecOps (0.3), and closes the reliability loop with SLO monitoring and blameless postmortems (0.4).",
    "12. CI/CD & Deployment (build artifacts and release triggers) and 07. Security & IAM (least-privilege policies).",
    "14. Cloud Computing (AWS/GCP/Kubernetes execution) and 2.7 HLD Observability, Deployment & Operations.",
    [
        ("4. Lens 1 — Follow an Infra Change & Incident Through DevOps & SRE", "ov_13_devops_flow.png", 600.0, 469.0, 2,
         "Imagine an engineer provisions a new cluster and monitors production SLOs—how do automation, security, and SRE work together?",
         "How to read Diagram 2: Start at IaC & Automation (0.1, 0.2). Arrow 2 passes DevSecOps & Vault (0.3), arrow 3 applies to Live Infra (0.4), and arrows 4–5 trigger SLO Burn Alerts and Postmortems.",
         [("1. IaC & Automation (0.1, 0.2):", " Terraform and Ansible define repeatable infrastructure without manual click-ops."),
          ("2. DevSecOps & Secrets (0.3):", " Vault/KMS and SAST scans keep credentials out of Git and images."),
          ("3. SRE Telemetry & Postmortems (0.4):", " Error budgets trigger alerts and blameless reviews prevent repeat outages.")]),
        ("5. Lens 2 — Follow the Data", "ov_13_devops_lens2.png", 600.0, 319.0, 3,
         "Imagine an infrastructure change runs through Terraform, security checks, and live telemetry—how does operational state flow?",
         "How to read Diagram 3: Follow arrow 1 from IaC Diff (0.2) to Vault + SAST (0.3), arrow 2 to Cluster State (0.2), and arrow 3 to SLO Telemetry (0.4).",
         [("1. Declarative State (0.2, 0.3):", " Terraform plans compare desired state against live cloud state with injected secrets."),
          ("2. Closed-Loop Telemetry (0.4):", " Metrics, logs, and traces confirm every apply stays within SLO.")]),
        ("6. Lens 3 — Follow a Failure", "ov_13_devops_lens3.png", 600.0, 319.0, 4,
         "Imagine a secret is accidentally committed, config drifts, or an SLO error budget burns—how does DevOps & SRE respond?",
         "How to read Diagram 4: Gate 1 blocks leaked secrets (0.3); Core Handler detects config drift (0.2) and pages on SLO burn (0.4).",
         [("1. Shift-Left Secret Blocking (0.3):", " Pre-commit and CI scanners reject leaked keys immediately."),
          ("2. Drift Reconciliation & Paging (0.2, 0.4):", " GitOps/Terraform restores desired state while alerts page on-call.")]),
        ("7. Lens 4 — Follow Scale & Cost (10× → 100×)", "ov_13_devops_lens4.png", 600.0, 333.0, 5,
         "Imagine an organization grows from 1 server to 500 microservices—how do DevOps practices scale without linear headcount?",
         "How to read Diagram 5: Stage 1 (Shell Scripts) -> Stage 2 (Terraform + Alerts) -> Stage 3 (GitOps + SRE Ops + FinOps).",
         [("1. 100 Users (Shell Scripts):", " Ad-hoc scripts suffice for a couple of VMs."),
          ("2. 10K–10M Users (GitOps + SRE):", " Declarative IaC, automated remediation, and error budgets scale operations.")]),
        ("8. Lens 5 — Follow a Code Change (Idea → Prod)", "ov_13_devops_lens5.png", 600.0, 319.0, 6,
         "Imagine you update a Terraform module or alerting rule—how do you deploy DevOps changes safely?",
         "How to read Diagram 6: Terraform PR (0.2) -> DevSecOps Scan (0.3) -> Progressive Apply -> Live Prod, with State Revert.",
         [("1. Plan & Security Gate (0.2, 0.3):", " Review terraform plan output and tfsec findings in the PR."),
          ("2. Progressive Apply & Revert (0.2):", " Roll out to staging first with state-backed rollback.")]),
    ],
)

# 3. Clean 11. SDLC Overview (remove 0.3-0.7 rows from directory table, update Cross-Topic Connections & Diagram 1/2)
d_s = json.loads(run(f"gdocs readonly read {SDLC_OV} --json"))
s_tab = d_s["tabs"][0]["tabProperties"]["tabId"]
s_body = d_s["tabs"][0]["documentTab"]["body"]["content"]
s_tbl = next(el for el in s_body if "table" in el)
if len(s_tbl["table"]["tableRows"]) > 3:
    ops_del_rows = [
        {"op": "raw", "raw_request": {"deleteTableRow": {"tableCellLocation": {"tableStartLocation": {"index": s_tbl["startIndex"], "tabId": s_tab}, "rowIndex": r_i, "columnIndex": 0}}}}
        for r_i in reversed(range(3, len(s_tbl["table"]["tableRows"])))
    ]
    mutate(SDLC_OV, s_tab, ops_del_rows, "sdlc_rows")

# Update 11. SDLC Cross-Topic Connections text & Diagram 1/2
d_s2 = json.loads(run(f"gdocs readonly read {SDLC_OV} --json"))
s_body2 = d_s2["tabs"][0]["documentTab"]["body"]["content"]
s_imgs = [(el["startIndex"], el["endIndex"]) for el in s_body2 if "paragraph" in el for r in el["paragraph"].get("elements", []) if "inlineObjectElement" in r]
ops_s_img = []
if len(s_imgs) >= 2:
    # Replace Diagram 2 then Diagram 1 (higher index first)
    ops_s_img.extend([
        {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": s_imgs[1][0], "endIndex": s_imgs[1][1] - 1, "tabId": s_tab}}}},
        {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": s_imgs[1][0], "tabId": s_tab}, "uri": f"{RAW_BASE}/ov_11_sdlc_flow.png", "objectSize": {"width": {"magnitude": 600, "unit": "PT"}, "height": {"magnitude": 469, "unit": "PT"}}}}},
        {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": s_imgs[0][0], "endIndex": s_imgs[0][1] - 1, "tabId": s_tab}}}},
        {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": s_imgs[0][0], "tabId": s_tab}, "uri": f"{RAW_BASE}/ov_11_sdlc_map.png", "objectSize": {"width": {"magnitude": 600, "unit": "PT"}, "height": {"magnitude": 264, "unit": "PT"}}}}},
    ])
ops_s_img.extend([
    {"op": "raw", "raw_request": {"replaceAllText": {"containsText": {"text": "07. Security & IAM (DevSecOps checks), 08. Software Architecture (RFCs/ADRs), and 10. Testing (automated CI gates).", "matchCase": True}, "replaceText": "08. Software Architecture & Principles (0.1 Requirements, RFCs & ADRs).", "tabsCriteria": {"tabIds": [s_tab]}}}},
    {"op": "raw", "raw_request": {"replaceAllText": {"containsText": {"text": "12. Cloud Computing (deploying containers to Kubernetes/AWS) and 2.7 HLD Observability, Deployment & Operations.", "matchCase": True}, "replaceText": "12. CI/CD & Deployment (Code, Build & Release) and 13. DevOps & SRE (Automation & Ops).", "tabsCriteria": {"tabIds": [s_tab]}}}},
])
mutate(SDLC_OV, s_tab, ops_s_img, "sdlc_upd")
print("[Updated] 11. SDLC Overview (0.1-0.2 only)")

# 4. Update 14. Cloud Computing Overview title, Cross-Topic text & Diagram 1
d_c = json.loads(run(f"gdocs readonly read {CLOUD_OV} --json"))
c_tab = d_c["tabs"][0]["tabProperties"]["tabId"]
c_body = d_c["tabs"][0]["documentTab"]["body"]["content"]
c_imgs = [(el["startIndex"], el["endIndex"]) for el in c_body if "paragraph" in el for r in el["paragraph"].get("elements", []) if "inlineObjectElement" in r]
ops_c = []
if c_imgs:
    ops_c.extend([
        {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": c_imgs[0][0], "endIndex": c_imgs[0][1] - 1, "tabId": c_tab}}}},
        {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": c_imgs[0][0], "tabId": c_tab}, "uri": f"{RAW_BASE}/ov_12_cloud_map.png", "objectSize": {"width": {"magnitude": 600, "unit": "PT"}, "height": {"magnitude": 264, "unit": "PT"}}}}},
    ])
ops_c.extend([
    {"op": "raw", "raw_request": {"replaceAllText": {"containsText": {"text": "0.0 12. Cloud Computing", "matchCase": True}, "replaceText": "0.0 14. Cloud Computing", "tabsCriteria": {"tabIds": [c_tab]}}}},
    {"op": "raw", "raw_request": {"replaceAllText": {"containsText": {"text": "02. Operating Systems (Linux containers), 03. Networking (VPCs, DNS, ALB), 07. Security (IAM), and 11. SDLC (CI/CD).", "matchCase": True}, "replaceText": "12. CI/CD & Deployment (automated releases), 13. DevOps & SRE (IaC, DevSecOps, SLOs), and 03. Networking (VPCs, DNS).", "tabsCriteria": {"tabIds": [c_tab]}}}},
])
mutate(CLOUD_OV, c_tab, ops_c, "cloud_upd")
print("[Updated] 14. Cloud Computing Overview")

# 5. Refresh Tier 2 Global Map in 0.0 HLD - Overview
d_h = json.loads(run(f"gdocs readonly read {HLD_OV} --json"))
h_tab = d_h["tabs"][0]["tabProperties"]["tabId"]
h_body = d_h["tabs"][0]["documentTab"]["body"]["content"]
gm_idx = next(el.get("startIndex", 0) for el in h_body if "paragraph" in el and "System-Wide Cross-Topic Map" in "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", [])))
gm_img = next((el["startIndex"], el["endIndex"]) for el in h_body if el.get("startIndex", 0) > gm_idx and "paragraph" in el for r in el["paragraph"].get("elements", []) if "inlineObjectElement" in r)
mutate(HLD_OV, h_tab, [
    {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": gm_img[0], "endIndex": gm_img[1] - 1, "tabId": h_tab}}}},
    {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": gm_img[0], "tabId": h_tab}, "uri": f"{RAW_BASE}/ov_hld_global_map.png", "objectSize": {"width": {"magnitude": 648, "unit": "PT"}, "height": {"magnitude": 432, "unit": "PT"}}}}},
], "hld_gm")
print("[Updated] 0.0 HLD - Overview Tier 2 Global Map")
