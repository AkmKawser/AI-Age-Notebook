"""Alex Xu style diagrams for Fundamentals -> Data (It's All About Data)."""

import asyncio
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    db_icon,
    mq_icon,
    render_alex_xu_specs,
    server_cluster_icon,
    service_box,
    tier_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(
    r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts\cache\alex_xu_diagrams"
)

BLUE_FILL, BLUE_STROKE = "#EFF6FF", COLORS["db_stroke"]
TEAL_FILL, TEAL_STROKE = COLORS["user_fill"], COLORS["user_stroke"]
PURP_FILL, PURP_STROKE = COLORS["tools_fill"], COLORS["tools_stroke"]
RED_FILL, RED_STROKE = "#FEF2F2", COLORS["arrow_red"]


def fig_data_01_req_server_db():
    """Stage 1: It's All About Data — Client -> Server -> Database -> Response."""
    w, h = 1040, 450
    parts = [
        tier_box(45, 78, 950, 325, "Stage 1: Every Backend Component Simply Moves & Stores Data"),
        user_box(140, 195),
        service_box(445, 195, "API Server\n(Event Loop + Validation)", 220, 84, BLUE_FILL, BLUE_STROKE),
        db_icon(820, 180, "Database Server"),
        service_box(820, 318, "WAL + B+ Tree + Disk\n(Persistent Storage)", 220, 64, PURP_FILL, PURP_STROKE),
        arrow(220, 173, 335, 173, "1. Request Data (JSON)", COLORS["arrow_blue"], label_dy=-14),
        arrow(555, 173, 768, 173, "2. Validated Data", COLORS["arrow_green"], label_dy=-14),
        arrow(768, 217, 555, 217, "3. Queried Data", COLORS["arrow_slate"], dashed=True, label_dy=18),
        arrow(335, 217, 220, 217, "4. Response Data", COLORS["arrow_blue"], dashed=True, label_dy=18),
        arrow(820, 236, 820, 286, "writes", COLORS["arrow_purple"], label_dx=36),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 1: Request, Server & Database Seen Through Data Flow"), w, h


def fig_data_02_rate_limit_queue_parallel():
    """Stage 2: Rate Limiter Wall -> FIFO Queue -> Horizontal Worker Pool."""
    w, h = 1040, 390
    parts = [
        tier_box(45, 82, 950, 255, "Stage 2: Controlling High-Volume Data (Rate Limit -> Queue -> Parallelism)"),
        user_box(135, 200),
        service_box(360, 200, "Rate Limiter\n(Counter Wall:\n10 req/sec cap)", 175, 92, RED_FILL, RED_STROKE),
        mq_icon(595, 200, "Async Queue (FIFO)"),
        server_cluster_icon(885, 200, "Worker Pool (3x)"),
        arrow(215, 200, 272, 200, "1. Spike", COLORS["arrow_red"], label_dy=-14),
        arrow(448, 200, 535, 200, "2. Allowed", COLORS["arrow_blue"], label_dy=-14),
        arrow(656, 200, 805, 200, "3. Drains 3x parallel", COLORS["arrow_green"], label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 2: Routing Burst Data with Rate Limiting, Queues & Parallel Workers"), w, h


def fig_data_03_indexing_btree_vs_scan():
    """Stage 3: Unsorted Full Scan O(N) vs. B+ Tree & Reverse Index O(log N) / O(1)."""
    w, h = 1040, 500
    # Left and Right tier_box symmetrically aligned: y=78..452 (h=374)
    parts = [
        tier_box(45, 78, 450, 375, "Before: Unsorted Data (Full Table Scan)"),
        tier_box(545, 78, 450, 375, "After: B+ Tree & Reverse Hash Index"),
        service_box(270, 178, "Query: WHERE name='Piyush'\nScans 1,000 random pages O(N)", 360, 84, RED_FILL, RED_STROKE),
        service_box(270, 336, "Slow Disk Read Bottleneck\n(Every query reads whole table)", 360, 84, RED_FILL, RED_STROKE),
        arrow(270, 220, 270, 294, "full scan", COLORS["arrow_red"], label_dx=44),
        service_box(770, 152, "Primary Index (Name -> Phone)\nB+ Tree jumps in O(log N)", 360, 70, TEAL_FILL, TEAL_STROKE),
        service_box(770, 252, "Reverse Index (Phone -> Name)\nTruecaller lookup in O(log N)/O(1)", 360, 70, BLUE_FILL, BLUE_STROKE),
        db_icon(770, 368, "Fast Page Fetch"),
        arrow(770, 187, 770, 217, "", COLORS["arrow_green"]),
        arrow(770, 287, 770, 322, "1-2 pages", COLORS["arrow_green"], label_dx=48),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 3: Why Data Structure & Indexing Decide Query Speed"), w, h


def fig_data_04_traffic_patterns_youtube_netflix():
    """Stage 4: Same Product, Different Data Patterns (YouTube vs. Netflix vs. Hotstar)."""
    w, h = 1040, 440
    # Tighten tier_box vertically around the two boxes (y=78..400, h=322)
    parts = [
        tier_box(45, 78, 295, 322, "YouTube (Unpredictable)"),
        tier_box(372, 78, 295, 322, "Netflix (Scheduled)"),
        tier_box(700, 78, 295, 322, "Hotstar (Live Events)"),
        service_box(192, 160, "Public Creators Upload\nAnytime (12h videos)", 238, 76, RED_FILL, RED_STROKE),
        service_box(192, 302, "Always-On Auto-Scale\n(Unpredictable Spikes)", 238, 76, BLUE_FILL, BLUE_STROKE),
        arrow(192, 198, 192, 264, "forces", COLORS["arrow_red"], label_dx=32),
        service_box(520, 160, "Internal Release Schedule\n(Known Region & Time)", 238, 76, TEAL_FILL, TEAL_STROKE),
        service_box(520, 302, "Pre-Warm DB + Pre-Cache\nCDN Before 12:00 Launch", 238, 76, BLUE_FILL, BLUE_STROKE),
        arrow(520, 198, 520, 264, "enables", COLORS["arrow_green"], label_dx=36),
        service_box(847, 160, "Known Match Window\n(4-5h Cricket Live)", 238, 76, PURP_FILL, PURP_STROKE),
        service_box(847, 302, "Pre-Warm + Elastic Surge\n(Wickets / Rain Spikes)", 238, 76, BLUE_FILL, BLUE_STROKE),
        arrow(847, 198, 847, 264, "requires", COLORS["arrow_purple"], label_dx=38),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 4: Traffic & Data Patterns Dictate Your System Design"), w, h


def main() -> None:
    specs = [
        ("data_01_req_server_db.png", fig_data_01_req_server_db()),
        ("data_02_rate_limit_queue_parallel.png", fig_data_02_rate_limit_queue_parallel()),
        ("data_03_indexing_btree_vs_scan.png", fig_data_03_indexing_btree_vs_scan()),
        ("data_04_traffic_patterns_youtube_netflix.png", fig_data_04_traffic_patterns_youtube_netflix()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
    print(f"Rendered {len(specs)} Alex Xu style PNG(s) for Data")


if __name__ == "__main__":
    main()
