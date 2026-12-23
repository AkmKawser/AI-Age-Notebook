"""Two tool-neutral deployment diagrams for the 0.3 addendum (cd03_n1, cd03_n2)."""
import asyncio
from build_cicd_all_diagrams import (OUT_DIR, COLORS, arrow, service_box, tier_box, tools_box, wrap_svg, async_playwright)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

def lbl(x, y, t):
    return f'<text x="{x}" y="{y}" font-family="Segoe UI, Arial, sans-serif" font-size="15" font-weight="700" fill="#302E82">{t}</text>'

def pushpull():
    w, h = 920, 470
    P = [tier_box(24, 52, 872, 400, "")]
    P.append(lbl(52, 96, "PUSH: the pipeline delivers"))
    P += [service_box(150, 150, "Git Push", w=170, h=56), arrow(240, 150, 370, 150, "triggers", COLORS["arrow_blue"]),
          service_box(460, 150, "CI/CD Tool\nbuilds and deploys", w=190, h=64), arrow(560, 150, 680, 150, "pushes", COLORS["arrow_green"]),
          service_box(770, 150, "Servers or\nCluster", w=170, h=64)]
    P.append(lbl(52, 236, "PULL (GitOps): the environment fetches"))
    P += [service_box(150, 292, "Git Repository\ndesired state", w=190, h=64), arrow(370, 292, 240, 292, "watches", COLORS["arrow_purple"]),
          service_box(460, 292, "Agent in Cluster\nArgo CD / Flux", w=190, h=64), arrow(560, 292, 680, 292, "applies", COLORS["arrow_green"]),
          service_box(770, 292, "Servers or\nCluster", w=170, h=64)]
    P.append(tools_box(460, 408, ["Push needs deploy credentials in the CI tool; pull keeps them inside the cluster."], title="Key Difference"))
    return wrap_svg("\n".join(P), w, h, title="Diagram A1: Push vs Pull Deployment"), w, h

def chooser():
    w, h = 920, 460
    P = [tier_box(24, 52, 872, 390, ""), service_box(190, 190, "Where does your\napp run?", w=230, h=92)]
    rows = [("Kubernetes", "Argo CD or Flux", "arrow_blue"), ("A few VMs or one server", "CI deploy job or Ansible", "arrow_green"),
            ("One cloud's managed services", "That cloud's deploy service", "arrow_purple"), ("Static site or small app", "The host's built-in deploy", "arrow_slate")]
    for i, (why, tool, col) in enumerate(rows):
        y = 108 + i * 62
        P += [arrow(310, 190, 515, y, "", COLORS[col]), service_box(700, y, f"{why}\n{tool}", w=330, h=54)]
    P.append(tools_box(460, 385, ["Choose the strategy first, then the tool that can carry it out."], title="Rule of thumb"))
    return wrap_svg("\n".join(P), w, h, title="Diagram A2: How to Choose a Deployment Tool"), w, h

DIAGS = [("cd03_n1.png", pushpull), ("cd03_n2.png", chooser)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True)
        for f, fn in DIAGS:
            svg, w, h = fn()
            pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            await pg.set_content(f"<html><body style='margin:0;background:#fff;'>{svg}</body></html>")
            await pg.locator("svg").screenshot(path=str(OUT_DIR / f)); await pg.close()
            trim(OUT_DIR / f)
        await b.close()
    print("rendered")
asyncio.run(main())
