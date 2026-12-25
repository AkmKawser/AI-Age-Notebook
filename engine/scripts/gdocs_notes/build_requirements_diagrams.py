"""Render 10 bespoke Alex Xu style conceptual diagrams for:
  0.1 System Requirements & SLA Thinking (req01_01..10.png)
"""

import asyncio
import subprocess
import sys
from pathlib import Path

SYS_SCRIPTS = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts")
if str(SYS_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SYS_SCRIPTS))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    elbow_arrow,
    load_balancer_icon,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    tools_box,
    user_box,
    wrap_svg,
)
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

OUT_DIR = SYS_SCRIPTS / "cache" / "alex_xu_diagrams"


def chain3(title: str, n1: tuple, n2: tuple, n3: tuple, a1: str, a2: str, foot: str) -> tuple[str, int, int]:
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        service_box(165, 165, f"{n1[0]}\n{n1[1]}", w=210, h=64),
        arrow(275, 165, 355, 165, a1, COLORS["arrow_blue"]),
        service_box(460, 165, f"{n2[0]}\n{n2[1]}", w=210, h=64),
        arrow(570, 165, 650, 165, a2, COLORS["arrow_green"]),
        service_box(755, 165, f"{n3[0]}\n{n3[1]}", w=210, h=64),
        tools_box(460, 282, [foot], title="Key Takeaway"),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def two_box_compare(title: str, lt: str, l1: str, l2: str, rt: str, r1: str, r2: str, lfoot: str = "Ambiguity / Rework", rfoot: str = "Clear & Testable") -> tuple[str, int, int]:
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 412, 286, ""),
        tier_box(484, 52, 412, 286, ""),
        tools_box(230, 168, [l1, l2], title=lt),
        arrow(438, 195, 482, 195, "vs", COLORS["arrow_slate"]),
        tools_box(690, 168, [r1, r2], title=rt),
        service_box(230, 280, lfoot, w=240, h=46, stroke=COLORS["arrow_red"]),
        service_box(690, 280, rfoot, w=240, h=46, stroke=COLORS["arrow_green"]),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def flow4_icons(title: str, u_lbl: str, s1: str, s2: str, s3: str, a1: str, a2: str, a3: str, foot: str) -> tuple[str, int, int]:
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        user_box(130, 168, show_browser=False, show_mobile=True, label=u_lbl),
        arrow(225, 168, 305, 168, a1, COLORS["arrow_blue"]),
        server_icon(370, 168, s1),
        arrow(430, 168, 520, 168, a2, COLORS["arrow_green"]),
        load_balancer_icon(585, 168, s2),
        arrow(645, 168, 735, 168, a3, COLORS["arrow_purple"]),
        server_cluster_icon(800, 168, s3),
        tools_box(460, 284, [foot], title="Flow Rule"),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def loop_diagram(title: str, b1: str, b2: str, b3: str, b4: str, ret_lbl: str) -> tuple[str, int, int]:
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 872, 304, ""),
        service_box(135, 155, b1, w=175, h=58),
        arrow(228, 155, 290, 155, "1", COLORS["arrow_blue"]),
        service_box(375, 155, b2, w=175, h=58),
        arrow(468, 155, 530, 155, "2", COLORS["arrow_green"]),
        service_box(615, 155, b3, w=175, h=58),
        arrow(708, 155, 760, 155, "3", COLORS["arrow_purple"]),
        service_box(820, 155, b4, w=120, h=58),
        elbow_arrow([(615, 190), (615, 286), (135, 286), (135, 190)], "", COLORS["arrow_red"], dashed=True),
        f'<text x="375" y="274" text-anchor="middle" font-family=\'-apple-system, "Segoe UI", Helvetica, Arial, sans-serif\' font-size="13" font-weight="700" fill="{COLORS["arrow_red"]}">{ret_lbl}</text>',
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


def gate_funnel(title: str, g1: str, f1: str, g2: str, f2: str, ok_lbl: str) -> tuple[str, int, int]:
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 872, 304, ""),
        user_box(125, 148, show_browser=False, show_mobile=True, label="Draft Spec"),
        arrow(215, 148, 300, 148, "1", COLORS["arrow_blue"]),
        load_balancer_icon(365, 148, g1),
        arrow(365, 200, 365, 272, f1, COLORS["arrow_red"], error_x=True, label_dx=72, label_dy=0),
        tools_box(365, 314, [f1], title="Block 1"),
        arrow(430, 148, 535, 148, "pass", COLORS["arrow_green"]),
        server_icon(600, 148, g2),
        arrow(600, 200, 600, 272, f2, COLORS["arrow_red"], error_x=True, label_dx=72, label_dy=0),
        tools_box(600, 314, [f2], title="Block 2"),
        arrow(665, 148, 755, 148, "safe", COLORS["arrow_green"]),
        server_cluster_icon(820, 148, ok_lbl),
    ]
    return wrap_svg("\n".join(parts), w, h, title=title), w, h


