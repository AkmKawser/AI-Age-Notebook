"""Exact Alex Xu Chapter 1 clone diagrams (Figures 1-1, 1-4, and 1-15)."""

import asyncio
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    cache_icon,
    cdn_icon,
    db_icon,
    dns_icon,
    load_balancer_icon,
    mq_icon,
    nosql_icon,
    render_alex_xu_specs,
    server_icon,
    tier_box,
    tools_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts\cache\alex_xu_diagrams")


def fig_1_1_single_server():
    """Clone of Figure 1-1 / 1-2: User -> DNS -> Single Web Server -> Database."""
    w, h = 1024, 520
    parts = [
        tier_box(485, 85, 480, 360, "Single Server Setup"),
        user_box(145, 265),
        dns_icon(325, 115),
        server_icon(600, 265, "Web server", "IP: 15.125.23.214"),
        db_icon(855, 265, "Database"),
        arrow(200, 200, 292, 132, "www.mysite.com", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(228, 265, 566, 265, "HTTP request", COLORS["arrow_blue"], step=2, label_dy=-14),
        arrow(636, 265, 818, 265, "SQL Read / Write", COLORS["arrow_green"], bidirectional=True, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Figure 1-1 / 1-2: Single Server & Database Separation"), w, h


def fig_1_4_lb_and_db_replication():
    """Clone of Figure 1-4 / 1-5: Load Balancer + Web Tier + Master/Slave DB."""
    w, h = 1024, 560
    parts = [
        tier_box(495, 75, 195, 415, "Web tier"),
        tier_box(720, 75, 265, 415, "Data tier"),
        user_box(130, 275),
        dns_icon(240, 110),
        load_balancer_icon(360, 275, "Load balancer"),
        server_icon(592, 175, "Server 1", "Private IP: 10.0.0.1"),
        server_icon(592, 365, "Server 2", "Private IP: 10.0.0.2"),
        db_icon(852, 175, "Master DB", "Writes"),
        db_icon(852, 365, "Slave DB", "Reads"),
        arrow(182, 210, 222, 145, "DNS", COLORS["arrow_blue"], step=1, label_dy=-10),
        arrow(214, 275, 322, 275, "Public IP", COLORS["arrow_blue"], step=2, label_dy=-14),
        arrow(395, 255, 560, 185, "", COLORS["arrow_slate"]),
        arrow(395, 295, 560, 355, "", COLORS["arrow_slate"]),
        arrow(626, 175, 814, 175, "Write", COLORS["arrow_blue"]),
        arrow(626, 365, 814, 365, "Read", COLORS["arrow_green"]),
        arrow(852, 232, 852, 325, "Replicate", COLORS["arrow_slate"], dashed=True, label_dx=46, label_dy=0),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Figure 1-4 / 1-5: Load Balancer & Master-Slave Replication"), w, h


def fig_1_15_full_architecture():
    """Clone of Figure 1-15: Multi-Tier Architecture with CDN, Cache, MQ, NoSQL & Sharded DB."""
    w, h = 1080, 640
    parts = [
        tier_box(390, 68, 210, 415, "Web tier"),
        tier_box(630, 68, 415, 515, "Data & Async tier"),
        user_box(115, 260),
        dns_icon(115, 105),
        cdn_icon(255, 115, "CDN"),
        load_balancer_icon(255, 260, "Load balancer"),
        tools_box(135, 485),
        server_icon(495, 165, "Web server 1"),
        server_icon(495, 345, "Web server 2"),
        cache_icon(735, 130, "Cache"),
        db_icon(945, 130, "Shard 1 DB"),
        db_icon(945, 285, "Shard 2 DB"),
        nosql_icon(735, 285, "NoSQL", "Sessions"),
        mq_icon(735, 445, "Message Queue"),
        server_icon(945, 445, "Workers"),
        arrow(115, 195, 115, 142, "", COLORS["arrow_blue"]),
        arrow(175, 200, 222, 140, "Static", COLORS["arrow_green"], label_dy=-12),
        arrow(196, 260, 218, 260, "", COLORS["arrow_blue"]),
        arrow(290, 245, 462, 175, "", COLORS["arrow_slate"]),
        arrow(290, 275, 462, 335, "", COLORS["arrow_slate"]),
        arrow(530, 155, 698, 135, "Read", COLORS["arrow_green"]),
        arrow(530, 190, 698, 275, "Session", COLORS["arrow_purple"]),
        arrow(772, 130, 908, 130, "Miss", COLORS["arrow_blue"], label_dy=-12),
        arrow(530, 360, 670, 435, "Publish", COLORS["arrow_blue"], label_dy=-10),
        arrow(798, 445, 912, 445, "Subscribe", COLORS["arrow_slate"], dashed=True, label_dy=-12),
        arrow(945, 405, 945, 340, "Write", COLORS["arrow_blue"], label_dx=32, label_dy=0),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Figure 1-15: Full Multi-Tier System Architecture"), w, h


def main() -> None:
    specs = [
        ("fig_1_1_single_server.png", fig_1_1_single_server()),
        ("fig_1_4_lb_db_replication.png", fig_1_4_lb_and_db_replication()),
        ("fig_1_15_full_architecture.png", fig_1_15_full_architecture()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
