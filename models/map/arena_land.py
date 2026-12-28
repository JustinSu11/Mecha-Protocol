"""Shapes the land of the arena by Robocraft's rules (docs/DESIGN.md, "The arena"): big shelves with steep rock sides, smooth
ground to drive on, and roads in loops.

    python3 arena_land.py <giant.npy> <land.npz>

It draws on a map of 6,400 studs around the middle at (0, 0), y to the north. arena_export.py makes the land GROW times as
large for the game, so a mech of 100 studs counts as 40 here and the biggest one, 330 studs, as 132. giant.npy says where the
fallen giant lies, and comes from arena_places.py. arena_export.py says what land.npz holds, and there is also `road`, how
far each corner is from the nearest road. The same numbers always make the same land. It takes about a minute.
"""

import sys

import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline, splev, splprep
from scipy.spatial import cKDTree

import arena_export
import arena_sight

R = 3200  # from the middle to the edge
CELL = 4
N = 2 * R // CELL + 1
axis = np.linspace(-R, R, N)
X, Y = np.meshgrid(axis, axis)
RAD = np.hypot(X, Y)


def noise(size, seed, octaves=1):
    """Smooth random field from -1 to 1 with bumps about `size` studs wide."""
    out, amp, total = np.zeros((N, N), np.float32), 1.0, 0.0
    for o in range(octaves):
        n = max(4, int(round(2 * R / (size / 2**o))) + 4)
        g = np.random.default_rng(seed * 31 + o).uniform(-1, 1, (n, n)).astype(np.float32)
        k = (n - 4) / (N - 1)
        c = np.arange(N) * k + 1.5
        out += amp * _up(g, c)
        total += amp
        amp *= 0.5
    return out / total * 1.6


def _up(g, c):
    """A small grid drawn out to the places `c`, softly: the rows first, then the columns."""
    n = g.shape[0]
    t = np.arange(n)
    a = CubicSpline(t, g, axis=0)(c)
    return CubicSpline(t, a, axis=1)(c).astype(np.float32)


def smooth(t):
    """From 0 to 1 with a soft start and end."""
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# --- where things are -------------------------------------------------------------------------------------------------
# name, x, y, level, half width, half depth, turn: a shelf that carries one module site
SITES = [
    ("W", -1140, -30, 150, 420, 420, 10),
    ("E", 1220, 60, 150, 420, 430, -12),
    ("ENE", 2010, 900, 200, 430, 440, 20),
    ("NNE", 930, 1960, 0, 430, 430, 0),  # the pit
    ("NNW", -760, 2010, 300, 480, 440, -14),  # the high shelf
    ("WNW", -1960, 930, 300, 440, 470, 24),  # the high shelf
    ("WSW", -2060, -760, 200, 430, 450, -10),
    ("SSW", -930, -1950, 30, 440, 430, 0),  # the flats
    ("SSE", 760, -2030, 200, 450, 420, 8),
    ("ESE", 1950, -930, 300, 460, 450, -28),
]
LOW = {"NNE", "SSW"}
# The middle of the wreck on each shelf. Every wreck stands inside a circle of FOOT studs, so that much is dead level.
MIDDLES = {
    "W": (-1130, 20),
    "E": (1250, 30),
    "ENE": (2045, 885),
    "NNE": (850, 2045),
    "NNW": (-720, 2016),
    "WNW": (-1916, 988),
    "WSW": (-2036, -756),
    "SSW": (-780, -1910),
    "SSE": (800, -2028),
    "ESE": (1872, -968),
}
FOOT = 285
# Two shelves without a site: the giant wreck lies across the gap between them.
SPURS = [(90, 800, 200, 330, 250, 8), (0, -830, 200, 265, 240, -4)]


