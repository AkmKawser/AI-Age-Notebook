"""Generate crisp multi-resolution Windows app icon for AI-Age Watcher Control."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parent
SIZE = 512

img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# Deep navy rounded-square app tile with crisp electric-blue outer rim
pad = 24
d.rounded_rectangle(
    [pad, pad, SIZE - pad, SIZE - pad],
    radius=108,
    fill=(15, 23, 42, 255),
    outline=(56, 189, 248, 255),
    width=14,
)

# Subtle inner radar glow ring
cx, cy = SIZE // 2, SIZE // 2
d.ellipse([cx - 178, cy - 178, cx + 178, cy + 178], outline=(30, 58, 138, 180), width=10)
d.ellipse([cx - 142, cy - 142, cx + 142, cy + 142], fill=(23, 37, 84, 210), outline=(20, 184, 166, 255), width=14)

# Eye / Watcher almond arc (crisp white-teal lens)
d.arc([cx - 165, cy - 95, cx + 165, cy + 95], start=200, end=340, fill=(224, 242, 254, 255), width=18)
d.arc([cx - 165, cy - 95, cx + 165, cy + 95], start=20, end=160, fill=(224, 242, 254, 255), width=18)

# Core iris & glowing pupil
d.ellipse([cx - 64, cy - 64, cx + 64, cy + 64], fill=(37, 99, 235, 255), outline=(125, 211, 252, 255), width=10)
d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(255, 255, 255, 255))
d.ellipse([cx + 12, cy - 30, cx + 30, cy - 12], fill=(254, 240, 138, 255))

# Green "LIVE" indicator dot (top-right inside tile)
lx, ly = SIZE - 108, 108
d.ellipse([lx - 40, ly - 40, lx + 40, ly + 40], fill=(15, 23, 42, 255))
d.ellipse([lx - 29, ly - 29, lx + 29, ly + 29], fill=(34, 197, 94, 255), outline=(187, 247, 208, 255), width=5)

png_path = OUT_DIR / "watcher_app.png"
ico_path = OUT_DIR / "watcher_app.ico"
img.save(png_path, format="PNG")
img.save(
    ico_path,
    format="ICO",
    sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)
print(f"Created {ico_path} & {png_path}")
