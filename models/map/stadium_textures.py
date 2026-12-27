"""Draws the crowd in the stands of the arena's wall as one picture: python3 stadium_textures.py <file.png>

1,024 by 1,024 pixels. Eight strips of twelve people lie over each other, and each repeats to the sides every 46 studs of the map.
A step of the stands shows one strip from its foot to its top (stadium.py), so nobody is cut in half and every row starts another
way. A head with its shoulders fills the step: 12 studs of the game, which is 5 pixels from the closest lift. Smaller people were
grain there, and critics read them as empty seats (2026-12-26). Below the strips are the laps of a row as they look from above, and
the cloth of the flags that the crowd waves. It is the same picture every time.

Two of three people wear the color of their sector, which is not in the picture: its alpha says who does, and wrecks.luau gives
each of the eight sectors its color (SECTIONS there). The others wear shirts of their own in six colors, one seat of ten is empty,
and here and there somebody has both arms up, waves a scarf or holds a board. What is between the people is dark, or a row of them
is a pale stripe. No shirt is much brighter than the others: pale ones between strong colors flickered from the other side of the
arena. Roblox's daylight makes everything about twice as bright as it is here.
"""

import random
import sys

import numpy as np
from PIL import Image, ImageDraw

S, K = 1024, 3  # size of the picture, and how much finer it is drawn
STRIPS, HIGH, SEATS = 8, 112, 12  # the strips, how many pixels high each is, and the people in one
LAPS = (STRIPS * HIGH, STRIPS * HIGH + 84)  # the row from above
CLOTHS = 8  # the flags beside each other in the rest: the first half in the color of the sector, the others in their own
SEAT = S / SEATS
# The dark behind the people, the backs of the seats, and how much of the sector's color they take, of 255.
GAP, BACK, SEATED = (98, 93, 92), (142, 138, 135), 225
TEAM = (214, 200, 184, 168)  # shirts that the color of the sector multiplies
SHIRTS = ((172, 166, 154), (164, 128, 44), (146, 54, 42), (56, 92, 142), (70, 116, 70), (158, 90, 44), (80, 74, 84))
# Orange and red ones are rare, or together with the faces every sector looks orange from afar.
OFTEN = (4, 3, 2, 4, 4, 1, 3)
SKIN = ((166, 126, 102), (150, 110, 86), (120, 84, 64), (92, 66, 52))
HAIR = ((44, 34, 28), (62, 44, 32), (30, 28, 30), (124, 92, 48), (92, 90, 88))

rnd = random.Random(41)
img = Image.new("RGB", (S * K, S * K), GAP)
fans = Image.new("L", img.size, 0)  # where the color of the sector goes over the picture
layers = ImageDraw.Draw(img), ImageDraw.Draw(fans)


def draw(shape, points, fill, worn=0, **more):
    """Draw it, and again across the left and the right edge, so a strip has no seam. `worn` is how much it takes of the color of
    the sector."""
    for aside in (-S, 0, S):
        moved = [(v + (0 if i % 2 else aside)) * K for i, v in enumerate(points)]
        if max(moved[::2]) >= 0 and min(moved[::2]) <= S * K:
            for layer, ink in zip(layers, (fill, worn)):
                getattr(layer, shape)(moved, fill=ink, **more)


def darker(color, share):
    return tuple(int(v * share) for v in color)


