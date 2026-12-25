"""Alex Xu style iterative buildup diagrams for 0.2 TCP, UDP, Sockets & Kernel Queues."""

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
    elbow_arrow,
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


def fig_tcp_01_udp_vs_tcp():
    """Stage 1-2: UDP Single-Datagram vs. TCP 3-Way Handshake & Reliable ACKs."""
    return sequence_diagram(
        ["Client", "Server"],
        [
            (0, 1, "UDP: Datagram #1 (No handshake, no ACK)", COLORS["arrow_purple"]),
            (0, 0, "vs. Reliable TCP Connection", COLORS["muted"]),
            (0, 1, "1. TCP SYN (seq=100)", COLORS["arrow_blue"]),
            (1, 0, "2. TCP SYN-ACK (seq=300, ack=101)", COLORS["arrow_green"]),
            (0, 1, "3. TCP ACK (ack=301) -> Established", COLORS["arrow_blue"]),
            (0, 1, "4. Data Packet + Retry if Lost", COLORS["arrow_slate"]),
        ],
        w=940,
        h=540,
        title="Stage 1-2: UDP Fire-and-Forget vs. TCP 3-Way Handshake",
    )


def fig_tcp_02_socket_fd_mapping():
    """Stage 3: 4-Tuple Socket Endpoint & OS File Descriptor Mapping."""
    w, h = 1060, 540
    parts = [
        tier_box(435, 70, 585, 415, "OS Kernel & App Process (10.0.0.1:443)"),
        user_box(135, 270),
        service_box(555, 175, "Socket FD #14\n(10.0.0.1:443\n<-> Client A:51420)", w=178, h=86),
        service_box(555, 365, "Socket FD #15\n(10.0.0.1:443\n<-> Client B:52901)", w=178, h=86),
        server_icon(880, 270, "App Worker", "Reads FD #14 / #15"),
        arrow(218, 240, 462, 175, "SrcPort 51420", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(218, 300, 462, 365, "SrcPort 52901", COLORS["arrow_green"], step=2, label_dy=22),
        arrow(648, 175, 845, 250, "recv() / send()", COLORS["arrow_slate"], label_dy=-14),
        arrow(648, 365, 845, 290, "recv() / send()", COLORS["arrow_slate"], label_dy=20),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 3: 4-Tuple Sockets & File Descriptors Inside One Server"), w, h


def fig_tcp_03_kernel_syn_accept_queues():
    """Stage 4: Linux Kernel SYN Queue -> Accept Queue (somaxconn) -> App accept()."""
    w, h = 1080, 560
    parts = [
        tier_box(335, 75, 470, 425, "Linux Kernel Network Stack"),
        user_box(135, 275),
        mq_icon(455, 195, "SYN Queue (Half-Open)"),
        mq_icon(685, 195, "Accept Queue (somaxconn)"),
        service_box(570, 390, "Overflow Drop / RST\n(ECONNREFUSED / Timeout)", w=220, h=66, stroke=COLORS["arrow_red"], fill="#FEF2F2"),
        server_icon(945, 275, "App Process", "Calls accept()"),
        arrow(218, 245, 392, 195, "1. SYN", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(518, 195, 622, 195, "2. ACK", COLORS["arrow_green"], step=2, label_dy=-16),
        arrow(748, 195, 910, 260, "3. accept() pops FD", COLORS["arrow_blue"], step=3, label_dx=22, label_dy=-22),
        arrow(685, 242, 610, 354, "Queue Full!", COLORS["arrow_red"], error_x=True, label_dx=48, label_dy=0),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 4: Kernel SYN Queue, Accept Queue & Overflow Drops"), w, h


def fig_tcp_04_flow_congestion_control():
    """Stage 5: Flow Control (rwnd) & Congestion Control (cwnd / BBR / CUBIC)."""
    w, h = 1060, 540
    parts = [
        tier_box(420, 75, 220, 395, "Network Path"),
        user_box(140, 270, label="Sender"),
        barrier_box(530, 270, h=220, label="cwnd Bottleneck Link"),
        server_icon(875, 270, "Receiver", "Buffer -> rwnd"),
        arrow(224, 235, 518, 235, "Send min(cwnd, rwnd)", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(542, 235, 838, 235, "In-Flight Packets", COLORS["arrow_blue"], label_dy=-16),
        arrow(838, 310, 224, 310, "ACK + rwnd (Backpressure)", COLORS["arrow_green"], dashed=True, step=2, label_dy=22),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 5: Flow Control (rwnd) & Congestion Control (cwnd)"), w, h


def main() -> None:
    specs = [
        ("tcp_01_udp_vs_tcp.png", fig_tcp_01_udp_vs_tcp()),
        ("tcp_02_socket_fd_mapping.png", fig_tcp_02_socket_fd_mapping()),
        ("tcp_03_kernel_syn_accept_queues.png", fig_tcp_03_kernel_syn_accept_queues()),
        ("tcp_04_flow_congestion_control.png", fig_tcp_04_flow_congestion_control()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
