"""Alex Xu style diagrams for Project 3, Step 4 (the follow graph). Output: p3s4_*.png"""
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


def fig_01_edges():
    w, h = 900, 620
    parts = [T(450, 34, "One follow, two rows: the same fact is stored under two keys", 17, 700, SLATE)]
    parts.append(user_box(70, 150, show_browser=False, show_mobile=True, label="Cai"))
    parts.append(service_box(250, 150, "Follow service", w=150, h=56))
    parts.append(arrow(124, 150, 172, 150, "", BLUE))
    parts.append(T(250, 112, "Cai follows Dee", 13, 700, MUTED))
    # table 1
    parts.append(box(560, 100, 300, 100, LGR, GREEN, [("Table 1: Following", 14, 700), ("key: follower id (Cai)", 12, 400), ("value: Dee", 12, 400)]))
    parts.append(arrow(327, 150, 558, 150, "1. write at once", GREEN, label_dy=-14))
    # queue
    parts.append(arrow(250, 180, 250, 262, "", BLUE, dashed=True))
    parts.append(T(335, 226, "event in the same save", 12, 700, MUTED))
    parts.append(service_box(250, 292, "Event queue (outbox)", w=200, h=56))
    # table 2
    parts.append(box(560, 242, 300, 100, LPU, PURPLE, [("Table 2: Followers", 14, 700), ("key: followee id (Dee)", 12, 400), ("value: Cai", 12, 400)]))
    parts.append(arrow(352, 292, 558, 292, "2. write a moment later", PURPLE, dashed=True, label_dy=-14))
    # who reads what
    parts.append(box(40, 410, 400, 90, LGR, GREEN, [("Feed service reads Table 1", 14, 700), ("Which celebrities does this reader follow?", 12, 400), ("One key lookup: all rows sit together", 12, 400)]))
    parts.append(box(460, 410, 400, 90, LPU, PURPLE, [("Fan-out workers read Table 2", 14, 700), ("Who follows the author of this post?", 12, 400), ("One key range: all followers sit together", 12, 400)]))
    parts.append(pill(450, 560, 800, "20 billion edges stored twice: about 640 GB in all, and each question hits one place", YEL, YST))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_shards():
    w, h = 900, 620
    parts = [T(450, 34, "Sharding by user id with virtual shards: a key finds its node in two steps", 17, 700, SLATE)]
    parts.append(box(40, 80, 220, 70, LBL, BLUE, [("Key", 13, 700), ("follower id 48213", 12, 400)]))
    parts.append(arrow(262, 115, 318, 115, "", SLATE))
    parts.append(box(320, 80, 260, 70, YEL, YST, [("hash(id) mod 256", 13, 700), ("virtual shard 117", 12, 400)]))
    parts.append(arrow(582, 115, 638, 115, "", SLATE))
    parts.append(box(640, 80, 220, 70, LGR, GREEN, [("Map (a small table)", 13, 700), ("shard 117 is on node C", 12, 400)]))
    cols = [(LBL, BLUE), (LGR, GREEN), (LPU, PURPLE), (LOR, ORG)]
    parts.append(T(450, 210, "256 virtual shards (16 shown). Colour shows which node holds each one.", 13, 700, MUTED))
    for i in range(16):
        f, s = cols[(i * 7 + i // 4) % 4] if False else cols[i % 4]
        x = 44 + i * 52
        parts.append(f'<rect x="{x}" y="235" width="46" height="46" rx="8" fill="{f}" stroke="{s}" stroke-width="2.5"/>')
        parts.append(T(x + 23, 264, f"v{i}", 12, 700, SLATE))
    names = ["Node A", "Node B", "Node C", "Node D"]
    for i, (f, s) in enumerate(cols):
        x = 40 + i * 210
        parts.append(box(x, 360, 190, 90, f, s, [(names[i], 14, 700), ("16 virtual shards", 12, 400), ("1 leader + 2 replicas", 12, 400)]))
    parts.append(T(450, 482, "In the real system: 16 nodes, each with 16 virtual shards, about 40 GB each", 13, 700, MUTED))
    parts.append(pill(450, 535, 820, "Add a node: move a few whole virtual shards to it, no key is re-hashed", YEL, YST))
    parts.append(pill(450, 585, 820, "A move is one small shard, so it is quick and can be done in the background", LGR, GREEN))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_hot():
    w, h = 900, 620
    parts = [T(450, 34, "A viral account is a hot key: spread its counter and its follower list", 17, 700, SLATE)]
    parts.append(f'<rect x="30" y="70" width="400" height="390" rx="14" fill="{LRD}" stroke="{RED}" stroke-width="3"/>')
    parts.append(T(230, 104, "Before: one key for Dee", 15, 700, SLATE))
    parts.append(arrow(50, 190, 138, 190, "", RED))
    parts.append(T(250, 136, "1,000 follows a second arrive here", 12, 700, MUTED))
    parts.append(box(140, 150, 220, 80, "#FFFFFF", RED, [("Counter row", 14, 700), ("Dee: 12,480,331", 12, 400)]))
    parts.append(T(230, 290, "All writes wait on one row", 13, 700, SLATE))
    parts.append(T(230, 318, "The follower list is 320 MB in one place", 13, 400, SLATE))
    parts.append(T(230, 346, "One node is the hot spot", 13, 400, SLATE))
    parts.append(T(230, 390, "Locks pile up, the node slows,", 13, 400, MUTED))
    parts.append(T(230, 412, "and every neighbour on it suffers", 13, 400, MUTED))
    parts.append(f'<rect x="470" y="70" width="400" height="390" rx="14" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(670, 104, "After: many keys, many nodes", 15, 700, SLATE))
    for r in range(4):
        for c in range(4):
            x = 515 + c * 80
            y = 124 + r * 44
            parts.append(f'<rect x="{x}" y="{y}" width="70" height="34" rx="7" fill="#FFFFFF" stroke="{GREEN}" stroke-width="2"/>')
            parts.append(T(x + 35, y + 22, f"slot {r * 4 + c}", 11, 700, SLATE))
    parts.append(T(670, 322, "16 counter slots, about 62 writes a second each", 13, 700, SLATE))
    for i in range(8):
        x = 489 + i * 46
        parts.append(f'<rect x="{x}" y="346" width="40" height="34" rx="7" fill="#FFFFFF" stroke="{PURPLE}" stroke-width="2"/>')
        parts.append(T(x + 20, 368, f"b{i}", 11, 700, SLATE))
    parts.append(T(670, 406, "64 buckets of the follower list", 13, 700, SLATE))
    parts.append(T(670, 430, "about 5 MB each, on different nodes", 13, 400, SLATE))
    parts.append(pill(450, 505, 820, "Read the count: add the 16 slots, keep the sum in a cache for 10 seconds", YEL, YST))
    parts.append(pill(450, 555, 820, "Precision is not needed: the celebrity flag has a gap between 8,000 and 10,000", LBL, BLUE))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3s4_01_edges.png", fig_01_edges()), ("p3s4_02_shards.png", fig_02_shards()), ("p3s4_03_hot.png", fig_03_hot())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
