"""Publish the complete System Requirements series (0.0 Overview + 0.1–0.6 Brain-First 22-Step notes)
with 100% Universal-Rule compliance:
  Rules 44, 49, 50, 54, 56, 58, 63, 64, 82, 83, 86, 88, 92, 93, 94, 97, 100, 101, 102, 103, 104, 105.
Usage:
  python engine/scripts/gdocs_notes/publish_requirements_series.py all
  python engine/scripts/gdocs_notes/publish_requirements_series.py rs00   # single doc
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_cicd_all_notes as pub
import publish_requirements_note as req
from note_quality_gate import postpublish_verify

std_diags = req.std_diags


def publish_overview(doc_id: str) -> None:
    title = "0.0 System Requirements - Overview"
    subtitle = "1. Fundamentals  ·  System Requirements  ·  Section Overview & 2-Tier Relationship Map"
    diags = std_diags([
        ("End-to-End Requirements Request-to-Delivery Journey", "Trace left to right from Business Goal through 0.1–0.3 Specs, 0.4–0.5 RFC, and 0.6 UML/RTM.", "This overview journey connects every note in System Requirements from vague idea to live verified code. Business Goal initiates elicitation and taxonomy (0.1–0.3), flows into sized HLD/LLD specs and peer-reviewed RFCs/ADRs (0.4–0.5), and closes the loop via UML/C4 diagrams and Requirement Traceability Matrix verification (0.6)."),
        ("System Requirements Taxonomy (3 Core Buckets)", "Read left to right: FR (what it does), NFR (how well it works), and Constraints (fixed legal/budget limits).", "This core taxonomy sorts requirements into three distinct buckets before architecture begins. FRs (covered in 0.2) drive APIs and business logic. NFRs (covered in 0.3) drive latency, scaling, availability, consistency, and durability choices. Constraints enforce non-negotiable limits like GDPR, PCI-DSS, cloud vendor rules, and budget caps."),
        ("Tier-1 Intra-Topic Map (0.1–0.6 Dependencies)", "Compare left Discovery & Spec notes (0.1–0.3) with right Design & Verify notes (0.4–0.6).", "This Tier-1 map shows how the six sub-notes inside System Requirements feed each other. Notes 0.1, 0.2, and 0.3 lock actors, scope boundaries, FR behavior, and quantified NFR/Constraint numbers. Notes 0.4, 0.5, and 0.6 turn those locked inputs into HLD/LLD templates, BRD/PRD/RFC/ADR documentation, and traceable UML/C4 + RTM verification."),
        ("Tier-2 Cross-Topic Links Across Curriculum", "Compare left upstream/input links with right live operational links across the full curriculum.", "This Tier-2 map highlights cross-topic dependencies outside this folder (Rule 97). Tail Latency (1.14.9) and Back-of-the-Envelope Capacity Math (2.1.5) supply the quantitative math used in 0.3 and 0.4. Downstream, SLIs/SLOs/Error Budgets (2.7.4), Architecture (1.2), SDLC (1.11), and CI/CD (1.12) execute and monitor the requirements written here."),
        ("From Raw Idea to Approved Specification", "Follow Draft left to right through Scope Gate and Quality Gate; red arrows show blocked drafts.", "This gate diagram summarizes the minimum bar every specification must clear before coding. Scope Gate stops any draft missing an explicit Out-of-Scope section. Quality Gate blocks vague adjectives (like fast or scalable) until converted into measurable NFR numbers and testable Gherkin scenarios."),
        ("Anti-Drift Lifecycle Across Notes 0.1–0.6", "Trace steps 1 to 3 from 0.1 Elicit through 0.2–0.3 FR/NFR and 0.4–0.5 RFC/ADR to 0.6 RTM, with the red feedback loop.", "This lifecycle loop prevents documentation from turning stale after launch. Whenever product scope changes or a live SLO drifts, the red feedback loop routes teams back through elicitation, updates the FR/NFR specs, appends a new ADR, and re-syncs the RTM and automated tests."),
    ])
    items = [
        {"kind": "h1", "text": f"{title}\v{subtitle}"},
        {"kind": "p", "text": "Section Overview (1. Fundamentals) — how six focused Brain-First 22-Step notes (0.1–0.6) turn ambiguous business goals into clear, testable, traceable engineering contracts. Preserves and expands the restored archive guide System_Requirements_Engineering.md [1]."},

        {"kind": "h2", "text": "1. The Big Picture: Why Requirements Come First"},
        {"kind": "p", "text": "Every costly outage or missed deadline usually starts before the first line of code—with vague goals, missing Out-of-Scope boundaries, or unmeasured quality targets. This section teaches a repeatable pipeline: elicit scope (0.1), define behavior (0.2), quantify quality & constraints (0.3), separate HLD vs. LLD capacity (0.4), record decisions in RFCs/ADRs (0.5), and keep everything synced with UML/C4 + RTM (0.6)."},
        {"kind": "img", "file": "rs00_01.png", "w": 500, "h": 196, "cap": diags[0][0]},
        {"kind": "diag_read", "text": diags[0][1]},
        {"kind": "desc", "text": diags[0][2]},

        {"kind": "h2", "text": "2. Core Mental Model: The 3-Bucket Taxonomy"},
        {"kind": "p", "text": "Taxonomy (a structured classification system) keeps engineers from mixing unrelated requirements inside one messy bullet list. Separate every statement into Functional Requirements (what the system does), Non-Functional Requirements (how well it does it), or Constraints (hard legal, vendor, or budget limits you cannot negotiate)."},
        {"kind": "img", "file": "rs00_02.png", "w": 500, "h": 196, "cap": diags[1][0]},
        {"kind": "diag_read", "text": diags[1][1]},
        {"kind": "desc", "text": diags[1][2]},

        {"kind": "h2", "text": "3. Tier-1 Intra-Topic Relationship Map (0.1–0.6)"},
        {"kind": "img", "file": "rs00_03.png", "w": 500, "h": 196, "cap": diags[2][0]},
        {"kind": "diag_read", "text": diags[2][1]},
        {"kind": "desc", "text": diags[2][2]},
        {"kind": "tbl", "widths": [68, 250, 330], "rows": [
            ["Note", "Title", "Core Deliverable"],
            ["0.1", "Requirements Elicitation, Scope & Stakeholder Discovery", "Actors, 5-step elicitation, In-Scope vs. Out-of-Scope"],
            ["0.2", "Functional Requirements (FR), User Stories & Gherkin", "Pre/post-conditions, Checkout FRs, INVEST, Given/When/Then"],
            ["0.3", "NFRs, Durability, Compliance & Constraints", "NFR matrix, CAP/PACELC, 11-nines durability, SLA/SLO, GDPR/PCI"],
            ["0.4", "HLD vs. LLD Requirements & Production Template", "Protocols, invariants, QPS/IOPS/5-yr storage template"],
            ["0.5", "Product & Engineering Docs: BRD, PRD, SRS, RFCs & ADRs", "Audience map, RFC peer review, immutable ADR lifecycle"],
            ["0.6", "Visualizing Requirements (UML/C4) & Traceability (RTM)", "Use Case/Sequence/State/C4 & forward/backward RTM"],
        ]},

        {"kind": "h2", "text": "4. Tier-2 Cross-Topic Relationship Map (Curriculum Links)"},
        {"kind": "img", "file": "rs00_04.png", "w": 500, "h": 196, "cap": diags[3][0]},
        {"kind": "diag_read", "text": diags[3][1]},
        {"kind": "desc", "text": diags[3][2]},
        {"kind": "tbl", "widths": [130, 240, 278], "rows": [
            ["Curriculum Ref", "Topic", "How It Connects to Requirements"],
            ["1.14.9", "Tail Latency (p50/p95/p99)", "Quantifies performance NFRs in 0.3 instead of averages"],
            ["2.1.5", "Back-of-the-Envelope Capacity Math", "Powers QPS, bandwidth, IOPS & 5-yr storage sizing in 0.4"],
            ["2.7.4", "SLIs, SLOs, Error Budgets & MTTD/MTTR", "Operationalizes SLA buffers defined in 0.3"],
            ["1.6 (Master)", "0.1 System Requirements & SLA Thinking", "Single-page condensed summary linking into 0.1–0.6"],
        ]},

        {"kind": "h2", "text": "5. Quality Gates Before Engineering Starts"},
        {"kind": "img", "file": "rs00_05.png", "w": 500, "h": 207, "cap": diags[4][0]},
        {"kind": "diag_read", "text": diags[4][1]},
        {"kind": "desc", "text": diags[4][2]},

        {"kind": "h2", "text": "6. Anti-Drift Lifecycle: Keeping Specs Alive"},
        {"kind": "img", "file": "rs00_06.png", "w": 500, "h": 207, "cap": diags[5][0]},
        {"kind": "diag_read", "text": diags[5][1]},
        {"kind": "desc", "text": diags[5][2]},
    ]
    _write_doc(doc_id, title, items, ["taxonomy", "Out-of-Scope", "anti-drift", "error budgets"], set())
    print(f"[DONE OVERVIEW] {title} ({doc_id})", flush=True)


def _write_doc(doc_id: str, title: str, items: list[dict], yellow_phrases: list[str], code_lines: set[str]) -> None:
    d0 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    tab_id = d0["tabs"][0]["tabProperties"]["tabId"]
    body0 = d0["tabs"][0]["documentTab"]["body"]["content"]
    end0 = body0[-1]["endIndex"] - 1

    ops0 = [{"op": "raw", "raw_request": {"updateDocumentStyle": {
        "documentStyle": {
            "documentFormat": {"documentMode": "PAGES"},
            "flipPageOrientation": False,
            "pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}},
            "marginTop": {"magnitude": 72, "unit": "PT"},
            "marginBottom": {"magnitude": 72, "unit": "PT"},
            "marginLeft": {"magnitude": 72, "unit": "PT"},
            "marginRight": {"magnitude": 72, "unit": "PT"},
        },
        "fields": "documentFormat,flipPageOrientation,pageSize,marginTop,marginBottom,marginLeft,marginRight",
        "tabId": tab_id,
    }}}]
    if end0 > 1:
        ops0.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end0, "tabId": tab_id}}}})
    pub.mutate(doc_id, tab_id, ops0, "rs_init")

    lines = []
    tbl_specs = {}
    img_specs = {}
    tc = ic = 0
    for it in items:
        k = it["kind"]
        if k == "tbl":
            tc += 1
            tag = f"[[TBL_{tc:02d}]]"
            tbl_specs[tag] = (it["widths"], it["rows"])
            lines.append((k, tag, None))
        elif k == "img":
            ic += 1
            tag = f"[[IMG_{ic:02d}]]"
            img_specs[tag] = (it["file"], it["w"], it["h"])
            lines.append(("img", tag, None))
            lines.append(("cap", it["cap"], None))
        else:
            lines.append((k, it["text"], None))

    full_txt = "".join(t + "\n" for _, t, _ in lines)
    pub.mutate(doc_id, tab_id, [{"op": "raw", "raw_request": {"insertText": {"location": {"index": 1, "tabId": tab_id}, "text": full_txt}}}], "rs_txt")

    d1 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    b1 = d1["tabs"][0]["documentTab"]["body"]["content"]
    st_ops = []
    for el in b1:
        if "paragraph" not in el:
            continue
        s, e = el["startIndex"], el["endIndex"]
        txt = pub.para_text(el)
        if not txt or re.fullmatch(r"\[\[(IMG|TBL)_\d+\]\]", txt):
            continue
        if "\x0b" in txt and txt.startswith(title):
            t_len = pub.u16len(title)
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_1", "alignment": "CENTER", "lineSpacing": 135, "shading": {"backgroundColor": {"color": {"rgbColor": pub.SLATE}}}, "borderTop": pub.TOP_PAD, "borderBottom": pub.BOT_TEAL, "spaceAbove": {"magnitude": 8, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "namedStyleType,alignment,lineSpacing,shading,borderTop,borderBottom,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + t_len, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 19, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": pub.WHITE}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,weightedFontFamily"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + t_len + 1, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": pub.YELLOW_TXT}}, "backgroundColor": {}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,backgroundColor,weightedFontFamily"}}},
            ])
        elif re.match(r"^([1-9]|1\d|2[0-2])\.\s+", txt) and len(txt) < 68:
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "shading": {"backgroundColor": {"color": {"rgbColor": pub.H2_BG}}}, "borderLeft": pub.H2_BORDER, "spaceAbove": {"magnitude": 18, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,shading,borderLeft,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 14, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": pub.NAVY}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,weightedFontFamily"}}},
            ])
        elif txt in code_lines:
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 112, "shading": {"backgroundColor": {"color": {"rgbColor": pub.CODE_BG}}}, "borderLeft": pub.CODE_BORDER, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 2, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 9.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Consolas"}, "bold": False}, "fields": "fontSize,weightedFontFamily,bold"}}},
            ])
        elif re.match(r"^Diagram \d+:", txt):
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": pub.CAP}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,foregroundColor,weightedFontFamily"}}},
            ])
        else:
            st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": False, "foregroundColor": {"color": {"rgbColor": pub.BODY}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
            if txt.startswith("Key idea:"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": pub.CALLOUT_BG}}}, "borderLeft": pub.CALLOUT_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif txt.startswith("Words you need:"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": pub.WORDS_BG}}}, "borderLeft": pub.WORDS_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif txt.startswith("How to read Diagram"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": pub.DIAG_BG}}}, "borderLeft": pub.DIAG_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif re.match(r"^Diagram \d+ Description:", txt):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": pub.DESC_BG}}}, "borderLeft": pub.DESC_BORDER, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            else:
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "lineSpacing,spaceBelow"}}})

            c = txt.find(":") + 1
            if 0 < c < 48 and txt.startswith(("In real life:", "Key idea:", "Words you need:", "How to read Diagram", "Diagram ", "What it is NOT:", "Step ")):
                st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + pub.u16len(txt[:c]), "tabId": tab_id}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": pub.INDIGO}}}, "fields": "bold,foregroundColor"}}})
            if not txt.startswith(("Key idea:", "Words you need:", "How to read Diagram", "Diagram ")):
                for phrase in yellow_phrases:
                    idx = txt.lower().find(phrase.lower())
                    if idx != -1:
                        st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + pub.u16len(txt[:idx]), "endIndex": s + pub.u16len(txt[:idx + len(phrase)]), "tabId": tab_id}, "textStyle": {"backgroundColor": {"color": {"rgbColor": pub.YELLOW_BG}}}, "fields": "backgroundColor"}}})
            for m in re.finditer(r"\([^()]{2,}\)", txt):
                st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + pub.u16len(txt[:m.start()]), "endIndex": s + pub.u16len(txt[:m.end()]), "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": pub.BLUE}}}, "fields": "foregroundColor"}}})
    pub.mutate(doc_id, tab_id, st_ops, "rs_styles")

    d2 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    tbl_tasks = [(el["startIndex"], el["endIndex"], pub.para_text(el).strip()) for el in d2["tabs"][0]["documentTab"]["body"]["content"] if "paragraph" in el and pub.para_text(el).strip() in tbl_specs]
    tbl_tasks.sort(key=lambda x: x[0], reverse=True)
    for ts, te, tag in tbl_tasks:
        widths, rows = tbl_specs[tag]
        pub.mutate(doc_id, tab_id, [
            {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": ts, "endIndex": te - 1, "tabId": tab_id}}}},
            {"op": "raw", "raw_request": {"insertTable": {"rows": len(rows), "columns": len(widths), "location": {"index": ts, "tabId": tab_id}}}},
        ], f"rs_tins_{tag.strip('[]')}")

    d3 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    live_tbls = [el for el in d3["tabs"][0]["documentTab"]["body"]["content"] if "table" in el]
    ordered_tags = sorted(tbl_specs.keys())
    fill_ops = []
    for tbl, tag in reversed(list(zip(live_tbls, ordered_tags))):
        widths, rows = tbl_specs[tag]
        t_start = tbl["startIndex"]
        for ci, w_pt in enumerate(widths):
            fill_ops.append({"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "columnIndices": [ci], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}}, "fields": "width,widthType"}}})
        fill_ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "tableCellStyle": {"contentAlignment": "MIDDLE", "borderTop": pub.CELL_BORDER, "borderBottom": pub.CELL_BORDER, "borderLeft": pub.CELL_BORDER, "borderRight": pub.CELL_BORDER, "paddingTop": {"magnitude": 4, "unit": "PT"}, "paddingBottom": {"magnitude": 4, "unit": "PT"}, "paddingLeft": {"magnitude": 6, "unit": "PT"}, "paddingRight": {"magnitude": 6, "unit": "PT"}}, "fields": "contentAlignment,borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight"}}})
        for ri in range(len(rows)):
            bg = pub.HDR_RGB if ri == 0 else (pub.ZEBRA_RGB if ri % 2 == 0 else pub.WHITE)
            fill_ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableRange": {"tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "rowIndex": ri, "columnIndex": 0}, "rowSpan": 1, "columnSpan": len(widths)}, "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}}, "fields": "backgroundColor"}}})
        for ri in reversed(range(len(rows))):
            for ci in reversed(range(len(widths))):
                c_idx = tbl["table"]["tableRows"][ri]["tableCells"][ci]["content"][0]["startIndex"]
                txt = rows[ri][ci]
                fill_ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": tab_id}, "text": txt}}})
                fg = pub.WHITE if ri == 0 else (pub.INDIGO if ci == 0 else pub.BODY)
                fill_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + pub.u16len(txt), "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 9.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (ri == 0 or ci == 0), "foregroundColor": {"color": {"rgbColor": fg}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
                if ri > 0:
                    for m in re.finditer(r"\([^()]{2,}\)", txt):
                        fill_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx + pub.u16len(txt[:m.start()]), "endIndex": c_idx + pub.u16len(txt[:m.end()]), "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": pub.BLUE}}}, "fields": "foregroundColor"}}})
    pub.mutate(doc_id, tab_id, fill_ops, "rs_tfill")

    d4 = json.loads(pub.run(f"gdocs readonly read {doc_id} --json"))
    img_tasks = [(el["startIndex"], el["endIndex"], pub.para_text(el).strip()) for el in d4["tabs"][0]["documentTab"]["body"]["content"] if "paragraph" in el and pub.para_text(el).strip() in img_specs]
    img_tasks.sort(key=lambda x: x[0], reverse=True)
    img_ops = []
    for is_, ie, tag in img_tasks:
        fname, w_pt, h_pt = img_specs[tag]
        img_ops.extend([
            {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": is_, "endIndex": ie - 1, "tabId": tab_id}}}},
            {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": is_, "tabId": tab_id}, "uri": f"{pub.RAW_BASE}/{fname}", "objectSize": {"width": {"magnitude": w_pt, "unit": "PT"}, "height": {"magnitude": h_pt, "unit": "PT"}}}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": is_, "endIndex": is_ + 2, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 3, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
        ])
    pub.mutate(doc_id, tab_id, img_ops, "rs_imgs")


def make_cfg(doc_id: str, prefix: str, title: str, intro: str, p1: str, an: str, ba: str, d1: str, d2: str, dk: str, sc: str, sk: str, wd: str, co: str, r1: str, r2: str, inn: str, cp: str, code: str, te: str, dp: str, orig: str, yel: list, diags: list, tables: dict, refs: list) -> dict:
    return {
        "doc_id": doc_id, "prefix": prefix, "title": title,
        "subtitle": f"1. Fundamentals  ·  System Requirements  ·  Brain-First 22-Step Guide",
        "intro": intro, "s1_problem": p1, "s2_analogy": an, "s3_basics": ba,
        "s4_detail_p1": d1, "s4_detail_p2": d2, "s4_key": dk, "s5_scale": sc, "s5_key": sk,
        "words": wd, "s8_coop": co, "s9_rw_p1": r1, "s9_rw_p2": r2, "s11_internals": inn,
        "s12_code_p": cp, "code": code, "s13_testing": te, "s14_deeper": dp, "s15_origin_p": orig,
        "yellow": yel, "diags": std_diags(diags), "tables": tables, "refs": refs,
    }


def make_series_configs(id_map: dict[str, str]) -> list[dict]:
    def std_tbls(s6, s7, s10, s15, s16, s17, s18, s19, s20, s21):
        return {"s6": s6, "s7": s7, "s10": s10, "s15": s15, "s16": s16, "s17": s17, "s18": s18, "s19": s19, "s20": s20, "s21": s21}

    return [
        # 0.1 Elicitation, Scope & Stakeholder Discovery
        make_cfg(
            id_map["0.1"], "rs01", "0.1 Requirements Elicitation, Scope & Stakeholder Discovery",
            "Brain-First 22-Step Study Guide (System Requirements) — how engineers turn ambiguous stakeholder wishes into explicit actors, hard scope boundaries, and aligned MVP priorities [1, 2].",
            "Jumping straight into coding from an ambiguous prompt causes conflicting interpretations, runaway scope creep, and weeks of throwing away code nobody actually asked for. Structured elicitation surfaces hidden assumptions, legal rules, and legacy constraints before sprint 1 begins.",
            "In real life: An architect never draws bedroom walls after hearing only \"build me a nice house.\" They interview the owners on family size, budget, land boundaries, and city rules first. Every good question exposes an unstated limit while changes are still cheap pencil lines.",
            "Before eliciting requirements, know three basics: (1) Stakeholder (anyone affected by or approving the system), (2) Actor (a user role or external system interacting with your software), and (3) MVP (Minimum Viable Product, the smallest useful version 1).",
            "Requirements elicitation is the active process of drawing out real user needs, unstated constraints, and failure expectations from PMs, users, legal teams, ops/SRE, and existing systems. Rather than taking feature requests literally, ask \"Why?\" five times to uncover the root problem.",
            "Scope locking pairs every In-Scope capability with an explicit Out-of-Scope list. Saying what version 1 will NOT build (e.g., no auctions, no crypto payments, no multi-region active-active yet) protects deadlines and forces honest prioritization between Must-Have, Deferred v2, and Out-of-Scope.",
            "Key idea: Writing what you will NOT build saves more engineering time than writing a longer feature list.",
            "Discovery scales across project size: solo builders ask themselves 5 scoping questions; startups run one 45-minute workshop yielding a 1-page brief; enterprises run multi-stakeholder sessions with Product, Legal, Security, and SRE to capture GDPR/PCI-DSS and legacy integration limits upfront.",
            "Key idea: Great architects uncover hidden constraints early—when pivoting costs 5 minutes instead of 5 months.",
            "Words you need: Elicitation (actively pulling out unspoken requirements). Scope Creep (uncontrolled feature growth after kickoff). Stakeholder (person with authority or impact). Actor (external role calling your system). Out-of-Scope (features explicitly excluded from v1).",
            "Execute the 5-Step Elicitation Pipeline in sequence: Step 1 Clarify Scope & Boundaries (lock In-Scope and Out-of-Scope), Step 2 Enumerate Functional Use Cases (list actors & journeys), Step 3 Derive Traffic & Capacity Math (convert DAU to QPS/BW/IOPS), Step 4 Pinpoint NFRs & CAP/PACELC priorities, and Step 5 Formalize Gherkin acceptance criteria.",
            "In an E-Commerce discovery workshop, the PM asks for \"modern checkout.\" Asking targeted questions reveals two core actors (Shopper, Admin), three core journeys (Search, Reserve Cart, Pay), and three hard v1 exclusions (No crypto checkout, No live auctions, No gift-card splitting).",
            "The 45-minute session immediately eliminates months of speculative engineering and hands note 0.2 clean, unambiguous functional journeys to turn into testable FRs and Gherkin scenarios.",
            "Inside discovery workshops, different stakeholders own different slices of truth: Product owns user value and MVP priority, Legal owns GDPR/HIPAA/PCI-DSS compliance rules, Architecture owns technical feasibility and CAP trade-offs, and SRE owns on-call sustainability and SLA budgets.",
            "Use this lightweight Scope & Discovery Brief at the start of every feature or system design interview:",
            "# Discovery Brief — [Feature Name]\n  Problem: [1 sentence root user pain]\n  Stakeholders: PM | Arch | SRE | Legal\n  Actors: Shopper | Admin | Payment Gateway\n  In-Scope (v1): Search, Cart, 15m Hold, Card Pay\n  Deferred (v2): Coupons, Loyalty Points\n  Out-of-Scope: Crypto, Auctions, Multi-currency\n  Key Assumptions: Peak 10x launch traffic, US/EU",
            "Run two Discovery Readiness Gates before writing detailed FRs: Boundary Gate rejects any brief missing an explicit Out-of-Scope list or actor inventory; Assumption Gate flags unverified guesses (\"maybe 100k users\") and assigns an owner to confirm with real data.",
            "Pair discovery interviews with low-fidelity clickable prototypes or quick whiteboard flows. Users often spot missing edge cases in 30 seconds of looking at a sketch—something they never notice while reading paragraphs of text.",
            "Elicitation replaced passive order-taking (\"users hand devs a wish list\") in modern software engineering after IEEE studies showed ambiguous upfront requirements drive the majority of project overruns.",
            ["ambiguous prompt", "Out-of-Scope", "5-Step Elicitation Pipeline", "45-minute session", "unverified guesses"],
            [
                ("Guessing Wishes vs. Structured Elicitation", "Compare left red-bordered guessing against right green-bordered structured elicitation.", "This comparison shows why upfront elicitation prevents late rework. Guessing leaves assumptions unspoken and triggers scope creep, while structured elicitation locks actors, In-Scope, and Out-of-Scope early."),
                ("Real-Life Analogy — Architect Interview", "Trace left to right from Owner Wish through Q&A Session to fixed Site Plan.", "Like an architect interviewing homeowners before drawing walls, engineers ask structured questions on goals, budget, and limits while changes are still cheap."),
                ("The 3 Core Inputs to Elicitation", "Scan the three inputs: Stakeholders, Constraints, and Legacy Reality.", "Complete elicitation combines people's needs (Users/PM/Legal), fixed limits (Budget/Time), and technical reality (existing APIs & data)."),
                ("Scope Boundary Ring (In vs. Out)", "Follow In-Scope v1 -> Deferred v2 -> Out-of-Scope left to right.", "Separating v1 essentials from deferred ideas and explicit exclusions stops endless debate and protects launch schedules."),
                ("From Ambiguous Prompt to Scoped Brief", "Follow Prompt through Ask Why x5, List Actors, and Lock Scope.", "This flow converts a vague sentence into concrete actors, journeys, and signed v1 boundaries."),
                ("5-Step Elicitation Pipeline", "Trace Stakeholder through Steps 1-2, Step 3 Math, and Steps 4-5 NFR/Test.", "The canonical 5-step sequence from the restored archive guide moves methodically from scope to testable acceptance criteria."),
                ("E-Commerce Discovery Session Output", "Read Actors, Core Journeys, and Out-of-Scope from left to right.", "Shows the concrete output of a 45-minute E-Commerce workshop ready to feed into note 0.2."),
                ("Stakeholder Mapping (Who Decides What)", "Compare Product/Legal (What & Limits) with Engineering (How & Risk).", "Assigning clear ownership prevents PMs from dictating database choices or engineers from silently cutting legal rules."),
                ("Discovery Readiness Gates", "Check Boundary Gate and Assumption Gate; red arrows block moving forward.", "Neither missing Out-of-Scope nor unverified traffic assumptions should leak into detailed architecture."),
                ("Prototype & Feedback Discovery Loop", "Follow Interview -> Low-Fi Flow -> Test w/ User -> Lock Scope.", "Fast sketches uncover hidden edge cases before engineering commits sprint capacity."),
            ],
            std_tbls(
                ([168, 240, 240], [["Stage", "Discovery Output", "Next Note"], ["Workshop", "Problem, actors, constraints", "0.1 Scope Brief"], ["Behavior", "Core journeys & happy/error paths", "0.2 FR & Gherkin"], ["Quality", "Traffic spikes, compliance, SLAs", "0.3 NFR & Constraints"]]),
                ([160, 230, 258], [["Stakeholder", "Primary Question", "Owns"], ["Product / PM", "What solves the user pain first?", "MVP priority & Out-of-Scope"], ["Legal / Security", "What regulations cannot be broken?", "GDPR, PCI-DSS, data residency"], ["Architect / Eng", "What is feasible within timeline?", "System boundaries & trade-offs"], ["SRE / Ops", "How do we run this safely at 3 AM?", "SLAs, on-call & failover cost"]]),
                ([175, 235, 238], [["Context", "Time Budget", "Output"], ["System Design Interview", "5 minutes", "Top 4 FRs, 3 NFRs, Out-of-Scope"], ["Startup Feature Kickoff", "45 minutes", "1-page Scope Brief + prototype"], ["Enterprise Initiative", "1-2 weeks", "Signed stakeholder matrix + BRD"]]),
                ([175, 225, 248], [["Term", "Meaning", "Simple Analogy"], ["Elicitation", "Drawing out unspoken facts", "Doctor asking symptoms before prescribing"], ["Scope Creep", "Unchecked feature expansion", "Adding a pool halfway through building a shed"], ["MVP", "Smallest valuable v1", "Skateboard before building a car"]]),
                ([185, 215, 248], [["3 AM Failure Mode", "Discovery Gap", "Prevention"], ["Wrong Feature Built", "Never interviewed real users", "Run prototype walkthrough before coding"], ["Missed Legal Blocker", "Skipped Legal stakeholder", "Mandatory Legal/Security sign-off in brief"], ["Runaway Launch Scope", "No Out-of-Scope section", "Require 3+ explicit Out-of-Scope items"]]),
                ([205, 215, 228], [["Mistake", "Consequence", "Fix"], ["Taking requests literally", "Solves symptom, not root problem", "Ask 'Why?' five times"], ["Skipping Out-of-Scope", "Deadlines slip indefinitely", "Write what v1 will NOT include"], ["Forgetting external actors", "Surprise webhooks/cron break prod", "List human + system actors"]]),
                ([155, 245, 248], [["Concept", "Focus", "Relationship to 0.1"], ["User Research", "Deep empathy & behavior", "Feeds problems into 0.1"], ["FR Spec (0.2)", "Exact system behaviors", "Consumes 0.1 journeys"], ["PRD (0.5)", "Full product doc", "Packages 0.1 + 0.2 + metrics"]]),
                ([155, 245, 248], [["Trade-Off", "Fast Discovery (1 hr)", "Deep Discovery (1-2 wks)"], ["Best For", "Low-risk features, MVPs", "Banking, migrations, multi-team"], ["Risk", "May miss minor edge case", "Risk of analysis paralysis"]]),
                ([250, 398], [["Interview Question", "Strong Answer"], ["How do you start a system design interview?", "Clarify scope, actors, In-Scope vs. Out-of-Scope, then top FRs & NFRs."], ["How do you handle conflicting stakeholders?", "Quantify trade-offs (cost, latency, deadline) and escalate priority to one owner."]]),
                ([290, 358], [["Self-Check", "Answer"], ["Why list Out-of-Scope explicitly?", "Prevents scope creep and aligns expectations before sprint 1."], ["What are the 5 elicitation steps?", "Scope -> Use Cases -> Capacity Math -> NFRs/CAP -> Acceptance Criteria."]]),
            ),
            ["[1] Restored Archive: Archived/0.FUNDAMENTALS/System Requirements/System_Requirements_Engineering.md.", "[2] IEEE 29148 — Requirements Elicitation & Stakeholder Analysis."],
        ),

        # 0.2 Functional Requirements (FR), User Stories & Acceptance Criteria (Gherkin)
        make_cfg(
            id_map["0.2"], "rs02", "0.2 Functional Requirements (FR), User Stories & Acceptance Criteria (Gherkin)",
            "Brain-First 22-Step Study Guide (System Requirements) — how to write crisp, testable Functional Requirements, INVEST user stories, and executable Given/When/Then acceptance criteria [1, 2].",
            "Vague feature wishes like \"support checkout smoothly\" leave developers guessing about invalid inputs, race conditions, and failure recovery. Disputes explode during QA and production bugs slip through because nobody agreed on what \"done\" looks like.",
            "In real life: A vending machine follows exact FR rules. Pre-condition: coin inserted + item selected. Happy path: drop snack and dispense change. Error path: if the slot is empty, refund the coin immediately and flash \"Sold Out.\"",
            "Before writing FRs, know three basics: (1) Pre-condition (what must be true before an action runs), (2) Post-condition (guaranteed system state after completion), and (3) Idempotency (repeating the same request safely yields the same result).",
            "A Functional Requirement (FR) defines what the system must specifically do: core user workflows, input validation, deterministic outputs, error handling, and post-conditions. User Stories capture intent concisely (\"As a [role], I want [action], so that [value]\") and pass the INVEST check (Independent, Negotiable, Valuable, Estimable, Small, Testable).",
            "Gherkin turns acceptance criteria into plain-English executable tests using Given (starting state), When (trigger action), and Then (expected observable outcome). Because both PMs and engineers read Gherkin, it eliminates misinterpretation and runs directly in CI via Cucumber/Behave/Playwright.",
            "Key idea: User Stories start the conversation; Gherkin Given/When/Then proves when the job is actually done.",
            "Small features need 3–5 bullet FRs plus Gherkin. Complex domains scale FRs into vertical slices—each small enough to build, test, and ship in 1–2 days rather than blocking on massive multi-month epics.",
            "Key idea: Split big epics into vertical slices that each deliver end-to-end testable value.",
            "Words you need: Functional Requirement (what the system must do). INVEST (6-letter story quality checklist). Gherkin (Given/When/Then test syntax). BDD (Behavior-Driven Development). Edge Case (rare boundary or failure input).",
            "Follow the FR-to-Test flow: take one scoped journey from 0.1, write numbered FRs (FR-01, FR-02) covering inputs, state changes, and failure paths, refine them into INVEST user stories, attach Gherkin happy/boundary/error scenarios, and wire them directly into CI checks.",
            "Applied to E-Commerce Checkout (from the restored archive note): FR-1 (Cart Conversion) converts active cart items into an immutable Order entity only after payment authorization succeeds. FR-2 (Inventory Allocation) holds stock reservations for 15 minutes during checkout to prevent overselling.",
            "FR-3 (Notification) asynchronously emits order confirmation emails and warehouse webhooks so slow mail servers never block the shopper's HTTP response. Every FR also defines its failure path (e.g., card declined releases the 15-minute hold).",
            "Inside BDD tools, each Gherkin line binds to a small test function via regex. Declarative Gherkin describes behavior (\"Given stock=1 When 2 buyers pay Then 1 succeeds\") instead of brittle UI selectors (\"Click #btn-submit\"), so tests survive UI redesigns.",
            "Copy this ready-to-run Gherkin + FR spec into your PR or RFC:",
            "Feature: E-Commerce Checkout (FR-1, FR-2, FR-3)\n  Scenario: Last item bought concurrently (Boundary)\n    Given SKU-42 has available_stock = 1\n    When Buyer A and Buyer B submit payment simultaneously\n    Then exactly 1 Order is created (status=PAID)\n    And the other buyer gets HTTP 409 OUT_OF_STOCK\n  Scenario: Payment gateway timeout (Failure)\n    Given a 15-minute inventory hold exists\n    When payment authorization times out after 5s\n    Then hold is released and cart stays editable",
            "Pass every FR through two Sprint-Readiness Gates: INVEST Gate rejects oversized or untestable stories; Edge-Case Gate blocks any FR that documents only the happy path without boundary (stock=1) or failure (timeout/invalid input) behavior.",
            "Prefer declarative behavior specs over imperative step-by-step UI clicks. Keep scenarios short (3–5 lines) and focused on one business rule per scenario so failures immediately explain which invariant broke.",
            "User Stories emerged from Extreme Programming (1998) and Agile (2001) to replace rigid spec binders; Dan North introduced BDD and Gherkin in the mid-2000s to unify PM specs and automated tests.",
            ["happy path", "INVEST", "immutable Order entity", "15 minutes", "Declarative Gherkin"],
            [
                ("Vague Feature Wish vs. Testable FR", "Compare left vague wish against right pre/post-conditions + Gherkin.", "Testable FRs eliminate QA disputes by locking deterministic outputs and error states upfront."),
                ("Real-Life Analogy — Vending Machine Rule", "Follow Coin+Select -> Drop Snack -> Refund if Empty.", "Every FR specifies valid trigger, expected output, and refund/rollback on failure."),
                ("Anatomy of a Complete Functional Requirement", "Scan Inputs -> Behavior -> Post-condition left to right.", "Guarantees zero unstated side effects or ambiguous database states."),
                ("User Story -> INVEST -> Gherkin", "Trace Story -> INVEST Check -> Given/When/Then.", "Stories communicate intent; INVEST keeps them small; Gherkin proves completion."),
                ("Evolving One Story Into Automated Tests", "Follow PM Story -> FR-01 -> Gherkin File -> CI Pass.", "Turns acceptance criteria into living regression protection on every pull request."),
                ("E-Commerce Checkout FR-1 to FR-3 Flow", "Follow Shopper -> FR-1 Order -> FR-2 Hold 15m -> FR-3 Webhook.", "Exact worked example preserved from the restored System_Requirements_Engineering.md archive."),
                ("Happy Path vs. Edge Cases Matrix", "Compare Happy Path, Boundary Case (stock=1), and Failure Case (timeout).", "Most production incidents hide in boundary and failure paths, not happy paths."),
                ("Imperative Code vs. Declarative Gherkin", "Compare brittle UI-coupled steps against behavior-focused Gherkin.", "Declarative scenarios stay readable and survive frontend refactors."),
                ("FR Quality & INVEST Gates", "Check INVEST Gate and Edge-Case Gate; red arrows block sprint entry.", "Stops half-baked stories from entering engineering sprints."),
                ("Story Splitting & Acceptance Refinement", "Follow Epic -> Slice FR-01 -> Add Gherkin -> Review QA.", "Keeps stories deliverable within 1–2 days."),
            ],
            std_tbls(
                ([168, 240, 240], [["Stage", "Input From 0.1", "Output to 0.4/0.6"], ["FR List", "Actors & core journeys", "Numbered FR-01..FR-N"], ["Gherkin", "Happy, boundary & failure rules", "Executable CI tests"]]),
                ([155, 245, 248], [["INVEST Letter", "Meaning", "Red Flag if Missing"], ["I - Independent", "No tight ordering blocker", "Story blocked on 3 other PRs"], ["N - Negotiable", "Details open for discussion", "Rigid UI mockup locked too early"], ["V - Valuable", "Delivers user/business value", "Pure internal chore with no goal"], ["E - Estimable", "Team understands scope", "Nobody knows how to start"], ["S - Small", "Fits in 1-2 days", "Takes a full 2-week sprint"], ["T - Testable", "Clear pass/fail check", "No Gherkin scenario possible"]]),
                ([175, 235, 238], [["Domain", "Sample FR", "Critical Error Path"], ["Checkout", "Reserve stock 15m", "Release hold on timeout"], ["Auth", "Reset password token", "Expire token after 15m/1 use"], ["Payments", "Charge card via idempotency key", "Return cached result on retry"]]),
                ([175, 225, 248], [["Term", "Origin", "Mental Model"], ["User Story", "XP / Agile (1998-2001)", "Promise for a conversation"], ["Gherkin", "BDD / Cucumber (2000s)", "Executable plain-English spec"], ["FR-01", "IEEE 830 / 29148", "Numbered behavior contract"]]),
                ([185, 215, 248], [["3 AM Failure Mode", "FR Gap", "Recovery & Prevention"], ["Oversold Inventory", "No concurrent boundary FR", "Atomic DB decrement + HTTP 409"], ["Infinite Retry Charges", "No idempotency FR", "Require client idempotency key"], ["Checkout Hung on Email", "Email coupled synchronously", "Move FR-3 to async queue/webhook"]]),
                ([205, 215, 228], [["Mistake", "Why It Hurts", "Fix"], ["Happy path only", "Prod crashes on bad inputs", "Add boundary + error Gherkin"], ["Giant 2-week stories", "Merge conflicts & delays", "Split into vertical slices"], ["UI-selector Gherkin", "Tests break on CSS edits", "Write declarative behavior rules"]]),
                ([155, 245, 248], [["Artifact", "Purpose", "Owner"], ["User Story", "User intent & value", "PM"], ["FR Spec", "Inputs, state, errors", "PM + Engineer"], ["Gherkin Scenario", "Pass/fail verification", "Engineer + QA"]]),
                ([155, 245, 248], [["Format", "Best For", "Trade-Off"], ["Lightweight Story + Gherkin", "Agile SaaS & APIs", "Fast, collaborative"], ["Formal IEEE FR Table", "Banking, medical, avionics", "Exhaustive but slower to edit"]]),
                ([250, 398], [["Interview Question", "Strong Answer"], ["What makes a good FR?", "Deterministic inputs, outputs, pre/post-conditions, and explicit error paths."], ["Why use Gherkin?", "Aligns PM/eng/QA on one plain-English spec that executes automatically in CI."]]),
                ([290, 358], [["Self-Check", "Answer"], ["Name all 3 Checkout FRs from the archive.", "FR-1 Cart->Order, FR-2 15-min stock hold, FR-3 async email/webhook."], ["What do Given/When/Then represent?", "Starting state, trigger action, observable expected outcome."]]),
            ),
            ["[1] Restored Archive: Archived/0.FUNDAMENTALS/System Requirements/System_Requirements_Engineering.md.", "[2] Dan North — Introducing BDD & Gherkin Specifications."],
        ),

        # 0.3 Non-Functional Requirements (NFR), Durability, Compliance & Constraints
        make_cfg(
            id_map["0.3"], "rs03", "0.3 Non-Functional Requirements (NFR), Durability, Compliance & Constraints",
            "Brain-First 22-Step Study Guide (System Requirements) — quantifying performance, scalability, availability, reliability, CAP/PACELC consistency, 11-nines durability, security, compliance, and SLA/SLO buffers [1, 3, 4].",
            "Adjectives like \"fast,\" \"scalable,\" or \"secure\" are completely unbuildable and untestable. Without concrete NFR numbers and legal constraints upfront, teams pick the wrong database, blow through cloud budgets, miss SLA penalties, or fail GDPR/PCI-DSS audits right before launch.",
            "In real life: Saying \"build a bridge from A to B\" is only an FR. The NFR is \"hold 40 tons safely in 120 km/h wind.\" The Constraint is \"earthquake-code certified under a $10M budget.\" A bridge collapses if you skip its load rating.",
            "Know three basics first: (1) Latency percentiles (p99 beats average — cross-link 1.14.9), (2) Uptime nines (99.9% ≈ 8.76 hrs/yr, 99.99% ≈ 52.6 min/yr), and (3) Trade-offs (stronger consistency and extra nines always cost latency and money).",
            "NFRs (Quality Attributes) govern how well the system performs across 8 canonical dimensions: Performance (p50/p95/p99), Scalability (RPS/QPS, 10x spikes), Availability (uptime %, MTTR/MTTD — cross-link 2.7.4), Reliability (error rate <0.01%, idempotent writes), Consistency (CAP & PACELC), Durability (99.999999999% data persistence), Security (OAuth2, OIDC, RBAC, masking, tamper-evident audit logs), and Observability (metrics, logs, distributed tracing).",
            "Constraints are fixed rules you do not negotiate: regulatory compliance (GDPR, HIPAA, PCI-DSS), hardware/cloud limits, legacy interoperability, and monthly budget caps. Unlike Availability (\"can it serve requests NOW?\"), Durability asks \"is committed data guaranteed NEVER to be lost?\"",
            "Key idea: FRs decide what code you write; NFRs decide your architecture, caching, replication, and cloud bill.",
            "Each extra nine of availability (99.9% → 99.99% → 99.999%) roughly multiplies redundancy complexity and infrastructure cost—multi-AZ, automated failover, multi-region active-active. Always tie NFR targets to real business revenue loss.",
            "Key idea: Always set your internal SLO strictly tighter than your legal public SLA to preserve an error-budget buffer.",
            "Words you need: SLI (live metric, e.g., p99 latency). SLO (internal engineering target). SLA (legal contract with financial penalties). Durability (zero-loss probability, e.g., 11 nines). PACELC (if Partition: A vs C; Else: Latency vs Consistency).",
            "In production, SLIs feed SLO dashboards continuously. When a bad deploy burns through the error budget too quickly, automated release gates freeze non-critical feature launches until reliability recovers—protecting the public SLA from contractual fines.",
            "For an online bank ledger: Availability 99.99%, Read p99 < 50 ms, Write p99 < 150 ms, Error rate < 0.01%, Idempotent transfers, Strong Consistency (CP under CAP, Consistency over Latency under PACELC), Durability 99.999999999% via synchronous quorum writes, PCI-DSS encryption + tamper-evident audit logs.",
            "By contrast, a social media view counter picks Availability & low Latency (AP / EL), accepting brief eventual consistency lag (500 ms) because losing exact real-time sync for half a second never loses money.",
            "Under the hood, SLIs are queried from Prometheus/OpenTelemetry histograms (`histogram_quantile(0.99, ...)`). Security constraints apply defense-in-depth: OAuth2/OIDC tokens at the edge, RBAC checks in services, PII masking in logs, and KMS encryption at rest and TLS 1.3 in transit.",
            "Declare NFRs & Constraints numerically in every RFC before choosing a database:",
            "NFR_Spec:\n  performance: { read_p99_ms: 50, write_p99_ms: 150 }\n  scalability: { avg_qps: 2000, peak_10x_qps: 20000 }\n  availability: { public_sla: 99.9%, internal_slo: 99.95% }\n  reliability: { error_rate_max: 0.01%, idempotent: true }\n  consistency: { cap: CP, pacelc: PC/EC, lag_max_ms: 0 }\n  durability: 99.999999999%  # 11 nines across 3 AZs\n  constraints: [PCI-DSS, GDPR_EU_residency, <= $8k/mo]",
            "Enforce two NFR Release Gates before shipping: Perf/SLA Gate fails CI load tests if p99 breaches target under peak RPS; Compliance Gate blocks deploys if PII appears unmasked in logs or encryption/audit trails are missing.",
            "Remember PACELC extends CAP for everyday healthy operation: networks are usually NOT partitioned (the Else branch), where you still trade Latency (EL, e.g., DynamoDB/Cassandra async) against Consistency (EC, e.g., Spanner/Postgres sync).",
            "Google's Site Reliability Engineering book (2016) popularized SLI/SLO/Error Budgets, replacing rigid \"100% uptime\" wishes with mathematically budgeted reliability.",
            ["unbuildable and untestable", "40 tons safely", "11 nines", "error-budget buffer", "defense-in-depth"],
            [
                ("Unmeasured Adjectives vs. Quantified NFRs", "Compare left vague NFR against right quantified numbers.", "Quantified NFRs turn opinions into testable CI benchmarks and production alerts."),
                ("Real-Life Analogy — Bridge Load Rating", "Follow Car Traffic -> Max 40 Tons -> Earthquake Rule.", "NFRs are load ratings; Constraints are legal building codes."),
                ("SLI -> SLO -> SLA Buffer Stack", "Trace live SLI metric -> tighter internal SLO -> public SLA contract.", "Keeping SLO tighter than SLA gives teams early warning before penalties hit."),
                ("CAP & PACELC Trade-Off Triangle", "Scan Partition (AP vs CP), Else (Latency vs Cons), and Durability.", "Choose consistency and durability deliberately before picking a database."),
                ("Scaling NFRs From 100 to 100k RPS", "Follow Traffic -> p99 -> Cache+Shards -> 10x Spike OK.", "Traffic numbers tell you exactly when caching, replicas, and sharding are required."),
                ("Security & Compliance Constraint Layer", "Trace Request -> OAuth2/OIDC -> RBAC+Mask -> Audit Log.", "Compliance rules wrap every request rather than being bolted on after launch."),
                ("Availability Nines vs. Yearly Downtime", "Read 99.9% (8.76h) -> 99.99% (52.6m) -> 99.999% (5.26m).", "Each extra nine cuts allowed downtime 10x and sharply raises infra cost."),
                ("Durability vs. Availability", "Compare Availability (online now?) with Durability (data intact?).", "A database can be temporarily offline (low avail) yet keep 100% of writes safe (high dur)."),
                ("NFR & Compliance Release Gates", "Check Perf/SLA Gate and Compliance Gate; red arrows block prod.", "Automated gates enforce NFRs consistently before production exposure."),
                ("Error Budget Burn & Remediation Loop", "Trace Live SLI -> Check SLO -> Burn > Threshold -> Freeze Deploys.", "Error budgets balance feature velocity with live customer reliability."),
            ],
            std_tbls(
                ([168, 240, 240], [["Stage", "NFR Input", "Cross-Link"], ["Latency", "p50/p95/p99 targets", "1.14.9 Tail Latency"], ["Reliability", "SLI/SLO/Error Budget", "2.7.4 Observability & SRE"], ["Capacity", "10x RPS & storage growth", "2.1.5 Capacity Math"]]),
                ([145, 260, 243], [["Category", "Primary Metrics", "Key Question"], ["Performance", "p50/p95/p99, throughput", "Read p99 < 50ms, write < 150ms?"], ["Scalability", "RPS/QPS, 10x spikes", "Horizontal vs. vertical scaling?"], ["Availability", "99.9%-99.999%, MTTR/MTTD", "Survives AZ or region loss?"], ["Reliability", "Error <0.01%, idempotent", "Are retried writes duplicate-safe?"], ["Consistency", "CAP & PACELC trade-offs", "Strong (CP) or Eventual (AP)?"], ["Durability", "99.999999999% (11 nines)", "Zero loss allowed after ACK?"], ["Security", "OAuth2, OIDC, RBAC, masking", "Tamper-evident audit logs?"], ["Observability", "Metrics, logs, traces", "Trace 1 request end-to-end?"]]),
                ([175, 235, 238], [["System Type", "CAP / PACELC", "Priority"], ["Bank / Ledger", "CP / PC-EC", "Zero data loss & strong consistency"], ["Social Feed", "AP / PA-EL", "Sub-50ms reads & always up"], ["Healthcare", "CP + HIPAA", "Audit logs, encryption, residency"]]),
                ([175, 225, 248], [["Term", "Meaning", "Analogy"], ["SLI", "Live measured indicator", "Speedometer reading"], ["SLO", "Internal reliability goal", "Personal speed limit (65 mph)"], ["SLA", "Legal contract + penalty", "Court-enforced fine limit (75 mph)"], ["Durability", "Data persistence guarantee", "Fireproof bank vault"]]),
                ([185, 215, 248], [["3 AM Failure Mode", "NFR Gap", "Prevention"], ["SLA Penalty Triggered", "SLO set equal to SLA", "Keep SLO stricter than SLA"], ["Unmasked PII in Logs", "Missing masking constraint", "Auto-redact PII in log pipeline"], ["Silent Write Loss", "No durability target", "Quorum sync writes + backups"]]),
                ([205, 215, 228], [["Mistake", "Why It Hurts", "Fix"], ["Saying 'always fast'", "Impossible to test", "Set p99 < X ms at Y RPS"], ["Demanding 99.999% everywhere", "10x unnecessary cost", "Match nines to revenue risk"], ["Confusing avail & dur", "Wrong backup strategy", "Specify both separately"]]),
                ([155, 245, 248], [["Pair", "Key Difference", "Example"], ["Avail vs. Dur", "Online now vs. never lost", "S3: 99.99% avail, 11-nines dur"], ["SLO vs. SLA", "Internal vs. contractual", "99.95% SLO vs. 99.9% SLA"], ["CAP vs. PACELC", "Failure only vs. always", "Normal-case latency trade-off"]]),
                ([155, 245, 248], [["Target", "Downtime / Year", "Infra Cost"], ["99.9% (3 nines)", "8.76 hours", "Single-region multi-AZ"], ["99.99% (4 nines)", "52.6 minutes", "Active failover + strict ops"], ["99.999% (5 nines)", "5.26 minutes", "Multi-region active-active"]]),
                ([250, 398], [["Interview Question", "Strong Answer"], ["Explain CAP & PACELC.", "On Partition pick AP vs CP; Else (normal ops) trade Latency vs Consistency."], ["Durability vs. Availability?", "Availability = reachable now; Durability = committed data survives crashes."]]),
                ([290, 358], [["Self-Check", "Answer"], ["99.99% uptime equals how much downtime/yr?", "~52.6 minutes per year."], ["Why keep SLO tighter than SLA?", "Gives an error-budget buffer before violating customer contracts."]]),
            ),
            ["[1] Restored Archive: Archived/0.FUNDAMENTALS/System Requirements/System_Requirements_Engineering.md.", "[3] Google SRE Book — Chapter 4 (SLIs, SLOs, SLAs).", "[4] Martin Kleppmann — Designing Data-Intensive Applications."],
        ),

        # 0.4 HLD vs. LLD Requirements & Production Template
        make_cfg(
            id_map["0.4"], "rs04", "0.4 HLD vs. LLD Requirements & Production Template",
            "Brain-First 22-Step Study Guide (System Requirements) — separating macro HLD sizing & protocols from micro LLD contracts & invariants, plus the reusable Production Requirements Template [1].",
            "Mixing design altitudes stalls architecture reviews: teams waste 30 minutes debating Java DTO field names before estimating whether the database even survives peak QPS—or design distributed clusters while forgetting single-process thread safety and lock contention.",
            "In real life: Use a city map (HLD) to plan highways, power plants, and bridges. Use a house floor plan (LLD) to place outlets, plumbing, and load-bearing walls. You never draw light switches on a city map.",
            "Before scoping HLD vs. LLD, know three basics: (1) DAU/MAU (Daily/Monthly Active Users), (2) Read:Write ratio (e.g., 100:1 feeds vs. 1:10 IoT metrics), and (3) IOPS (Input/Output Operations Per Second hitting storage disks).",
            "HLD requirements govern macro boundaries: distributed topology, data pipelines, capacity scoping (DAU, QPS, network bandwidth in/out, 5-year TB/PB storage, IOPS — cross-link 2.1.5), external protocols (HTTP/2, gRPC, WebSocket, Kafka/SQS payloads), and invariants like High Availability, Partition Tolerance, and Disaster Recovery.",
            "LLD requirements govern micro single-process design: class structure, object interfaces, in-memory footprint, thread pools, lock contention, GC pauses, method signatures, exceptions, DTOs, dependency injection, concurrency safety, SOLID principles, and extensibility.",
            "Key idea: HLD constrains LLD (sets traffic & protocol limits); LLD delivers HLD invariants safely inside each process.",
            "Capacity scoping turns business user counts into hardware: Read QPS drives caching and read replicas; Write QPS and IOPS drive sharding and storage engines (B+Tree vs. LSM-Tree); Daily GB × 365 × 5 determines 5-year storage cost and retention tiering.",
            "Key idea: Read/write ratios dictate architecture—100:1 begs for caching; 1:10 begs for write-optimized queues and LSM stores.",
            "Words you need: HLD (High-Level Design, multi-service architecture). LLD (Low-Level Design, classes/code inside one service). DTO (Data Transfer Object). IOPS (disk reads/writes per second). Read:Write Ratio (relative read vs. write load).",
            "Start every project from the single Production Requirements Template: lock Scope & Goals first, enumerate FRs with Gherkin, quantify NFRs (incl. Durability & error rate), and fill the Capacity block (DAU, QPS, ratio, IOPS, daily GB, 5-year TB, incoming/outgoing bandwidth).",
            "For a URL Shortener (100M DAU, 100:1 read/write ratio): HLD sizes ~11,500 read QPS, ~115 write QPS, ~150 GB/year (~750 GB 5-year storage with buffer), HTTP/2 + Redis cache + Postgres/DynamoDB. LLD designs the Base62 encoder interface, collision-safe ID generator, thread-safe pool, and DTO validation.",
            "Keeping both specs cleanly separated lets the infrastructure team provision load balancers and caches while backend engineers finalize clean interfaces and unit tests in parallel.",
            "Under the hood, capacity estimates include a 3x–5x safety factor for peak bursts (average QPS ≠ peak QPS!). Network bandwidth splits incoming payload size × write QPS vs. outgoing payload size × read QPS—where video and feeds quickly saturate egress bills.",
            "Copy-pasteable Production Requirements Template (preserved from the restored archive note):",
            "# [System Name] - Requirements Specification\n  1. Scope & Goals: Objective | In-Scope | Out-of-Scope\n  2. FR-01..N: Workflows, Inputs, Error Paths, Gherkin\n  3. NFRs: Avail 99.99% | Read p99 <20ms | Write p99 <100ms\n     Consistency: Eventual (500ms lag) | Durability: 11 nines\n  4. Capacity Estimation:\n     DAU/MAU | Read QPS | Write QPS | Read:Write (100:1)\n     IOPS | Daily GB/day | 5-Year Storage TB\n     Network BW In (MB/s) | Network BW Out (MB/s)",
            "Pass every template through two gates: Math Gate rejects designs missing 5-year storage, IOPS, or egress bandwidth; Contract Gate rejects LLD specs missing exception handling, DTO validation, or thread-safety invariants.",
            "Revisit capacity assumptions quarterly against real Prometheus telemetry. Actual payload sizes, bot traffic, and retry amplification routinely shift real QPS and storage growth far away from day-one estimates.",
            "Large-scale HLD vs. LLD separation grew out of enterprise architecture (Kruchten 4+1, C4 Model) so teams could discuss distributed scaling without drowning in class diagrams.",
            ["mixing design altitudes", "city map (HLD)", "5-year storage", "Read:Write ratio", "3x–5x safety factor"],
            [
                ("Wrong Altitude Mix-Up vs. Clean HLD/LLD Split", "Compare mixed debates against clean HLD (macro) vs LLD (micro) split.", "Separating altitudes keeps reviews fast and focused on the right decisions."),
                ("Real-Life Analogy — City Map vs. House Plan", "Trace City Map (HLD) -> Floor Plan (LLD) -> Wiring (Code).", "Pick the right zoom level for the problem in front of you."),
                ("Capacity Scoping Conversion Chain", "Follow DAU/MAU -> QPS & IOPS -> 5-Yr Storage & BW.", "Turns business traffic into concrete servers, disks, and NICs."),
                ("HLD Protocols vs. LLD Contracts", "Compare HTTP/2/gRPC/Kafka against signatures/DTOs/DI/SOLID.", "Directly preserves Section 4 of the restored archive note."),
                ("Zooming From HLD Spec to LLD Code", "Follow 1M DAU -> HLD Spec -> LLD Class -> Code.", "Each layer constrains the next cleanly."),
                ("Production Requirements Template Pipeline", "Trace Template -> Scope -> FR/NFR -> Capacity.", "One shared checklist prevents forgetting IOPS, durability, or DR."),
                ("Key Invariants (HLD vs. LLD)", "Scan HLD invariants (HA/DR/CAP), LLD invariants (thread-safe/GC), shared goal.", "Both altitudes defend system correctness under heavy load."),
                ("Read-Heavy vs. Write-Heavy Ratios", "Compare 100:1 Read (cache), 1:1 Balanced, and 1:10 Write (shard/queue).", "Ratio immediately guides storage and caching topology."),
                ("HLD/LLD Template Completeness Gates", "Check Math Gate and Contract Gate before build begins.", "Prevents under-sized clusters and fragile interfaces."),
                ("Re-Sizing Capacity as Traffic Grows 10x", "Loop Actual QPS -> Compare Spec -> Update Math -> Scale Tier.", "Keeps capacity math honest as real usage evolves."),
            ],
            std_tbls(
                ([168, 240, 240], [["Altitude", "Zoom Level", "Feeds"], ["HLD", "Services, regions, data stores", "RFC, C4, cloud sizing"], ["LLD", "Classes, threads, DTOs, locks", "UML, OpenAPI, unit tests"]]),
                ([155, 245, 248], [["Dimension", "HLD Requirements", "LLD Requirements"], ["Scope", "Macro boundaries, pipelines", "Classes, interfaces, memory"], ["Capacity", "QPS, DAU, BW, TB/PB, IOPS", "Heap, thread pools, locks, GC"], ["Protocols", "HTTP/2, gRPC, WS, broker payloads", "Signatures, exceptions, DTOs, DI"], ["Invariants", "HA, Partition Tolerance, DR", "Concurrency, thread safety, SOLID"]]),
                ([175, 235, 238], [["Ratio Pattern", "Example App", "Key Architecture Move"], ["100:1 Read-Heavy", "News Feed, TinyURL", "CDN + Redis + read replicas"], ["1:1 Balanced", "Chat, Collab Docs", "Partitioned DB + WebSockets"], ["1:10 Write-Heavy", "IoT, Telemetry, Logs", "Kafka buffer + LSM/columnar"]]),
                ([175, 225, 248], [["Term", "Formula / Unit", "Why It Matters"], ["Avg QPS", "DAU × reqs / 86,400", "Baseline cluster sizing"], ["Peak QPS", "Avg QPS × 3 to 5", "Prevents spike crashes"], ["5-Yr Storage", "Daily GB × 365 × 5", "Budget & retention planning"]]),
                ([185, 215, 248], [["3 AM Failure Mode", "Template Gap", "Recovery & Prevention"], ["Disk Full Surprise", "Skipped 5-yr storage + logs", "Track growth alerts + TTL retention"], ["Egress Bill Shock", "Ignored outgoing BW MB/s", "Add CDN caching & compression"], ["Deadlock Under Load", "Skipped LLD lock invariant", "Enforce lock ordering & async I/O"]]),
                ([205, 215, 228], [["Mistake", "Why It Hurts", "Fix"], ["Sizing only avg QPS", "Crashes at daily peak", "Multiply by 3x-5x for peak"], ["Ignoring egress BW", "Cloud bills explode", "Estimate BW In & Out separately"], ["Mixing DTOs in HLD", "Stalls system design review", "Park LLD details for step 2"]]),
                ([155, 245, 248], [["Metric", "Typical Tool", "Cross-Link"], ["QPS / Storage Math", "Back-of-the-Envelope", "2.1.5"], ["p99 Tail Latency", "Histogram / k6", "1.14.9"], ["DR / Failover", "Multi-AZ / Multi-Region", "2.6.5"]]),
                ([155, 245, 248], [["Approach", "Pros", "Cons"], ["Strict HLD-first", "Fast macro alignment", "May hide LLD perf snag"], ["Joint HLD+LLD template", "End-to-end safety", "Slightly longer upfront write"]]),
                ([250, 398], [["Interview Question", "Strong Answer"], ["HLD vs. LLD requirements?", "HLD = scale, protocols, DR, CAP; LLD = classes, DTOs, thread safety, GC."], ["Why estimate 5-year storage?", "Drives sharding, cold-tier archival, backups, and cloud budget."]]),
                ([290, 358], [["Self-Check", "Answer"], ["Name all 4 template sections.", "Scope & Goals, FRs, NFRs (incl. Durability), Capacity Estimation."], ["How do you get peak QPS from average?", "Multiply average QPS by 3x–5x (or more for flash-sale spikes)."]]),
            ),
            ["[1] Restored Archive: Archived/0.FUNDAMENTALS/System Requirements/System_Requirements_Engineering.md (Sections 4 & 5)."],
        ),

        # 0.5 Product & Engineering Docs: BRD, PRD, SRS, RFCs & ADRs
        make_cfg(
            id_map["0.5"], "rs05", "0.5 Product & Engineering Docs: BRD, PRD, SRS, RFCs & ADRs",
            "Brain-First 22-Step Study Guide (System Requirements) — knowing when to write a BRD, PRD, SRS, RFC, or ADR, running effective peer reviews, and preserving trade-off memory inside Git [5].",
            "When architectural decisions live only inside Slack threads or verbal meetings, new hires constantly wonder \"why did we pick DynamoDB over Postgres?\"—and teams waste months re-litigating settled decisions or accidentally repeating past mistakes.",
            "In real life: Think of a courtroom. The business case (BRD/PRD) presents the goal. The RFC review is the technical trial debating options A vs. B. The ADR is the final signed ruling placed in the permanent archive so nobody has to re-run the trial next year.",
            "Know three basics first: (1) Audience (who reads the doc: execs, PMs, or engineers), (2) Trade-off (what you give up to gain something else), and (3) Immutable log (append new decisions instead of erasing history).",
            "Five core documents form a clean chain: BRD (Business Requirements Doc — why & ROI), PRD (Product Requirements Doc — user value, FRs & metrics), SRS (Software Requirements Spec — formal exhaustive contract for regulated builds), RFC (Request for Comments — peer-reviewed technical proposal), and ADR (Architecture Decision Record — concise immutable log of one major choice and its consequences).",
            "Right-size the paperwork: a small 1-team change (<2 weeks) only needs a 1-pager. Any multi-team API change, database schema migration, or SLA shift requires a full RFC with options considered, risk/rollback plan, and stakeholder sign-off.",
            "Key idea: Record the rejected options and trade-offs—not just the winning choice—inside every ADR.",
            "Git-versioned ADRs scale effortlessly across hundreds of engineers: store them in `/docs/adr/0007-use-postgres.md`. When traffic grows 10x and forces a pivot, mark ADR-0007 `Superseded by ADR-0014` instead of deleting it.",
            "Key idea: Never delete an old ADR—supersede it and link the new evidence.",
            "Words you need: BRD (business ROI doc). PRD (product spec). SRS (formal contract). RFC (peer-reviewed technical design). ADR (short immutable decision record). Superseded (replaced by a newer ADR).",
            "In sequence: Sponsors approve the BRD for funding → PM drafts the PRD with FRs and success metrics → Architects write an RFC comparing Options A/B/C → Peer engineers review and comment → Once accepted, key choices are distilled into crisp 1-page ADRs committed alongside the code.",
            "Before switching payment events from synchronous REST to Kafka: the team writes RFC-018 evaluating Kafka vs. SQS vs. polling, detailing failure handling, cost, and rollback. After sign-off, ADR-0012 permanently records \"Use Kafka + Transactional Outbox for payment events; accepted trade-off: higher ops complexity.\"",
            "Six months later, a new engineer asks why SQS wasn't used. One 2-minute read of ADR-0012 answers the question immediately—saving a week of debate.",
            "Inside high-performing orgs, RFCs live in Pull Requests or Google Docs with time-boxed comment windows (e.g., 5 business days). Templates enforce mandatory sections: Context, Options Considered (at least 2!), Chosen Design, Security/Cost Impact, and Rollback Plan.",
            "Standard Michael Nygard ADR template (version inside Git next to code):",
            "# ADR-0012: Use Kafka + Outbox for Payment Events\n  Status: Accepted  |  Date: 2026-12-21\n  Context: Sync REST emails caused 12% checkout latency spikes\n  Options:\n    A) Keep sync REST (rejected: blocks user)\n    B) SQS (rejected: lacks replay log for analytics)\n    C) Kafka + Outbox (chosen: replayable + durable)\n  Consequences: +Zero dual-writes, -Kafka ops overhead",
            "Pass every RFC through two gates before coding: Options Gate rejects any proposal presenting only one solution (proves alternatives were weighed); Risk Gate rejects any RFC missing a rollback plan, migration path, or cost estimate.",
            "Avoid \"zombie RFCs\" that sit open for months. Assign a single DRI (Directly Responsible Individual) to resolve comments and close the decision as Accepted or Rejected within one sprint.",
            "Formal IEEE SRS documents dominated the 1980s. Internet companies (Google, Amazon, Stripe) popularized lightweight RFCs and 6-pagers, while Michael Nygard introduced ADRs in 2011.",
            ["re-litigating settled decisions", "rejected options", "Superseded", "Options Gate", "zombie RFCs"],
            [
                ("Tribal Chat Memory vs. Versioned Design Docs", "Compare left Slack memory against right RFC + ADR chain.", "Written decisions outlive chat scrollback and team turnover."),
                ("Real-Life Analogy — Court Transcript & Law", "Follow Business Case -> Technical Trial -> Final Ruling.", "Write rulings down once so teams move forward instead of re-debating."),
                ("BRD -> PRD -> SRS Scope Ladder", "Read BRD (Why/ROI) -> PRD (What/Metrics) -> SRS (Contract).", "Each document serves a distinct audience and level of rigor."),
                ("RFC Lifecycle (Draft -> Review -> Ship)", "Trace Draft RFC -> Peer Review -> Accepted/Archived.", "Cheap feedback during review catches expensive design flaws early."),
                ("From Business Goal to ADR in Git", "Follow Sponsor -> PRD -> RFC Review -> ADR-007.md.", "Keeps context right beside the code it governs."),
                ("Anatomy of an Architecture Decision Record", "Scan Context -> Options A/B -> Decision -> Consequences.", "Explicitly lists both benefits and accepted downsides."),
                ("One-Pager vs. Full RFC", "Compare lightweight 1-pager against cross-team full RFC.", "Match document weight to blast radius and risk."),
                ("Superseding an Old ADR Safely", "Follow ADR-003 (Superseded) -> New Evidence -> ADR-014.", "Preserves institutional memory without deleting history."),
                ("RFC Approval & Sign-Off Gates", "Check Options Gate and Risk Gate; red arrows block approval.", "Ensures real alternatives and rollback plans exist."),
                ("Doc Review & ADR Update Feedback Loop", "Loop Ship Code -> Measure Prod -> Spot Trade-Off -> New ADR.", "Keeps documentation honest as real load shifts."),
            ],
            std_tbls(
                ([168, 240, 240], [["Doc", "Answers", "When Created"], ["BRD / PRD", "Why & What", "Before engineering design"], ["SRS / RFC", "How (Options & Risks)", "Before coding major work"], ["ADR", "Why X over Y", "When a major decision locks"]]),
                ([155, 245, 248], [["Document", "Primary Audience", "Typical Length"], ["BRD", "Executives & Finance", "2-4 pages"], ["PRD", "PM, Design, Engineering", "2-6 pages"], ["SRS", "Compliance, Contractors, QA", "20-100 pages"], ["RFC", "Peer & Staff Engineers", "3-8 pages"], ["ADR", "Future Engineers (in Git)", "1 page"]]),
                ([175, 235, 238], [["Scenario", "Recommended Doc", "Why"], ["Small API field addition", "1-Pager / PR description", "Low risk, fast iteration"], ["New microservice / DB", "Full RFC + 1-2 ADRs", "High cost to reverse later"], ["Medical / Banking audit", "SRS + signed ADRs", "Legal traceability required"]]),
                ([175, 225, 248], [["Term", "Meaning", "Simple Analogy"], ["RFC", "Request for Comments", "Peer-reviewed blueprint"], ["ADR", "Architecture Decision Record", "1-page receipt for a choice"], ["DRI", "Directly Responsible Individual", "Single owner closing the loop"]]),
                ([185, 215, 248], [["3 AM Failure Mode", "Doc Gap", "Prevention"], ["No Rollback During Outage", "RFC skipped Risk Gate", "Require rollback section in template"], ["Repeat Failed DB Choice", "Zero ADRs written", "Commit 1-page ADR on every major pick"], ["Zombie RFC Stalls Launch", "No DRI or deadline", "Time-box review to 5 business days"]]),
                ([205, 215, 228], [["Mistake", "Why It Hurts", "Fix"], ["Only 1 option in RFC", "Rubber-stamp review", "Always compare 2-3 real options"], ["Deleting old ADRs", "Loses why things changed", "Mark Superseded + link new ADR"], ["Writing SRS for MVP", "Kills startup velocity", "Use lean PRD + 1-pager"]]),
                ([155, 245, 248], [["Pair", "Core Difference", "Key Link"], ["PRD vs. RFC", "What vs. How", "RFC links back to PRD"], ["RFC vs. ADR", "Proposal vs. Decision receipt", "Distill accepted RFC into ADR"]]),
                ([155, 245, 248], [["Style", "Best For", "Trade-Off"], ["1-Pager", "Small changes, 1 team", "Fast, minimal ceremony"], ["Full RFC + ADR", "Multi-team, hard-to-reverse", "Slower upfront, avoids huge rework"]]),
                ([250, 398], [["Interview Question", "Strong Answer"], ["RFC vs. ADR?", "RFC explores options for peer review; ADR permanently records the chosen decision and trade-offs."], ["When should you skip a full RFC?", "When the change is small, reversible, and contained inside one team."]]),
                ([290, 358], [["Self-Check", "Answer"], ["Why keep rejected options in an ADR?", "Stops future engineers from re-proposing already-disproved ideas."], ["How do you retire an outdated ADR?", "Mark its status 'Superseded' and link to the replacement ADR."]]),
            ),
            ["[5] Michael Nygard — Documenting Architecture Decisions (2011)."],
        ),

        # 0.6 Visualizing Requirements (UML/C4) & Traceability (RTM)
        make_cfg(
            id_map["0.6"], "rs06", "0.6 Visualizing Requirements (UML/C4) & Traceability (RTM)",
            "Brain-First 22-Step Study Guide (System Requirements) — turning text specs into clear Use Case, Sequence, State, and C4 diagrams, and preventing silent scope drift with a Requirement Traceability Matrix (RTM) [2].",
            "Long walls of text hide missing actors, illegal state transitions, and untested edge cases. Worse, three months after launch, specs silently drift away from real production code—nobody knows which tests cover which business rules.",
            "In real life: A subway system pairs two tools: a visual map (UML/C4) so riders see every station and transfer in 5 seconds, and an inspection log (RTM) proving every single stop was safety-checked before opening.",
            "Know three basics first: (1) Diagram scope (one diagram answers one question—never jam everything into one canvas), (2) State transition (legal move from state A to B), and (3) Traceability ID (unique key like FR-01 or NFR-02).",
            "Choose the simplest visual that removes today's confusion: Use Case & C4 Context diagrams show actors and system boundaries; Sequence diagrams show step-by-step API/async calls over time; Activity diagrams show branching business workflows; State Machine diagrams lock legal entity lifecycles (e.g., DRAFT → PAID → REFUNDED).",
            "A Requirement Traceability Matrix (RTM) links every ID forward (FR → RFC/UML → API/Code → Automated Test/SLO) to catch untested requirements, and backward (Code → FR → Business Goal) to catch gold-plated dead code.",
            "Key idea: Visual diagrams expose blind spots in 10 seconds; the RTM proves nothing slipped through untested.",
            "In small teams, an RTM is simply a Markdown table or Jira/Linear label linking issue IDs to PRs and test files. In regulated enterprises (medical, banking, aviation), automated CI tools verify 100% forward and backward coverage before every release.",
            "Key idea: Unlinked pull requests are an instant early-warning signal for untracked scope creep.",
            "Words you need: Use Case (actor-to-feature view). C4 Model (Context, Container, Component, Code zoom levels). State Machine (legal statuses + transitions). RTM (Requirement Traceability Matrix). Requirement Drift (code diverging from docs).",
            "Connect everything end-to-end: start from FR/NFR IDs (0.2–0.3) → model actors & boundaries (Use Case/C4) and lifecycles (Sequence/State) → add IDs to RFCs/ADRs (0.5) → reference IDs in PR titles and Gherkin tests → fail CI if an orphan ID lacks a passing test.",
            "For an Order lifecycle: a State Machine diagram explicitly permits `DRAFT → PAID → SHIPPED → DELIVERED` and `PAID → REFUNDED`, while forbidding illegal jumps like `DRAFT → REFUNDED`—preventing a classic production financial bug before coding starts.",
            "The RTM row for `FR-01` links directly to `RFC-018`, `SeqDiagram-Checkout`, `POST /v1/orders`, `checkout.feature`, and the `checkout_p99` Grafana alert.",
            "Modern teams store diagrams as code (Mermaid, PlantUML, Structurizr C4 DSL) right inside Git so diffs are reviewable in PRs—eliminating stale exported PNGs trapped in forgotten wiki pages.",
            "Lightweight Git-friendly RTM table (paste into `/docs/rtm.md`):",
            "| ID     | Design Doc | Diagram         | API / Code        | Test / Live SLO       |\n"
            "|--------|------------|-----------------|-------------------|-----------------------|\n"
            "| FR-01  | RFC-018    | Seq-Checkout    | POST /v1/orders   | checkout.feature (CI) |\n"
            "| FR-02  | RFC-018    | State-Inventory | reserveStock()    | lock_race_test (CI)   |\n"
            "| NFR-01 | RFC-018    | C4-Container    | Gateway + Redis   | p99 < 250ms Alert     |",
            "Enforce two Release Sign-Off Gates using the RTM: Link Gate catches orphan FR IDs missing a design or code link; Test Gate blocks shipping any critical FR/NFR without at least one green automated test or live SLO probe.",
            "Treat specs, diagrams-as-code, and tests as one synced Git commit. Whenever a PR changes checkout behavior, update the Mermaid sequence/state diagram and Gherkin test in the same PR so drift never begins.",
            "UML standardized modeling diagrams in 1997 (Booch, Rumbaugh, Jacobson); Simon Brown introduced the leaner C4 Model in the 2000s–2010s specifically for modern software architecture.",
            ["walls of text", "illegal state transitions", "Requirement Drift", "orphan ID", "diagrams as code"],
            [
                ("Wall-of-Text Spec vs. Visual + RTM", "Compare left blind spots/drift against right visual clarity + RTM.", "Diagrams surface missing paths fast while RTM prevents silent drift."),
                ("Real-Life Analogy — Subway Map & Ticket Log", "Follow System Map -> Route Schedule -> Audit Log.", "Maps communicate flow; logs prove every stop was verified."),
                ("Picking the Right UML/C4 Diagram", "Scan Use Case/C4 -> Sequence -> State/Activity.", "Use the simplest diagram that clarifies today's question."),
                ("Bridging Requirements to UML & C4", "Trace FR/Actors -> Use Case+Seq -> C4 Container.", "Shows seamless handoff from 0.2 specs into architecture views."),
                ("End-to-End Traceability Chain", "Follow FR-01 ID -> RFC/UML -> API/Code -> Test/SLO.", "Connects every line of production code to verified business intent."),
                ("Detecting Scope Creep With RTM", "Trace New Request -> Check RTM -> No FR ID? -> Block/RFC.", "Catches untracked work before it quietly inflates sprint scope."),
                ("State Machine Preventing Illegal Transitions", "Read DRAFT -> PAID -> REFUNDED.", "Explicit legal transitions block impossible bugs like refunding unpaid orders."),
                ("Forward vs. Backward Traceability", "Compare Forward (coverage) against Backward (relevance).", "Forward catches untested specs; backward catches dead/gold-plated code."),
                ("Traceability & Release Sign-Off Gates", "Check Link Gate and Test Gate; red arrows block release.", "Ensures critical requirements actually ship with passing tests."),
                ("Continuous Anti-Drift RTM Sync Loop", "Loop Change Req -> Update FR/RFC -> Update Diagram -> Pass CI.", "Keeps docs, diagrams, and code permanently aligned inside Git."),
            ],
            std_tbls(
                ([168, 240, 240], [["Diagram", "Answers", "Best Stage"], ["Use Case / C4", "Who & system boundaries", "0.1 / HLD kickoff"], ["Sequence", "API & async call order", "0.2 / RFC review"], ["State Machine", "Legal status transitions", "0.2 / LLD design"]]),
                ([155, 245, 248], [["Diagram Type", "Shows", "Prevents"], ["Use Case", "Actors & core features", "Missing roles or entry points"], ["C4 Context/Container", "Apps, DBs, external APIs", "Blurred service boundaries"], ["Sequence", "Timed sync/async calls", "Blocking calls & race bugs"], ["Activity", "Branching decisions", "Missed error branches"], ["State Machine", "Valid entity states", "Illegal status jumps"]]),
                ([175, 235, 238], [["Team Size", "RTM Tool", "Rigor Level"], ["Startup / Solo", "Markdown table in Git", "Top 10 critical FR/NFRs"], ["Growth SaaS", "Jira/Linear + PR IDs", "All sprint stories + CI tests"], ["Regulated Enterprise", "Automated ALM / CI gate", "100% forward & backward audit"]]),
                ([175, 225, 248], [["Term", "Meaning", "Analogy"], ["RTM", "Traceability table", "Master checklist from wish to test"], ["C4 Model", "4-level architecture zoom", "Google Earth for software"], ["Diagrams-as-Code", "Mermaid/PlantUML in Git", "Text source that renders cleanly"]]),
                ([185, 215, 248], [["3 AM Failure Mode", "Visual/RTM Gap", "Prevention"], ["Refunded Unpaid Order", "No State Machine diagram", "Enforce legal transitions in code"], ["Regression After Refactor", "Critical FR lacked CI test", "Require RTM test link before merge"], ["Stale Wiki Architecture", "PNG never updated in PR", "Store Mermaid/C4 right in Git"]]),
                ([205, 215, 228], [["Mistake", "Why It Hurts", "Fix"], ["1 giant mega-diagram", "Nobody can read it", "1 question per small diagram"], ["Only forward RTM", "Keeps unused dead code", "Check backward links quarterly"], ["Static PNGs in wiki", "Drifts within 2 weeks", "Use diagrams-as-code in PRs"]]),
                ([155, 245, 248], [["Model", "Focus", "Strength"], ["UML 2.5", "Detailed OOP & behavior", "Rich Sequence & State specs"], ["C4 Model", "Modern cloud topology", "Simple, executive-friendly zoom"]]),
                ([155, 245, 248], [["Direction", "Flow", "Catches"], ["Forward RTM", "FR -> Design -> Code -> Test", "Untested / missing features"], ["Backward RTM", "Code -> FR -> Goal", "Gold-plating / unused code"]]),
                ([250, 398], [["Interview Question", "Strong Answer"], ["Forward vs. backward traceability?", "Forward ensures every FR is built & tested; backward ensures every piece of code has a business reason."], ["Which UML/C4 diagram do you draw first?", "C4 Context/Use Case for boundaries, then Sequence for key flows and State for tricky lifecycles."]]),
                ([290, 358], [["Self-Check", "Answer"], ["Why store diagrams as code?", "Diffable in PRs, stays synced with code, never rots in a forgotten wiki."], ["How does a State Machine prevent bugs?", "Blocks illegal transitions (like DRAFT -> REFUNDED) by construction."]]),
            ),
            ["[2] IEEE 29148 — Requirements Traceability & Modeling.", "[6] Simon Brown — The C4 Model for Visualising Software Architecture."],
        ),
    ]


def publish_22step(cfg: dict) -> None:
    items = req.make_brain_first_items(cfg)
    _write_doc(cfg["doc_id"], cfg["title"], items, cfg["yellow"], set(cfg["code"].split("\n")))
    ok = postpublish_verify(cfg["doc_id"], "t.0")
    print(f"[DONE] {cfg['title']} ({cfg['doc_id']}) -> postpublish_verify={ok}", flush=True)
    assert ok, f"Gate failed on {cfg['title']}!"


if __name__ == "__main__":
    map_path = Path(__file__).resolve().parent / "requirements_docs_map.json"
    rows = json.loads(map_path.read_text(encoding="utf-8"))
    id_map = {r["num"]: r["doc_id"] for r in rows}
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target in ("all", "rs00"):
        publish_overview(id_map["0.0"])
    cfgs = make_series_configs(id_map)
    for c in cfgs:
        if target in ("all", c["prefix"]):
            publish_22step(c)
