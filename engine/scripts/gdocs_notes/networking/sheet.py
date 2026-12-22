"""Contact sheet of one note's diagrams for review. Usage: python sheet.py <folder>"""
import glob
import sys
from PIL import Image

files = sorted(glob.glob(sys.argv[1] + "/d*.png"), key=lambda p: int("".join(c for c in p.replace("\\", "/").split("/")[-1] if c.isdigit())))
sheet = Image.new("RGB", (500 * 3, 270 * ((len(files) + 2) // 3)), "#777")
for i, f in enumerate(files):
    sheet.paste(Image.open(f).resize((498, 268)), (i % 3 * 500 + 1, i // 3 * 270 + 1))
sheet.save(sys.argv[1] + "/sheet.png")
