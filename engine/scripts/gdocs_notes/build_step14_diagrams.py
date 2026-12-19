"""Alex Xu style diagrams for Step 14 (cost and final review). Output: sbs_64..68 PNG."""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import (db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs,
                              service_box)

RED = "#DC2626"
YEL = "#FEF9C3"
YST = "#CA8A04"
LBL = "#DBEAFE"
LGR = "#DCFCE7"
LRD = "#FEE2E2"


def fig_64_bill():
    w, h = 900, 560
    parts = [T(450, 34, "Where the FoodTown cloud bill goes (illustrative, per month)", 17, 700, SLATE)]
    rows = [("Compute (servers, containers)", 38, BLUE),
            ("Database and storage", 22, PURPLE),
            ("Data transfer out (egress)", 14, RED),
            ("Logs, metrics and traces", 12, YST),
            ("CDN and other services", 9, GREEN),
            ("Staging and test", 5, MUTED)]
    y = 100
    for name, pct, col in rows:
        parts.append(T(40, y + 24, name, 14, 700, SLATE).replace('text-anchor="middle"', 'text-anchor="start"'))
        width = pct * 11
        parts.append(f'<rect x="330" y="{y}" width="{width}" height="40" rx="6" fill="{col}" opacity="0.85"/>')
        parts.append(T(330 + width + 34, y + 26, f"{pct}%", 14, 700, SLATE))
        y += 62
    parts += [
        pill(450, 490, 800, "Four items make up three quarters of the bill: look at them first", LBL, BLUE),
        T(450, 540, "You cannot lower what you cannot see: tag every resource with an owner", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_65_pricing():
    w, h = 900, 560
    parts = [T(450, 34, "Three ways to pay for the same server", 17, 700, SLATE)]
    cols = [(160, "On-demand", "Pay by the second.\nNo promise.", "100% price", LGR, GREEN, "Spikes, new and unknown load"),
            (450, "Commitment", "Promise 1 or 3 years\nof steady use.", "about 60 to 70%", LBL, BLUE, "The steady base load"),
            (740, "Spot (spare)", "Cheap spare capacity.\nCan be taken back.", "about 20 to 40%", YEL, YST, "Workers that can be restarted")]
    for x, name, desc, price, fill, stroke, use in cols:
        parts.append(f'<rect x="{x - 130}" y="80" width="260" height="330" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 118, name, 17, 700, SLATE))
        for i, line in enumerate(desc.split("\n")):
            parts.append(T(x, 160 + i * 22, line, 14, 400, SLATE))
        parts.append(T(x, 240, "Price", 13, 400, MUTED))
        parts.append(T(x, 268, price, 18, 700, stroke))
        parts.append(T(x, 320, "Best for", 13, 400, MUTED))
        for i, line in enumerate(use.split(", ")):
            parts.append(T(x, 346 + i * 22, line, 14, 700, SLATE))
    parts += [
        pill(450, 455, 800, "Mix them: commitment for the base, on-demand for the peak, spot for the workers", LGR, GREEN),
        T(450, 520, "Prices are illustrative: always check the provider price list", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_66_rightsize():
    w, h = 900, 560
    parts = [T(450, 34, "Right-sizing: pay for the load you have, not the peak you fear", 17, 700, SLATE)]
    # axes
    parts.append(f'<line x1="90" y1="400" x2="840" y2="400" stroke="{SLATE}" stroke-width="2"/>')
    parts.append(f'<line x1="90" y1="400" x2="90" y2="80" stroke="{SLATE}" stroke-width="2"/>')
    parts.append(T(465, 440, "Hours of the day", 13, 400, MUTED))
    parts.append(T(48, 240, "Load", 13, 400, MUTED))
    # fixed capacity
    parts.append(f'<line x1="90" y1="110" x2="840" y2="110" stroke="{RED}" stroke-width="3" stroke-dasharray="8 6"/>')
    parts.append(T(700, 98, "Fixed capacity for the peak (waste in the gap)", 13, 700, RED))
    # load curve
    pts = "90,380 190,360 290,330 390,200 490,170 590,260 690,180 760,230 840,350"
    parts.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="4"/>')
    # autoscaled steps
    steps = "90,360 240,360 240,320 340,320 340,190 540,190 540,250 640,250 640,170 740,170 740,220 790,220 790,340 840,340"
    parts.append(f'<polyline points="{steps}" fill="none" stroke="{GREEN}" stroke-width="4"/>')
    parts.append(T(250, 300, "Autoscaled capacity", 13, 700, GREEN))
    parts.append(T(560, 296, "Real load", 13, 700, BLUE))
    parts += [
        pill(225, 480, 400, "Measure real use for two weeks first", LBL, BLUE),
        pill(675, 480, 400, "Scale down at night. Cut idle servers", LGR, GREEN),
        T(450, 540, "Right-size, then commit: never commit to capacity you have not measured", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_67_finops():
    w, h = 900, 560
    parts = [T(450, 34, "FinOps: a loop that every team runs, not a one-time clean-up", 17, 700, SLATE)]
    boxes = [(450, 120, "1. Inform\ntag, report, show the cost\nof each team and service", LBL, BLUE),
             (730, 290, "2. Optimize\nright-size, commit, delete idle,\nmove cold data", LGR, GREEN),
             (450, 460, "3. Operate\nbudgets, alerts, unit cost\nin every review", YEL, YST),
             (170, 290, "Culture\nengineering, finance and\nproduct decide together", "#EDE9FE", PURPLE)]
    for x, y, txt, fill, stroke in boxes:
        parts.append(f'<rect x="{x - 150}" y="{y - 52}" width="300" height="104" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        for i, line in enumerate(txt.split("\n")):
            parts.append(T(x, y - 22 + i * 24, line, 15 if i == 0 else 13, 700 if i == 0 else 400, SLATE))
    parts += [arrow(560, 172, 640, 238, "", BLUE), arrow(680, 342, 560, 408, "", BLUE),
              arrow(340, 408, 260, 342, "", BLUE), arrow(240, 238, 340, 172, "", BLUE)]
    parts.append(T(450, 298, "Unit cost:", 15, 700, SLATE))
    parts.append(T(450, 322, "cost per order", 15, 700, GREEN))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_68_final():
    w, h = 900, 560
    parts = [T(450, 30, "FoodTown at the end of Step 14: what each step added", 17, 700, SLATE)]
    parts.append(user_box(60, 150, show_browser=False, show_mobile=True, label="Customers"))
    parts.append(service_box(190, 150, "DNS + CDN", w=110, h=50))
    parts.append(service_box(330, 150, "Load balancer\n+ WAF", w=130, h=56))
    parts.append(arrow(115, 150, 135, 150, "", BLUE))
    parts.append(arrow(245, 150, 265, 150, "", BLUE))
    parts.append(f'<rect x="420" y="70" width="300" height="250" rx="14" fill="#F0FDFA" stroke="#0F766E" stroke-width="3"/>')
    parts.append(T(570, 94, "Kubernetes cluster (3 zones)", 14, 700, SLATE))
    for i, n in enumerate(["Order", "Menu", "Payment", "Tracking"]):
        x = 480 + (i % 2) * 120
        y = 140 + (i // 2) * 70
        parts.append(service_box(x + 15, y, n, w=95, h=44))
    parts.append(service_box(570, 285, "Queue + workers", w=150, h=40))
    parts.append(arrow(395, 150, 418, 150, "", BLUE))
    parts.append(service_box(800, 120, "Cache\n+ search", w=110, h=56))
    parts.append(service_box(800, 215, "Primary DB\n+ replicas", w=110, h=56))
    parts.append(service_box(800, 310, "Object\nstorage", w=110, h=56))
    parts.append(arrow(720, 150, 745, 125, "", PURPLE))
    parts.append(arrow(720, 190, 745, 215, "", PURPLE))
    parts.append(arrow(720, 290, 745, 305, "", PURPLE))
    parts += [
        pill(450, 385, 840, "Second region: same code, warm copy of the data (Step 12)", LBL, BLUE),
        pill(225, 440, 410, "Pipeline, tests, canary, observability (Step 13)", LGR, GREEN),
        pill(675, 440, 410, "Security, payments, hardening (Steps 3 and 11)", LRD, RED),
        pill(450, 495, 840, "Cost tags, budgets and unit cost watch every box above (Step 14)", YEL, YST),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_64_bill.png", fig_64_bill()),
             ("sbs_65_pricing.png", fig_65_pricing()),
             ("sbs_66_rightsize.png", fig_66_rightsize()),
             ("sbs_67_finops.png", fig_67_finops()),
             ("sbs_68_final.png", fig_68_final())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
