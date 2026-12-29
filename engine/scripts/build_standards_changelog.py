"""Builds the colorful, auto-synced 'Standards Changelog' tab payloads for the Master Google Sheet.

Reads active SHA8 fingerprints, Doc Sync (Col I) / Slide Sync (Col J) counts, and persistent
version history (`engine/state/standards_changelog_history.json`), appending a new entry
whenever `doc_std_hash` or `slide_std_hash` changes. Writes:
  - `engine/state/sheet_standards_changelog_raw.json` (values + live KPI formulas + full styling)

Usage:
    python engine/scripts/build_standards_changelog.py
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LEDGER_PATH = REPO / "engine" / "state" / "note_standards_ledger.json"
HISTORY_PATH = REPO / "engine" / "state" / "standards_changelog_history.json"
RAW_OUT_PATH = REPO / "engine" / "state" / "sheet_standards_changelog_raw.json"

CHANGELOG_SHEET_ID = 1009470665  # 'Standards Changelog' tab in Master Sheet
TAB_NAME = "Standards Changelog"


def _rgb(hex_str: str) -> dict[str, float]:
    h = hex_str.lstrip("#")
    return {
        "red": round(int(h[0:2], 16) / 255.0, 4),
        "green": round(int(h[2:4], 16) / 255.0, 4),
        "blue": round(int(h[4:6], 16) / 255.0, 4),
    }


def _seed_history(doc_hash: str, slide_hash: str) -> list[dict]:
    return [
        {
            "date": "29/12/2026 07:56 AM",
            "track": "Doc + Slide",
            "hash": f"DOC-{doc_hash} / SLD-{slide_hash}",
            "rule": "Dual Sync + Source Tracker",
            "summary": "Split single Standards Sync into independent Doc Sync (Col I) & Slide Sync (Col J); added 34/34 Hussein Nasser 100% SOURCE_ONLY rows to _NoteSourcesDB & O:V Switcher.",
            "files": "watch_standards_sync.py, audit_master_sheet.py, Master Sheet",
            "status": "Active",
        },
        {
            "date": "29/12/2026 06:15 AM",
            "track": "Google Slide",
            "hash": f"SLD-{slide_hash}",
            "rule": "Rule 152 (Cartoon Movie)",
            "summary": "Replaced old static Comic slide with dynamic Multi-Scene Pure Cartoon Movie (hand-crafted visual storytelling, zero recycled note text, nothing preserved). 0.2 OSI Model (57 slides) is the gold sample.",
            "files": "slide-gold-standard.md, render_cartoon_movie.py, watch_rules_gate.py",
            "status": "Active",
        },
        {
            "date": "28/12/2026 11:30 PM",
            "track": "Google Doc",
            "hash": f"DOC-{doc_hash}",
            "rule": "Rule 151 (8-Section + Summary)",
            "summary": "Upgraded all 34 Hussein Nasser Docs: 9.7 in landscape, 11.5 pt body, 20 pt centered section titles, Sky-Blue Topic Sentence box + 2-col Summary Table (Stage/Part 11.5/11.8 pt), auto-embedded Slide 1 preview card.",
            "files": "note-gold-standard.md, universal_note_builder.py",
            "status": "Active",
        },
        {
            "date": "28/12/2026 08:40 PM",
            "track": "Google Doc",
            "hash": "R149",
            "rule": "Rule 149 (SOURCE_ONLY Mode)",
            "summary": "Added SOURCE_ONLY vs FULL_RESEARCH switch: strict 100% course fidelity with [1] only and 0 external RFCs/blogs when requested.",
            "files": "universal_rules.md",
            "status": "Superseded",
        },
        {
            "date": "28/12/2026 05:10 PM",
            "track": "Doc + Slide",
            "hash": "R146–R148",
            "rule": "Rules 146–148 (Visuals & Links)",
            "summary": "Mandated 3-tier illustrated analogies (Nano Banana → Playwright 4K), 'What Figure N Teaches:' walkthroughs (0 back-to-back diagrams), and direct #slide=id.<OBJECT_ID> deep-slide links.",
            "files": "universal_rules.md, pro_c4_diagrams.py",
            "status": "Superseded",
        },
        {
            "date": "28/12/2026 01:00 PM",
            "track": "Doc + Slide",
            "hash": "R138–R142",
            "rule": "Rules 138–142 (Clarity & Sources)",
            "summary": "Pattern → Protocol → Style → Tool 4-step ladder, removed giant glossary tables in favor of Blue #1D4ED8 inline defs, added yellow #FEF08A [Source: ...] tags and 95–100% concept capture.",
            "files": "universal_rules.md, watch_rules_gate.py",
            "status": "Superseded",
        },
    ]


def load_and_update_history(doc_hash: str, slide_hash: str, changed_doc: list[str] | None = None, changed_slide: list[str] | None = None) -> list[dict]:
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    if HISTORY_PATH.exists():
        try:
            hist = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
            if not isinstance(hist, list):
                hist = []
        except Exception:
            hist = []
    else:
        hist = _seed_history(doc_hash, slide_hash)

    latest_hash = hist[0].get("hash", "") if hist else ""
    target_hash = f"DOC-{doc_hash} / SLD-{slide_hash}"
    if (changed_doc or changed_slide) and target_hash != latest_hash and doc_hash not in latest_hash:
        track = "Doc + Slide" if (changed_doc and changed_slide) else ("Google Doc" if changed_doc else "Google Slide")
        files = ", ".join((changed_doc or []) + (changed_slide or []))
        for item in hist:
            if item.get("status") == "Active":
                item["status"] = "Previous"
        hist.insert(0, {
            "date": datetime.now().strftime("%d/%m/%Y %I:%M %p"),
            "track": track,
            "hash": f"DOC-{doc_hash}" if track == "Google Doc" else (f"SLD-{slide_hash}" if track == "Google Slide" else target_hash),
            "rule": "Auto-Detected Standard Drift",
            "summary": f"Watcher detected modified standard file(s): {files}. Older Synced rows flipped to Needs Update.",
            "files": files[:160],
            "status": "Active",
        })
        hist = hist[:40]
    HISTORY_PATH.write_text(json.dumps(hist, indent=2, ensure_ascii=False), encoding="utf-8")
    return hist


def _cell(val, bg="#FFFFFF", fg="#0F172A", bold=False, italic=False, size=9.5, align="LEFT", valign="TOP", wrap="WRAP", is_formula=False):
    val_key = "formulaValue" if is_formula else "stringValue"
    return {
        "userEnteredValue": {val_key: str(val)},
        "userEnteredFormat": {
            "backgroundColor": _rgb(bg),
            "horizontalAlignment": align,
            "verticalAlignment": valign,
            "wrapStrategy": wrap,
            "padding": {"top": 4, "bottom": 4, "left": 8, "right": 8},
            "textFormat": {
                "fontFamily": "Arial",
                "fontSize": int(round(size)),
                "bold": bold,
                "italic": italic,
                "foregroundColor": _rgb(fg),
            },
        },
    }


def _merged_banner(row_0: int, text: str, bg: str, fg: str, size: int = 11, bold: bool = True, italic: bool = False, align: str = "LEFT", height: int = 32):
    return (
        {
            "mergeCells": {
                "range": {"sheetId": CHANGELOG_SHEET_ID, "startRowIndex": row_0, "endRowIndex": row_0 + 1, "startColumnIndex": 0, "endColumnIndex": 6},
                "mergeType": "MERGE_ALL",
            }
        },
        {
            "updateCells": {
                "range": {"sheetId": CHANGELOG_SHEET_ID, "startRowIndex": row_0, "endRowIndex": row_0 + 1, "startColumnIndex": 0, "endColumnIndex": 6},
                "rows": [{"values": [_cell(text, bg=bg, fg=fg, bold=bold, italic=italic, size=size, align=align, valign="MIDDLE")]}],
                "fields": "userEnteredValue,userEnteredFormat",
            }
        },
        {
            "updateDimensionProperties": {
                "range": {"sheetId": CHANGELOG_SHEET_ID, "dimension": "ROWS", "startIndex": row_0, "endIndex": row_0 + 1},
                "properties": {"pixelSize": height},
                "fields": "pixelSize",
            }
        },
    )


def _row_height(row_0: int, end_0: int, px: int):
    return {
        "updateDimensionProperties": {
            "range": {"sheetId": CHANGELOG_SHEET_ID, "dimension": "ROWS", "startIndex": row_0, "endIndex": end_0},
            "properties": {"pixelSize": px},
            "fields": "pixelSize",
        }
    }


def _write_table_row(row_0: int, vals: list[str], bg: str, fg_list: list[str] | None = None, bold_cols: set[int] | None = None, size: float = 9, align_cols: dict[int, str] | None = None, height: int | None = None):
    fg_list = fg_list or ["#0F172A"] * len(vals)
    bold_cols = bold_cols or set()
    align_cols = align_cols or {}
    cells = [
        _cell(vals[i], bg=bg, fg=fg_list[i], bold=(i in bold_cols), size=size, align=align_cols.get(i, "LEFT"), valign="MIDDLE" if height and height <= 28 else "TOP")
        for i in range(len(vals))
    ]
    reqs = [{
        "updateCells": {
            "range": {"sheetId": CHANGELOG_SHEET_ID, "startRowIndex": row_0, "endRowIndex": row_0 + 1, "startColumnIndex": 0, "endColumnIndex": len(vals)},
            "rows": [{"values": cells}],
            "fields": "userEnteredValue,userEnteredFormat",
        }
    }]
    if height:
        reqs.append(_row_height(row_0, row_0 + 1, height))
    return reqs


def build_changelog_payload(ledger: dict, changed_doc: list[str] | None = None, changed_slide: list[str] | None = None) -> Path:
    comps = ledger.get("component_hashes", {})
    doc_hash = ledger.get("doc_std_hash", "unknown")
    slide_hash = ledger.get("slide_std_hash", "unknown")
    now_str = datetime.now().strftime("%d/%m/%Y %I:%M %p")
    hist = load_and_update_history(doc_hash, slide_hash, changed_doc, changed_slide)

    reqs: list[dict] = [
        # Clear previous merges / values in A1:F80
        {"unmergeCells": {"range": {"sheetId": CHANGELOG_SHEET_ID, "startRowIndex": 0, "endRowIndex": 80, "startColumnIndex": 0, "endColumnIndex": 6}}},
        # Freeze title rows & hide gridlines cleanly
        {
            "updateSheetProperties": {
                "properties": {
                    "sheetId": CHANGELOG_SHEET_ID,
                    "gridProperties": {"frozenRowCount": 2, "hideGridlines": True},
                    "tabColor": _rgb("#4F46E5"),
                },
                "fields": "gridProperties.frozenRowCount,gridProperties.hideGridlines,tabColor",
            }
        },
    ]

    # Column widths A:F
    for ci, px in enumerate([155, 210, 320, 290, 175, 115]):
        reqs.append({
            "updateDimensionProperties": {
                "range": {"sheetId": CHANGELOG_SHEET_ID, "dimension": "COLUMNS", "startIndex": ci, "endIndex": ci + 1},
                "properties": {"pixelSize": px},
                "fields": "pixelSize",
            }
        })

    # Row 0: Hero Title Banner
    reqs.extend(_merged_banner(0, "📐  STANDARDS CHANGELOG  ·  Google Docs & Google Slides Latest Updates", "#0F172A", "#FFFFFF", size=14, bold=True, align="LEFT", height=48))
    # Row 1: Subtitle
    reqs.extend(_merged_banner(1, f"Auto-synced by watch_standards_sync.py (v3 Dual-Track)   ·   Last Checked: {now_str}   ·   Col I = Doc Sync  |  Col J = Slide Sync", "#E2E8F0", "#334155", size=9, bold=False, italic=True, align="LEFT", height=26))
    # Row 2: Spacer
    reqs.append(_row_height(2, 3, 12))

    # Row 3 & 4: Live KPI Cards
    kpi_headers = [
        ("DOC STANDARD", "#3730A3"),
        ("DOC SYNCED (COL I)", "#047857"),
        ("SLIDE STANDARD", "#6D28D9"),
        ("SLIDE SYNCED (COL J)", "#0F766E"),
        ("TOTAL WRITTEN", "#1E293B"),
        ("SOURCE MODE", "#B45309"),
    ]
    reqs.append({
        "updateCells": {
            "range": {"sheetId": CHANGELOG_SHEET_ID, "startRowIndex": 3, "endRowIndex": 4, "startColumnIndex": 0, "endColumnIndex": 6},
            "rows": [{"values": [_cell(lbl, bg=bg, fg="#FFFFFF", bold=True, size=8.5, align="CENTER", valign="MIDDLE") for lbl, bg in kpi_headers]}],
            "fields": "userEnteredValue,userEnteredFormat",
        }
    })
    reqs.append(_row_height(3, 4, 24))

    f_doc_synced = "=COUNTIF('1. Fundamentals'!I2:I500,\"Synced\")+COUNTIF('2. HLD'!I2:I500,\"Synced\")+COUNTIF('4. Projects'!I2:I500,\"Synced\")&\" Synced\""
    f_slide_synced = "=COUNTIF('1. Fundamentals'!J2:J500,\"Synced\")+COUNTIF('2. HLD'!J2:J500,\"Synced\")+COUNTIF('4. Projects'!J2:J500,\"Synced\")&\" Synced\""
    f_total_written = "=COUNTIF('1. Fundamentals'!I2:I500,\"Synced\")+COUNTIF('1. Fundamentals'!I2:I500,\"Needs Update\")+COUNTIF('2. HLD'!I2:I500,\"Synced\")+COUNTIF('2. HLD'!I2:I500,\"Needs Update\")+COUNTIF('4. Projects'!I2:I500,\"Synced\")+COUNTIF('4. Projects'!I2:I500,\"Needs Update\")&\" Notes\""
    kpi_vals = [
        (f"Rule 151 · DOC-{doc_hash}", "#EEF2FF", "#312E81", False),
        (f_doc_synced, "#DCFCE7", "#15803D", True),
        (f"Rule 152 · SLD-{slide_hash}", "#F3E8FF", "#5B21B6", False),
        (f_slide_synced, "#CCFBF1", "#0F766E", True),
        (f_total_written, "#F1F5F9", "#0F172A", True),
        ("SOURCE_ONLY / FULL", "#FEF3C7", "#92400E", False),
    ]
    reqs.append({
        "updateCells": {
            "range": {"sheetId": CHANGELOG_SHEET_ID, "startRowIndex": 4, "endRowIndex": 5, "startColumnIndex": 0, "endColumnIndex": 6},
            "rows": [{"values": [_cell(v, bg=bg, fg=fg, bold=True, size=11, align="CENTER", valign="MIDDLE", is_formula=isf) for v, bg, fg, isf in kpi_vals]}],
            "fields": "userEnteredValue,userEnteredFormat",
        }
    })
    reqs.append(_row_height(4, 5, 40))

    # Row 5: Spacer
    reqs.append(_row_height(5, 6, 14))

    # Section 1: Active Google Doc Standard
    reqs.extend(_merged_banner(6, "📄   ACTIVE GOOGLE DOC STANDARD  —  Latest Features  (Tracked in Outline Col I: Doc Sync)", "#312E81", "#FFFFFF", size=10.5, bold=True, align="LEFT", height=32))
    reqs.extend(_write_table_row(7, ["Rule / Tag", "Feature Area", "What Is Required Now", "Visual / Readability Impact", "Tracked File", "SHA8"], "#E0E7FF", ["#1E1B4B"] * 6, {0, 1, 2, 3, 4, 5}, size=9, align_cols={5: "CENTER"}, height=26))

    doc_rows = [
        ("Rule 151", "Layout & Typography", "8-Section Story Format · 9.7 in landscape · 11.5 pt body prose · 20 pt centered colored section titles", "High-contrast textbook scanability on wide screens & PDF exports", "note-gold-standard.md", comps.get("note", "—")),
        ("Rule 151", "Summary Card + Table", "Sky-Blue (#E0F2FE) centered Topic Sentence box + 2-column Summary Table (Stage/Part 11.5/11.8 pt, Indigo #4F46E5 banner)", "Instant executive roadmap at the top of every note (never prose walls)", "universal_note_builder.py", comps.get("builder", "—")),
        ("Rule 83 / 140", "Zero Unexplained Terms", "Inline Blue (#1D4ED8) definitions in brackets on first mention; giant glossary tables permanently retired", "Absolute beginners read smoothly without scrolling back and forth", "universal_rules.md", comps.get("rules", "—")),
        ("Rule 37 / 64", "Frequent Inline Unpacking", "Break down tough sentences right beside them ('that is', 'in other words', bold Teal); ordering markers on new lines", "Translates instructor jargon into crystal-clear plain English", "universal_rules.md", comps.get("rules", "—")),
        ("Rule 141 / 149", "Source Provenance & Scope", "Yellow (#FEF08A) [Source: ...] tags for user sources; SOURCE_ONLY (100% course, [1] only) vs FULL_RESEARCH switch", "Complete transparency between course facts and external research", "rules-system_design.md", comps.get("sd_rules", "—")),
        ("Rule 147 / 148", "4K Diagrams & Walkthroughs", "Pro C4-Plus 4K diagrams + 3-tier illustrated analogies + 'What Figure N Teaches:' brief walkthrough (0 back-to-back diagrams)", "Every graphic earns its space and teaches visually on first glance", "pro_c4_diagrams.py", comps.get("diagram", "—")),
        ("Rule 144 / 146", "Slide Preview & Deep Links", "Auto-embedded universal Slide 1 Storyboard Preview Card + direct #slide=id.<OBJECT_ID> links to matching animations", "One click jumps from Doc section straight to the exact animated slide", "universal_note_builder.py", comps.get("builder", "—")),
        ("Rule 140", "Code & Cold-Read Audit", "Real runnable code/CLI in Sec 5 (no static dict summaries) + exact N-counts + mandatory Agent 05 Cold-Read Audit", "Zero hand-waving; standalone zero-to-senior mastery", "note-gold-standard.md", comps.get("note", "—")),
    ]
    for idx, row_vals in enumerate(doc_rows):
        r0 = 8 + idx
        bg = "#FFFFFF" if idx % 2 == 0 else "#F5F7FF"
        reqs.extend(_write_table_row(r0, list(row_vals), bg, ["#3730A3", "#0F172A", "#1E293B", "#334155", "#475569", "#3730A3"], {0, 1, 5}, size=8.5, align_cols={5: "CENTER"}, height=44))

    # Spacer
    reqs.append(_row_height(16, 17, 14))

    # Section 2: Active Google Slide Standard
    reqs.extend(_merged_banner(17, "🎬   ACTIVE GOOGLE SLIDE STANDARD  —  Latest Features  (Tracked in Outline Col J: Slide Sync)", "#5B21B6", "#FFFFFF", size=10.5, bold=True, align="LEFT", height=32))
    reqs.extend(_write_table_row(18, ["Rule / Tag", "Feature Area", "What Is Required Now", "Visual / Storytelling Impact", "Tracked File", "SHA8"], "#EDE9FE", ["#3B0764"] * 6, {0, 1, 2, 3, 4, 5}, size=9, align_cols={5: "CENTER"}, height=26))

    slide_rows = [
        ("Rule 152", "Pure Cartoon Movie", "Dynamic multi-scene animated story (e.g. 10 scenes, S1..S10 jump bar) so a beginner grasps the topic from visuals alone", "Movie-like intuition replacing dry bullet slides — gold sample: 0.2 OSI Model", "render_cartoon_movie.py", comps.get("movie", "—")),
        ("Rule 152", "Creative Visual Scenes", "Hand-crafted unique sets, sight gags & character actions — ZERO recycled note paragraphs or generic text-box slides", "True out-of-the-box visual storytelling rather than wall-of-text comics", "slide-gold-standard.md", comps.get("slide", "—")),
        ("Rule 152", "Dynamic-Only Policy", "NOTHING IS PRESERVED — legacy static Comic slides are removed; decks rebuild dynamically to the newest active rules", "Zero dead legacy slides cluttering decks when standards evolve", "slide-gold-standard.md", comps.get("slide", "—")),
        ("Rule 144 / 146", "Course Flipbook Animations", "2× Retina Zero-GIF step-by-step course walkthrough animations with clickable deep-slide IDs referenced from the Doc", "Smooth frame-by-frame playback directly inside Google Slides", "universal_opener.py", comps.get("opener", "—")),
        ("Rule 138 / 125", "Ladder Slide & Cloud-Only", "Dedicated 'Protocols, Styles & Tools' slide after Takeaway; 100% cloud Google Slides (zero local .pptx retained)", "Crisp hierarchy & zero wasted local disk files", "universal_opener.py", comps.get("opener", "—")),
        ("Rule 147 / 140", "3-Tier Art & /present Links", "Nano Banana (Tier 1) → Playwright 4K layered vector (Tier 3); Master Sheet Col D always uses direct /present URLs", "Resilient art pipeline + instant full-screen presentation launch", "watch_rules_gate.py", comps.get("gate", "—")),
    ]
    for idx, row_vals in enumerate(slide_rows):
        r0 = 19 + idx
        bg = "#FFFFFF" if idx % 2 == 0 else "#FAF5FF"
        reqs.extend(_write_table_row(r0, list(row_vals), bg, ["#6D28D9", "#0F172A", "#1E293B", "#334155", "#475569", "#6D28D9"], {0, 1, 5}, size=8.5, align_cols={5: "CENTER"}, height=44))

    # Spacer
    reqs.append(_row_height(25, 26, 14))

    # Section 3: Version Changelog History
    reqs.extend(_merged_banner(26, "🕒   VERSION CHANGELOG HISTORY  —  Auto-Appended by watch_standards_sync.py on Standard Drift", "#0F766E", "#FFFFFF", size=10.5, bold=True, align="LEFT", height=32))
    reqs.extend(_write_table_row(27, ["Date (dd/mm/yyyy)", "Track & Hash", "Rule / Milestone", "Summary of Change", "Changed Files", "Status"], "#CCFBF1", ["#134E4A"] * 6, {0, 1, 2, 3, 4, 5}, size=9, align_cols={5: "CENTER"}, height=26))

    for idx, item in enumerate(hist):
        r0 = 28 + idx
        bg = "#FFFFFF" if idx % 2 == 0 else "#F0FDFA"
        st = item.get("status", "Previous")
        st_fg = "#15803D" if st == "Active" else "#64748B"
        trk = item.get("track", "")
        trk_fg = "#3730A3" if "Doc" in trk and "Slide" not in trk else ("#6D28D9" if "Slide" in trk and "Doc" not in trk else "#0F766E")
        vals = [
            item.get("date", ""),
            f"{trk}\n{item.get('hash', '')}",
            item.get("rule", ""),
            item.get("summary", ""),
            item.get("files", ""),
            st,
        ]
        reqs.extend(_write_table_row(r0, vals, bg, ["#334155", trk_fg, "#0F172A", "#1E293B", "#475569", st_fg], {1, 2, 5}, size=8.5, align_cols={5: "CENTER"}, height=48))

    # Subtle outer borders on all three tables
    for sr, er, color in [(7, 16, "#C7D2FE"), (18, 25, "#DDD6FE"), (27, 28 + len(hist), "#99F6E4")]:
        b = {"style": "SOLID", "color": _rgb(color)}
        reqs.append({
            "updateBorders": {
                "range": {"sheetId": CHANGELOG_SHEET_ID, "startRowIndex": sr, "endRowIndex": er, "startColumnIndex": 0, "endColumnIndex": 6},
                "top": b, "bottom": b, "left": b, "right": b, "innerHorizontal": b, "innerVertical": b,
            }
        })

    RAW_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_OUT_PATH.write_text(json.dumps({"requests": reqs}, indent=2, ensure_ascii=False), encoding="utf-8")
    return RAW_OUT_PATH


def main() -> None:
    if not LEDGER_PATH.exists():
        raise SystemExit(f"Ledger not found: {LEDGER_PATH}")
    ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    out = build_changelog_payload(ledger)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
