"""Permanent read-only health auditor for the System Design Master Outline Google Sheet.

Exports the Sheet once via Drive API (.xlsx) to avoid Sheets API read-quota limits,
then checks formula errors, missing/stray dropdowns, retired 'Overview' options,
non-/present Slides links, Dashboard reconciliation, and _SearchIndex freshness.

Usage:
    python engine/scripts/audit_master_sheet.py
    python engine/scripts/audit_master_sheet.py --xlsx path/to/cached.xlsx
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

SHEET_ID = "1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0"
NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
ERRS = ("#REF!", "#ERROR!", "#VALUE!", "#NAME?", "#N/A", "#DIV/0!", "#NUM!")
OUTLINE_TABS = ("1. Fundamentals", "2. HLD", "4. Projects")
DROPDOWN_COLS = ("G", "H", "J", "K")
NO_DROPDOWN_COLS = ("B", "D", "E", "F", "L", "M", "N")


def col_to_idx(col_str: str) -> int:
    n = 0
    for ch in col_str:
        n = n * 26 + (ord(ch) - 64)
    return n


def parse_ref(ref: str):
    m = re.match(r"([A-Z]+)(\d+)", ref)
    return (int(m.group(2)), col_to_idx(m.group(1))) if m else (0, 0)


def expand_sqref_rows(sqref: str, col: str) -> set:
    rows = set()
    for part in sqref.split():
        if ":" in part:
            a, b = part.split(":", 1)
            ra, ca = parse_ref(a)
            rb, cb = parse_ref(b)
            ci = col_to_idx(col)
            if ca <= ci <= cb:
                rows.update(range(ra, rb + 1))
        else:
            r, c = parse_ref(part)
            if c == col_to_idx(col):
                rows.add(r)
    return rows


def export_xlsx(dest: pathlib.Path) -> None:
    if not shutil.which("gdrive"):
        raise RuntimeError("gdrive CLI not found on PATH (run from Antigravity shell).")
    res = subprocess.run(
        ["gdrive", "readonly", "export", SHEET_ID, str(dest), "--format", "xlsx"],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or res.stdout.strip())


def audit(xlsx_path: pathlib.Path) -> list:
    issues = []
    with zipfile.ZipFile(xlsx_path) as z:
        sst = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", NS):
                sst.append("".join(t.text or "" for t in si.findall(".//m:t", NS)))

        wb_root = ET.fromstring(z.read("xl/workbook.xml"))
        rels_root = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rid_map = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels_root}
        sheets = []
        for sh in wb_root.findall(".//m:sheet", NS):
            rid = sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            sheets.append((sh.attrib["name"], "xl/" + rid_map[rid].lstrip("/")))

        data = {}
        for name, target in sheets:
            root = ET.fromstring(z.read(target))
            vals, fmls, dvs = {}, {}, []
            for c in root.findall(".//m:sheetData/m:row/m:c", NS):
                ref = c.attrib["r"]
                t = c.attrib.get("t", "")
                f_el = c.find("m:f", NS)
                v_el = c.find("m:v", NS)
                is_el = c.find("m:is", NS)
                v = None
                if t == "s" and v_el is not None:
                    v = sst[int(v_el.text)]
                elif t == "inlineStr" and is_el is not None:
                    v = "".join(x.text or "" for x in is_el.findall(".//m:t", NS))
                elif v_el is not None:
                    v = v_el.text
                if v is not None:
                    vals[ref] = v
                if f_el is not None and f_el.text:
                    fmls[ref] = f_el.text
            for dv in root.findall(".//m:dataValidation", NS):
                f1 = dv.find("m:formula1", NS)
                dvs.append((dv.attrib.get("sqref", ""), dv.attrib.get("type", ""), f1.text if f1 is not None else ""))
            data[name] = (vals, fmls, dvs)

    # 1. Formula errors across all tabs
    for name, (vals, _, _) in data.items():
        for ref, v in vals.items():
            if isinstance(v, str) and any(e in v for e in ERRS):
                issues.append(f"[{name}!{ref}] Formula error: {v}")

    # 2. Outline tabs: dropdowns, /present links, Overview option, live topic count
    live_topics = 0
    live_sync_by_key = {}
    for name in OUTLINE_TABS:
        if name not in data:
            continue
        vals, fmls, dvs = data[name]
        data_rows = []
        for r in sorted({parse_ref(ref)[0] for ref in vals if parse_ref(ref)[0] >= 2}):
            a = str(vals.get(f"A{r}", "")).strip()
            b = str(vals.get(f"B{r}", "")).strip()
            if a.startswith("▸") or (not a and not b):
                continue
            data_rows.append(r)
            live_topics += 1
            live_sync_by_key[f"{name}|{a}|{b}"] = vals.get(f"K{r}", "")
            d_f = fmls.get(f"D{r}", "")
            if "/presentation/d/" in d_f and "/present" not in d_f:
                issues.append(f"[{name}!D{r}] Slides link uses non-/present URL: {d_f[:75]}")
            if vals.get(f"K{r}") == "Synced" and "/presentation/d/" not in d_f:
                issues.append(f"[{name}!D{r}] Marked Synced but missing Slides link")

        covered = {c: set() for c in DROPDOWN_COLS}
        stray = {c: set() for c in NO_DROPDOWN_COLS}
        for sqref, dv_type, f1 in dvs:
            if "Overview" in (f1 or ""):
                issues.append(f"[{name}] Note Type dropdown still contains retired 'Overview' option")
            for c in DROPDOWN_COLS:
                covered[c].update(expand_sqref_rows(sqref, c))
            for c in NO_DROPDOWN_COLS:
                stray[c].update(expand_sqref_rows(sqref, c))

        for c in DROPDOWN_COLS:
            missing = [r for r in data_rows if r not in covered[c]]
            if missing:
                issues.append(f"[{name}!{c}] Missing dropdown validation on {len(missing)} row(s): {missing[:15]}")
        for c in NO_DROPDOWN_COLS:
            hits = [r for r in data_rows if r in stray[c]]
            if hits:
                issues.append(f"[{name}!{c}] Unexpected stray dropdown validation on {len(hits)} row(s): {hits[:15]}")

    # 3. Dashboard reconciliation
    dv, df, _ = data.get("Dashboard", ({}, {}, []))
    if dv.get("H12") != "✓ Reconciled":
        issues.append(f"[Dashboard!H12] Expected '✓ Reconciled', got {dv.get('H12')!r}")
    r23_f = str(df.get("A23", ""))
    if "314" in r23_f and live_topics > 314:
        issues.append(f"[Dashboard!A23] Quick Search hardcoded to row 314 while live total is {live_topics}")

    # 4. _SearchIndex freshness
    sv, _, _ = data.get("_SearchIndex", ({}, {}, []))
    si_rows = sorted({parse_ref(ref)[0] for ref in sv if parse_ref(ref)[0] >= 2 and sv.get(f"C{parse_ref(ref)[0]}")})
    if len(si_rows) < live_topics:
        issues.append(f"[_SearchIndex] Outdated row count: {len(si_rows)} indexed vs {live_topics} live topics")
    stale_sync = 0
    for r in si_rows:
        key = f"{sv.get(f'A{r}', '')}|{sv.get(f'B{r}', '')}|{sv.get(f'C{r}', '')}"
        if key in live_sync_by_key and sv.get(f"G{r}", "") != live_sync_by_key[key]:
            stale_sync += 1
    if stale_sync:
        issues.append(f"[_SearchIndex] {stale_sync} row(s) have stale Standards Sync status vs live outline tabs")

    return issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", help="Audit an already-exported local .xlsx instead of calling gdrive")
    args = ap.parse_args()
    if args.xlsx:
        xlsx = pathlib.Path(args.xlsx)
        cleanup = False
    else:
        tmp = tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False)
        tmp.close()
        xlsx = pathlib.Path(tmp.name)
        export_xlsx(xlsx)
        cleanup = True
    try:
        issues = audit(xlsx)
    finally:
        if cleanup and xlsx.exists():
            xlsx.unlink()

    if not issues:
        print("SHEET AUDIT PASS: 0 issues found across all checks.")
        return 0
    print(f"SHEET AUDIT FAIL: {len(issues)} issue(s) found:")
    for item in issues:
        print(f"  - {item}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
