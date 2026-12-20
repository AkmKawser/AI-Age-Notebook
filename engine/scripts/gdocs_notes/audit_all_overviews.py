"""Reusable A-to-Z audit script for all 14 System Design Overview Google Docs.
Verifies Rule 86 (Landscape), Rule 88 (#E0F2FE callouts), and Rule 97
(5-Lens Standard + 2-Tier Cross-Topic Connections / Global Map).
"""

import json
import subprocess
import sys

sys.path.insert(0, "engine/scripts/gdocs_notes")
import apply_cross_topic_overviews as m


def audit_doc(name: str, did: str, is_hld: bool = False) -> bool:
    d = json.loads(subprocess.check_output(f"gdocs readonly read {did} --json", shell=True))
    tab = d["tabs"][0]["documentTab"]
    ps = tab.get("documentStyle", {}).get("pageSize", {})
    w = ps.get("width", {}).get("magnitude", 0)
    h = ps.get("height", {}).get("magnitude", 0)
    landscape = w > h

    body = tab["body"]["content"]
    imgs = sum(
        1
        for el in body
        if "paragraph" in el
        for r in el["paragraph"].get("elements", [])
        if "inlineObjectElement" in r
    )
    tables = sum(1 for el in body if "table" in el)
    text_all = "\n".join(
        "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", []))
        for el in body
        if "paragraph" in el
    )
    has_sky_hl = any(
        abs(
            r.get("textRun", {})
            .get("textStyle", {})
            .get("backgroundColor", {})
            .get("color", {})
            .get("rgbColor", {})
            .get("red", 0)
            - 0.8784
        )
        < 0.02
        for el in body
        if "paragraph" in el
        for r in el["paragraph"].get("elements", [])
    )

    lenses_ok = (
        (("Following " in text_all) or ("Lens 1" in text_all))
        and ("Lens 2" in text_all)
        and ("Lens 3" in text_all)
        and ("Lens 4" in text_all)
        and ("Lens 5" in text_all)
    )

    if is_hld:
        ct_ok = "System-Wide Cross-Topic Map" in text_all
        imgs_ok = imgs >= 7
    elif name == "02. Operating Systems":
        ct_ok = "Cross-Topic Connections" in text_all and tables >= 2
        imgs_ok = imgs >= 5
    else:
        ct_ok = "Cross-Topic Connections" in text_all and tables >= 2
        imgs_ok = imgs >= 6

    ok = landscape and lenses_ok and ct_ok and imgs_ok and has_sky_hl
    print(
        f"{'PASS' if ok else 'FAIL'} | {name:<41} | Land={landscape} | imgs={imgs} | tbls={tables} | 5L={lenses_ok} | CT={ct_ok} | #E0F2FE={has_sky_hl}"
    )
    return ok


def main() -> int:
    all_ok = True
    for row in m.OVERVIEWS:
        all_ok &= audit_doc(row[0], row[1], is_hld=False)
    all_ok &= audit_doc("0.0 HLD - Overview", m.HLD_DOC_ID, is_hld=True)
    print(f"FINAL_AUDIT_ALL_OK={all_ok}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
