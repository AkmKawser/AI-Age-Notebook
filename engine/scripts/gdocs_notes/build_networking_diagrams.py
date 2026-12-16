"""Alex Xu style iterative buildup diagrams for Networking (`t.i800qvqpu3xz`)."""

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
    render_alex_xu_specs,
    sequence_diagram,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(r"C:\Users\USER\Documents\.MYGITHUB\System-Design\engine\scripts\cache\alex_xu_diagrams")


def fig_net_01_dns_and_ip():
    """Stage 1: Domain Name -> DNS Lookup -> Direct IP HTTP Request."""
    w, h = 1024, 500
    parts = [
        tier_box(550, 100, 415, 320, "Public Server"),
        user_box(145, 260),
        dns_icon(360, 125, "DNS"),
        server_icon(755, 260, "Web server", "Public IP: 15.125.23.214"),
        arrow(205, 200, 325, 140, "api.myapp.com", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(394, 130, 232, 218, "15.125.23.214", COLORS["arrow_green"], dashed=True, label_dx=35, label_dy=20),
        arrow(228, 260, 718, 260, "TCP/HTTP to 15.125.23.214:443", COLORS["arrow_blue"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 1: DNS Resolution & Direct Public IP Connection"), w, h


def fig_net_02_tcp_tls_sequence():
    """Stage 2: TCP 3-Way Handshake + TLS 1.3 + HTTP Request Sequence."""
    return sequence_diagram(
        ["Client", "Server"],
        [
            (0, 1, "1. TCP SYN", COLORS["arrow_blue"]),
            (1, 0, "2. TCP SYN-ACK", COLORS["arrow_green"]),
            (0, 1, "3. TCP ACK + TLS ClientHello", COLORS["arrow_blue"]),
            (1, 0, "4. TLS ServerHello + Certificate", COLORS["arrow_green"]),
            (0, 1, "5. HTTP GET /v1/feed (Encrypted)", COLORS["arrow_purple"]),
            (1, 0, "6. 200 OK + JSON Payload", COLORS["arrow_green"]),
        ],
        w=920,
        h=540,
        title="Stage 2: Why Round-Trips Matter (TCP + TLS + HTTP)",
    )


def fig_net_03_lb_private_vpc():
    """Stage 3: Public Load Balancer Terminates TLS & Routes to Private VPC IPs."""
    w, h = 1040, 540
    parts = [
        tier_box(545, 75, 445, 410, "Private VPC Subnet (No Public IP)"),
        user_box(130, 270),
        dns_icon(255, 110, "DNS"),
        load_balancer_icon(395, 270, "Load balancer"),
        server_icon(685, 175, "Server 1", "Private IP: 10.0.0.1"),
        server_icon(685, 365, "Server 2", "Private IP: 10.0.0.2"),
        db_icon(895, 270, "Database", "Private IP: 10.0.1.10"),
        arrow(185, 205, 230, 142, "Lookup", COLORS["arrow_blue"], step=1, label_dy=-10),
        arrow(212, 270, 355, 270, "TLS (Public IP)", COLORS["arrow_blue"], step=2, label_dy=-14),
        arrow(430, 250, 650, 180, "HTTP (10.0.0.1)", COLORS["arrow_slate"], label_dy=-14),
        arrow(430, 290, 650, 360, "HTTP (10.0.0.2)", COLORS["arrow_slate"], label_dy=22),
        arrow(720, 185, 860, 252, "SQL", COLORS["arrow_green"]),
        arrow(720, 355, 860, 288, "SQL", COLORS["arrow_green"]),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 3: Public Edge Load Balancer & Private VPC Isolation"), w, h


def fig_net_04_cdn_edge_anycast():
    """Stage 4: Global Anycast DNS + CDN Edge PoPs + Origin Tier."""
    w, h = 1060, 560
    parts = [
        tier_box(500, 75, 520, 425, "Origin Data Center (VPC)"),
        user_box(130, 295),
        dns_icon(130, 110, "DNS"),
        cdn_icon(345, 130, "CDN Edge PoP"),
        load_balancer_icon(345, 295, "Load balancer"),
        server_cluster_icon(625, 295, "API servers"),
        cache_icon(890, 175, "Cache", "In-Memory"),
        db_icon(890, 375, "Database", "Persistent"),
        arrow(130, 228, 130, 146, "Anycast", COLORS["arrow_blue"], label_dx=-42, label_dy=0),
        arrow(212, 240, 296, 155, "Static (Hit)", COLORS["arrow_green"], step=1, label_dx=-16, label_dy=-18),
        arrow(212, 295, 306, 295, "Dynamic", COLORS["arrow_blue"], step=2, label_dy=-14),
        arrow(390, 135, 575, 260, "Origin Pull (Miss)", COLORS["arrow_slate"], dashed=True, label_dy=-14),
        arrow(382, 295, 572, 295, "Route", COLORS["arrow_blue"], label_dy=-14),
        arrow(680, 265, 852, 185, "Read", COLORS["arrow_green"]),
        arrow(680, 325, 852, 365, "Write", COLORS["arrow_blue"]),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 4: Global Edge (Anycast DNS + CDN PoP) to Origin VPC"), w, h


def fig_net_05_dns_hierarchy():
    """DNS Deep Dive: Browser Cache -> Recursive Resolver -> Root -> TLD -> Authoritative."""
    w, h = 1080, 560
    parts = [
        tier_box(530, 68, 510, 440, "Global DNS Hierarchy"),
        user_box(110, 280),
        service_box(400, 280, "Recursive\nResolver\n(ISP / 8.8.8.8)", w=146, h=76),
        dns_icon(660, 140, "DNS", "Root (.)"),
        dns_icon(910, 140, "DNS", "TLD (.com)"),
        dns_icon(785, 390, "DNS", "Authoritative"),
        arrow(192, 258, 322, 258, "api.myapp.com", COLORS["arrow_blue"], step=1, label_dx=10, label_dy=-18),
        arrow(322, 304, 192, 304, "15.125.23.214", COLORS["arrow_green"], dashed=True, step=6, label_dx=10, label_dy=24),
        arrow(475, 248, 622, 150, "Where is .com?", COLORS["arrow_blue"], step=2, label_dy=-16),
        arrow(696, 140, 872, 140, "Ask TLD", COLORS["arrow_slate"], dashed=True, step=3, label_dy=-14),
        arrow(892, 178, 812, 355, "Ask Auth", COLORS["arrow_blue"], step=4, label_dx=48, label_dy=0),
        arrow(745, 382, 475, 298, "A Record: 15.125.23.214 (TTL)", COLORS["arrow_green"], dashed=True, step=5, label_dy=22),
    ]
    return wrap_svg("\n".join(parts), w, h, title="DNS Resolution Deep Dive: Recursive & Authoritative Lookup"), w, h


def fig_net_00_relationship_map():
    """Rule 71 Relationship Map connecting all 6 Networking subtabs (0.1 - 0.6)."""
    w, h = 1080, 620
    parts = [
        tier_box(55, 65, 970, 515, "Networking Architecture Dependency Flow (0.1 -> 0.6)"),
        service_box(225, 160, "0.1 Networking & DNS\n(IP, Subnets, DNS)", w=230, h=66, stroke=COLORS["arrow_blue"], fill="#EFF6FF"),
        service_box(540, 160, "0.2 TCP, UDP & Queues\n(Sockets, SYN/Accept)", w=230, h=66, stroke=COLORS["user_stroke"], fill="#F0FDFA"),
        service_box(855, 160, "0.3 TLS & Certificates\n(HTTPS, CA, SNI, mTLS)", w=230, h=66, stroke=COLORS["arrow_purple"], fill="#FAF5FF"),
        service_box(540, 345, "0.4 Proxies, LB & Routing\n(Reverse Proxy, Anycast)", w=250, h=66, stroke=COLORS["arrow_blue"], fill="#EFF6FF"),
        service_box(260, 495, "0.5 Network Perf & HTTP/3\n(QUIC, Keep-Alive, p99)", w=250, h=66, stroke=COLORS["arrow_green"], fill="#F0FDF4"),
        service_box(820, 495, "0.6 Real-Time Streaming\n(SSE, WebSockets, gRPC)", w=250, h=66, stroke=COLORS["user_stroke"], fill="#F0FDFA"),
        arrow(342, 160, 422, 160, "resolves IPs for", COLORS["arrow_blue"], label_dy=-18),
        arrow(658, 160, 738, 160, "carries encrypted", COLORS["arrow_purple"], label_dy=-18),
        arrow(855, 196, 668, 325, "terminates certs at", COLORS["arrow_purple"], label_dx=45, label_dy=8),
        arrow(480, 380, 315, 460, "cuts latency via", COLORS["arrow_green"], label_dx=-42, label_dy=-6),
        arrow(600, 380, 765, 460, "upgrades sockets for", COLORS["arrow_blue"], label_dx=46, label_dy=-6),
        arrow(388, 495, 692, 495, "removes HoL blocking for", COLORS["arrow_green"], dashed=True, label_dy=-16),
    ]
    return wrap_svg("\n".join(parts), w, h, title="How Networking Topics Relate (0.1 to 0.6)"), w, h


def main() -> None:
    specs = [
        ("networking_relationship_map.png", fig_net_00_relationship_map()),
        ("networking_01_raw_ip_dns.png", fig_net_01_dns_and_ip()),
        ("networking_02_tcp_tls_handshake.png", fig_net_02_tcp_tls_sequence()),
        ("networking_03_lb_private_vpc.png", fig_net_03_lb_private_vpc()),
        ("networking_04_cdn_edge_anycast.png", fig_net_04_cdn_edge_anycast()),
        ("networking_05_dns_hierarchy.png", fig_net_05_dns_hierarchy()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
