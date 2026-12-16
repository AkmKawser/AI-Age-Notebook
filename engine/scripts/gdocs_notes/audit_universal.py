import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

ACTIVE_HLD_TABS = {
    "t.wtjk7egjht0y": "Distributed Systems",
    "t.a1nop1g6zmy9": "Traffic Ingress",
    "t.nrlv5aen8zu5": "Scaling Databases",
    "t.p30lrnph23z8": "Messaging & Queues",
}

# Registry of auditable Universal Rules (Rule 75: sync new auditable rules here)
RULE_CHECKS = {
    "Rule 7": "Inline [N] citations match 21. References",
    "Rule 25/48": "21/21 sections, zero Step N: H2s, zero Source: lines, zero [[IMG_XX]]",
    "Rule 26": "H1 navy shading, H2 shading+border, callout/code shading",
    "Rule 44": "Blank line immediately after every table",
    "Rule 49": "Inline images <= 411x288pt",
    "Rule 56": "All tables >= 690pt (698pt) with styled header",
    "Rule 67": "Catalog Written status + live #heading= hyperlink match",
    "Rule 68": "Note & section depth (no 1-sentence stubs)",
    "Rule 69/71": "Pillar Overview, Catalog, and How the topics relate diagram",
    "Rule 72": "Strict ascending serial order of HEADING_1 notes",
    "Rule 73": "English grammar & punctuation (commas, semicolons, spacing)",
    "Rule 74": "Zero inherited NAVY_RGB shading on non-HEADING_1 paragraphs",
}


def cell_text(cell) -> str:
    return "".join(
        r.get("textRun", {}).get("content", "")
        for pe in cell.get("content", [])
        if "paragraph" in pe
        for r in pe["paragraph"].get("elements", [])
    ).strip()


def clear_navy_bleed(tab_id: str, bleed_els: list) -> int:
    if not bleed_els:
        return 0
    ops = [
        {
            "op": "raw",
            "raw_request": {
                "updateParagraphStyle": {
                    "range": {"startIndex": el["startIndex"], "endIndex": el["endIndex"], "tabId": tab_id},
                    "paragraphStyle": {},
                    "fields": "shading,borderLeft",
                }
            },
        }
        for el in bleed_els
    ]
    f_ops = SCRATCH / f"autofix_navy_{tab_id}.json"
    f_ops.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    ne.run_gdocs(f'mutate batch {DOC_ID} -f "{f_ops}" --tab {tab_id}')
    return len(ops)


