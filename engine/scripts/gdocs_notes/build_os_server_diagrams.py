"""Alex Xu style diagrams for Operating Systems & Concurrency Basics (0.0 + 0.1)."""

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
    db_icon,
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

BLUE_FILL, BLUE_STROKE = "#EFF6FF", COLORS["db_stroke"]
TEAL_FILL, TEAL_STROKE = COLORS["user_fill"], COLORS["user_stroke"]
PURP_FILL, PURP_STROKE = COLORS["tools_fill"], COLORS["tools_stroke"]
RED_FILL, RED_STROKE = "#FEF2F2", COLORS["arrow_red"]


def fig_os_00_relationship_map():
    """Relationship Map connecting OS & Concurrency subtabs 0.1 through 0.6."""
    w, h = 1080, 560
    parts = [
        tier_box(30, 75, 1020, 455, "Operating Systems & Server Dependency Flow (0.1 -> 0.6)"),
        service_box(170, 152, "0.1 What Is a Server?\n(CPU, RAM, NIC, Kernel, Ports)", 225, 74, BLUE_FILL, BLUE_STROKE),
        service_box(540, 152, "0.2 Processes & Threads\n(PIDs, Context Switch, Scheduler)", 230, 74, TEAL_FILL, TEAL_STROKE),
        service_box(910, 152, "0.3 Memory & Page Cache\n(Virtual RAM, Buffers, Zero-Copy)", 225, 74, PURP_FILL, PURP_STROKE),
        service_box(350, 295, "0.4 Concurrency & Locks\n(Mutexes, Race Conditions, Deadlocks)", 265, 74, BLUE_FILL, BLUE_STROKE),
        service_box(730, 295, "0.5 Non-Blocking I/O & epoll\n(Event Loops, File Descriptors)", 265, 74, TEAL_FILL, TEAL_STROKE),
        service_box(540, 430, "0.6 Thread Pools & Capacity\n(Worker Queues, Backpressure, Limits)", 285, 72, TEAL_FILL, TEAL_STROKE),
        arrow(282, 152, 425, 152, "runs programs as", COLORS["arrow_blue"], label_dy=-14),
        arrow(655, 152, 797, 152, "isolates RAM via", COLORS["arrow_purple"], label_dy=-14),
        arrow(490, 189, 365, 258, "shares state needing", COLORS["arrow_blue"], label_dx=-44, label_dy=-4),
        arrow(590, 189, 715, 258, "avoids blocking via", COLORS["arrow_green"], label_dx=46, label_dy=-4),
        arrow(350, 332, 470, 394, "protects shared pools in", COLORS["arrow_blue"], label_dx=-52, label_dy=8),
        arrow(730, 332, 610, 394, "feeds ready events to", COLORS["arrow_green"], label_dx=50, label_dy=8),
    ]
    return wrap_svg("\n".join(parts), w, h, title="How Operating System & Server Topics Relate (0.1 to 0.6)"), w, h


