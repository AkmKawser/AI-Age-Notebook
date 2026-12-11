import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json

TARGETS = ["1.3", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10"]


def inspect_doc(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])
    cur = None
    in21 = False
    for el in content:
        if "paragraph" in el:
            p = el["paragraph"]
            st = p.get("paragraphStyle", {}).get("namedStyleType", "")
            txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
            if st == "HEADING_1":
                cur = next((t for t in TARGETS if txt.startswith(t + " ")), None)
                in21 = False
                if cur:
                    print(f"=== {cur} ===")
            elif cur and txt.startswith("Source attribution:"):
                print(f"  TOP_SRC [{el['startIndex']}:{el['endIndex']}] {txt[:90]}")
            elif cur and st == "HEADING_2" and txt.startswith("21."):
                in21 = True
                print(f"  H21 [{el['startIndex']}:{el['endIndex']}] {txt}")
            elif cur and in21 and txt:
                print(f"    P [{el['startIndex']}:{el['endIndex']}] {txt[:120]}")
        elif "table" in el and cur and in21:
            rows = el["table"]["tableRows"]
            print(f"    TABLE ({len(rows)} rows) [{el['startIndex']}:{el['endIndex']}]")
            for r in rows:
                cells = []
                for c in r["tableCells"]:
                    ct = "".join(
                        e.get("textRun", {}).get("content", "")
                        for pe in c["content"]
                        if "paragraph" in pe
                        for e in pe["paragraph"]["elements"]
                    ).strip()
                    cells.append(ct[:55])
                print(f"      ROW: {cells}")


if __name__ == "__main__":
    inspect_doc(Path(sys.argv[1]))