def person(x, top, low):
    """One of the crowd from the chest up, on the strip that starts at `top`. The strip ends where the next row's heads begin."""
    worn = 255 if rnd.random() < 0.7 else 0
    shirt = (rnd.choice(TEAM),) * 3 if worn else rnd.choices(SHIRTS, OFTEN)[0]
    skin, act, tall = rnd.choice(SKIN), rnd.random(), rnd.uniform(0, 9)
    y = top + 9 - tall / 2 + (6 if act < 0.3 else 0)
    shade = darker(shirt, 0.62)
    if act < 0.17:  # both arms up
        for s in (-1, 1):
            hand = (x + s * rnd.uniform(33, 41), top + rnd.uniform(9, 20))
            draw("line", (x + s * 27, y + 66, *hand), shirt, worn, width=15 * K)
            draw("ellipse", (hand[0] - 8, hand[1] - 8, hand[0] + 8, hand[1] + 8), skin)
    # The chest with round shoulders, dark under the chin and between the arms and the body.
    draw("rounded_rectangle", (x - 38, y + 50, x + 38, low + 30), shirt, worn, radius=20 * K)
    for s in (-1, 1):
        draw("line", (x + s * 24, y + 76, x + s * 25, low), shade, worn, width=4 * K)
    draw("ellipse", (x - 17, y + 40, x + 17, y + 64), shade, worn)
    if rnd.random() < 0.22:  # a scarf in the other color of the two
        draw(
            "rounded_rectangle", (x - 20, y + 49, x + 20, y + 61), (206, 200, 188) if worn else (200,) * 3, 0 if worn else 255, radius=6 * K
        )
    elif rnd.random() < 0.3:  # a stripe over the chest
        draw("rectangle", (x - 21, y + 78, x + 21, y + 90), (188, 182, 170) if worn else shade)
    draw("rectangle", (x - 9, y + 40, x + 9, y + 54), darker(skin, 0.7))
    draw("ellipse", (x - 22, y, x + 22, y + 50), skin)
    look = rnd.random()
    if look < 0.6:  # a cap with its peak
        own = worn or rnd.random() < 0.6
        cap = (rnd.choice(TEAM),) * 3 if own else rnd.choice(SHIRTS)
        draw("pieslice", (x - 24, y - 3, x + 24, y + 42), cap, 255 if own else 0, start=180, end=360)
        draw("rounded_rectangle", (x - 25, y + 17, x + 25, y + 23), darker(cap, 0.6), 255 if own else 0, radius=3 * K)
    else:
        hair = rnd.choice(HAIR)
        draw("pieslice", (x - 24, y - 3, x + 24, y + 44), hair, start=172, end=368)
        if look > 0.84:  # long hair
            for s in (-1, 1):
                draw("rounded_rectangle", (x + s * 20 - 5, y + 18, x + s * 20 + 5, y + 54), hair, radius=5 * K)
    if act > 0.9:  # a board with a mark that needs no letters
        a, b = y + 58, y + 98
        draw("rectangle", (x - 45, a, x + 45, b), (190, 182, 164))
        mark = rnd.choice(((158, 40, 30), (40, 38, 44), (36, 80, 146)))
        if rnd.random() < 0.5:
            for k in range(3):
                draw(
                    "line", (x - 30 + k * 22, a + 8, x - 16 + k * 22, (a + b) / 2, x - 30 + k * 22, b - 8), mark, width=8 * K, joint="curve"
                )
        else:
            draw("polygon", (x + 12, a + 4, x - 20, a + 24, x - 2, a + 24, x - 12, b - 3, x + 22, a + 17, x + 4, a + 17), mark)
        for s in (-1, 1):
            draw("ellipse", (x + s * 45 - 7, a + 10, x + s * 45 + 7, a + 26), skin)


for strip in range(STRIPS):
    top, low = strip * HIGH, (strip + 1) * HIGH
    draw("rectangle", (0, top, S, low), GAP, SEATED)
    seats = [(k + 0.5) * SEAT for k in range(SEATS)]
    for x in seats:  # the backs of the seats
        draw("rounded_rectangle", (x - 34, top + 52, x + 34, low + 20), BACK, SEATED, radius=8 * K)
    empty = {(strip * 5 + 2) % SEATS, (strip * 5 + 2 + 5 * (strip % 4 == 0)) % SEATS}  # stadium.py knows them, too
    for k in rnd.sample(range(SEATS), SEATS):  # in any order, so shoulders lie over each other both ways
        if k not in empty:
            person(seats[k] + rnd.uniform(-5, 5), top, low)
    # What hangs over the foot of a strip belongs to the next one, which is drawn over it.
draw("rectangle", (0, LAPS[0], S, S), GAP, SEATED)
for k in range(SEATS * 2):  # knees and arms, darker than the shoulders behind them
    x, worn = (k + 0.5) * SEAT / 2 + rnd.uniform(-3, 3), rnd.random() < 0.6
    tone = (rnd.choice((112, 126, 138)),) * 3 if worn else darker(rnd.choice(SHIRTS), 0.66)
    draw("rounded_rectangle", (x - 16, LAPS[0] + 14, x + 16, LAPS[1] - 14), tone, 255 if worn else 0, radius=12 * K)
# The cloth of the flags: plain, halves, stripes and a cross, first in the color of the sector and then in others.
wide = S / CLOTHS
for k in range(CLOTHS):
    a, b, c, d = k * wide, LAPS[1], (k + 1) * wide, S
    ground, worn = ((200,) * 3, 255) if k < CLOTHS // 2 else (((150, 143, 128), (166, 126, 34), (150, 48, 36), (44, 82, 142))[k % 4], 0)
    print_ = (158, 151, 136) if k != CLOTHS // 2 else (52, 50, 56)
    draw("rectangle", (a, b, c, d), ground, worn)
    if k % 4 == 1:
        draw("rectangle", (a, b, c, (b + d) / 2), print_)
    elif k % 4 == 2:
        for n in (1, 3):
            draw("rectangle", (a + n * wide / 5, b, a + (n + 1) * wide / 5, d), print_)
    elif k % 4 == 3:
        draw("rectangle", (a, (b + d) / 2 - 5, c, (b + d) / 2 + 5), print_)
        draw("rectangle", (a + wide * 0.3, b, a + wide * 0.3 + 12, d), print_)
    else:
        draw("ellipse", ((a + c) / 2 - 15, b + 7, (a + c) / 2 + 15, d - 7), print_)
        draw("ellipse", ((a + c) / 2 - 7, b + 15, (a + c) / 2 + 7, d - 15), ground, worn)
img, fans = (np.asarray(layer.resize((S, S), Image.LANCZOS)) for layer in (img, fans))
Image.fromarray(np.dstack([img, fans])).save(sys.argv[1])
