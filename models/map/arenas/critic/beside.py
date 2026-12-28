"""The picture that Justin approved above the newest one from Roblox: python3 beside.py <map> <picture.jpg> <out.jpg>"""

import pathlib
import sys

from PIL import Image

APPROVED = pathlib.Path(__file__).resolve().parents[4] / "docs/maps/approved"
WIDE, HIGH = 1280, 720

map_, picture, out = sys.argv[1:]
sheet = Image.new("RGB", (WIDE, 2 * HIGH))
for row, path in enumerate((APPROVED / f"{map_}.jpg", picture)):
    sheet.paste(Image.open(path).convert("RGB").resize((WIDE, HIGH), Image.LANCZOS), (0, row * HIGH))
sheet.save(out, quality=88)
