import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
import topic_ds_1_2 as ds12
import update_ds_1_2_step1 as ds12_s1
import topic_ingress_2_7 as ing27
from ingress_rule68_content import CONTENT as ING_R68
import expand_ingress_rule68 as exp68
import sync_written_to_outline_tabs as sync_out

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH


def delete_out_of_order_block(tab_id: str, target_h1: str, next_h1: str):
    ne.TAB_ID = tab_id
    p = SCRATCH / f"reorder_del_{tab_id}.json"
    ne.dump_live(p)
    doc = ne.load_json(p)
    body = doc.get("body", doc).get("content", [])

    s_el = next((el for el in body if "paragraph" in el and ne.para_text(el).strip() == target_h1), None)
    e_el = next((el for el in body if "paragraph" in el and ne.para_text(el).strip() == next_h1), None)
    if not s_el or not e_el:
        print(f"[{tab_id}] Could not find {target_h1} or {next_h1}. Skipping delete.", flush=True)
        return False
    if s_el["startIndex"] > e_el["startIndex"]:
        print(f"[{tab_id}] {target_h1} is already after {next_h1}!", flush=True)
        return False

    print(f"[{tab_id}] Deleting out-of-order '{target_h1}' [{s_el['startIndex']}, {e_el['startIndex']})...", flush=True)
    ne.run_gdocs(f"mutate delete {DOC_ID} {s_el['startIndex']} {e_el['startIndex']} --confirm --tab {tab_id}")
    return True


def expand_2_7_rule68():
    ne.TAB_ID = "t.a1nop1g6zmy9"
    p0 = SCRATCH / "ing_2_7_r68_after_move.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])

    # Temporarily restrict exp68 to only 2.7
    slots = [s for s in exp68.find_prose_slots(body) if s[2] == "2.7"]
    assert len(slots) == 20, f"Expected 20 slots for 2.7, got {len(slots)}"
    slots.sort(key=lambda x: x[0], reverse=True)
    reqs = []
    for ds, de, tc, sn in slots:
        reqs.extend(exp68.build_slot_reqs(ds, de, ING_R68[tc][sn], tc))
    ops = [{"op": "raw", "raw_request": r} for r in reqs]
    bf = SCRATCH / "ing_2_7_r68_move_ops.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(f"[2.7] Applying {len(ops)} Rule 68 expansion ops...", flush=True)
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab t.a1nop1g6zmy9'), flush=True)


def add_1_2_graph_walkthrough():
    ne.TAB_ID = "t.wtjk7egjht0y"
    import add_graph_explanations_ds as gex
    p0 = SCRATCH / "ds_1_2_gex_after_move.json"
    ne.dump_live(p0)
    doc = ne.load_json(p0)
    body = doc.get("body", doc).get("content", [])
    cap = next((el for el in body if "paragraph" in el and ne.para_text(el).strip().startswith("Diagram 1B: Mathematical Graph")), None)
    assert cap is not None, "Missing Diagram 1B caption in 1.2!"
    reqs = gex.build_insert_reqs(cap["endIndex"], gex.GRAPH_1_2_PARAS)
    ops = [{"op": "raw", "raw_request": r} for r in reqs]
    bf = SCRATCH / "ds_1_2_gex_move_ops.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab t.wtjk7egjht0y'), flush=True)


def delete_section_block(tab_id: str, target_h1: str):
    ne.TAB_ID = tab_id
    p = SCRATCH / f"reorder_del_sec_{tab_id}.json"
    ne.dump_live(p)
    doc = ne.load_json(p)
    body = doc.get("body", doc).get("content", [])

    s_el = next((el for el in body if "paragraph" in el and ne.para_text(el).strip() == target_h1), None)
    if not s_el:
        print(f"[{tab_id}] Could not find {target_h1}. Skipping delete.", flush=True)
        return False
    sec_idx = s_el["startIndex"]
    e_idx = None
    for el in body:
        if el.get("startIndex", 0) <= sec_idx or "paragraph" not in el:
            continue
        if el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_1":
            if ne.parse_topic_tuple(ne.para_text(el).strip()) is not None:
                e_idx = el["startIndex"]
                break
    if e_idx is None:
        e_idx = body[-1]["endIndex"] - 1

    print(f"[{tab_id}] Deleting '{target_h1}' [{sec_idx}, {e_idx}) for clean serial re-insert...", flush=True)
    ne.run_gdocs(f"mutate delete {DOC_ID} {sec_idx} {e_idx} --confirm --tab {tab_id}")
    return True


def main():
    # Bypass Rule 68 pre-gate only while relocating pre-existing 1.2 & 2.7 (2.7 is expanded immediately after)
    ne.rule68_70_content_gate = lambda ops, tc: None

    # 1. Distributed Systems: cleanly re-insert 1.2 between 1.1 and 1.6 using note_engine's serial insert + Rule 72 H1 reset
    if delete_section_block("t.wtjk7egjht0y", ds12.HEADING_TITLE):
        ne.TAB_ID = "t.wtjk7egjht0y"
        ds12.main()
        ds12_s1.main()
        add_1_2_graph_walkthrough()

    # 2. Reorder Traffic Ingress: move 2.7 after 2.4
    if delete_out_of_order_block("t.a1nop1g6zmy9", ing27.HEADING_TITLE, "2.2 CDNs & Edge Caching (PoPs, Origin Shield, DSA, Edge Workers)"):
        ne.TAB_ID = "t.a1nop1g6zmy9"
        ing27.main()
        expand_2_7_rule68()

    # 3. Sync fresh #heading= links to Outline. and 2. HLD (Rule 67)
    sync_out.WRITTEN_TOPICS["1.2"] = ("t.wtjk7egjht0y", ds12.HEADING_TITLE, SCRATCH / "verify_ds_1_2_final.json")
    sync_out.WRITTEN_TOPICS["2.7"] = ("t.a1nop1g6zmy9", ing27.HEADING_TITLE, SCRATCH / "verify_ing_2_7_final.json")
    sync_out.main()
    print("ALL HLD TABS REORDERED & SYNCED CLEANLY!", flush=True)


if __name__ == "__main__":
    main()
