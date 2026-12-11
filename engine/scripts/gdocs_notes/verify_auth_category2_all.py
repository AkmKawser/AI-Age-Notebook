import json
import re
import sys
from pathlib import Path

SCRATCH = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
)
FINAL_JSON = SCRATCH / "verify_category2_all.json"

EXPECTED_TOPICS = [
    ("2.1", "2.1 Identity proofing", 7),
    ("2.2", "2.2 Identification, authentication and authorization", 12),
    ("2.3", "2.3 The authentication factors", 12),
    ("2.4", "2.4 Password storage", 12),
    ("2.5", "2.5 Password policy and NIST 800-63B", 12),
    ("2.6", "2.6 Multi-factor authentication (MFA)", 12),
    ("2.7", "2.7 Passkeys (WebAuthn and FIDO2)", 12),
    ("2.8", "2.8 Account recovery", 12),
    ("2.9", "2.9 OS, SSH, Kerberos and database authentication", 12),
    ("2.10", "2.10 Mutual TLS (mTLS)", 12),
]


def load_json(path: Path):
    raw = path.read_bytes()
    enc = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return json.loads(raw.decode(enc))


def para_text(el) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else FINAL_JSON
    d = load_json(path)
    body = d.get("body", d).get("content", [])

    # Locate each topic H1 index in body
    h1_positions = {}
    for i, el in enumerate(body):
        if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_1":
            txt = para_text(el).strip()
            h1_positions[txt] = (i, bool(el["paragraph"].get("paragraphStyle", {}).get("shading")))

    # Catalog Table 2 check (table index 1)
    all_tables = [el for el in body if "table" in el]
    cat2 = next(
        t["table"]["tableRows"]
        for t in all_tables
        if len(t["table"]["tableRows"]) >= 11
        and para_text(t["table"]["tableRows"][1]["tableCells"][0]["content"][0]).strip() == "2.1"
    )

    # Global placeholder & Rule 48 check across Category 2 slice
    first_2_1_idx = h1_positions["2.1 Identity proofing"][0]
    cat2_slice = body[first_2_1_idx:]
    leftover_ph = [para_text(el) for el in body if "paragraph" in el and re.search(r"(\[\[(IMG|TBL)_\d+\]\]|__(REORD|RULE60)_(IMG|TBL)_\d+__)", para_text(el))]
    rule48 = [para_text(el)[:90] for el in cat2_slice if "paragraph" in el and re.search(r"\b(back[\s-]end|front[\s-]end|full[\s-]stack)\b", para_text(el), re.I)]

    # Sort topic starts by body position so each topic gets its own slice cleanly
    ordered = sorted([(pos, code, title, exp_tbls) for code, title, exp_tbls in EXPECTED_TOPICS for pos, _ in [h1_positions[title]]])
    all_ok = len(leftover_ph) == 0 and len(rule48) == 0

    for idx, (pos, code, title, exp_tbls) in enumerate(ordered):
        next_pos = ordered[idx + 1][0] if idx + 1 < len(ordered) else len(body)
        sec = body[pos:next_pos]
        h1_shaded = h1_positions[title][1]
        steps, h2_styled = [], 0
        imgs = []
        for el in sec:
            if "paragraph" in el:
                ps = el["paragraph"].get("paragraphStyle", {})
                t = para_text(el).strip()
                m = re.match(r"^(\d+)\.\s+", t)
                if m and ps.get("namedStyleType") == "HEADING_2":
                    steps.append(int(m.group(1)))
                    if ps.get("shading") and ps.get("borderLeft"):
                        h2_styled += 1
                if any("inlineObjectElement" in e for e in el["paragraph"].get("elements", [])):
                    imgs.append(ps.get("alignment", "START"))

        tbls = [j for j, el in enumerate(sec) if "table" in el]
        missing_blank, narrow, bugs = [], [], []
        for t_pos, tj in enumerate(tbls, 1):
            if tj + 1 >= len(sec) or "paragraph" not in sec[tj + 1] or para_text(sec[tj + 1]).strip() != "":
                missing_blank.append(t_pos)
            cols = sec[tj]["table"].get("tableStyle", {}).get("tableColumnProperties", [])
            tw = sum(c.get("width", {}).get("magnitude", 0) or 0 for c in cols)
            if tw < 695.0:
                narrow.append((t_pos, tw))
            for r_i, row in enumerate(sec[tj]["table"].get("tableRows", [])):
                for c_i, cell in enumerate(row.get("tableCells", [])):
                    for cel in cell.get("content", []):
                        if "paragraph" in cel:
                            runs = [r for r in cel["paragraph"].get("elements", []) if r.get("textRun", {}).get("content", "").strip()]
                            if len(runs) > 1 and len(runs[0]["textRun"]["content"]) == 1:
                                bugs.append((t_pos, r_i, c_i))

        row_idx = int(code.split(".")[1])
        c_row = cat2[row_idx]["tableCells"]
        c_status = para_text(c_row[2]["content"][0]).strip()
        c_links = [r.get("textRun", {}).get("textStyle", {}).get("link") for r in c_row[1]["content"][0]["paragraph"]["elements"] if r.get("textRun", {}).get("textStyle", {}).get("link")]
        has_hlink = any("#heading=" in (lnk.get("url") or "") for lnk in c_links)

        ok = (
            h1_shaded
            and steps == list(range(1, 22))
            and h2_styled == 21
            and len(imgs) == 21
            and all(a == "CENTER" for a in imgs)
            and len(tbls) == exp_tbls
            and not missing_blank
            and not narrow
            and not bugs
            and c_status == "Written"
            and has_hlink
        )
        all_ok = all_ok and ok
        print(f"[{code}] h1={h1_shaded} steps={len(steps)} h2={h2_styled} imgs={len(imgs)} tbls={len(tbls)}/{exp_tbls} blanks={len(missing_blank)} narrow={len(narrow)} bugs={len(bugs)} status={c_status} hlink={has_hlink} -> {'PASS' if ok else 'FAIL'}")

    print(f"GLOBAL: leftover_placeholders={len(leftover_ph)}, rule48_violations={len(rule48)}")
    print("CATEGORY 2 COMPLETE AUDIT:", "ALL 10 PASS" if all_ok else "FAIL")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
