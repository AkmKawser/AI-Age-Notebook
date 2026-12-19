"""Alex Xu style diagrams for Step 7 (queues, workers, retries, rate limiting). Output: cache/alex_xu_diagrams/sbs_35..38 PNG."""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import (db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs,
                              mq_icon, service_box, barrier_box)

RED = "#DC2626"
YEL = "#FEF9C3"
YST = "#CA8A04"


def fig_35_sync_vs_async():
    w, h = 900, 560
    parts = [
        T(225, 36, "Before: all work inside the request", 18, 700, "#B91C1C"),
        T(675, 36, "After: slow work goes to a queue", 18, 700, GREEN),
        '<line x1="450" y1="20" x2="450" y2="540" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        user_box(70, 140, show_browser=False, show_mobile=True, label="Customer"),
        service_box(280, 140, "Backend", w=130, h=60),
        arrow(120, 140, 213, 140, "Order", BLUE, step=1, label_dy=-26),
        pill(280, 235, 220, "Save order  (50 ms)", "#DCFCE7", GREEN),
        pill(280, 285, 220, "Send email  (1.5 s)", "#FEE2E2", RED),
        pill(280, 335, 220, "Send SMS  (1 s)", "#FEE2E2", RED),
        pill(280, 385, 220, "Make PDF  (0.5 s)", "#FEE2E2", RED),
        pill(225, 500, 380, "Customer waits about 3 seconds", "#FEE2E2", RED),
        user_box(520, 140, show_browser=False, show_mobile=True, label="Customer"),
        service_box(700, 140, "Backend", w=120, h=60),
        arrow(570, 140, 638, 140, "Order", BLUE, step=1, label_dy=-26),
        pill(610, 240, 190, "Save order  (50 ms)", "#DCFCE7", GREEN),
        mq_icon(830, 290, "Queue"),
        arrow(745, 165, 800, 262, "Message", PURPLE, step=2, label_dx=-22, label_dy=-6),
        service_box(830, 440, "Workers\nemail, SMS, PDF", w=120, h=60),
        arrow(830, 352, 830, 408, "", PURPLE, step=3, label_dx=0),
        pill(675, 500, 380, "Customer waits about 0.1 seconds", "#DCFCE7", GREEN),
        T(450, 545, "Do the quick part now, queue the slow part for later", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_36_queue_workers():
    w, h = 900, 560
    parts = [
        server_icon(90, 280, "Backends", "producers"),
        mq_icon(320, 280, "Order queue"),
        service_box(590, 120, "Worker 1", w=130, h=54),
        service_box(590, 280, "Worker 2", w=130, h=54),
        service_box(590, 440, "Worker 3", w=130, h=54),
        service_box(820, 280, "Email, SMS,\nPDF tools", w=130, h=60),
        arrow(150, 280, 258, 280, "Put message", BLUE, step=1, label_dy=-26),
        arrow(380, 262, 525, 130, "Take one", GREEN, step=2, label_dx=-6, label_dy=-14),
        arrow(380, 280, 525, 280, "", GREEN),
        arrow(380, 298, 525, 430, "", GREEN),
        arrow(655, 130, 755, 262, "", SLATE),
        arrow(655, 280, 755, 280, "", SLATE),
        arrow(655, 430, 755, 298, "", SLATE),
        pill(320, 140, 250, "Backlog = messages waiting", YEL, YST),
        pill(590, 505, 330, "Done, so the message is deleted (ack)", "#DCFCE7", GREEN),
        mq_icon(320, 460, "Dead-letter queue"),
        arrow(320, 328, 320, 424, "Failed 5 times", RED, dashed=True, label_dx=62, label_dy=0),
        pill(740, 50, 300, "Add workers if the backlog grows", "#EDE9FE", PURPLE),
        T(450, 548, "The queue lets producers and workers run at different speeds", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_37_retries():
    w, h = 900, 560
    parts = [
        mq_icon(100, 110, "Queue"),
        service_box(350, 110, "Worker", w=130, h=54),
        service_box(640, 110, "Email provider\n(slow or down)", w=190, h=62),
        arrow(160, 105, 285, 105, "Take", GREEN, step=1, label_dy=-20),
        arrow(415, 95, 545, 95, "Send", BLUE, step=2, label_dy=-20),
        arrow(545, 128, 415, 128, "Error", RED, dashed=True, label_dy=24),
        B(90, 330, 130, 70, ["Try 1", "fails"], fill="#FEE2E2", stroke=RED),
        B(265, 330, 130, 70, ["Try 2", "fails"], fill="#FEE2E2", stroke=RED),
        B(440, 330, 130, 70, ["Try 3", "fails"], fill="#FEE2E2", stroke=RED),
        B(615, 330, 130, 70, ["Try 4", "fails"], fill="#FEE2E2", stroke=RED),
        B(790, 330, 130, 70, ["Try 5", "fails"], fill="#FEE2E2", stroke=RED),
        arrow(155, 330, 200, 330, "1 s", PURPLE, label_dy=-30),
        arrow(330, 330, 375, 330, "2 s", PURPLE, label_dy=-30),
        arrow(505, 330, 550, 330, "4 s", PURPLE, label_dy=-30),
        arrow(680, 330, 725, 330, "8 s", PURPLE, label_dy=-30),
        mq_icon(790, 480, "Dead-letter queue"),
        arrow(790, 368, 790, 444, "Give up", RED, dashed=True, label_dx=50, label_dy=0),
        pill(250, 440, 400, "Wait longer each time (backoff)", "#EDE9FE", PURPLE),
        pill(250, 490, 400, "Add a random bit so retries spread out (jitter)", YEL, YST),
        T(450, 548, "Retry later and later, then park the message for a human", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_38_rate_limit():
    w, h = 900, 560
    parts = [
        user_box(80, 120, show_browser=False, show_mobile=True, label="Customer"),
        user_box(80, 280, show_browser=False, show_mobile=True, label="Heavy user"),
        server_icon(80, 440, "Bot", "1,000 requests/s"),
        barrier_box(340, 280, h=320, label="Rate limiter"),
        server_icon(640, 200, "Backends", "protected"),
        arrow(135, 120, 326, 200, "Allowed", GREEN, step=1, label_dy=-12),
        arrow(135, 280, 326, 262, "Allowed", GREEN),
        arrow(135, 440, 326, 330, "Blocked: 429", RED, dashed=True, label_dx=-6, label_dy=26),
        arrow(356, 230, 575, 205, "", GREEN, step=2),
        pill(640, 370, 400, "Bucket holds 100 tokens, refills 10 each second", YEL, YST),
        pill(640, 420, 400, "Each request takes one token", "#DCFCE7", GREEN),
        pill(640, 470, 400, "No token: reply 429 and Retry-After", "#FEE2E2", RED),
        T(450, 545, "The limiter says no early, so the backends keep serving fairly", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_35_sync_vs_async.png", fig_35_sync_vs_async()),
             ("sbs_36_queue_workers.png", fig_36_queue_workers()),
             ("sbs_37_retries.png", fig_37_retries()),
             ("sbs_38_rate_limit.png", fig_38_rate_limit())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
