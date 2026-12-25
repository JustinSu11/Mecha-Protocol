"""The Caldera (volcano): a crater with four breaches in its rim and a needle of rock in the lava in the middle. Tongues of old
lava run out from it like spokes, so every sector is its own fight with a way into the crater."""

import math
from land import *

PLACE, SEED, TITLE = "volcano", 61, "The Caldera"
P = lambda a, r: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
BREACH = [38, 122, 214, 303]
SITES = [
    ("rim west", -1330, 240, 230, 10),
    ("rim south-east", 1130, -760, 128, -35),
    ("north sector", *P(86, 1840), 14, -4),
    ("north-east sector", *P(46, 2120), 14, 38),
    ("east sector", *P(2, 1920), 60, 2),
    ("south-east sector", *P(-49, 2090), 14, 33),
    ("south sector", *P(262, 1720), 14, -8),
    ("south-west sector", *P(214, 1960), 14, 34),
    ("west flank", *P(189, 2180), 14, -12),
    ("north-west sector", *P(131, 2010), 14, 37),
]


def shape():
    L = Land(SEED, warp=85, wild=480, flute=24, roll=20)
    L.base(18)
    r = np.hypot(L.x, L.y) + L.flute
    L.slope(r - 1700, 90, 700)  # the foot of the mountain
    L.up(np.maximum(r - 1130, 600 - r), 290, 2)
    L.up(L.box(-1330, 240, 420, 430, 10, 200), 230, 2)
    L.up(L.box(1130, -760, 430, 420, -35, 200), 128, 1)
    # tongues of lava, high at the rim and low at the end
    for a, r0, r1, w, z, bend in (
        (62, 1050, 2350, 150, 190, 9),
        (104, 1080, 2300, 130, 170, 8),
        (20, 1100, 2380, 150, 200, -7),
        (-28, 1450, 2360, 160, 210, -8),
        (-80, 1080, 2360, 150, 200, 8),
        (238, 1100, 2400, 150, 190, -7),
        (190, 1650, 2380, 140, 200, 8),
        (147, 1500, 2360, 150, 180, 7),
    ):
        L.up(L.curve([P(a, r0), P(a + bend * 0.4, (r0 + r1) / 2), P(a + bend, r1)], [w * 1.2, w, w * 0.55]), z, 1)
    for a in BREACH:
        L.down(L.line([P(a, 500), P(a + 2, 1300), P(a, 1750)], [230, 240, 300]), 12, 50)
    L.down(L.disc(0, 0, 610), -60, 90)
    L.down(L.disc(0, 0, 330), -78, 60, sway=0.05)
    L.paint(L.disc(0, 0, 300))
    for a, r_, w in ((97, 2280, 150), (-10, 2330, 160), (250, 2330, 150)):
        L.paint(L.disc(*P(a, r_), w))
    return L


ring = [P(a, 2690 + 20 * math.sin(math.radians(a * 5))) for a in range(0, 361, 20)]
ROADS = [(MAIN, ring), (MAIN, [(*P(a, 440), -58) for a in range(0, 361, 30)])]
ROADS += [
    (
        MAIN,
        [
            (*P(a, 440), -58),
            (*P(a, 800), -12),
            (*P(a + 2, 1250), 14),
            (*P(a - 3, 1560),),
            (*P(a - 6 if a != 214 else a + 9, 2100),),
            P(a, 2690),
        ],
    )
    for a in BREACH
]
# around the outside of the rim, over the tongues where they are low
ROADS += [
    (MAIN, [P(a, r) for a, r in ((38, 1500), (68, 1480), (92, 1450), (122, 1500))]),
    (MAIN, [P(a, r) for a, r in ((214, 1500), (238, 1450), (262, 1330), (285, 1400), (303, 1500))]),
    (MAIN, [P(a, r) for a, r in ((38, 1500), (20, 1480), (0, 1430), (-14, 1650), (-10, 2690))]),
    (MAIN, [P(a, r) for a, r in ((214, 1500), (196, 1620), (182, 1980), (184, 2690))]),
]
ROADS += [(MAIN, [P(262, 1330), P(258, 2100), P(262, 2690)]), (MAIN, [P(88, 1450), P(82, 2200), P(86, 2690)])]
ROADS += [
    (RAMP, [(-2690, 560, 1), (-2580, 530, 10), (-1980, 380, 180), (-1700, 310, 228), (-1330, 240, 230)]),
    (RAMP, [(-1330, 240, 230), (-1400, -160, 190), (-1390, -560, 50), (*P(212, 1560), 12)]),
    (RAMP, [(1130, -760, 128), (1470, -560, 118), (1760, -260, 24), (1800, -60)]),
    (RAMP, [(1130, -760, 128), (900, -1080, 116), (690, -1360, 24), (560, -1450, 14)]),
]
BUTTES = [
    (*P(75, 2330), 110, 270),
    (*P(150, 2380), 110, 260),
    (*P(228, 2360), 110, 260),
    (*P(-38, 2300), 115, 280),
    (*P(20, 2470), 100, 240),
    (*P(275, 2300), 105, 250),
]
KEEP_LIFTS_OFF = lambda x, y, z: math.hypot(x, y) < 700
KEEP_CLEAR = lambda X, Y: np.hypot(X, Y) < 560
FILL = dict(bank=75, patch=-0.3, ridges=12, high=(90, 180), tall=260, gap=320, mounds=50)
