"""Draws the crowd in the stands of the arena's wall as one repeating picture: python3 stadium_textures.py <file.png>

1,024 by 1,024 pixels show 46 by 46 studs of the map: 40 rows of 64 seats. It is the same picture every time.

A crowd is far away and must not be louder than what stands in front of it. So most people wear the color of their sector, which
is not in the picture: its alpha says who does, and wrecks.luau gives each of the eight sectors its color (SECTIONS there). The
others are close to one gray blue, as things far away are. Roblox's daylight makes it about twice as bright as it is here.

Nobody sees a single person from the other side of the arena, but groups. So the empty seats and the fans in the color of the
sector lie in groups of 5 to 15 studs, with gaps between them (docs/maps/arena-critique.md).
"""

import random
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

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
# What the seats, the steps and everybody without the color of a section come close to, and how much of their own look is left.
AWAY, OWN = np.array((96, 99, 108)), 0.55
SKIN = [(246, 208, 176), (224, 172, 128), (172, 116, 80), (112, 76, 56)]
rnd = random.Random(41)
img = Image.new("RGB", (S * K, S * K), (84, 88, 112))
fans = Image.new("L", img.size, 0)  # where somebody wears the color of the section
layers = ImageDraw.Draw(img), ImageDraw.Draw(fans)


def wrap(shape, box, fill):
    """Draw it, and again across every edge, so the tile has no seam."""
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            p = [((v + (dx if i % 2 == 0 else dy)) * K) for i, v in enumerate(box)]
            xs, ys = p[::2], p[1::2]
            if max(xs) < 0 or min(xs) > S * K or max(ys) < 0 or min(ys) > S * K:
                continue
            getattr(layers[0], shape)(p, fill=fill)
            getattr(layers[1], shape)(p, fill=255 if max(fill) == min(fill) and fill[0] > 150 else 0)


# The steps first: seat backs, the shadow under the step above and the light nose of the step.
for r in range(40):
    y = r * ROW
    wrap("rectangle", (0, y, S - 0.3, y + 5), (64, 64, 86))
    wrap("rectangle", (0, y + 5, S - 0.3, y + ROW - 3), (88, 92, 118))
    wrap("rectangle", (0, y + ROW - 3, S - 0.3, y + ROW), (168, 160, 152))


def groups(seed, wide):
    """From 0 to 1 for each seat, alike for those who sit within `wide` seats of each other. It repeats like the picture."""
    noise = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal((40, 64)), (wide * 0.62, wide), mode="wrap")
    return noise.argsort(None).argsort(None).reshape(noise.shape) / noise.size


# The people, back rows first: a front head may cover what is behind it.
gaps, dressed = groups(4, 2.4), groups(9, 3.4)
people = []
for r in range(40):
    for c in range(64):
        cloth = (rnd.randint(176, 236),) * 3 if rnd.random() < 0.2 + 0.9 * dressed[r, c] else rnd.choice(CLOTHES)
        people.append(
            (
                r,
                c,
                rnd.random() < (0.85 if gaps[r, c] < 0.2 else 0.06),
                cloth,
                rnd.choice(SKIN),
                rnd.random(),
                rnd.uniform(-1.4, 1.4),
                rnd.uniform(-2, 2),
            )
        )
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
img, fans = (np.asarray(layer.resize((S, S), Image.LANCZOS), float) for layer in (img, fans))
others = AWAY + (img - img[fans < 9].mean(0)) * OWN
share = fans[..., None] / 255
Image.fromarray(np.dstack([np.clip(img * share + others * (1 - share), 0, 255), fans]).astype(np.uint8)).save(sys.argv[1])
