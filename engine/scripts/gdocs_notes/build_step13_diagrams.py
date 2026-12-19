"""Alex Xu style diagrams for Step 13 (shipping safely). Output: sbs_59..63 PNG."""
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


def fig_59_pipeline():
    w, h = 900, 560
    parts = [T(450, 34, "A CI/CD pipeline: every change walks the same automatic path", 17, 700, SLATE)]
    xs = [90, 270, 450, 630, 810]
    names = ["Commit", "Build + test", "Package", "Staging", "Production"]
    notes = ["git push", "compile, unit tests", "container image", "integration, smoke", "canary, then all"]
    for x, n, t in zip(xs, names, notes):
        parts.append(service_box(x, 130, n, w=130, h=56))
        parts.append(T(x, 196, t, 13, 400, MUTED))
    for a, b in zip(xs[:-1], xs[1:]):
        parts.append(arrow(a + 65, 130, b - 65, 130, "", BLUE))
    parts += [
        pill(180, 290, 250, "Gate: all tests must pass", LBL, BLUE),
        pill(450, 290, 250, "Gate: image scanned and signed", LBL, BLUE),
        pill(720, 290, 250, "Gate: canary metrics healthy", LBL, BLUE),
        pill(450, 375, 760, "Any failed gate stops the release at once and tells the author", LRD, RED),
        pill(450, 440, 760, "Rollback: redeploy the last good version, in minutes, with one command", LGR, GREEN),
        T(450, 520, "Small, frequent, automatic releases are safer than big manual ones", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_60_pyramid():
    w, h = 900, 560
    parts = [
        T(450, 34, "The testing pyramid: many cheap tests, few expensive ones", 17, 700, SLATE),
        f'<polygon points="300,90 364.5,190 235.5,190" fill="{LRD}" stroke="{RED}" stroke-width="3"/>',
        f'<polygon points="235.5,190 364.5,190 432.3,295 167.7,295" fill="{YEL}" stroke="{YST}" stroke-width="3"/>',
        f'<polygon points="167.7,295 432.3,295 500,400 100,400" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>',
        T(300, 158, "E2E", 15, 700, SLATE),
        T(300, 249, "Integration", 15, 700, SLATE),
        T(300, 354, "Unit tests", 15, 700, SLATE),
        pill(710, 140, 330, "Few: the whole flow, slow, can be flaky", LRD, RED),
        pill(710, 245, 330, "Some: real database, real queue", YEL, YST),
        pill(710, 350, 330, "Many: one function, in milliseconds", LGR, GREEN),
        pill(450, 450, 760, "Cheap and fast at the bottom. Slow and costly at the top", LBL, BLUE),
        T(450, 515, "Run the base on every commit. Run the top less often, before a release", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_61_canary():
    w, h = 900, 560
    parts = [
        T(450, 34, "Canary release: try the new version on a few users first", 17, 700, SLATE),
        user_box(70, 120, show_browser=False, show_mobile=True, label="Customers"),
        service_box(330, 120, "Load balancer", w=170, h=60),
        arrow(125, 120, 240, 120, "", BLUE),
        f'<rect x="60" y="240" width="380" height="170" rx="14" fill="#F0FDFA" stroke="#0F766E" stroke-width="3"/>',
        T(250, 268, "Stable version (v1)", 15, 700, SLATE),
        service_box(250, 335, "App servers v1", w=180, h=52),
        f'<rect x="520" y="240" width="320" height="170" rx="14" fill="{YEL}" stroke="{YST}" stroke-width="3"/>',
        T(680, 268, "Canary (v2, new)", 15, 700, SLATE),
        service_box(680, 335, "App server v2", w=180, h=52),
        arrow(300, 150, 250, 232, "95%", BLUE, label_dx=-28),
        arrow(380, 150, 680, 232, "5%", PURPLE, label_dx=20),
        pill(450, 455, 760, "Compare error rate and latency of v2 against v1 for a few minutes", LBL, BLUE),
        pill(225, 510, 340, "Healthy: 5, 25, 50, then 100 percent", LGR, GREEN),
        pill(675, 510, 340, "Worse: send traffic back to v1", LRD, RED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_62_observability():
    w, h = 900, 560
    parts = [
        T(450, 34, "Observability: three kinds of signal, each answers a different question", 17, 700, SLATE),
        service_box(110, 280, "FoodTown\nservices", w=150, h=90),
    ]
    rows = [(130, "Metrics\nnumbers over time", "Alerts\npage the on-call person"),
            (280, "Logs\nevents with a request id", "Log search\nfind the error"),
            (430, "Traces\npath of one request", "Trace view\nfind the slow step")]
    for y, left, right in rows:
        parts.append(service_box(400, y, left, w=220, h=70))
        parts.append(service_box(745, y, right, w=240, h=70))
        parts.append(arrow(185, 280, 290, y, "", BLUE))
        parts.append(arrow(510, y, 625, y, "", PURPLE))
    parts.append(pill(450, 520, 820, "Alert on what customers feel (the SLO), then use logs and traces to find the cause", LGR, GREEN))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_63_iac():
    w, h = 900, 560
    parts = [
        T(450, 34, "Infrastructure as code: the servers are built from reviewed files", 17, 700, SLATE),
        service_box(100, 130, "Code in Git\nreviewed", w=150, h=70),
        service_box(300, 130, "Plan\nshow the changes", w=150, h=70),
        service_box(500, 130, "Apply\nbuild the resources", w=160, h=70),
        arrow(175, 130, 225, 130, "", BLUE),
        arrow(375, 130, 420, 130, "", BLUE),
        arrow(500, 168, 500, 238, "", PURPLE),
        f'<rect x="60" y="245" width="780" height="190" rx="14" fill="#F8FAFC" stroke="{SLATE}" stroke-width="3"/>',
        T(450, 270, "Cloud account", 15, 700, SLATE),
        f'<rect x="90" y="285" width="350" height="135" rx="12" fill="#F0FDFA" stroke="#0F766E" stroke-width="3"/>',
        f'<rect x="480" y="285" width="330" height="135" rx="12" fill="#F0FDFA" stroke="#0F766E" stroke-width="3"/>',
        T(265, 310, "Region 1", 14, 700, SLATE),
        T(645, 310, "Region 2 (same code)", 14, 700, SLATE),
    ]
    for cx in (150, 265, 380):
        parts.append(service_box(cx, 370, ["Network", "Servers", "Database"][(cx - 150) // 115], w=95, h=44))
    for cx in (540, 645, 750):
        parts.append(service_box(cx, 370, ["Network", "Servers", "Database"][(cx - 540) // 105], w=95, h=44))
    parts += [
        pill(450, 478, 760, "Drift: a change made by hand is found by the next plan and corrected", YEL, YST),
        T(450, 535, "Never click in the console to change production: change the code instead", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_59_pipeline.png", fig_59_pipeline()),
             ("sbs_60_pyramid.png", fig_60_pyramid()),
             ("sbs_61_canary.png", fig_61_canary()),
             ("sbs_62_observability.png", fig_62_observability()),
             ("sbs_63_iac.png", fig_63_iac())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
