"""Alex Xu style diagrams for Project 2, Step 5 (ship and prove). Output: p2s5_*.png"""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import (db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs,
                              service_box, mq_icon, cache_icon)

RED = "#DC2626"
YEL = "#FEF9C3"
YST = "#CA8A04"
LBL = "#DBEAFE"
LGR = "#DCFCE7"
LRD = "#FEE2E2"
LPU = "#EDE9FE"
GRY = "#F1F5F9"


def fig_01_loadtest():
    w, h = 900, 580
    parts = [T(450, 34, "The load test: find the knee of the curve before the visitors do", 17, 700, SLATE)]
    x0, y0, x1, y1 = 90, 300, 840, 90
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{SLATE}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{SLATE}" stroke-width="2.5"/>')
    parts.append(T(465, 335, "requests per second sent to the redirect service", 12, 700, MUTED))
    parts.append(T(95, 78, "p99 latency (ms)", 12, 700, MUTED))
    # SLO line at 50 ms
    parts.append(f'<line x1="{x0}" y1="272" x2="{x1}" y2="272" stroke="{RED}" stroke-width="2" stroke-dasharray="8 5"/>')
    parts.append(T(300, 262, "limit: p99 under 50 ms", 12, 700, RED))
    pts = [(90, 296), (390, 293), (490, 290), (590, 278), (640, 255), (690, 217), (740, 91)]
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    parts.append(f'<path d="{d}" fill="none" stroke="{BLUE}" stroke-width="4"/>')
    marks = [(190, "average 4,000", GREEN), (390, "peak 12,000", GREEN), (540, "test 18,000", YST), (740, "breaks 26,000", RED)]
    for x, lab, col in marks:
        parts.append(f'<line x1="{x}" y1="100" x2="{x}" y2="{y0}" stroke="{col}" stroke-width="2.4" stroke-dasharray="6 5"/>')
        parts.append(T(x, 86 if x != 740 else 76, lab, 12, 700, col))
    parts.append(T(645, 150, "the knee:", 12, 700, SLATE))
    parts.append(T(645, 168, "queues start", 12, 700, SLATE))
    stages = [(120, "1. Ramp\n0 to 12,000\nin 10 minutes", LBL, BLUE), (345, "2. Hold the peak\n12,000 for\n30 minutes", LGR, GREEN),
              (570, "3. Spike\n18,000 for\n5 minutes", YEL, YST), (790, "4. Soak\n4,000 for\n24 hours", LPU, PURPLE)]
    for cx, lab, f, s in stages:
        parts.append(service_box(cx, 395, lab, w=190, h=84, fill=f, stroke=s))
    for a, b in ((215, 250), (440, 475), (665, 695)):
        parts.append(arrow(a, 395, b, 395, "", MUTED))
    parts += [
        pill(450, 470, 840, "Test above the peak: 18,000 a second is 1.5 times the 12,000 target, and the knee is near 20,000", LGR, GREEN),
        pill(450, 512, 840, "Watch every tier, not only the app: the first one to saturate is the real limit (here the connection pool to the cache)", LBL, BLUE),
        pill(450, 554, 840, "The soak finds slow leaks (memory, connections, disk) that a short test never shows", YEL, YST),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_topology():
    w, h = 900, 600
    parts = [T(450, 34, "The production layout: three zones, no single point of failure", 17, 700, SLATE)]
    parts.append(user_box(80, 100, show_browser=True, show_mobile=True, label="Visitors"))
    parts.append(service_box(290, 100, "DNS\n(several records)", w=150, h=56))
    parts.append(service_box(520, 100, "Load balancer\n(managed, spans 3 zones)", w=210, h=56, fill=LGR, stroke=GREEN))
    parts.append(arrow(122, 100, 232, 100, "", BLUE))
    parts.append(arrow(348, 100, 412, 100, "", BLUE))
    zones = [(175, "Zone A"), (450, "Zone B"), (725, "Zone C")]
    items = {
        "Zone A": [("2 app servers", LBL, BLUE), ("1 cache node", LGR, GREEN), ("1 Kafka broker", LPU, PURPLE), ("DB primary", LRD, RED)],
        "Zone B": [("2 app servers", LBL, BLUE), ("1 cache node", LGR, GREEN), ("1 Kafka broker", LPU, PURPLE), ("DB replica (standby)", YEL, YST)],
        "Zone C": [("2 app servers", LBL, BLUE), ("1 cache node", LGR, GREEN), ("1 Kafka broker", LPU, PURPLE), ("DB replica", YEL, YST)],
    }
    for cx, name in zones:
        parts.append(f'<rect x="{cx - 125}" y="190" width="250" height="250" rx="14" fill="{GRY}" stroke="{SLATE}" stroke-width="2.4" stroke-dasharray="9 6"/>')
        parts.append(T(cx, 214, name, 14, 700, SLATE))
        for i, (lab, f, s) in enumerate(items[name]):
            parts.append(service_box(cx, 252 + i * 46, lab, w=200, h=36, fill=f, stroke=s))
        parts.append(arrow(520 if cx != 450 else 450, 130, cx, 188, "", BLUE))
    parts += [
        pill(450, 470, 840, "6 app servers, 3 cache nodes, 3 Kafka brokers and 3 database machines: any one zone can be lost", LGR, GREEN),
        pill(450, 512, 840, "The database copies data to both replicas; the standby in Zone B takes over if the primary fails", LBL, BLUE),
        pill(450, 554, 840, "Every part has at least 2 copies in 2 zones. One region is a known limit, written down in the review", YEL, YST),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_release():
    w, h = 900, 600
    parts = [T(450, 34, "A safe release: small steps, a gate after each, and a fast way back", 17, 700, SLATE)]
    steps = [(90, "Build, test,\nload smoke", LBL, BLUE, ""), (270, "Canary\n1% of traffic", LGR, GREEN, "10 min"),
             (450, "10% of\ntraffic", LGR, GREEN, "20 min"), (630, "50% of\ntraffic", LGR, GREEN, "20 min"),
             (810, "100% of\ntraffic", LPU, PURPLE, "done")]
    for cx, lab, f, s, t in steps:
        parts.append(service_box(cx, 120, lab, w=150, h=70, fill=f, stroke=s))
        if t:
            parts.append(T(cx, 175, t, 12, 700, MUTED))
    for a, b in ((167, 192), (347, 372), (527, 552), (707, 732)):
        parts.append(arrow(a, 120, b, 120, "", BLUE))
    fills = [(0.0, ""), (0.01, "1%"), (0.10, "10%"), (0.50, "50%"), (1.0, "100%")]
    for (cx, *_), (fr, lab) in zip(steps, fills):
        if fr == 0.0:
            continue
        parts.append(f'<rect x="{cx - 75}" y="205" width="150" height="16" rx="5" fill="#fff" stroke="{SLATE}" stroke-width="2"/>')
        parts.append(f'<rect x="{cx - 75}" y="205" width="{max(4, 150 * fr)}" height="16" rx="5" fill="{GREEN}"/>')
    parts.append(f'<rect x="60" y="250" width="780" height="92" rx="14" fill="{LBL}" stroke="{BLUE}" stroke-width="3"/>')
    parts.append(T(450, 278, "The gate: compare the new version with the old one, side by side", 14, 700, SLATE))
    parts.append(T(450, 304, "5xx errors under 0.1 percent   |   p99 latency under 50 ms   |   cache hit ratio at least 90 percent", 13, 400, SLATE))
    parts.append(T(450, 326, "redirect check from outside the system passes   |   counting lag under 2 minutes", 13, 400, SLATE))
    parts.append(service_box(200, 405, "Old version keeps\nrunning (blue)", w=210, h=60, fill=GRY, stroke=SLATE))
    parts.append(service_box(700, 405, "Automatic rollback\nin about 60 seconds", w=210, h=60, fill=LRD, stroke=RED))
    parts.append(arrow(590, 405, 307, 405, "gate fails", RED))
    parts += [
        pill(450, 478, 840, "Database changes go first and in two steps: add the new column, deploy, and remove the old one only later", YEL, YST),
        pill(450, 520, 840, "Old and new code run at the same time for an hour, so each version must work with the other one's data", LGR, GREEN),
        pill(450, 562, 840, "A rollback is a button, not a meeting. If it takes a meeting, the release is not safe yet", LBL, BLUE),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_04_drills():
    w, h = 900, 600
    parts = [T(450, 34, "Failure drills: break it on purpose, measure what the visitor sees", 17, 700, SLATE)]
    for cx, lab in ((130, "We break"), (450, "We expect"), (770, "We measured")):
        parts.append(T(cx, 74, lab, 14, 700, MUTED))
    rows = [
        ("Stop 1 app server", "The load balancer drops it\nafter 3 failed checks (10 s)", "0 failed redirects\np99 up by 2 ms"),
        ("Stop 1 cache node", "A third of keys are cold;\nreplicas and locks absorb them", "Hit ratio 96 to 71 percent,\nback to 95 in 4 min"),
        ("Stop the DB primary", "Standby is promoted in about\n30 s; creating links fails", "Redirects: 0 errors\nCreates: 31 s of errors"),
        ("Lose a whole zone", "The other 2 zones carry the load;\nthe autoscaler adds servers", "p99 58 ms for 3 min,\nthen 22 ms"),
        ("Stop Kafka for 10 min", "Redirects unaffected; buffers\nfill, the count falls behind", "0 failed redirects;\ncount lag 11 min, no loss"),
    ]
    for i, (a, b, c) in enumerate(rows):
        y = 125 + i * 74
        parts.append(service_box(130, y, a, w=210, h=54, fill=LRD, stroke=RED))
        parts.append(arrow(236, y, 304, y, "", MUTED))
        parts.append(service_box(450, y, b, w=290, h=58, fill=LBL, stroke=BLUE))
        parts.append(arrow(596, y, 654, y, "", MUTED))
        parts.append(service_box(770, y, c, w=210, h=58, fill=LGR, stroke=GREEN))
    parts += [
        pill(450, 508, 840, "A drill that finds a surprise is a success: the surprise is cheap now and costly at 3 a.m.", YEL, YST),
        pill(450, 550, 840, "Run each drill in a test copy first, then in production at a quiet hour, with the team watching", LBL, BLUE),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p2s5_01_loadtest.png", fig_01_loadtest()),
             ("p2s5_02_topology.png", fig_02_topology()),
             ("p2s5_03_release.png", fig_03_release()),
             ("p2s5_04_drills.png", fig_04_drills())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
