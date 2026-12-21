"""Upgrade 0.0 CI/CD & Deployment - Overview (1WkfDTwRrOznKPdpYIyuPozaSOr7Jdt-ASE2K0ZXESR4)
to 100% latest universal-rule compliance (Rules 44, 54, 56, 58, 64, 83, 86, 88, 97, 100, 101, 102).
"""

import json
import re
import subprocess
from pathlib import Path

DOC_ID = "1WkfDTwRrOznKPdpYIyuPozaSOr7Jdt-ASE2K0ZXESR4"
TAB_ID = "t.0"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)

SLATE = {"red": 0.0588, "green": 0.0902, "blue": 0.1647}   # #0F172A
WHITE = {"red": 1.0, "green": 1.0, "blue": 1.0}            # #FFFFFF
TEAL = {"red": 0.0510, "green": 0.5804, "blue": 0.5333}    # #0D9488
YELLOW_TXT = {"red": 0.9922, "green": 0.8784, "blue": 0.2784} # #FDE047
YELLOW_BG = {"red": 1.0, "green": 0.9608, "blue": 0.6157}  # #FFF59D (Rule 58)
NAVY = {"red": 0.1216, "green": 0.2314, "blue": 0.5412}    # #1F3B8A
H2_BG = {"red": 0.9490, "green": 0.9608, "blue": 0.9804}   # #F2F5FA
H2_BORDER = {"color": {"color": {"rgbColor": {"red": 0.2784, "green": 0.3294, "blue": 0.4118}}}, "dashStyle": "SOLID", "padding": {"magnitude": 6, "unit": "PT"}, "width": {"magnitude": 4.5, "unit": "PT"}}
HDR_RGB = {"red": 0.2784, "green": 0.3294, "blue": 0.4118} # #475469
ZEBRA_RGB = {"red": 0.9490, "green": 0.9608, "blue": 0.9804}
INDIGO = {"red": 0.1882, "green": 0.1804, "blue": 0.5098}  # #302E82 (Rule 64)
BLUE = {"red": 0.1137, "green": 0.3059, "blue": 0.8471}    # #1D4ED8 (Rule 83)
BODY = {"red": 0.1176, "green": 0.1608, "blue": 0.2314}    # #1E293B
CAP = {"red": 0.3490, "green": 0.4000, "blue": 0.4706}     # #596678
DIAG_BG = {"red": 0.8784, "green": 0.9490, "blue": 0.9961} # #E0F2FE (Rule 88)
DIAG_BORDER = {"color": {"color": {"rgbColor": {"red": 0.0078, "green": 0.5176, "blue": 0.7804}}}, "dashStyle": "SOLID", "padding": {"magnitude": 6, "unit": "PT"}, "width": {"magnitude": 3.5, "unit": "PT"}}
DESC_BG = {"red": 0.9725, "green": 0.9804, "blue": 0.9882} # #F8FAFC (Rule 100)
DESC_BORDER = {"color": {"color": {"rgbColor": {"red": 0.3922, "green": 0.4549, "blue": 0.5451}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 3.5, "unit": "PT"}}
CELL_BORDER = {"color": {"color": {"rgbColor": {"red": 0.7961, "green": 0.8353, "blue": 0.8824}}}, "width": {"magnitude": 0.5, "unit": "PT"}, "dashStyle": "SOLID"}
TOP_PAD = {"color": {"color": {"rgbColor": SLATE}}, "width": {"magnitude": 0.5, "unit": "PT"}, "padding": {"magnitude": 10, "unit": "PT"}, "dashStyle": "SOLID"}
BOT_TEAL = {"color": {"color": {"rgbColor": TEAL}}, "width": {"magnitude": 4, "unit": "PT"}, "padding": {"magnitude": 10, "unit": "PT"}, "dashStyle": "SOLID"}

DESCRIPTIONS = {
    1: (
        "Diagram 1 Description: This Relationship Map shows how the four sub-topics inside 12. CI/CD & Deployment work together, plus where this folder connects externally. "
        "Inside the dashed box, 0.1 Version Control (Git branches and pull request reviews) triggers arrow 1 into 0.2 CI Pipelines (automated builds, tests, and immutable artifacts), which then sends arrow 2 to 0.3–0.4 CD & Environments (staging parity and canary/blue-green releases). "
        "Outside the box sit two Cross-Topic Bridge badges: on the left, 10. Testing and 11. SDLC power the pipeline (feeding automated test gates and sprint-ready increments upward); on the right, this folder feeds 13. DevOps & SRE and 14. Cloud Computing (handing release artifacts to IaC, monitoring, and cloud clusters). "
        "Without 0.1 and 0.2, untested code could deploy straight to users; without the bridges, CI/CD would run in isolation from tests and production infrastructure. "
        "Takeaway: Version Control triggers CI, CI creates trusted artifacts, and CD deploys them safely into DevOps/Cloud environments."
    ),
    2: (
        "Diagram 2 Description: This vertical Lens 1 flow traces a single developer's pull request from code review all the way to live canary traffic. "
        "At the top, the Developer Opens PR (0.1, triggering peer review and branch protection). "
        "Arrow 1 (Automated CI Gates) runs the CI Build & Tests box (0.2), which compiles code, runs unit/contract tests, and produces one immutable artifact (a locked, versioned package or Docker image). "
        "Arrow 2 (Promote to Staging) deploys that exact artifact into Env Parity & Config (0.4, matching production settings without rebuilding). "
        "Finally, arrows 3 and 4 split into two parallel safety mechanisms: Canary 5% (Blue/Green & Canary load balancer routing only a tiny fraction of live users to the new build) and Auto-Rollback (Feature Flags and instant revert if error rates rise). "
        "Without staging parity or canary rollouts, a hidden bug would hit 100% of users at once. "
        "Takeaway: Ship every commit through automated tests, staging parity, and a small canary slice before full rollout."
    ),
    3: (
        "Diagram 3 Description: This Lens 2 round-trip diagram follows how code and release data transform from commit to live production. "
        "Arrow 1 carries the Git Commit (0.1, tagged with a unique commit SHA) into CI Build & Test (0.2), where source code becomes a tested binary or Docker image. "
        "Arrow 2 (Persist) stores that immutable image inside the Artifact Registry (a versioned warehouse for release packages so you never rebuild the same code twice). "
        "Arrow 3 returns the exact same signed artifact to Canary Live (0.3), stripping dev/test clutter and keeping only production runtime config. "
        "If teams rebuilt code separately for staging and production, subtle dependency mismatches would sneak bugs past tests. "
        "Takeaway: Build once, tag with the Git SHA, store in an artifact registry, and promote the exact same package everywhere."
    ),
    4: (
        "Diagram 4 Description: This Lens 3 early-exit funnel shows how CI/CD stops broken changes at three progressively stricter gates before users feel them. "
        "Incoming commits pass through arrow 1 into Edge / Gate 1 (representing pre-merge checks). If a merge conflict or branch-protection check fails, the red X stops it immediately before wasting CI compute. "
        "Valid changes proceed along arrow 2 into the Core Handler (CI build and live canary verification). If automated tests fail (0.2) or live canary error rates spike (0.3), the second red X halts promotion and triggers an automated rollback to the previous known-good release. "
        "Without these gates, one bad commit could break main for the whole team or take down production during peak traffic. "
        "Takeaway: Catch failures as far left as possible (pre-merge first, CI second, auto-rollback canary third)."
    ),
    5: (
        "Diagram 5 Description: This Lens 4 growth ladder compares how CI/CD pipelines evolve from a solo prototype to a large engineering organization. "
        "Stage 1 (100 Users — Manual FTP) works for one developer pushing simple files, though it is error-prone and leaves zero audit trail. "
        "At the bottleneck arrow, teams adopt Stage 2 (10K Users — GitHub Actions), automating builds and tests on every pull request. "
        "At 100x growth, Stage 3 (10M Users — Parallel CI + Canary) adds build caching, test sharding (splitting slow test suites across parallel workers), and progressive canary rollouts, governed by arrow 3 (FinOps Cost Guardrails tracking runner minutes and cache hit rates). "
        "Without caching and parallelization, CI queues grow slow and expensive as team size scales. "
        "Takeaway: Automate early with GitHub Actions, then optimize speed and runner cost with caching and parallel shards."
    ),
    6: (
        "Diagram 6 Description: This Lens 5 pipeline shows how changes to the CI/CD workflow itself (YAML files, build images, or deploy rules) are shipped safely using a rollback loop. "
        "Changes start at 1. Plan & PR (0.1, pipeline-as-code stored in Git with peer review). "
        "The blue CI arrow runs a CI Matrix (0.2, testing the updated workflow against multiple environments or services). "
        "The green deploy arrow promotes the change through Blue/Green cutover (0.3, running the new workflow side-by-side with the old one before switching 100% of traffic to Live Prod). "
        "If an error spike happens, the dashed red return loop triggers Instant Revert inside the Safety Loop box, switching back to the previous pipeline version with zero downtime. "
        "Takeaway: Treat CI/CD configs just like production code—review them in Git, test in a matrix, and keep instant revert ready."
    ),
}

YELLOW_PHRASES = [
    "one immutable artifact",
    "Promote Without Rebuilding",
    "exact same tested artifact",
    "Health checks revert traffic",
    "Build caching, test sharding",
    "Switch traffic cleanly with zero downtime",
]


def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout.strip()


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def mutate(ops: list, tag: str) -> None:
    p = SCRATCH / f"cicd_{tag}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run(f'gdocs mutate batch {DOC_ID} -f "{p}" --tab {TAB_ID}')
    p.unlink(missing_ok=True)


# 1. Rule 101: Upgrade H1 to seamless Style D centered banner (\v soft break) + Yellow #FDE047 subtitle
d0 = json.loads(run(f"gdocs readonly read {DOC_ID} --json"))
b0 = d0["tabs"][0]["documentTab"]["body"]["content"]
h1 = next(el for el in b0 if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_1")
title = "0.0 12. CI/CD & Deployment — Overview & Relationship Map"
sub = "1. Fundamentals  ·  Folder Overview (5-Lens Standard)"
combined = f"{title}\v{sub}"
mutate([
    {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": h1["startIndex"], "endIndex": h1["endIndex"] - 1, "tabId": TAB_ID}}}},
    {"op": "raw", "raw_request": {"insertText": {"location": {"index": h1["startIndex"], "tabId": TAB_ID}, "text": combined}}},
    {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": h1["startIndex"], "endIndex": h1["startIndex"] + u16len(combined) + 1, "tabId": TAB_ID}, "paragraphStyle": {"namedStyleType": "HEADING_1", "alignment": "CENTER", "lineSpacing": 135, "shading": {"backgroundColor": {"color": {"rgbColor": SLATE}}}, "borderTop": TOP_PAD, "borderBottom": BOT_TEAL, "spaceAbove": {"magnitude": 8, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "namedStyleType,alignment,lineSpacing,shading,borderTop,borderBottom,spaceAbove,spaceBelow"}}},
    {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": h1["startIndex"], "endIndex": h1["startIndex"] + u16len(title), "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 20, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": WHITE}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,weightedFontFamily"}}},
    {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": h1["startIndex"] + u16len(title) + 1, "endIndex": h1["startIndex"] + u16len(combined), "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": YELLOW_TXT}}, "backgroundColor": {}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,backgroundColor,weightedFontFamily"}}},
], "h1")
print("[1/4] Applied Rule 101 Style D seamless centered banner + yellow subtitle")

