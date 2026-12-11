import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json

TARGETS = ["1.3", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10"]


def verify_rule7(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])
    cur = None
    data = {t: {"src": 0, "h21": "", "inline": set(), "ref_nums": set()} for t in TARGETS}
    claude_src = 0
    in21 = False
    for el in content:
        if "paragraph" in el:
            p = el["paragraph"]
            st = p.get("paragraphStyle", {}).get("namedStyleType", "")
            txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
            if st == "HEADING_1":
                cur = next((t for t in TARGETS if txt.startswith(t + " ")), None)
                in21 = False
            elif cur is None and txt.startswith("Source attribution:"):
                claude_src += 1
            elif cur:
                if txt.startswith("Source attribution:"):
                    data[cur]["src"] += 1
                if st == "HEADING_2" and txt.startswith("21."):
                    data[cur]["h21"] = txt
                    in21 = True
                elif not in21:
                    for n in (1, 2, 3, 4):
                        if f"[{n}]" in txt:
                            data[cur]["inline"].add(n)
        elif "table" in el and cur and in21:
            for r in el["table"]["tableRows"][1:]:
                c0 = "".join(
                    e.get("textRun", {}).get("content", "")
                    for pe in r["tableCells"][0]["content"]
                    if "paragraph" in pe
                    for e in pe["paragraph"]["elements"]
                ).strip()
                for n in (1, 2, 3, 4):
                    if c0.startswith(f"[{n}] "):
                        data[cur]["ref_nums"].add(n)

    all_ok = True
    for t in TARGETS:
        d = data[t]
        ok = (
            d["src"] == 0
            and d["h21"] == "21. References"
            and d["inline"] == {1, 2, 3, 4}
            and d["ref_nums"] == {1, 2, 3, 4}
        )
        all_ok = all_ok and ok
        print(f"[{t}] top_src={d['src']} h21={d['h21']!r} inline={sorted(d['inline'])} refs={sorted(d['ref_nums'])} -> {'PASS' if ok else 'FAIL'}")
    print(f"CLAUDE 1.1/1.2 Source attribution untouched: {claude_src} (expected 2)")
    print(f"RULE 7 AUDIT: {'ALL 11 PASS' if all_ok and claude_src == 2 else 'FAILED'}")


if __name__ == "__main__":
    verify_rule7(Path(sys.argv[1]))
