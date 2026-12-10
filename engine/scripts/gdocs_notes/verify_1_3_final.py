import json
import os
import re
import sys

SCRATCH = r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
FINAL_JSON = os.path.join(SCRATCH, "verify_1_3_final.json")


def load_json(path):
    with open(path, "rb") as f:
        raw = f.read()
    enc = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return json.loads(raw.decode(enc))


def para_text(el):
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def main():
    d = load_json(FINAL_JSON)
    body = d.get("body", d).get("content", [])

    # Locate 1.3 section start
    start_idx = None
    for i, el in enumerate(body):
        if "paragraph" in el and "1.3 Workforce, Customer and Workload IAM" in para_text(el):
            start_idx = i
            break
    if start_idx is None:
        print("FAIL: 1.3 heading not found!", file=sys.stderr)
        sys.exit(1)

    sec_body = body[start_idx:]

    # 1. Check all 21 steps
    steps_found = []
    for el in sec_body:
        if "paragraph" in el:
            t = para_text(el).strip()
            m = re.match(r"^(\d+)\.\s+", t)
            if m and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_2":
                steps_found.append(int(m.group(1)))

    # 2. Check remaining placeholders anywhere in tab
    leftover_ph = []
    for el in body:
        if "paragraph" in el:
            t = para_text(el)
            if re.search(r"\[\[(IMG|TBL)_\d+\]\]", t):
                leftover_ph.append(t)

    # 3. Check images in 1.3 & alignment
    imgs_1_3 = []
    for el in sec_body:
        if "paragraph" in el:
            elems = el["paragraph"].get("elements", [])
            if any("inlineObjectElement" in e for e in elems):
                align = el["paragraph"].get("paragraphStyle", {}).get("alignment", "START")
                imgs_1_3.append(align)

    # 4. Check Rule 44: blank line after each table in 1.3
    tbls_1_3 = [i for i, el in enumerate(sec_body) if "table" in el]
    missing_blank_after_tbl = []
    for ti in tbls_1_3:
        if ti + 1 >= len(sec_body) or "paragraph" not in sec_body[ti + 1] or para_text(sec_body[ti + 1]).strip() != "":
            missing_blank_after_tbl.append(ti)

    # 5. Check Rule 50: 1-char unstyled first-letter bug in new tables (Tables 50..56)
    all_tables = [el for el in body if "table" in el]
    first_letter_bugs = []
    for t_idx in range(49, len(all_tables)):
        rows = all_tables[t_idx]["table"].get("tableRows", [])
        for r_idx, row in enumerate(rows):
            for c_idx, cell in enumerate(row.get("tableCells", [])):
                for el in cell.get("content", []):
                    if "paragraph" in el:
                        runs = [r for r in el["paragraph"].get("elements", []) if r.get("textRun", {}).get("content", "").strip()]
                        if len(runs) > 1 and len(runs[0]["textRun"]["content"]) == 1:
                            first_letter_bugs.append((t_idx + 1, r_idx, c_idx, [r["textRun"]["content"] for r in runs]))

    # 6. Check Rule 48: back end / front end / full stack in 1.3
    rule48_violations = []
    for el in sec_body:
        if "paragraph" in el:
            t = para_text(el)
            if re.search(r"\b(back[\s-]end|front[\s-]end|full[\s-]stack)\b", t, re.I):
                rule48_violations.append(t[:100])

    # 7. Check Catalog Table 1 status for 1.2 and 1.3
    cat_status = {}
    for row in all_tables[0]["table"].get("tableRows", []):
        cells = row.get("tableCells", [])
        if len(cells) >= 3:
            c0 = "".join(para_text(e) for e in cells[0].get("content", []) if "paragraph" in e).strip()
            c2 = "".join(para_text(e) for e in cells[2].get("content", []) if "paragraph" in e).strip()
            if c0 in ("1.2", "1.3"):
                cat_status[c0] = c2

    print(f"Steps found ({len(steps_found)}): {steps_found}")
    print(f"Leftover placeholders: {len(leftover_ph)} -> {leftover_ph}")
    print(f"Images in 1.3: {len(imgs_1_3)}, all CENTER: {all(a == 'CENTER' for a in imgs_1_3)}")
    print(f"Tables in 1.3: {len(tbls_1_3)}, missing blank line after table (Rule 44): {len(missing_blank_after_tbl)}")
    print(f"Rule 50 1-char first-letter bugs in Tables 50..56: {len(first_letter_bugs)} -> {first_letter_bugs}")
    print(f"Rule 48 spelling violations in 1.3: {len(rule48_violations)} -> {rule48_violations}")
    print(f"Catalog Table 1 statuses: {cat_status}")

    ok = (
        steps_found == list(range(1, 22))
        and len(leftover_ph) == 0
        and len(imgs_1_3) == 21
        and all(a == "CENTER" for a in imgs_1_3)
        and len(tbls_1_3) == 7
        and len(missing_blank_after_tbl) == 0
        and len(first_letter_bugs) == 0
        and len(rule48_violations) == 0
        and all(v == "Written" for v in cat_status.values())
        and len(cat_status) == 2
    )
    print("VERIFICATION RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
