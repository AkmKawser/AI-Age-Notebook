"""Alex Xu style diagrams for Project 3, Step 7 (when it fails). Output: p3s7_*.png"""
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


def fig_01_lag():
    w, h = 900, 650
    parts = [T(450, 34, "Lag is the early warning: measure it, and answer each level with a bigger step", 17, 700, SLATE)]
    parts.append(box(25, 90, 160, 80, LBL, BLUE, [("Post store", 14, 700), ("and outbox", 12, 400)]))
    parts.append(box(235, 90, 180, 80, YEL, YST, [("Fan-out queue", 14, 700), ("the gauge sits here", 12, 400)]))
    parts.append(box(465, 90, 170, 80, LPU, PURPLE, [("Workers", 14, 700), ("4 to 16, autoscaled", 12, 400)]))
    parts.append(box(685, 90, 190, 80, LGR, GREEN, [("Timeline cache", 14, 700), ("2 copies per shard", 12, 400)]))
    parts.append(arrow(187, 130, 233, 130, "", SLATE))
    parts.append(arrow(417, 130, 463, 130, "", SLATE))
    parts.append(arrow(637, 130, 683, 130, "", SLATE))
    parts.append(pill(450, 220, 840, "Lag = now minus the time of the oldest job still waiting; the goal is under 10 s at p99", YEL, YST))
    xs = [25, 236, 447, 658]
    lv = [("Under 5 s", "normal", "nothing to do", "", LGR, GREEN),
          ("5 to 30 s", "add workers", "from 4 up to 16", "page the on-call", YEL, YST),
          ("30 to 120 s", "skip readers away", "for 7 days: they pull", "pause the backfills", LOR, ORG),
          ("Over 120 s", "move big authors to", "read-merge (10,000", "down to 2,000)", LRD, RED)]
    for x, (a, b, c, d, f, s) in zip(xs, lv):
        lines = [(a, 14, 700), (b, 12, 400), (c, 12, 400)]
        if d:
            lines.append((d, 12, 400))
        parts.append(box(x, 275, 205, 130, f, s, lines))
    parts.append(arrow(80, 440, 820, 440, "lag grows, so the answer gets stronger", RED, label_dy=-10))
    parts.append(pill(450, 505, 840, "A 60 s stall leaves 2.1 million jobs; spare power of 29,000 a second drains them in about 72 s", YEL, YST))
    parts.append(pill(450, 555, 840, "The post is saved first, so lag delays the feed but never loses a post", LGR, GREEN))
    parts.append(pill(450, 605, 840, "Page on lag, not on CPU: lag is the thing the reader feels", LBL, BLUE))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_retry():
    w, h = 900, 670
    parts = [T(450, 34, "A failed job is tried again later, safely, and never forever", 17, 700, SLATE)]
    parts.append(box(25, 90, 150, 80, YEL, YST, [("Fan-out queue", 14, 700), ("one job per post", 12, 400)]))
    parts.append(box(225, 90, 140, 80, LPU, PURPLE, [("Worker", 14, 700), ("timeout 50 ms", 12, 400)]))
    parts.append(box(415, 90, 170, 80, LOR, ORG, [("Circuit breaker", 14, 700), ("per cache shard", 12, 400)]))
    parts.append(box(635, 90, 240, 80, LGR, GREEN, [("Timeline cache", 14, 700), ("add id: twice = once", 12, 400)]))
    parts.append(arrow(177, 130, 223, 130, "", SLATE))
    parts.append(arrow(367, 130, 413, 130, "", SLATE))
    parts.append(arrow(587, 130, 633, 130, "", SLATE))
    parts.append(box(225, 250, 200, 80, YEL, YST, [("Retry lane", 14, 700), ("1 s, 5 s, 25 s + jitter", 12, 400)]))
    parts.append(arrow(285, 172, 285, 248, "fail", RED, label_dy=-4))
    parts.append(arrow(365, 248, 365, 172, "try again", SLATE, label_dy=-4))
    parts.append(box(490, 250, 180, 80, LRD, RED, [("Dead-letter queue", 14, 700), ("after the 5th failure", 12, 400)]))
    parts.append(arrow(427, 290, 488, 290, "", RED))
    parts.append(box(715, 250, 160, 80, LBL, BLUE, [("Alarm, fix,", 13, 700), ("then replay", 13, 700)]))
    parts.append(arrow(672, 290, 713, 290, "", SLATE))
    parts.append(box(25, 410, 215, 80, LGR, GREEN, [("Closed", 14, 700), ("calls pass through", 12, 400)]))
    parts.append(box(350, 410, 200, 80, LRD, RED, [("Open", 14, 700), ("fail fast for 30 s", 12, 400)]))
    parts.append(box(660, 410, 215, 80, YEL, YST, [("Half-open", 14, 700), ("3 test calls", 12, 400)]))
    parts.append(arrow(242, 450, 348, 450, "50% of 20 fail", RED, label_dy=-10))
    parts.append(arrow(552, 450, 658, 450, "after 30 s", SLATE, label_dy=-10))
    parts.append(arrow(768, 492, 768, 520, "", GREEN))
    parts.append(T(768, 540, "tests pass: back to closed", 12, 700, GREEN))
    parts.append(pill(450, 580, 840, "Adding the same post id twice changes nothing, so every retry is safe", LGR, GREEN))
    parts.append(pill(450, 630, 840, "Three layers that retry 3 times turn 1 failure into 27 calls: retry in one place only", LRD, RED))
    parts.append(pill(450, 680, 840, "Full jitter: wait a random time from 0 up to the cap, so clients do not retry in step", YEL, YST))
    return wrap_svg("\n".join(parts), w, h + 50, title=""), w, h + 50


