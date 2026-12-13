import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
import audit_universal

DOC_ID = ne.DOC_ID
TAB_ID = "t.n5w6y293ippa"
SCRATCH = ne.SCRATCH


def main():
    ne.TAB_ID = TAB_ID
    p0 = SCRATCH / "hld_fix_nums_pre.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    edits = []
    for el in body:
        if "paragraph" not in el:
            continue
        ps = el["paragraph"].get("paragraphStyle", {})
        if ps.get("namedStyleType") != "HEADING_2":
            continue
        t = ne.para_text(el).strip()
        m = re.match(r"^([1-9])\.\s+(.+)$", t)
        if m:
            num = m.group(1)
            s = el["startIndex"]
            edits.append((s, num))

    if not edits:
        print("[t.n5w6y293ippa] All pillar HEADING_2s already numbered 2.1–2.9!", flush=True)
        return

    # Insert '2.' (or replace 'N.' with '2.N') from highest index -> lowest
    edits.sort(key=lambda x: x[0], reverse=True)
    ops = [{"op": "insert", "start": s, "text": "2."} for s, _ in edits]
    f_ops = SCRATCH / "hld_fix_nums_ops.json"
    f_ops.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(f"[t.n5w6y293ippa] Updating {len(ops)} pillar HEADING_2 headings to 2.1–2.9...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{f_ops}" --tab {TAB_ID}'), flush=True)

    audit_universal.audit_after_edit(TAB_ID, auto_fix=True)


if __name__ == "__main__":
    main()