# 2. Rule 100: Insert Diagram 1..6 Description blocks beneath each How to read Diagram N: (idempotent, highest -> lowest)
d1 = json.loads(run(f"gdocs readonly read {DOC_ID} --json"))
b1 = d1["tabs"][0]["documentTab"]["body"]["content"]
existing = {int(m.group(1)) for el in b1 if "paragraph" in el for m in [re.match(r"^Diagram (\d+) Description:", para_text(el))] if m}
targets = [(int(m.group(1)), el["endIndex"]) for el in b1 if "paragraph" in el for m in [re.match(r"^How to read Diagram (\d+):", para_text(el))] if m and int(m.group(1)) not in existing]
targets.sort(key=lambda x: x[1], reverse=True)
ops_d = []
for num, ins_idx in targets:
    txt = DESCRIPTIONS[num] + "\n"
    end_idx = ins_idx + u16len(txt)
    lead = f"Diagram {num} Description:"
    ops_d.extend([
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins_idx, "tabId": TAB_ID}, "text": txt}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins_idx, "endIndex": end_idx, "tabId": TAB_ID}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 122, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}, "shading": {"backgroundColor": {"color": {"rgbColor": DESC_BG}}}, "borderLeft": DESC_BORDER}, "fields": "namedStyleType,lineSpacing,spaceAbove,spaceBelow,shading,borderLeft"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins_idx, "endIndex": end_idx - 1, "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": False, "foregroundColor": {"color": {"rgbColor": BODY}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}},
        {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins_idx, "endIndex": ins_idx + u16len(lead), "tabId": TAB_ID}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO}}}, "fields": "bold,foregroundColor"}}},
    ])
    for m in re.finditer(r"\([^()]{2,}\)", DESCRIPTIONS[num]):
        ops_d.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins_idx + u16len(DESCRIPTIONS[num][:m.start()]), "endIndex": ins_idx + u16len(DESCRIPTIONS[num][:m.end()]), "tabId": TAB_ID}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE}}}, "fields": "foregroundColor"}}})
