"""Alex Xu style diagrams for Step 9 (object storage, CDN, search, layered caching). Output: cache/alex_xu_diagrams/sbs_43..46 PNG."""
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


def fig_43_upload_presigned():
    w, h = 900, 560
    parts = [
        T(450, 34, "Photo upload with a pre-signed link: the file never passes through our server", 17, 700, SLATE),
        user_box(80, 170, show_browser=False, show_mobile=True, label="Owner"),
        service_box(400, 170, "Orders and menu API", w=190, h=70),
        db_icon(760, 170, "Menu database"),
        service_box(400, 430, "Object storage", w=190, h=70),
        arrow(135, 155, 302, 155, "Ask to upload", BLUE, step=1, label_dy=-20),
        arrow(302, 190, 135, 190, "Signed link, 5 min", GREEN, step=2, label_dy=26),
        arrow(80, 260, 305, 420, "PUT the file", PURPLE, step=3, label_dy=-30),
        arrow(500, 170, 710, 170, "Save the key", BLUE, step=4, label_dy=-20),
        arrow(400, 215, 400, 385, "Checks the link", SLATE, dashed=True, label_dy=-6),
        pill(200, 495, 340, "Key: menu/42/dish-7.jpg", YEL, YST),
        pill(720, 380, 330, "Database keeps the key, not the file", LGR, GREEN),
        pill(720, 435, 330, "Bytes go straight to storage", LBL, BLUE),
        pill(720, 490, 330, "Link expires, so it cannot be reused", LRD, RED),
        T(450, 548, "Big files go to object storage. The database keeps only a small key", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_44_cdn_hit_miss():
    w, h = 900, 560
    parts = [
        T(450, 34, "A CDN keeps copies of popular files near the customer", 17, 700, SLATE),
        user_box(70, 150, show_browser=False, show_mobile=True, label="Dhaka"),
        user_box(70, 420, show_browser=False, show_mobile=True, label="London"),
        service_box(330, 150, "Edge: Dhaka", w=150, h=60),
        service_box(330, 420, "Edge: London", w=150, h=60),
        service_box(620, 285, "Origin shield", w=150, h=60),
        service_box(820, 285, "Origin", w=110, h=60),
        arrow(125, 150, 252, 150, "", BLUE, step=1),
        arrow(125, 420, 252, 420, "", BLUE, step=1),
        arrow(408, 165, 545, 270, "Miss", RED, step=2, label_dy=-14),
        arrow(408, 395, 545, 305, "Miss", RED, step=2, label_dy=-26),
        arrow(698, 285, 762, 285, "", SLATE),
        pill(330, 70, 340, "Hit: answer in 20 ms from the edge", LGR, GREEN),
        pill(330, 495, 340, "Cold edge: first request goes to origin", YEL, YST),
        pill(690, 400, 360, "The shield merges many misses into one", LBL, BLUE),
        pill(690, 455, 360, "Origin stays small and calm", LGR, GREEN),
        pill(700, 150, 330, "TTL says how long a copy stays fresh", YEL, YST),
        T(450, 548, "Most requests end at the edge, so the origin sees only a few", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_45_search_index():
    w, h = 900, 560
    parts = [
        T(225, 34, "Database search: LIKE scans every row", 16, 700, "#B91C1C"),
        T(675, 34, "Search engine: look up the word", 16, 700, GREEN),
        '<line x1="450" y1="20" x2="450" y2="540" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        pill(225, 95, 360, "WHERE name LIKE '%biryani%'", LRD, RED),
        B(225, 215, 360, 90, ["Row 1: Chicken biryani", "Row 2: Veg curry", "Row 3: Beef biryani ..."], fill="#F8FAFC", stroke=SLATE),
        pill(225, 330, 360, "Reads every row, 1,000,000 times", LRD, RED),
        pill(225, 385, 360, "No fuzzy match, no ranking", LRD, RED),
        pill(225, 440, 360, "Slows the database for orders too", LRD, RED),
        B(560, 150, 220, 130, ["Word  ->  dish ids", "biryani  ->  1, 3, 9", "curry  ->  2, 5", "chicken  ->  1, 4"], fill=LGR, stroke=GREEN),
        T(560, 100, "Inverted index", 15, 700, GREEN),
        user_box(790, 150, show_browser=False, show_mobile=True, label="Customer"),
        arrow(745, 150, 672, 150, "biryani", BLUE, step=1, label_dy=-18),
        db_icon(560, 345, "Menu database"),
        service_box(790, 345, "Search engine", w=110, h=56),
        arrow(618, 345, 733, 345, "Index change", PURPLE, step=2, label_dy=-18),
        pill(675, 430, 400, "Answer in about 20 ms, ranked by match", LGR, GREEN),
        pill(675, 485, 400, "Database stays the source of truth", LBL, BLUE),
        T(450, 548, "An inverted index turns find-the-word into a quick lookup", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_46_cache_layers():
    w, h = 900, 560
    parts = [T(450, 34, "Four cache layers, each one closer to the customer", 17, 700, SLATE)]
    layers = [(100, "1. Browser cache", "On the phone, no network", LGR, GREEN, "Hit about 40%"),
              (205, "2. CDN edge", "Near the city: images, menus", LBL, BLUE, "Hit about 35%"),
              (310, "3. Redis", "Shared by all servers", YEL, YST, "Hit about 20%"),
              (415, "4. Database", "Source of truth, slowest", LRD, RED, "About 5% arrive")]
    for cy, name, note, f, s, rate in layers:
        parts += [B(260, cy, 360, 70, [name], fill=f, stroke=s),
                  pill(670, cy, 240, note, f, s),
                  pill(840, cy, 130, rate, "#FFFFFF", s)]
    parts += [
        arrow(60, 135, 60, 170, "", SLATE),
        arrow(60, 240, 60, 275, "", SLATE),
        arrow(60, 345, 60, 380, "", SLATE),
        T(60, 70, "Miss", 13, 700, SLATE),
        pill(450, 495, 800, "Rule: the closer to the customer, the faster the answer, and the harder it is to refresh", "#EDE9FE", PURPLE),
        T(450, 548, "Each layer answers what it can and passes only the misses on", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


if __name__ == "__main__":
    specs = [("sbs_43_presigned_upload.png", fig_43_upload_presigned()),
             ("sbs_44_cdn_hit_miss.png", fig_44_cdn_hit_miss()),
             ("sbs_45_search_index.png", fig_45_search_index()),
             ("sbs_46_cache_layers.png", fig_46_cache_layers())]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))