def audit_tab(tab_id: str, auto_fix: bool = False) -> bool:
    ne.TAB_ID = tab_id
    label = ACTIVE_HLD_TABS.get(tab_id, tab_id)
    out_json = SCRATCH / f"audit_univ_{tab_id}.json"
    import gdocs_manifest
    gdocs_manifest.smart_dump_tab(tab_id, out_json)
    d = ne.load_json(out_json)
    body = d.get("body", d).get("content", [])
    inline_objs = d.get("inlineObjects", {})

    failures = []
    warnings = []

    # Layer 1: Structure & Serial Order (Rules 69, 71, 72)
    h1s = []
    for idx, el in enumerate(body):
        if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_1":
            t = ne.para_text(el).strip()
            ct = ne.parse_topic_tuple(t)
            if ct is not None:
                h1s.append((idx, el["startIndex"], ct, t, el["paragraph"].get("paragraphStyle", {})))
    codes = [x[2] for x in h1s]
    if codes != sorted(codes):
        failures.append(f"[Rule 72] Out-of-order H1s: {codes}")

    has_overview = any("paragraph" in el and "Pillar Overview" in ne.para_text(el) for el in body[:15])
    rel_idx = next((idx for idx, el in enumerate(body[:60]) if "paragraph" in el and ne.para_text(el).strip() in ("How the topics relate", "How the HLD Pillars Relate")), None)
    if not has_overview:
        warnings.append("[Rule 69] Missing 'Pillar Overview' heading near top of tab")
    if rel_idx is None:
        warnings.append("[Rule 71] Missing 'How the topics relate' section near top of tab")
    else:
        # Rule 71: verify a detailed explanation exists AFTER the Diagram caption in the relationship section
        post_diag_words = 0
        saw_diag = False
        for el in body[rel_idx + 1 : rel_idx + 15]:
            if "paragraph" not in el:
                continue
            ps_t = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
            if ps_t in ("HEADING_1", "HEADING_2"):
                break
            txt_t = ne.para_text(el).strip()
            if txt_t.startswith("Diagram "):
                saw_diag = True
            elif saw_diag and txt_t:
                post_diag_words += len(txt_t.split())
        if saw_diag and post_diag_words < 40:
            warnings.append(f"[Rule 71] Relationship diagram has only {post_diag_words} words of explanation below it (expected detailed walkthrough)")

    # Layer 2: Visual Formatting, Images, Tables & Bleed (Rules 26, 44, 49, 56, 74)
    bad_imgs = []
    total_imgs = 0
    for idx, el in enumerate(body):
        if "paragraph" in el:
            for r in el["paragraph"].get("elements", []):
                if "inlineObjectElement" in r:
                    total_imgs += 1
                    oid = r["inlineObjectElement"]["inlineObjectId"]
                    sz = inline_objs.get(oid, {}).get("inlineObjectProperties", {}).get("embeddedObject", {}).get("size", {})
                    w = sz.get("width", {}).get("magnitude", 0)
                    h = sz.get("height", {}).get("magnitude", 0)
                    if w > 411 or h > 288:
                        bad_imgs.append((idx, oid, w, h))
    if bad_imgs:
        failures.append(f"[Rule 49] {len(bad_imgs)} oversized images (>411x288pt): {bad_imgs[:5]}")

    bad_tbl_w, bad_tbl_hdr, no_blank = [], [], []
    tbl_count = 0
    for idx, el in enumerate(body):
        if "table" in el:
            tbl_count += 1
            t = el["table"]
            cols = t.get("tableStyle", {}).get("tableColumnProperties", [])
            wsum = round(sum((c.get("width", {}).get("magnitude", 0) or 0) for c in cols), 1)
            if wsum < 690:
                bad_tbl_w.append((tbl_count, el["startIndex"], wsum))
            r0 = t["tableRows"][0]
            bg = r0["tableCells"][0].get("tableCellStyle", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
            c0_runs = [
                e.get("textRun", {}).get("textStyle", {})
                for pe in r0["tableCells"][0]["content"]
                if "paragraph" in pe
                for e in pe["paragraph"]["elements"]
                if e.get("textRun", {}).get("content", "").strip()
            ]
            bold = bool(c0_runs and c0_runs[0].get("bold"))
            fg = c0_runs[0].get("foregroundColor", {}).get("color", {}).get("rgbColor", {}) if c0_runs else {}
            if not bg or not bold or fg.get("red", 0) < 0.9:
                bad_tbl_hdr.append((tbl_count, el["startIndex"]))
            if idx + 1 >= len(body) or "paragraph" not in body[idx + 1] or ne.para_text(body[idx + 1]).strip() != "":
                no_blank.append((tbl_count, el["startIndex"]))
    if bad_tbl_w:
        failures.append(f"[Rule 56] {len(bad_tbl_w)} narrow tables (<690pt): {bad_tbl_w[:5]}")
    if bad_tbl_hdr:
        failures.append(f"[Rule 56] {len(bad_tbl_hdr)} tables with unstyled headers: {bad_tbl_hdr[:5]}")
    if no_blank:
        failures.append(f"[Rule 44] {len(no_blank)} tables missing blank line after: {no_blank[:5]}")

    bleed_els = []
    tab_leftover_imgs = []
    dup_img_els = []
    for b_idx, el in enumerate(body):
        if "paragraph" not in el:
            continue
        ps = el["paragraph"].get("paragraphStyle", {})
        ns = ps.get("namedStyleType", "")
        t_el = ne.para_text(el).strip()
        if re.fullmatch(r"\[\[IMG_\d+\]\]|\[\[HLD_REL_IMG\]\]", t_el):
            prev_has_img = (
                b_idx > 0
                and "paragraph" in body[b_idx - 1]
                and any("inlineObjectElement" in r for r in body[b_idx - 1]["paragraph"].get("elements", []))
            )
            if prev_has_img:
                dup_img_els.append(el)
            else:
                tab_leftover_imgs.append((el["startIndex"], t_el))
        elif re.search(r"\[\[IMG_\d+\]\]|\[\[HLD_REL_IMG\]\]", t_el):
            tab_leftover_imgs.append((el["startIndex"], t_el))
        sh = ps.get("shading", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
        if sh and sh.get("red", 0) < 0.25 and ns != "HEADING_1":
            bleed_els.append(el)
        # Also catch inherited H2_BG_RGB / borderLeft on NORMAL_TEXT non-callout/non-code paragraphs
        elif ns == "NORMAL_TEXT" and ps.get("borderLeft") and not t_el.startswith(("Key idea:", "Caution:", "Where the analogy breaks:")):
            is_c = any(
                r.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily") in ("Consolas", "Courier New")
                for r in el["paragraph"].get("elements", [])
            )
            if not is_c:
                bleed_els.append(el)
    if dup_img_els:
        if auto_fix:
            for d_el in sorted(dup_img_els, key=lambda x: x["startIndex"], reverse=True):
                ne.run_gdocs(f"mutate delete {DOC_ID} {d_el['startIndex']} {d_el['endIndex']} --confirm --tab {tab_id}")
            print(f"[{tab_id}] Auto-deleted {len(dup_img_els)} duplicate placeholder tag(s) after inline image.", flush=True)
        else:
            failures.append(f"[Rule 48] Duplicate image placeholder(s) after inline image: {[(x['startIndex'], ne.para_text(x).strip()) for x in dup_img_els]}")
    if tab_leftover_imgs:
        failures.append(f"[Rule 48] Leftover image placeholder(s) in tab: {tab_leftover_imgs}")
    if bleed_els:
        if auto_fix:
            fixed = clear_navy_bleed(tab_id, bleed_els)
            print(f"[{tab_id}] Auto-fixed {fixed} inherited shading/border paragraphs (Rule 74).", flush=True)
        else:
            failures.append(f"[Rule 74] {len(bleed_els)} non-H1/H2 paragraphs have inherited shading or borderLeft")

    # Layer 3: Per-Note Checks (Rules 7, 25, 48, 68, 73)
    for n_i, (start_idx, s_char, ct, title, ps) in enumerate(h1s):
        end_idx = h1s[n_i + 1][0] if n_i + 1 < len(h1s) else len(body)
        sec = body[start_idx:end_idx]
        h2s, h2_styled = [], 0
        words = 0
        leftover_imgs, r48_h2_hits, r73_issues = [], [], []
        cites_body, cites_refs = set(), set()
        in_refs = False
        for el in sec:
            if "paragraph" not in el:
                continue
            p = el["paragraph"]
            pst = p.get("paragraphStyle", {})
            ns = pst.get("namedStyleType", "")
            t = ne.para_text(el).strip()
            words += len(t.split())
            is_code = any(
                r.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily") in ("Consolas", "Courier New")
                for r in p.get("elements", [])
            )
            if ns == "HEADING_2":
                m = re.match(r"^(\d+)\.\s+", t)
                if m:
                    num = int(m.group(1))
                    h2s.append(num)
                    in_refs = ("reference" in t.lower()) or (num in (21, 22))
                    if pst.get("shading") and pst.get("borderLeft"):
                        h2_styled += 1
                if re.match(r"^Step\s+\d+\s*:", t):
                    r48_h2_hits.append(t[:50])
            if re.search(r"\[\[IMG_\d+\]\]", t):
                leftover_imgs.append(t)
            if re.search(r"\bSource:\s*", t):
                r48_h2_hits.append(t[:50])
            if not is_code:
                for cm in re.findall(r"\[(\d+)\]", t):
                    (cites_refs if in_refs else cites_body).add(int(cm))
                if "  " in t:
                    r73_issues.append(("double_space", el["startIndex"], t[:60]))
                if re.search(r";\s*(and|but|so|or|yet)\b", t):
                    r73_issues.append(("semicolon_conj", el["startIndex"], t[:60]))
                if re.match(r"^(However|Therefore|Meanwhile|Instead|Additionally|Furthermore|First|Second|Third)\s+[a-z]", t):
                    r73_issues.append(("missing_intro_comma", el["startIndex"], t[:60]))

        code_str = f"{ct[0]}.{ct[1]}"
        valid_steps = h2s in (list(range(1, 22)), list(range(1, 23)))
        if not valid_steps:
            failures.append(f"[Rule 25] {code_str} steps={h2s}")
        if h2_styled != len(h2s):
            failures.append(f"[Rule 26] {code_str} H2_styled={h2_styled}/{len(h2s)}")
        if leftover_imgs:
            failures.append(f"[Rule 48] {code_str} leftover IMG tags: {leftover_imgs}")
        if r48_h2_hits:
            failures.append(f"[Rule 48] {code_str} forbidden Step N:/Source: hits: {r48_h2_hits}")
        if words < 1200:
            warnings.append(f"[Rule 68] {code_str} word count low ({words} words)")
        missing_refs = cites_body - cites_refs
        if missing_refs:
            warnings.append(f"[Rule 7] {code_str} citations {sorted(missing_refs)} missing in References")
        if r73_issues:
            warnings.append(f"[Rule 73] {code_str} punctuation flags ({len(r73_issues)}): {r73_issues[:3]}")

    # Layer 4: Catalog Status & #heading= Hyperlink Match (Rule 67)
    tables = [el["table"] for el in body if "table" in el]
    if tables:
        cat = tables[0]
        hid_by_code = {f"{ct[0]}.{ct[1]}": ps.get("headingId", "") for _, _, ct, _, ps in h1s}
        for row in cat["tableRows"][1:]:
            c0 = cell_text(row["tableCells"][0])
            if c0 in hid_by_code:
                stat = cell_text(row["tableCells"][2])
                c1_els = row["tableCells"][1]["content"][0]["paragraph"]["elements"]
                urls = [e.get("textRun", {}).get("textStyle", {}).get("link", {}).get("url", "") for e in c1_els if e.get("textRun", {}).get("textStyle", {}).get("link")]
                expected_hid = hid_by_code[c0]
                if stat != "Written":
                    failures.append(f"[Rule 67] Catalog {c0} status is '{stat}', expected 'Written'")
                if not urls or (expected_hid and f"#heading={expected_hid}" not in urls[0]):
                    if auto_fix and expected_hid:
                        p_cell = row["tableCells"][1]["content"][0]
                        url = f"https://docs.google.com/document/d/{DOC_ID}/edit?tab={tab_id}#heading={expected_hid}"
                        ne.run_gdocs(f'mutate format-text {DOC_ID} --start {p_cell["startIndex"]} --end {p_cell["endIndex"] - 1} --url "{url}" --tab {tab_id}')
                        print(f"[{tab_id}] Auto-fixed Catalog link for {c0} -> #heading={expected_hid}", flush=True)
                    else:
                        failures.append(f"[Rule 67] Catalog {c0} link mismatch (expected #heading={expected_hid}, got {urls})")

    status = "PASS" if not failures else "FAIL"
    print(f"\n=== UNIVERSAL AUDIT [{label} ({tab_id})] => {status} ===")
    print(f"  H1s={len(h1s)} {codes}, Tables={tbl_count}, Images={total_imgs}, Warnings={len(warnings)}, Failures={len(failures)}")
    for w in warnings:
        print("  WARN:", w)
    for f in failures:
        print("  FAIL:", f)
    return not failures


def audit_after_edit(tab_id: str, auto_fix: bool = True):
    """Lightweight hook called after adding/editing any note or small section."""
    ok = audit_tab(tab_id, auto_fix=auto_fix)
    if not ok:
        raise RuntimeError(f"Universal Audit FAILED for tab {tab_id}! Fix reported issues before proceeding.")
    return True


def main():
    ap = argparse.ArgumentParser(description="Unified Universal Rules Auditor for Google Docs HLD tabs")
    ap.add_argument("--tab", help="Single tabId to audit")
    ap.add_argument("--all-tabs", action="store_true", help="Audit all active HLD tabs")
    ap.add_argument("--fix", action="store_true", help="Auto-fix mechanical defects (Rule 74 shading bleed, Rule 67 stale links)")
    args = ap.parse_args()

    tabs = list(ACTIVE_HLD_TABS.keys()) if args.all_tabs else [args.tab or "t.wtjk7egjht0y"]
    all_ok = True
    for tid in tabs:
        if not audit_tab(tid, auto_fix=args.fix):
            all_ok = False
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
