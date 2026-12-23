"""Two tool-neutral CI/CD diagrams for the 0.2 note addendum (cd02_n1, cd02_n2)."""
import asyncio
from build_cicd_all_diagrams import (chain3, OUT_DIR, COLORS, arrow, service_box,
                                     tier_box, tools_box, wrap_svg, async_playwright)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)


def chooser():
    w, h = 920, 460
    parts = [tier_box(24, 52, 872, 390, ""),
             service_box(190, 190, "Where does your\ncode live?", w=230, h=92)]
    rows = [("On GitHub", "GitHub Actions", "arrow_blue"),
            ("On GitLab", "GitLab CI/CD", "arrow_green"),
            ("Self-hosted, full control", "Jenkins", "arrow_purple"),
            ("Deploys to Kubernetes", "Argo CD (the CD half)", "arrow_slate")]
    for i, (why, tool, col) in enumerate(rows):
        y = 108 + i * 62
        parts.append(arrow(310, 190, 515, y, "", COLORS[col]))
        parts.append(service_box(700, y, f"{why}\n{tool}", w=330, h=52))
    parts.append(tools_box(460, 385, ["Pick the engine that sits next to your code; the pipeline idea is identical."], title="Rule of thumb"))
    return wrap_svg("\n".join(parts), w, h, title="Diagram A2: How to Choose a CI/CD Tool"), w, h


DIAGS = [
    ("cd02_n1.png", lambda: chain3("Diagram A1: The Same CI/CD Job on Any Tool",
        ("Git Push", "any Git host"), ("CI/CD Engine", "Actions / GitLab CI / Jenkins"),
        ("Deploy Target", "Cloud / VPS / Kubernetes"), "webhook", "deploy",
        "The job is the same everywhere: test, build, ship. Only the syntax and the host differ.")),
    ("cd02_n2.png", chooser),
]


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True)
        for f, fn in DIAGS:
            svg, w, h = fn()
            pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            await pg.set_content(f"<html><body style='margin:0;background:#fff;'>{svg}</body></html>")
            await pg.locator("svg").screenshot(path=str(OUT_DIR / f))
            trim(OUT_DIR / f)
            await pg.close()
        await b.close()
    print("rendered", [f for f, _ in DIAGS])

asyncio.run(main())
