"""Alex Xu style diagrams for Case Study 4, Step 2 (persistent connections). Output: p4s2_*.png"""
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
LPU = "#EDE9FE"


def box(x, y, w, h, text, fill, stroke, size=13, sub=None):
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="3"/>']
    if sub:
        s.append(T(x + w / 2, y + h / 2 - 3, text, size, 700, SLATE))
        s.append(T(x + w / 2, y + h / 2 + 16, sub, 11, 400, MUTED))
    else:
        s.append(T(x + w / 2, y + h / 2 + 5, text, size, 700, SLATE))
    return "".join(s)


def lane(parts, y, label):
    parts.append(f'<line x1="150" y1="{y}" x2="860" y2="{y}" stroke="#94A3B8" stroke-width="3"/>')
    parts.append(T(75, y + 5, label, 15, 700, SLATE))


def fig_01_handshake():
    w, h = 900, 640
    parts = [T(450, 34, "One handshake, then a line that stays open in both directions", 16, 700, SLATE)]
    lane(parts, 130, "Phone")
    lane(parts, 330, "Gateway")
    # phases
    xs = [200, 330, 470, 600, 740]
    labels = ["TCP + TLS", "HTTP Upgrade", "101 Switching", "Frames both ways", "Ping / Pong"]
    for x, lb in zip(xs, labels):
        parts.append(T(x, 96, lb, 12, 700, MUTED))
    parts.append(arrow(200, 135, 200, 325, "", "#94A3B8"))
    parts.append(arrow(330, 135, 330, 325, "", BLUE))
    parts.append(arrow(470, 325, 470, 135, "", GREEN))
    parts.append(arrow(580, 135, 580, 325, "", GREEN))
    parts.append(arrow(620, 325, 620, 135, "", GREEN))
    parts.append(arrow(720, 135, 720, 325, "", PURPLE))
    parts.append(arrow(760, 325, 760, 135, "", PURPLE))
    parts.append(T(262, 232, "token", 12, 700, BLUE)); parts.append(T(262, 250, "+ last seq", 12, 700, BLUE))
    parts.append(T(425, 232, "accepted", 12, 700, GREEN))
    parts.append(T(668, 232, "send", 12, 700, GREEN)); parts.append(T(668, 250, "deliver", 12, 700, GREEN))
    parts.append(T(810, 232, "2 bytes", 12, 700, PURPLE)); parts.append(T(810, 250, "each", 12, 700, PURPLE))
    parts += [
        box(80, 395, 380, 70, "Cost paid once per connection", LBL, BLUE, 14, "TLS handshake, token check, about 3 KB"),
        box(480, 395, 340, 70, "Cost per message after that", LGR, GREEN, 14, "a frame header of 2 to 14 bytes"),
        pill(450, 515, 820, "The 800 bytes of headers and the token check that long polling repeated now happen once", YEL, YST),
        T(450, 590, "From here, either side can speak first, at any time", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_layers():
    w, h = 900, 640
    parts = [T(450, 34, "The gateway layer sits between the phones and the chat services", 16, 700, SLATE)]
    parts.append(box(30, 90, 140, 90, "20 million", LBL, BLUE, 15, "phones"))
    parts.append(box(235, 105, 130, 60, "Load balancer", GRY, "#64748B", 13, "least connections"))
    for i in range(3):
        parts.append(box(430, 70 + i * 70, 150, 56, f"Gateway {i + 1}", LGR, GREEN, 13, "100,000 sockets"))
    parts.append(T(505, 290, "... about 250 gateways", 12, 700, MUTED))
    parts.append(box(650, 90, 220, 70, "Session store", LPU, PURPLE, 14, "user -> gateway, 2 GB"))
    parts.append(box(650, 190, 220, 70, "Chat service", LBL, BLUE, 14, "validate, store, route"))
    parts.append(box(650, 290, 220, 70, "Message database", YEL, YST, 14, "3 nodes, sharded by chat"))
    parts.append(arrow(170, 135, 235, 135, "", SLATE))
    for i in range(3):
        parts.append(arrow(365, 135, 430, 98 + i * 70, "", SLATE))
    parts.append(arrow(580, 98, 650, 125, "", PURPLE))
    parts.append(arrow(580, 168, 650, 225, "", BLUE))
    parts.append(arrow(760, 260, 760, 290, "", YST))
    parts += [
        pill(450, 420, 820, "Gateways hold sockets and nothing else: no business rules, no message storage", LGR, GREEN),
        pill(450, 475, 820, "The session store answers one question: which gateway holds this user right now?", LPU, PURPLE),
        pill(450, 530, 820, "Chat services stay stateless, so they scale and restart freely", LBL, BLUE),
        T(450, 600, "State lives in two places only: the sockets and the session store", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_route():
    w, h = 900, 640
    parts = [T(450, 34, "Routing one message: Ana on gateway 1, Ben on gateway 7", 16, 700, SLATE)]
    parts.append(box(30, 100, 110, 60, "Ana", LBL, BLUE, 14))
    parts.append(box(190, 100, 150, 60, "Gateway 1", LGR, GREEN, 14))
    parts.append(box(400, 100, 150, 60, "Chat service", LBL, BLUE, 14))
    parts.append(box(610, 100, 150, 60, "Message DB", YEL, YST, 14))
    parts.append(box(400, 280, 150, 60, "Session store", LPU, PURPLE, 14))
    parts.append(box(190, 440, 150, 60, "Gateway 7", LGR, GREEN, 14))
    parts.append(box(30, 440, 110, 60, "Ben", LBL, BLUE, 14))
    parts.append(arrow(140, 130, 190, 130, "", SLATE))
    parts.append(arrow(340, 130, 400, 130, "", SLATE))
    parts.append(arrow(550, 130, 610, 130, "", YST))
    parts.append(arrow(475, 160, 475, 280, "", PURPLE))
    parts.append(arrow(400, 340, 300, 440, "", PURPLE))
    parts.append(arrow(190, 470, 140, 470, "", GREEN))
    for x, y, n in [(165, 90, "1"), (370, 90, "2"), (580, 90, "3"), (490, 225, "4"), (330, 395, "5"), (165, 505, "6")]:
        parts.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{RED}"/>' + T(x, y + 5, n, 13, 700, "#FFFFFF"))
    parts += [
        pill(450, 545, 820, "1 send  2 forward  3 store  4 look up Ben  5 push to gateway 7  6 write to Ben's socket", YEL, YST),
        T(450, 610, "If Ben has no socket, step 5 is skipped and the message waits in the database (Step 4)", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_04_cost():
    w, h = 900, 560
    parts = [T(450, 34, "Network overhead for 20 million connected phones, bytes a second (log scale)", 16, 700, SLATE)]
    rows = [("Short poll, 5 s", 3_200_000_000, RED, LRD, "3.2 GB/s"), ("Long poll, 30 s hold", 540_000_000, YST, YEL, "540 MB/s"),
            ("WebSocket heartbeat, 30 s", 1_300_000, GREEN, LGR, "1.3 MB/s")]
    for i, (name, val, stroke, fill, lab) in enumerate(rows):
        y = 90 + i * 95
        wd = (math.log10(val) - 5.5) * 125
        parts.append(T(40, y + 38, name, 14, 700, SLATE).replace('text-anchor="middle"', 'text-anchor="start"'))
        parts.append(f'<rect x="300" y="{y}" width="{wd:.0f}" height="56" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(300 + wd / 2, y + 35, lab, 16, 700, SLATE))
    parts += [
        pill(450, 420, 820, "Same 670,000 small packets a second on the wire, but 400 times fewer bytes than long polling", LGR, GREEN),
        T(450, 500, "The line stays open, so the headers are paid once, not every 30 seconds", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p4s2_01_handshake.png", fig_01_handshake()),
             ("p4s2_02_layers.png", fig_02_layers()),
             ("p4s2_03_route.png", fig_03_route()),
             ("p4s2_04_cost.png", fig_04_cost())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