def sd_box(x, y, cx, cy, hw, hd, turn, r):
    """How far each spot is from the edge of a turned box with round corners, below zero inside."""
    a = np.radians(turn)
    c, s = np.cos(a), np.sin(a)
    u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c
    qx, qy = np.abs(u) - hw + r, np.abs(v) - hd + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def build():
    """The land before roads, ridges and lifts, and the fields that later steps use again."""
    warp1 = noise(520, 1, 2) * 85
    warp2 = noise(520, 2, 2) * 85
    flute = noise(95, 3, 2) * 20 + noise(34, 4, 2) * 7
    wx, wy = X + warp1, Y + warp2
    roll = noise(620, 5, 2) * 16 + noise(210, 6, 2) * 5
    fine = noise(48, 7, 2) * 1.6
    low = 18 + roll + fine
    # near the edge the ground settles to one even level
    low = low * (1 - smooth((RAD - 2660) / 180)) + 1 * smooth((RAD - 2660) / 180)
    h = low.copy()
    # a gully that winds through the arena from west to east, below everything else
    gy = 60 * np.sin(X / 300 + 0.6) + 20
    gully = np.abs(Y + warp2 * 0.4 - gy) - 330 * np.sqrt(np.clip(1 - (X / 640) ** 2, 0, 1)) + 400 * (np.abs(X) > 640)
    g = smooth((-(gully + flute * 0.8) + 30) / 75) * (1 - smooth((RAD - 2550) / 260))
    h = h - 85 * g
    lowland = h.copy()
    shelf = np.zeros((N, N), np.float32)

    def rise(sd, level, base, steps):
        """Rock side with ledges: `sd` is studs from the edge, below zero inside."""
        t = np.clip(-sd / (26 * steps + 14) + 0.0, 0, 1)
        a = np.zeros_like(t)
        for i in range(steps):
            a += smooth((t * steps - i) / 0.72) / steps
        return base + (level - base) * a

    for name, x, y, level, hw, hd, turn in SITES:
        if name in LOW:
            continue
        sd = sd_box(wx, wy, x, y, hw, hd, turn, 190) + flute
        steps = 1 if level < 200 else 2 if level < 400 else 3
        top = level + roll * 0.55 + fine
        mask = sd < 0
        lifted = rise(sd, top, h, steps)
        h = np.where(mask, np.maximum(h, lifted), h)
        shelf = np.where(sd < -30, 1, shelf)
    for x, y, level, hw, hd, turn in SPURS:
        sd = sd_box(wx, wy, x, y, hw, hd, turn, 150) + flute
        h = np.where(sd < 0, np.maximum(h, rise(sd, level + roll * 0.4 + fine, h, 1)), h)
    # necks that join shelves into bigger land, so they don't read as a grid of islands
    for x0, y0, x1, y1, w, level in NECKS:
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = np.clip(((wx - x0) * dx + (wy - y0) * dy) / L2, 0, 1)
        sd = np.hypot(wx - x0 - t * dx, wy - y0 - t * dy) - w + flute
        steps = 1 if level < 200 else 2
        lifted = rise(sd, level + roll * 0.55 + fine, h, steps)
        h = np.where(sd < 0, np.maximum(h, lifted), h)
        shelf = np.where(sd < -30, 1, shelf)
    # the pit: three rings down into the ground, behind a rim
    x, y = 930, 1960
    d = np.hypot(wx - x, (wy - y) * 1.03) + flute * 0.7
    h = np.where(d < 725, np.maximum(h, 150 * smooth((725 - d) / 50) * smooth((d - 610) / 45)), h)
    for r0, z in ((640, -10), (520, -95), (400, -180)):
        k = smooth((r0 - d) / 45)
        h = h * (1 - k) + np.minimum(h, z + fine) * k
    # the flats: an old ash lake, even and open
    d = sd_box(wx, wy, -760, -1960, 760, 460, 8, 320) + flute * 0.4
    k = smooth(-d / 120)
    h = h * (1 - k) + (30 + fine * 0.6 + roll * 0.12) * k
    lowland = lowland * (1 - k) + 30 * k
    # module sites are level
    for name, x, y, level, hw, hd, turn in SITES:
        z = {"NNE": -180, "SSW": 30}.get(name, level)
        a = np.radians(turn)
        sd = sd_box(X, Y, x, y, 335, 335, turn if name not in LOW else 0, 60)
        if name == "NNE":
            sd = np.hypot(X - x, Y - y) - 330
        k = smooth(1 - sd / 70)
        h = h * (1 - k) + (z + fine * 0.5) * k
    return h, dict(warp1=warp1, warp2=warp2, flute=flute, roll=roll, fine=fine, lowland=lowland)


NECKS = [
    (-760, 2010, -1960, 930, 300, 300),
    (1220, 60, 1500, 330, 235, 150),
    (1950, -930, 760, -2030, 300, 200),
    (-1140, -30, -2060, -760, 300, 170),
]
WALL_TURN = np.pi / 32  # 32 rocks stood along the edge, with level ground between them (see edge)
# The rock that comes out of the edge of the map: its direction in degrees to the left from the east, half its length along the
# edge, how far it reaches in, and its height. Different sizes and long gaps: a row of equal rocks along the wall looked put up by
# hand, all three critics said on 2026-12-25.
OUTCROPS = [
    (14, 520, 320, 400),
    (31, 90, 200, 210),
    (52, 260, 230, 270),
    (61, 60, 120, 120),
    (83, 600, 290, 330),
    (107, 110, 280, 300),
    (113, 55, 150, 140),
    (136, 420, 330, 430),
    (158, 80, 170, 170),
    (171, 210, 200, 240),
    (203, 620, 270, 360),
    (222, 100, 250, 260),
    (249, 330, 320, 300),
    (265, 65, 180, 150),
    (281, 200, 210, 250),
    (300, 90, 290, 320),
    (322, 560, 300, 410),
    (346, 75, 160, 160),
]
# x, y, radius, height: the wide ones hide the biggest mech, the thin ones a normal one.
BUTTES = [
    (-330, 1420, 190, 380),
    (1980, 330, 150, 340),
    (1330, -640, 185, 390),
    (-1420, -1330, 190, 380),
    (-1130, 480, 120, 260),
    (180, -1430, 170, 360),
    (-2380, 330, 150, 350),
    (2330, -260, 140, 330),
    (560, 1230, 95, 210),
    (1420, 1330, 105, 230),
    (-560, 760, 95, 200),
    (-620, -820, 100, 220),
    (700, -1240, 90, 190),
    (-420, -1500, 85, 200),
    (-1330, -2440, 105, 220),
    (1560, 1960, 95, 210),
    (-2620, -330, 85, 190),
    (150, 2480, 100, 210),
    (1500, -2210, 95, 200),
    (2660, -1140, 90, 190),
    (-1620, 1980, 95, 200),
]
ring = [(a, 2690 + 25 * np.sin(np.radians(a * 5))) for a in range(0, 361, 20)]


def pit(points):
    return [(930 + r * np.cos(np.radians(a)), 1960 + r * np.sin(np.radians(a)), z) for a, r, z in points]


