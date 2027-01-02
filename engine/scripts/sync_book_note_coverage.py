"""Cross-check tracked PDF books against written notes in Master Sheet (_NoteSourcesDB + 1. Outline + Source Links).

Computes for every tracked book in `engine/state/pdf_library_snapshot.json`:
  - category              (from Source Links / subfolder)
  - related_written_notes (all Written notes in matching category on 1. Outline)
  - used_in_notes         (notes in _NoteSourcesDB that already cite this book)
  - missing_from_notes    (related_written_notes - used_in_notes)
  - note_sync_status      ("✓ Synced (...)" | "⚠ Missing: ..." | "— Planned Only")

Updates `engine/state/pdf_library_snapshot.json` and writes `engine/state/book_note_coverage.json`.

Usage:
    python engine/scripts/sync_book_note_coverage.py --xlsx <exported_ai_master_sheet.xlsx>
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STATE = REPO / "engine" / "state"
SNAPSHOT_PATH = STATE / "pdf_library_snapshot.json"
COVERAGE_PATH = STATE / "book_note_coverage.json"
DECK_CFG_PATH = STATE / "html_deck_sync_config.json"


def _load_html_deck_texts() -> dict[str, str]:
    """Map note code (e.g. '0.1', '0.2') -> normalized HTML text of its paired deck."""
    out: dict[str, str] = {}
    if not DECK_CFG_PATH.exists():
        return out
    try:
        cfg = json.loads(DECK_CFG_PATH.read_text(encoding="utf-8-sig"))
    except Exception:
        return out
    for pair in cfg.get("pairs", []):
        rel = pair.get("local_html", "")
        code_raw = str(pair.get("code", ""))
        m = re.search(r"([0-9]+(?:\.[0-9]+)+[a-z]?)", code_raw)
        if not m or not rel:
            continue
        p = REPO / rel
        if p.exists():
            out[m.group(1)] = _norm(p.read_text(encoding="utf-8", errors="ignore"))
    return out


def _apply_html_sync(recent: list[dict]) -> list[dict]:
    """Populate html_used_in_notes, html_missing_from_notes, and html_sync_status for every book."""
    deck_texts = _load_html_deck_texts()
    html_missing_summary: list[dict] = []
    for item in recent:
        title = str(item.get("title", ""))
        nt = _norm(title)
        used = list(item.get("used_in_notes") or [])
        note_st = str(item.get("note_sync_status") or "")
        html_used: list[str] = []
        if nt and deck_texts:
            for code, text_norm in deck_texts.items():
                if nt in text_norm:
                    html_used.append(code)
        # Check whether every note that cites this book ALSO reflects it in its HTML deck
        html_missing = [n for n in used if n in deck_texts and n not in html_used]
        if "planned" in note_st.lower() and not used:
            html_st = note_st
        elif not used:
            html_st = "— Pending Note"
        elif html_missing:
            html_st = f"⚠ Missing HTML: {', '.join(html_missing)}"
        else:
            html_st = f"✓ Synced ({', '.join(html_used or used)})"
        item["html_used_in_notes"] = html_used
        item["html_missing_from_notes"] = html_missing
        item["html_sync_status"] = html_st
        if html_missing:
            html_missing_summary.append({
                "title": title,
                "author": item.get("author", "—"),
                "category": item.get("category") or item.get("top_category") or "—",
                "html_missing_notes": html_missing,
            })
    return html_missing_summary

NS = {
    "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def _read_xlsx_sheet(z: zipfile.ZipFile, wb: ET.Element, rels: dict[str, str], sst: list[str], sheet_name: str, max_cols: int = 12) -> list[list[str]]:
    for sh in wb.findall(".//s:sheet", NS):
        if sh.attrib.get("name") != sheet_name:
            continue
        rid = sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
        root = ET.fromstring(z.read("xl/" + rels[rid].lstrip("/")))
        out_rows: list[list[str]] = []
        for r_el in root.findall(".//s:sheetData/s:row", NS):
            vals = [""] * max_cols
            for c in r_el.findall("s:c", NS):
                ref = c.attrib.get("r", "")
                m = re.match(r"^([A-Z]+)", ref)
                if not m:
                    continue
                ci = 0
                for ch in m.group(1):
                    ci = ci * 26 + (ord(ch) - ord("A") + 1)
                ci -= 1
                if ci >= max_cols:
                    continue
                t = c.attrib.get("t")
                v = c.find("s:v", NS)
                if v is None:
                    continue
                vals[ci] = sst[int(v.text)] if t == "s" else (v.text or "")
            out_rows.append(vals)
        return out_rows
    return []


def _extract_note_code(title: str) -> str:
    m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)+[a-z]?)\b", str(title or ""))
    return m.group(1) if m else str(title or "")[:24].strip()


def _top_category(cat: str, folder: str = "") -> str:
    c = (cat or "").strip()
    if not c:
        f = (folder or "").lower()
        if "generative" in f or "llm" in f or "build a" in f:
            return "Generative AI"
        return "Agentic AI"
    low = c.lower()
    if "agentic" in low or "claude" in low or "mcp" in low:
        return "Agentic AI"
    if "generative" in low or "llm" in low or "slm" in low or "reasoning" in low:
        return "Generative AI"
    if "ai engineering" in low:
        return "AI Engineering"
    if "mlops" in low or "deployment" in low:
        return "MLOps"
    return c.split("/")[0].strip()


def run_coverage(xlsx_path: str) -> dict:
    p = Path(xlsx_path)
    if not p.exists():
        raise FileNotFoundError(f"XLSX not found: {xlsx_path}")

    with zipfile.ZipFile(p) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.attrib["Id"]: r.attrib["Target"] for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        sst = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", NS):
                sst.append("".join(t.text or "" for t in si.findall(".//s:t", NS)))

        outline_rows = _read_xlsx_sheet(z, wb, rels, sst, "1. Outline", max_cols=10)
        db_rows = _read_xlsx_sheet(z, wb, rels, sst, "_NoteSourcesDB", max_cols=12)
        src_rows = _read_xlsx_sheet(z, wb, rels, sst, "Source Links", max_cols=8)

    # 1. Written notes grouped by top-level section banner on 1. Outline
    written_by_cat: dict[str, list[str]] = {}
    cur_section = ""
    for vals in outline_rows[1:]:
        col_a = vals[0].strip()
        col_b = vals[1].strip()
        if col_a.startswith("▸"):
            sec_raw = col_a.lstrip("▸").split("·")[0].strip()
            cur_section = _top_category(sec_raw)
            continue
        # Artificial Intelligence Index 2027 columns after removing AI Pillar: A=Sub-Topic, B=Note Title, C=Slides, D=Note Type, E=Status
        status = (vals[4].strip() or vals[5].strip()).lower()
        if status.startswith("written") or status in ("done", "published", "complete", "completed"):
            code = _extract_note_code(col_b)
            if code and cur_section:
                written_by_cat.setdefault(cur_section, [])
                if code not in written_by_cat[cur_section]:
                    written_by_cat[cur_section].append(code)

    # 2. Books already cited per written note in _NoteSourcesDB
    # Columns: A=LookupKey, B=Tab, C=Note Title, D=Ref #, E=Source Name, F=Source Type, G=URL Label, H=Raw URL
    cited_notes_by_book: dict[str, list[str]] = {}
    for vals in db_rows[1:]:
        note_title = vals[2].strip()
        src_name = vals[4].strip()
        if not note_title or not src_name:
            continue
        code = _extract_note_code(note_title)
        key = _norm(src_name)
        cited_notes_by_book.setdefault(key, [])
        if code not in cited_notes_by_book[key]:
            cited_notes_by_book[key].append(code)

    # 3. Category map from Source Links (Col A=Category, Col B=Source Name)
    cat_by_title: dict[str, str] = {}
    for vals in src_rows[1:]:
        cat = vals[0].strip()
        title = vals[1].strip()
        if title:
            cat_by_title[_norm(title)] = cat

    # 4. Cross-check pdf_library_snapshot.json
    snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8-sig")) if SNAPSHOT_PATH.exists() else {"books": {}, "recent_added_books": []}
    recent = snap.get("recent_added_books", [])

    def match_used(title: str) -> list[str]:
        nt = _norm(title)
        if nt in cited_notes_by_book:
            return list(cited_notes_by_book[nt])
        for k, codes in cited_notes_by_book.items():
            if nt and k and (nt in k or k in nt):
                return list(codes)
        return []

    books_by_id = snap.get("books") or {}
    missing_summary: list[dict] = []
    specialized_keywords = ("skills", "claude code", "voice", "browser automation", "rag & retrieval", "domain-driven", "graphrag")
    for item in recent:
        title = item.get("title", "")
        folder = item.get("folder", "")
        bmeta = books_by_id.get(str(item.get("id") or ""), {}) if isinstance(books_by_id, dict) else {}
        subj = str(item.get("subject") or bmeta.get("subject") or "").strip()
        subsec = str(item.get("subsection") or bmeta.get("subsection") or "").strip()
        root_lbl = str(bmeta.get("root_label") or "").strip()
        if not subj:
            if root_lbl in ("SEO AEO", "2.FRAMEWORKS & LIBRARY") or any(k in f"{folder} {title}".lower() for k in ("seo", "django", "laravel", "flask", "spring", "react", "fluent web")):
                subj = "Development"
            else:
                subj = "Artificial Intelligence"
        if not subsec and subj == "Development":
            subsec = "SEO & AEO" if ("seo" in f"{root_lbl} {title}".lower() or "answer engine" in title.lower()) else "Application Frameworks"
        item["subject"] = subj
        if subsec:
            item["subsection"] = subsec

        # Non-AI subjects (Development / Coding) must NEVER be checked against AI Notes 0.1/0.2!
        if subj != "Artificial Intelligence":
            item["category"] = subsec or root_lbl or subj
            item["top_category"] = subj
            item["related_written_notes"] = []
            item["used_in_notes"] = []
            item["missing_from_notes"] = []
            item["note_sync_status"] = f"— Tracked ({subsec or subj})"
            continue

        raw_cat = cat_by_title.get(_norm(title), "")
        top_cat = _top_category(raw_cat, folder)
        related = list(written_by_cat.get(top_cat, []))
        used = match_used(title)
        cat_low = (raw_cat or "").lower()
        is_specialized = any(k in cat_low for k in specialized_keywords) and not used
        if is_specialized:
            missing = []
            sync_st = "— Planned (Sub-topic)"
        else:
            missing = [n for n in related if n not in used]
            if not related:
                sync_st = "— Planned Only"
            elif not missing:
                sync_st = f"✓ Synced ({', '.join(used)})"
            else:
                sync_st = f"⚠ Missing: {', '.join(missing)}"
        item["category"] = raw_cat or top_cat
        item["top_category"] = top_cat
        item["related_written_notes"] = related
        item["used_in_notes"] = used
        item["missing_from_notes"] = missing
        item["note_sync_status"] = sync_st
        if missing:
            missing_summary.append({
                "title": title,
                "author": item.get("author", "—"),
                "category": raw_cat or top_cat,
                "missing_notes": missing,
            })

    html_missing_summary = _apply_html_sync(recent)

    stamp = datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
    snap["recent_added_books"] = recent
    snap["coverage_updated_at"] = stamp
    snap["written_notes_by_category"] = written_by_cat
    SNAPSHOT_PATH.write_text(json.dumps(snap, indent=2, ensure_ascii=False), encoding="utf-8")

    cov = {
        "updated_at": stamp,
        "written_notes_by_category": written_by_cat,
        "recent_checked": len(recent),
        "missing_count": len(missing_summary),
        "html_missing_count": len(html_missing_summary),
        "missing_books": missing_summary,
        "html_missing_books": html_missing_summary,
    }
    COVERAGE_PATH.write_text(json.dumps(cov, indent=2, ensure_ascii=False), encoding="utf-8")
    return cov


def run_html_only() -> dict:
    snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8-sig")) if SNAPSHOT_PATH.exists() else {"books": {}, "recent_added_books": []}
    recent = snap.get("recent_added_books", [])
    html_missing_summary = _apply_html_sync(recent)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
    snap["recent_added_books"] = recent
    snap["html_coverage_updated_at"] = stamp
    SNAPSHOT_PATH.write_text(json.dumps(snap, indent=2, ensure_ascii=False), encoding="utf-8")

    cov = json.loads(COVERAGE_PATH.read_text(encoding="utf-8-sig")) if COVERAGE_PATH.exists() else {}
    cov["updated_at"] = stamp
    cov["html_missing_count"] = len(html_missing_summary)
    cov["html_missing_books"] = html_missing_summary
    cov["recent_checked"] = len(recent)
    COVERAGE_PATH.write_text(json.dumps(cov, indent=2, ensure_ascii=False), encoding="utf-8")
    return cov


def main() -> None:
    ap = argparse.ArgumentParser(description="Cross-check tracked PDF books against written notes & HTML decks.")
    ap.add_argument("--xlsx", help="Path to Drive-exported Artificial Intelligence Index 2027 .xlsx")
    ap.add_argument("--html-only", action="store_true", help="Refresh only HTML Sync status from local presentations/*/index.html.")
    args = ap.parse_args()
    if args.html_only or not args.xlsx:
        cov = run_html_only()
        print(f"BOOK_HTML_COVERAGE: checked={cov['recent_checked']} | html_missing={cov['html_missing_count']}")
        for b in cov.get("html_missing_books", []):
            print(f"  ⚠ {b['title']} -> missing in HTML deck(s): {b['html_missing_notes']}")
        return
    cov = run_coverage(args.xlsx)
    print(f"BOOK_NOTE_COVERAGE: checked={cov['recent_checked']} | written_cats={cov['written_notes_by_category']} | missing_note={cov['missing_count']} | missing_html={cov['html_missing_count']}")
    for b in cov["missing_books"]:
        print(f"  ⚠ [NOTE] {b['title']} ({b['category']}) -> missing from notes {b['missing_notes']}")
    for b in cov["html_missing_books"]:
        print(f"  ⚠ [HTML] {b['title']} ({b['category']}) -> missing from HTML decks {b['html_missing_notes']}")


if __name__ == "__main__":
    main()
