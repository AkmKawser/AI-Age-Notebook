"""Diagrams for Real-World Project 1 (SquareHealth-VMS). Output: rwp1_*.png"""
import asyncio
from build_step_by_step_diagrams import *  # noqa
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import arrow, wrap_svg, render_alex_xu_specs
from build_p4s2_diagrams import box, LBL, LGR, LRD, LPU, YEL, YST, GRY, RED


def fig_lifecycle():
    w, h = 900, 520
    p = [T(450, 34, "The 8-step lifecycle the project was built in", 16, 700, SLATE)]
    names = [("1", "Requirements", "SRS, UML, sources"), ("2", "Folder structure", "monorepo, layers"),
             ("3", "Contracts + UI", "DTOs, mock, prototype"), ("4", "Database", "schema, Flyway"),
             ("5", "Backend", "entities, services"), ("6", "Integration", "mock off, live API"),
             ("7", "Testing", "unit, slice, E2E"), ("8", "Deployment", "Docker, CI/CD")]
    for i, (n, a, b) in enumerate(names):
        col, row = i % 4, i // 4
        x, y = 40 + col * 215, 80 + row * 170
        fills = [LBL, LGR, LPU, YEL]
        p.append(box(x, y, 190, 100, f"Step {n}: {a}", fills[col], BLUE, 14, b))
        if col < 3:
            p.append(arrow(x + 190, y + 50, x + 215, y + 50, "", BLUE))
    p.append(pill(450, 440, 820, "Each step has its own specification file and a status line in one status matrix", YEL, YST))
    return wrap_svg("\n".join(p), w, h, title=""), w, h


def fig_arch():
    w, h = 900, 560
    p = [T(450, 34, "Three tiers, hosted on three free-tier services", 16, 700, SLATE)]
    p += [box(40, 90, 230, 120, "Flutter Web SPA", LBL, BLUE, 15, "Riverpod, Dio, Material 3"),
          box(335, 90, 230, 120, "Spring Boot 3, Java 21", LGR, GREEN, 15, "REST, JWT, Flyway"),
          box(630, 90, 230, 120, "PostgreSQL 16", LPU, PURPLE, 15, "6 tables, 8 indexes")]
    p.append(arrow(270, 150, 335, 150, "", BLUE)); p.append(arrow(565, 150, 630, 150, "", GREEN))
    p.append(T(302, 135, "HTTPS", 11, 700, BLUE)); p.append(T(597, 135, "JDBC", 11, 700, GREEN))
    p += [box(40, 290, 230, 70, "Netlify CDN", GRY, SLATE, 14, "serves the web build"),
          box(335, 290, 230, 70, "Render container", GRY, SLATE, 14, "runs the Docker image"),
          box(630, 290, 230, 70, "Managed cloud database", GRY, SLATE, 14, "backups, WAL")]
    for x in (155, 450, 745):
        p.append(arrow(x, 215, x, 288, "", MUTED))
    p.append(pill(450, 420, 820, "GitHub Actions builds and tests every push: markdown audit, Maven tests, JAR package", YEL, YST))
    p.append(T(450, 495, "Stateless backend: any number of copies can run behind the same database", 14, 700, MUTED))
    return wrap_svg("\n".join(p), w, h, title=""), w, h


def fig_er():
    w, h = 900, 560
    p = [T(450, 34, "Six tables. Vehicles sit in the middle", 16, 700, SLATE)]
    p += [box(330, 220, 240, 110, "vehicles", LGR, GREEN, 16, "vehicle_number UNIQUE, status, fuel"),
          box(40, 220, 220, 110, "drivers", LBL, BLUE, 15, "license_number UNIQUE"),
          box(640, 60, 230, 90, "vehicle_documents", LPU, PURPLE, 14, "type, expiry_date"),
          box(640, 400, 230, 90, "maintenance_logs", YEL, YST, 14, "date, cost, vendor"),
          box(40, 60, 220, 90, "users", GRY, SLATE, 15, "username UNIQUE, role"),
          box(40, 400, 220, 90, "audit_logs", LRD, RED, 15, "append-only trail")]
    p.append(arrow(260, 275, 330, 275, "", BLUE)); p.append(T(295, 262, "driver_id", 11, 700, BLUE))
    p.append(arrow(570, 240, 640, 130, "", PURPLE)); p.append(arrow(570, 310, 640, 420, "", YST))
    p.append(T(535, 175, "1 to many", 11, 700, PURPLE)); p.append(T(535, 385, "1 to many", 11, 700, YST))
    p.append(pill(450, 520, 820, "Documents and maintenance logs are deleted with their vehicle. The driver link is cleared, not deleted", GRY, SLATE))
    return wrap_svg("\n".join(p), w, h, title=""), w, h


def fig_state():
    w, h = 900, 450
    p = [T(450, 34, "Vehicle states and the moves allowed between them", 16, 700, SLATE)]
    S = {"AVAILABLE": (60, 90, LGR, GREEN), "IN_USE": (360, 90, LBL, BLUE), "MAINTENANCE": (660, 90, YEL, YST),
         "INACTIVE": (60, 280, GRY, SLATE), "RETIRED": (360, 280, LRD, RED)}
    for k, (x, y, f, s) in S.items():
        p.append(box(x, y, 180, 70, k, f, s, 15))
    p += [arrow(240, 115, 360, 115, "", GREEN), arrow(360, 145, 240, 145, "", BLUE),
          arrow(540, 115, 660, 115, "", YST), arrow(660, 145, 540, 145, "", YST),
          arrow(150, 160, 150, 280, "", SLATE), arrow(240, 310, 360, 310, "", RED)]
    p.append(T(300, 105, "dispatch", 11, 700, GREEN)); p.append(T(300, 162, "return", 11, 700, BLUE))
    p.append(T(600, 105, "damage", 11, 700, YST)); p.append(T(600, 162, "cleared", 11, 700, YST))
    p.append(T(95, 225, "deactivate", 11, 700, SLATE)); p.append(T(300, 300, "decommission", 11, 700, RED))
    p.append(pill(450, 410, 820, "Guards: no expired documents to dispatch, no active trip to deactivate, sign-off to leave maintenance", YEL, YST))
    return wrap_svg("\n".join(p), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("rwp1_01_lifecycle.png", fig_lifecycle()), ("rwp1_02_architecture.png", fig_arch()),
             ("rwp1_03_er.png", fig_er()), ("rwp1_04_state.png", fig_state())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
