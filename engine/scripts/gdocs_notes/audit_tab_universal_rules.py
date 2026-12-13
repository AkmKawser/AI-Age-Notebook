import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

TAB_ID = "t.wtjk7egjht0y"
SCRATCH = ne.SCRATCH


def cell_text(cell) -> str:
    return "".join(
        r.get("textRun", {}).get("content", "")
        for pe in cell.get("content", [])
        if "paragraph" in pe
        for r in pe["paragraph"].get("elements", [])
    ).strip()


def run_audit(tab_id: str = TAB_ID):
    ne.TAB_ID = tab_id
    out_json = SCRATCH / f"audit_full_{tab_id}.json"
    ne.dump_live(out_json)
    d = ne.load_json(out_json)
    body = d.get("body", d).get("content", [])
    inline_objs = d.get("inlineObjects", {})

    print(f"================ FULL UNIVERSAL RULES AUDIT ({tab_id}) ================")

    # 1. Rule 72: Serial H1 order
    h1s = []
    for idx, el in enumerate(body):
        if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_1":
            t = ne.para_text(el).strip()
            ct = ne.parse_topic_tuple(t)
            if ct is not None:
                h1s.append((idx, el["startIndex"], ct, t, el["paragraph"].get("paragraphStyle", {})))
    codes = [x[2] for x in h1s]
    print(f"[Rule 72] H1 Serial Order: {codes} -> {'PASS' if codes == sorted(codes) else 'FAIL'}")
    for _, si, ct, t, ps in h1s:
        print(f"  H1 {ct} @{si} shaded={bool(ps.get('shading'))} hid={ps.get('headingId')} | {t}")

    # 2. Rule 69 & 71: Pillar Overview & How the topics relate
    has_overview = any("paragraph" in el and "Pillar Overview" in ne.para_text(el) for el in body[:15])
    has_attrs = any("paragraph" in el and "8 Core Distributed System Attributes" in ne.para_text(el) for el in body[:40])
    has_rel = any("paragraph" in el and ne.para_text(el).strip() == "How the topics relate" for el in body[:50])
    print(f"[Rule 69/71] Pillar Overview={has_overview}, 8-Attributes={has_attrs}, How-Topics-Relate={has_rel}")

    # 3. Rule 49: Images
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
    print(f"[Rule 49] Total Images={total_imgs}, Oversized (>411x288pt)={len(bad_imgs)} -> {'PASS' if not bad_imgs else bad_imgs}")

    # 4. Rule 56 & 44: Tables & blank lines after tables
    bad_tbl_width = []
    bad_tbl_hdr = []
    blank_after_err = []
    tbl_count = 0
    for idx, el in enumerate(body):
        if "table" in el:
            tbl_count += 1
            t = el["table"]
            cols = t.get("tableStyle", {}).get("tableColumnProperties", [])
            wsum = round(sum((c.get("width", {}).get("magnitude", 0) or 0) for c in cols), 1)
            if wsum < 690:
                bad_tbl_width.append((tbl_count, el["startIndex"], wsum))
            r0 = t["tableRows"][0]
            bg = r0["tableCells"][0].get("tableCellStyle", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
            c0_runs = [e.get("textRun", {}).get("textStyle", {}) for pe in r0["tableCells"][0]["content"] if "paragraph" in pe for e in pe["paragraph"]["elements"] if e.get("textRun", {}).get("content", "").strip()]
            bold = bool(c0_runs and c0_runs[0].get("bold"))
            fg = c0_runs[0].get("foregroundColor", {}).get("color", {}).get("rgbColor", {}) if c0_runs else {}
            if not bg or not bold or fg.get("red", 0) < 0.9:
                bad_tbl_hdr.append((tbl_count, el["startIndex"], bool(bg), bold, fg))
            if idx + 1 >= len(body) or "paragraph" not in body[idx + 1] or ne.para_text(body[idx + 1]).strip() != "":
                blank_after_err.append((tbl_count, el["startIndex"]))
    print(f"[Rule 56/44] Total Tables={tbl_count}, Narrow={len(bad_tbl_width)}, BadHdr={len(bad_tbl_hdr)}, NoBlankAfter={len(blank_after_err)}")
    if bad_tbl_width:
        print("  Narrow:", bad_tbl_width[:10])
    if bad_tbl_hdr:
        print("  BadHdr:", bad_tbl_hdr[:10])
    if blank_after_err:
        print("  NoBlankAfter:", blank_after_err[:10])

    # 4b. Rule 26/72: Check for inherited NAVY shading on non-HEADING_1 paragraphs
    navy_bleed = []
    for idx, el in enumerate(body):
        if "paragraph" not in el:
            continue
        ps = el["paragraph"].get("paragraphStyle", {})
        ns = ps.get("namedStyleType", "")
        sh = ps.get("shading", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
        if sh and sh.get("red", 0) < 0.25 and ns != "HEADING_1":
            navy_bleed.append((el["startIndex"], ns, ne.para_text(el).strip()[:60]))
    print(f"[Rule 26/72] Inherited Navy Shading Bleed={len(navy_bleed)} -> {'PASS' if not navy_bleed else 'FAIL'}")
    for x in navy_bleed[:10]:
        print("  NAVY BLEED:", x)

    # 5. Per-note checks (21 H2s, H2 styling, Rule 48, Rule 68 word count, Rule 73 grammar/punctuation)
    for n_i, (start_idx, s_char, ct, title, ps) in enumerate(h1s):
        end_idx = h1s[n_i + 1][0] if n_i + 1 < len(h1s) else len(body)
        sec = body[start_idx:end_idx]
        h2s = []
        h2_styled = 0
        r48_hits = []
        leftover_imgs = []
        words = 0
        r73_issues = []
        for el in sec:
            if "paragraph" not in el:
                continue
            p = el["paragraph"]
            pst = p.get("paragraphStyle", {})
            ns = pst.get("namedStyleType", "")
            t = ne.para_text(el).strip()
            words += len(t.split())
            if ns == "HEADING_2":
                m = re.match(r"^(\d+)\.\s+", t)
                if m:
                    h2s.append(int(m.group(1)))
                    if pst.get("shading") and pst.get("borderLeft"):
                        h2_styled += 1
            if re.search(r"\[\[IMG_\d+\]\]", t):
                leftover_imgs.append(t)
            if re.match(r"^Step\s+\d+\s*:", t) or re.search(r"\bSource:\s*", t):
                r48_hits.append(t[:60])
            # Rule 73 punctuation checks: double spaces, missing comma after intro word, comma before ; or ; before lowercase conjunction
            if "  " in t and not any(r.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily") in ("Consolas", "Courier New") for r in p.get("elements", [])):
                r73_issues.append(("double_space", el["startIndex"], t[:70]))
            if re.search(r";\s*(and|but|so|or|yet)\b", t):
                r73_issues.append(("semicolon_before_conj", el["startIndex"], t[:70]))
            if re.match(r"^(However|Therefore|Meanwhile|Instead|Additionally|Furthermore|First|Second|Third)\s+[a-z]", t):
                r73_issues.append(("missing_intro_comma", el["startIndex"], t[:70]))

        print(f"\n--- Note {ct[0]}.{ct[1]}: {title} ---")
        print(f"  Steps={len(h2s)}/21 {h2s}, H2_Styled={h2_styled}/{len(h2s)}, Words={words}")
        print(f"  LeftoverIMG={len(leftover_imgs)}, Rule48Hits={len(r48_hits)}, Rule73Flags={len(r73_issues)}")
        for issue in r73_issues[:10]:
            print("   R73:", issue)


if __name__ == "__main__":
    run_audit()
