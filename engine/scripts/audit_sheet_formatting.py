"""Audit (and optionally auto-heal) visual formatting consistency on Master Google Sheets.

Checks both `Development Index` (1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0) and
`Artificial Intelligence — Master Outline & Document Directory`
(1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM) for:
  1. Banner-color bleed onto normal topic rows (e.g., dark-navy #0E1729 on non-banner rows).
  2. Unformatted appended rows (missing wrapText=1 or missing vertical=top alignment).
  3. Formula errors (#REF!, #NAME?, #VALUE!, #N/A, #DIV/0!, #ERROR!).

Usage:
    python engine/scripts/audit_sheet_formatting.py --xlsx <exported.xlsx> --sheet ai|dev
    python engine/scripts/audit_sheet_formatting.py --xlsx <exported.xlsx> --sheet ai --fix
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {
    "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

SHEET_REGISTRY = {
    "ai": {
        "spreadsheet_id": "1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM",
        "account": "kawserreading@gmail.com",
        "tabs": {
            "1. Outline": {"sheet_id": 1001, "cols": 22, "template_row": 3, "banner_prefix": "▸", "banner_bg": "FF0E1729", "check_dv": True},
            "Source Links": {"sheet_id": 1005, "cols": 10, "template_row": 96, "banner_prefix": None, "banner_bg": None, "check_dv": False},
            "_NoteSourcesDB": {"sheet_id": 1003, "cols": 10, "template_row": 57, "banner_prefix": None, "banner_bg": None, "check_dv": False},
        },
    },
    "dev": {
        "spreadsheet_id": "1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0",
        "account": "kawserreading@gmail.com",
        "tabs": {
            "Source Links": {"sheet_id": 1928047327, "cols": 10, "template_row": 2, "banner_prefix": None, "banner_bg": None, "check_dv": False},
        },
    },
}

FORMULA_ERRORS = ("#REF!", "#NAME?", "#VALUE!", "#N/A", "#DIV/0!", "#ERROR!")


def _parse_styles(st: ET.Element):
    fills = st.findall(".//s:fills/s:fill", NS)
    xfs = st.findall(".//s:cellXfs/s:xf", NS)

    def info(idx: str | None) -> dict:
        if idx is None or int(idx) >= len(xfs):
            return {"bg": "none", "wrap": False, "v": None}
        xf = xfs[int(idx)]
        fli = int(xf.attrib.get("fillId", 0))
        fl = fills[fli].find("s:patternFill", NS)
        bg = "none"
        if fl is not None:
            fg = fl.find("s:fgColor", NS)
            if fg is not None:
                bg = fg.attrib.get("rgb", fg.attrib.get("theme", "none"))
        al = xf.find("s:alignment", NS)
        wrap = (al.attrib.get("wrapText") == "1") if al is not None else False
        v = al.attrib.get("vertical") if al is not None else None
        return {"bg": bg, "wrap": wrap, "v": v}

    return info


def audit_xlsx(xlsx_path: str, sheet_key: str) -> dict:
    cfg = SHEET_REGISTRY[sheet_key]
    issues: list[dict] = []
    fix_requests: list[dict] = []

    with zipfile.ZipFile(xlsx_path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.attrib["Id"]: r.attrib["Target"] for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        sst = []
        if "xl/sharedStrings.xml" in z.namelist():
            sst = [
                "".join(t.text or "" for t in si.findall(".//s:t", NS))
                for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", NS)
            ]
        style_info = _parse_styles(ET.fromstring(z.read("xl/styles.xml")))

        for sh in wb.findall(".//s:sheet", NS):
            tab_name = sh.attrib.get("name", "")
            rid = sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            root = ET.fromstring(z.read("xl/" + rels[rid].lstrip("/")))

            # Always scan every tab for formula errors
            for r_el in root.findall(".//s:sheetData/s:row", NS):
                rno = int(r_el.attrib["r"])
                for c in r_el.findall("s:c", NS):
                    v = c.find("s:v", NS)
                    if v is None:
                        continue
                    val = sst[int(v.text)] if c.attrib.get("t") == "s" else (v.text or "")
                    if any(err in str(val) for err in FORMULA_ERRORS):
                        issues.append({"tab": tab_name, "row": rno, "kind": "formula_error", "detail": f"{c.attrib.get('r')}={val}"})

            if tab_name not in cfg["tabs"]:
                continue
            tcfg = cfg["tabs"][tab_name]
            bad_rows: list[int] = []

            for r_el in root.findall(".//s:sheetData/s:row", NS):
                rno = int(r_el.attrib["r"])
                if rno <= 1:
                    continue
                cells = {}
                for c in r_el.findall("s:c", NS):
                    col = re.match(r"^([A-Z]+)", c.attrib["r"]).group(1)
                    v = c.find("s:v", NS)
                    val = (sst[int(v.text)] if c.attrib.get("t") == "s" else (v.text or "")) if v is not None else ""
                    cells[col] = (c.attrib.get("s"), val)
                if not any(v.strip() for _, v in cells.values()):
                    continue

                sA, vA = cells.get("A", (None, ""))
                stA = style_info(sA)
                is_banner = bool(tcfg["banner_prefix"] and vA.strip().startswith(tcfg["banner_prefix"]))
                if is_banner:
                    continue

                row_issues = []
                if tcfg["banner_bg"] and stA["bg"] == tcfg["banner_bg"]:
                    row_issues.append(f"banner_bg_bleed({stA['bg']})")
                if not stA["wrap"]:
                    row_issues.append("wrap_off")
                if stA["v"] != "top":
                    row_issues.append(f"valign={stA['v']}")
                if row_issues:
                    bad_rows.append(rno)
                    issues.append({"tab": tab_name, "row": rno, "kind": "format_drift", "detail": ", ".join(row_issues)})

            if bad_rows:
                # Group contiguous bad rows into compact copyPaste ranges
                runs: list[tuple[int, int]] = []
                start = prev = bad_rows[0]
                for rno in bad_rows[1:]:
                    if rno == prev + 1:
                        prev = rno
                    else:
                        runs.append((start, prev))
                        start = prev = rno
                runs.append((start, prev))
                trow = tcfg["template_row"] - 1  # 0-based
                for s_r, e_r in runs:
                    fix_requests.append({
                        "copyPaste": {
                            "source": {"sheetId": tcfg["sheet_id"], "startRowIndex": trow, "endRowIndex": trow + 1, "startColumnIndex": 0, "endColumnIndex": tcfg["cols"]},
                            "destination": {"sheetId": tcfg["sheet_id"], "startRowIndex": s_r - 1, "endRowIndex": e_r, "startColumnIndex": 0, "endColumnIndex": tcfg["cols"]},
                            "pasteType": "PASTE_FORMAT",
                        }
                    })
                    if tcfg["check_dv"]:
                        fix_requests.append({
                            "copyPaste": {
                                "source": {"sheetId": tcfg["sheet_id"], "startRowIndex": trow, "endRowIndex": trow + 1, "startColumnIndex": 0, "endColumnIndex": tcfg["cols"]},
                                "destination": {"sheetId": tcfg["sheet_id"], "startRowIndex": s_r - 1, "endRowIndex": e_r, "startColumnIndex": 0, "endColumnIndex": tcfg["cols"]},
                                "pasteType": "PASTE_DATA_VALIDATION",
                            }
                        })
                    fix_requests.append({
                        "autoResizeDimensions": {
                            "dimensions": {"sheetId": tcfg["sheet_id"], "dimension": "ROWS", "startIndex": s_r - 1, "endIndex": e_r}
                        }
                    })

    return {"sheet": sheet_key, "spreadsheet_id": cfg["spreadsheet_id"], "issues": issues, "fix_requests": fix_requests}


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit and optionally auto-heal Master Google Sheet formatting.")
    ap.add_argument("--xlsx", required=True, help="Path to exported .xlsx workbook")
    ap.add_argument("--sheet", choices=["ai", "dev"], required=True, help="Which Master Sheet to audit")
    ap.add_argument("--fix", action="store_true", help="Auto-heal detected format drift via gsheets mutate raw-batch")
    ap.add_argument("--emit-fix", help="Write raw-batch JSON fix payload to this file path (for bare gsheets CLI)")
    args = ap.parse_args()

    res = audit_xlsx(args.xlsx, args.sheet)
    issues = res["issues"]
    print(f"SHEET_FORMAT_AUDIT ({args.sheet}): {len(issues)} issue(s) found.")
    for item in issues[:30]:
        print(f"  [{item['tab']} R{item['row']}] {item['kind']}: {item['detail']}")

    if args.emit_fix and res["fix_requests"]:
        Path(args.emit_fix).write_text(json.dumps({"requests": res["fix_requests"]}), encoding="utf-8")
        print(f"EMITTED_FIX_JSON: {args.emit_fix} ({len(res['fix_requests'])} request(s))")
        return 0

    if args.fix and res["fix_requests"]:
        cfg = SHEET_REGISTRY[args.sheet]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
            json.dump({"requests": res["fix_requests"]}, tf)
            req_path = tf.name
        env = os.environ.copy()
        env["AGY_ACCOUNT"] = cfg["account"]
        proc = subprocess.run(
            ["gsheets", "mutate", "raw-batch", cfg["spreadsheet_id"], "-f", req_path],
            env=env,
            capture_output=True,
            text=True,
        )
        Path(req_path).unlink(missing_ok=True)
        print("AUTO_FIX:", proc.stdout.strip() or proc.stderr.strip())
        return proc.returncode

    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main())