# x, y, height. None: follow the ground there. Roads climb on ramps cut into the shelves.
ROADS = [
    # the ring road, low, all around
    [(r * np.cos(np.radians(a)), r * np.sin(np.radians(a)), None) for a, r in ring],
    # the inner loop, low, around the middle
    [
        (1790, 60, None),
        (1590, 630, None),
        (1130, 1040, None),
        (450, 1350, None),
        (-150, 1250, None),
        (-520, 1000, None),
        (-900, 700, None),
        (-1400, 800, None),
    ],
    [(-1720, 100, None), (-1620, 460, None), (-1400, 800, None)],
    [
        (-1160, -760, None),
        (-780, -790, None),
        (-540, -1150, None),
        (-60, -1330, None),
        (480, -1330, None),
        (900, -1060, None),
        (1250, -760, None),
        (1650, -400, None),
        (1790, 60, None),
    ],
    # through the middle, under the giant wreck
    [(-520, 1000, None), (-480, 560, None), (-400, 180, None), (0, 30, None), (400, -20, None)],
    [(720, 40, 84), (580, -170, 36), (470, -430, 0), (630, -800, None), (900, -1060, None)],
    [(-650, -55, 84), (-530, -200, 42), (-440, -430, 0), (-500, -760, None), (-540, -1150, None)],
    [(400, 150, None), (500, 400, None), (560, 760, None), (600, 1010, None), (450, 1350, None)],
    # spokes out to the ring road
    [(1790, 60, None), (2200, 0, None), (2690, 0, None)],
    [(1130, 1040, None), (1390, 1220, None), (1530, 1500, None), (1680, 1690, None)],
    [(-150, 1250, None), (60, 1650, None), (80, 2150, None), (0, 2690, None)],
    [(-1720, 100, None), (-2130, -40, None), (-2690, -130, None)],
    [(-1160, -760, None), (-1330, -1060, None), (-1460, -1500, None), (-1720, -1900, None)],
    [(-60, -1330, None), (-230, -1700, None), (-250, -2150, None), (-120, -2690, None)],
    [(1500, -2300, None), (1980, -1900, None)],
    # ramps up the two inner sites
    [(-330, -80, -14), (-440, -70, 0), (-810, -40, 148), (-1140, -30, 150), (-1600, -390, 180), (-2060, -760, 200)],
    [(-2060, -760, 200), (-1975, -1080, 199), (-1810, -1310, 110), (-1640, -1550, 18), (-1580, -1680, None)],
    [(390, 0, -14), (510, 20, 0), (890, 60, 148), (1220, 60, 150)],
    [(2010, 900, 200), (1950, 1230, 199), (1850, 1430, 112), (1770, 1660, 18), (1840, 1880, None), (1960, 1960, None)],
    # the high shelf: up from the inner loop and down to the ring road
    [(-520, 1000, None), (-590, 1050, 20), (-680, 1390, 160), (-750, 1690, 296), (-770, 1850, 300)],
    [(-750, 1690, 298), (-780, 1960, 300), (-1360, 1470, 300), (-1960, 930, 300)],
    [(-1960, 930, 300), (-2110, 610, 296), (-2250, 340, 170), (-2335, 60, 36), (-2320, -70, None)],
    # the south-east shelf
    [(1950, -930, 300), (1690, -1150, 297), (1340, -1480, 250), (1030, -1790, 204), (760, -2030, 200)],
    [(760, -2030, 200), (415, -2030, 197), (200, -2000, 112), (-20, -1970, 18), (-200, -1940, None)],
    [(1950, -930, 300), (2090, -610, 296), (2240, -330, 175), (2335, -20, 40), (2300, 60, None)],
    # the spurs under the giant wreck's head and feet
    [(450, 1350, None), (380, 1220, 25), (240, 990, 110), (130, 860, 140)],
    [(-60, -1330, None), (0, -1180, 30), (30, -980, 100), (40, -760, 135)],
    # down into the pit, from both ends
    [(1130, 1040, None), (1040, 1170, 20)]
    + pit([(-88, 560, -10), (-50, 540, -50), (-12, 510, -95), (28, 460, -135), (62, 390, -176), (90, 280, -180)]),
    [(80, 2150, None), (200, 2080, 20)] + pit([(172, 560, -10), (210, 520, -75), (240, 440, -135), (262, 330, -178), (285, 220, -180)]),
]
WIDTH = 150  # `road` is the distance to the middle of a road this wide; see HALF for the real widths
# Half widths: the biggest mech fits on the main roads, and side roads are shortcuts for smaller ones.
MAIN, SIDE = 212, 95
SIDE_I = {4, 7, 9, 14, 21, 24, 25, 26, 28}  # rows of ROADS

HALF = [SIDE if i in SIDE_I else 244 if i in (15, 16, 17, 18, 19, 23) else 196 if i in (20, 22) else MAIN for i in range(len(ROADS))]


def roads(h):
    """The middle of each road as a line of points: x, y and the height of the road there."""
    lines = []
    for road in ROADS:
        p = np.array([(a, b) for a, b, _ in road], float)
        closed = np.allclose(p[0], p[-1])
        k = min(3, len(p) - 1)
        tck, u = splprep(p.T, s=0, k=k, per=closed)
        length = np.sum(np.hypot(*np.diff(p, axis=0).T))
        t = np.linspace(0, 1, int(length / 6) + 2)
        x, y = splev(t, tck)
        ground = nd.map_coordinates(h, [(np.array(y) + R) / CELL, (np.array(x) + R) / CELL], order=1)
        ground = nd.gaussian_filter1d(ground, 34, mode="wrap" if closed else "nearest")
        given = [(ui, z) for ui, (_, _, z) in zip(u, road) if z is not None]
        z = ground.copy()
        if given:
            ui, zi = np.array(given).T
            line = np.interp(t, ui, zi)
            # outside the given heights the road eases into the ground
            for side, end in ((t < ui[0], ui[0]), (t > ui[-1], ui[-1])):
                away = np.abs(t - end) * length
                k2 = smooth(away / 260)
                line = np.where(side, line * (1 - k2) + ground * k2, line)
            z = nd.gaussian_filter1d(line, 13, mode="nearest")
        lines.append(np.c_[x, y, z])
    return lines


