"""Alex Xu style diagrams for Project 2, Step 3 (time and abuse). Output: p2s3_*.png"""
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
LPU = "#EDE9FE"
GRY = "#F1F5F9"


def state_box(cx, cy, w, h, title, sub, fill, stroke):
    return (f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>'
            + T(cx, cy - 6, title, 16, 700, SLATE) + T(cx, cy + 20, sub, 13, 400, SLATE))


def fig_01_lifecycle():
    w, h = 900, 560
    parts = [T(450, 34, "Life of a TinyLink link: from active to gone", 17, 700, SLATE)]
    xs = [115, 340, 565, 790]
    parts.append(state_box(xs[0], 170, 170, 84, "Active", "redirects (302)", LGR, GREEN))
    parts.append(state_box(xs[1], 170, 170, 84, "Expired", "answers 410 Gone", YEL, YST))
    parts.append(state_box(xs[2], 170, 170, 84, "Soft-deleted", "row kept, 410 Gone", LPU, PURPLE))
    parts.append(state_box(xs[3], 170, 170, 84, "Hard-deleted", "row removed, 404", GRY, MUTED))
    parts.append(arrow(200, 170, 255, 170, "", BLUE))
    parts.append(arrow(425, 170, 480, 170, "", BLUE))
    parts.append(arrow(650, 170, 705, 170, "", BLUE))
    parts.append(T(228, 128, "expires_at", 12, 700, MUTED))
    parts.append(T(228, 144, "passes", 12, 700, MUTED))
    parts.append(T(453, 128, "janitor job", 12, 700, MUTED))
    parts.append(T(453, 144, "(5 min)", 12, 700, MUTED))
    parts.append(T(678, 128, "after 30", 12, 700, MUTED))
    parts.append(T(678, 144, "days", 12, 700, MUTED))
    parts.append(state_box(xs[0], 322, 170, 84, "Blocked", "warning page, no redirect", LRD, RED))
    parts.append(arrow(115, 212, 115, 280, "abuse found", RED))
    parts += [
        pill(560, 322, 640, "Owner delete: Active or Expired goes straight to Soft-deleted", LPU, PURPLE),
        pill(450, 405, 840, "Lazy check: every redirect compares expires_at with the clock, so expiry is exact", LGR, GREEN),
        pill(450, 450, 840, "Janitor job: marks expired rows in small batches and removes the cache entry", LBL, BLUE),
        pill(450, 495, 840, "Grace period of 30 days for undo and abuse review. Keys are never issued twice", YEL, YST),
        T(450, 541, "Four states, one clock, and a job that tidies up behind it", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def token(cx, cy, full):
    if full:
        return f'<circle cx="{cx}" cy="{cy}" r="15" fill="{YEL}" stroke="{YST}" stroke-width="3"/>' + T(cx, cy + 5, "T", 14, 700, SLATE)
    return f'<circle cx="{cx}" cy="{cy}" r="15" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="4 4"/>'


def fig_02_tokenbucket():
    w, h = 900, 560
    parts = [T(450, 34, "Token bucket: a burst is fine, a flood is refused", 17, 700, SLATE)]
    parts.append(f'<rect x="320" y="90" width="260" height="250" rx="16" fill="#FFFFFF" stroke="{BLUE}" stroke-width="4"/>')
    parts.append(T(450, 78, "Bucket for one address (capacity 20)", 14, 700, SLATE))
    n = 0
    for row in range(4):
        for col in range(5):
            full = n < 8
            parts.append(token(360 + col * 46, 130 + row * 50, full))
            n += 1
    parts.append(T(450, 330, "8 tokens left", 13, 700, SLATE))
    parts.append(service_box(110, 215, "Refill\n10 tokens\nper minute", w=150, h=76))
    parts.append(arrow(187, 215, 318, 215, "adds tokens", BLUE))
    parts.append(service_box(790, 140, "Request\ntakes 1 token", w=150, h=64))
    parts.append(arrow(582, 140, 713, 140, "", GREEN))
    parts.append(T(650, 128, "tokens left", 12, 700, GREEN))
    parts.append(T(790, 205, "201 Created", 14, 700, GREEN))
    parts.append(service_box(790, 290, "Bucket empty", w=150, h=64))
    parts.append(arrow(582, 290, 713, 290, "", RED))
    parts.append(T(650, 278, "no token", 12, 700, RED))
    parts.append(T(790, 355, "429 + Retry-After", 14, 700, RED))
    parts += [
        pill(450, 405, 840, "Allows a burst of up to 20 at once, and a steady 10 a minute after that", LGR, GREEN),
        pill(450, 450, 840, "State per client is two numbers: tokens left and time of last refill", LBL, BLUE),
        pill(450, 495, 840, "Kept in the shared cache and updated by one atomic script, so 6 servers agree", YEL, YST),
        T(450, 541, "The answer 429 tells a polite client exactly when to come back", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_createpipeline():
    w, h = 900, 560
    parts = [T(450, 34, "Create path: five gates before a link goes live", 17, 700, SLATE)]
    xs = [90, 270, 450, 630, 810]
    names = ["1. Rate limit", "2. Check URL", "3. Blocklist", "4. Save row", "5. Queue scan"]
    outs = [("429", RED), ("400", RED), ("403", RED), ("201 + key", GREEN), ("scan later", YST)]
    for i, (x, n) in enumerate(zip(xs, names)):
        parts.append(service_box(x, 150, n, w=140, h=60))
        parts.append(T(x, 205, outs[i][0], 15, 700, outs[i][1]))
        if i < 4:
            parts.append(arrow(x + 70, 150, xs[i + 1] - 70, 150, "", BLUE))
    parts.append(T(90, 225, "too many", 12, 400, MUTED))
    parts.append(T(270, 225, "not http(s), too long", 12, 400, MUTED))
    parts.append(T(450, 225, "known bad site", 12, 400, MUTED))
    parts.append(T(630, 225, "key from Step 1", 12, 400, MUTED))
    parts.append(T(810, 225, "after the answer", 12, 400, MUTED))
    parts.append(T(850, 276, "queue", 12, 700, BLUE))
    parts.append(service_box(810, 330, "Scan worker\n(fetch, check)", w=150, h=64))
    parts.append(arrow(810, 250, 810, 296, "", BLUE))
    parts.append(service_box(540, 330, "Block\nflag + cache delete", w=170, h=64))
    parts.append(arrow(735, 330, 627, 330, "bad", RED))
    parts.append(user_box(210, 330, show_browser=True, show_mobile=False, label="Visitor"))
    parts.append(arrow(250, 330, 453, 330, "reports abuse", RED))
    parts += [
        pill(450, 420, 840, "Gates 1 to 3 are cheap and run inside the request, in about 2 milliseconds", LGR, GREEN),
        pill(450, 465, 840, "The deep scan is slow, so it never blocks the visitor: it runs in the background", LBL, BLUE),
        pill(450, 510, 840, "A bad link found later is blocked by the same flag that Step 2 already checks on every hit", YEL, YST),
        T(450, 548, "Cheap checks first, slow checks after the answer", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_04_guessing():
    w, h = 900, 560
    parts = [T(450, 34, "Can a bot guess a link? Short keys, yes. Long keys, no.", 17, 700, SLATE)]
    parts.append(f'<rect x="30" y="64" width="410" height="290" rx="14" fill="{LRD}" stroke="{RED}" stroke-width="3"/>')
    parts.append(T(235, 98, "Public key: 7 characters", 16, 700, SLATE))
    for i, line in enumerate(["62 to the power 7 = 3.5 trillion keys",
                              "1 billion links exist",
                              "One random guess is live: 0.03 percent",
                              "Bot at 3,000 guesses a second",
                              "finds about 1 live link every second",
                              "(about 70,000 links a day)"]):
        parts.append(T(235, 140 + i * 32, line, 14, 400 if i not in (2, 4) else 700, SLATE))
    parts.append(f'<rect x="460" y="64" width="410" height="290" rx="14" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(665, 98, "Private key: 22 characters", 16, 700, SLATE))
    for i, line in enumerate(["62 to the power 22 = about 2.7 times 10 to the 39",
                              "(about 130 bits of randomness)",
                              "1 billion links exist",
                              "One random guess is live: about 1 in 10 to the 30",
                              "The bot would need longer than",
                              "the age of the universe"]):
        parts.append(T(665, 140 + i * 32, line, 14, 400 if i not in (3, 5) else 700, SLATE))
    parts += [
        pill(450, 395, 840, "A limit of 20 misses a minute per address slows one bot, but 1,000 addresses still find about 8,000 links a day", YEL, YST),
        pill(450, 440, 840, "So rate limiting is a speed bump, not a lock. Only a long random key keeps a link private", LBL, BLUE),
        pill(450, 485, 840, "TinyLink offers 'private' links with 22 random characters, and says plainly that short links are public", LGR, GREEN),
        T(450, 535, "Unguessable means long and random; short means shareable, not secret", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p2s3_01_lifecycle.png", fig_01_lifecycle()),
             ("p2s3_02_tokenbucket.png", fig_02_tokenbucket()),
             ("p2s3_03_createpipeline.png", fig_03_createpipeline()),
             ("p2s3_04_guessing.png", fig_04_guessing())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
