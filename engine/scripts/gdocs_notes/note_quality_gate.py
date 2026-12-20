"""Automated Pre-Flight & Post-Publish Quality Gate for Google Docs Study Notes (Rule 94).

Prevents skipped 22-step structure (Rule 93), missing upfront physical reality (Rule 92),
Portrait page orientation drift (Rule 86), oversized images (Rule 49), and narrow tables.

Usage:
    python engine/scripts/gdocs_notes/note_quality_gate.py --doc DOC_ID --tab TAB_ID
    python engine/scripts/gdocs_notes/note_quality_gate.py --doc DOC_ID --all-tabs
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import time

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")


def _run_gdocs(args_str: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(f"gdocs {args_str}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("429" in err or "rateLimitExceeded" in err or "Quota exceeded" in err) and attempt < retries - 1:
            wait_s = 20 * (attempt + 1)
            print(f"[rate-limit] Waiting {wait_s}s...", flush=True)
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"gdocs failed: {err}")
    raise RuntimeError("gdocs failed after retries")


def _para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def preflight_check(ops_spec: list[dict], allow_non_22_exception: bool = False) -> None:
    """Block publishing before touching Google Docs if Rule 48, 88, 92, or 93 is violated."""
    errors: list[str] = []

    h2_nums: list[int] = []
    texts: list[str] = []
    has_in_real_life = False
    img_count = 0
    tbl_count = 0
    diag_read_count = 0

    for item in ops_spec:
        k = item.get("kind", "")
        txt = item.get("text", "")
        if k == "h2":
            m = re.match(r"^(\d+)\.\s+", txt.strip())
            if m:
                h2_nums.append(int(m.group(1)))
        if k in ("p", "key_idea", "words", "diag_read") and txt:
            texts.append(txt)
            if txt.startswith("In real life:"):
                has_in_real_life = True
            if txt.startswith("How to read Diagram"):
                diag_read_count += 1
        if k == "img":
            img_count += 1
        if k == "tbl":
            tbl_count += 1

    if not allow_non_22_exception:
        if h2_nums != list(range(1, 23)):
            errors.append(f"Rule 93 violation: expected H2 steps 1..22 in order, got {h2_nums}")
        if img_count < 10:
            errors.append(f"Rule 93 violation: 22-step note has only {img_count} diagrams (expected >= 10, never 1 diagram per tab)")
        if tbl_count < 5:
            errors.append(f"Rule 93 violation: 22-step note has only {tbl_count} tables (expected >= 5 across table steps)")

    if not has_in_real_life:
        errors.append("Rule 92 violation: missing upfront 'In real life:' physical/software-vs-hardware explanation")

    if img_count > 0 and diag_read_count < img_count:
        errors.append(f"Rule 88 violation: {img_count} diagrams present but only {diag_read_count} 'How to read Diagram N:' walkthroughs")

    joined = " ".join(texts)
    if re.search(r"\b(back[\s-]end|front[\s-]end|full[\s-]stack)\b", joined, re.I):
        errors.append("Rule 48 violation: hyphenated or spaced backend/frontend/fullstack found")

    if errors:
        raise ValueError("PRE-FLIGHT GATE FAILED:\n  - " + "\n  - ".join(errors))


def postpublish_verify(doc_id: str, tab_id: str, check_pdf_landscape: bool = True, expected_22_steps: bool = True) -> bool:
    """Verify live Google Doc tab against Rules 49, 86, 88, 93."""
    errors: list[str] = []

    raw = _run_gdocs(f"readonly dump-body {doc_id} --tab {tab_id} --json")
    d = json.loads(raw)
    body = d.get("body", d).get("content", [])

    h1s = [el for el in body if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_1"]
    h2s = [el for el in body if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_2"]
    if not h1s or not h1s[0]["paragraph"].get("paragraphStyle", {}).get("shading"):
        errors.append("Missing shaded HEADING_1 banner")

    if expected_22_steps:
        step_nums = []
        for el in h2s:
            m = re.match(r"^(\d+)\.\s+", _para_text(el).strip())
            if m:
                step_nums.append(int(m.group(1)))
        if step_nums != list(range(1, 23)):
            errors.append(f"Rule 93: expected H2 steps 1..22, got {step_nums}")

    leftovers = [_para_text(el) for el in body if "paragraph" in el and re.search(r"\[\[(IMG|TBL)_\d+\]\]", _para_text(el))]
    if leftovers:
        errors.append(f"Unreplaced markers left in doc: {leftovers}")

    for ti, el in enumerate([e for e in body if "table" in e], 1):
        cols = el["table"].get("tableStyle", {}).get("tableColumnProperties", [])
        tw = sum(c.get("width", {}).get("magnitude", 0) or 0 for c in cols)
        if abs(tw - 648.0) > 2.0:
            errors.append(f"Rule 86: table {ti} width is {tw}pt (expected 648pt)")

    prev_had_img = False
    img_inline_count = 0
    cap_count = 0
    for el in body:
        if "paragraph" in el:
            p_elems = el["paragraph"].get("elements", [])
            has_img = any("inlineObjectElement" in e for e in p_elems)
            p_txt = _para_text(el).strip()
            if re.match(r"^Diagram \d+:", p_txt):
                cap_count += 1
            if has_img:
                img_inline_count += sum(1 for e in p_elems if "inlineObjectElement" in e)
                align = el["paragraph"].get("paragraphStyle", {}).get("alignment", "")
                if align != "CENTER":
                    errors.append(f"Image paragraph alignment is '{align}' (expected CENTER)")
                if p_txt:
                    errors.append(f"Misplaced image mixed with text (never combine replaceAllText with index-based image ops in one batch): '{p_txt[:60]}'")
                if prev_had_img:
                    errors.append(f"Duplicate/stacked consecutive image paragraphs detected at index {el.get('startIndex')}")
            prev_had_img = has_img
        else:
            prev_had_img = False
    if cap_count > 0 and img_inline_count != cap_count:
        errors.append(f"Image/caption mismatch: found {img_inline_count} inline images vs {cap_count} 'Diagram N:' captions")

    # Rule 49 Landscape image dimensions via list-images (target ~500pt wide, 460-520pt, <=285pt tall)
    imgs = json.loads(_run_gdocs(f"readonly list-images {doc_id} --json"))
    tab_imgs = [im for im in imgs if im.get("tab_id") == tab_id]
    if expected_22_steps and len(tab_imgs) < 10:
        errors.append(f"Rule 93: 22-step tab has only {len(tab_imgs)} images (expected >= 10, never 1 diagram per tab)")
    tbl_count = sum(1 for e in body if "table" in e)
    if expected_22_steps and tbl_count < 5:
        errors.append(f"Rule 93: 22-step tab has only {tbl_count} tables (expected >= 5)")
    for im in tab_imgs:
        w, h = float(im.get("width_pt", 0)), float(im.get("height_pt", 0))
        if w < 460.0 or w > 525.0 or h > 285.0:
            errors.append(f"Rule 49: image {im.get('object_id')} is {w:.1f}x{h:.1f}pt (expected 460-525pt wide, <=285pt high)")

    # Rule 86 true Landscape PDF MediaBox check
    if check_pdf_landscape:
        SCRATCH.mkdir(parents=True, exist_ok=True)
        pdf_path = SCRATCH / f"gate_{doc_id[:8]}_{tab_id}.pdf"
        _run_gdocs(f'readonly export {doc_id} --tab {tab_id} --format pdf --output "{pdf_path}"')
        boxes = re.findall(rb"/MediaBox\s*\[([^\]]+)\]", pdf_path.read_bytes())
        for b in boxes:
            nums = [float(x) for x in b.split()]
            if len(nums) == 4 and (nums[2] - nums[0]) <= (nums[3] - nums[1]):
                errors.append(f"Rule 86: exported PDF page is Portrait ({nums[2]-nums[0]}x{nums[3]-nums[1]}) instead of Landscape")
                break

    if errors:
        print(f"[GATE FAIL] {tab_id}:\n  - " + "\n  - ".join(errors), file=sys.stderr)
        return False

    print(f"[GATE PASS] {tab_id}: H2={len(h2s)}, imgs={len(tab_imgs)} (500pt Landscape), tables=648pt, Landscape=True", flush=True)
    return True


def main():
    ap = argparse.ArgumentParser(description="Pre-flight & Post-publish Quality Gate")
    ap.add_argument("--doc", required=True, help="Google Doc ID")
    ap.add_argument("--tab", help="Single tab ID to verify")
    ap.add_argument("--all-tabs", action="store_true", help="Verify all tabs in document")
    ap.add_argument("--no-pdf", action="store_true", help="Skip PDF Landscape MediaBox check")
    ap.add_argument("--allow-non-22", action="store_true", help="Allow non-22-step exception (Data tab only)")
    args = ap.parse_args()

    tabs = []
    if args.all_tabs:
        tab_list = json.loads(_run_gdocs(f"readonly list-tabs {args.doc} --json"))
        tabs = [t.get("tab_id") or t.get("id") or t.get("tabId") for t in tab_list]
    elif args.tab:
        tabs = [args.tab]
    else:
        ap.error("Specify --tab or --all-tabs")

    all_ok = True
    for tid in tabs:
        ok = postpublish_verify(args.doc, tid, check_pdf_landscape=not args.no_pdf, expected_22_steps=not args.allow_non_22)
        if not ok:
            all_ok = False
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
