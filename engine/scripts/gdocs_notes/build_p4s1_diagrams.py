"""Alex Xu style diagrams for Project 4, Step 1 (polling). Output: p4s1_*.png"""
import asyncio
import math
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
GRY = "#E2E8F0"


def lane(parts, y, label):
    parts.append(f'<line x1="150" y1="{y}" x2="860" y2="{y}" stroke="#94A3B8" stroke-width="3"/>')
    parts.append(T(75, y + 5, label, 15, 700, SLATE))


def fig_01_short():
    w, h = 900, 600
    parts = [T(450, 34, "Short polling: the phone asks every 5 seconds, and most answers are empty", 16, 700, SLATE)]
    lane(parts, 170, "Phone")
    lane(parts, 330, "Server")
    xs = [170 + i * 140 for i in range(5)]
    for i, x in enumerate(xs):
        got = (i == 3)
        col = GREEN if got else "#94A3B8"
        fill = LGR if got else GRY
        parts.append(f'<rect x="{x - 40}" y="140" width="80" height="60" rx="10" fill="{fill}" stroke="{col}" stroke-width="3"/>')
        parts.append(T(x, 176, "Any news?", 12, 700, SLATE))
        parts.append(arrow(x, 205, x, 305, "", col))
        parts.append(T(x + 38, 258, "empty" if not got else "1 message", 12, 700, GREEN if got else MUTED))
        parts.append(T(x, 128, f"{i * 5} s", 12, 400, MUTED))
    parts.append(f'<circle cx="{170 + 3 * 140 - 55}" cy="330" r="12" fill="{RED}"/>')
    parts.append(T(170 + 3 * 140 - 55, 372, "message arrives", 13, 700, RED))
    parts.append(T(170 + 3 * 140 - 55, 392, "at 11 s", 13, 700, RED))
    parts += [
        pill(450, 450, 820, "The message waited 4 seconds in the server. On average a message waits half the interval", LRD, RED),
        pill(450, 505, 820, "Four of five asks were wasted, and each one costs a full request with headers", YEL, YST),
        T(450, 575, "A shorter interval means less delay but even more empty requests", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_long():
    w, h = 900, 600
    parts = [T(450, 34, "Long polling: the server holds the question until there is an answer", 16, 700, SLATE)]
    lane(parts, 170, "Phone")
    lane(parts, 330, "Server")
    # held request 1: 170..560 ; answered at 560 ; request 2 starts immediately
    parts.append(f'<rect x="170" y="140" width="390" height="60" rx="10" fill="{LBL}" stroke="{BLUE}" stroke-width="3"/>')
    parts.append(T(365, 176, "Request 1 is held open (waiting)", 13, 700, SLATE))
    parts.append(f'<rect x="570" y="140" width="270" height="60" rx="10" fill="{LBL}" stroke="{BLUE}" stroke-width="3"/>')
    parts.append(T(705, 176, "Request 2 starts at once", 13, 700, SLATE))
    parts.append(f'<circle cx="560" cy="330" r="12" fill="{RED}"/>')
    parts.append(T(560, 372, "message arrives at 11 s", 13, 700, RED))
    parts.append(arrow(560, 305, 560, 205, "", GREEN))
    parts.append(T(640, 262, "answer: 1 message", 13, 700, GREEN))
    parts.append(T(170, 128, "0 s", 12, 400, MUTED))
    parts.append(T(560, 128, "11 s", 12, 400, MUTED))
    parts += [
        pill(450, 450, 820, "The message is delivered the moment it arrives: delay is a few milliseconds", LGR, GREEN),
        pill(450, 505, 820, "Empty requests vanish, but each waiting phone now holds a connection on the server", YEL, YST),
        T(450, 575, "The server must keep 20 million waiting requests in memory", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_cost():
    w, h = 900, 560
    parts = [T(450, 34, "Requests per second for 20 million connected phones (log scale)", 17, 700, SLATE)]
    rows = [("Short poll, every 1 s", 20_000_000, RED, LRD), ("Short poll, every 5 s", 4_000_000, YST, YEL),
            ("Long poll, 30 s hold", 666_667, BLUE, LBL), ("Open line heartbeat, 30 s", 666_667, GREEN, LGR)]
    for i, (name, val, stroke, fill) in enumerate(rows):
        y = 90 + i * 85
        wd = (math.log10(val) - 4.5) * 190
        parts.append(T(40, y + 38, name, 14, 700, SLATE).replace('text-anchor="middle"', 'text-anchor="start"'))
        parts.append(f'<rect x="290" y="{y}" width="{wd:.0f}" height="56" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        label = f"{val / 1_000_000:.0f} million" if val >= 1_000_000 else "about 670,000"
        parts.append(T(290 + wd / 2, y + 35, label, 16, 700, SLATE))
    parts += [
        pill(450, 450, 820, "The last two bars are equal in count, but a heartbeat is 2 bytes and a long poll is about 800 bytes", LBL, BLUE),
        T(450, 520, "Cheaper requests, not fewer requests, is what the next step buys", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p4s1_01_short.png", fig_01_short()),
             ("p4s1_02_long.png", fig_02_long()),
             ("p4s1_03_cost.png", fig_03_cost())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
