"""Alex Xu style diagrams for Project 3, Step 2 (the push model). Output: p3s2_*.png"""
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


def fig_01_push():
    w, h = 900, 640
    parts = [T(450, 34, "Fan-out on write: the feed is built when the author posts", 17, 700, SLATE)]
    parts.append(user_box(70, 120, show_browser=False, show_mobile=True, label="Author"))
    parts.append(service_box(250, 110, "Post service", w=150, h=56))
    parts.append(db_icon(540, 60, "Posts table"))
    parts.append(service_box(465, 200, "Fan-out queue", w=150, h=56))
    parts.append(service_box(700, 200, "Fan-out workers", w=150, h=56))
    parts.append(arrow(125, 138, 175, 138, "", BLUE))
    parts.append(arrow(325, 120, 488, 100, "", BLUE))
    parts.append(arrow(325, 150, 390, 228, "", PURPLE))
    parts.append(arrow(540, 228, 625, 228, "", PURPLE))
    # timeline caches
    for i, n in enumerate(["Ana", "Ben", "Cai"]):
        x = 220 + i * 190
        parts.append(f'<rect x="{x - 70}" y="360" width="140" height="90" rx="12" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
        parts.append(T(x, 388, f"Timeline of {n}", 13, 700, SLATE))
        parts.append(T(x, 414, "id, id, id ...", 12, 400, SLATE))
        parts.append(arrow(700 if i == 2 else 680 - i * 5, 256, x, 358, "", PURPLE))
    parts.append(user_box(830, 400, show_browser=False, show_mobile=True, label="Reader"))
    parts.append(arrow(785, 420, 360, 420, "", GREEN))
    parts += [
        pill(240, 300, 330, "1. Save the post once", LBL, BLUE),
        pill(715, 306, 300, "2. Add its id to each follower", LPU, PURPLE),
        pill(450, 520, 820, "3. Reader opens the feed: read one ready list, no gathering, no merge", LGR, GREEN),
        T(450, 590, "Write does the hard work once, so the frequent read becomes cheap", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_cache():
    w, h = 900, 560
    parts = [T(450, 34, "The timeline cache: one short list of post ids per reader", 17, 700, SLATE)]
    ids = ["p9071", "p9068", "p9055", "p9049", "p9031", "p9027"]
    parts.append(f'<rect x="60" y="80" width="300" height="300" rx="14" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(210, 112, "Timeline of reader 42", 15, 700, SLATE))
    for j, t in enumerate(ids):
        parts.append(T(210, 150 + j * 32, f"{j + 1}. {t}", 14, 400, SLATE))
    parts.append(T(210, 358, "... up to 800 ids, newest first", 13, 400, MUTED))
    parts.append(arrow(360, 190, 500, 190, "", BLUE))
    parts.append(service_box(500, 160, "Feed service", w=150, h=60))
    parts.append(arrow(650, 190, 730, 190, "", BLUE))
    parts.append(db_icon(790, 150, "Posts table"))
    parts.append(arrow(575, 220, 575, 300, "", GREEN))
    parts.append(f'<rect x="480" y="300" width="190" height="80" rx="12" fill="{LBL}" stroke="{BLUE}" stroke-width="3"/>')
    parts.append(T(575, 330, "20 full posts", 14, 700, SLATE))
    parts.append(T(575, 354, "returned to the reader", 12, 400, SLATE))
    parts += [
        pill(450, 430, 820, "Store ids, not whole posts: 800 ids times 8 bytes is 6.4 KB per reader", YEL, YST),
        T(450, 500, "10 million readers times 6.4 KB is about 64 GB, which fits in a small cache cluster", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_trade():
    w, h = 900, 560
    parts = [T(450, 34, "The trade: reads get cheap, writes get expensive", 17, 700, SLATE)]
    groups = [("Pull: lookups per feed open", 200, 200, LRD, RED), ("Push: lookups per feed open", 1, 200, LGR, GREEN),
              ("Pull: inserts per post", 1, 200, LGR, GREEN), ("Push: inserts per post", 200, 200, LRD, RED)]
    base = 380
    for i, (a, val, mx, fill, stroke) in enumerate(groups):
        x = 130 + i * 215
        hh = max(18, val / mx * 280)
        parts.append(f'<rect x="{x - 60}" y="{base - hh}" width="120" height="{hh}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, base - hh - 12, f"{val}", 15, 700, SLATE))
        parts.append(T(x, base + 24, a.split(":")[0], 14, 700, SLATE))
        parts.append(T(x, base + 44, a.split(": ")[1], 12, 400, SLATE))
    parts.append(f'<line x1="40" y1="{base}" x2="870" y2="{base}" stroke="{MUTED}" stroke-width="2"/>')
    parts += [
        pill(450, 450, 820, "About 20 feed opens per post, so cheap reads win: 700,000 lookups become 3,500", YEL, YST),
        T(450, 520, "The price: 11,600 timeline inserts a second, and a celebrity post means 20 million inserts", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3s2_01_push.png", fig_01_push()), ("p3s2_02_cache.png", fig_02_cache()), ("p3s2_03_trade.png", fig_03_trade())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
