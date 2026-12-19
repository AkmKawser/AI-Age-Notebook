"""Alex Xu style diagrams for Project 2 (TinyLink, a URL shortener and paste service). Output: p2_*.png"""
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


def fig_p2_01_flow():
    w, h = 900, 560
    parts = [T(450, 34, "TinyLink has two paths: create a link (rare) and follow a link (constant)", 17, 700, SLATE)]
    parts.append(user_box(80, 200, show_browser=True, show_mobile=False, label="Visitor"))
    parts.append(service_box(400, 200, "TinyLink server", w=170, h=60))
    parts.append(db_icon(740, 200, "Links table"))
    parts.append(arrow(135, 185, 313, 185, "", BLUE))
    parts.append(arrow(487, 185, 685, 185, "", BLUE))
    parts.append(arrow(313, 220, 135, 220, "", GREEN))
    parts.append(arrow(685, 220, 487, 220, "", GREEN))
    parts += [
        pill(225, 98, 400, "1. Create: POST /links with the long URL", LBL, BLUE),
        pill(225, 300, 400, "2. Follow: GET /aZ3k9Q gets a redirect", LGR, GREEN),
        T(450, 370, "The server finds the long URL for the short key and answers: go there (HTTP 301 or 302)", 14, 400, SLATE),
        pill(450, 430, 800, "One write for about one hundred reads, so the design is a read machine", YEL, YST),
        T(450, 510, "Everything in Project 2 follows from this one imbalance", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_p2_02_numbers():
    w, h = 900, 560
    parts = [T(450, 34, "From users to hardware: the estimate chain (illustrative)", 17, 700, SLATE)]
    row1 = [("100 million", "new links per month", LBL, BLUE), ("about 40", "writes per second", LBL, BLUE),
            ("about 4,000", "reads per second (x100)", LGR, GREEN), ("about 12,000", "reads per second at peak (x3)", LGR, GREEN)]
    for i, (a, b, fill, stroke) in enumerate(row1):
        x = 120 + i * 220
        parts.append(f'<rect x="{x - 95}" y="90" width="190" height="100" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 135, a, 18, 700, SLATE))
        parts.append(T(x, 165, b, 12, 400, SLATE))
        if i < 3:
            parts.append(arrow(x + 97, 140, x + 123, 140, "", BLUE))
    row2 = [("6 billion", "links in 5 years", YEL, YST), ("500 bytes", "per record", YEL, YST),
            ("about 3 TB", "of data in all", YEL, YST), ("about 33 GB", "hot set for the cache", LRD, RED)]
    for i, (a, b, fill, stroke) in enumerate(row2):
        x = 120 + i * 220
        parts.append(f'<rect x="{x - 95}" y="260" width="190" height="100" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 305, a, 18, 700, SLATE))
        parts.append(T(x, 335, b, 12, 400, SLATE))
        if i < 3:
            parts.append(arrow(x + 97, 310, x + 123, 310, "", PURPLE))
    parts += [
        pill(450, 420, 800, "12,000 reads a second is a lot for one database, but easy for a cache", LBL, BLUE),
        pill(450, 470, 800, "3 TB fits on one large disk, so storage is not the hard part", LGR, GREEN),
        T(450, 530, "Estimate first, then choose: the numbers decide the design", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_p2_03_roadmap():
    w, h = 900, 560
    parts = [T(450, 34, "Project 2 roadmap: five steps, each answers one new question", 17, 700, SLATE)]
    steps = [("Step 1", "The key", "How do we make\na short unique key?", LBL, BLUE),
             ("Step 2", "The read path", "How do we serve\n12,000 reads a second?", LGR, GREEN),
             ("Step 3", "Time and abuse", "Expiry, deletion,\nspam, rate limits", YEL, YST),
             ("Step 4", "Counting clicks", "Analytics without\nslowing the redirect", "#EDE9FE", PURPLE),
             ("Step 5", "Ship and prove", "Load test, deploy,\ncost, final review", LRD, RED)]
    for i, (a, b, c, fill, stroke) in enumerate(steps):
        x = 90 + i * 180
        parts.append(f'<rect x="{x - 80}" y="110" width="160" height="200" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 145, a, 14, 400, MUTED))
        parts.append(T(x, 175, b, 17, 700, SLATE))
        for j, line in enumerate(c.split("\n")):
            parts.append(T(x, 225 + j * 22, line, 13, 400, SLATE))
        if i < 4:
            parts.append(arrow(x + 82, 210, x + 98, 210, "", BLUE))
    parts += [
        pill(450, 370, 820, "FoodTown basics are reused: load balancer, cache, replicas, CI/CD. Only the difference is written out", LBL, BLUE),
        pill(450, 420, 820, "New here: key generation, redirect semantics, expiry, click counting", LGR, GREEN),
        T(450, 500, "A topic is taught in full once, in its home project, and later projects show only the difference", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p2_01_flow.png", fig_p2_01_flow()),
             ("p2_02_numbers.png", fig_p2_02_numbers()),
             ("p2_03_roadmap.png", fig_p2_03_roadmap())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
