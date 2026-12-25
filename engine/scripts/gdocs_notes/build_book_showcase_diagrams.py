"""Book-wide Alex Xu diagram showcase (Chapters 4-15 primitives)."""

import asyncio
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    barrier_box,
    bucket_icon,
    cache_cluster_icon,
    cdn_icon,
    db_cluster_icon,
    elbow_arrow,
    hash_ring,
    load_balancer_icon,
    mq_icon,
    render_alex_xu_specs,
    sequence_diagram,
    server_cluster_icon,
    service_box,
    tier_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts\cache\alex_xu_diagrams")


def fig_rate_limiter_and_clusters():
    """Clone of Chapters 4 & 14/15: Rate Limiter Barrier + API Cluster + Storage/Cache."""
    w, h = 1040, 560
    parts = [
        tier_box(420, 75, 575, 420, "Backend & Data Tier"),
        user_box(130, 270, show_tv=True),
        barrier_box(315, 270, h=220, label="Rate limiter"),
        server_cluster_icon(530, 270, "API servers"),
        cache_cluster_icon(740, 165, "Metadata Cache"),
        db_cluster_icon(740, 375, "Metadata DB"),
        bucket_icon(915, 270, "Cloud storage"),
        arrow(238, 225, 304, 225, "Allowed", COLORS["arrow_blue"], label_dy=-14),
        arrow(238, 315, 304, 315, "429: Too many requests", COLORS["arrow_red"], error_x=True, label_dy=24),
        arrow(326, 270, 480, 270, "", COLORS["arrow_blue"]),
        arrow(580, 240, 686, 175, "Read", COLORS["arrow_green"]),
        arrow(580, 300, 686, 365, "Write", COLORS["arrow_blue"]),
        elbow_arrow([(530, 322), (530, 450), (915, 450), (915, 325)], "Upload Blob", COLORS["arrow_slate"], label_pos=(722, 438)),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Chapters 4, 14 & 15: Rate Limiter, API Cluster & Cloud Storage"), w, h


def fig_consistent_hashing():
    """Clone of Chapter 5 (Figure 5-6): Consistent Hashing Ring."""
    w, h = 980, 520
    parts = [
        hash_ring(490, 275, radius=165),
        service_box(135, 145, "server 0", w=120, h=42, stroke="#A78BFA", fill="#F5F3FF"),
        service_box(135, 210, "server 1", w=120, h=42, stroke="#2DD4BF", fill="#F0FDFA"),
        service_box(135, 275, "server 2", w=120, h=42, stroke="#F472B6", fill="#FDF2F8"),
        service_box(135, 340, "server 3", w=120, h=42, stroke="#FBBF24", fill="#FFFBEB"),
        service_box(845, 240, "Clockwise lookup\nk0 -> s0\nk1 -> s1", w=190, h=96, stroke="#64748B", fill="#F8FAFC"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Chapter 5: Consistent Hashing Ring"), w, h


def fig_long_polling_sequence():
    """Clone of Chapter 12 (Figure 12-4): Long Polling Sequence Diagram."""
    return sequence_diagram(
        ["Client", "Server"],
        [
            (0, 1, "New messages?", COLORS["arrow_slate"]),
            (1, 0, "Yes. Return new messages", COLORS["arrow_green"]),
            (0, 0, "connection closed", COLORS["muted"]),
            (0, 1, "New messages? (Wait...)", COLORS["arrow_slate"]),
            (1, 0, "Timeout", COLORS["arrow_red"]),
        ],
        title="Chapter 12: Long Polling Sequence",
    )


def main() -> None:
    specs = [
        ("book_showcase_rate_limiter_clusters.png", fig_rate_limiter_and_clusters()),
        ("book_showcase_consistent_hashing.png", fig_consistent_hashing()),
        ("book_showcase_sequence_diagram.png", fig_long_polling_sequence()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
