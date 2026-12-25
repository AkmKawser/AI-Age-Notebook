"""Render 3 bespoke Alex Xu Catalog diagrams for 0.7 Technology Stack Selection (Rule 106)."""

import asyncio, subprocess, sys
from pathlib import Path

SYS_SCRIPTS = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts")
if str(SYS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SYS_SCRIPTS))

from alex_xu_diagrams import COLORS, arrow, service_box, tier_box, tools_box, wrap_svg
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

OUT_DIR = SYS_SCRIPTS / "cache" / "alex_xu_diagrams"


def landscape_map():
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 872, 304, ""),
        service_box(165, 130, "Layer 1: Frontend\nReact · Vue · Svelte", w=220, h=62),
        service_box(460, 130, "Layer 2: Backend\nGo · Java · Node · Py · Rust", w=220, h=62),
        service_box(755, 130, "Layer 3: API / Events\nREST · gRPC · Kafka · SQS", w=220, h=62),
        arrow(278, 130, 348, 130, "HTTP", COLORS["arrow_blue"]),
        arrow(573, 130, 643, 130, "calls", COLORS["arrow_green"]),
        service_box(165, 240, "Layer 4: Cache\nRedis · Memcached", w=220, h=62),
        service_box(460, 240, "Layer 5: Database\nPostgres · Mongo · Dynamo", w=220, h=62),
        service_box(755, 240, "Layer 6: Hosting\nPaaS · Cloud Run · K8s", w=220, h=62),
        arrow(460, 162, 460, 206, "SQL", COLORS["arrow_purple"]),
        tools_box(460, 322, ["Pick each layer from constraints (QPS, SLA, team skill, TCO)—never hype"], title="Catalog Rule"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 1: Full-Stack Technology Landscape (6 Core Layers)"), w, h


def decision_tree():
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 872, 304, ""),
        service_box(460, 108, "5-Dimension Vector: I/O vs CPU · Data · SLA · Velocity · TCO", w=540, h=52, stroke=COLORS["arrow_purple"]),
        arrow(220, 136, 160, 195, "MVP", COLORS["arrow_blue"]),
        arrow(460, 136, 460, 195, "SaaS", COLORS["arrow_green"]),
        arrow(700, 136, 760, 195, "Scale", COLORS["arrow_red"]),
        tools_box(160, 250, ["Next.js + FastAPI/Node", "Postgres + PaaS (Render)"], title="Fast Velocity"),
        tools_box(460, 250, ["React + Go / Spring Boot", "Postgres + Redis + Cloud Run"], title="Balanced Growth"),
        tools_box(760, 250, ["Go / Rust / Java + gRPC", "Sharded DB + Kafka + K8s"], title="High Scale / Low Lat"),
        service_box(460, 326, "Lock every major pick with a 1-page PoC + ADR (0.5)", w=440, h=40, stroke=COLORS["arrow_slate"]),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 2: Decision Tree — Choosing Your Stack by Stage"), w, h


def combos():
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        service_box(165, 165, "1. Solo MVP\nTS + Next + Supabase\n$0–$50/mo", w=220, h=96, stroke=COLORS["arrow_blue"]),
        arrow(278, 165, 348, 165, "grow", COLORS["arrow_green"]),
        service_box(460, 165, "2. Growth SaaS\nGo/Java + PG + Redis\nCloud Run / ECS", w=220, h=96, stroke=COLORS["arrow_green"]),
        arrow(573, 165, 643, 165, "100x", COLORS["arrow_purple"]),
        service_box(755, 165, "3. Enterprise / Scale\nMulti-Region K8s\nKafka + Polyglot DB", w=220, h=96, stroke=COLORS["arrow_purple"]),
        tools_box(460, 286, ["Start simple on the left; move right only when real traffic breaks a layer"], title="Golden Rule"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 3: Proven Starter Combos Across Growth Stages"), w, h


DIAGS = [
    ("ts_01_landscape.png", landscape_map),
    ("ts_02_decision_tree.png", decision_tree),
    ("ts_03_combos.png", combos),
]


async def render_all():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for fname, fn in DIAGS:
            svg, w, h = fn()
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            await page.set_content(f"<html><body style='margin:0;background:#fff;'>{svg}</body></html>")
            await page.locator("svg").screenshot(path=str(OUT_DIR / fname))
            trim(OUT_DIR / fname)
            await page.close()
        await browser.close()
    print(f"Rendered {len(DIAGS)} diagrams.")


if __name__ == "__main__":
    asyncio.run(render_all())
    subprocess.run("git add engine/scripts/cache/alex_xu_diagrams/ts_*.png", shell=True, check=True)
    subprocess.run('git commit -m "Render 3 Catalog diagrams for 0.7 Technology Stack Selection"', shell=True)
    subprocess.run("git push origin main", shell=True)
    print("[Done] Pushed all 3 Tech Stack Catalog diagrams!")
