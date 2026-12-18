"""Alex Xu style diagrams for API Overview & Communication Patterns (`t.0`)."""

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
    elbow_arrow,
    load_balancer_icon,
    mq_icon,
    render_alex_xu_specs,
    sequence_diagram,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    user_box,
    wrap_svg,
)

OUT_DIR = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\api_diagrams")


def fig_api_01_buildup_gateway():
    """Stage 1-4 Buildup: Clients -> API Gateway & LB -> API Server Cluster -> Cache / DB / Queue."""
    w, h = 1024, 580
    parts = [
        tier_box(270, 75, 220, 445, "Edge / Ingress"),
        tier_box(520, 75, 220, 445, "API Compute Tier"),
        tier_box(770, 75, 225, 445, "Data & Event Tier"),
        user_box(115, 280),
        load_balancer_icon(380, 195, "API Gateway"),
        service_box(380, 360, "Auth & Rate\nLimit Policy", w=140, h=66),
        server_cluster_icon(630, 260, "API Servers"),
        cache_icon(882, 150, "Cache (Redis)"),
        db_icon(882, 275, "Primary DB"),
        mq_icon(882, 400, "Message Queue"),
        arrow(195, 260, 335, 200, "HTTPS / JSON", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(380, 240, 380, 322, "Verify", COLORS["arrow_purple"], label_dx=34),
        arrow(425, 205, 575, 245, "Route", COLORS["arrow_blue"], step=2, label_dy=-14),
        arrow(685, 235, 838, 155, "Read Fast", COLORS["arrow_green"], step=3, label_dy=-14),
        arrow(685, 270, 838, 275, "Persist", COLORS["arrow_blue"], label_dy=-12),
        arrow(685, 305, 835, 395, "Emit Event", COLORS["arrow_purple"], step=4, label_dy=16),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Concept Buildup: Production API Architecture (Edge, Compute & Data Tiers)"), w, h


def fig_api_02_sync_vs_async():
    """Sequence comparison: Synchronous Request-Response vs. 202 Accepted Async Polling."""
    svg = sequence_diagram(
        ["Client", "API Server", "Job Worker"],
        [
            (0, 1, "1. POST /orders (Sync Request)", COLORS["arrow_blue"]),
            (1, 0, "2. 200 OK (Immediate Result)", COLORS["arrow_green"]),
            (0, 1, "3. POST /reports (Heavy Job)", COLORS["arrow_purple"]),
            (1, 2, "4. Enqueue Job ID #42", COLORS["arrow_purple"]),
            (1, 0, "5. 202 Accepted {jobId: 42}", COLORS["arrow_green"]),
            (0, 1, "6. GET /jobs/42 (Poll Status)", COLORS["arrow_blue"]),
            (1, 0, "7. 200 OK {status: done, url}", COLORS["arrow_green"]),
        ],
        w=960,
        h=540,
        title="Synchronous Request-Response vs. Asynchronous 202 Accepted + Polling",
    )
    return svg if isinstance(svg, str) else svg[0], 960, 540


def fig_api_03_realtime_and_webhook():
    """Real-Time & Event Push: SSE vs. WebSockets vs. Outbound Webhook."""
    w, h = 1024, 620
    parts = [
        tier_box(40, 72, 944, 158, "1. Server-Sent Events (SSE) — Unidirectional Server Push over HTTP"),
        tier_box(40, 248, 944, 158, "2. WebSockets — Full-Duplex Bidirectional Persistent TCP Socket"),
        tier_box(40, 424, 944, 168, "3. Webhook (Reverse API) — Outbound Server-to-Server HTTP Callback"),
        # Row 1: SSE
        service_box(160, 134, "Browser\nEventSource", w=140, h=54),
        server_icon(830, 134, "SSE Server", ""),
        arrow(235, 118, 775, 118, "GET /stream (Accept: text/event-stream)", COLORS["arrow_blue"], label_dy=-10),
        arrow(775, 148, 235, 148, "Continuous data: event1, event2, event3 ...", COLORS["arrow_green"], dashed=True, label_dy=14),
        # Row 2: WebSockets
        service_box(160, 310, "Client App\nWS Socket", w=140, h=54),
        server_icon(830, 310, "WS Server", ""),
        arrow(235, 294, 775, 294, "HTTP 101 Upgrade -> Persistent Full-Duplex Frames", COLORS["arrow_purple"], label_dy=-10),
        arrow(775, 324, 235, 324, "Real-time Bidirectional Messages (Chat / Live Feed)", COLORS["arrow_green"], label_dy=14),
        # Row 3: Webhook
        server_icon(160, 482, "Provider API", "e.g. Stripe"),
        server_icon(830, 482, "Your Backend", "/webhooks/pay"),
        arrow(215, 466, 775, 466, "POST /webhooks/pay + HMAC Signature (Event: payment.succeeded)", COLORS["arrow_blue"], step=1, label_dy=-12),
        arrow(775, 496, 215, 496, "200 OK (Fast Ack Before Async Processing)", COLORS["arrow_green"], dashed=True, step=2, label_dy=14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Push & Callback Topologies: SSE vs. WebSockets vs. Webhooks"), w, h


def fig_api_04_boundaries_and_outbox():
    """North-South vs. East-West Traffic + Event-Driven Transactional Outbox."""
    w, h = 1024, 540
    parts = [
        tier_box(270, 85, 710, 410, "Internal Backend Network (East-West Traffic)"),
        user_box(115, 240),
        load_balancer_icon(360, 240, "API Gateway"),
        service_box(580, 175, "Order Service\nREST / gRPC", w=155, h=68),
        service_box(580, 345, "Billing Service\ngRPC / Worker", w=155, h=68),
        db_icon(845, 165, "Orders DB", "+ Outbox Table"),
        mq_icon(845, 345, "Event Broker"),
        arrow(195, 240, 315, 240, "North-South", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(405, 228, 498, 185, "Route", COLORS["arrow_blue"], label_dy=-12),
        arrow(580, 212, 580, 308, "East-West gRPC", COLORS["arrow_purple"], step=2, label_dx=54),
        arrow(660, 170, 795, 165, "Atomic TX", COLORS["arrow_green"], label_dy=-12),
        arrow(845, 240, 845, 300, "Relay Event", COLORS["arrow_purple"], step=3, label_dx=48),
        arrow(785, 345, 662, 345, "Async Event", COLORS["arrow_green"], dashed=True, step=4, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="North-South vs. East-West Traffic & Transactional Outbox Pattern"), w, h


async def main():
    specs = [
        ("api_01_buildup_gateway.png", fig_api_01_buildup_gateway()),
        ("api_02_sync_vs_async.png", fig_api_02_sync_vs_async()),
        ("api_03_realtime_and_webhook.png", fig_api_03_realtime_and_webhook()),
        ("api_04_boundaries_and_outbox.png", fig_api_04_boundaries_and_outbox()),
    ]
    await render_alex_xu_specs(specs, OUT_DIR)
    print(f"Rendered {len(specs)} diagrams to {OUT_DIR}")


if __name__ == "__main__":
    asyncio.run(main())