for i in range(0, len(ops_d), 120):
    mutate(ops_d[i:i + 120], f"d100_{i}")
print(f"[2/4] Inserted {len(targets)} Rule 100 Diagram Description blocks")

# 3. Rule 44: Ensure blank NORMAL_TEXT spacer paragraph after every table
d2 = json.loads(run(f"gdocs readonly read {DOC_ID} --json"))
b2 = d2["tabs"][0]["documentTab"]["body"]["content"]
blk_ops = []
for i, el in enumerate(b2):
    if "table" in el and i + 1 < len(b2):
        nxt = b2[i + 1]
        if "paragraph" in nxt and para_text(nxt).strip() != "":
            blk_ops.append((nxt["startIndex"], "insert"))
        elif "paragraph" in nxt and nxt["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "") != "NORMAL_TEXT":
            blk_ops.append((nxt["startIndex"], "reset"))
blk_ops.sort(key=lambda x: x[0], reverse=True)
ops_sp = []
for idx, kind in blk_ops:
    if kind == "insert":
        ops_sp.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": idx, "tabId": TAB_ID}, "text": "\n"}}})
    ops_sp.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": idx, "endIndex": idx + 1, "tabId": TAB_ID}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}})
if ops_sp:
    mutate(ops_sp, "sp")
print(f"[3/4] Applied {len(blk_ops)} Rule 44 NORMAL_TEXT table spacer fixes")

# 4. Full style pass (Rules 54, 56, 58, 64, 83, 88) — fresh live read
d3 = json.loads(run(f"gdocs readonly read {DOC_ID} --json"))
b3 = d3["tabs"][0]["documentTab"]["body"]["content"]
ops_st = []
blue_c = 0
yellow_c = 0
for el in b3:
    if "paragraph" not in el:
        continue
    s, e = el["startIndex"], el["endIndex"]
    st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
    txt = para_text(el)
    if not txt:
        continue
    if st == "HEADING_2":
        ops_st.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": H2_BG}}}, "borderLeft": H2_BORDER, "spaceAbove": {"magnitude": 18, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "shading,borderLeft,spaceAbove,spaceBelow"}}})
        ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt), "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 14, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": NAVY}}}, "fields": "fontSize,bold,foregroundColor"}}})
    elif st == "HEADING_3":
        ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt), "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 12, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO}}}, "fields": "fontSize,bold,foregroundColor"}}})
    elif re.match(r"^Diagram \d+:", txt):
        ops_st.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}})
        ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt), "tabId": TAB_ID}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": CAP}}}, "fields": "italic,fontSize,foregroundColor"}}})
    elif st == "NORMAL_TEXT":
        if txt.startswith("How to read Diagram"):
            ops_st.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": DIAG_BG}}}, "borderLeft": DIAG_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "shading,borderLeft,spaceAbove,spaceBelow"}}})
            ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt), "tabId": TAB_ID}, "textStyle": {"bold": False, "fontSize": {"magnitude": 11, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY}}}, "fields": "bold,fontSize,foregroundColor"}}})
            c = txt.find(":") + 1
            if c > 0:
                ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt[:c]), "tabId": TAB_ID}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO}}}, "fields": "bold,foregroundColor"}}})
        elif txt.startswith(("Why they are related:", "1. ", "2. ", "3. ", "4. ")):
            c = txt.find(":") + 1
            if 0 < c < 50:
                ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt[:c]), "tabId": TAB_ID}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO}}}, "fields": "bold,foregroundColor"}}})
        if not txt.startswith(("How to read Diagram", "Diagram ")):
            for phrase in YELLOW_PHRASES:
                idx = txt.lower().find(phrase.lower())
                if idx != -1:
                    ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + u16len(txt[:idx]), "endIndex": s + u16len(txt[:idx + len(phrase)]), "tabId": TAB_ID}, "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_BG}}}, "fields": "backgroundColor"}}})
                    yellow_c += 1
        # Rule 83: Blue (#1D4ED8) on EVERY inline (...)
        for m in re.finditer(r"\([^()]{2,}\)", txt):
            ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + u16len(txt[:m.start()]), "endIndex": s + u16len(txt[:m.end()]), "tabId": TAB_ID}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE}}}, "fields": "foregroundColor"}}})
            blue_c += 1

