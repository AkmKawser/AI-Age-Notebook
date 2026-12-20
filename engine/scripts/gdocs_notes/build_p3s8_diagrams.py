"""Alex Xu style diagrams for Project 3, Step 8 (ship and prove). Output: p3s8_*.png"""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import (db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs,
                              service_box)

RED = "#DC2626"
ORG = "#EA580C"
YEL = "#FEF9C3"
YST = "#CA8A04"
LBL = "#DBEAFE"
LGR = "#DCFCE7"
LRD = "#FEE2E2"
LPU = "#EDE9FE"
LOR = "#FFEDD5"


def box(x, y, w, h, fill, stroke, lines):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="3"/>']
    n = len(lines)
    top = y + h / 2 - (n - 1) * 11 + 5
    for i, (txt, size, wt) in enumerate(lines):
        out.append(T(x + w / 2, top + i * 22, txt, size, wt, SLATE))
    return "\n".join(out)


def fig_01_loadtest():
    w, h = 900, 680
    parts = [T(450, 34, "A skewed load test: copy the real shape of traffic, then add the worst day", 17, 700, SLATE)]
    ph = [("1  Warm up", "10 min", "caches fill", LBL, BLUE),
          ("2  Steady", "30 min", "1,200 opens/s", LGR, GREEN),
          ("3  Peak", "20 min", "3,500 opens/s", YEL, YST),
          ("4  Celebrity", "5 min", "20M followers post", LOR, ORG),
          ("5  Kill a shard", "10 min", "lose 1 of 16", LRD, RED)]
    xs = [20, 197, 374, 551, 728]
    for x, (a, b, c, f, s) in zip(xs, ph):
        parts.append(box(x, 80, 160, 105, f, s, [(a, 13, 700), (b, 12, 400), (c, 12, 400)]))
    for x in (182, 359, 536, 713):
        parts.append(arrow(x, 132, x + 13, 132, "", SLATE))
    parts.append(pill(450, 235, 840, "Skew on purpose: 1% of authors get 50% of the reads, and 8,000 celebrity accounts post", YEL, YST))
    parts.append(T(450, 290, "The test passes only if every line below stays inside its limit", 14, 700, SLATE))
    gates = [("Feed open p99", "under 300 ms", LGR, GREEN),
             ("Freshness p99", "under 10 s", LGR, GREEN),
             ("Errors", "under 0.1%", LGR, GREEN),
             ("Fan-out lag", "back under 5 s", LGR, GREEN)]
    gx = [25, 241, 457, 673]
    for x, (a, b, f, s) in zip(gx, gates):
        parts.append(box(x, 315, 202, 85, f, s, [(a, 13, 700), (b, 13, 400)]))
    parts.append(pill(450, 450, 840, "Load comes from a separate machine fleet, so the test never competes with the system", LBL, BLUE))
    parts.append(pill(450, 500, 840, "Replay a real day of traffic, with names scrambled, instead of inventing a flat load", YEL, YST))
    parts.append(pill(450, 550, 840, "Stop the test at once if errors pass 2%: a test must not become an outage", LRD, RED))
    parts.append(pill(450, 600, 840, "Write the result down: the same test runs again before every big release", LGR, GREEN))
    return wrap_svg("\n".join(parts), w, h + 30, title=""), w, h + 30


def fig_02_deploy():
    w, h = 900, 700
    parts = [T(450, 34, "Ship in small steps, watch the numbers, and go back with one click", 17, 700, SLATE)]
    st = [("Build", "and unit tests", LBL, BLUE),
          ("Staging", "full copy, smoke test", LBL, BLUE),
          ("Canary 1%", "10 min, watch", YEL, YST),
          ("10%", "30 min, watch", YEL, YST),
          ("50%", "30 min, watch", LOR, ORG),
          ("100%", "keep the old build", LGR, GREEN)]
    xs = [15, 158, 301, 444, 587, 730]
    for x, (a, b, f, s) in zip(xs, st):
        parts.append(box(x, 90, 135, 90, f, s, [(a, 13, 700), (b, 11, 400)]))
    for x in (152, 295, 438, 581, 724):
        parts.append(arrow(x, 135, x + 5, 135, "", SLATE))
    parts.append(box(250, 250, 400, 85, LRD, RED, [("Auto rollback", 14, 700), ("if p99 or errors burn the budget 6 times too fast", 12, 400)]))
    parts.append(arrow(370, 182, 370, 248, "bad numbers", RED, label_dy=-4))
    parts.append(box(25, 400, 270, 90, LPU, PURPLE, [("Feature flag", 14, 700), ("new ranker at 5%, off in 1 s", 12, 400)]))
    parts.append(box(315, 400, 270, 90, LPU, PURPLE, [("Expand, then contract", 14, 700), ("add the column, move, drop later", 12, 400)]))
    parts.append(box(605, 400, 270, 90, LPU, PURPLE, [("Old and new together", 14, 700), ("both builds read the same data", 12, 400)]))
    parts.append(pill(450, 550, 840, "A rollback must never need a data change: that is why migrations go in two steps", YEL, YST))
    parts.append(pill(450, 600, 840, "No deploys in the last hour of the evening peak, and none before a long weekend", LBL, BLUE))
    parts.append(pill(450, 650, 840, "Every deploy is a ticket with a name, a time and a way back", LGR, GREEN))
    return wrap_svg("\n".join(parts), w, h + 30, title=""), w, h + 30


