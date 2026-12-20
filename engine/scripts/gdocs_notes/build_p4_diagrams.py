"""Alex Xu style diagrams for Project 4 problem note (PingChat, chat and messaging). Output: p4_*.png"""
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


def fig_p4_01_flow():
    w, h = 900, 620
    parts = [T(450, 34, "A chat has two paths: send a message and receive a message, and both must be instant", 16, 700, SLATE)]
    parts.append(user_box(80, 190, show_browser=False, show_mobile=True, label="Sender"))
    parts.append(service_box(400, 190, "Chat server", w=170, h=60))
    parts.append(db_icon(740, 190, "Messages table"))
    parts.append(arrow(135, 175, 313, 175, "", BLUE))
    parts.append(arrow(487, 175, 685, 175, "", BLUE))
    parts.append(user_box(80, 400, show_browser=False, show_mobile=True, label="Receiver"))
    parts.append(service_box(400, 400, "Chat server", w=170, h=60))
    parts.append(db_icon(740, 400, "Messages for me"))
    parts.append(arrow(313, 410, 135, 410, "", GREEN))
    parts.append(arrow(685, 410, 487, 410, "", GREEN))
    parts += [
        pill(450, 85, 520, "1. Send: one person writes one message", LBL, BLUE),
        pill(450, 310, 620, "2. Receive: the other phone must hear about it at once", LGR, GREEN),
        pill(450, 530, 800, "The server cannot call a phone. The phone must keep a line open or keep asking", YEL, YST),
        T(450, 595, "Everything in Project 4 follows from this one problem: how does the server reach the phone?", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_p4_02_numbers():
    w, h = 900, 560
    parts = [T(450, 34, "From users to hardware: the estimate chain (illustrative)", 17, 700, SLATE)]
    row1 = [("50 million", "daily active users", LBL, BLUE), ("about 20 million", "connected at the same time", LBL, BLUE),
            ("about 23,000", "messages per second", LGR, GREEN), ("about 70,000", "messages at peak (x3)", LGR, GREEN)]
    for i, (a, b, fill, stroke) in enumerate(row1):
        x = 120 + i * 220
        parts.append(f'<rect x="{x - 95}" y="90" width="190" height="100" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 135, a, 17, 700, SLATE))
        parts.append(T(x, 165, b, 12, 400, SLATE))
        if i < 3:
            parts.append(arrow(x + 97, 140, x + 123, 140, "", BLUE))
    row2 = [("100,000", "connections per gateway", YEL, YST), ("about 250", "gateway servers (with room)", YEL, YST),
            ("about 670,000", "heartbeat pings per second", LRD, RED), ("1,000", "deliveries for one group message", LRD, RED)]
    for i, (a, b, fill, stroke) in enumerate(row2):
        x = 120 + i * 220
        parts.append(f'<rect x="{x - 95}" y="260" width="190" height="100" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 305, a, 17, 700, SLATE))
        parts.append(T(x, 335, b, 12, 400, SLATE))
        if i < 3:
            parts.append(arrow(x + 97, 310, x + 123, 310, "", PURPLE))
    parts += [
        pill(450, 420, 800, "The messages are easy. Holding 20 million open lines is the whole problem", LRD, RED),
        pill(450, 470, 800, "A connection costs memory all day, even when nobody types", LBL, BLUE),
        T(450, 530, "Estimate first, then choose: open connections decide the design", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_p4_03_roadmap():
    w, h = 900, 600
    parts = [T(450, 34, "Project 4 roadmap: eight steps, each answers one new question", 17, 700, SLATE)]
    steps = [("Step 1", "Polling", "Ask again and\nagain, long poll", LBL, BLUE),
             ("Step 2", "Connections", "WebSocket\ngateways", LGR, GREEN),
             ("Step 3", "Order", "Ids and order\nper chat", YEL, YST),
             ("Step 4", "Delivery", "Acks, retries,\noffline sync", "#EDE9FE", PURPLE),
             ("Step 5", "Groups", "Fan-out to\nmany members", LBL, BLUE),
             ("Step 6", "Presence", "Online, typing,\nlast seen", LGR, GREEN),
             ("Step 7", "Encryption", "End-to-end\nkeys", YEL, YST),
             ("Step 8", "Ship and prove", "Soak test, failures,\ncost, review", LRD, RED)]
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
        pill(450, 470, 820, "Reused from earlier projects: cache, queues, sharding, CI/CD. Only the difference is written out", LBL, BLUE),
        pill(450, 520, 820, "New here: persistent connections, per-chat order, delivery receipts, presence, encryption", LGR, GREEN),
        T(450, 575, "A topic is taught in full once, in its home project", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p4_01_flow.png", fig_p4_01_flow()),
             ("p4_02_numbers.png", fig_p4_02_numbers()),
             ("p4_03_roadmap.png", fig_p4_03_roadmap())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
