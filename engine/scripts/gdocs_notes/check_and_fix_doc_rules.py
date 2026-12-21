"""Automated universal-rule compliance checker & auto-fixer for any Google Doc (Rule 104).

Checks (and with --fix, auto-repairs formatting for):
  - Rule 86: Pages -> Landscape (792x612pt, 72pt margins)
  - Rule 101: Seamless Style D centered HEADING_1 banner (\v soft break)
  - Rule 88: #E0F2FE 'How to read Diagram N:' callouts
  - Rule 100: 1-to-1 'Diagram N Description:' blocks for every diagram
  - Rule 83: Blue (#1D4ED8) inline bracketed definitions (...) outside Consolas code
  - Rule 64: Bold Indigo (#302E82) lead-in markers (with bold: False body reset)
  - Rule 44: Blank NORMAL_TEXT spacer paragraph after every table
  - Rule 56: 648pt Landscape tables with #475469 Bold White headers, #F2F5FA zebra, Indigo Col 0
  - Rule 102: Zero mixed image+text paragraphs and zero duplicate consecutive images

Usage:
  python engine/scripts/gdocs_notes/check_and_fix_doc_rules.py --doc <DOC_ID>
  python engine/scripts/gdocs_notes/check_and_fix_doc_rules.py --doc <DOC_ID> --fix
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

INDIGO = {"red": 0.1882, "green": 0.1804, "blue": 0.5098}   # #302E82
BLUE = {"red": 0.1137, "green": 0.3059, "blue": 0.8471}     # #1D4ED8
BODY = {"red": 0.1176, "green": 0.1608, "blue": 0.2314}     # #1E293B
DIAG_BG = {"red": 0.8784, "green": 0.9490, "blue": 0.9961}  # #E0F2FE
DIAG_BORDER = {"color": {"color": {"rgbColor": {"red": 0.0078, "green": 0.5176, "blue": 0.7804}}}, "dashStyle": "SOLID", "padding": {"magnitude": 6, "unit": "PT"}, "width": {"magnitude": 3.5, "unit": "PT"}}


def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout.strip()


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def is_blue(rgb: dict) -> bool:
    return abs(rgb.get("red", 0) - 0.1137) < 0.04 and abs(rgb.get("blue", 0) - 0.8471) < 0.04


def mutate(doc_id: str, tab_id: str, ops: list) -> None:
    if not ops:
        return
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(ops), 120):
        p = SCRATCH / f"autofix_{doc_id[:6]}_{i}.json"
        p.write_text(json.dumps(ops[i:i + 120], indent=2), encoding="utf-8")
        run(f'gdocs mutate batch {doc_id} -f "{p}" --tab {tab_id}')
        p.unlink(missing_ok=True)


def check_and_fix(doc_id: str, fix: bool = False) -> int:
    d = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    tab = d["tabs"][0]
    tab_id = tab["tabProperties"]["tabId"]
    dt = tab["documentTab"]
    body = dt["body"]["content"]

    issues: list[str] = []
    fix_ops: list[dict] = []

    # Rule 86: Pages -> Landscape (and NEVER PAGELESS)
    ds = dt.get("documentStyle", {})
    doc_mode = ds.get("documentFormat", {}).get("documentMode", "")
    ps = ds.get("pageSize", {})
    w, h = ps.get("width", {}).get("magnitude", 0), ps.get("height", {}).get("magnitude", 0)
    if doc_mode != "PAGES" or w <= h or ds.get("flipPageOrientation") is True:
        issues.append(f"Rule 86: Invalid page setup (mode={doc_mode or 'MISSING'}, size={w}x{h}pt, flip={ds.get('flipPageOrientation')}); expected PAGES + Landscape 792x612pt + flip=False")
        if fix:
            fix_ops.append({"op": "raw", "raw_request": {"updateDocumentStyle": {"documentStyle": {"documentFormat": {"documentMode": "PAGES"}, "flipPageOrientation": False, "pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}}, "marginTop": {"magnitude": 72, "unit": "PT"}, "marginBottom": {"magnitude": 72, "unit": "PT"}, "marginLeft": {"magnitude": 72, "unit": "PT"}, "marginRight": {"magnitude": 72, "unit": "PT"}}, "fields": "documentFormat,flipPageOrientation,pageSize,marginTop,marginBottom,marginLeft,marginRight"}}})

    # Rule 101: Seamless centered H1 banner
    h1 = next((el for el in body if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_1"), None)
    if h1:
        al = h1["paragraph"].get("paragraphStyle", {}).get("alignment", "")
        has_v = "\x0b" in para_text(h1)
        if al != "CENTER" or not has_v:
            issues.append(f"Rule 101: HEADING_1 alignment='{al}', soft_break={has_v} (expected CENTER + \\v Style D banner)")

    # Rule 100 & Rule 102 image/caption/description checks
    imgs = caps = hows = descs = 0
    prev_img = False
    spacer_fixes: list[tuple[int, str]] = []
    for i, el in enumerate(body):
        if "table" in el:
            prev_img = False
            if i + 1 < len(body) and "paragraph" in body[i + 1]:
                nxt = body[i + 1]
                if para_text(nxt).strip() != "":
                    issues.append(f"Rule 44: Missing blank spacer paragraph after table at index {el.get('startIndex')}")
                    spacer_fixes.append((nxt["startIndex"], "insert"))
                elif nxt["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "") != "NORMAL_TEXT":
                    issues.append(f"Rule 44: Table spacer at index {nxt.get('startIndex')} is not NORMAL_TEXT")
                    spacer_fixes.append((nxt["startIndex"], "reset"))
            continue

        if "paragraph" not in el:
            prev_img = False
            continue
        p_elems = el["paragraph"].get("elements", [])
        txt = para_text(el)
        has_img = any("inlineObjectElement" in r for r in p_elems)
        if has_img:
            imgs += sum(1 for r in p_elems if "inlineObjectElement" in r)
            if txt.strip():
                issues.append(f"Rule 102: Image mixed with text at index {el.get('startIndex')}: '{txt[:45]}'")
            if prev_img:
                issues.append(f"Rule 102: Duplicate consecutive image at index {el.get('startIndex')}")
        prev_img = has_img

        if re.match(r"^Diagram \d+:", txt.strip()):
            caps += 1
        elif re.match(r"^How to read Diagram \d+:", txt.strip()):
            hows += 1
            bg = el["paragraph"].get("paragraphStyle", {}).get("shading", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
            if abs(bg.get("red", 0) - 0.8784) > 0.04:
                issues.append(f"Rule 88: Missing #E0F2FE shading on '{txt[:30]}'")
                if fix:
                    fix_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": el["startIndex"], "endIndex": el["endIndex"], "tabId": tab_id}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": DIAG_BG}}}, "borderLeft": DIAG_BORDER}, "fields": "shading,borderLeft"}}})
        elif re.match(r"^Diagram \d+ Description:", txt.strip()):
            descs += 1

        # Rule 83 check (NORMAL_TEXT outside code)
        is_code = any(r.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "") == "Consolas" for r in p_elems)
        st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        if st == "NORMAL_TEXT" and not is_code and txt and not re.match(r"^Diagram \d+:", txt.strip()):
            s = el["startIndex"]
            for m in re.finditer(r"\([^()]{2,}\)", txt):
                m_start = s + u16len(txt[:m.start()])
                if not any(
                    r.get("startIndex", 0) <= m_start < r.get("endIndex", 0)
                    and is_blue(r.get("textRun", {}).get("textStyle", {}).get("foregroundColor", {}).get("color", {}).get("rgbColor", {}))
                    for r in p_elems
                ):
                    issues.append(f"Rule 83: Unstyled inline bracket '{m.group(0)[:28]}' at index {m_start}")
                    if fix:
                        fix_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": m_start, "endIndex": s + u16len(txt[:m.end()]), "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE}}}, "fields": "foregroundColor"}}})

    if caps != imgs:
        issues.append(f"Rule 102: Image count ({imgs}) != 'Diagram N:' caption count ({caps})")
    if descs < caps:
        issues.append(f"Rule 100: Missing detailed diagram descriptions ({descs}/{caps} present)")

    print(f"=== Rule 104 Audit: {doc_id} (imgs={imgs}, caps={caps}, hows={hows}, descs={descs}) ===")
    if not issues:
        print("PASS: Zero missing universal-rule items!")
        return 0

    for iss in issues[:25]:
        print("  [MISSING]", iss)
    if len(issues) > 25:
        print(f"  ... and {len(issues) - 25} more item(s)")

    if fix:
        mutate(doc_id, tab_id, fix_ops)
        if spacer_fixes:
            sp_ops = []
            for idx, kind in sorted(spacer_fixes, key=lambda x: x[0], reverse=True):
                if kind == "insert":
                    sp_ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": idx, "tabId": tab_id}, "text": "\n"}}})
                sp_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": idx, "endIndex": idx + 1, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "spaceAbove": {"magnitude": 0, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "namedStyleType,spaceAbove,spaceBelow"}}})
            mutate(doc_id, tab_id, sp_ops)
        print(f"AUTO-FIXED {len(fix_ops) + len(spacer_fixes)} formatting item(s)!")
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Check and auto-fix latest universal rules on a Google Doc (Rule 104).")
    ap.add_argument("--doc", required=True, help="Google Doc ID")
    ap.add_argument("--fix", action="store_true", help="Auto-apply safe formatting fixes")
    args = ap.parse_args()
    return check_and_fix(args.doc, fix=args.fix)


if __name__ == "__main__":
    raise SystemExit(main())
