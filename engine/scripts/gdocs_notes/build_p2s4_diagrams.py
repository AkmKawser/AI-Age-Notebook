"""Alex Xu style diagrams for Project 2, Step 4 (counting clicks). Output: p2s4_*.png"""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import (db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs,
                              service_box, mq_icon, cache_icon)

RED = "#DC2626"
YEL = "#FEF9C3"
YST = "#CA8A04"
LBL = "#DBEAFE"
LGR = "#DCFCE7"
LRD = "#FEE2E2"
LPU = "#EDE9FE"
GRY = "#F1F5F9"


def bar(x, y, w, h, fill, stroke):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2.4"/>'


def fig_01_hotrow():
    w, h = 900, 560
    parts = [T(450, 34, "The naive counter: every click updates the same row", 17, 700, SLATE)]
    ys = [95, 150, 205, 260]
    for i, y in enumerate(ys):
        parts.append(service_box(120, y, f"App server {i + 1}", w=150, h=42))
        parts.append(arrow(197, y, 433, 190, "", BLUE if i != 3 else BLUE))
    parts.append(T(120, 305, "... 6 servers in all", 12, 400, MUTED))
    parts.append(T(330, 288, "UPDATE links SET", 12, 700, MUTED))
    parts.append(T(330, 306, "clicks = clicks + 1", 12, 700, MUTED))
    parts.append(f'<rect x="440" y="120" width="190" height="140" rx="14" fill="{LRD}" stroke="{RED}" stroke-width="3"/>')
    parts.append(T(535, 152, "Row 8812345", 15, 700, SLATE))
    parts.append(T(535, 176, "clicks = 7,204,311", 13, 400, SLATE))
    parts.append(T(535, 204, "row lock: one writer", 13, 700, RED))
    parts.append(T(535, 224, "at a time", 13, 700, RED))
    parts.append(T(535, 246, "(the others wait in line)", 12, 400, MUTED))
    parts.append(db_icon(785, 190, "Primary database"))
    parts.append(arrow(632, 190, 720, 190, "commit", RED))
    parts.append(bar(60, 340, 780, 34, LGR, GREEN))
    parts.append(T(450, 363, "What one hot row can take: about 1,000 updates a second", 13, 700, SLATE))
    parts.append(bar(60, 384, 780, 34, LRD, RED))
    parts.append(T(450, 407, "What a viral link sends: 5,000 clicks a second", 13, 700, SLATE))
    parts += [
        pill(450, 455, 840, "The queue for the lock grows by 4,000 clicks every second, so redirects slow down or time out", LRD, RED),
        pill(450, 497, 840, "A redirect must never wait for a counter. The count has to be taken off the hot path", LBL, BLUE),
        T(450, 540, "One popular link can stop the whole product, because the counter and the redirect share a row", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_pipeline():
    w, h = 900, 560
    parts = [T(450, 34, "The counting pipeline: answer first, count after", 17, 700, SLATE)]
    parts.append(user_box(80, 120, show_browser=True, show_mobile=False, label="Visitor"))
    parts.append(service_box(250, 120, "App server\nredirect 302,\nthen buffer", w=140, h=70))
    parts.append(arrow(120, 120, 178, 120, "click", BLUE))
    parts.append(arrow(250, 85, 250, 62, "", GREEN))
    parts.append(T(330, 62, "answer first", 12, 700, GREEN))
    parts.append(mq_icon(470, 120, "Kafka: clicks"))
    parts.append(arrow(322, 120, 410, 120, "batch of events", BLUE))
    parts.append(T(470, 190, "12 partitions, key = link", 12, 400, MUTED))
    parts.append(service_box(690, 120, "Stream aggregator\n1-minute windows", w=170, h=64))
    parts.append(arrow(530, 120, 604, 120, "", BLUE))
    parts.append(service_box(250, 290, "Raw archive\n(object storage)", w=160, h=64))
    parts.append(arrow(420, 205, 330, 262, "copy all", MUTED, dashed=True, label_dx=-30))
    parts.append(db_icon(470, 300, "Analytics store"))
    parts.append(arrow(690, 152, 530, 275, "upsert per window", GREEN))
    parts.append(cache_icon(690, 300, "Live totals"))
    parts.append(arrow(690, 152, 690, 272, "+N", GREEN))
    parts.append(service_box(810, 300, "Dashboard\nAPI", w=100, h=64))
    parts.append(arrow(727, 300, 758, 300, "", BLUE))
    parts.append(arrow(540, 300, 650, 300, "", MUTED, dashed=True))
    parts += [
        pill(450, 395, 840, "The redirect only drops an event in a local buffer; it never waits for Kafka or the database", LGR, GREEN),
        pill(450, 440, 840, "12,000 events a second become about 3,000 row writes a second after 1-minute windows", LBL, BLUE),
        pill(450, 485, 840, "The raw archive lets a nightly job recount everything, so a bug can be repaired", YEL, YST),
        T(450, 532, "A queue in the middle turns a spike into a line, and a line is easy to work off", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_windows():
    w, h = 900, 560
    parts = [T(450, 34, "Windows, late clicks and duplicates", 17, 700, SLATE)]
    x0, x1 = 60, 840
    parts.append(f'<line x1="{x0}" y1="190" x2="{x1}" y2="190" stroke="{SLATE}" stroke-width="3"/>')
    wins = [(60, 320, "12:00 to 12:01", LBL, BLUE, "count = 412"), (320, 580, "12:01 to 12:02", LGR, GREEN, "count = 389"),
            (580, 840, "12:02 to 12:03", YEL, YST, "open")]
    for a, b, name, f, s, cnt in wins:
        parts.append(f'<rect x="{a + 4}" y="96" width="{b - a - 8}" height="70" rx="12" fill="{f}" stroke="{s}" stroke-width="3"/>')
        parts.append(T((a + b) / 2, 126, name, 14, 700, SLATE))
        parts.append(T((a + b) / 2, 150, cnt, 13, 400, SLATE))
    for x in (110, 150, 190, 240, 280, 360, 410, 470, 520, 640, 700):
        parts.append(f'<circle cx="{x}" cy="190" r="6" fill="{BLUE}"/>')
    parts.append(f'<circle cx="250" cy="190" r="0"/>')
    parts.append(f'<line x1="610" y1="82" x2="610" y2="230" stroke="{RED}" stroke-width="3" stroke-dasharray="7 5"/>')
    parts.append(T(730, 250, "watermark: newest time minus 2 minutes", 12, 700, RED))
    parts.append(f'<circle cx="395" cy="190" r="8" fill="{RED}"/>')
    parts.append(arrow(395, 215, 395, 300, "late click (arrives 4 min late)", RED))
    parts.append(service_box(395, 330, "Correction job\nadds +1 to 12:01", w=170, h=56))
    parts.append(service_box(160, 330, "Duplicate event\n(same event id)", w=160, h=56))
    parts.append(arrow(160, 215, 160, 300, "sent twice", MUTED))
    parts.append(service_box(640, 330, "Write rule:\nSET count = 389\nnot count + 389", w=180, h=70, fill=LGR, stroke=GREEN))
    parts.append(arrow(480, 330, 548, 330, "", GREEN))
    parts += [
        pill(450, 405, 840, "A window closes when the watermark passes it. Clicks that arrive later go to a correction path", LBL, BLUE),
        pill(450, 450, 840, "Kafka delivers at least once, so a click can arrive twice. The aggregator drops repeated event ids", LRD, RED),
        pill(450, 495, 840, "Each window is written as SET, so re-running a window after a crash gives the same number", LGR, GREEN),
        T(450, 540, "At least once delivery plus a repeatable write gives an exactly once result", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_04_unique():
    w, h = 900, 560
    parts = [T(450, 34, "How many different visitors? Exact is costly, approximate is cheap", 17, 700, SLATE)]
    parts.append(T(450, 70, "One viral link, 10 million different visitors", 14, 400, MUTED))
    parts.append(T(165, 118, "Exact: keep every visitor id", 15, 700, SLATE))
    parts.append(bar(60, 132, 780, 40, LRD, RED))
    parts.append(T(450, 158, "160 MB for this one link (16 bytes per visitor, 10 million visitors)", 13, 700, SLATE))
    parts.append(T(180, 210, "HyperLogLog: keep a tiny sketch", 15, 700, SLATE))
    parts.append(bar(60, 224, 11, 40, LGR, GREEN))
    parts.append(T(450, 250, "12 KB for any link, big or small", 13, 700, SLATE))
    parts.append(T(450, 288, "(the green bar is 13,000 times shorter; error about 0.8 percent)", 12, 400, MUTED))
    parts.append(service_box(130, 345, "Visitor id\n(hashed, daily salt)", w=170, h=60))
    parts.append(service_box(375, 345, "Hash, look at the\nleading zero bits", w=190, h=60))
    parts.append(service_box(620, 345, "16,384 small\nregisters (12 KB)", w=170, h=60, fill=LGR, stroke=GREEN))
    parts.append(service_box(820, 345, "Estimate", w=110, h=60))
    parts.append(arrow(215, 345, 278, 345, "", BLUE))
    parts.append(arrow(472, 345, 533, 345, "", BLUE))
    parts.append(arrow(706, 345, 765, 345, "", BLUE))
    parts += [
        pill(450, 410, 840, "Merge is easy: take the larger value in each register. Two servers or two days combine without double counting", LBL, BLUE),
        pill(450, 455, 840, "Total clicks stay exact, because a counter is cheap. Only the unique count is approximate", LGR, GREEN),
        pill(450, 500, 840, "Store a hashed visitor id with a daily salt, never the raw address, to respect privacy", YEL, YST),
        T(450, 545, "Where an exact answer costs gigabytes, a 1 percent answer costs kilobytes", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p2s4_01_hotrow.png", fig_01_hotrow()),
             ("p2s4_02_pipeline.png", fig_02_pipeline()),
             ("p2s4_03_windows.png", fig_03_windows()),
             ("p2s4_04_unique.png", fig_04_unique())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
