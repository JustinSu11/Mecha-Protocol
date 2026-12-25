"""Watch Hill (green hills): one great hill in three tiers with a dead giant on top, and a dry moat around it. Whoever holds
the top sees everything, and six hills around it look right back."""

import math
from land import *

PLACE, SEED, TITLE = "green", 53, "Watch Hill"
P = lambda a, r: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
HILLS = [
    (14, 2010, 120, 430, 430),
    (74, 1980, 145, 520, 400),
    (133, 2030, 100, 420, 420),
    (196, 1980, 150, 410, 520),
    (254, 2020, 115, 560, 390),
    (316, 1990, 135, 430, 460),
]
SITES = [(f"hill {a}", *P(a, r), z, a % 90 if a % 90 < 45 else a % 90 - 90) for a, r, z, _, _ in HILLS] + [
    ("moat north", *P(104, 1420), 6, 14),
    ("moat west", *P(163, 1500), 6, -17),
    ("moat south", *P(285, 1430), 6, 15),
    ("moat east", *P(345, 1480), 6, -15),
]


def shape():
    L = Land(SEED, warp=80, wild=560, flute=17, roll=26)
    L.base(24, 2620)
    L.down(np.abs(np.hypot(L.x, L.y) - 1330) - 300 + L.flute, -30, 230, sway=0.3)
    L.up(L.box(20, 0, 1010, 930, 30, 800), 105, 1)
    L.up(L.box(-20, 30, 740, 650, 70, 560), 210, 1)
    L.up(L.box(0, 10, 430, 430, 20, 260), 320, 1)
    for a, r, z, hw, hd in HILLS:
        x, y = P(a, r)
        L.up(L.box(x, y, hw, hd, a + 90, 230), z, 1 if z < 200 else 2)
    for a, r, w, z in ((44, 1950, 250, 80), (166, 2150, 230, 70), (225, 1900, 260, 90), (288, 2080, 220, 70)):
        L.slope(L.disc(*P(a, r), w), z, w * 0.9)
    return L


ring = [P(a, 2690 + 20 * math.sin(math.radians(a * 5))) for a in range(0, 361, 20)]
moat = [P(a, 1300 + 60 * math.sin(math.radians(a * 3))) for a in range(0, 361, 24)]
ROADS = [(MAIN, ring), (MAIN, moat)] + [
    (MAIN, [P(a, 1300), P(a + 3, 1900), P(a, 2690)]) for a in (44, 103, 165, 225, 286, 345)
]
# the hill: three ways onto the first tier, two onto the second and two onto the top, never one above the other
ROADS += [
    (RAMP, [(*P(a, 1350), -26), (*P(a, 1220), 0), (*P(a, 880), 104), (*P(a + 14, 800), 105)]) for a in (24, 146, 262)
]
ROADS += [(MAIN, [(*P(a, 860), 105) for a in range(0, 361, 24)])]
ROADS += [
    (196, [(*P(a, 880), 105), (*P(a, 800), 118), (*P(a, 560), 208), (*P(a + 16, 520), 210)]) for a in (84, 205, 325)
]
ROADS += [(196, [(*P(a, 590), 210), (*P(a, 520), 226), (*P(a, 270), 318), (0, 0, 320)]) for a in (24, 150, 265)]
for (a, r, z, hw, hd), side in zip(HILLS, (1, -1, 1, 1, -1, 1)):
    ROADS.append(
        (
            RAMP,
            [
                (*P(a, 1360), -10),
                (*P(a, 1480), 4),
                (*P(a, r - 300), z - 4),
                (*P(a, r), z),
                (*P(a + side * 9, r + 60), z - 4),
                (*P(a + side * 17, 2360), 40),
                (*P(a + side * 23, 2560), 8),
                (*P(a + side * 26, 2690), 2),
            ],
        )
    )
BUTTES = [
    (*P(58, 1640), 105, 240),
    (*P(180, 1330), 90, 210),
    (*P(240, 1560), 110, 250),
    (*P(302, 1700), 100, 230),
    (*P(0, 1660), 95, 220),
    (*P(118, 1760), 105, 240),
]
KEEP_LIFTS_OFF = lambda x, y, z: math.hypot(x, y) < 1250
KEEP_CLEAR = lambda X, Y: np.hypot(X, Y) < 700
FILL = dict(bank=70, patch=-0.45, ridges=9, high=(80, 160), tall=230, gap=340, mounds=70)
