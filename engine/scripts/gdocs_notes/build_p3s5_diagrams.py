"""Alex Xu style diagrams for Project 3, Step 5 (ranking and pages). Output: p3s5_*.png"""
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


def fig_01_funnel():
    w, h = 900, 620
    parts = [T(450, 34, "The ranked feed is a funnel: many candidates in, one short page out", 17, 700, SLATE)]
    # sources
    parts.append(box(40, 80, 250, 80, LGR, GREEN, [("Timeline cache", 14, 700), ("800 post ids (pushed)", 12, 400)]))
    parts.append(box(40, 190, 250, 80, LPU, PURPLE, [("Celebrity store", 14, 700), ("up to 50 authors x 20 posts", 12, 400)]))
    parts.append(arrow(292, 120, 358, 175, "", GREEN))
    parts.append(arrow(292, 230, 358, 205, "", PURPLE))
    parts.append(box(360, 140, 200, 100, YEL, YST, [("Candidates", 14, 700), ("about 850 post ids", 12, 400), ("merged, no repeats", 12, 400)]))
    parts.append(arrow(562, 190, 618, 190, "", SLATE))
    parts.append(box(620, 120, 240, 140, LBL, BLUE, [("Ranker", 14, 700), ("score = affinity x weight", 12, 400), ("x freshness", 12, 400), ("about 25 ms for 850 posts", 12, 400)]))
    # feature stores
    parts.append(box(620, 300, 240, 70, LOR, ORG, [("Post stats cache", 13, 700), ("likes, replies, age", 12, 400)]))
    parts.append(box(350, 300, 240, 70, LOR, ORG, [("Affinity cache", 13, 700), ("top 100 authors per reader", 12, 400)]))
    parts.append(arrow(740, 298, 740, 262, "", ORG))
    parts.append(arrow(592, 335, 700, 262, "", ORG))
    parts.append(arrow(740, 262, 740, 262, "", ORG)) if False else None
    # output
    parts.append(box(40, 400, 250, 80, LGR, GREEN, [("Snapshot", 14, 700), ("top 200 ids, kept 10 min", 12, 400)]))
    parts.append(arrow(740, 262, 292, 435, "", BLUE, dashed=True))
    parts.append(arrow(292, 440, 358, 440, "", SLATE))
    parts.append(box(360, 400, 250, 80, LBL, BLUE, [("Page 1", 14, 700), ("20 posts shown", 12, 400)]))
    parts.append(pill(450, 535, 820, "850 candidates in, 200 kept, 20 shown: each stage is smaller and costs more per post", YEL, YST))
    parts.append(pill(450, 585, 820, "The cheap stage (cache read) sees every post; the costly stage (scoring) sees only candidates", LGR, GREEN))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_score():
    w, h = 900, 620
    parts = [T(450, 34, "One simple score reorders the feed: affinity x weight x freshness", 17, 700, SLATE)]
    parts.append(pill(450, 78, 820, "score = affinity (0 to 1)  x  weight (text 1.0, photo 1.3)  x  freshness 1 / (1 + age in hours)", YEL, YST))
    heads = ["Post", "Age", "Affinity", "Weight", "Fresh.", "Score"]
    xs = [60, 210, 300, 400, 500, 600]
    for x, t in zip(xs, heads):
        parts.append(T(x + 25, 130, t, 13, 700, MUTED))
    rows = [("A  Dee: text", "5 min", "0.10", "1.0", "0.92", "0.09", LBL, BLUE),
            ("B  Eli: photo", "3 h", "0.80", "1.3", "0.25", "0.26", LGR, GREEN),
            ("C  Fay: text", "40 min", "0.50", "1.0", "0.60", "0.30", LGR, GREEN)]
    for i, r in enumerate(rows):
        y = 150 + i * 62
        parts.append(f'<rect x="40" y="{y}" width="660" height="50" rx="10" fill="{r[6]}" stroke="{r[7]}" stroke-width="2.5"/>')
        for x, t in zip(xs, r[:6]):
            parts.append(T(x + 25 if x != 60 else x + 40, y + 31, t, 13, 700 if x in (60, 600) else 400, SLATE))
    # orders
    parts.append(box(40, 360, 400, 110, LBL, BLUE, [("Newest first (chronological)", 14, 700), ("A (5 min), C (40 min), B (3 h)", 13, 400), ("Dee, whom Cai barely reads, is on top", 12, 400)]))
    parts.append(box(460, 360, 400, 110, LGR, GREEN, [("Ranked", 14, 700), ("C (0.30), B (0.26), A (0.09)", 13, 400), ("Close friends first, fresh still helps", 12, 400)]))
    parts.append(box(720, 150, 140, 174, LOR, ORG, [("Cheap and", 13, 700), ("explainable", 13, 700), ("3 numbers,", 12, 400), ("1 multiply", 12, 400)]))
    parts.append(pill(450, 520, 820, "Version 1 is a formula you can read; a learned model can replace it later without changing the pipeline", YEL, YST))
    parts.append(pill(450, 572, 820, "Keep a Latest switch: a user can always choose newest first", LBL, BLUE))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_cursor():
    w, h = 900, 620
    parts = [T(450, 34, "Why a page number breaks and a snapshot with a cursor does not", 17, 700, SLATE)]
    parts.append(f'<rect x="30" y="70" width="400" height="400" rx="14" fill="{LRD}" stroke="{RED}" stroke-width="3"/>')
    parts.append(T(230, 102, "Offset paging: page = number", 15, 700, SLATE))
    parts.append(T(230, 130, "Cai reads page 1 (posts 20 to 1)", 12, 400, MUTED))
    for i in range(4):
        parts.append(f'<rect x="70" y="{145 + i * 34}" width="150" height="28" rx="6" fill="#FFFFFF" stroke="{RED}" stroke-width="2"/>')
        parts.append(T(145, 164 + i * 34, f"post {20 - i}", 12, 700, SLATE))
    parts.append(T(300, 190, "a new post", 12, 700, RED))
    parts.append(T(300, 208, "arrives", 12, 700, RED))
    parts.append(arrow(300, 218, 300, 258, "", RED))
    parts.append(T(230, 300, "Cai asks for page 2 (skip 20)", 12, 400, MUTED))
    parts.append(f'<rect x="70" y="316" width="150" height="28" rx="6" fill="#FFFFFF" stroke="{RED}" stroke-width="2"/>')
    parts.append(T(145, 335, "post 1 again!", 12, 700, RED))
    parts.append(T(230, 385, "Everything slid down by one:", 13, 700, SLATE))
    parts.append(T(230, 408, "a post is shown twice,", 13, 400, SLATE))
    parts.append(T(230, 431, "and with deletes, one is skipped", 13, 400, SLATE))
    parts.append(f'<rect x="470" y="70" width="400" height="400" rx="14" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(670, 102, "Snapshot + cursor", 15, 700, SLATE))
    parts.append(box(500, 120, 340, 70, YEL, YST, [("Snapshot S77 (built at open)", 13, 700), ("200 ids in a fixed order", 12, 400)]))
    parts.append(T(670, 224, "page 1 = positions 0 to 19", 12, 400, MUTED))
    parts.append(box(500, 240, 340, 56, LBL, BLUE, [("cursor = (S77, 20)", 13, 700)]))
    parts.append(arrow(670, 298, 670, 336, "", BLUE))
    parts.append(box(500, 338, 340, 56, LGR, GREEN, [("page 2 = positions 20 to 39", 13, 700)]))
    parts.append(T(670, 428, "A new post waits outside the snapshot", 12, 700, SLATE))
    parts.append(T(670, 450, "and shows as a pill: 3 new posts", 12, 400, SLATE))
    parts.append(pill(450, 510, 820, "The list the reader is walking never changes under their feet", GREEN and LGR, GREEN))
    parts.append(pill(450, 560, 820, "Newest-first mode needs no snapshot: the cursor is the id of the last post seen", LBL, BLUE))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3s5_01_funnel.png", fig_01_funnel()), ("p3s5_02_score.png", fig_02_score()), ("p3s5_03_cursor.png", fig_03_cursor())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
