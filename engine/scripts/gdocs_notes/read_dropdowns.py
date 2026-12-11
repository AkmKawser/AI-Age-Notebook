import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json

doc = load_doc_json(Path(sys.argv[1]))
content = doc.get("body", doc).get("content", [])

for idx, el in enumerate(content[:25]):
    if "table" in el:
        rows = el["table"]["tableRows"]
        print(f"TABLE at elem {idx} ({len(rows)} rows):")
        for r_i, r in enumerate(rows):
            cells = []
            for c in r["tableCells"]:
                parts = []
                for pe in c["content"]:
                    if "paragraph" not in pe:
                        continue
                    for e in pe["paragraph"].get("elements", []):
                        if "textRun" in e:
                            t = e["textRun"].get("content", "").strip()
                            if t:
                                parts.append(t)
                        else:
                            # Capture dropdown chip / richLink / etc.
                            k = [key for key in e.keys() if key not in ("startIndex", "endIndex")]
                            parts.append(f"<{k}:{json.dumps({kk: e[kk] for kk in k})[:120]}>")
                cells.append(" ".join(parts)[:65])
            print(f"  R{r_i:02d}: {cells}")
        break
