"""Diagrams for Real-World Project 2 (WordPress publications, videos and courses site). Output: rwp2_*.png"""
import asyncio
from build_step_by_step_diagrams import *  # noqa
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import arrow, wrap_svg, render_alex_xu_specs
from build_p4s2_diagrams import box, LBL, LGR, LRD, LPU, YEL, YST, GRY, RED


def fig_arch():
    w, h = 900, 600
    p = [T(450, 34, "WordPress architecture: one site, five outside services", 16, 700, SLATE)]
    p += [box(40, 80, 200, 80, "Student browser", LBL, BLUE, 14, "phone or laptop, Bangla or English"),
          box(350, 80, 200, 80, "CDN and firewall", GRY, SLATE, 14, "cache, DDoS, TLS"),
          box(660, 80, 200, 80, "Page cache", GRY, SLATE, 14, "fast pages on mobile data")]
    p.append(arrow(240, 120, 350, 120, "", BLUE)); p.append(arrow(550, 120, 660, 120, "", SLATE))
    p += [box(40, 205, 820, 165, "", LGR, GREEN, 15, "")]
    p.append(T(450, 232, "WordPress application server (Nginx, PHP-FPM, WP-CLI)", 15, 700, SLATE))
    p += [box(60, 265, 180, 80, "Custom theme", LBL, BLUE, 13, "Bangla fonts, layout"),
          box(260, 265, 180, 80, "Shop plugin", LPU, PURPLE, 13, "cart, orders, coupons"),
          box(460, 265, 180, 80, "Course plugin", YEL, YST, 13, "lessons, progress"),
          box(660, 265, 180, 80, "Our own plugin", LRD, RED, 13, "payments, rules, audit")]
    p.append(arrow(450, 160, 450, 205, "", SLATE))
    p += [box(40, 450, 190, 70, "MariaDB", LPU, PURPLE, 14, "orders, users, progress"),
          box(250, 450, 190, 70, "Private file store", GRY, SLATE, 14, "PDFs, signed links"),
          box(460, 450, 190, 70, "Video platform", LBL, BLUE, 14, "protected streaming"),
          box(670, 450, 190, 70, "Payment gateways", YEL, YST, 14, "bKash, Nagad, bank, card")]
    for x in (135, 345, 555, 765):
        p.append(arrow(x, 370, x, 450, "", MUTED))
    p.append(pill(450, 565, 820, "Email and SMS go out through a transactional service. Everything is in Git and deployed by CI/CD", YEL, YST))
    return wrap_svg("\n".join(p), w, h, title=""), w, h


def fig_flow():
    w, h = 900, 520
    p = [T(450, 34, "From browsing to access: the purchase journey", 16, 700, SLATE)]
    steps = [("1", "Browse", "catalogue, search", LBL, BLUE), ("2", "Cart", "coupon, price in BDT", LBL, BLUE),
             ("3", "Checkout", "choose payment", LPU, PURPLE), ("4", "Gateway", "bKash, card, bank", YEL, YST),
             ("5", "Webhook", "signature checked", LRD, RED), ("6", "Order paid", "saved once only", LGR, GREEN),
             ("7", "Access", "download or enrol", LGR, GREEN), ("8", "Receipt", "email and SMS", GRY, SLATE)]
    for i, (n, a, b, f, s) in enumerate(steps):
        col, row = i % 4, i // 4
        x, y = 40 + col * 215, 80 + row * 170
        p.append(box(x, y, 190, 100, f"{n}. {a}", f, s, 14, b))
        if col < 3:
            p.append(arrow(x + 190, y + 50, x + 215, y + 50, "", s))
    p.append(pill(450, 400, 820, "Key rule, three layers: plugin check before payment, UNIQUE key on the order, and a webhook that is safe to repeat", YEL, YST))
    p.append(pill(450, 455, 820, "A repeated webhook or a double click can never create a second order or a second enrolment", GRY, SLATE))
    return wrap_svg("\n".join([x for x in p if x]), w, h, title=""), w, h


def fig_state():
    w, h = 900, 450
    p = [T(450, 34, "Order states and the moves allowed between them", 16, 700, SLATE)]
    S = {"PENDING": (60, 90, YEL, YST), "PAID": (360, 90, LGR, GREEN), "COMPLETED": (660, 90, LBL, BLUE),
         "FAILED": (60, 280, LRD, RED), "ON HOLD": (330, 280, LPU, PURPLE), "REFUNDED": (660, 280, GRY, SLATE)}
    for k, (x, y, f, s) in S.items():
        p.append(box(x, y, 180, 70, k, f, s, 15))
    p += [arrow(240, 125, 360, 125, "", GREEN), arrow(540, 125, 660, 125, "", BLUE),
          arrow(150, 160, 150, 280, "", RED), arrow(230, 160, 350, 280, "", PURPLE),
          arrow(450, 280, 450, 160, "", PURPLE), arrow(750, 160, 750, 280, "", SLATE)]
    p.append(T(300, 112, "payment confirmed", 11, 700, GREEN)); p.append(T(600, 112, "access granted", 11, 700, BLUE))
    p.append(T(95, 225, "payment failed", 11, 700, RED)); p.append(T(215, 262, "bank transfer waits", 11, 700, PURPLE))
    p.append(T(492, 225, "verified", 11, 700, PURPLE)); p.append(T(792, 225, "refund", 11, 700, SLATE))
    p.append(pill(450, 410, 820, "A refund removes access. A failed order never grants access. Every change is written to the audit log", YEL, YST))
    return wrap_svg("\n".join(p), w, h, title=""), w, h


def fig_cicd():
    w, h = 900, 520
    p = [T(450, 34, "CI/CD for WordPress: nothing reaches production by hand", 16, 700, SLATE)]
    steps = [("Pull request", "feature branch", LBL, BLUE), ("Static checks", "PHPCS, PHPStan, secrets scan", LPU, PURPLE),
             ("Automated tests", "PHPUnit, Playwright", YEL, YST), ("Build", "theme and plugin package", GRY, SLATE),
             ("Staging", "deploy, smoke test", LGR, GREEN), ("Approval", "owner clicks release", LRD, RED),
             ("Production", "deploy, health check", LGR, GREEN), ("Backup and rollback", "restore in minutes", GRY, SLATE)]
    for i, (a, b, f, s) in enumerate(steps):
        col, row = i % 4, i // 4
        x, y = 40 + col * 215, 80 + row * 170
        p.append(box(x, y, 190, 100, a, f, s, 14, b))
        if col < 3:
            p.append(arrow(x + 190, y + 50, x + 215, y + 50, "", s))
    p.append(pill(450, 410, 820, "Plugins and WordPress core are pinned to exact versions in a lock file, so staging equals production", YEL, YST))
    p.append(pill(450, 465, 820, "A failed check stops the pipeline. Only the main branch can deploy", GRY, SLATE))
    return wrap_svg("\n".join(p), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("rwp2_01_architecture.png", fig_arch()), ("rwp2_02_purchase_flow.png", fig_flow()),
             ("rwp2_03_order_state.png", fig_state()), ("rwp2_04_cicd.png", fig_cicd())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
