"""Alex Xu style diagrams for Project 3 problem note (Social feed). Output: p3_*.png"""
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


def fig_p3_01_flow():
    w, h = 900, 620
    parts = [T(450, 34, "A feed has two paths: publish a post (rare) and open the feed (constant)", 17, 700, SLATE)]
    parts.append(user_box(80, 190, show_browser=False, show_mobile=True, label="Author"))
    parts.append(service_box(400, 190, "Feed service", w=170, h=60))
    parts.append(db_icon(740, 190, "Posts table"))
    parts.append(arrow(135, 175, 313, 175, "", BLUE))
    parts.append(arrow(487, 175, 685, 175, "", BLUE))
    parts.append(user_box(80, 400, show_browser=False, show_mobile=True, label="Follower"))
    parts.append(service_box(400, 400, "Feed service", w=170, h=60))
    parts.append(db_icon(740, 400, "Posts of people I follow"))
    parts.append(arrow(313, 410, 135, 410, "", GREEN))
    parts.append(arrow(685, 410, 487, 410, "", GREEN))
    parts += [
        pill(450, 85, 520, "1. Publish: one author writes one post", LBL, BLUE),
        pill(450, 310, 620, "2. Open feed: the newest posts of everyone I follow", LGR, GREEN),
        pill(450, 530, 800, "One post must reach hundreds of followers, or millions for a celebrity", YEL, YST),
        T(450, 595, "Everything in Project 3 follows from this one imbalance: one write, many readers", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_p3_02_numbers():
    w, h = 900, 560
    parts = [T(450, 34, "From users to hardware: the estimate chain (illustrative)", 17, 700, SLATE)]
    row1 = [("10 million", "daily active users", LBL, BLUE), ("about 58", "new posts per second", LBL, BLUE),
            ("about 1,200", "feed opens per second", LGR, GREEN), ("about 3,500", "feed opens at peak (x3)", LGR, GREEN)]
    for i, (a, b, fill, stroke) in enumerate(row1):
        x = 120 + i * 220
        parts.append(f'<rect x="{x - 95}" y="90" width="190" height="100" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 135, a, 18, 700, SLATE))
        parts.append(T(x, 165, b, 12, 400, SLATE))
        if i < 3:
            parts.append(arrow(x + 97, 140, x + 123, 140, "", BLUE))
    row2 = [("200", "followers on average", YEL, YST), ("about 11,600", "feed inserts per second", YEL, YST),
            ("20 million", "followers of one celebrity", LRD, RED), ("20 million", "inserts for one single post", LRD, RED)]
    for i, (a, b, fill, stroke) in enumerate(row2):
        x = 120 + i * 220
        parts.append(f'<rect x="{x - 95}" y="260" width="190" height="100" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 305, a, 18, 700, SLATE))
        parts.append(T(x, 335, b, 12, 400, SLATE))
        if i < 3:
            parts.append(arrow(x + 97, 310, x + 123, 310, "", PURPLE))
    parts += [
        pill(450, 420, 800, "Average load is easy. The celebrity is the whole problem", LRD, RED),
        pill(450, 470, 800, "Reads are only about 20 times writes, but one write can cost 20 million inserts", LBL, BLUE),
        T(450, 530, "Estimate first, then choose: the worst user decides the design", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_p3_03_roadmap():
    w, h = 900, 600
    parts = [T(450, 34, "Project 3 roadmap: eight steps, each answers one new question", 17, 700, SLATE)]
    steps = [("Step 1", "Pull model", "Build the feed\nat read time", LBL, BLUE),
             ("Step 2", "Push model", "Build the feed\nat write time", LGR, GREEN),
             ("Step 3", "Celebrities", "Hybrid push\nand pull", YEL, YST),
             ("Step 4", "The graph", "Follows, shards,\nhot users", "#EDE9FE", PURPLE),
             ("Step 5", "Ranking", "Order, pages,\ncursors", LBL, BLUE),
             ("Step 6", "Media", "Photos, video,\nnotifications", LGR, GREEN),
             ("Step 7", "Failure", "Lag, retries,\ndeletes", YEL, YST),
             ("Step 8", "Ship and prove", "Skewed load test,\ncost, review", LRD, RED)]
    for i, (a, b, c, fill, stroke) in enumerate(steps):
        x = 120 + (i % 4) * 220
        y = 70 + (i // 4) * 190
        parts.append(f'<rect x="{x - 90}" y="{y}" width="180" height="150" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, y + 32, a, 14, 400, MUTED))
        parts.append(T(x, y + 60, b, 17, 700, SLATE))
        for j, line in enumerate(c.split("\n")):
            parts.append(T(x, y + 95 + j * 22, line, 13, 400, SLATE))
        if i % 4 < 3:
            parts.append(arrow(x + 92, y + 75, x + 128, y + 75, "", BLUE))
    parts += [
        pill(450, 470, 820, "Reused from FoodTown and TinyLink: cache, replicas, queues, CI/CD. Only the difference is written out", LBL, BLUE),
        pill(450, 520, 820, "New here: fan-out on write and on read, the celebrity problem, timeline cache, ranking", LGR, GREEN),
        T(450, 575, "A topic is taught in full once, in its home project", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3_01_flow.png", fig_p3_01_flow()),
             ("p3_02_numbers.png", fig_p3_02_numbers()),
             ("p3_03_roadmap.png", fig_p3_03_roadmap())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
