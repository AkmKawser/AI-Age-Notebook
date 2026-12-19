"""Alex Xu style diagrams for Project 2, Step 2 (the read path). Output: p2s2_*.png"""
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
LPU = "#EDE9FE"


def fig_01_readpath():
    w, h = 900, 560
    parts = [T(450, 34, "TinyLink read path: GET /{key} with a cache in front", 17, 700, SLATE)]
    parts.append(user_box(70, 150, show_browser=True, show_mobile=False, label="Visitor"))
    parts.append(service_box(250, 150, "Load balancer", w=130, h=56))
    parts.append(service_box(450, 150, "App server", w=130, h=56))
    parts.append(service_box(680, 150, "Cache\n(key -> URL)", w=150, h=60))
    parts.append(arrow(110, 150, 183, 150, "", BLUE))
    parts.append(arrow(315, 150, 383, 150, "", BLUE))
    parts.append(arrow(515, 150, 613, 150, "1. look up", BLUE))
    parts.append(db_icon(450, 330, "Read replica"))
    parts.append(db_icon(680, 330, "Primary"))
    parts.append(arrow(450, 180, 450, 280, "2. miss", RED))
    parts.append(arrow(630, 330, 500, 330, "copies changes", MUTED))
    parts.append(f'<rect x="40" y="260" width="250" height="110" rx="14" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(165, 295, "Hit (about 95 percent)", 15, 700, SLATE))
    parts.append(T(165, 322, "Answer from memory", 13, 400, SLATE))
    parts.append(T(165, 344, "302 + Location header", 13, 400, SLATE))
    parts += [
        pill(450, 420, 840, "Miss: read the replica, then fill the cache so the next visitor hits", LBL, BLUE),
        pill(450, 465, 840, "Create and delete go to the primary; the replica copies them a moment later", YEL, YST),
        T(450, 530, "The cache takes the heat; the database only sees the misses", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_numbers():
    w, h = 900, 560
    parts = [T(450, 34, "Why the cache is not optional: reads per second reaching the database", 17, 700, SLATE)]
    rows = [("No cache", "12,000 / s", 480, LRD, RED),
            ("80 percent hit", "2,400 / s", 96, YEL, YST),
            ("95 percent hit", "600 / s", 24, LGR, GREEN),
            ("99 percent hit", "120 / s", 8, LBL, BLUE)]
    y = 90
    for name, val, wd, fill, stroke in rows:
        parts.append(T(40, y + 32, name, 15, 700, SLATE).replace('text-anchor="middle"', 'text-anchor="start"'))
        parts.append(f'<rect x="200" y="{y}" width="{wd}" height="48" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(200 + wd + 70, y + 32, val, 15, 700, SLATE))
        y += 70
    parts += [
        pill(450, 395, 840, "Peak is 12,000 reads/s (4,000 on average). One database node handles about 2,000 to 5,000 simple reads/s", LRD, RED),
        pill(450, 440, 840, "Hot set about 33 GB: 3 cache nodes of 16 GB each hold it with room to spare", LGR, GREEN),
        pill(450, 485, 840, "One cache node serves about 100,000 reads/s, so 12,000 is easy", LBL, BLUE),
        T(450, 540, "Numbers are rough planning figures, not benchmarks", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_redirects():
    w, h = 900, 560
    parts = [T(450, 34, "Which redirect? 301 (moved for good) or 302 (found, for now)", 17, 700, SLATE)]
    cols = [(230, "301 Permanent", LBL, BLUE,
             ["Browser remembers the answer", "Next visit skips TinyLink", "Cheap: fewer requests to us"],
             ["We never see repeat clicks", "Cannot change or delete the link", "Click counts become wrong"]),
            (670, "302 Temporary", LGR, GREEN,
             ["Browser asks us every time", "We can expire or delete a link", "Every click is counted"],
             ["More traffic reaches TinyLink", "Slightly slower for the visitor", "Needs the cache to stay cheap"])]
    for x, name, fill, stroke, good, bad in cols:
        parts.append(f'<rect x="{x - 200}" y="70" width="400" height="330" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 108, name, 17, 700, SLATE))
        parts.append(T(x, 150, "Good", 13, 700, GREEN))
        for i, line in enumerate(good):
            parts.append(T(x, 176 + i * 24, line, 13, 400, SLATE))
        parts.append(T(x, 268, "Weak", 13, 700, RED))
        for i, line in enumerate(bad):
            parts.append(T(x, 294 + i * 24, line, 13, 400, SLATE))
    parts += [
        pill(450, 440, 840, "TinyLink picks 302: it must count clicks, expire links and honour deletes", LGR, GREEN),
        pill(450, 485, 840, "A 301 would be right for a link that never changes and needs no statistics", LBL, BLUE),
        T(450, 540, "The choice is a product decision first, a performance trick second", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_04_stampede():
    w, h = 900, 560
    parts = [T(450, 34, "Hot key expires: stampede, and how to stop it", 17, 700, SLATE)]
    parts.append(f'<rect x="30" y="70" width="400" height="308" rx="14" fill="{LRD}" stroke="{RED}" stroke-width="3"/>')
    parts.append(T(230, 105, "Without protection", 16, 700, SLATE))
    parts.append(service_box(110, 200, "1,000 visitors\nsame key", w=150, h=60))
    parts.append(service_box(330, 200, "Cache\nexpired: miss", w=130, h=60))
    parts.append(db_icon(230, 320, "Database"))
    parts.append(arrow(185, 200, 263, 200, "", RED))
    parts.append(arrow(300, 232, 250, 290, "1,000 reads", RED))
    parts.append(f'<rect x="470" y="70" width="400" height="308" rx="14" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(670, 105, "With protection", 16, 700, SLATE))
    parts.append(service_box(550, 200, "1,000 visitors\nsame key", w=150, h=60))
    parts.append(service_box(770, 200, "Cache\nexpired: miss", w=130, h=60))
    parts.append(db_icon(670, 320, "Database"))
    parts.append(arrow(625, 200, 703, 200, "", GREEN))
    parts.append(arrow(740, 232, 690, 290, "1 read", GREEN))
    parts += [
        pill(450, 410, 840, "Lock per key: one request refills the cache, the other 999 wait a moment and then hit", LGR, GREEN),
        pill(450, 455, 840, "Add random jitter to every expiry time so hot keys do not all expire together", LBL, BLUE),
        pill(450, 500, 840, "Hot keys can also live in a tiny in-process cache on each app server", YEL, YST),
        T(450, 545, "Same idea for missing keys: cache the answer 'not found' for a short time", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p2s2_01_readpath.png", fig_01_readpath()),
             ("p2s2_02_numbers.png", fig_02_numbers()),
             ("p2s2_03_redirects.png", fig_03_redirects()),
             ("p2s2_04_stampede.png", fig_04_stampede())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