# Rule 56: Style both tables (648pt Landscape, #475469 Bold White headers, #F2F5FA zebra, Bold Indigo Col 0)
tbls = [el for el in b3 if "table" in el]
for ti, tbl in enumerate(tbls):
    t_start = tbl["startIndex"]
    ncols = len(tbl["table"]["tableRows"][0]["tableCells"])
    widths = [48, 480, 120] if ncols == 3 else [168, 480]
    for ci, w_pt in enumerate(widths):
        ops_st.append({"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "columnIndices": [ci], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}}, "fields": "width,widthType"}}})
    ops_st.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "tableCellStyle": {"contentAlignment": "MIDDLE", "borderTop": CELL_BORDER, "borderBottom": CELL_BORDER, "borderLeft": CELL_BORDER, "borderRight": CELL_BORDER, "paddingTop": {"magnitude": 5, "unit": "PT"}, "paddingBottom": {"magnitude": 5, "unit": "PT"}, "paddingLeft": {"magnitude": 7, "unit": "PT"}, "paddingRight": {"magnitude": 7, "unit": "PT"}}, "fields": "contentAlignment,borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight"}}})
    for ri, row in enumerate(tbl["table"]["tableRows"]):
        is_hdr = (ti == 0 and ri == 0)
        bg = HDR_RGB if is_hdr else (ZEBRA_RGB if ri % 2 == 0 else WHITE)
        ops_st.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableRange": {"tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": ri, "columnIndex": 0}, "rowSpan": 1, "columnSpan": ncols}, "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}}, "fields": "backgroundColor"}}})
        for ci, cell in enumerate(row["tableCells"]):
            cp = cell["content"][0]
            cs = cp["startIndex"]
            ct = para_text(cp)
            if not ct:
                continue
            fg = WHITE if is_hdr else (INDIGO if ci == 0 else BODY)
            ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs, "endIndex": cs + u16len(ct), "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (is_hdr or ci == 0), "foregroundColor": {"color": {"rgbColor": fg}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
            if not is_hdr:
                for m in re.finditer(r"\([^()]{2,}\)", ct):
                    ops_st.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs + u16len(ct[:m.start()]), "endIndex": cs + u16len(ct[:m.end()]), "tabId": TAB_ID}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE}}}, "fields": "foregroundColor"}}})
                    blue_c += 1

for i in range(0, len(ops_st), 120):
    mutate(ops_st[i:i + 120], f"st_{i}")
print(f"[4/4] Applied {len(ops_st)} style ops (blue_brackets={blue_c}, yellow={yellow_c}, tables={len(tbls)})")
