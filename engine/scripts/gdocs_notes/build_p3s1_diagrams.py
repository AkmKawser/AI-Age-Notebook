"""Alex Xu style diagrams for Project 3, Step 1 (the pull model). Output: p3s1_*.png"""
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


def fig_01_pull():
    w, h = 900, 600
    parts = [T(450, 34, "Fan-out on read: the feed is built when the reader opens it", 17, 700, SLATE)]
    parts.append(user_box(80, 250, show_browser=False, show_mobile=True, label="Reader"))
    parts.append(service_box(330, 250, "Feed service", w=170, h=60))
    parts.append(arrow(135, 265, 243, 265, "", BLUE))
    parts.append(arrow(243, 285, 135, 285, "", GREEN))
    parts.append(db_icon(780, 130, "Follows table"))
    parts.append(db_icon(780, 400, "Posts table"))
    parts.append(arrow(417, 235, 725, 160, "", BLUE))
    parts.append(arrow(417, 280, 725, 400, "", PURPLE))
    parts += [
        pill(560, 82, 400, "1. Who do I follow? (200 ids)", LBL, BLUE),
        pill(300, 420, 420, "2. Latest posts of each of the 200", "#EDE9FE", PURPLE),
        pill(450, 500, 820, "3. Merge, sort by time, keep the newest 20, return them", LGR, GREEN),
        T(450, 570, "Nothing is prepared in advance, so every open repeats all the work", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_merge():
    w, h = 900, 560
    parts = [T(450, 34, "The merge: many sorted lists become one feed page", 17, 700, SLATE)]
    authors = [("Ana", ["10:42", "10:15", "09:50"]), ("Ben", ["10:40", "09:12", "08:30"]),
               ("Cai", ["10:30", "10:05", "07:59"]), ("Dee", ["10:44", "10:41", "10:02"])]
    for i, (n, ts) in enumerate(authors):
        x = 110 + i * 130
        parts.append(f'<rect x="{x - 55}" y="80" width="110" height="170" rx="12" fill="{LBL}" stroke="{BLUE}" stroke-width="3"/>')
        parts.append(T(x, 108, n, 15, 700, SLATE))
        for j, t in enumerate(ts):
            parts.append(T(x, 150 + j * 32, t, 13, 400, SLATE))
        parts.append(arrow(x, 255, x, 300, "", BLUE))
    parts.append(service_box(300, 350, "Merge and sort (newest first)", w=520, h=70))
    parts.append(arrow(560, 350, 650, 350, "", GREEN))
    parts.append(f'<rect x="655" y="290" width="200" height="150" rx="12" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(755, 320, "Feed page", 15, 700, SLATE))
    for j, t in enumerate(["10:44 Dee", "10:42 Ana", "10:41 Dee", "10:40 Ben"]):
        parts.append(T(755, 350 + j * 22, t, 13, 400, SLATE))
    parts += [
        pill(450, 470, 820, "200 authors means 200 sorted lists to read, then one merge", YEL, YST),
        T(450, 530, "Cheap for 4 lists, painful for 200 lists at 3,500 opens a second", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_wall():
    w, h = 900, 560
    parts = [T(450, 34, "Why pull hits a wall: author lookups per second at peak (3,500 opens)", 17, 700, SLATE)]
    bars = [("20 follows", 70, 70000, LGR, GREEN), ("100 follows", 350, 350000, YEL, YST),
            ("200 follows", 700, 700000, LRD, RED), ("500 follows", 1750, 1750000, LRD, RED)]
    base = 400
    for i, (a, val, lab, fill, stroke) in enumerate(bars):
        x = 140 + i * 200
        hh = min(300, val / 1750 * 300)
        hh = max(hh, 20)
        parts.append(f'<rect x="{x - 60}" y="{base - hh}" width="120" height="{hh}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, base - hh - 12, f"{lab:,}", 14, 700, SLATE))
        parts.append(T(x, base + 28, a, 14, 400, SLATE))
    parts.append(f'<line x1="60" y1="{base}" x2="860" y2="{base}" stroke="{MUTED}" stroke-width="2"/>')
    parts += [
        pill(450, 470, 820, "A database that gives 50,000 simple lookups a second is already busy at 200 follows", LRD, RED),
        T(450, 530, "Work grows with follows times opens, and both keep growing", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3s1_01_pull.png", fig_01_pull()), ("p3s1_02_merge.png", fig_02_merge()), ("p3s1_03_wall.png", fig_03_wall())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
