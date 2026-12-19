"""Alex Xu style diagrams for Step 11 (money). Output: cache/alex_xu_diagrams/sbs_51..54 PNG."""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import (db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs,
                              service_box)

RED = "#DC2626"
YEL = "#FEF9C3"
YST = "#CA8A04"
LBL = "#DBEAFE"
LGR = "#DCFCE7"
LRD = "#FEE2E2"


def fig_51_idempotency():
    w, h = 900, 560
    parts = [
        T(225, 34, "Without a key: a retry charges twice", 16, 700, "#B91C1C"),
        T(675, 34, "With an idempotency key: same answer", 16, 700, GREEN),
        '<line x1="450" y1="20" x2="450" y2="540" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        user_box(70, 150, show_browser=False, show_mobile=True, label="Phone"),
        service_box(350, 150, "Payment API", w=140, h=60),
        arrow(125, 135, 275, 135, "Pay 20", BLUE, step=1, label_dy=-16),
        arrow(125, 170, 275, 170, "Retry: Pay 20", RED, step=2, label_dy=24),
        db_icon(350, 300, "Charges"),
        arrow(350, 185, 350, 255, "", PURPLE),
        pill(225, 380, 360, "Two requests, two charges: 40 taken", LRD, RED),
        pill(225, 435, 360, "Network timeout makes the app retry", LRD, RED),
        user_box(520, 150, show_browser=False, show_mobile=True, label="Phone"),
        service_box(800, 150, "Payment API", w=140, h=60),
        arrow(575, 135, 725, 135, "Pay 20, key K1", BLUE, step=1, label_dy=-16),
        arrow(575, 170, 725, 170, "Retry, key K1", BLUE, step=2, label_dy=24),
        db_icon(800, 300, "Keys + charges"),
        arrow(800, 185, 800, 255, "", PURPLE),
        pill(675, 380, 360, "Key K1 already seen: return saved result", LGR, GREEN),
        pill(675, 435, 360, "One charge only, however many retries", LGR, GREEN),
        T(450, 548, "Same key, same result: a retry becomes safe", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_52_payment_flow():
    w, h = 900, 560
    parts = [
        T(450, 34, "Payment flow: card data never touches FoodTown servers", 17, 700, SLATE),
        user_box(70, 150, show_browser=False, show_mobile=True, label="Customer"),
        service_box(330, 150, "Order service", w=150, h=60),
        service_box(600, 150, "Payment service", w=160, h=60),
        service_box(830, 150, "Provider", w=110, h=60),
        arrow(125, 150, 255, 150, "Pay (token)", BLUE, step=1, label_dy=-18),
        arrow(405, 150, 520, 150, "Charge + key", BLUE, step=2, label_dy=-18),
        arrow(680, 150, 775, 150, "", BLUE, step=3),
        arrow(775, 190, 680, 190, "Result", GREEN),
        db_icon(600, 340, "Ledger"),
        arrow(600, 185, 600, 295, "Write entries", PURPLE, step=4, label_dy=-6),
        arrow(830, 185, 660, 300, "Webhook: paid", GREEN, step=5, label_dy=18),
        service_box(300, 340, "Order: PAID", w=140, h=56),
        arrow(530, 340, 375, 340, "Confirm", GREEN, step=6, label_dy=-18),
        pill(225, 450, 340, "The app sends a token, never the card number", LBL, BLUE),
        pill(675, 450, 360, "Webhook confirms; ledger is the record", LGR, GREEN),
        T(450, 530, "The provider holds the card. We hold the order and the ledger", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_53_ledger():
    w, h = 900, 560
    parts = [
        T(450, 34, "Double-entry ledger: every payment is two lines that add to zero", 17, 700, SLATE),
        '<rect x="90" y="80" width="720" height="44" fill="#47546B"/>',
        T(190, 109, "Entry", 14, 700, "#FFFFFF"),
        T(400, 109, "Account", 14, 700, "#FFFFFF"),
        T(610, 109, "Debit", 14, 700, "#FFFFFF"),
        T(740, 109, "Credit", 14, 700, "#FFFFFF"),
    ]
    rows = [
        ("1  Customer pays 20", "Customer card", "20", ""),
        ("", "FoodTown holding", "", "20"),
        ("2  Restaurant share 14", "FoodTown holding", "14", ""),
        ("", "Restaurant payable", "", "14"),
        ("3  Courier share 3", "FoodTown holding", "3", ""),
        ("", "Courier payable", "", "3"),
        ("4  FoodTown fee 3", "FoodTown holding", "3", ""),
        ("", "FoodTown revenue", "", "3"),
    ]
    y = 124
    for i, (e, a, dr, cr) in enumerate(rows):
        f = "#FFFFFF" if (i // 2) % 2 == 0 else "#F2F5FA"
        parts.append(f'<rect x="90" y="{y}" width="720" height="38" fill="{f}" stroke="#CBD5E1"/>')
        parts.append(T(190, y + 25, e, 13, 700, SLATE))
        parts.append(T(400, y + 25, a, 13, 400, SLATE))
        parts.append(T(610, y + 25, dr, 14, 700, BLUE))
        parts.append(T(740, y + 25, cr, 14, 700, GREEN))
        y += 38
    parts += [
        pill(250, 470, 340, "Total debits = total credits, always", LGR, GREEN),
        pill(650, 470, 340, "Never edit a line: add a reversing entry", YEL, YST),
        T(450, 540, "A ledger only grows. A mistake is fixed by a new line, not by an edit", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_54_hardening():
    w, h = 900, 560
    parts = [
        T(450, 34, "Hardening: several walls, so one failure is not a breach", 17, 700, SLATE),
        user_box(60, 280, show_browser=False, show_mobile=True, label="Client"),
        service_box(240, 280, "Edge: WAF + DDoS", w=160, h=70),
        service_box(450, 280, "Gateway: auth + limit", w=170, h=70),
        service_box(660, 280, "Services", w=130, h=70),
        db_icon(840, 280, "Database"),
        arrow(115, 280, 160, 280, "", BLUE),
        arrow(320, 280, 365, 280, "", BLUE),
        arrow(535, 280, 595, 280, "", BLUE),
        arrow(725, 280, 790, 280, "", BLUE),
        pill(240, 160, 230, "Blocks floods and bad requests", LBL, BLUE),
        pill(450, 110, 230, "Checks login, rate limit, size", LBL, BLUE),
        pill(660, 160, 230, "Least privilege, secrets in a vault", LGR, GREEN),
        pill(765, 400, 250, "Encrypted data, tested backups", LGR, GREEN),
        pill(150, 400, 250, "TLS everywhere, cards by token", LGR, GREEN),
        pill(450, 400, 300, "Timeouts, jittered retries, breakers", YEL, YST),
        pill(450, 470, 700, "Every action is logged, so a problem can be traced", "#EDE9FE", PURPLE),
        T(450, 540, "Assume one wall will fail, and build the next one anyway", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_51_idempotency.png", fig_51_idempotency()),
             ("sbs_52_payment_flow.png", fig_52_payment_flow()),
             ("sbs_53_ledger.png", fig_53_ledger()),
             ("sbs_54_hardening.png", fig_54_hardening())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