def front():
    """How far each spot is from the nearest of the 32 level strips at the edge: 360 studs wide, 350 deep."""
    rel = (np.arctan2(Y, X) + np.pi / 32) % (np.pi / 16) - np.pi / 32
    return np.maximum(np.abs(RAD * np.sin(rel)) - 180, 2850 - RAD * np.cos(rel))


def buttes(h, road, extra):
    """Single rocks inside the arena, and 32 along its edge. The ridges inside were chosen with those 32 in view, so they still go in
    here, and edge() puts others in their place."""
    clear = smooth((front() - 3) / 16)
    for x, y, r, z in BUTTES:
        d = np.hypot(X + extra["warp1"] * 0.35 - x, Y + extra["warp2"] * 0.35 - y) + extra["flute"] * 1.1
        t = np.clip((r - d) / (r * 0.55), 0, 1)
        a = 0.62 * smooth(t / 0.45) + 0.38 * smooth((t - 0.5) / 0.4)
        h = np.maximum(h, h + z * a * smooth((road - WIDTH - 45) / 60))
    g = np.random.default_rng(8)
    for i in range(32):
        a = 2 * np.pi * i / 32 + WALL_TURN
        u = X * np.cos(a) + Y * np.sin(a)
        v = -X * np.sin(a) + Y * np.cos(a)
        deep, high, wide = g.uniform(150, 215), g.uniform(230, 380), g.uniform(88, 108)
        d = np.hypot(np.maximum(R - deep + 95 - u, 0), v) + extra["flute"] * 0.9
        t = np.clip((wide - d) / (wide * 0.62), 0, 1) * (u > 0)
        h = np.maximum(
            h,
            h + high * (0.6 * smooth(t / 0.45) + 0.4 * smooth((t - 0.5) / 0.45)) * (0.82 + 0.18 * np.sin(u / 60 + i)) * clear,
        )
    return h


PAD = 180  # half a lift place: the platform is 360 studs square
COUNT = 32


