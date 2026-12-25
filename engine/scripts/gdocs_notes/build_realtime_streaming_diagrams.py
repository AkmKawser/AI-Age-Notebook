"""Alex Xu style diagrams for 0.6 Real-Time & Streaming Networking."""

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
    mq_icon,
    render_alex_xu_specs,
    sequence_diagram,
    server_icon,
    service_box,
    tier_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(
    r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts\cache\alex_xu_diagrams"
)


def fig_rt_01_polling_vs_sse_ws():
    """Stage 1: Short/Long Polling vs. SSE vs. Bi-Directional WebSocket."""
    return sequence_diagram(
        ["Client", "Server"],
        [
            (0, 1, "Short Poll: New data? -> Empty (Wastes HTTP)", COLORS["arrow_red"]),
            (0, 1, "Long Poll: Hold open until event -> Push -> Reconnect", COLORS["arrow_slate"]),
            (0, 0, "vs. Persistent Streaming", COLORS["muted"]),
            (0, 1, "SSE: 1 HTTP GET -> Server pushes event stream", COLORS["arrow_green"]),
            (0, 1, "WebSocket: Upgrade: websocket (Full-Duplex Frames)", COLORS["arrow_blue"]),
            (1, 0, "Server <-> Client push anytime with low overhead", COLORS["arrow_purple"]),
        ],
        w=940,
        h=540,
        title="Stage 1: Polling vs. SSE vs. Full-Duplex WebSockets",
    )


def fig_rt_02_websocket_stateful_lb():
    """Stage 2: Scaling Stateful WebSockets with L7 Sticky Routing & Pub/Sub."""
    w, h = 1060, 560
    parts = [
        tier_box(505, 65, 510, 440, "Stateful WebSocket Fleet + Pub/Sub Backplane"),
        user_box(125, 165, label="User A"),
        user_box(125, 395, label="User B"),
        load_balancer_icon(360, 280, "L7 LB (Upgrade)"),
        server_icon(625, 165, "WS Server 1", "Holds User A FD"),
        server_icon(625, 395, "WS Server 2", "Holds User B FD"),
        mq_icon(885, 280, "Redis Pub/Sub"),
        arrow(208, 175, 322, 260, "WS Frame", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(322, 300, 208, 385, "Push Frame", COLORS["arrow_green"], step=4, label_dy=20),
        arrow(398, 255, 588, 170, "Pinned Socket", COLORS["arrow_blue"], label_dy=-14),
        arrow(588, 385, 398, 300, "Pinned Socket", COLORS["arrow_green"], label_dy=20),
        arrow(662, 175, 822, 265, "Publish", COLORS["arrow_purple"], step=2, label_dy=-14),
        arrow(822, 295, 662, 385, "Deliver to B", COLORS["arrow_green"], dashed=True, step=3, label_dy=22),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 2: Scaling Stateful WebSockets Across Multiple Servers"), w, h


def fig_rt_03_grpc_http2_streaming():
    """Stage 3: gRPC Bi-Directional Streaming Over HTTP/2."""
    w, h = 1040, 520
    parts = [
        tier_box(85, 75, 870, 380, "Microservice Mesh (gRPC over HTTP/2 + Protobuf)"),
        server_icon(205, 265, "Client Service", "Stub + Flow Ctrl"),
        service_box(520, 265, "Single HTTP/2 TCP Pipe\n(Multiplexed Binary Streams)", w=230, h=68, stroke=COLORS["user_stroke"]),
        server_icon(835, 265, "Stream Server", "gRPC Handler"),
        arrow(244, 248, 400, 248, "Stream Req Frames", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(640, 248, 796, 248, "Protobuf", COLORS["arrow_blue"], label_dy=-16),
        arrow(796, 288, 640, 288, "Backpressure", COLORS["arrow_green"], dashed=True, step=2, label_dy=22),
        arrow(400, 288, 244, 288, "Stream Resp", COLORS["arrow_green"], dashed=True, label_dy=22),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 3: gRPC Bi-Directional Streaming & Flow Control"), w, h


def main() -> None:
    specs = [
        ("rt_01_polling_vs_sse_ws.png", fig_rt_01_polling_vs_sse_ws()),
        ("rt_02_websocket_stateful_lb.png", fig_rt_02_websocket_stateful_lb()),
        ("rt_03_grpc_http2_streaming.png", fig_rt_03_grpc_http2_streaming()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
