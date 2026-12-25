"""Draws the crowd in the stands of the arena's wall as one repeating picture: python3 stadium_textures.py <file.png>

1,024 by 1,024 pixels show 46 by 46 studs of the map: 40 rows of 64 seats. It is the same picture every time. It looks dark and
strong here, because Roblox's daylight washes a crowd in its real colors out to white.
"""

import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

S, K = 1024, 3  # size of the tile, and how much finer it is drawn
ROW, SEAT = S / 40, S / 64
CLOTHES = [
    (232, 64, 52),
    (250, 196, 40),
    (48, 140, 232),
    (60, 190, 96),
    (244, 244, 236),
    (244, 244, 236),
    (240, 120, 30),
    (180, 80, 200),
    (40, 200, 200),
    (240, 100, 160),
    (70, 76, 120),
    (150, 60, 50),
]
FANS = [(236, 60, 44), (252, 204, 36), (44, 140, 236), (246, 244, 232), (48, 184, 92), (244, 122, 28)]
SKIN = [(246, 208, 176), (224, 172, 128), (172, 116, 80), (112, 76, 56)]
rnd = random.Random(41)
img = Image.new("RGB", (S * K, S * K), (84, 88, 112))
d = ImageDraw.Draw(img)


def wrap(shape, box, fill):
    """Draw it, and again across every edge, so the tile has no seam."""
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            p = [((v + (dx if i % 2 == 0 else dy)) * K) for i, v in enumerate(box)]
            xs, ys = p[::2], p[1::2]
            if max(xs) < 0 or min(xs) > S * K or max(ys) < 0 or min(ys) > S * K:
                continue
            getattr(d, shape)(p, fill=fill)


# The steps first: seat backs, the shadow under the step above and the light nose of the step.
for r in range(40):
    y = r * ROW
    wrap("rectangle", (0, y, S - 0.3, y + 5), (64, 64, 86))
    wrap("rectangle", (0, y + 5, S - 0.3, y + ROW - 3), (88, 92, 118))
    wrap("rectangle", (0, y + ROW - 3, S - 0.3, y + ROW), (168, 160, 152))
# The people, back rows first: a front head may cover what is behind it.
people = []
for r in range(40):
    for c in range(64):
        fan = FANS[(c * 3 // 64 + 2 * (r // 20)) % len(FANS)]  # blocks of supporters show their color from far away
        cloth = fan if rnd.random() < 0.45 else rnd.choice(CLOTHES)
        people.append((r, c, rnd.random() < 0.125, cloth, rnd.choice(SKIN), rnd.random(), rnd.uniform(-1.4, 1.4), rnd.uniform(-2, 2)))
for r, c, empty, cloth, skin, act, dx, dy in people:
    x, y = (c + 0.5) * SEAT + dx, r * ROW + dy
    if empty:
        wrap("rectangle", (x - 5.5, r * ROW + 11, x + 5.5, r * ROW + 21), (60, 100, 170))
        continue
    lift = -3 if act < 0.2 else 0  # some stand up
    y += lift
    wrap("polygon", (x - 7.4, y + 23, x - 6.4, y + 13.5, x - 3, y + 11, x + 3, y + 11, x + 6.4, y + 13.5, x + 7.4, y + 23), cloth)
    wrap("ellipse", (x - 4.3, y + 2.5, x + 4.3, y + 12), skin)
    if rnd.random() < 0.7:  # hair or a cap
        wrap("ellipse", (x - 4.5, y + 1.5, x + 4.5, y + 6), rnd.choice(((60, 40, 30), (30, 28, 34), cloth, (220, 180, 90))))
    if act < 0.13:  # arms in the air
        for s in (-1, 1):
            wrap("polygon", (x + s * 4, y + 14, x + s * 6.6, y + 13, x + s * 9, y - 1, x + s * 6.4, y - 2), cloth)
            wrap("ellipse", (x + s * 7.7 - 2, y - 4, x + s * 7.7 + 2, y), skin)
    elif act > 0.95:  # a flag
        col = rnd.choice(CLOTHES[:9])
        wrap("rectangle", (x + 5, y - 6, x + 6.6, y + 16), (235, 235, 225))
        wrap("polygon", (x + 6.6, y - 6, x + 20, y - 3, x + 18, y + 4, x + 6.6, y + 4), col)
    elif act > 0.90:  # a glowing stick
        col = rnd.choice(((150, 255, 90), (90, 240, 255), (255, 110, 200), (255, 240, 90)))
        wrap("polygon", (x + 5, y + 12, x + 8, y + 13, x + 12, y - 1, x + 9, y - 2), col)
# Aisles: a light flight of stairs, three to a tile (every 21 seats).
for a in range(3):
    x = (a + 0.5) * S / 3
    wrap("rectangle", (x - 9, 0, x + 9, S - 0.3), (178, 170, 160))
    for r in range(80):
        wrap("rectangle", (x - 9, r * ROW / 2, x + 9, r * ROW / 2 + 3.5), (128, 118, 118))
    for s in (-9, 9):
        wrap("rectangle", (x + s - 1.2, 0, x + s + 1.2, S - 0.3), (240, 200, 70))
img = img.resize((S, S), Image.LANCZOS)
a = np.asarray(img, float)
img = Image.fromarray((np.clip(a * min(1.25, 122 / a.mean()), 0, 255) * 0.65).astype(np.uint8))
ImageEnhance.Color(img).enhance(1.4).save(sys.argv[1])
