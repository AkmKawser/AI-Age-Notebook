import json
import sys
from pathlib import Path

TOPICS = ["1.3", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10"]


def load_doc_json(path: Path) -> dict:
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    else:
        text = raw.decode("utf-8-sig")
    return json.loads(text)


def extract_topic_images(dump_path: Path) -> dict:
    doc = load_doc_json(dump_path)
    content = doc["body"]["content"] if "body" in doc else doc["content"]

    elems = []
    for el in content:
        if "paragraph" not in el:
            continue
        p = el["paragraph"]
        style = p.get("paragraphStyle", {}).get("namedStyleType", "")
        align = p.get("paragraphStyle", {}).get("alignment", "")
        txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
        imgs = [e["startIndex"] for e in p.get("elements", []) if "inlineObjectElement" in e]
        elems.append((el["startIndex"], style, align, txt, imgs))

    cur = None
    res = {t: [] for t in TOPICS}
    for i, (idx, style, align, txt, imgs) in enumerate(elems):
        if style == "HEADING_1":
            matched = next((t for t in TOPICS if txt.startswith(t + " ")), None)
            if matched:
                cur = matched
            else:
                cur = None
        if cur and imgs:
            cap = ""
            for j in range(i + 1, min(i + 4, len(elems))):
                if elems[j][3]:
                    cap = elems[j][3]
                    break
            res[cur].append({"startIndex": imgs[0], "alignment": align, "caption": cap})
    return res


if __name__ == "__main__":
    dump_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    res = extract_topic_images(dump_path)
    total = 0
    for k in TOPICS:
        v = res[k]
        total += len(v)
        first = v[0]["startIndex"] if v else None
        last = v[-1]["startIndex"] if v else None
        print(f"{k}: {len(v)} images (first={first}, last={last})")
    print(f"TOTAL: {total}")
    if out_path:
        out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