NOTES_DIAGS = [
    ("req01_01.png", lambda: chain3("Diagram 1: From Vague Idea to Production System Requirements", ("1. Business Goal", "Solve user problem"), ("2. Taxonomy", "FR · NFR · Constraints"), ("3. Signed Spec", "QPS · SLA · Tests"), "elicit", "quantify", "Clear specs turn messy wishes into buildable engineering contracts")),
    ("req01_02.png", lambda: chain3("Diagram 2: System Requirements Taxonomy (3 Core Buckets)", ("FR (What)", "Features & workflows"), ("NFR (How Well)", "Speed · Scale · SLA"), ("Constraints (Limits)", "GDPR · Budget · Cloud"), "FR→NFR", "NFR→Limit", "Never mix features, quality targets, and hard limits in one flat list")),
    ("req01_03.png", lambda: flow4_icons("Diagram 3: E-Commerce Checkout FR Flow", "Shopper", "FR-1 Cart->Order", "FR-2 Hold 15m", "FR-3 Async Mail", "1. pay", "2. reserve", "3. event", "Each FR defines pre-condition, deterministic state change, and failure path")),
    ("req01_04.png", lambda: two_box_compare("Diagram 4: Ad-Hoc Guessing vs. Structured Requirements", "NO REQUIREMENTS", "Developers invent conflicting features", "Surprise outages & scope creep", "STRUCTURED SPEC", "Explicit In-Scope & Out-of-Scope", "Measurable p99, SLA & durability goals", "Costly Late Rework", "Predictable Architecture")),
    ("req01_05.png", lambda: chain3("Diagram 5: Real-Life Analogy — Building Blueprint Before Bricks", ("Client Brief", "Rooms & Budget"), ("Architect Blueprint", "FR + NFR Spec"), ("Construction", "Code & Cloud"), "clarify", "approve", "Fixing a wall on paper costs $10; fixing it in concrete costs $100,000")),
    ("req01_06.png", lambda: flow4_icons("Diagram 6: The 5-Step Requirements Elicitation Pipeline", "Stakeholder", "1-2 Scope & FR", "3 Capacity Math", "4-5 NFR & Gherkin", "clarify", "size", "verify", "Every step translates human goals into testable system invariants")),
    ("req01_07.png", lambda: two_box_compare("Diagram 7: HLD Requirements vs. LLD Requirements", "HLD (MACRO)", "DAU, QPS, BW, 5-yr Storage, IOPS", "HTTP/2, gRPC, Brokers, DR, CAP", "LLD (MICRO)", "Method signatures, DTOs, DI, SOLID", "Thread safety, locks, GC & memory", "Distributed Topology", "In-Process Design")),
    ("req01_08.png", lambda: chain3("Diagram 8: BRD -> PRD -> SRS -> RFC -> ADR Document Chain", ("BRD / PRD", "Why & What (Product)"), ("SRS / RFC", "How (Peer Review)"), ("ADR Log", "Why X over Y"), "align", "record", "ADRs preserve decision trade-offs long after original authors leave")),
    ("req01_09.png", lambda: gate_funnel("Diagram 9: Requirement Review & Acceptance Criteria Gates", "Ambiguity Gate", "No Out-of-Scope", "Gherkin / SLA Gate", "Unmeasurable NFR", "Approved RFC")),
    ("req01_10.png", lambda: loop_diagram("Diagram 10: Traceability Matrix (RTM) & Anti-Drift Loop", "FR / NFR ID", "RFC / UML", "API / Code", "Test / SLO", "Track every requirement to tests & SLOs to stop scope creep & drift")),
]


async def render_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for fname, fn in NOTES_DIAGS:
            svg, w, h = fn()
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            await page.set_content(f"<html><body style='margin:0;background:#fff;'>{svg}</body></html>")
            await page.locator("svg").screenshot(path=str(OUT_DIR / fname))
            trim(OUT_DIR / fname)
            await page.close()
        await browser.close()
    print(f"Rendered {len(NOTES_DIAGS)} diagrams into {OUT_DIR}", flush=True)


if __name__ == "__main__":
    asyncio.run(render_all())
    subprocess.run("git add engine/scripts/cache/alex_xu_diagrams/req01_*.png", shell=True, check=True)
    subprocess.run('git commit -m "Render 10 Alex Xu diagrams for 0.1 System Requirements & SLA Thinking"', shell=True)
    subprocess.run("git push origin main", shell=True)
    print("[Done] Pushed all 10 System Requirements diagrams!")
