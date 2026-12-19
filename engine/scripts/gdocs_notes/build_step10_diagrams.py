"""Alex Xu style diagrams for Step 10 (real-time tracking). Output: cache/alex_xu_diagrams/sbs_47..50 PNG."""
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


def fig_47_poll_vs_push():
    w, h = 900, 560
    parts = [
        T(225, 34, "Polling: the phone keeps asking", 16, 700, "#B91C1C"),
        T(675, 34, "Push: the server tells the phone", 16, 700, GREEN),
        '<line x1="450" y1="20" x2="450" y2="540" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        user_box(70, 160, show_browser=False, show_mobile=True, label="Phone"),
        service_box(350, 160, "Server", w=130, h=60),
        arrow(125, 145, 283, 145, "Any news?", BLUE, step=1, label_dy=-16),
        arrow(283, 180, 125, 180, "No", RED, label_dy=24),
        pill(225, 270, 360, "Asks every 2 seconds, answer is mostly no", LRD, RED),
        pill(225, 325, 360, "1,000,000 phones = 500,000 requests per s", LRD, RED),
        pill(225, 380, 360, "Position is up to 2 s old", LRD, RED),
        user_box(520, 160, show_browser=False, show_mobile=True, label="Phone"),
        service_box(800, 160, "Server", w=130, h=60),
        arrow(575, 145, 733, 145, "Open once", BLUE, step=1, label_dy=-16),
        arrow(733, 180, 575, 180, "Move: 23.81, 90.41", GREEN, label_dy=24),
        pill(675, 270, 360, "One open connection, server speaks first", LGR, GREEN),
        pill(675, 325, 360, "Only real changes cross the network", LGR, GREEN),
        pill(675, 380, 360, "Position arrives within a moment", LGR, GREEN),
        pill(450, 450, 800, "WebSocket is the usual choice. SSE is simpler when only the server talks.", YEL, YST),
        T(450, 548, "Real-time means the server pushes, instead of the phone pulling", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_48_location_pipeline():
    w, h = 900, 560
    parts = [
        T(450, 34, "Courier location: from the courier phone to the customer screen", 17, 700, SLATE),
        user_box(70, 150, show_browser=False, show_mobile=True, label="Courier"),
        service_box(300, 150, "Location API", w=150, h=60),
        service_box(530, 150, "Queue", w=110, h=60),
        service_box(760, 150, "Tracker", w=120, h=60),
        arrow(125, 150, 225, 150, "Every 5 s", BLUE, step=1, label_dy=-18),
        arrow(375, 150, 475, 150, "", BLUE, step=2),
        arrow(585, 150, 700, 150, "", BLUE, step=3),
        db_icon(760, 330, "Redis: latest"),
        arrow(760, 185, 760, 285, "Save newest", PURPLE, step=4, label_dy=-6),
        service_box(520, 330, "Push gateway", w=150, h=60),
        arrow(700, 330, 600, 330, "Publish", PURPLE, step=5, label_dy=-18),
        user_box(180, 330, show_browser=False, show_mobile=True, label="Customer"),
        arrow(445, 330, 235, 330, "Position + ETA", GREEN, step=6, label_dy=-18),
        pill(225, 450, 340, "Only the newest point is kept in Redis", LGR, GREEN),
        pill(675, 450, 360, "History goes on to cheap storage later", LBL, BLUE),
        T(450, 530, "A queue and a small fast store keep a flood of points under control", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_49_ws_scaling():
    w, h = 900, 560
    parts = [
        T(450, 34, "Scaling live connections: many gateways, one message bus", 17, 700, SLATE),
        user_box(70, 130, show_browser=False, show_mobile=True, label="Customer A"),
        user_box(70, 270, show_browser=False, show_mobile=True, label="Customer B"),
        user_box(70, 410, show_browser=False, show_mobile=True, label="Customer C"),
        service_box(330, 270, "Load balancer", w=150, h=60),
        service_box(600, 130, "Gateway 1", w=140, h=56),
        service_box(600, 270, "Gateway 2", w=140, h=56),
        service_box(600, 410, "Gateway 3", w=140, h=56),
        arrow(125, 130, 255, 250, "", BLUE, step=1),
        arrow(125, 270, 255, 270, "", BLUE, step=1),
        arrow(125, 410, 255, 290, "", BLUE, step=1),
        arrow(405, 255, 530, 140, "", BLUE, step=2),
        arrow(405, 270, 530, 270, "", BLUE, step=2),
        arrow(405, 285, 530, 400, "", BLUE, step=2),
        service_box(830, 270, "Pub/Sub", w=110, h=60),
        arrow(672, 140, 775, 250, "", PURPLE, dashed=True),
        arrow(672, 270, 775, 270, "", PURPLE, dashed=True),
        arrow(672, 400, 775, 290, "", PURPLE, dashed=True),
        pill(330, 480, 340, "Each phone stays on one gateway", LBL, BLUE),
        pill(720, 480, 300, "Order id = channel name", YEL, YST),
        pill(330, 75, 340, "About 50,000 connections per gateway", LGR, GREEN),
        T(450, 548, "Add gateways to hold more phones. Pub/Sub tells the right one", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_50_geo_cells():
    w, h = 900, 560
    parts = [
        T(450, 34, "Find nearby couriers by map cell, not by checking every courier", 17, 700, SLATE),
    ]
    x0, y0, cs = 90, 90, 100
    for r in range(4):
        for c in range(4):
            f = LGR if (r, c) in ((1, 1), (1, 2), (2, 1), (2, 2)) else "#F8FAFC"
            parts.append(f'<rect x="{x0 + c * cs}" y="{y0 + r * cs}" width="{cs}" height="{cs}" fill="{f}" stroke="#94A3B8" stroke-width="2"/>')
    pts = [(1, 1, 40, 60), (1, 2, 30, 30), (2, 2, 60, 50), (0, 3, 50, 50), (3, 0, 40, 40), (2, 1, 25, 75)]
    for r, c, dx, dy in pts:
        parts.append(f'<circle cx="{x0 + c * cs + dx}" cy="{y0 + r * cs + dy}" r="9" fill="{BLUE}"/>')
    parts += [
        f'<circle cx="{x0 + 2 * cs}" cy="{y0 + 2 * cs}" r="13" fill="{RED}"/>',
        T(x0 + 2 * cs, y0 + 2 * cs + 34, "Restaurant", 13, 700, RED),
        pill(670, 110, 360, "Cell id: a short code for each square", LBL, BLUE),
        pill(670, 165, 360, "Courier moves: update his cell id", LBL, BLUE),
        pill(670, 220, 360, "Search: read this cell and its 8 neighbours", LGR, GREEN),
        pill(670, 275, 360, "Checks about 5 couriers, not 100,000", LGR, GREEN),
        pill(670, 330, 360, "Tools: geohash, Redis GEO, H3", YEL, YST),
        pill(670, 385, 360, "Smaller cell = finer, but more cells to read", "#EDE9FE", PURPLE),
        T(450, 548, "A map grid turns where-is-everyone into read-a-few-cells", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_47_poll_vs_push.png", fig_47_poll_vs_push()),
             ("sbs_48_location_pipeline.png", fig_48_location_pipeline()),
             ("sbs_49_ws_scaling.png", fig_49_ws_scaling()),
             ("sbs_50_geo_cells.png", fig_50_geo_cells())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
