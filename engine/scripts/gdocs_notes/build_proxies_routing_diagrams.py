"""Alex Xu style iterative buildup diagrams for 0.4 Proxies, Load Balancing & Routing."""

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
    dns_icon,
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


def fig_proxy_01_forward_vs_reverse():
    """Stage 1: Forward Proxy (Hides Client) vs. Reverse Proxy (Hides Servers)."""
    w, h = 1060, 560
    parts = [
        tier_box(75, 65, 910, 200, "Forward Proxy (Sits in Front of Clients — Hides User IP)", stroke=COLORS["arrow_blue"], fill="#EFF6FF"),
        tier_box(75, 295, 910, 210, "Reverse Proxy (Sits in Front of Servers — Hides Backend IPs)", stroke=COLORS["user_stroke"], fill="#F0FDFA"),
        user_box(185, 160),
        service_box(515, 160, "Forward Proxy\n(VPN / Corporate Gate)", w=185, h=64, stroke=COLORS["arrow_blue"]),
        server_icon(845, 160, "Public Site", "Sees Proxy IP"),
        user_box(185, 395),
        load_balancer_icon(515, 395, "Reverse Proxy / LB"),
        server_cluster_icon(845, 395, "Private Servers"),
        arrow(268, 160, 418, 160, "Outbound", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(612, 160, 808, 160, "Proxied IP", COLORS["arrow_slate"], step=2, label_dy=-14),
        arrow(268, 395, 476, 395, "HTTPS :443", COLORS["arrow_green"], step=1, label_dy=-14),
        arrow(554, 395, 792, 395, "Private 10.0.0.x", COLORS["arrow_blue"], step=2, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 1: Forward Proxy vs. Reverse Proxy"), w, h


def fig_proxy_02_l4_vs_l7_lb():
    """Stage 2: Layer 4 Packet Routing vs. Layer 7 Content-Aware Routing."""
    w, h = 1060, 540
    parts = [
        tier_box(520, 70, 490, 420, "Backend Microservices (Private VPC)"),
        user_box(130, 275),
        load_balancer_icon(385, 275, "L7 Load Balancer"),
        server_icon(680, 170, "Order Service", "Private IP: 10.0.1.1"),
        server_icon(680, 380, "User Service", "Private IP: 10.0.2.1"),
        db_icon(905, 275, "Shared DB"),
        arrow(212, 275, 345, 275, "TLS + HTTP", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(422, 255, 642, 175, "/api/orders", COLORS["arrow_green"], step=2, label_dy=-16),
        arrow(422, 295, 642, 375, "/api/users", COLORS["arrow_purple"], step=3, label_dy=22),
        arrow(715, 180, 868, 258, "SQL", COLORS["arrow_slate"]),
        arrow(715, 370, 868, 292, "SQL", COLORS["arrow_slate"]),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 2: L7 Load Balancer Inspecting URLs & Headers"), w, h


def fig_proxy_03_bgp_anycast_routing():
    """Stage 3: BGP & Anycast Routing Across Global Data Centers."""
    w, h = 1060, 560
    parts = [
        tier_box(540, 68, 470, 195, "DC1: US-East (198.51.100.1 Announced)", stroke=COLORS["arrow_green"], fill="#F0FDF4"),
        tier_box(540, 295, 470, 200, "DC2: EU-West (198.51.100.1 Announced)", stroke=COLORS["arrow_blue"], fill="#EFF6FF"),
        user_box(130, 280),
        dns_icon(335, 125, "DNS"),
        service_box(355, 280, "BGP Anycast\nShortest Path", w=155, h=68, stroke=COLORS["user_stroke"]),
        load_balancer_icon(645, 160, "US-East LB"),
        server_cluster_icon(885, 160, "US Servers"),
        load_balancer_icon(645, 390, "EU-West LB"),
        server_cluster_icon(885, 390, "EU Servers"),
        arrow(188, 215, 300, 140, "198.51.100.1", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(212, 280, 274, 280, "", COLORS["arrow_blue"]),
        arrow(436, 255, 608, 165, "Nearest (US)", COLORS["arrow_green"], step=2, label_dy=-16),
        arrow(436, 305, 608, 385, "Failover (EU)", COLORS["arrow_slate"], dashed=True, step=3, label_dy=22),
        arrow(684, 160, 832, 160, "", COLORS["arrow_green"]),
        arrow(684, 390, 832, 390, "", COLORS["arrow_blue"]),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 3: BGP Anycast Steering Users to the Closest Data Center"), w, h


def fig_proxy_04_nat_vpc_peering():
    """Stage 4: NAT Gateway for Outbound Private Traffic & VPC Peering."""
    w, h = 1060, 540
    parts = [
        tier_box(75, 75, 440, 410, "App VPC (10.0.0.0/16)"),
        tier_box(585, 285, 415, 200, "Analytics VPC (10.1.0.0/16)"),
        server_icon(195, 210, "App Server", "Private: 10.0.0.15"),
        service_box(405, 160, "NAT Gateway\n(Public IP)", w=155, h=64, stroke=COLORS["arrow_blue"]),
        service_box(795, 160, "External Stripe API", w=175, h=58, stroke=COLORS["user_stroke"]),
        db_icon(795, 385, "Analytics DB", "Private: 10.1.0.20"),
        arrow(230, 195, 324, 165, "Outbound", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(486, 160, 704, 160, "NAT IP", COLORS["arrow_green"], step=2, label_dy=-14),
        arrow(230, 245, 755, 385, "VPC Peering (Private Backbone)", COLORS["arrow_purple"], step=3, label_dy=22),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 4: NAT Gateway & Private VPC Peering"), w, h


def main() -> None:
    specs = [
        ("proxy_01_forward_vs_reverse.png", fig_proxy_01_forward_vs_reverse()),
        ("proxy_02_l4_vs_l7_lb.png", fig_proxy_02_l4_vs_l7_lb()),
        ("proxy_03_bgp_anycast_routing.png", fig_proxy_03_bgp_anycast_routing()),
        ("proxy_04_nat_vpc_peering.png", fig_proxy_04_nat_vpc_peering()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
