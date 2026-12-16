import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH

ROOT_OUTLINE_TAB = "t.avot8g27g9t9"
PARENT_HLD_TAB = "t.n5w6y293ippa"

# Map topic_code -> (child_tab_id, exact_h1_title, live_dump_path)
WRITTEN_TOPICS = {
    "1.1": ("t.wtjk7egjht0y", "1.1 What is a Distributed System?", SCRATCH / "verify_ds_1_6_live.json"),
    "1.2": ("t.wtjk7egjht0y", "1.2 Vertical vs. Horizontal Scaling (Amdahl's & USL)", SCRATCH / "verify_ds_1_6_live.json"),
    "1.6": ("t.wtjk7egjht0y", "1.6 CAP & PACELC Theorems", SCRATCH / "verify_ds_1_6_live.json"),
    "2.2": ("t.a1nop1g6zmy9", "2.2 CDNs & Edge Caching (PoPs, Origin Shield, DSA, Edge Workers)", SCRATCH / "verify_ing_2_2_final.json"),
    "2.3": ("t.a1nop1g6zmy9", "2.3 Layer 4 vs. Layer 7 Load Balancing & DSR", SCRATCH / "verify_ing_2_3_final.json"),
    "2.4": ("t.a1nop1g6zmy9", "2.4 Load-Balancing Algorithms & Consistent Hashing", SCRATCH / "verify_ing_2_4_final.json"),
    "2.7": ("t.a1nop1g6zmy9", "2.7 Distributed Rate Limiting & Load Shedding", SCRATCH / "verify_ing_2_7_live.json"),
    "3.1": ("t.nrlv5aen8zu5", "3.1 Choosing the Right Database (SQL vs. NoSQL Families)", SCRATCH / "verify_db_3_1_final.json"),
    "5.2": ("t.p30lrnph23z8", "5.2 Kafka Internals (Partitions, Consumer Groups, Zero-Copy)", SCRATCH / "verify_msg_5_2_final.json"),
}

PILLAR_TAB_UPDATES = {
    "2.2": ("Tab Created (Traffic Ingress)", f"https://docs.google.com/document/d/{DOC_ID}/edit?tab=t.a1nop1g6zmy9"),
    "2.5": ("Tab Created (Messaging & Queues)", f"https://docs.google.com/document/d/{DOC_ID}/edit?tab=t.p30lrnph23z8"),
}


def get_heading_url(child_tab: str, h1_title: str, dump_path: Path) -> str:
    if not dump_path.exists():
        ne.TAB_ID = child_tab
        ne.dump_live(dump_path)
    doc = ne.load_json(dump_path)
    body = doc.get("body", doc).get("content", [])
    for el in body:
        if "paragraph" in el and ne.para_text(el).strip() == h1_title:
            hid = el["paragraph"].get("paragraphStyle", {}).get("headingId")
            if hid:
                return f"https://docs.google.com/document/d/{DOC_ID}/edit?tab={child_tab}#heading={hid}"
    raise RuntimeError(f"Could not find headingId for '{h1_title}' in {dump_path}")


def sync_tab(target_tab: str, topic_urls: dict):
    ne.TAB_ID = target_tab
    p_live = SCRATCH / f"sync_pre_{target_tab}.json"
    ne.dump_live(p_live)
    doc = ne.load_json(p_live)
    body = doc.get("body", doc).get("content", [])

    # Collect surgical status replacements (descending index!) + link targets
    status_edits = []  # (start, end, new_text, color_hex)
    link_codes = []    # (code, url)

    for el in body:
        if "table" not in el:
            continue
        rows = el["table"].get("tableRows", [])
        if not rows or len(rows[0].get("tableCells", [])) < 4:
            continue
        hdr0 = ne.para_text(rows[0]["tableCells"][0]["content"][0]).strip()
        for r_idx, row in enumerate(rows[1:], 1):
            cells = row["tableCells"]
            code = ne.para_text(cells[0]["content"][0]).strip()
            if hdr0 == "#" and code in topic_urls:
                stat_p = cells[2]["content"][0]
                stat_txt = ne.para_text(stat_p).strip()
                if stat_txt != "Written":
                    status_edits.append((stat_p["startIndex"], stat_p["endIndex"] - 1, "Written", "#0F756E"))
                link_codes.append((code, topic_urls[code], "#"))
            elif hdr0 == "Pillar" and code in PILLAR_TAB_UPDATES:
                new_stat, p_url = PILLAR_TAB_UPDATES[code]
                stat_p = cells[2]["content"][0]
                stat_txt = ne.para_text(stat_p).strip()
                if stat_txt != new_stat:
                    status_edits.append((stat_p["startIndex"], stat_p["endIndex"] - 1, new_stat, "#1D4ED8"))
                link_codes.append((code, p_url, "Pillar"))

    if status_edits:
        status_edits.sort(key=lambda x: x[0], reverse=True)
        ops = []
        for s, e, new_txt, col_hex in status_edits:
            ops.append({"op": "delete-range", "start": s, "end": e})
            ops.append({"op": "insert", "start": s, "text": new_txt})
            ops.append({"op": "style", "start": s, "end": s + len(new_txt), "bold": True, "font_size": 10, "text_color": col_hex})
        bf = SCRATCH / f"sync_status_{target_tab}.json"
        bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
        print(f"[{target_tab}] Updating {len(status_edits)} status cells...", flush=True)
        print(ne.run_gdocs(f'mutate batch {DOC_ID} -f "{bf}" --tab {target_tab}'), flush=True)

    # Re-dump once to get exact live ranges for Topic / Pillar name links
    p_post = SCRATCH / f"sync_post_{target_tab}.json"
    ne.dump_live(p_post)
    doc2 = ne.load_json(p_post)
    body2 = doc2.get("body", doc2).get("content", [])
    link_map = {(hdr_kind, code): url for code, url, hdr_kind in link_codes}

    applied_links = 0
    for el in body2:
        if "table" not in el:
            continue
        rows = el["table"].get("tableRows", [])
        if not rows or len(rows[0].get("tableCells", [])) < 4:
            continue
        hdr0 = ne.para_text(rows[0]["tableCells"][0]["content"][0]).strip()
        for row in rows[1:]:
            cells = row["tableCells"]
            code = ne.para_text(cells[0]["content"][0]).strip()
            if (hdr0, code) in link_map:
                url = link_map[(hdr0, code)]
                top_p = cells[1]["content"][0]
                ts, te = top_p["startIndex"], top_p["endIndex"] - 1
                ne.run_gdocs(f'mutate format-text {DOC_ID} --start {ts} --end {te} --url "{url}" --tab {target_tab}')
                applied_links += 1

    print(f"[{target_tab}] Synced {len(status_edits)} statuses and {applied_links} clickable links!", flush=True)


def main():
    topic_urls = {
        code: get_heading_url(tab, title, dump_p)
        for code, (tab, title, dump_p) in WRITTEN_TOPICS.items()
    }
    for code, url in topic_urls.items():
        print(f"  {code} -> {url}", flush=True)

    sync_tab(ROOT_OUTLINE_TAB, topic_urls)
    sync_tab(PARENT_HLD_TAB, topic_urls)
    print("ROOT OUTLINE & PARENT 2. HLD SYNC COMPLETE!", flush=True)

    import generate_gdocs_portal_docx
    generate_gdocs_portal_docx.main()


if __name__ == "__main__":
    main()
