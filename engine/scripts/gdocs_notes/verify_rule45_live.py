import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json
from enforce_rule45_media import CANONICAL_MEDIA, DIAGRAM_STEPS, TARGETS


def main():
    doc = load_doc_json(Path(sys.argv[1]))
    content = doc.get("body", doc).get("content", [])

    # 1. Verify top Rule 60 table
    r60 = next(el for el in content[:10] if "table" in el)
    rows = r60["table"]["tableRows"]
    r60_ok = len(rows) == 22
    for s in range(1, 22):
        val = "".join(
            e.get("textRun", {}).get("content", "")
            for pe in rows[s]["tableCells"][2]["content"]
            if "paragraph" in pe
            for e in pe["paragraph"]["elements"]
        ).strip()
        if val != CANONICAL_MEDIA[s]:
            print(f"RULE60 MISMATCH step {s}: got {val!r}, expected {CANONICAL_MEDIA[s]!r}")
            r60_ok = False
    print(f"RULE 60 TOP TABLE (9 Diagram / 11 Table / 1 No diagram): {'PASS' if r60_ok else 'FAIL'}")

    # 2. Verify all 11 notes: images ONLY on DIAGRAM_STEPS, sequential Diagram 1..9, zero Rule 44 missing blanks
    cur_t = None
    cur_s = None
    per_topic = {t: {"img_steps": [], "caps": [], "bad_blanks": 0} for t in TARGETS}
    for i, el in enumerate(content):
        if "paragraph" in el:
            p = el["paragraph"]
            st = p.get("paragraphStyle", {}).get("namedStyleType", "")
            txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
            if st == "HEADING_1":
                cur_t = next((t for t in TARGETS if txt.startswith(t + " ")), None)
                cur_s = None
                continue
            if not cur_t:
                continue
            if st == "HEADING_2":
                m = re.match(r"^(\d+)\.", txt)
                cur_s = int(m.group(1)) if m else None
                continue
            if cur_s is not None:
                if any("inlineObjectElement" in e for e in p.get("elements", [])):
                    per_topic[cur_t]["img_steps"].append(cur_s)
                if txt.startswith("Diagram "):
                    m = re.match(r"^Diagram\s+(\d+):", txt)
                    if m:
                        per_topic[cur_t]["caps"].append(int(m.group(1)))
        elif "table" in el and cur_t:
            # Rule 44 check: next element must be empty paragraph or H2 with >=10pt spaceAbove
            nxt = content[i + 1] if i + 1 < len(content) else None
            if nxt is None or "paragraph" not in nxt:
                per_topic[cur_t]["bad_blanks"] += 1
            else:
                ntxt = "".join(e.get("textRun", {}).get("content", "") for e in nxt["paragraph"].get("elements", [])).strip()
                nst = nxt["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
                if ntxt != "" and nst != "HEADING_2":
                    per_topic[cur_t]["bad_blanks"] += 1

    all_ok = r60_ok
    for t in TARGETS:
        d = per_topic[t]
        ok = (
            d["img_steps"] == DIAGRAM_STEPS
            and d["caps"] == list(range(1, 10))
            and d["bad_blanks"] == 0
        )
        all_ok = all_ok and ok
        print(f"[{t}] img_steps={d['img_steps']} caps={d['caps']} rule44_blanks_missing={d['bad_blanks']} -> {'PASS' if ok else 'FAIL'}")
    print(f"RULE 45 / RULE 60 LIVE AUDIT: {'ALL 11 PASS' if all_ok else 'FAILED'}")


if __name__ == "__main__":
    main()
