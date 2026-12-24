"""Finds real photos on Wikimedia Commons with their credit lines (Rule 111).

Usage: python find_photos.py <outdir> <key>=<search words> [...]
Saves <outdir>/<key>_<n>.jpg, <outdir>/credits.json and one contact sheet <outdir>/<key>.png per key.
"""

import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw

AGENT = {"User-Agent": "study-note-photo-finder/1.0"}


def get(url):
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30).read()
        except OSError as error:
            last = error
    raise last


def clean(value):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", value or "")).strip()


def search(words, limit=6):
    query = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": limit,
             "gsrsearch": f"{words} filetype:bitmap", "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 1280}
    for wait in (0, 10, 20, 40):  # a busy server answers with "error", not with zero results
        time.sleep(wait)
        data = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(query)))
        if "error" not in data:
            break
    else:
        raise RuntimeError(f"search for '{words}' failed: {data['error'].get('info')}")
    for page in sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]):
        info = page["imageinfo"][0]
        meta = info.get("extmetadata", {})
        author = clean(meta.get("Artist", {}).get("value")) or "unknown author"
        licence = clean(meta.get("LicenseShortName", {}).get("value")) or "copyrighted"
        yield info["thumburl"], f"Image credit: {author[:80]}, {licence}, {info['descriptionurl']}"


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    store = out / "credits.json"
    credits = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    items = [a.split("=", 1) for a in sys.argv[2:]]
    for k, (key, words) in enumerate(items, 1):
        shots = []
        for n, (url, credit) in enumerate(search(words), 1):
            picture = Image.open(io.BytesIO(get(url))).convert("RGB")
            picture.save(out / f"{key}_{n}.jpg", quality=92)
            credits[f"{key}_{n}"] = credit
            picture.thumbnail((400, 300))
            shots.append((n, picture))
        if shots:
            sheet = Image.new("RGB", (1200, 300 * ((len(shots) + 2) // 3)), "#777")
            for i, (n, picture) in enumerate(shots):
                x, y = i % 3 * 400, i // 3 * 300
                sheet.paste(picture, (x, y))
                ImageDraw.Draw(sheet).rectangle([x, y, x + 34, y + 24], fill="black")
                ImageDraw.Draw(sheet).text((x + 10, y + 6), str(n), fill="white")
            sheet.save(out / f"{key}.png")
        store.write_text(json.dumps(credits, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"[{'#' * (20 * k // len(items)):-<20}] {k}/{len(items)} {key}: {len(shots)} photos")


if __name__ == "__main__":
    main()
