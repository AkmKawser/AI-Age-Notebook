"""Alex Xu style diagrams for Step 8 (services, containers, Kubernetes). Output: cache/alex_xu_diagrams/sbs_39..42 PNG."""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import (db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs,
                              mq_icon, service_box, barrier_box)

RED = "#DC2626"
YEL = "#FEF9C3"
YST = "#CA8A04"
LBL = "#DBEAFE"
LGR = "#DCFCE7"
LRD = "#FEE2E2"


def fig_39_monolith_vs_services():
    w, h = 900, 560
    parts = [
        T(225, 36, "Before: one codebase, one deploy", 18, 700, "#B91C1C"),
        T(675, 36, "After: small services, deployed alone", 18, 700, GREEN),
        '<line x1="450" y1="20" x2="450" y2="540" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        B(225, 255, 360, 270, [], fill="#F8FAFC", stroke=SLATE),
        T(225, 138, "FoodTown backend (one program)", 15, 700, SLATE),
        pill(225, 185, 300, "Orders", LBL, BLUE),
        pill(225, 240, 300, "Menu and search", LBL, BLUE),
        pill(225, 295, 300, "Riders and delivery", LBL, BLUE),
        pill(225, 350, 300, "Notifications", LBL, BLUE),
        pill(225, 440, 380, "One bug can stop every feature", LRD, RED),
        pill(225, 492, 380, "Deploy all of it, or none of it", LRD, RED),
        service_box(545, 290, "API gateway", w=120, h=56),
        service_box(800, 120, "Orders", w=120, h=50),
        service_box(800, 225, "Menu", w=120, h=50),
        service_box(800, 330, "Delivery", w=120, h=50),
        service_box(800, 435, "Notify", w=120, h=50),
        arrow(605, 275, 738, 125, "", BLUE, step=1),
        arrow(605, 285, 738, 225, "", BLUE),
        arrow(605, 295, 738, 330, "", BLUE),
        arrow(605, 305, 738, 430, "", BLUE),
        pill(675, 505, 400, "Own team, own deploy, own number of copies", LGR, GREEN),
        T(450, 548, "Split by business job, so a change stays inside one box", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_40_vm_vs_container():
    w, h = 900, 560
    parts = [
        T(225, 36, "Virtual machines", 18, 700, "#B91C1C"),
        T(675, 36, "Containers", 18, 700, GREEN),
        '<line x1="450" y1="20" x2="450" y2="540" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        pill(225, 95, 360, "Starts in minutes", LRD, RED),
        pill(225, 145, 360, "Each one carries a full OS (gigabytes)", LRD, RED),
        pill(675, 95, 360, "Starts in seconds", LGR, GREEN),
        pill(675, 145, 360, "Shares the host kernel (megabytes)", LGR, GREEN),
        # left stack
        B(105, 285, 100, 48, ["App"], fill=LBL, stroke=BLUE),
        B(225, 285, 100, 48, ["App"], fill=LBL, stroke=BLUE),
        B(345, 285, 100, 48, ["App"], fill=LBL, stroke=BLUE),
        B(105, 345, 100, 56, ["Guest", "OS"], fill=LRD, stroke=RED),
        B(225, 345, 100, 56, ["Guest", "OS"], fill=LRD, stroke=RED),
        B(345, 345, 100, 56, ["Guest", "OS"], fill=LRD, stroke=RED),
        B(225, 415, 340, 44, ["Hypervisor"], fill="#EDE9FE", stroke=PURPLE),
        B(225, 470, 340, 44, ["Host hardware"], fill="#E2E8F0", stroke=SLATE),
        # right stack
        B(555, 300, 100, 70, ["App +", "libraries"], fill=LBL, stroke=BLUE),
        B(675, 300, 100, 70, ["App +", "libraries"], fill=LBL, stroke=BLUE),
        B(795, 300, 100, 70, ["App +", "libraries"], fill=LBL, stroke=BLUE),
        B(675, 370, 340, 44, ["Container engine"], fill="#EDE9FE", stroke=PURPLE),
        B(675, 420, 340, 44, ["Host OS (one shared kernel)"], fill=LRD, stroke=RED),
        B(675, 470, 340, 44, ["Host hardware"], fill="#E2E8F0", stroke=SLATE),
        T(450, 548, "A container is a light box around one program and what it needs", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_41_kubernetes_cluster():
    w, h = 900, 560
    COL = {"Pod: orders": (LBL, BLUE), "Pod: menu": (LGR, GREEN), "Pod: delivery": (YEL, YST)}
    parts = []
    for i, (cy, name, p1, p2) in enumerate([(120, "Node 1 (a server)", "Pod: orders", "Pod: orders"),
                                             (290, "Node 2 (a server)", "Pod: orders", "Pod: menu"),
                                             (460, "Node 3 (a server)", "Pod: menu", "Pod: delivery")]):
        parts += [B(690, cy, 380, 130, [], fill="#F8FAFC", stroke=SLATE),
                  T(690, cy - 46, name, 14, 700, SLATE),
                  pill(610, cy + 8, 160, p1, *COL[p1]),
                  pill(780, cy + 8, 160, p2, *COL[p2])]
    parts += [
        service_box(215, 110, "Control plane\nscheduler, API", w=190, h=70),
        arrow(310, 110, 498, 110, "Places Pods", PURPLE, dashed=True, label_dy=-22),
        user_box(60, 290, show_browser=False, show_mobile=True, label="Customer"),
        service_box(215, 290, "Ingress", w=100, h=54),
        service_box(370, 290, "Service", w=110, h=54),
        arrow(110, 290, 162, 290, "", BLUE, step=1),
        arrow(268, 290, 312, 290, "", BLUE, step=2),
        arrow(426, 275, 498, 130, "", GREEN),
        arrow(426, 290, 498, 290, "", GREEN, step=3),
        arrow(426, 305, 498, 450, "", GREEN),
        pill(215, 430, 330, "Deployment: keep 3 orders Pods running", "#EDE9FE", PURPLE),
        pill(215, 482, 330, "Service: one stable address for many Pods", YEL, YST),
        T(450, 548, "Kubernetes places the Pods, and the Service finds them", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_42_rolling_update():
    w, h = 900, 560
    parts = []
    lanes = [(100, "1. Before", ["v1", "v1", "v1"], [LBL, LBL, LBL], [BLUE, BLUE, BLUE], "3 Pods, version 1"),
             (215, "2. During", ["v1", "v1", "v2"], [LBL, LBL, LGR], [BLUE, BLUE, GREEN], "New Pod must pass its health check"),
             (330, "3. After", ["v2", "v2", "v2"], [LGR, LGR, LGR], [GREEN, GREEN, GREEN], "3 Pods, version 2")]
    for cy, label, names, fills, strokes, note in lanes:
        parts.append(T(85, cy, label, 16, 700, SLATE))
        for x, nm, f, s in zip((290, 450, 610), names, fills, strokes):
            parts.append(B(x, cy, 130, 60, [nm], fill=f, stroke=s))
        parts.append(pill(805, cy, 170, note if len(note) < 22 else "Wait for health check", YEL, YST))
    parts += [
        arrow(85, 125, 85, 188, "", SLATE),
        arrow(85, 240, 85, 303, "", SLATE),
        pill(450, 430, 780, "Rolling update: replace Pods one at a time, only after the health check passes", "#EDE9FE", PURPLE),
        pill(450, 482, 780, "Self-healing: a crashed Pod is replaced. Autoscaling: a busy service gets more Pods", LGR, GREEN),
        T(450, 548, "Users keep being served while the new version rolls out", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_39_monolith_vs_services.png", fig_39_monolith_vs_services()),
             ("sbs_40_vm_vs_container.png", fig_40_vm_vs_container()),
             ("sbs_41_kubernetes_cluster.png", fig_41_kubernetes_cluster()),
             ("sbs_42_rolling_update.png", fig_42_rolling_update())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