def fig_03_delete():
    w, h = 900, 660
    parts = [T(450, 34, "Deletes, unfollows and blocks work at read time first, and clean up later", 17, 700, SLATE)]
    parts.append(box(25, 90, 170, 80, LBL, BLUE, [("Author taps", 13, 700), ("Delete", 13, 700)]))
    parts.append(box(250, 90, 230, 80, LOR, ORG, [("1  Mark the post deleted", 13, 700), ("a tombstone on the row", 12, 400)]))
    parts.append(box(540, 90, 335, 80, LGR, GREEN, [("2  Readers skip it at once", 13, 700), ("hydration drops deleted ids", 12, 400)]))
    parts.append(arrow(197, 130, 248, 130, "", SLATE))
    parts.append(arrow(482, 130, 538, 130, "", SLATE))
    parts.append(arrow(365, 172, 365, 248, "", ORG))
    parts.append(T(650, 215, "3  background cleanup, in minutes", 13, 700, RED))
    parts.append(box(25, 250, 270, 80, LPU, PURPLE, [("Timelines", 13, 700), ("remove the id from 200 timelines", 11, 400)]))
    parts.append(box(315, 250, 270, 80, LPU, PURPLE, [("CDN and storage", 13, 700), ("purge photos, delete in 24 h", 11, 400)]))
    parts.append(box(605, 250, 270, 80, LPU, PURPLE, [("Pushes", 13, 700), ("drop queued ones at send time", 11, 400)]))
    parts.append(box(25, 390, 230, 80, LBL, BLUE, [("Unfollow or block", 13, 700), ("the user taps once", 12, 400)]))
    parts.append(box(305, 390, 290, 80, LOR, ORG, [("Edge removed, and the", 13, 700), ("follow set and block set updated", 12, 400)]))
    parts.append(box(645, 390, 230, 80, LGR, GREEN, [("Reader filter drops", 13, 700), ("that author at once", 12, 400)]))
    parts.append(arrow(257, 430, 303, 430, "", SLATE))
    parts.append(arrow(597, 430, 643, 430, "", SLATE))
    parts.append(pill(450, 530, 840, "The read path is the safety net; background cleanup is only housekeeping", YEL, YST))
    parts.append(pill(450, 580, 840, "A delete or block works for readers within about 1 second, even while cleanup still runs", LGR, GREEN))
    parts.append(pill(450, 630, 840, "A purge cannot reach copies already on phones: say so in the privacy policy", LRD, RED))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3s7_01_lag.png", fig_01_lag()), ("p3s7_02_retry.png", fig_02_retry()), ("p3s7_03_delete.png", fig_03_delete())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
