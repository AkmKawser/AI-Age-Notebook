"""Alex Xu style diagrams for Step 12 (when things fail). Output: sbs_55..58 PNG."""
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


def fig_55_zones():
    w, h = 900, 560
    parts = [
        T(450, 34, "One region, three zones: a zone can fail and the app stays up", 17, 700, SLATE),
        user_box(70, 120, show_browser=False, show_mobile=True, label="Customers"),
        service_box(330, 120, "Load balancer", w=170, h=60),
        arrow(125, 120, 240, 120, "", BLUE),
    ]
    xs = [150, 450, 750]
    names = ["Zone A", "Zone B", "Zone C"]
    for x, n in zip(xs, names):
        dead = n == "Zone C"
        stroke = RED if dead else "#0F766E"
        fill = LRD if dead else "#F0FDFA"
        parts.append(f'<rect x="{x-130}" y="230" width="260" height="210" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3" stroke-dasharray="{"10 6" if dead else "0"}"/>')
        parts.append(T(x, 258, n + (" (down)" if dead else ""), 15, 700, RED if dead else SLATE))
        parts.append(service_box(x, 320, "App servers", w=160, h=50))
        parts.append(db_icon(x, 400, "Primary" if n == "Zone A" else "Replica"))
        if not dead:
            parts.append(arrow(x, 180 if n == "Zone B" else 180, x, 290, "", BLUE) if n == "Zone B" else "")
    parts += [
        arrow(240, 150, 150, 290, "", BLUE),
        arrow(420, 150, 750, 290, "stops", RED, dashed=True, label_dy=-6),
        pill(450, 490, 700, "Health checks drop Zone C. Zones A and B take its traffic. A replica is promoted if needed.", LGR, GREEN),
        T(450, 548, "Each zone has its own power, cooling and network", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_56_rpo_rto():
    w, h = 900, 560
    parts = [
        T(450, 34, "RPO and RTO: how much data we may lose, and how long we may be down", 17, 700, SLATE),
        '<line x1="80" y1="250" x2="830" y2="250" stroke="#64748B" stroke-width="4"/>',
        '<polygon points="830,240 850,250 830,260" fill="#64748B"/>',
        T(450, 290, "time", 13, 400, MUTED),
    ]
    # events
    ev = [(150, "Last backup", BLUE), (400, "Failure", RED), (700, "Service back", GREEN)]
    for x, lab, col in ev:
        parts.append(f'<circle cx="{x}" cy="250" r="14" fill="{col}"/>')
        parts.append(T(x, 215, lab, 15, 700, col))
    parts += [
        '<line x1="150" y1="320" x2="400" y2="320" stroke="#F59E0B" stroke-width="5"/>',
        pill(275, 360, 250, "RPO: data written here is lost", YEL, YST),
        '<line x1="400" y1="320" x2="700" y2="320" stroke="#DC2626" stroke-width="5"/>',
        pill(550, 360, 280, "RTO: time the service is down", LRD, RED),
        pill(225, 450, 340, "RPO 5 min: copy data every 5 minutes", LBL, BLUE),
        pill(675, 450, 340, "RTO 15 min: switch to a standby in 15", LGR, GREEN),
        T(450, 535, "Smaller numbers cost more money: pick them from what a lost minute costs", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_57_regions():
    w, h = 900, 560
    parts = [
        T(450, 34, "Two regions: GeoDNS sends users to the nearest healthy one", 17, 700, SLATE),
        user_box(100, 140, show_browser=False, show_mobile=True, label="Asia users"),
        user_box(800, 140, show_browser=False, show_mobile=True, label="EU users"),
        service_box(450, 120, "GeoDNS + health checks", w=220, h=60),
        arrow(155, 130, 340, 130, "", BLUE),
        arrow(745, 130, 560, 130, "", BLUE),
        '<rect x="40" y="250" width="360" height="190" rx="14" fill="#F0FDFA" stroke="#0F766E" stroke-width="3"/>',
        T(220, 278, "Region 1 (Asia)", 15, 700, SLATE),
        service_box(220, 330, "App + cache", w=170, h=50),
        db_icon(220, 405, "Primary DB"),
        '<rect x="500" y="250" width="360" height="190" rx="14" fill="#F0FDFA" stroke="#0F766E" stroke-width="3"/>',
        T(680, 278, "Region 2 (EU)", 15, 700, SLATE),
        service_box(680, 330, "App + cache", w=170, h=50),
        db_icon(680, 405, "Replica DB"),
        arrow(220, 150, 220, 300, "", BLUE),
        arrow(680, 150, 680, 300, "", BLUE),
        arrow(300, 410, 590, 410, "async copy", PURPLE, label_dy=-14),
        pill(450, 485, 760, "If Region 1 fails: DNS stops sending traffic there and the replica in Region 2 is promoted", LGR, GREEN),
        T(450, 540, "Some recent writes may be lost: that gap is the RPO", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_58_cells():
    w, h = 900, 560
    parts = [
        T(450, 34, "Cells: split customers into groups so one failure hits only one group", 17, 700, SLATE),
        service_box(450, 110, "Cell router (by customer id)", w=250, h=56),
    ]
    xs = [150, 450, 750]
    for x, n in zip(xs, ["Cell 1", "Cell 2", "Cell 3"]):
        dead = n == "Cell 3"
        stroke = RED if dead else "#0F766E"
        fill = LRD if dead else "#F0FDFA"
        parts.append(f'<rect x="{x-115}" y="220" width="230" height="200" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3" stroke-dasharray="{"10 6" if dead else "0"}"/>')
        parts.append(T(x, 248, n + (" (failing)" if dead else ""), 15, 700, RED if dead else SLATE))
        parts.append(service_box(x, 300, "App servers", w=150, h=48))
        parts.append(db_icon(x, 375, "Own DB"))
        parts.append(arrow(x, 140, x, 270, "", RED if dead else BLUE, dashed=dead))
    parts += [
        pill(225, 470, 340, "Customers in Cells 1 and 2: unaffected", LGR, GREEN),
        pill(675, 470, 340, "Customers in Cell 3: one third affected", LRD, RED),
        T(450, 538, "Blast radius = how much one failure can hurt. Cells keep it small", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_55_zones.png", fig_55_zones()),
             ("sbs_56_rpo_rto.png", fig_56_rpo_rto()),
             ("sbs_57_regions.png", fig_57_regions()),
             ("sbs_58_cells.png", fig_58_cells())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
