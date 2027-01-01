"""Generate crisp multi-resolution Windows app icon for Multi-Agent-Notebook Architecture & Rules Hub."""

from pathlib import Path
from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parent
SIZE = 512  # Draw at 2x supersampling, then downsample PNG to 256x256 for crisp anti-aliasing

# Base RGBA canvas
img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

pad = 24
radius = 108

# Rounded navy-to-indigo vertical gradient badge (#0F172A -> #4F46E5)
grad = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
gd = ImageDraw.Draw(grad)
top_rgb = (15, 23, 42)     # #0F172A
bot_rgb = (79, 70, 229)    # #4F46E5
span = (SIZE - pad) - pad
for y in range(pad, SIZE - pad + 1):
    t = (y - pad) / max(span, 1)
    # Slight diagonal tint for depth
    r = int(top_rgb[0] + (bot_rgb[0] - top_rgb[0]) * (t ** 1.15))
    g = int(top_rgb[1] + (bot_rgb[1] - top_rgb[1]) * (t ** 1.15))
    b = int(top_rgb[2] + (bot_rgb[2] - top_rgb[2]) * (t ** 1.15))
    gd.line([(pad, y), (SIZE - pad, y)], fill=(r, g, b, 255))

mask = Image.new("L", (SIZE, SIZE), 0)
md = ImageDraw.Draw(mask)
md.rounded_rectangle([pad, pad, SIZE - pad, SIZE - pad], radius=radius, fill=255)
img.paste(grad, (0, 0), mask)

# Subtle blueprint grid inside badge
grid_layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
gld = ImageDraw.Draw(grid_layer)
grid_step = 48
for x in range(pad + 24, SIZE - pad, grid_step):
    gld.line([(x, pad), (x, SIZE - pad)], fill=(125, 211, 252, 42), width=2)
for y in range(pad + 24, SIZE - pad, grid_step):
    gld.line([(pad, y), (SIZE - pad, y)], fill=(125, 211, 252, 42), width=2)
img = Image.alpha_composite(img, Image.composite(grid_layer, Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0)), mask))

d = ImageDraw.Draw(img)

# Crisp sky-blue outer rim
d.rounded_rectangle(
    [pad, pad, SIZE - pad, SIZE - pad],
    radius=radius,
    outline=(125, 211, 252, 240),
    width=12,
)

# Subtle corner blueprint ticks
tick_col = (186, 230, 253, 180)
d.line([(96, 86), (138, 86)], fill=tick_col, width=4)
d.line([(96, 86), (96, 128)], fill=tick_col, width=4)
d.line([(SIZE - 96, SIZE - 86), (SIZE - 138, SIZE - 86)], fill=tick_col, width=4)
d.line([(SIZE - 96, SIZE - 86), (SIZE - 96, SIZE - 128)], fill=tick_col, width=4)

# Open book emblem (white + sky-blue pages with soft shadow)
cx, cy = SIZE // 2, SIZE // 2 + 12

# Drop shadow under book
shadow_pts_l = [(cx, cy + 108), (112, cy + 84), (112, cy - 86), (cx, cy - 60)]
shadow_pts_r = [(cx, cy + 108), (SIZE - 112, cy + 84), (SIZE - 112, cy - 86), (cx, cy - 60)]
d.polygon([(x, y + 12) for x, y in shadow_pts_l], fill=(15, 23, 42, 110))
d.polygon([(x, y + 12) for x, y in shadow_pts_r], fill=(15, 23, 42, 110))

# Outer cover / backing in deep sky-blue
cover_l = [(cx, cy + 106), (94, cy + 80), (94, cy - 92), (cx, cy - 64)]
cover_r = [(cx, cy + 106), (SIZE - 94, cy + 80), (SIZE - 94, cy - 92), (cx, cy - 64)]
d.polygon(cover_l, fill=(56, 189, 248, 255))
d.polygon(cover_r, fill=(14, 165, 233, 255))

# Left page (crisp white)
left_page = [(cx - 6, cy + 92), (114, cy + 68), (114, cy - 88), (cx - 6, cy - 60)]
d.polygon(left_page, fill=(248, 250, 252, 255), outline=(224, 242, 254, 255), width=2)

# Right page (cool sky-tinted white)
right_page = [(cx + 6, cy + 92), (SIZE - 114, cy + 68), (SIZE - 114, cy - 88), (cx + 6, cy - 60)]
d.polygon(right_page, fill=(224, 242, 254, 255), outline=(186, 230, 253, 255), width=2)

# Spine crease
d.line([(cx, cy - 64), (cx, cy + 104)], fill=(30, 58, 138, 220), width=8)

# Left page rule lines (clean slate/indigo lines representing structured rules)
line_specs = [
    (138, -44, cx - 28, -28, (79, 70, 229, 220), 7),
    (138, -14, cx - 32, 0, (100, 116, 139, 190), 6),
    (138, 14, cx - 26, 28, (100, 116, 139, 190), 6),
    (138, 42, cx - 44, 54, (56, 189, 248, 220), 6),
]
for x1, dy1, x2, dy2, col, w in line_specs:
    d.line([(x1, cy + dy1), (x2, cy + dy2)], fill=col, width=w)

# Right page mini blueprint diagram nodes (architecture emblem)
n1 = (cx + 38, cy - 30)
n2 = (cx + 102, cy - 42)
n3 = (cx + 70, cy + 28)
d.line([n1, n2], fill=(2, 132, 199, 230), width=5)
d.line([n1, n3], fill=(2, 132, 199, 230), width=5)
d.line([n2, n3], fill=(79, 70, 229, 200), width=5)

for (nx, ny), fill_c in [
    (n1, (79, 70, 229, 255)),
    (n2, (14, 165, 233, 255)),
    (n3, (16, 185, 129, 255)),
]:
    r_node = 12
    d.ellipse([nx - r_node, ny - r_node, nx + r_node, ny + r_node], fill=fill_c, outline=(255, 255, 255, 255), width=3)

# Bottom blueprint bar on right page
d.line([(cx + 30, cy + 58), (SIZE - 140, cy + 44)], fill=(79, 70, 229, 190), width=6)

# Save 256x256 PNG and multi-size ICO
png_256 = img.resize((256, 256), Image.Resampling.LANCZOS)
png_path = OUT_DIR / "docs_app.png"
ico_path = OUT_DIR / "docs_app.ico"
png_256.save(png_path, format="PNG")
img.save(
    ico_path,
    format="ICO",
    sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)
print(f"Created {ico_path} & {png_path}")