def fig_03_final():
    w, h = 900, 760
    parts = [T(450, 34, "ChirpLine at the end of Project 3: every box is something a step added", 17, 700, SLATE)]
    parts.append(box(25, 80, 160, 70, LBL, BLUE, [("Phones, web", 13, 700), ("Step 1", 12, 400)]))
    parts.append(box(235, 80, 190, 70, LBL, BLUE, [("CDN and gateway", 13, 700), ("Steps 1, 6", 12, 400)]))
    parts.append(box(475, 80, 180, 70, LPU, PURPLE, [("Post service", 13, 700), ("Steps 1, 2", 12, 400)]))
    parts.append(box(705, 80, 170, 70, LPU, PURPLE, [("Feed service", 13, 700), ("Steps 3, 5", 12, 400)]))
    parts.append(arrow(187, 115, 233, 115, "", SLATE))
    parts.append(arrow(427, 115, 473, 115, "", SLATE))
    parts.append(arrow(657, 115, 703, 115, "", SLATE))
    parts.append(box(25, 220, 200, 80, LGR, GREEN, [("Post store", 13, 700), ("sharded, Step 2", 12, 400)]))
    parts.append(box(250, 220, 200, 80, LGR, GREEN, [("Follow graph", 13, 700), ("256 shards, Step 4", 12, 400)]))
    parts.append(box(475, 220, 200, 80, LGR, GREEN, [("Timeline cache", 13, 700), ("800 ids, Step 3", 12, 400)]))
    parts.append(box(700, 220, 175, 80, LGR, GREEN, [("Media store", 13, 700), ("Step 6", 12, 400)]))
    parts.append(arrow(565, 152, 365, 218, "", SLATE))
    parts.append(arrow(790, 152, 790, 218, "", SLATE))
    parts.append(arrow(560, 152, 125, 218, "", SLATE))
    parts.append(box(25, 370, 200, 80, YEL, YST, [("Fan-out queue", 13, 700), ("and outbox, Steps 3, 4", 11, 400)]))
    parts.append(box(250, 370, 200, 80, YEL, YST, [("Workers", 13, 700), ("4 to 16, Step 7", 12, 400)]))
    parts.append(box(475, 370, 200, 80, LOR, ORG, [("Ranker", 13, 700), ("60 ms, Step 5", 12, 400)]))
    parts.append(box(700, 370, 175, 80, LOR, ORG, [("Push queue", 13, 700), ("Step 6", 12, 400)]))
    parts.append(arrow(227, 410, 248, 410, "", SLATE))
    parts.append(box(25, 520, 270, 80, LRD, RED, [("Safety net", 13, 700), ("breaker, DLQ, tombstone, Step 7", 11, 400)]))
    parts.append(box(315, 520, 270, 80, LRD, RED, [("Watching", 13, 700), ("SLO, burn alerts, Step 7", 12, 400)]))
    parts.append(box(605, 520, 270, 80, LBL, BLUE, [("Shipping", 13, 700), ("canary and load test, Step 8", 11, 400)]))
    parts.append(pill(450, 650, 840, "One region, about 62,500 dollars a month before Step 8; no step was wasted, each fixed one named pain", YEL, YST))
    parts.append(pill(450, 700, 840, "Not built here, on purpose: many regions (Project 12) and search over posts (Project 10)", LBL, BLUE))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3s8_01_loadtest.png", fig_01_loadtest()), ("p3s8_02_deploy.png", fig_02_deploy()),
             ("p3s8_03_final.png", fig_03_final())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
