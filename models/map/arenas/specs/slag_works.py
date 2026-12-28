"""Slag Works (volcano): a foundry on the slope. Straight canals of cooling slag split it into nine blocks behind steep
walls. You fight on the blocks, and the canals are the quick way around. A geyser of acid stands in the middle."""

import math
from land import *

PLACE, SEED, TITLE = "volcano", 71, "Slag Works"
TURN = 17
c_, s_ = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
W = lambda u, v: (u * c_ - v * s_, u * s_ + v * c_)  # from the works' own axes to the map's
COLS, ROWS = [(-1870, -715), (-375, 515), (855, 1890)], [(-1890, -855), (-515, 430), (770, 1870)]
LEVELS = [[90, 110, 100], [95, 90, 90], [95, 115, 85]]  # rows from the south
SITES = []
for j, (v0, v1) in enumerate(ROWS):
    for i, (u0, u1) in enumerate(COLS):
        if (i, j) == (1, 1):
            continue
        u, v = (u0 + u1) / 2, (v0 + v1) / 2
        k = {(0, 0): (170, 40), (2, 0): (-170, 40), (0, 2): (170, -40), (2, 2): (-170, -40)}.get((i, j), (0, 0))
        SITES.append((f"block {i}{j}", *W(u + k[0], v + k[1]), LEVELS[j][i], TURN))
SITES += [("slag basin west", *W(-545, 1010), -14, TURN), ("slag basin east", *W(690, -1010), -14, TURN)]


def shape():
    L = Land(SEED, warp=40, wild=600, flute=9, roll=12)
    L.base(14)
    U, V = L.x * c_ + L.y * s_, -L.x * s_ + L.y * c_
    edge = np.hypot(L.x, L.y) - 2370 + L.flute
    for j, (v0, v1) in enumerate(ROWS):
        for i, (u0, u1) in enumerate(COLS):
            sd = np.maximum(np.maximum(np.maximum(u0 - U, U - u1), np.maximum(v0 - V, V - v1)) + L.flute, edge)
            L.up(sd, LEVELS[j][i], 1, sway=0.4)
    for u0, u1 in ((-715, -375), (515, 855)):
        sd = np.maximum(np.maximum(u0 - U, U - u1), edge) - 14
        L.down(sd, -16, 26, sway=0.1)
        L.paint(sd + 34)
    for v0, v1 in ((-855, -515), (430, 770)):
        sd = np.maximum(np.maximum(v0 - V, V - v1), edge) - 14
        L.down(sd, -16, 26, sway=0.1)
        L.paint(sd + 34)
    for s in SITES[-2:]:
        sd = L.box(s[1], s[2], 400, 400, TURN, 90)
        L.down(sd, -16, 26, sway=0.1)
        L.paint(sd + 34)
    for a, r, w, z in (
        (60, 2360, 330, 250),
        (152, 2380, 300, 230),
        (243, 2360, 320, 250),
        (330, 2370, 300, 230),
    ):  # heaps of slag, round cones
        x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        d = np.hypot(X - x, Y - y)
        L.h = np.maximum(L.h, L.h + z * np.clip(1 - d / w, 0, 1) ** 1.05).astype(np.float32)
    return L


ring = [
    (
        (2690 + 14 * math.sin(math.radians(a * 5))) * math.cos(math.radians(a)),
        (2690 + 14 * math.sin(math.radians(a * 5))) * math.sin(math.radians(a)),
    )
    for a in range(0, 361, 20)
]


def way(kind, *pts):
    return (kind, [(*W(p[0], p[1]), *p[2:]) for p in pts])


ROADS = [
    (MAIN, ring),
    way(MAIN, (-545, -2620), (-545, -2000, -10), (-545, -685, -16), (-545, 600, -16), (-545, 1900, -10), (-545, 2620)),
    way(MAIN, (685, -2600), (685, -2000, -10), (685, -685, -16), (685, 600, -16), (685, 1900, -10), (685, 2600)),
    way(MAIN, (-2600, -685), (-2000, -685, -10), (-545, -685, -16), (685, -685, -16), (2000, -685, -10), (2600, -685)),
    way(MAIN, (-2620, 600), (-2000, 600, -10), (-545, 600, -16), (685, 600, -16), (2000, 600, -10), (2620, 600)),
    # from the ring over a block, down into a canal, over the next block and out again, so no block is a dead end
    way(
        RAMP,
        (-1300, -2690, 1),
        (-1300, -2420, 10),
        (-1240, -2000, 86),
        (-1122, -1332, 90),
        (-1200, -990, 88),
        (-1290, -685, -16),
        (-1290, -365, 93),
        (-1290, -40, 95),
        (-1290, 285, 93),
        (-1290, 600, -16),
        (-1200, 920, 93),
        (-1122, 1280, 95),
        (-1240, 2000, 90),
        (-1300, 2400, 10),
        (-1300, 2690, 1),
    ),
    way(
        RAMP,
        (1360, -2690, 1),
        (1360, -2380, 10),
        (1290, -2000, 96),
        (1202, -1332, 100),
        (1280, -1005, 98),
        (1370, -685, -16),
        (1370, -365, 88),
        (1370, -40, 90),
        (1370, 285, 88),
        (1370, 600, -16),
        (1280, 920, 83),
        (1202, 1280, 85),
        (1290, 2000, 80),
        (1360, 2420, 10),
        (1360, 2690, 1),
    ),
    way(RAMP, (70, -2690, 1), (70, -2560, 8), (70, -2080, 108), (70, -1372, 110), (70, -1050, 108), (70, -685, -16)),
    way(RAMP, (70, 2690, 1), (70, 2620, 8), (70, 2080, 113), (70, 1320, 115), (70, 1000, 113), (70, 600, -16)),
    way(RAMP, (-2690, -40, 1), (-2620, -40, 8), (-2150, -40, 93), (-1290, -40, 95)),
    way(RAMP, (2690, -40, 1), (2640, -40, 8), (2150, -40, 88), (1370, -40, 90)),
    # two ways onto the middle block, at opposite corners
    way(105, (-545, 285, -16), (-440, 285, -8), (-190, 285, 82), (0, 285, 90)),
    way(105, (685, -375, -16), (580, -375, -8), (330, -375, 82), (140, -375, 90)),
]
BUTTES = []
KEEP_LIFTS_OFF = lambda x, y, z: abs(x) < 560 and abs(y) < 560
KEEP_CLEAR = lambda X, Y: (np.abs(X * c_ + Y * s_ - 70) < 420) & (np.abs(-X * s_ + Y * c_ + 45) < 440)
FILL = dict(bank=60, patch=-0.4, ridges=8, high=(80, 140), tall=180, gap=320, mounds=30)
