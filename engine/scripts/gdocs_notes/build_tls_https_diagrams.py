"""Alex Xu style iterative buildup diagrams for 0.3 TLS, HTTPS & Certificates."""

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

OUT_DIR = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\alex_xu_diagrams"
)
# Keep consistent output directory in engine/scripts/cache/alex_xu_diagrams
OUT_DIR = Path(
    r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts\cache\alex_xu_diagrams"
)


def fig_tls_01_plaintext_vs_tls():
    """Stage 1: Plain HTTP Eavesdropping vs. Encrypted TLS 1.3 Tunnel."""
    w, h = 1060, 540
    parts = [
        tier_box(95, 65, 875, 195, "Before: Plain HTTP (Readable on Public Wi-Fi)", stroke=COLORS["arrow_red"], fill="#FEF2F2"),
        tier_box(95, 290, 875, 200, "After: HTTPS / TLS 1.3 (Encrypted & Tamper-Proof)", stroke=COLORS["arrow_green"], fill="#F0FDF4"),
        user_box(195, 160),
        service_box(530, 160, "Wi-Fi Sniffer\nReads Password!", w=165, h=64, stroke=COLORS["arrow_red"], fill="#FFFFFF", text_color=COLORS["arrow_red"]),
        server_icon(845, 160, "Web server"),
        user_box(195, 390),
        service_box(530, 390, "Encrypted TLS Tunnel\n(AES-GCM Ciphertext)", w=195, h=64, stroke=COLORS["arrow_green"], fill="#FFFFFF"),
        server_icon(845, 390, "Web server"),
        arrow(278, 160, 444, 160, "Plaintext", COLORS["arrow_red"], error_x=True, label_dy=-14),
        arrow(616, 160, 808, 160, "HTTP :80", COLORS["arrow_red"], label_dy=-14),
        arrow(278, 390, 428, 390, "HTTPS :443", COLORS["arrow_green"], step=1, label_dy=-16),
        arrow(632, 390, 808, 390, "Verified", COLORS["arrow_green"], step=2, label_dy=-16),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 1: Plaintext HTTP Exposure vs. TLS Encryption"), w, h


def fig_tls_02_tls13_handshake():
    """Stage 2: TLS 1.3 1-RTT Handshake Sequence."""
    return sequence_diagram(
        ["Client", "Server"],
        [
            (0, 1, "1. ClientHello (SNI + KeyShare)", COLORS["arrow_blue"]),
            (1, 0, "2. ServerHello + Cert + CertVerify + Finished", COLORS["arrow_green"]),
            (0, 0, "Both derive identical AES session keys (1-RTT)", COLORS["muted"]),
            (0, 1, "3. Encrypted HTTP GET /v1/orders", COLORS["arrow_purple"]),
            (1, 0, "4. Encrypted 200 OK + JSON", COLORS["arrow_green"]),
        ],
        w=940,
        h=540,
        title="Stage 2: TLS 1.3 1-RTT Handshake & Key Exchange",
    )


def fig_tls_03_ca_chain_sni():
    """Stage 3: Certificate Authority Chain of Trust & Multi-Domain SNI."""
    w, h = 1060, 560
    parts = [
        tier_box(605, 70, 395, 425, "CA Trust Chain & Cert Store"),
        user_box(135, 275),
        load_balancer_icon(405, 275, "LB / SNI"),
        service_box(800, 140, "Root CA\n(Trusted by OS)", w=180, h=64, stroke=COLORS["arrow_blue"], fill="#EFF6FF"),
        service_box(800, 275, "Intermediate CA\n(Signed by Root)", w=180, h=64, stroke=COLORS["user_stroke"], fill="#F0FDFA"),
        service_box(800, 410, "Leaf Certs (SNI)\napi.shop.com | pay.shop.com", w=225, h=64, stroke=COLORS["arrow_green"], fill="#F0FDF4"),
        arrow(218, 275, 368, 275, "SNI: pay.shop.com", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(442, 295, 682, 410, "Picks matching cert", COLORS["arrow_green"], step=2, label_dy=20),
        arrow(800, 174, 800, 240, "Signs", COLORS["arrow_blue"], dashed=True, label_dx=34, label_dy=0),
        arrow(800, 309, 800, 375, "Signs", COLORS["arrow_green"], dashed=True, label_dx=34, label_dy=0),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 3: CA Chain of Trust & SNI Multi-Domain Routing"), w, h


def fig_tls_04_tls_termination_vs_mtls():
    """Stage 4: Edge TLS Termination vs. Zero-Trust mTLS Inside Private VPC."""
    w, h = 1080, 540
    parts = [
        tier_box(485, 75, 545, 410, "Private VPC (Zero-Trust mTLS Mesh)"),
        user_box(130, 275),
        load_balancer_icon(345, 275, "Edge LB"),
        server_cluster_icon(640, 275, "API servers"),
        db_icon(920, 275, "Database", "Verifies Client Cert"),
        arrow(212, 275, 308, 275, "TLS 1.3", COLORS["arrow_blue"], step=1, label_dy=-16),
        arrow(382, 275, 588, 275, "Re-encrypt / mTLS", COLORS["arrow_purple"], step=2, label_dy=-16),
        arrow(692, 275, 882, 275, "mTLS (Both Certs)", COLORS["arrow_green"], bidirectional=True, step=3, label_dy=-16),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Stage 4: Edge TLS Termination vs. Internal Zero-Trust mTLS"), w, h


def main() -> None:
    specs = [
        ("tls_01_plaintext_vs_tls.png", fig_tls_01_plaintext_vs_tls()),
        ("tls_02_tls13_handshake.png", fig_tls_02_tls13_handshake()),
        ("tls_03_ca_chain_sni.png", fig_tls_03_ca_chain_sni()),
        ("tls_04_tls_termination_vs_mtls.png", fig_tls_04_tls_termination_vs_mtls()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
