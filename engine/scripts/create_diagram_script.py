"""Dedicated Diagram Script Generator Engine.

Creates standalone, ready-to-run Python diagram scripts pre-wired to
`alex_xu_diagrams.py` so every generated diagram matches Alex Xu's
*System Design Interview* visual style (ByteByteGo icons, dashed tier boxes,
color-coded arrows, circled step numbers, and Rule 49 Retina DPI output).

Usage:
    python engine/scripts/create_diagram_script.py --name networking --preset starter
    python engine/scripts/create_diagram_script.py --name ch1_clone --preset ch1_demo --run
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = Path(__file__).resolve().parent
DEFAULT_DEST_DIR = SCRIPTS_DIR / "gdocs_notes"
DEFAULT_IMG_OUT = ROOT / "engine" / "scripts" / "cache" / "alex_xu_diagrams"


STARTER_TEMPLATE = '''"""Auto-generated Alex Xu style diagram builder for `{slug}`."""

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
    cache_icon,
    cdn_icon,
    db_cluster_icon,
    db_icon,
    dns_icon,
    elbow_arrow,
    flowchart_diamond,
    flowchart_terminal,
    graph_db_icon,
    hash_ring,
    hex_node,
    load_balancer_icon,
    mq_icon,
    nosql_icon,
    render_alex_xu_specs,
    sequence_diagram,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    tools_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(r"{out_dir}")


def fig_overview():
    w, h = 1024, 520
    parts = [
        tier_box(420, 75, 550, 380, "Web & Data Tier"),
        user_box(130, 250),
        dns_icon(300, 125),
        load_balancer_icon(510, 250),
        server_icon(710, 165, "Server 1", "10.0.0.1"),
        server_icon(710, 345, "Server 2", "10.0.0.2"),
        db_icon(895, 250, "Database"),
        arrow(195, 200, 268, 145, "1. Lookup", COLORS["arrow_blue"], step=1),
        arrow(212, 250, 474, 250, "2. HTTP", COLORS["arrow_blue"], step=2),
        arrow(546, 232, 678, 175, "", COLORS["arrow_slate"]),
        arrow(546, 268, 678, 335, "", COLORS["arrow_slate"]),
        arrow(742, 180, 862, 235, "Read/Write", COLORS["arrow_green"]),
        arrow(742, 330, 862, 265, "", COLORS["arrow_green"]),
    ]
    return wrap_svg("\\n".join(parts), w, h, title="{title} Architecture"), w, h


def main() -> None:
    specs = [
        ("{slug}_01_overview.png", fig_overview()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
'''


CH1_DEMO_TEMPLATE = '''"""Exact Alex Xu Chapter 1 clone diagrams (Figures 1-1, 1-4, and 1-15)."""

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
    cache_icon,
    cdn_icon,
    db_cluster_icon,
    db_icon,
    dns_icon,
    elbow_arrow,
    flowchart_diamond,
    flowchart_terminal,
    graph_db_icon,
    hash_ring,
    hex_node,
    load_balancer_icon,
    mq_icon,
    nosql_icon,
    render_alex_xu_specs,
    sequence_diagram,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    tools_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(r"{out_dir}")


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
    return wrap_svg("\\n".join(parts), w, h, title="Figure 1-1 / 1-2: Single Server & Database Separation"), w, h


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
    return wrap_svg("\\n".join(parts), w, h, title="Figure 1-4 / 1-5: Load Balancer & Master-Slave Replication"), w, h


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
    return wrap_svg("\\n".join(parts), w, h, title="Figure 1-15: Full Multi-Tier System Architecture"), w, h


def main() -> None:
    specs = [
        ("fig_1_1_single_server.png", fig_1_1_single_server()),
        ("fig_1_4_lb_db_replication.png", fig_1_4_lb_and_db_replication()),
        ("fig_1_15_full_architecture.png", fig_1_15_full_architecture()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
'''


FULL_SHOWCASE_TEMPLATE = '''"""Book-wide Alex Xu diagram showcase (Chapters 4-15 primitives)."""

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

OUT_DIR = Path(r"{out_dir}")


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
    return wrap_svg("\\n".join(parts), w, h, title="Chapters 4, 14 & 15: Rate Limiter, API Cluster & Cloud Storage"), w, h


def fig_consistent_hashing():
    """Clone of Chapter 5 (Figure 5-6): Consistent Hashing Ring."""
    w, h = 980, 520
    parts = [
        hash_ring(490, 275, radius=165),
        service_box(135, 145, "server 0", w=120, h=42, stroke="#A78BFA", fill="#F5F3FF"),
        service_box(135, 210, "server 1", w=120, h=42, stroke="#2DD4BF", fill="#F0FDFA"),
        service_box(135, 275, "server 2", w=120, h=42, stroke="#F472B6", fill="#FDF2F8"),
        service_box(135, 340, "server 3", w=120, h=42, stroke="#FBBF24", fill="#FFFBEB"),
        service_box(845, 240, "Clockwise lookup\\nk0 -> s0\\nk1 -> s1", w=190, h=96, stroke="#64748B", fill="#F8FAFC"),
    ]
    return wrap_svg("\\n".join(parts), w, h, title="Chapter 5: Consistent Hashing Ring"), w, h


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
        ("{slug}_rate_limiter_clusters.png", fig_rate_limiter_and_clusters()),
        ("{slug}_consistent_hashing.png", fig_consistent_hashing()),
        ("{slug}_sequence_diagram.png", fig_long_polling_sequence()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
'''


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a standalone Python diagram builder script using alex_xu_diagrams.py."
    )
    parser.add_argument("--name", required=True, help="Topic slug (e.g., networking, ch1_clone).")
    parser.add_argument(
        "--preset",
        choices=("starter", "ch1_demo", "full_showcase"),
        default="starter",
        help="Template preset to generate.",
    )
    parser.add_argument(
        "--out-dir",
        default=str(DEFAULT_IMG_OUT),
        help="Output directory where rendered PNGs will be saved.",
    )
    parser.add_argument(
        "--dest",
        default="",
        help="Optional custom path for the generated Python script.",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Immediately execute the generated Python script after creating it.",
    )
    args = parser.parse_args()

    slug = args.name.strip().lower().replace("-", "_").replace(" ", "_")
    title = slug.replace("_", " ").title()
    dest_path = (
        Path(args.dest)
        if args.dest
        else DEFAULT_DEST_DIR / f"build_{slug}_diagrams.py"
    )
    dest_path.parent.mkdir(parents=True, exist_ok=True)

    templates = {
        "starter": STARTER_TEMPLATE,
        "ch1_demo": CH1_DEMO_TEMPLATE,
        "full_showcase": FULL_SHOWCASE_TEMPLATE,
    }
    template = templates[args.preset]
    code = template.format(slug=slug, title=title, out_dir=args.out_dir)
    dest_path.write_text(code, encoding="utf-8")
    print(f"Generated diagram script: {dest_path}")

    if args.run:
        print(f"Running {dest_path}...")
        subprocess.run([sys.executable, str(dest_path)], check=True)


if __name__ == "__main__":
    main()
