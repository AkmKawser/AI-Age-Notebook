import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
import audit_tab_universal_rules as audit

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH


def fix_tab(tab_id: str):
    ne.TAB_ID = tab_id
    p = SCRATCH / f"fix_navy_pre_{tab_id}.json"
    ne.dump_live(p)
    d = ne.load_json(p)
    body = d.get("body", d).get("content", [])

    ops = []
    for el in body:
        if "paragraph" not in el:
            continue
        ps = el["paragraph"].get("paragraphStyle", {})
        ns = ps.get("namedStyleType", "")
        sh = ps.get("shading", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
        if sh and sh.get("red", 0) < 0.25 and ns != "HEADING_1":
            ops.append({
                "op": "raw",
                "raw_request": {
                    "updateParagraphStyle": {
                        "range": {"startIndex": el["startIndex"], "endIndex": el["endIndex"], "tabId": tab_id},
                        "paragraphStyle": {},
                        "fields": "shading,borderLeft",
                    }
                },
            })

    if not ops:
        print(f"[{tab_id}] 0 non-H1 paragraphs with NAVY shading. Clean!", flush=True)
        return

    f_ops = SCRATCH / f"fix_navy_ops_{tab_id}.json"
    f_ops.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(f"[{tab_id}] Clearing inherited NAVY shading on {len(ops)} non-H1 paragraphs...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{f_ops}" --tab {tab_id}'), flush=True)


def main():
    fix_tab("t.wtjk7egjht0y")
    audit.run_audit("t.wtjk7egjht0y")


if __name__ == "__main__":
    main()