def lift_pads(h, lines):
    """Levels the places for the lifts, as far apart as the sites allow, on ground that is nearly level already. None is on
    the long high shelves, where the biggest mech would be locked in between two wreck sites."""
    S = np.array([(s[1], s[2]) for s in SITES])
    a = np.arange(-2600, 2601, 40.0)
    relief = nd.maximum_filter(h, 2 * (PAD + 5) // CELL) - nd.minimum_filter(h, 2 * (PAD + 5) // CELL)
    ramp = []
    for l, road, w in zip(lines, ROADS, HALF):
        if all(z is None for *_, z in road):
            continue
        g0 = np.abs(np.gradient(l[:, 2])) / 6
        q = l[g0 > 0.15]
        ramp.append(np.c_[q[:, :2], np.full(len(q), PAD + (170 if w > 150 else 95))])
    ramp = np.concatenate(ramp)

    def off(x, y):
        return (np.maximum(np.abs(ramp[:, 0] - x), np.abs(ramp[:, 1] - y)) > ramp[:, 2]).all()

    def at(x, y):
        return relief[int((y + R) / CELL), int((x + R) / CELL)]

    C = np.array(
        [
            (x, y)
            for x in a
            for y in a
            if np.hypot(abs(x) + PAD, abs(y) + PAD) <= 2835
            and (np.maximum(np.abs(S[:, 0] - x), np.abs(S[:, 1] - y)) > 330 + PAD + 8).all()
            and at(x, y) < 88
            and off(x, y)
            and h[int((y + R) / CELL), int((x + R) / CELL)] < 180
            and not (abs(x) < 330 and abs(y) < 1000)
            and not (abs(x) < 690 and 60 < y < 1080)
            and not (abs(x) < 640 and abs(y) < 420)
        ]
    )
    g, best, keep = np.random.default_rng(1), 0, None
    for _ in range(900):
        p = [g.integers(len(C))]

        def far(i):
            return np.maximum(np.abs(C - C[i]).max(1), 0.9 * np.hypot(*(C - C[i]).T))

        d = far(p[0])
        while len(p) < COUNT:
            i = int(np.argmax(d + g.uniform(0, 30, len(d))))
            p.append(i)
            d = np.minimum(d, far(i))
        L = C[p]
        D = np.abs(L[:, None] - L[None]).max(2) + np.eye(COUNT) * 1e9
        if D.min() > best:
            best, keep = D.min(), L
    for x, y in keep:
        d = np.maximum(np.maximum(np.abs(X - x), np.abs(Y - y)), np.hypot(X - x, Y - y) * 0.78)
        near = d < 120
        z = float(np.median(h[near]))
        k = 1 - smooth((d - PAD - 6) / 70)
        h = h * (1 - k) + z * k
    print("pads: least gap between two platforms", round(best) - 2 * PAD)
    return h, keep


def ridge(h, x, y, turn, long, high, wide, bend, extra, road):
    """Raises a rock ridge around a spot, `long` studs to each side."""
    i, j = int((y + R) / CELL), int((x + R) / CELL)
    c, s_ = np.cos(turn), np.sin(turn)
    w1, w2 = extra["warp1"] * 0.25, extra["warp2"] * 0.25
    w1 = w1 - w1[i, j]
    w2 = w2 - w2[i, j]
    u = (X + w1 - x) * c + (Y + w2 - y) * s_
    v = -(X + w1 - x) * s_ + (Y + w2 - y) * c + bend * u * u
    d = np.hypot(np.maximum(np.abs(u) - long, 0), v) + extra["flute"] * 0.9
    t = np.clip((wide * (1 - 0.35 * np.clip(u / long, -1, 1) * np.sign(bend + 1e-9)) + 14 - d) / wide, 0, 1)
    crest = 0.78 + 0.22 * np.cos(u / long * 2.2 + bend * 900)
    a = 0.62 * smooth(t / 0.26) + 0.38 * smooth((t - 0.30) / 0.26)
    return np.maximum(h, h + high * a * crest * smooth(road / 40))


def fins(h, road, extra, pads, count=100, seed=3):
    """Rock ridges in the free room between roads, lifts and wreck sites: first between lifts that see each other, then across
    the longest views."""
    g = np.random.default_rng(seed)
    placed = []
    taken = (road < WIDTH + 22) | (RAD > 2960) | (front() < 8)
    for x, y in [(s[1], s[2]) for s in SITES]:
        taken |= np.maximum(np.abs(X - x), np.abs(Y - y)) < 335
    for x, y in pads:
        taken |= np.maximum(np.abs(X - x), np.abs(Y - y)) < PAD + 14
    free = nd.distance_transform_edt(~taken) * CELL
    room0 = free.copy()
    # the leftover ground between the roads stands up as rock banks, so the roads run through canyons
    bank = smooth((room0 + extra["flute"] * 0.5 - 14) / 42) * smooth((noise(380, 21, 2) + 0.75) / 0.22)
    h = h + bank * (92 + 26 * noise(260, 22, 2)) * np.where(h > 130, 0.8, 1)

    def at(m, x, y):
        return m[int(np.clip((y + R) / CELL, 0, N - 1)), int(np.clip((x + R) / CELL, 0, N - 1))]

    def fit(x, y, turn, wide, most):
        """Half length of the longest straight ridge here that stays in free room."""
        n = 0
        while n < most and all(
            at(free, x + sgn * (n + 15) * np.cos(turn), y + sgn * (n + 15) * np.sin(turn)) > wide * 0.8 for sgn in (-1, 1)
        ):
            n += 15
        return n

    def put(h, x, y, turn, spread, tall):
        room = at(free, x, y)
        wide = min(room - 6, g.uniform(62, 105))
        if wide < 34:
            return h, False
        L, t = max((fit(x, y, turn + a, wide, 230), turn + a) for a in np.linspace(-spread, spread, 7))
        if L < 45 and wide < 60:
            return h, False
        high = min(wide * 3.0, tall) * (0.62 if at(h, x, y) > 150 else 1)
        h = ridge(h, x, y, t, max(L, 30), high, wide, 0.0, extra, room0)
        taken[np.hypot(X - x, Y - y) < 40] = True
        placed.append((x, y, t, L, high))
        return h, True

    def sees(p, q):
        return arena_sight.sees(h, p[0], p[1], q[0], q[1], 60.0)

    D = np.hypot(pads[:, None, 0] - pads[None, :, 0], pads[:, None, 1] - pads[None, :, 1])
    for dist, i, j in sorted((D[i, j], i, j) for i in range(len(pads)) for j in range(i) if D[i, j] < 1300):
        p, q = pads[i], pads[j]
        if not sees(p, q):
            continue
        side = np.array([-(q - p)[1], (q - p)[0]]) / dist
        spots = [p + (q - p) * t + side * o for t in np.linspace(0.25, 0.75, 9) for o in (0, 40, -40, 80, -80)]
        spots = [c for c in spots if all(np.hypot(c[0] - a[0], c[1] - a[1]) > 170 for a in placed)]
        if not spots:
            continue
        c = max(spots, key=lambda c: min(at(free, *c), 90))
        h, _ = put(h, c[0], c[1], np.arctan2(*side[::-1]), 0.5, g.uniform(150, 260))
    print("ridges between lifts", len(placed))
    a = np.arange(-2920, 2921, 80.0)
    P = np.array([(x, y) for x in a for y in a if np.hypot(x, y) < 2920])
    nb_ = cKDTree(P).query_ball_point(P, 260)
    F = np.array([at(free, x, y) for x, y in P])
    dead = np.zeros(len(P), bool)
    for n in range(count // 4):
        o, far = arena_sight.openness(h, h, P, 50.0, 800.0, 16)
        score = np.array([o[b].mean() for b in nb_]) + np.minimum(F, 110) / 60
        score[dead | (F < 36)] = -1
        for x, y, *_ in placed:
            score[np.hypot(P[:, 0] - x, P[:, 1] - y) < 225] = -1
        for _ in range(4):
            i = int(np.argmax(score))
            if score[i] < 3.0:
                break
            x, y = P[i]
            look = far[i]
            best = max(range(8), key=lambda k: min(look[k], 1500) + min(look[k + 8], 1500))
            h, done = put(h, x, y, best * np.pi / 8 + np.pi / 2, 0.9, 390 if len(placed) % 2 == 0 else g.uniform(170, 290))
            if not done:
                dead[i] = True
            score[np.hypot(P[:, 0] - x, P[:, 1] - y) < (560 if done else 60)] = -1
    print("ridges", len(placed))
    return h


def around_giant(h, road, giant):
    """The land the giant fell on: its chest spans the open gully, its limbs, hips and head lie on the ground, and no rock
    stands in it. `giant` has the eight corners of each of its solid boxes."""
    low = np.full_like(h, -9e3)
    high = np.full_like(h, 9e3)
    for c in giant:
        y = c[:, 1].mean()
        chest = abs(c[:, 0].mean()) < 280 and -400 < y < 330
        o = c[0]
        a, b, up = c[4] - o, c[2] - o, c[1] - o
        mid = c.mean(0)
        # the two sides that lie down
        flat = sorted((a, b, up), key=lambda v: abs(v[2]) / np.linalg.norm(v))[:2]
        sd = np.maximum(*[np.abs(((X - mid[0]) * v[0] + (Y - mid[1]) * v[1]) / np.hypot(*v[:2])) - np.hypot(*v[:2]) / 2 for v in flat])
        bottom = c[:, 2].min()
        tall = c[:, 2].max() - bottom
        if chest:
            high = np.minimum(high, 6 + np.maximum(sd, 0) * 1.1)
        else:
            high = np.minimum(high, bottom + min(26, tall * 0.2) + np.maximum(sd, 0) * 0.9)
            low = np.maximum(low, np.where(sd < 90, bottom + 6 - np.maximum(sd + 14, 0) * 0.75, -9e3))
    keep = smooth((road - WIDTH) / 40)  # the roads stay as they are
    m = np.minimum(np.maximum(h, low), high)
    return h * (1 - keep) + nd.gaussian_filter(m, 2) * keep


LOWEST_ROOF = 60  # a normal mech is 40 high here, and its guns reach higher


def underside(giant):
    """How high the lowest side of the giant's solid boxes is over each spot, infinite where nothing hangs."""
    found = np.full_like(X, np.inf)
    for c in giant:
        # A box is where three numbers between -1 and 1 lead from its middle along its half sides.
        mid = c.mean(0)
        turn = np.linalg.inv(np.stack([c[4] - c[0], c[2] - c[0], c[1] - c[0]], 1) / 2)
        first, last = np.full_like(X, -np.inf), np.full_like(X, np.inf)
        for a, b, up in turn:
            flat = a * (X - mid[0]) + b * (Y - mid[1])
            if abs(up) < 1e-9:
                first[np.abs(flat) > 1] = np.inf
                continue
            ends = (-1 - flat) / up, (1 - flat) / up
            first, last = np.maximum(first, np.minimum(*ends)), np.minimum(last, np.maximum(*ends))
        found = np.where(first <= last, np.minimum(found, first + mid[2]), found)
    return found


def fill_under(h, giant):
    """Where the giant hangs too low for a mech to walk under it, the ground reaches up to it. A slope under a low limb
    is a wedge that mechs drive into and hang in."""
    roof = underside(giant)
    low = (roof > h) & (roof < h + LOWEST_ROOF)
    # Under something as thin as a rib there is no room to get stuck, and the ground would only make a cone there.
    low = nd.distance_transform_edt(~(nd.distance_transform_edt(low) > 5)) <= 5
    away, (row, column) = nd.distance_transform_edt(~low, return_indices=True)
    return np.maximum(h, (roof + 2)[row, column] - away * CELL * 2.5)


def crashed(h, road, giant):
    """What the giant did to the ground when it fell: earth piled up against it in slopes that a mech can climb, highest on the
    side it slid to, and two grooves that its feet cut behind it. Also returns where that earth lies."""
    roof, before = underside(giant), h
    near = (roof < h + 5) & (road > 120)
    away = nd.distance_transform_edt(~near) * CELL
    keep = smooth((road - 128) / 40)
    # Where it lies on the edge of a cliff, the earth reaches down to its foot. Rock like a pedestal looks as if someone had set
    # the giant down on it.
    rows, columns = (slice(v.min() - 45, v.max() + 46) for v in np.nonzero(near))
    side = np.arange(-40, 41) * CELL
    cone = -0.56 * np.hypot(side[:, None], side[None, :])
    earth = np.full_like(h, -9e3)
    earth[rows, columns] = nd.grey_dilation(np.where(near, h, -9e3)[rows, columns], structure=cone)
    earth += noise(60, 35, 2) * np.clip(away / 12, 0, 1) * 4
    h = np.where(near, h, h + np.maximum(earth - h, 0) * keep)
    h = np.where((away > 0) & (away < 180), nd.gaussian_filter(h, 1.5), h)
    # It slid north and east, so there is more of it than on the other sides.
    under = nd.gaussian_filter(near.astype(np.float32), 9)
    ahead = nd.shift(under, (8, 8), order=1) - nd.shift(under, (-8, -8), order=1)
    tall = (7.5 + 9 * np.clip(ahead, -0.5, 0.5)) * (1 + 0.28 * np.clip(noise(70, 31, 2), -1.5, 1.5))
    bank = smooth(1 - (away - 6) / (12 + tall * 3.2))
    # The sand flew away from the giant, so its ridges run outward: what is right at the giant goes on in a straight line.
    row, column = nd.distance_transform_edt(~near, return_indices=True)[1]
    ridges = nd.gaussian_filter(np.clip(noise(17, 38)[row, column], -1.4, 1.4), 0.8)
    h = h + nd.gaussian_filter(tall * bank, 2) * keep
    h = h + (1.2 - np.abs(ridges)) * 3.4 * bank * np.clip(away / 20, 0, 1) * keep
    feet = np.argwhere(near)
    for side in (-1, 1):
        mine = feet[(X[feet[:, 0], feet[:, 1]] * side > 60)]
        r0, c0 = mine[mine[:, 0].argmin()]
        x, y = X[r0, c0], Y[r0, c0]
        behind = np.clip((y - Y) / 240, 0, 1)
        off = np.abs(X - x - side * behind * 26 - noise(90, 33 + side, 1) * 5)
        on = (Y < y + 20) * np.clip((1 - behind) * 4, 0, 1) * keep
        h = h - 5.5 * smooth(1 - off / 24) * on + 2.6 * np.exp(-(((off - 31) / 9) ** 2)) * on
    return h, nd.binary_dilation(h - before > 3, iterations=4)


def carve(h, lines, half):
    """Cuts the roads into the land. Also returns how far each spot is from the nearest road, as WIDTH and more."""
    allp = np.concatenate([np.c_[l, np.full(len(l), w)] for l, w in zip(lines, half)])
    q = np.c_[X.ravel(), Y.ravel()]
    best = np.full(len(q), 9e3)
    W = np.zeros(len(q))
    Z = np.zeros(len(q))
    for w0 in sorted(set(half)):
        P = allp[allp[:, 3] == w0]
        d, i = cKDTree(P[:, :2]).query(q, k=10, distance_upper_bound=560, workers=-1)
        ok = np.isfinite(d)
        zz = np.append(P[:, 2], 0)[i]
        near = np.maximum(d[:, :1] - w0, 0) + 8  # a wide road wins inside its own width
        w = np.where(ok, 1 / (d + 6) ** 4, 0)
        s_ = w.sum(1)
        z = (w * zz).sum(1) / np.maximum(s_, 1e-12)
        k = np.where(ok[:, 0], np.clip(1 - d[:, 0] / (w0 + 40), 0, 1) ** 2 + 0.05 / near[:, 0] ** 2, 0)
        W += k
        Z += k * z  # crossings blend, so no ledge where a wide road ends inside another
        best = np.minimum(best, np.where(ok[:, 0], d[:, 0] - w0, 9e3))
    z = (Z / np.maximum(W, 1e-15)).reshape(N, N)
    edge0 = best.reshape(N, N)
    edge = edge0 + noise(120, 11, 2) * 8
    diff = h - z
    span = np.where(diff > 0, 24 + diff * 0.30, 40 + np.abs(diff) * 0.62)
    k = np.where(edge0 < 8e3, 1 - smooth(edge / span), 0)
    return h * (1 - k) + z * k, edge0 + WIDTH


def break_rock(h):
    """Rock breaks into blocks: on steep ground each cell of about 74, then 34 studs slides out or in a little."""
    g = np.random.default_rng(12)
    broken = nd.gaussian_filter(h, 0.7)
    gy, gx = np.gradient(nd.gaussian_filter(h, 3), CELL)
    steep = smooth((np.degrees(np.arctan(np.hypot(gx, gy))) - 33) / 14)
    for size, push in ((74, 17), (34, 7)):
        count = range(int(2 * R / size) + 2)
        middles = [((i + g.uniform(-0.45, 0.45)) * size - R, (j + g.uniform(-0.45, 0.45)) * size - R) for i in count for j in count]
        off = g.uniform(-push, push, (len(middles), 2)).astype(np.float32)
        cell = cKDTree(np.array(middles)).query(np.c_[X.ravel(), Y.ravel()], workers=-1)[1].reshape(N, N)
        columns = np.arange(N)[None, :] + off[cell, 0] / CELL * steep
        rows = np.arange(N)[:, None] + off[cell, 1] / CELL * steep
        broken = nd.map_coordinates(broken, [rows, columns], order=1, mode="nearest")
    return nd.gaussian_filter(broken, 0.35)


def site_height(name, level):
    return {"NNE": -180, "SSW": 30}.get(name, level)


def level_sites(h):
    """Levels the ground of each wreck site again, where the broken rock only just reached into it."""
    for name, x, y, level, hw, hd, turn in SITES:
        z = site_height(name, level)
        if name == "NNE":
            sd = np.hypot(X - x, Y - y) - 320
        else:
            sd = sd_box(X, Y, x, y, 325, 325, 0 if name in LOW else turn, 60)
        k = smooth(1 - sd / 45) * (np.abs(h - z) < 10)
        h = h * (1 - k) + z * k
    return h


def level_wrecks(h):
    """Every wreck stands on dead level ground."""
    for name, x, y, level, *_ in SITES:
        d = np.hypot(X - MIDDLES[name][0], Y - MIDDLES[name][1])
        k = 1 - smooth((d - FOOT) / 45)
        h = h * (1 - k) + site_height(name, level) * k
    return h


def level_places(h, pads):
    """The strips at the edge, the lift places and the ground under the wrecks are dead level."""
    strip = front()
    # Between the rocks at the edge a strip ends short, further in it runs out softly.
    soft = 10 + 100 * smooth((3040 - RAD) / 70)
    k = smooth(1 - (strip - 2) / soft)
    h = h * (1 - k) + 1 * k
    core = 1 - smooth(1 - (strip - 2) / 10)
    for x, y in pads:
        d = np.maximum(np.abs(X - x), np.abs(Y - y))
        z = float(np.median(h[d < 100]))
        if strip[d < PAD + 40].min() < 12:
            z = 1 + (z - 1) * 0.3  # beside a strip it can't stand much higher
        k = (1 - smooth((d - PAD - 4) / 45)) * core
        h = h * (1 - k) + z * k
    return level_wrecks(h)


def soften(h, pads):
    """Low steps where two shapes meet look like cracks. This spreads them into a slope and leaves the real cliffs alone."""
    h = level_places(h, pads)
    for _ in range(10):
        gy, gx = np.gradient(h, CELL)
        rise = nd.maximum_filter(h, 17) - nd.minimum_filter(h, 17)
        step = (np.hypot(gx, gy) > 0.27) & (rise < 38) & (RAD < R - 10)
        k = nd.gaussian_filter(nd.binary_dilation(step, iterations=6).astype(np.float32), 4)
        h = level_places(h * (1 - k) + nd.gaussian_filter(h, 9) * k, pads)
    return h


def drifts(h, road, pads, sites, count=900, seed=8):
    """Sand that the wind blew into low dunes in the open ground, 4 to 10 studs high in the game and 150 to 400 long. Mechs
    walk over them. The wind comes from the west, so every dune is steeper on its east side."""
    pick = np.random.default_rng(seed)
    relief = nd.maximum_filter(h, 21) - nd.minimum_filter(h, 21)
    rows, columns = np.nonzero((road > 128) & (relief < 20) & (RAD < R - 130))
    added, dunes = np.zeros_like(h), []
    for at in pick.permutation(len(rows))[: count * 12]:
        x, y = X[rows[at], columns[at]], Y[rows[at], columns[at]]
        long, high = pick.uniform(60, 160), pick.uniform(1.6, 4)
        if np.hypot(*(pads - (x, y)).T).min() < 150 + long / 2 or np.hypot(*(sites[:, :2] - (x, y)).T).min() < 300 + long / 2:
            continue
        way = np.radians(pick.normal(0, 14))
        reach = int(long / CELL) + 2
        if any((x - a) ** 2 + (y - b) ** 2 < (0.42 * (long + c)) ** 2 for a, b, c in dunes):
            continue
        window = np.s_[max(rows[at] - reach, 0) : rows[at] + reach, max(columns[at] - reach, 0) : columns[at] + reach]
        dx, dy = X[window] - x, Y[window] - y
        across, wind = dy * np.cos(way) - dx * np.sin(way), dx * np.cos(way) + dy * np.sin(way)
        side = np.clip(1 - (2 * across / long) ** 2, 0, 1)
        # The two ends of a dune run ahead of its middle.
        wind = (wind - (2 * across / long) ** 2 * long * 0.16) / (long * 0.3)
        up = np.where(wind < 0.35, smooth(np.clip((wind + 1) / 1.35, 0, 1)), smooth(np.clip((0.75 - wind) / 0.4, 0, 1)))
        free = np.clip((road[window] - 115) / 40, 0, 1)
        added[window] = np.maximum(added[window], high * up * side**0.7 * free)
        dunes.append((x, y, long))
        if len(dunes) == count:
            break
    return h + added


def edge(h, road, extra):
    """Level ground outside the ring road, and the OUTCROPS on it. They get lower toward their ends, with gullies in between, and
    what fell off them lies in a slope around them."""
    level = 1 + np.clip(extra["fine"] + extra["roll"] * 0.12, 0, 6)
    # The wind piled sand against the wall of the stands, in long banks.
    bank = np.clip(noise(420, 63) * 0.6 + noise(130, 64) * 0.4 + 0.35, 0, 1.6)
    level = level + 24 * bank * smooth((RAD - (R - 60 - 90 * bank)) / 130)
    crest, gully = noise(300, 61), noise(150, 62)
    rock, foot = np.zeros_like(h), np.zeros_like(h)
    for turned, long, deep, high in OUTCROPS:
        along = ((np.arctan2(Y, X) - np.radians(turned) + np.pi) % (2 * np.pi) - np.pi) * R
        share = np.clip(1 - (along / long) ** 2, 0, 1)
        reach = deep * share**0.45 * (0.86 + 0.2 * crest) + extra["flute"] * 1.2 - 26 * np.clip(gully - 0.7, 0, 1.2)
        inside = np.where(share > 0, reach - (R - RAD), -R)
        steps = 0.55 * smooth(inside / 34) + 0.45 * smooth((inside - 62) / 40)
        top = high * (0.5 + 0.5 * share) * (0.86 + 0.16 * crest) * (1 - 0.4 * smooth((gully - 0.7) / 0.5))
        rock, foot = np.maximum(rock, top * steps), np.maximum(foot, 14 * smooth((inside + 70) / 70))
    made = break_rock(level + (rock + foot) * smooth((road - WIDTH - 20) / 50))
    k = smooth((RAD - 2800) / 50)
    return h * (1 - k) + made * k


def main(giant, out):
    h, extra = build()
    lines = roads(extra["lowland"])
    h, road = carve(h, lines, HALF)
    h = buttes(h, road, extra)
    h, pads = lift_pads(h, lines)
    h = fins(h, road, extra, pads)
    h = around_giant(h, road, np.load(giant))
    h = soften(level_wrecks(level_sites(break_rock(h))), pads)
    h, earth = crashed(fill_under(h, np.load(giant)), road, np.load(giant))
    sites = np.array([(*MIDDLES[name], site_height(name, level)) for name, _, _, level, *_ in SITES], float)
    h = edge(drifts(h, road, pads, sites), road, extra)
    # Rock that is thinner than 40 studs in the game stands up like a blade.
    disc = np.hypot(*np.mgrid[-2:3, -2:3]) < 2.3
    h = np.minimum(h, nd.grey_opening(h, footprint=disc) + 1.5)
    marks = np.concatenate([np.c_[line[:, :2], np.full((len(line), 2), (i, i in SIDE_I))] for i, line in enumerate(lines)])
    h = arena_export.rutted(h, marks, pads, sites)
    gy, gx = np.gradient(h, CELL)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    np.savez_compressed(
        out,
        h=h.astype(np.float32),
        slope=slope.astype(np.float32),
        road=road.astype(np.float32),
        roads=marks,
        pads=pads,
        sites=sites,
        earth=earth,
    )
    print("heights", h[RAD < R].min(), "to", h[RAD < R].max())


if __name__ == "__main__":
    main(*sys.argv[1:3])
