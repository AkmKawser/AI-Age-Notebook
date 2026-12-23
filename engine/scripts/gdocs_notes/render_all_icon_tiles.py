import asyncio
import math
import sys
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from icon_specs_part1 import get_specs_part1
from icon_specs_part2 import get_specs_part2
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

OUT_ROOT = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\icon_tile_231")


async def main():
    all_specs = {}
    all_specs.update(get_specs_part1())
    all_specs.update(get_specs_part2())

    total = sum(len(v) for v in all_specs.values())
    assert len(all_specs) == 11, f"Expected 11 topics, got {len(all_specs)}"
    for k, v in all_specs.items():
        assert len(v) == 21, f"Topic {k} has {len(v)} diagrams, expected 21"
    print(f"Validated {len(all_specs)} topics x 21 = {total} Icon-Tile diagram specs.", flush=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1024, "height": 600}, device_scale_factor=2)
        rendered = 0
        for topic_id, diagrams in all_specs.items():
            slug = topic_id.replace(".", "_")
            tdir = OUT_ROOT / slug
            tdir.mkdir(parents=True, exist_ok=True)
            for idx, (svg_str, vw, vh) in enumerate(diagrams, 1):
                fname = f"d{idx:02d}.png"
                raw_png = tdir / f"_raw_{fname}"
                final_png = tdir / fname
                await page.set_viewport_size({"width": vw, "height": vh})
                html = f"<!DOCTYPE html><html><body style='margin:0;padding:0;background:#fff;'>{svg_str}</body></html>"
                await page.set_content(html)
                await page.screenshot(path=str(raw_png), full_page=False)
                trim(raw_png)
                px_w, px_h = vw * 2, vh * 2
                dpi = max(360, math.ceil(px_h * 72 / 285.0))
                pt_w, pt_h = px_w * 72 / dpi, px_h * 72 / dpi
                assert pt_w <= 411.0 and pt_h <= 288.0, f"Rule 49 fail on {topic_id} {fname}: {pt_w}x{pt_h}pt"
                with Image.open(raw_png) as im:
                    im.convert("RGB").save(final_png, format="PNG", dpi=(dpi, dpi), optimize=True)
                raw_png.unlink(missing_ok=True)
                rendered += 1
            print(f"  Rendered topic {topic_id} ({len(diagrams)} PNGs) -> {tdir}", flush=True)
        await browser.close()
    print(f"ALL DONE: {rendered}/{total} Claude Icon-Tile PNGs rendered and Rule-49 verified!", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
