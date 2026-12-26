"""Draws the crowd in the stands of the arena's wall as one repeating picture: python3 stadium_textures.py <file.png>

1,024 by 1,024 pixels show 46 by 46 studs of the map, 115 of the game: 12 rows of 14 seats and an aisle. A head is 5 studs of
the game across, which is 3 pixels from a lift. In their real size the people were gray and white speckle there, and players saw
no crowd (docs/maps/arena-critique.md). It is the same picture every time.

A crowd is far away and must not be louder than what stands in front of it. So most people wear a shade of the color of their
sector, which is not in the picture: its alpha says who does, and wrecks.luau gives each of the eight sectors its color (SECTIONS
there). A block of seats has three shades of it and here and there a pale shirt, and they are close to each other in brightness.
Roblox's daylight makes it about twice as bright as it is here.

From the other side of the arena the stands flickered in pink and mint (2026-12-26). Most of that came from the pale shirts and the
faces, which kept their own color between strong ones. Now nobody wears the color of the sector at full strength, nobody is quite
without it, and everybody is closer in brightness to the seats around them.
"""

import random
import sys

import numpy as np
from PIL import Image, ImageDraw

S, K = 1024, 3  # size of the tile, and how much finer it is drawn
ROWS, SEATS = 12, 16
ROW, SEAT = S / ROWS, S / SEATS
AISLE = 2  # seats that the stairs take
# What the picture shows behind and between the people: the shadow of the row and the seat backs, both in the sector's color.
GAP, BACK = 138, 146
# The three shades of the sector's color that a block wears, as grays that the color multiplies. The upper and the lower half of
# the tile are two blocks, so they don't wear quite the same.
SHADES = ((198, 184, 170), (192, 176, 184))
PALE = (170, 166, 158)  # shirts that keep most of their own color
SKIN = ((170, 142, 121), (158, 127, 105), (143, 113, 92))
HAIR = ((112, 98, 86), (102, 93, 92), (146, 125, 95))
STAIR, STEP = (134, 129, 120), (118, 113, 106)
# How much of the sector's color each of them takes, of 255.
WORN, HALF, FAINT = 210, 130, 56

rnd = random.Random(41)
img = Image.new("RGB", (S * K, S * K), (GAP,) * 3)
fans = Image.new("L", img.size, WORN)  # where the color of the section goes over the picture
layers = ImageDraw.Draw(img), ImageDraw.Draw(fans)


def wrap(shape, box, fill, worn=0, **more):
    """Draw it, and again across every edge, so the tile has no seam. `worn` is how much it takes of the color of the section."""
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            p = [((v + (dx if i % 2 == 0 else dy)) * K) for i, v in enumerate(box)]
            xs, ys = p[::2], p[1::2]
            if max(xs) < 0 or min(xs) > S * K or max(ys) < 0 or min(ys) > S * K:
                continue
            for layer, ink in zip(layers, (fill, worn)):
                getattr(layer, shape)(p, fill=ink, **more)


wide = SEAT * (SEATS - AISLE)
for r in range(ROWS):  # the backs of the seats, in every row
    y = r * ROW
    wrap("rectangle", (0, y + 40, wide - 1, y + ROW - 9), (BACK,) * 3, worn=WORN)
# The people, back rows first: a front head may cover what is behind it.
for r in range(ROWS):
    for c in range(SEATS - AISLE):
        if rnd.random() < 0.05:  # an empty seat
            continue
        x, y = (c + 0.5) * SEAT + rnd.uniform(-3, 3), r * ROW + rnd.uniform(-4, 4) - (8 if rnd.random() < 0.12 else 0)
        shade = SHADES[r * 2 // ROWS]
        pale = rnd.random() < 0.1
        cloth = PALE if pale else (rnd.choices(shade, (4, 4, 3))[0],) * 3
        # Shoulders with round corners, and the head on them.
        wrap("rounded_rectangle", (x - 29, y + 46, x + 29, y + 84), cloth, worn=HALF if pale else WORN, radius=17 * K)
        wrap("ellipse", (x - 21, y + 8, x + 21, y + 54), rnd.choice(SKIN), worn=FAINT)
        wrap("pieslice", (x - 22, y + 6, x + 22, y + 52), rnd.choice(HAIR), worn=FAINT, start=180, end=360)
        if rnd.random() < 0.08:  # arms in the air
            for s in (-1, 1):
                wrap("line", (x + s * 24, y + 56, x + s * 31, y + 14), cloth, worn=HALF if pale else WORN, width=11 * K)
# The stairs between two blocks, with a step for each row.
wrap("rectangle", (wide, 0, S - 1, S - 1), STAIR)
for r in range(ROWS * 2):
    wrap("rectangle", (wide, r * ROW / 2, S - 1, r * ROW / 2 + 9), STEP)
for x in (wide, S - 9):
    wrap("rectangle", (x, 0, x + 8, S - 1), (108, 104, 100))
img, fans = (np.asarray(layer.resize((S, S), Image.LANCZOS)) for layer in (img, fans))
Image.fromarray(np.dstack([img, fans])).save(sys.argv[1])
