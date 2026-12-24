"""The Crevasse (snow): a thick sheet of ice that slid downhill and tore into plates of different heights. Canyons zigzag between
them and meet in rooms of different sizes. Tight, for close fights. A crashed rocket lies across the middle room."""

import math
from land import *

PLACE, SEED, TITLE = "snow", 31, "The Crevasse"
SITES = [
    ("north room", -420, 1490, 8, 12),
    ("east room", 1480, 480, 8, 14),
    ("south room", 620, -1500, 8, -20),
    ("west room", -1560, -330, 8, 24),
    ("north-east bay", 1060, 1560, 8, -34),
    ("south-west bay", -930, -1760, 8, -26),
    ("high plate", -1480, 1130, 250, 40),
    ("east plate", 1850, -640, 140, 0),
    ("long plate", 500, 690, 190, 24),
    ("south plate", -570, -860, 105, 28),
]
S = {s[0]: (s[1], s[2]) for s in SITES}
HEART = (-140, 40)
# canyons: points and half widths. They zigzag, as torn ice does
CANYONS = [
    ([(-420, 1490), (-760, 900), (-520, 420), HEART], [230, 235, 225, 300]),
    ([HEART, (420, -120), (900, 260), (1480, 480)], [300, 225, 220, 235]),
    ([HEART, (170, -560), (-20, -1050), (620, -1500)], [300, 225, 225, 235]),
    ([HEART, (-700, -160), (-1080, 60), (-1560, -330)], [300, 130, 115, 230]),
    ([(-420, 1490), (250, 1330), (700, 1620), (1060, 1560)], [230, 225, 225, 230]),
    ([(1060, 1560), (1430, 1230), (1240, 820), (1480, 480)], [230, 130, 115, 230]),
    ([(1480, 480), (1500, -150), (1130, -640), (1240, -1150), (620, -1500)], [235, 225, 220, 225, 235]),
    ([(620, -1500), (100, -1780), (-420, -1560), (-930, -1760)], [235, 225, 225, 230]),
    ([(-930, -1760), (-1330, -1300), (-1190, -800), (-1560, -330)], [230, 225, 220, 230]),
    ([(-1560, -330), (-1960, 180)], [230, 240]),
]
OUT = [
    ([(-420, 1490), (-560, 2050), (-380, 2690)], 240),
    ([(1060, 1560), (1330, 1930), (1640, 2110)], 240),
    ([(1480, 480), (2080, 330), (2690, 430)], 240),
    ([(620, -1500), (930, -2010), (900, -2530)], 240),
    ([(-930, -1760), (-1130, -2130), (-1420, -2290)], 240),
    ([(-1560, -330), (-2110, -520), (-2690, -330)], 240),
    ([(1240, -1150), (1720, -1500), (2110, -1660)], 230),
    ([(-1960, 180), (-2280, 640), (-2560, 860)], 230),
]


def shape():
    L = Land(SEED, warp=70, wild=430, flute=26, roll=16)
    L.base(10)
    L.up(L.disc(0, 0, 2370), 140, 1)
    for x, y, a, b, t, z in (
        (-1330, 1230, 760, 560, 38, 250),
        (480, 830, 640, 430, 18, 190),
        (-620, -960, 560, 420, 26, 105),
        (1880, 1130, 420, 460, 0, 270),
        (240, 2130, 420, 260, 0, 260),
        (-2030, -1080, 430, 460, 10, 265),
        (-180, -2200, 460, 260, 0, 190),
        (640, -900, 420, 330, 0, 285),
    ):
        L.up(L.box(x, y, a, b, t, 200), z, 2)
    for p, w in CANYONS:
        L.down(L.line(p, [k * 0.68 + 12 for k in w]), 8, 34)
    for p, w in OUT:
        L.down(L.line(p, w * 0.72), 6, 40)
    for n, r in (
        ("north room", 400),
        ("east room", 390),
        ("south room", 400),
        ("west room", 370),
        ("north-east bay", 370),
        ("south-west bay", 370),
    ):
        L.down(L.disc(*S[n], r), 8, 34)
    L.down(L.box(*HEART, 700, 430, 24, 260), -40, 80)
    return L


P = lambda a, r: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
ring = [P(a, 2690 + 20 * math.sin(math.radians(a * 5))) for a in range(0, 361, 20)]
low = lambda p: [(*q, -40 if q == HEART else 0 if math.hypot(q[0] - HEART[0], q[1] - HEART[1]) < 800 else 8) for q in p]
ROADS = (
    [(MAIN, ring)]
    + [(SIDE if min(w) < 200 else MAIN, low(p)) for p, w in CANYONS if len(p) > 2]
    + [(MAIN, [(*p[0], 8)] + p[1:]) for p, w in OUT]
)
# ramps up the plates
ROADS += [
    (RAMP, [(*P(128, 2690), 1), (*P(128, 2620), 8), (*P(131, 2080), 246), (-1480, 1130, 250)]),
    (RAMP, [(2690, -640, 1), (2620, -640, 8), (2190, -640, 138), (1850, -640, 140)]),
    (RAMP, [(-420, 1490, 8), (-280, 1290, 12), (90, 880, 186), (500, 690, 190)]),
    (RAMP, [(-930, -1760, 8), (-900, -1640, 12), (-690, -1190, 101), (-570, -860, 105)]),
]
BUTTES = []
KEEP_LIFTS_OFF = lambda x, y, z: math.hypot(x - HEART[0], y - HEART[1]) < 760
KEEP_CLEAR = lambda X, Y: np.hypot(X - HEART[0], Y - HEART[1]) < 520
FILL = dict(bank=75, patch=-0.1, ridges=12, high=(90, 170), tall=230, gap=300, mounds=50)
