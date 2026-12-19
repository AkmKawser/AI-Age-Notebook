"""Alex Xu style diagrams for Step 6 (replication and sharding). Output: cache/alex_xu_diagrams/sbs_31..34 PNG."""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs

RED = "#DC2626"


def fig_31_leader_followers():
    w, h = 900, 560
    parts = [
        server_icon(110, 280, "Backends", "3 servers"),
        tier_box(330, 60, 520, 440, "Database group", label_pos="top"),
        db_icon(480, 140, "Leader", "takes all writes"),
        db_icon(480, 290, "Follower 1", "copy, read only"),
        db_icon(480, 440, "Follower 2", "copy, read only"),
        arrow(170, 250, 420, 150, "Writes", BLUE, step=1, label_dy=-22),
        arrow(170, 285, 420, 285, "Reads", GREEN, step=2, label_dy=-16),
        arrow(170, 320, 420, 430, "Reads", GREEN, step=2, label_dy=24),
        arrow(540, 170, 540, 250, "", PURPLE, dashed=True),
        arrow(580, 170, 580, 400, "", PURPLE, dashed=True),
        pill(760, 215, 200, "Leader copies every change", "#EDE9FE", PURPLE),
        pill(760, 365, 200, "Reads spread over copies", "#DCFCE7", GREEN),
        T(450, 540, "One leader writes; followers keep copies and answer reads", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_32_replication_lag():
    w, h = 900, 560
    parts = [
        user_box(100, 130, show_browser=False, show_mobile=True, label="Sam"),
        db_icon(480, 130, "Leader", "order saved"),
        db_icon(480, 400, "Follower", "copy not updated yet"),
        user_box(100, 400, show_browser=False, show_mobile=True, label="Sam, 1 second later"),
        arrow(160, 130, 420, 130, "Place order", BLUE, step=1, label_dy=-22),
        arrow(480, 190, 480, 340, "Copy on its way", PURPLE, dashed=True, step=2, label_dx=80, label_dy=0),
        arrow(160, 400, 420, 400, "My orders?", GREEN, step=3, label_dy=-22),
        arrow(420, 428, 160, 428, "Empty list", RED, dashed=True, step=4, label_dy=24),
        pill(760, 130, 190, "Leader has the order", "#DCFCE7", GREEN),
        pill(760, 400, 190, "Follower is behind", "#FEE2E2", RED),
        pill(760, 265, 190, "Gap = replication lag", "#FEF9C3", "#CA8A04"),
        T(450, 540, "A read from a copy can be a moment behind the leader", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_33_failover():
    w, h = 900, 560
    parts = [
        T(225, 36, "Before", 19, 700, "#B91C1C"),
        T(675, 36, "After the failover", 19, 700, GREEN),
        '<line x1="450" y1="20" x2="450" y2="540" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        db_icon(225, 130, "Leader", "stopped"),
        db_icon(110, 360, "Follower 1", ""),
        db_icon(340, 360, "Follower 2", ""),
        arrow(225, 190, 225, 190, "", RED),
        pill(225, 235, 170, "Health check fails", "#FEE2E2", RED),
        arrow(190, 250, 120, 310, "", PURPLE, dashed=True),
        arrow(260, 250, 330, 310, "", PURPLE, dashed=True),
        pill(225, 470, 330, "Writes fail until someone acts", "#FEE2E2", RED),
        db_icon(675, 130, "Follower 1", "now the leader"),
        db_icon(790, 360, "Follower 2", "follows new leader"),
        db_icon(560, 360, "Old leader", "rejoins as follower"),
        arrow(675, 190, 675, 190, "", GREEN),
        pill(675, 235, 200, "Promoted", "#DCFCE7", GREEN),
        arrow(710, 250, 770, 310, "", GREEN, step=1),
        arrow(640, 250, 580, 310, "", PURPLE, dashed=True, step=2),
        pill(675, 470, 330, "Servers use the new leader", "#DCFCE7", GREEN),
        T(450, 540, "Detect the failure, promote a copy, point everyone at it", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_34_sharding():
    w, h = 900, 560
    parts = [
        server_icon(90, 280, "Backends", ""),
        B(300, 280, 160, 80, ["Shard rule", "by city"], fill="#F0FDF4", stroke=GREEN, size=16),
        db_icon(640, 100, "Shard A", "Dhaka orders"),
        db_icon(640, 280, "Shard B", "Chattogram orders"),
        db_icon(640, 460, "Shard C", "Sylhet orders"),
        arrow(150, 280, 215, 280, "", BLUE, step=1),
        arrow(385, 255, 580, 120, "", GREEN, step=2),
        arrow(385, 280, 580, 280, "", GREEN),
        arrow(385, 305, 580, 445, "", GREEN),
        pill(800, 100, 170, "Hot: 70 percent", "#FEE2E2", RED),
        pill(800, 280, 170, "Calm", "#DCFCE7", GREEN),
        pill(800, 460, 170, "Calm", "#DCFCE7", GREEN),
        T(450, 545, "Each shard holds a slice of the data; the rule picks the slice", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_31_leader_followers.png", fig_31_leader_followers()),
             ("sbs_32_replication_lag.png", fig_32_replication_lag()),
             ("sbs_33_failover.png", fig_33_failover()),
             ("sbs_34_sharding.png", fig_34_sharding())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
