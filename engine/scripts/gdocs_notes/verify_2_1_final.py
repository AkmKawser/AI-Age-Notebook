import json
import os
import re
import sys

SCRATCH = r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
FINAL_JSON = os.path.join(SCRATCH, "verify_2_1_final.json")


def load_json(path):
    with open(path, "rb") as f:
        raw = f.read()
    enc = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return json.loads(raw.decode(enc))


def para_text(el):
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else FINAL_JSON
    d = load_json(path)
    body = d.get("body", d).get("content", [])

    start_idx = None
    h1_style_ok = False
    for i, el in enumerate(body):
        if "paragraph" in el and para_text(el).strip() == "2.1 Identity proofing":
            start_idx = i
            h1_style_ok = bool(el["paragraph"].get("paragraphStyle", {}).get("shading"))
            break
    if start_idx is None:
        print("FAIL: '2.1 Identity proofing' heading not found!", file=sys.stderr)
        sys.exit(1)

    sec_body = body[start_idx:]

    # 1. All 21 steps + H2 shading/border check
    steps_found = []
    h2_styled_count = 0
    for el in sec_body:
        if "paragraph" in el:
            ps = el["paragraph"].get("paragraphStyle", {})
            t = para_text(el).strip()
            m = re.match(r"^(\d+)\.\s+", t)
            if m and ps.get("namedStyleType") == "HEADING_2":
                steps_found.append(int(m.group(1)))
                if ps.get("shading") and ps.get("borderLeft"):
                    h2_styled_count += 1

    # 2. Leftover placeholders anywhere in tab
    leftover_ph = []
    for el in body:
        if "paragraph" in el:
            t = para_text(el)
            if re.search(r"\[\[(IMG|TBL)_\d+\]\]", t):
                leftover_ph.append(t)

    # 3. Images in 2.1 & CENTER alignment
    imgs = []
    for el in sec_body:
        if "paragraph" in el:
            elems = el["paragraph"].get("elements", [])
            if any("inlineObjectElement" in e for e in elems):
                imgs.append(el["paragraph"].get("paragraphStyle", {}).get("alignment", "START"))

    # 4. Tables in 2.1: Rule 44 blank line + Rule 56 698pt width + Rule 50 no 1-char bug
    tbl_indices = [i for i, el in enumerate(sec_body) if "table" in el]
    missing_blank = []
    narrow_tables = []
    first_letter_bugs = []
    for idx_pos, ti in enumerate(tbl_indices, 1):
        if ti + 1 >= len(sec_body) or "paragraph" not in sec_body[ti + 1] or para_text(sec_body[ti + 1]).strip() != "":
            missing_blank.append(idx_pos)
        cols = sec_body[ti]["table"].get("tableStyle", {}).get("tableColumnProperties", [])
        tot_w = sum(c.get("width", {}).get("magnitude", 0) or 0 for c in cols)
        if tot_w < 695.0:
            narrow_tables.append((idx_pos, tot_w))
        for r_idx, row in enumerate(sec_body[ti]["table"].get("tableRows", [])):
            for c_idx, cell in enumerate(row.get("tableCells", [])):
                for cel in cell.get("content", []):
                    if "paragraph" in cel:
                        runs = [r for r in cel["paragraph"].get("elements", []) if r.get("textRun", {}).get("content", "").strip()]
                        if len(runs) > 1 and len(runs[0]["textRun"]["content"]) == 1:
                            first_letter_bugs.append((idx_pos, r_idx, c_idx))

    # 5. Rule 48 spelling check
    rule48 = []
    for el in sec_body:
        if "paragraph" in el and re.search(r"\b(back[\s-]end|front[\s-]end|full[\s-]stack)\b", para_text(el), re.I):
            rule48.append(para_text(el)[:80])

    # 6. Catalog Table 2 Row 1 ('2.1'): Status == 'Written' & Topic has #heading= link
    all_tables = [el for el in body if "table" in el]
    cat2_row1 = all_tables[1]["table"]["tableRows"][1]["tableCells"]
    c2_num = para_text(cat2_row1[0]["content"][0]).strip()
    c2_status = para_text(cat2_row1[2]["content"][0]).strip()
    c2_links = [
        r.get("textRun", {}).get("textStyle", {}).get("link")
        for r in cat2_row1[1]["content"][0]["paragraph"]["elements"]
        if r.get("textRun", {}).get("textStyle", {}).get("link")
    ]

    print(f"H1 navy shading OK: {h1_style_ok}")
    print(f"Steps found ({len(steps_found)}): {steps_found}, H2 shading+border count: {h2_styled_count}")
    print(f"Leftover placeholders: {len(leftover_ph)} -> {leftover_ph}")
    print(f"Images in 2.1: {len(imgs)}, all CENTER: {all(a == 'CENTER' for a in imgs)}")
    print(f"Tables in 2.1: {len(tbl_indices)}, Rule 44 missing blanks: {len(missing_blank)}, Rule 56 narrow(<695pt): {narrow_tables}, Rule 50 1-char bugs: {len(first_letter_bugs)}")
    print(f"Rule 48 spelling violations: {len(rule48)} -> {rule48}")
    print(f"Catalog Table 2 ({c2_num}): Status={c2_status!r}, Links={c2_links}")

    has_heading_link = any(
        ("#heading=" in (lnk.get("url") or "")) or ("headingId" in lnk) or ("heading" in lnk)
        for lnk in c2_links
    )
    ok = (
        h1_style_ok
        and steps_found == list(range(1, 22))
        and h2_styled_count == 21
        and len(leftover_ph) == 0
        and len(imgs) == 21
        and all(a == "CENTER" for a in imgs)
        and len(tbl_indices) == 7
        and len(missing_blank) == 0
        and len(narrow_tables) == 0
        and len(first_letter_bugs) == 0
        and len(rule48) == 0
        and c2_num == "2.1"
        and c2_status == "Written"
        and has_heading_link
    )
    print("VERIFICATION RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
