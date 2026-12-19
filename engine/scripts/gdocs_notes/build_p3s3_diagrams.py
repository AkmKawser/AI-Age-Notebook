"""Alex Xu style diagrams for Project 3, Step 3 (the celebrity problem, hybrid feed). Output: p3s3_*.png"""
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


def fig_01_split():
    w, h = 900, 620
    parts = [T(450, 34, "The hybrid write: ordinary authors are pushed, celebrities are not", 17, 700, SLATE)]
    parts.append(user_box(70, 140, show_browser=False, show_mobile=True, label="Author"))
    parts.append(service_box(250, 140, "Post service", w=150, h=56))
    parts.append(arrow(125, 168, 172, 168, "", BLUE))
    # decision diamond
    parts.append(f'<polygon points="450,110 560,170 450,230 340,170" fill="{YEL}" stroke="{YST}" stroke-width="3"/>')
    parts.append(T(450, 164, "Followers", 13, 700, SLATE))
    parts.append(T(450, 184, "over 10,000?", 13, 700, SLATE))
    parts.append(arrow(327, 168, 338, 168, "", BLUE))
    # no branch
    parts.append(arrow(450, 232, 450, 330, "", PURPLE))
    parts.append(T(478, 285, "No", 14, 700, PURPLE))
    parts.append(service_box(330, 332, "Fan-out queue and workers", w=240, h=60))
    parts.append(arrow(450, 394, 450, 460, "", PURPLE))
    parts.append(f'<rect x="300" y="462" width="300" height="70" rx="12" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(450, 492, "Timelines of the followers", 14, 700, SLATE))
    parts.append(T(450, 514, "post id added to each (as in Step 2)", 12, 400, SLATE))
    # yes branch
    parts.append(arrow(560, 170, 690, 170, "", RED))
    parts.append(T(625, 150, "Yes", 14, 700, RED))
    parts.append(f'<rect x="690" y="130" width="190" height="80" rx="12" fill="{LRD}" stroke="{RED}" stroke-width="3"/>')
    parts.append(T(785, 164, "Celebrity posts store", 14, 700, SLATE))
    parts.append(T(785, 186, "one insert, nothing else", 12, 400, SLATE))
    parts += [
        pill(180, 590, 330, "Ordinary: 200 inserts, as before", LGR, GREEN),
        pill(640, 590, 400, "Celebrity: 1 insert, not 20 million", LRD, RED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_merge():
    w, h = 900, 640
    parts = [T(450, 34, "The hybrid read: the ready list plus the celebrities, merged at read time", 17, 700, SLATE)]
    parts.append(user_box(70, 300, show_browser=False, show_mobile=True, label="Cai"))
    parts.append(service_box(250, 300, "Feed service", w=150, h=60))
    parts.append(arrow(125, 328, 172, 328, "", GREEN))
    # sources on the right
    parts.append(f'<rect x="520" y="80" width="330" height="110" rx="12" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(685, 112, "1. Timeline of Cai (ready list)", 14, 700, SLATE))
    parts.append(T(685, 138, "ids pushed from ordinary authors", 12, 400, SLATE))
    parts.append(T(685, 160, "1 cache read", 12, 400, MUTED))
    parts.append(f'<rect x="520" y="250" width="330" height="140" rx="12" fill="{LRD}" stroke="{RED}" stroke-width="3"/>')
    parts.append(T(685, 282, "2. Recent posts of the celebrities Cai follows", 14, 700, SLATE))
    parts.append(T(685, 308, "Cai follows 3 celebrities (average)", 12, 400, SLATE))
    parts.append(T(685, 330, "each celebrity: last 20 posts, cached", 12, 400, SLATE))
    parts.append(T(685, 360, "3 cache reads, no database", 12, 400, MUTED))
    parts.append(f'<rect x="520" y="450" width="330" height="90" rx="12" fill="{LBL}" stroke="{BLUE}" stroke-width="3"/>')
    parts.append(T(685, 482, "3. Merge by time, keep 20", 14, 700, SLATE))
    parts.append(T(685, 508, "a merge of 4 short sorted lists", 12, 400, SLATE))
    parts.append(arrow(327, 312, 518, 150, "", GREEN))
    parts.append(arrow(327, 330, 518, 320, "", RED))
    parts.append(arrow(250, 362, 250, 450, "", BLUE))
    parts.append(arrow(250, 500, 518, 500, "", BLUE))
    parts.append(T(250, 480, "merge", 13, 700, BLUE))
    parts += [
        pill(450, 585, 820, "Per open: 1 list read + about 3 celebrity reads, not 200 author lookups", YEL, YST),
        T(450, 628, "A small, bounded cost on the read side buys the end of the 20 million inserts", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_trade():
    w, h = 900, 560
    parts = [T(450, 34, "The hybrid trade: write load falls a lot, read cost rises a little", 17, 700, SLATE)]
    groups = [("Push all", "Inserts a second at peak", 35000, 35000, LRD, RED, "35,000"),
              ("Hybrid", "Inserts a second at peak", 15600, 35000, LGR, GREEN, "15,600"),
              ("Push all", "Lookups per feed open", 1, 4, LGR, GREEN, "1"),
              ("Hybrid", "Lookups per feed open", 4, 4, LRD, RED, "4")]
    base = 380
    for i, (a, sub, val, mx, fill, stroke, lab) in enumerate(groups):
        x = 130 + i * 215
        hh = max(18, val / mx * 270)
        parts.append(f'<rect x="{x - 60}" y="{base - hh}" width="120" height="{hh}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, base - hh - 12, lab, 15, 700, SLATE))
        parts.append(T(x, base + 24, a, 14, 700, SLATE))
        parts.append(T(x, base + 44, sub, 12, 400, SLATE))
    parts.append(f'<line x1="40" y1="{base}" x2="870" y2="{base}" stroke="{MUTED}" stroke-width="2"/>')
    parts += [
        pill(450, 450, 820, "A 20-million-follower post: 20,000,000 inserts become 1 insert", YEL, YST),
        T(450, 520, "The price: 3 more cache reads on every feed open, and a merge step", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3s3_01_split.png", fig_01_split()), ("p3s3_02_merge.png", fig_02_merge()), ("p3s3_03_trade.png", fig_03_trade())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
