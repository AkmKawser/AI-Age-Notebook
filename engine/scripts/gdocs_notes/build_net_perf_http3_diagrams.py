"""Alex Xu style diagrams for 0.5 Network Performance & HTTP/3 (QUIC)."""

import asyncio
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    load_balancer_icon,
    render_alex_xu_specs,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(
    r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts\cache\alex_xu_diagrams"
)


def fig_perf_01_keepalive_compression():
    """Stage 1: Cold Uncompressed Connections vs. Keep-Alive + Brotli/zstd."""
    w, h = 1060, 540
    parts = [
        tier_box(75, 65, 910, 195, "Before: New TCP+TLS Per Call & Uncompressed 400KB JSON", stroke=COLORS["arrow_red"], fill="#FEF2F2"),
        tier_box(75, 290, 910, 200, "After: Pooled Keep-Alive + Brotli/zstd (65KB) + MTU Fit", stroke=COLORS["arrow_green"], fill="#F0FDF4"),
        user_box(185, 160),
        load_balancer_icon(510, 160, "Edge LB"),
        server_icon(845, 160, "API Server"),
        user_box(185, 390),
        load_balancer_icon(510, 390, "Edge LB"),
        server_icon(845, 390, "API Server"),
        arrow(268, 160, 472, 160, "2-3 RTT + 400KB", COLORS["arrow_red"], error_x=True, label_dy=-14),
        arrow(548, 160, 808, 160, "Cold Socket", COLORS["arrow_red"], label_dy=-14),
        arrow(268, 390, 472, 390, "0-RTT Reuse + 65KB", COLORS["arrow_green"], step=1, label_dy=-14),
        arrow(548, 390, 808, 390, "Pooled Keep-Alive", COLORS["arrow_blue"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 1: Eliminating Handshake & Payload Bloat"), w, h


def fig_perf_02_http2_hol_vs_quic():
    """Stage 2: HTTP/2 TCP Head-of-Line Blocking vs. HTTP/3 QUIC Streams."""
    w, h = 1060, 560
    parts = [
        tier_box(75, 65, 910, 200, "HTTP/2 over TCP: One Lost Packet Stalls ALL Streams (HoL Blocking)", stroke=COLORS["arrow_red"], fill="#FEF2F2"),
        tier_box(75, 295, 910, 210, "HTTP/3 over QUIC (UDP): Independent Streams Never Block Each Other", stroke=COLORS["arrow_green"], fill="#F0FDF4"),
        user_box(175, 165),
        service_box(505, 165, "Single TCP Stream\n(Pkt #2 Lost -> All Stalled)", w=210, h=64, stroke=COLORS["arrow_red"]),
        server_icon(855, 165, "Edge LB"),
        user_box(175, 395),
        service_box(505, 345, "QUIC Stream 1 (Fast)", w=195, h=46, stroke=COLORS["arrow_green"]),
        service_box(505, 425, "QUIC Stream 2 (Retry Only)", w=195, h=46, stroke=COLORS["arrow_blue"]),
        server_icon(855, 395, "Edge LB"),
        arrow(258, 165, 396, 165, "Packet #2 Drop", COLORS["arrow_red"], error_x=True, label_dy=-14),
        arrow(614, 165, 818, 165, "Streams 1,2,3 Frozen", COLORS["arrow_red"], dashed=True, label_dy=-14),
        arrow(258, 375, 404, 345, "Stream 1 OK", COLORS["arrow_green"], step=1, label_dy=-14),
        arrow(258, 415, 404, 425, "Stream 2 Retry", COLORS["arrow_blue"], dashed=True, label_dy=20),
        arrow(606, 345, 818, 380, "Delivered!", COLORS["arrow_green"], label_dy=-14),
        arrow(606, 425, 818, 410, "", COLORS["arrow_blue"], dashed=True),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 2: HTTP/2 TCP Head-of-Line Blocking vs. HTTP/3 QUIC"), w, h


def fig_perf_03_p99_tail_latency():
    """Stage 3: Fan-Out Tail Latency Amplification (p99) & Hedged Requests."""
    w, h = 1060, 560
    parts = [
        tier_box(535, 65, 470, 455, "Parallel Fan-Out Services (Slowest Hop Sets p99)"),
        user_box(125, 275),
        load_balancer_icon(375, 275, "API Gateway"),
        server_icon(685, 145, "Auth Service", "p50: 4ms | p99: 12ms"),
        server_icon(685, 275, "Feed Service", "p50: 8ms | p99: 18ms"),
        server_icon(685, 405, "Ads Service", "p50: 9ms | p99: 420ms!"),
        service_box(905, 405, "Timeout / Hedge\n(Fail-Fast 50ms)", w=155, h=62, stroke=COLORS["arrow_green"], fill="#F0FDF4"),
        arrow(208, 275, 338, 275, "1 Request", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(414, 250, 648, 145, "Fast", COLORS["arrow_green"], label_dy=-12),
        arrow(414, 275, 648, 275, "Fast", COLORS["arrow_green"], label_dy=-12),
        arrow(414, 300, 648, 405, "Tail Spike!", COLORS["arrow_red"], error_x=True, label_dy=22),
        arrow(722, 405, 824, 405, "Cap at 50ms", COLORS["arrow_green"], step=2, label_dy=-16),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 3: Fan-Out Tail Latency (p99) & Bounded Timeouts"), w, h


def main() -> None:
    specs = [
        ("perf_01_keepalive_compression.png", fig_perf_01_keepalive_compression()),
        ("perf_02_http2_hol_vs_quic.png", fig_perf_02_http2_hol_vs_quic()),
        ("perf_03_p99_tail_latency.png", fig_perf_03_p99_tail_latency()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
