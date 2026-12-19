"""Fix Landscape page orientation (Rule 86) and Rule 49 image sizes (<= 411x288pt) across all 7 SDLC tabs."""

import json
import re
import subprocess
import time
from pathlib import Path

DOC_ID = "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

TABS = [
    "t.0",
    "t.sh5bxr6wdkns",
    "t.9ituyzama48",
    "t.ut5z67o80umo",
    "t.56kjz7h56nzd",
    "t.8lcoe6prtxsp",
    "t.k1ijchsth2c4",
]


def run_gdocs(args_str: str, retries: int = 5) -> str:
    for attempt in range(retries):
        res = subprocess.run(f"gdocs {args_str}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("rateLimitExceeded" in err or "Quota exceeded" in err or "429" in err) and attempt < retries - 1:
            wait_s = 25 * (attempt + 1)
            print(f"[rate-limit] Waiting {wait_s}s...", flush=True)
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"gdocs failed: {err}")
    raise RuntimeError("gdocs failed after retries")


def main():
    # 1. Set 792x612 + 72pt margins on all 7 tabs (without flipPageOrientation)
    for tid in TABS:
        ops = [{
            "op": "raw",
            "raw_request": {
                "updateDocumentStyle": {
                    "documentStyle": {
                        "pageSize": {
                            "width": {"magnitude": 792, "unit": "PT"},
                            "height": {"magnitude": 612, "unit": "PT"},
                        },
                        "marginTop": {"magnitude": 72, "unit": "PT"},
                        "marginBottom": {"magnitude": 72, "unit": "PT"},
                        "marginLeft": {"magnitude": 72, "unit": "PT"},
                        "marginRight": {"magnitude": 72, "unit": "PT"},
                    },
                    "fields": "pageSize,marginTop,marginBottom,marginLeft,marginRight",
                    "tabId": tid,
                }
            },
        }]
        p = SCRATCH / f"fix_land_{tid}.json"
        p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
        run_gdocs(f'mutate batch {DOC_ID} -f "{p}" --tab {tid}')
        print(f"[Landscape] Updated {tid}", flush=True)

    # Verify PDFs for t.0 and t.sh5bxr6wdkns
    for check_tid in ["t.0", "t.sh5bxr6wdkns"]:
        pdf_out = SCRATCH / f"sdlc_check_{check_tid}.pdf"
        run_gdocs(f'readonly export {DOC_ID} --tab {check_tid} --format pdf --output "{pdf_out}"')
        boxes = re.findall(rb"/MediaBox\s*\[([^\]]+)\]", pdf_out.read_bytes())
        print(f"[Verify PDF {check_tid}] MediaBox={boxes[:2]}", flush=True)

    # 2. List all inline images and resize any > 411pt wide to 410pt wide (proportional height)
    imgs_json = json.loads(run_gdocs(f"readonly list-images {DOC_ID} --json"))
    for img in imgs_json:
        tid = img["tab_id"]
        w = float(img["width_pt"])
        h = float(img["height_pt"])
        uri = img["uri"]
        obj_id = img["object_id"]
        if 480.0 <= w <= 520.0 and h <= 285.0:
            print(f"[Image] {tid} ({obj_id}) already {w:.1f}x{h:.1f}pt; skipping.", flush=True)
            continue

        scale = min(500.0 / w, 280.0 / h)
        new_w = round(w * scale, 1)
        new_h = round(h * scale, 1)

        body_json = json.loads(run_gdocs(f"readonly dump-body {DOC_ID} --tab {tid} --json"))
        body = body_json.get("body", body_json).get("content", [])
        target_el = None
        img_idx = None
        for el in body:
            if "paragraph" in el:
                for run in el["paragraph"].get("elements", []):
                    ioe = run.get("inlineObjectElement")
                    if ioe and ioe.get("inlineObjectId") == obj_id:
                        target_el = el
                        img_idx = run["startIndex"]
                        break
            if target_el:
                break
        if not target_el:
            print(f"[Image] Could not find {obj_id} in {tid}", flush=True)
            continue

        ops = [
            {
                "op": "raw",
                "raw_request": {
                    "deleteContentRange": {
                        "range": {"startIndex": img_idx, "endIndex": img_idx + 1, "tabId": tid}
                    }
                },
            },
            {
                "op": "raw",
                "raw_request": {
                    "insertInlineImage": {
                        "uri": uri,
                        "location": {"index": img_idx, "tabId": tid},
                        "objectSize": {
                            "width": {"magnitude": new_w, "unit": "PT"},
                            "height": {"magnitude": new_h, "unit": "PT"},
                        },
                    }
                },
            },
            {
                "op": "raw",
                "raw_request": {
                    "updateParagraphStyle": {
                        "range": {"startIndex": img_idx, "endIndex": img_idx + 2, "tabId": tid},
                        "paragraphStyle": {
                            "alignment": "CENTER",
                            "spaceAbove": {"magnitude": 6, "unit": "PT"},
                            "spaceBelow": {"magnitude": 2, "unit": "PT"},
                        },
                        "fields": "alignment,spaceAbove,spaceBelow",
                    }
                },
            },
        ]
        p_img = SCRATCH / f"fix_img_{tid}.json"
        p_img.write_text(json.dumps(ops, indent=2), encoding="utf-8")
        run_gdocs(f'mutate batch {DOC_ID} -f "{p_img}" --tab {tid}')
        print(f"[Image] Resized {tid} ({obj_id}) from {w}x{h} -> {new_w}x{new_h}pt (centered)", flush=True)
        time.sleep(2.0)

    # 3. Verify Landscape PDF export on t.sh5bxr6wdkns
    pdf_out = SCRATCH / "sdlc_02_check_after.pdf"
    run_gdocs(f'readonly export {DOC_ID} --tab t.sh5bxr6wdkns --format pdf --output "{pdf_out}"')
    boxes = re.findall(rb"/MediaBox\s*\[([^\]]+)\]", pdf_out.read_bytes())
    print(f"[Verify PDF t.sh5bxr6wdkns] MediaBox={boxes[:2]}", flush=True)


if __name__ == "__main__":
    main()
