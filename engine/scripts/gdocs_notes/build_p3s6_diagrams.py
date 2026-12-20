"""Alex Xu style diagrams for Project 3, Step 6 (media and notifications). Output: p3s6_*.png"""
import asyncio
from build_step_by_step_diagrams import *  # noqa: F401,F403
from build_step_by_step_diagrams import T, B, pill, OUT_DIR, BLUE, GREEN, PURPLE, SLATE, MUTED
from alex_xu_diagrams import (db_icon, server_icon, user_box, arrow, tier_box, wrap_svg, render_alex_xu_specs,
                              service_box)

RED = "#DC2626"
ORG = "#EA580C"
YEL = "#FEF9C3"
YST = "#CA8A04"
LBL = "#DBEAFE"
LGR = "#DCFCE7"
LRD = "#FEE2E2"
LPU = "#EDE9FE"
LOR = "#FFEDD5"


def box(x, y, w, h, fill, stroke, lines):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="3"/>']
    n = len(lines)
    top = y + h / 2 - (n - 1) * 11 + 5
    for i, (txt, size, wt) in enumerate(lines):
        out.append(T(x + w / 2, top + i * 22, txt, size, wt, SLATE))
    return "\n".join(out)


def fig_01_upload():
    w, h = 900, 650
    parts = [T(450, 34, "The photo goes straight to storage; the app servers only hand out the pass", 17, 700, SLATE)]
    xs = [25, 202, 379, 556, 733]
    names = [("Phone", "resizes to 2048 px", LBL, BLUE), ("Raw bucket", "private, original", LGR, GREEN),
             ("Queue", "one job per photo", YEL, YST), ("Image workers", "check, strip, resize", LPU, PURPLE),
             ("Media bucket", "3 sizes, public read", LGR, GREEN)]
    for x, (a, b, f, s) in zip(xs, names):
        parts.append(box(x, 100, 125, 80, f, s, [(a, 13, 700), (b, 11, 400)]))
    for i, lab in enumerate(["2", "3", "4", "5"]):
        x1 = xs[i] + 127
        x2 = xs[i + 1] - 2
        parts.append(arrow(x1, 140, x2, 140, "", SLATE))
        parts.append(T((x1 + x2) / 2, 126, lab, 14, 700, RED))
    parts.append(box(25, 270, 300, 80, LOR, ORG, [("API with media table", 14, 700), ("status: uploading, processing, ready", 12, 400)]))
    parts.append(arrow(87, 182, 87, 268, "", BLUE))
    parts.append(T(290, 226, "1  ask for a slot, get a signed URL", 12, 700, RED))
    parts.append(box(556, 270, 200, 80, LOR, ORG, [("Media table", 14, 700), ("one row per photo", 12, 400)]))
    parts.append(arrow(327, 310, 554, 310, "write row: uploading", ORG, label_dy=-10))
    parts.append(arrow(618, 182, 618, 268, "", PURPLE))
    parts.append(T(700, 226, "6  mark ready", 12, 700, RED))
    parts.append(box(25, 440, 300, 80, LBL, BLUE, [("Post store and fan-out", 14, 700), ("Steps 1 to 3, starts only now", 12, 400)]))
    parts.append(arrow(175, 352, 175, 438, "", BLUE))
    parts.append(T(300, 400, "7  publish when all photos are ready", 12, 700, RED))
    parts.append(pill(450, 575, 840, "Big files never pass through the API servers: they would tie up threads and memory", YEL, YST))
    parts.append(pill(450, 625, 840, "A post becomes visible to followers only after its photos are ready: no broken images", LGR, GREEN))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_cdn():
    w, h = 900, 650
    parts = [T(450, 34, "One photo, three sizes, and four places to find it before storage is touched", 17, 700, SLATE)]
    layers = [("Phone cache", "the same photo is not fetched twice", LBL, BLUE, 75),
              ("CDN edge (PoP near the reader)", "serves 95 percent of requests", LGR, GREEN, 190),
              ("Origin shield (one big cache)", "catches 80 percent of the misses", LPU, PURPLE, 305),
              ("Object storage", "sees about 1 request in 100", YEL, YST, 420)]
    for t, s, f, st, y in layers:
        parts.append(box(30, y, 380, 80, f, st, [(t, 14, 700), (s, 12, 400)]))
    for i in range(3):
        y = layers[i][4]
        parts.append(arrow(220, y + 82, 220, y + 108, "miss", RED, label_dy=-4))
    parts.append(T(560, 80, "Three sizes per photo", 15, 700, SLATE))
    sizes = [("Thumbnail", "150 px, about 8 KB", "avatars, small lists", LGR, GREEN),
             ("Feed size", "640 px WebP, about 50 KB", "the photo in the feed", LBL, BLUE),
             ("Full size", "1080 px, about 200 KB", "tap to enlarge", LPU, PURPLE)]
    for i, (a, b, c, f, s) in enumerate(sizes):
        parts.append(box(450, 100 + i * 100, 420, 84, f, s, [(a, 14, 700), (b, 12, 400), (c, 12, 400)]))
    parts.append(box(450, 410, 420, 70, LOR, ORG, [("Cache-Control: public, 1 year, immutable", 13, 700), ("the file name holds the media id and size", 12, 400)]))
    parts.append(pill(450, 565, 840, "Files never change, so they can be cached for a year; an edit is a new id, never an overwrite", YEL, YST))
    parts.append(pill(450, 615, 840, "10,500 image requests a second at peak become about 105 a second at storage", LGR, GREEN))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_push():
    w, h = 900, 620
    parts = [T(450, 34, "A push is a decision first and a delivery second", 17, 700, SLATE)]
    parts.append(box(25, 110, 150, 70, LBL, BLUE, [("New post by", 13, 700), ("a close friend", 12, 400)]))
    parts.append(box(25, 330, 150, 70, LBL, BLUE, [("Likes and replies", 13, 700), ("on my post", 12, 400)]))
    parts.append(box(230, 110, 190, 170, YEL, YST, [("Decide: send?", 14, 700), ("1  opted in", 12, 400), ("2  not a celebrity,", 12, 400), ("    or the bell is on", 12, 400), ("3  under 5 a day", 12, 400), ("4  not quiet hours", 12, 400)]))
    parts.append(arrow(177, 145, 228, 145, "", SLATE))
    parts.append(box(230, 330, 190, 70, LOR, ORG, [("Batcher", 13, 700), ("wait 5 min, send one", 12, 400)]))
    parts.append(arrow(177, 365, 228, 365, "", SLATE))
    parts.append(arrow(325, 328, 325, 282, "", ORG))
    parts.append(box(470, 150, 110, 70, LPU, PURPLE, [("Push queue", 13, 700), ("own queue", 11, 400)]))
    parts.append(arrow(422, 185, 468, 185, "", SLATE))
    parts.append(box(620, 150, 120, 70, LGR, GREEN, [("Senders", 13, 700), ("retry, back off", 11, 400)]))
    parts.append(arrow(582, 185, 618, 185, "", SLATE))
    parts.append(box(780, 150, 100, 70, LBL, BLUE, [("APNs / FCM", 12, 700), ("provider", 11, 400)]))
    parts.append(arrow(742, 185, 778, 185, "", SLATE))
    parts.append(box(610, 330, 140, 70, LOR, ORG, [("Device tokens", 13, 700), ("user to phones", 11, 400)]))
    parts.append(arrow(680, 328, 680, 222, "", ORG))
    parts.append(box(770, 330, 110, 70, LBL, BLUE, [("Phone", 13, 700), ("shows banner", 11, 400)]))
    parts.append(arrow(830, 222, 830, 328, "", SLATE))
    parts.append(pill(450, 470, 840, "Daily budget of 5 per user: at most 50 million a day, about 580 a second on average", YEL, YST))
    parts.append(pill(450, 522, 840, "A celebrity post to 600,000 bell users is sent in waves of 20,000 a second: about 30 seconds", LGR, GREEN))
    parts.append(pill(450, 574, 840, "A late push is worse than none: retry three times, then drop after 1 hour", LRD, RED))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p3s6_01_upload.png", fig_01_upload()), ("p3s6_02_cdn.png", fig_02_cdn()), ("p3s6_03_push.png", fig_03_push())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