def fig_os_01_hardware_anatomy():
    """Stage 1: Inside a Single Server (Hardware -> OS Kernel -> User Space)."""
    w, h = 1024, 520
    parts = [
        tier_box(60, 75, 904, 415, "Inside One Server Computer"),
        service_box(512, 155, "User Space (Your Application Programs)\nWeb Server (Nginx / Node / Python / Go) running safely without direct hardware access", 804, 78, BLUE_FILL, BLUE_STROKE),
        service_box(512, 278, "OS Kernel Space (Linux Kernel)\nScheduler, Virtual Memory Manager, Network Stack (Sockets), File System Driver", 804, 78, TEAL_FILL, TEAL_STROKE),
        service_box(202, 410, "CPU Cores\nExecutes instructions", 185, 84, PURP_FILL, PURP_STROKE),
        service_box(408, 410, "RAM (Memory)\nFast working data", 185, 84, PURP_FILL, PURP_STROKE),
        service_box(614, 410, "Disk (SSD/NVMe)\nPermanent files & DB", 185, 84, PURP_FILL, PURP_STROKE),
        service_box(820, 410, "NIC (Network Card)\nReceives/sends packets", 185, 84, PURP_FILL, PURP_STROKE),
        arrow(512, 194, 512, 239, "system calls (read, write, socket)", COLORS["arrow_blue"], label_dx=125, label_dy=2),
        arrow(202, 317, 202, 368, "schedules", COLORS["arrow_slate"], label_dx=-36, label_dy=2),
        arrow(408, 317, 408, 368, "allocates", COLORS["arrow_slate"], label_dx=-34, label_dy=2),
        arrow(614, 317, 614, 368, "reads/writes", COLORS["arrow_slate"], label_dx=-42, label_dy=2),
        arrow(820, 317, 820, 368, "packets", COLORS["arrow_slate"], label_dx=-32, label_dy=2),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 1: Three Layers Inside Every Server (App, Kernel, Hardware)"), w, h


def fig_os_02_port_binding_process():
    """Stage 2: Binding a Network Port (80 / 443) to a Listening Process."""
    w, h = 1024, 480
    parts = [
        tier_box(430, 85, 540, 345, "Server OS Port Table & Running Programs"),
        user_box(125, 255),
        service_box(550, 164, "Port 22\nSSH Daemon (PID 410)", 180, 68, PURP_FILL, PURP_STROKE),
        service_box(550, 259, "Port 443\nWeb Server (PID 1024)", 180, 68, TEAL_FILL, TEAL_STROKE),
        service_box(550, 354, "Port 5432\nPostgres DB (PID 889)", 180, 68, BLUE_FILL, BLUE_STROKE),
        server_icon(875, 259, "Web Process", "socket -> bind -> listen"),
        arrow(207, 255, 460, 259, "HTTPS request to IP:443", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(640, 259, 825, 259, "routes to PID 1024", COLORS["arrow_green"], step=2, label_dx=14, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 2: How Ports Route Requests to the Right Server Process"), w, h


def fig_os_03_request_lifecycle():
    """Stage 3: End-to-End Request Lifecycle Inside One Server."""
    w, h = 1040, 500
    parts = [
        tier_box(40, 85, 960, 365, "Inside the Server: Step-by-Step Request Lifecycle"),
        service_box(152, 183, "1. NIC Hardware\nPacket arrives on wire", 165, 76, PURP_FILL, PURP_STROKE),
        service_box(382, 183, "2. Kernel Socket\nTCP bytes in recv buffer", 195, 76, TEAL_FILL, TEAL_STROKE),
        service_box(630, 183, "3. App Process\nParses HTTP & runs logic", 200, 76, BLUE_FILL, BLUE_STROKE),
        cache_icon(865, 183, "RAM / Cache"),
        db_icon(865, 345, "Local Disk / DB"),
        service_box(630, 343, "4. Build Response\nWrites HTTP JSON/HTML", 200, 76, BLUE_FILL, BLUE_STROKE),
        service_box(382, 343, "5. Kernel Send Buf\nFrames TCP packets", 195, 76, TEAL_FILL, TEAL_STROKE),
        service_box(152, 343, "6. NIC Outbound\nSends back to client", 165, 76, PURP_FILL, PURP_STROKE),
        arrow(235, 183, 285, 183, "DMA", COLORS["arrow_purple"], label_dy=-12),
        arrow(480, 183, 530, 183, "read()", COLORS["arrow_green"], label_dy=-12),
        arrow(730, 183, 818, 183, "lookup", COLORS["arrow_blue"], label_dy=-12),
        arrow(730, 210, 820, 330, "query", COLORS["arrow_blue"], label_dx=-22, label_dy=12),
        arrow(630, 221, 630, 305, "returns data", COLORS["arrow_green"], label_dx=48, label_dy=0),
        arrow(530, 343, 480, 343, "write()", COLORS["arrow_slate"], label_dy=-12),
        arrow(285, 343, 235, 343, "TX", COLORS["arrow_purple"], label_dy=-12),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 3: How One Request Flows Through Hardware, Kernel, and App"), w, h


def fig_os_04_concurrency_bottleneck():
    """Stage 4: Single-Worker Blocking vs. Multi-Worker / Event-Loop Concurrency."""
    w, h = 1040, 500
    parts = [
        tier_box(40, 80, 455, 370, "Before: 1 Single-Threaded Worker (Stalls on I/O)"),
        tier_box(545, 80, 455, 370, "After: Worker Pool + Non-Blocking Event Loop"),
        user_box(110, 183),
        service_box(352, 183, "Single Worker\nBlocked waiting 50ms for DB!", 215, 76, RED_FILL, RED_STROKE),
        service_box(290, 352, "Queued Users Waiting\nReq #2, #3, #4 stuck in Accept queue", 340, 74, RED_FILL, RED_STROKE),
        arrow(168, 183, 245, 183, "Req #1", COLORS["arrow_red"], label_dy=-12),
        arrow(352, 221, 352, 315, "blocks", COLORS["arrow_red"], dashed=True, label_dx=28),
        user_box(615, 167),
        service_box(852, 167, "Event Loop / Accept\nDispatches without waiting", 235, 74, TEAL_FILL, TEAL_STROKE),
        server_cluster_icon(852, 330, "Worker Pool (4-16)"),
        arrow(672, 167, 735, 167, "Concurrent", COLORS["arrow_blue"], label_dy=-12),
        arrow(852, 204, 852, 278, "handles in parallel", COLORS["arrow_green"], label_dx=68),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 4: Eliminating Single-Worker Stalls with Concurrency"), w, h


def main() -> None:
    specs = [
        ("os_server_relationship_map.png", fig_os_00_relationship_map()),
        ("os_server_01_hardware_anatomy.png", fig_os_01_hardware_anatomy()),
        ("os_server_02_port_binding_process.png", fig_os_02_port_binding_process()),
        ("os_server_03_request_lifecycle.png", fig_os_03_request_lifecycle()),
        ("os_server_04_concurrency_bottleneck.png", fig_os_04_concurrency_bottleneck()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
    print(f"Rendered {len(specs)} Alex Xu style PNG(s) for OS & Server")


if __name__ == "__main__":
    main()
