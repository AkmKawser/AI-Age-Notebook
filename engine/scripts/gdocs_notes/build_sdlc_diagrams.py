"""Alex Xu style diagrams for SDLC 0.1 - 0.7 study notes."""

import asyncio
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    bucket_icon,
    db_icon,
    elbow_arrow,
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

OUT_DIR = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\sdlc_diagrams")


def fig_sdlc_01_phases_loop():
    w, h = 1024, 540
    parts = [
        tier_box(45, 85, 290, 390, "Planning & Design (Docs)"),
        tier_box(365, 85, 290, 390, "Build & Test (Git + CI VM)"),
        tier_box(685, 85, 295, 390, "Deploy & Operate (Prod)"),
        service_box(190, 175, "1. Plan & Specs\n(Requirements)", w=190, h=64),
        service_box(190, 345, "2. Design & RFC\n(Architecture Doc)", w=190, h=64),
        service_box(510, 175, "3. Code & PR\n(.git Snapshot)", w=190, h=64),
        server_icon(510, 345, "4. CI Runner VM", "Build + Test"),
        load_balancer_icon(830, 175, "5. Release LB"),
        server_cluster_icon(830, 345, "6. Prod Servers"),
        arrow(190, 210, 190, 308, "Clarify", COLORS["arrow_blue"], step=1, label_dx=34),
        arrow(290, 345, 415, 195, "Implement", COLORS["arrow_blue"], step=2, label_dy=-14),
        arrow(510, 210, 510, 295, "Run Suite", COLORS["arrow_purple"], step=3, label_dx=42),
        arrow(565, 335, 780, 185, "Ship Artifact", COLORS["arrow_green"], step=4, label_dy=-14),
        arrow(830, 220, 830, 295, "Route", COLORS["arrow_green"], step=5, label_dx=30),
        elbow_arrow([(760, 385), (760, 505), (190, 505), (190, 385)], "7. Telemetry & Postmortem Feedback", COLORS["arrow_purple"], dashed=True, label_pos=(475, 495)),
    ]
    return wrap_svg("\n".join(parts), w, h, title="SDLC End-to-End Lifecycle & Physical Artifacts"), w, h


def fig_sdlc_02_models_compare():
    w, h = 1024, 580
    parts = [
        tier_box(45, 75, 935, 138, "1. Waterfall — Sequential One-Way Phase Gates (Months per Release)"),
        tier_box(45, 232, 935, 145, "2. Agile / Scrum — Fixed 2-Week Iterative Sprints (Working Software Each Sprint)"),
        tier_box(45, 396, 935, 168, "3. DevOps / Continuous Delivery — Automated Small-Batch Pipeline (Hours / Daily)"),
        # Row 1
        service_box(160, 130, "Requirements", w=140, h=48),
        service_box(390, 130, "Design", w=130, h=48),
        service_box(610, 130, "Build & Test", w=140, h=48),
        service_box(840, 130, "Release", w=130, h=48),
        arrow(232, 130, 322, 130, "", COLORS["arrow_blue"]),
        arrow(458, 130, 538, 130, "", COLORS["arrow_blue"]),
        arrow(682, 130, 772, 130, "", COLORS["arrow_blue"]),
        # Row 2
        service_box(170, 290, "Backlog", w=135, h=48),
        service_box(430, 290, "2-Week Sprint\nBuild + Test", w=160, h=54),
        service_box(700, 290, "Sprint Demo", w=145, h=48),
        arrow(240, 290, 345, 290, "Plan", COLORS["arrow_purple"], label_dy=-12),
        arrow(515, 290, 622, 290, "Ship", COLORS["arrow_green"], label_dy=-12),
        arrow(700, 320, 170, 320, "Feedback", COLORS["arrow_purple"], dashed=True, label_dy=14),
        # Row 3
        service_box(160, 455, "Small PR", w=130, h=48),
        server_icon(430, 455, "CI Runner", "Auto Test"),
        load_balancer_icon(680, 455, "Canary LB"),
        server_cluster_icon(870, 455, "Prod Fleet"),
        arrow(228, 455, 375, 455, "Commit", COLORS["arrow_blue"], label_dy=-12),
        arrow(485, 455, 635, 455, "Deploy", COLORS["arrow_green"], label_dy=-12),
        arrow(725, 455, 815, 455, "Monitor", COLORS["arrow_purple"], label_dy=-12),
    ]
    return wrap_svg("\n".join(parts), w, h, title="SDLC Models: Waterfall vs. Agile Sprints vs. Continuous DevOps"), w, h


