import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json

doc = load_doc_json(Path(sys.argv[1]))
content = doc.get("body", doc).get("content", [])

print("=== TARGET HEADING h.bx71c0w6tq0t ===")
for el in content:
    if "paragraph" in el:
        ps = el["paragraph"].get("paragraphStyle", {})
        hid = ps.get("headingId", "")
        txt = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"].get("elements", [])).strip()
        if hid == "h.bx71c0w6tq0t":
            print(f"FOUND [{el['startIndex']}:{el['endIndex']}] {ps.get('namedStyleType')} {txt!r}")

print("\n=== FIRST 15 ELEMENTS OF TAB ===")
for el in content[:15]:
    if "paragraph" in el:
        ps = el["paragraph"].get("paragraphStyle", {})
        txt = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"].get("elements", [])).strip()
        if txt:
            print(f"  P [{el['startIndex']}:{el['endIndex']}] {ps.get('namedStyleType')} {txt[:90]!r}")
    elif "table" in el:
        rows = el["table"]["tableRows"]
        c0 = ["".join(e.get("textRun", {}).get("content", "") for pe in c["content"] if "paragraph" in pe for e in pe["paragraph"]["elements"]).strip()[:30] for c in rows[0]["tableCells"]]
        print(f"  TABLE ({len(rows)} rows) [{el['startIndex']}:{el['endIndex']}] header={c0}")

print("\n=== ALL H1 NOTES & THEIR FIRST 9 H2 STEPS ===")
cur = None
steps = {}
for el in content:
    if "paragraph" in el:
        ps = el["paragraph"].get("paragraphStyle", {})
        st = ps.get("namedStyleType", "")
        txt = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"].get("elements", [])).strip()
        if st == "HEADING_1":
            cur = f"{txt} (hid={ps.get('headingId','')})"
            steps[cur] = []
        elif st == "HEADING_2" and cur:
            steps[cur].append(txt)

for h1, h2s in steps.items():
    print(f"H1: {h1}")
    for s in h2s[:9]:
        print(f"   - {s}")
