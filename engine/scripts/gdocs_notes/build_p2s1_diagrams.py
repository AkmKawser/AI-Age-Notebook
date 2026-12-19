"""Alex Xu style diagrams for Project 2, Step 1 (the key). Output: p2s1_*.png"""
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


def fig_01_base62():
    w, h = 900, 560
    parts = [T(450, 34, "How many keys fit in N characters? Base 62 = 26 + 26 + 10 symbols", 17, 700, SLATE)]
    parts.append(T(450, 80, "a-z (26)   A-Z (26)   0-9 (10)", 15, 400, MUTED))
    rows = [("5 chars", "916 million", "62^5", LRD, RED, 160),
            ("6 chars", "57 billion", "62^6", YEL, YST, 300),
            ("7 chars", "3.5 trillion", "62^7", LGR, GREEN, 440),
            ("8 chars", "218 trillion", "62^8", LBL, BLUE, 560)]
    y = 120
    for name, val, pw, fill, stroke, wd in rows:
        parts.append(T(40, y + 30, name, 15, 700, SLATE).replace('text-anchor="middle"', 'text-anchor="start"'))
        parts.append(f'<rect x="150" y="{y}" width="{wd}" height="44" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(150 + wd / 2, y + 28, val + " keys", 15, 700, SLATE))
        parts.append(T(150 + wd + 40, y + 28, pw, 13, 400, MUTED))
        y += 66
    parts += [
        pill(450, 420, 820, "Need: 6 billion links in 5 years. 6 characters (57 billion) is only 10 times more", LRD, RED),
        pill(450, 465, 820, "7 characters (3.5 trillion) is 580 times more: safe, and still short", LGR, GREEN),
        T(450, 530, "Length is a trade: shorter looks nicer, longer collides less", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_02_strategies():
    w, h = 900, 560
    parts = [T(450, 34, "Three ways to make a key", 17, 700, SLATE)]
    cols = [(160, "1. Counter + base 62", "Take the next number,\nwrite it in base 62.", "id 1,000,000 -> 4c92", LBL, BLUE,
             "No collisions.\nShort and tidy.", "Guessable order.\nOne counter to share."),
            (450, "2. Hash and cut", "Hash the long URL,\nkeep the first 7 characters.", "same URL -> same key", YEL, YST,
             "No shared counter.\nSame URL, same key.", "Cuts cause collisions.\nNeed a check."),
            (740, "3. Random + check", "Draw 7 random characters,\ninsert, retry on conflict.", "xK2p9Qa", LPU, PURPLE,
             "Not guessable.\nNo shared counter.", "Collisions grow\nas the table fills.")]
    for x, name, desc, ex, fill, stroke, good, bad in cols:
        parts.append(f'<rect x="{x - 135}" y="70" width="270" height="430" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        parts.append(T(x, 108, name, 16, 700, SLATE))
        for i, line in enumerate(desc.split("\n")):
            parts.append(T(x, 148 + i * 20, line, 13, 400, SLATE))
        parts.append(T(x, 215, ex, 14, 700, stroke))
        parts.append(T(x, 262, "Good", 13, 700, GREEN))
        for i, line in enumerate(good.split("\n")):
            parts.append(T(x, 288 + i * 20, line, 13, 400, SLATE))
        parts.append(T(x, 350, "Weak", 13, 700, RED))
        for i, line in enumerate(bad.split("\n")):
            parts.append(T(x, 376 + i * 20, line, 13, 400, SLATE))
    parts.append(pill(450, 530, 840, "Whatever we pick, the database still enforces: the key column is UNIQUE", LGR, GREEN))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_03_collision():
    w, h = 900, 560
    parts = [T(450, 34, "Collision handling: the database decides, the code retries", 17, 700, SLATE)]
    parts.append(service_box(110, 150, "Make a\ncandidate key", w=150, h=60))
    parts.append(service_box(340, 150, "INSERT into\nlinks table", w=150, h=60))
    parts.append(db_icon(620, 150, "Links table"))
    parts.append(arrow(185, 150, 263, 150, "", BLUE))
    parts.append(arrow(415, 150, 565, 150, "", BLUE))
    parts.append(f'<rect x="290" y="270" width="300" height="90" rx="14" fill="{LRD}" stroke="{RED}" stroke-width="3"/>')
    parts.append(T(440, 305, "Duplicate key error?", 15, 700, SLATE))
    parts.append(T(440, 332, "Another link already owns this key", 13, 400, SLATE))
    parts.append(arrow(560, 185, 500, 268, "", RED))
    parts.append(f'<rect x="40" y="270" width="200" height="90" rx="14" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(140, 305, "Success", 15, 700, SLATE))
    parts.append(T(140, 332, "Return the short URL", 13, 400, SLATE))
    parts.append(arrow(340, 182, 190, 268, "", GREEN))
    parts.append(f'<rect x="650" y="270" width="210" height="90" rx="14" fill="{YEL}" stroke="{YST}" stroke-width="3"/>')
    parts.append(T(755, 305, "Retry (new key)", 15, 700, SLATE))
    parts.append(T(755, 332, "at most 5 times", 13, 400, SLATE))
    parts.append(arrow(592, 315, 648, 315, "", YST))
    parts += [
        pill(450, 420, 820, "Do not check first and insert later: two servers can both see the key as free", LRD, RED),
        pill(450, 465, 820, "Insert first and let the UNIQUE index say no: one atomic step", LGR, GREEN),
        T(450, 530, "At 6 billion links a 7-character random key collides about 0.17 percent of the time", 15, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_04_ranges():
    w, h = 900, 560
    parts = [T(450, 34, "TinyLink key service: hand out blocks of numbers, then scramble", 17, 700, SLATE)]
    parts.append(db_icon(130, 140, "Counter row\nnext_block"))
    parts.append(service_box(130, 290, "Key service", w=160, h=56))
    parts.append(arrow(130, 190, 130, 260, "", BLUE))
    for i, (x, rng) in enumerate([(430, "1 to 1,000"), (430, "1,001 to 2,000"), (430, "2,001 to 3,000")]):
        y = 110 + i * 100
        parts.append(service_box(x, y, f"App server {i + 1}\nblock {rng}", w=210, h=64))
        parts.append(arrow(212, 290, 322, y, "", BLUE))
    parts.append(f'<rect x="590" y="90" width="270" height="310" rx="14" fill="{LGR}" stroke="{GREEN}" stroke-width="3"/>')
    parts.append(T(725, 125, "Inside one app server", 15, 700, SLATE))
    for i, line in enumerate(["1. n = next number in my block", "2. m = (n x M) mod 62^7", "3. key = base62(m), 7 characters", "4. INSERT (key, long URL)"]):
        parts.append(T(725, 175 + i * 44, line, 13, 400, SLATE))
    parts.append(arrow(540, 210, 588, 210, "", GREEN))
    parts += [
        pill(450, 450, 840, "One database call per 1,000 links: the counter is no longer a bottleneck", LBL, BLUE),
        pill(450, 495, 840, "M is a fixed odd number not divisible by 31, so no two numbers give the same key", YEL, YST),
        T(450, 545, "A crash loses the unused part of a block: gaps are fine, duplicates are not", 14, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("p2s1_01_base62.png", fig_01_base62()),
             ("p2s1_02_strategies.png", fig_02_strategies()),
             ("p2s1_03_collision.png", fig_03_collision()),
             ("p2s1_04_ranges.png", fig_04_ranges())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