def fig_sdlc_03_rfc_adr_flow():
    w, h = 1024, 500
    parts = [
        tier_box(45, 90, 935, 350, "Design Governance Flow (Before Writing Production Code)"),
        service_box(155, 250, "1. Product Spec\n(FR + NFR SLA)", w=165, h=68),
        service_box(395, 250, "2. RFC Draft\n(Options & Risks)", w=165, h=68),
        service_box(640, 250, "3. Peer Review\n(Staff Sign-Off)", w=165, h=68),
        bucket_icon(875, 175, "4. ADR in Git\n(/docs/adr/*.md)"),
        server_cluster_icon(875, 345, "5. Build Phase\n(Code + Tests)"),
        arrow(240, 250, 310, 250, "Propose", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(480, 250, 555, 250, "Debate", COLORS["arrow_purple"], step=2, label_dy=-14),
        arrow(725, 225, 825, 162, "Lock Decision", COLORS["arrow_green"], step=3, label_dy=-14),
        arrow(725, 275, 820, 335, "Implement", COLORS["arrow_blue"], step=4, label_dy=16),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Requirements Engineering, RFC Review & Immutable ADR Records"), w, h


def fig_sdlc_04_git_branching_pr():
    res = sequence_diagram(
        ["Dev (.git Local)", "GitHub Remote", "CI Runner VM", "Peer Reviewer"],
        [
            (0, 1, "1. git push origin feat/login (Snapshot)", COLORS["arrow_blue"]),
            (1, 2, "2. Trigger Webhook -> Run Unit & Lint", COLORS["arrow_purple"]),
            (2, 1, "3. Report Green Check Status", COLORS["arrow_green"]),
            (1, 3, "4. Request Code Review on Pull Request", COLORS["arrow_blue"]),
            (3, 1, "5. Approve PR (LGTM)", COLORS["arrow_green"]),
            (1, 0, "6. Squash & Merge to main (Feature Flag Off)", COLORS["arrow_purple"]),
        ],
        w=980,
        h=520,
        title="Trunk-Based Development: Short-Lived Branch, CI Gate & Peer Review",
    )
    svg = res[0] if isinstance(res, tuple) else res
    return svg, 980, 520


def fig_sdlc_05_cicd_canary_bluegreen():
    w, h = 1024, 520
    parts = [
        tier_box(45, 85, 420, 375, "CI / Artifact Pipeline (Build Once)"),
        tier_box(495, 85, 485, 375, "CD Progressive Delivery (Canary Rollout)"),
        service_box(145, 185, "Git Push\n(main)", w=130, h=62),
        server_icon(355, 185, "CI Runner VM", "Test + Docker"),
        bucket_icon(255, 355, "Artifact Registry\n(v2.1 Image)"),
        load_balancer_icon(610, 260, "Edge LB"),
        server_cluster_icon(855, 175, "v1.0 Fleet (95%)"),
        server_icon(855, 355, "v2.1 Canary (5%)", "Watch Error Rate"),
        arrow(212, 185, 300, 185, "Run", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(355, 265, 295, 315, "Push Image", COLORS["arrow_purple"], step=2, label_dx=48),
        arrow(310, 350, 565, 270, "Deploy v2.1", COLORS["arrow_green"], step=3, label_dy=-14),
        arrow(655, 240, 795, 180, "95% Traffic", COLORS["arrow_blue"], step=4, label_dy=-14),
        arrow(655, 280, 800, 345, "5% Canary", COLORS["arrow_purple"], step=5, label_dy=16),
    ]
    return wrap_svg("\n".join(parts), w, h, title="CI/CD Pipeline: Build-Once Artifact & Canary Traffic Shifting"), w, h


def fig_sdlc_06_env_incident_postmortem():
    w, h = 1024, 520
    parts = [
        tier_box(45, 85, 520, 375, "Isolated Environments (12-Factor Config)"),
        tier_box(595, 85, 385, 375, "Production Operations & Learning"),
        server_icon(145, 200, "Dev Env", "Local / Sandbox"),
        server_icon(305, 200, "Staging Env", "Prod-Like DB"),
        server_cluster_icon(465, 200, "Prod Fleet"),
        db_icon(305, 365, "Env Secrets", "Per-Env Vars"),
        service_box(785, 175, "1. Alert & On-Call\n(Pager + Runbook)", w=205, h=64),
        service_box(785, 345, "2. Blameless Postmortem\n(Root Cause + Fix)", w=220, h=68),
        arrow(200, 200, 250, 200, "Promote", COLORS["arrow_blue"], label_dy=-12),
        arrow(360, 200, 410, 200, "Deploy", COLORS["arrow_green"], label_dy=-12),
        arrow(305, 320, 305, 268, "Inject Config", COLORS["arrow_purple"], label_dx=48),
        arrow(525, 195, 680, 175, "SLO Breach", COLORS["arrow_red"], step=1, label_dy=-14),
        arrow(785, 210, 785, 305, "Mitigate First", COLORS["arrow_purple"], step=2, label_dx=52),
        elbow_arrow([(675, 355), (610, 355), (610, 492), (145, 492), (145, 268)], "3. Action Items Prevent Repeat Outages", COLORS["arrow_green"], dashed=True, label_pos=(380, 482)),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Environment Parity, 12-Factor Config & Blameless Postmortem Loop"), w, h


def fig_sdlc_07_devsecops_shift_left():
    w, h = 1024, 480
    parts = [
        tier_box(45, 90, 935, 320, "Shift-Left DevSecOps Security Gates (Catch Vulnerabilities Early)"),
        service_box(155, 235, "1. Design\nThreat Model", w=155, h=68),
        service_box(385, 235, "2. IDE / Git\nSecret Scan", w=155, h=68),
        service_box(615, 235, "3. CI Runner\nSAST + SCA", w=155, h=68),
        service_box(850, 235, "4. Staging / Prod\nDAST + WAF", w=165, h=68),
        arrow(235, 235, 305, 235, "STRIDE", COLORS["arrow_blue"], step=1, label_dy=-14),
        arrow(465, 235, 535, 235, "Block Keys", COLORS["arrow_purple"], step=2, label_dy=-14),
        arrow(695, 235, 765, 235, "CVE Gate", COLORS["arrow_green"], step=3, label_dy=-14),
    ]
    return wrap_svg("\n".join(parts), w, h, title="DevSecOps: Security Gates Embedded Across Every SDLC Phase"), w, h


async def main():
    specs = [
        ("sdlc_01_phases_loop.png", fig_sdlc_01_phases_loop()),
        ("sdlc_02_models_compare.png", fig_sdlc_02_models_compare()),
        ("sdlc_03_rfc_adr_flow.png", fig_sdlc_03_rfc_adr_flow()),
        ("sdlc_04_git_branching_pr.png", fig_sdlc_04_git_branching_pr()),
        ("sdlc_05_cicd_canary_bluegreen.png", fig_sdlc_05_cicd_canary_bluegreen()),
        ("sdlc_06_env_incident_postmortem.png", fig_sdlc_06_env_incident_postmortem()),
        ("sdlc_07_devsecops_shift_left.png", fig_sdlc_07_devsecops_shift_left()),
    ]
    await render_alex_xu_specs(specs, OUT_DIR)
    print(f"Rendered {len(specs)} SDLC diagrams to {OUT_DIR}")


if __name__ == "__main__":
    asyncio.run(main())
