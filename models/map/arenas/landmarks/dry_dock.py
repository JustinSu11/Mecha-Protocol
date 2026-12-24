"""A bulk freighter that ran dry and broke in two in a drained harbor: the bow half leans, the stern half stands upright
with the bridge castle, funnel and mast. Both holds are open at the break and through a hole in one side.

Real references: https://www.wikipedia.org/wiki/Shipbreaking
https://maritime-executive.com/article/aging-bulker-breaks-in-half-and-sinks-off-bandar-abbas
https://www.bahamasmaritime.com/wp-content/uploads/2020/10/BMA-Investigation-Report-Hull-failure-onboard-the-Setsuyo-Star.pdf
"""

import math
from wrecks import *
from mathutils import Vector, Matrix

B = 148.0  # half the beam
DECK = 230.0
LOW = -36.0
LEVELS = (LOW, -10, 16, 42, 66, 88, 104, 130, 156, 182, 206, DECK)
M = 1 / METER.to_scale()[0]  # meters in one stud

# The paints of cars and containers: no orange, which would add two meshes to a model that long.
FREIGHT = ("ochre", "red", "teal", "bone", "slate", "ochre")


def meters(x, y, z):
    """A frame at a place in studs, for the kit's people-sized parts, which take meters."""
    return move(x, y, z) @ METER


def flights(w, x, y, high, frame, level=8.0):
    """A zigzag stair tower, in meters: every flight one closed sloped beam 1.4 wide with its two rails."""
    here = frame @ move(x, y)
    for a in (-3.4, 3.4):
        for b in (-1.6, 1.6):
            w.rod("ochre", here @ Vector((a, b, 0)), here @ Vector((a, b, high + 1.2)), 0.8)
    count = max(1, round(high / level))
    for i in range(count):
        z0, z1, way = high * i / count, high * (i + 1) / count, 1 if i % 2 else -1
        p, q = Vector((-2.6 * way, 0.75 * way, z0)), Vector((2.6 * way, 0.75 * way, z1))
        w.bar("ochre", "steel", here @ p, here @ q, 0.6, 1.4)
        for s in (-0.7, 0.7):
            w.rod("bone", here @ (p + Vector((0, s, 1.1))), here @ (q + Vector((0, s, 1.1))), 0.12)
        w.box("slate", "steel", (1.6, 3.4, 0.2), here @ move(3.0 * way, 0, z1))


def line(w, paint, points, gap=40.0):
    """A railing 1.1 m high along points given in studs."""
    rail(w, paint, [Vector(p) * M for p in points], METER, gap, bars=1)


def pane(w, x, z, side, y=None, wide=1.4, high=2.0):
    """A window or porthole 2 studs high in a wall that faces -Y or +Y."""
    y = side * ((width(x, z) if y is None else y) + 0.35)
    q = [(x - wide / 2, y, z), (x + wide / 2, y, z), (x + wide / 2, y, z + high), (x - wide / 2, y, z + high)]
    w.face("slate", "machine", q if side < 0 else [q[1], q[0], q[3], q[2]])


def dock_foot(w):
    """What stands against the hull: containers, huts, cars, trucks, lamps, gangways and two stair towers."""
    rnd = w.random
    w.span = 14
    # the holes in the sides are ways through: nothing stands or hangs in front of them
    holed = lambda x, side: any(side == hs and h[0] - 20 < x < h[1] + 20 for h, hs in ((BOW_HOLE, -1), (AFT_HOLE, 1)))
    for side in (-1, 1):
        for x0, n in ((-590, 3), (-330, 2), (290, 2), (545, 2)):
            if side < 0 and x0 == -590 or side > 0 and x0 == 545:
                continue  # the holes in the sides stay open
            for i in range(n):
                x = x0 + i * 15
                y = side * (width(x, 2) + 3)
                for k in range(rnd.randint(1, 3)):
                    container(w, rnd.choice(FREIGHT), meters(x + rnd.uniform(-0.6, 0.6), y, 1.5 + 3 * k))
        for x in (-520, -262, 420, 648):
            if not holed(x, side):
                car(w, rnd.choice(FREIGHT), meters(x, side * (width(x, 2) + 6), 0) @ turn(rnd.uniform(-8, 8)))
        for x in range(-600, 700, 130):
            if abs(x) > 250 and not holed(x, side):
                lamp_at = meters(x, side * (width(x, 2) + 9), 0)
                w.bar("slate", "steel", lamp_at @ Vector((0, 0, -1)), lamp_at @ Vector((0, 0, 9)), 0.3)
                w.box("bone", "calm", (1.2, 0.8, 0.35), lamp_at @ move(0, 0, 9.1))
        # Painter's gangways along the hull, with a ladder to the ground.
        for x0, x1, z in ((-600, -300, 16), (300, 640, 16), (-560, -270, 66), (290, 600, 130)):
            if side == (-1 if x0 < 0 else 1):  # the side with the hole
                continue
            if side < 0 and z > 40 and x0 < 0 or side > 0 and z > 40 and x0 > 0:
                continue
            w.base = turn(-8, "X") if x0 < 0 else Matrix()  # the bow half leans
            xs = [x0 + (x1 - x0) * i / 5 for i in range(6)]
            out = [(x, side * (width(x, z) + 9), z) for x in xs]
            for a, b in zip(out, out[1:]):
                w.bar(
                    "slate", "steel", (a[0], a[1] - side * 2.5, z - 0.4), (b[0], b[1] - side * 2.5, z - 0.4), 4.5, 0.6
                )
            line(w, "ochre", out, 9)
            for dy in (-0.4, 0.4):
                w.rod("ochre", (x0 + 2 + dy, out[0][1], 0), (x0 + 2 + dy, out[0][1], z), 0.16)
            w.base = Matrix()
    hut(w, "bone", meters(316, -(B + 7), 0), 2)
    hut(w, "ochre", meters(-430, B + 7, 0) @ turn(180), 2)
    for x, y, t in ((-300, -(B + 12), 3), (330, B + 14, 182)):  # trucks of 14 studs
        f = meters(x, y, 0) @ turn(t)
        w.box("teal", "calm", (2.4, 2.3, 2.4), f @ move(4.6, 0, 1.9), (0.85, 0.92))
        w.box("slate", "machine", (2.1, 2.34, 0.8), f @ move(4.7, 0, 2.5), (0.9, 0.96))
        w.box(rnd.choice(FREIGHT), "corrugated", (8.6, 2.4, 2.5), f @ move(-1.3, 0, 2.3))
        for dx in (-4.6, -2.6, 4.6):
            w.box("slate", "machine", (1.0, 2.5, 1.0), f @ move(dx, 0, 0.5), bare="b")
    for x, side in ((-272, -1), (270, -1)):
        y = side * (width(x, 40) + 8)
        w.base = turn(-8, "X") if x < 0 else Matrix()
        flights(w, x * M, y * M, (DECK + 4) * M, METER)
        w.base = Matrix()


BOW_HOLD, BOW_HOLE = -636, (-560, -384)
AFT_HOLD, AFT_HOLE = 600, (356, 534)


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def top(x):
    """The height of the deck: the forecastle rises to the stem."""
    t = clamp((-672 - x) / 150)
    return DECK + 70 * t * t * (3 - 2 * t)


def level(l, x):
    return l if l <= 130 else 130 + (l - 130) * (top(x) - 130) / (DECK - 130)


def stem(z):
    return -794 - 56 * clamp(z / 300) ** 1.2


def aft(z):
    """Where the hull ends at the stern: the counter overhangs the propeller."""
    return 704 + clamp(z, 0, 146)


def width(x, z):
    w = B * (1 - 0.06 * clamp((30 - z) / 66) ** 2)
    if x < -620:
        f = clamp((x - stem(z)) / (-620 - stem(z)))
        w *= f ** (0.86 - 0.42 * clamp(z / 280))
        w = max(w, 2.0)
    if x > 650:
        f = clamp((x - 650) / max(1.0, aft(z) - 650))
        end = 0.1 + 0.52 * clamp(z / 170)
        w *= end + (1 - end) * math.sqrt(max(0.0, 1 - f**2.6))
    return w


def paint_at(l):
    return ("red", "shell") if l < 88 else (("bone", "plain") if l < 104 else ("teal", "shell"))


def half(w, bow):
    """The skin, ribs, deck and solid shapes of one half."""
    rnd = w.random
    hole = BOW_HOLE if bow else AFT_HOLE
    hole_side = -1 if bow else 1
    brk = -234 if bow else 234
    out = -1 if bow else 1  # from the break into the hull, along x
    # Every row of plates ends somewhere else at the break.
    ragged = [
        brk + out * o
        for o in (
            (4, 16, 2, 34, 18, 46, 36, 74, 52, 96, 76, 108) if bow else (10, 2, 30, 14, 58, 40, 92, 70, 34, 56, 8, 26)
        )
    ]
    low_end, high_end = (brk + out * 16, brk + out * 66) if bow else (brk + out * 20, brk + out * 46)

    def columns(j):
        z = LEVELS[j]
        if bow:
            fore = [
                stem(level(z, -840)) + s * (-636 - stem(level(z, -840)))
                for s in (0, 0.035, 0.09, 0.17, 0.28, 0.42, 0.58, 0.77)
            ]
            return (
                fore
                + [
                    min(x, ragged[j])
                    for x in (-636, -610, -585, -560, -532, -502, -472, -442, -414, -384, -356, -326, -298, -272)
                ]
                + [ragged[j]]
            )
        e = aft(z)
        return (
            [ragged[j]]
            + [max(x, ragged[j]) for x in (272, 298, 327, 356, 386, 416, 446, 476, 506, 534, 567, 600, 630, 660, 690)]
            + [690 + (e - 690) * s for s in (0.3, 0.55, 0.76, 0.9, 1.0)]
        )

    cols = [columns(j) for j in range(len(LEVELS))]
    count = len(cols[0])
    for side in (-1, 1):

        def point(i, j):
            x = cols[j][i]
            z = level(LEVELS[j], x)
            return Vector((x, side * width(x, z), z))

        order = range(count) if side < 0 else range(count - 1, -1, -1)
        order = list(order)
        for first, last in ((0, 5), (5, 6), (6, 11)):
            paint, kind = paint_at(LEVELS[first])
            grid = [[point(i, j) for j in range(first, last + 1)] for i in order]

            def keep(i, j, first=first, grid=grid):
                xc = (grid[i][j].x + grid[i + 1][j].x) / 2
                zc = (grid[i][j].z + grid[i][j + 1].z) / 2
                if abs(grid[i + 1][j].x - grid[i][j].x) + abs(grid[i + 1][j + 1].x - grid[i][j + 1].x) < 1:
                    return False
                if side == hole_side and hole[0] < xc < hole[1]:
                    high = 182
                    if (xc < hole[0] + 28 or xc > hole[1] - 28) and zc > 150:
                        return True
                    if hole[0] + 60 < xc < hole[0] + 100:
                        high = 206
                    elif hole[0] + 120 < xc < hole[0] + 150:
                        high = 206
                    return zc > high
                return True

            w.surface(paint, kind, grid, (2, 2), keep, "steel")
    # The stern is closed by a transom, and the stem by a heavy bar.
    if not bow:
        for a, b in zip(LEVELS[1:], LEVELS[2:]):
            xa, xb = aft(a), aft(b)
            wa, wb = width(xa, a), width(xb, b)
            paint, kind = paint_at(a)
            w.face(paint, kind, [(xa, -wa, a), (xa, wa, a), (xb, wb, b), (xb, -wb, b)])
            w.bar(paint, "steel", (xa + 1, -wa, a), (xa + 1, wa, a), 6, cut=1.2)
    else:
        for a, b in zip((-20, 16, 66, 130, 182, 240), (16, 66, 130, 182, 240, 300)):
            paint = paint_at(min(a, 200))[0]
            w.bar(paint, "steel", (stem(a) - 1, 0, a), (stem(b) - 1, 0, b + 2), 16, 12, cut=2)

    # Deck plates, torn at the break.
    xs = cols[len(LEVELS) - 1]  # the same places as the top of the skin
    across = (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)
    tear = (-6, 34, -18, 12, -30, 22, -10) if bow else (8, 30, -12, 44, -4, 26, -16)
    grid = []
    for x in xs:
        row = []
        for k, a in enumerate(across):
            xx = x
            if (bow and x == xs[-1]) or (not bow and x == xs[0]):
                xx = x - out * -tear[k]
            z = top(xx)
            row.append(Vector((xx, a * width(xx, z), z + (1 - a * a) * 4)))
        grid.append(row)
    w.surface("red", "shell", grid, (2, 2), None, "steel")

    # Cap rail, strakes and stanchions.
    for side in (-1, 1):
        j_top = len(LEVELS) - 1
        xt = cols[j_top]
        for x0, x1 in zip(xt, xt[1:]):
            p = Vector((x0, side * (width(x0, top(x0)) + 1), top(x0)))
            q = Vector((x1, side * (width(x1, top(x1)) + 1), top(x1)))
            w.bar("bone", "plain", p, q, 3, 6)
        line(w, "bone", [(x, side * (width(x, top(x)) + 1), top(x) + 1.5) for x in xt[:-1:2] + xt[-1:]], 30)
        for x in range(int(min(xt)) + 20, int(max(xt)) - 10, 14):
            for z in (96, 154, 214):
                if not (side == hole_side and hole[0] - 6 < x < hole[1] + 6) and (x - brk) * out > 80:
                    y = side * (width(x, z) + 0.45)
                    q = [(x - 3, y, z - 0.6), (x + 3, y, z - 0.6), (x + 3, y, z + 2.6), (x - 3, y, z + 2.6)]
                    w.face("bone", "calm", q if side < 0 else [q[1], q[0], q[3], q[2]])
                    pane(w, x, z, side, width(x, z) + 0.7, 3.6)
        for x0, x1 in zip(xt, xt[1:]):
            z0, z1 = top(x0) - 9, top(x1) - 9
            w.bar("bone", "plain", (x0, side * (width(x0, z0) + 1), z0), (x1, side * (width(x1, z1) + 1), z1), 4, 15)
        for j in (3, 6, 8):
            for x0, x1 in zip(cols[j], cols[j][1:]):
                z0, z1 = level(LEVELS[j], x0), level(LEVELS[j], x1)
                if side == hole_side and hole[0] - 8 < (x0 + x1) / 2 < hole[1] + 8 and LEVELS[j] < 182:
                    continue
                paint = "bone" if j in (5, 6) else paint_at(LEVELS[j])[0]
                w.bar(
                    paint,
                    "plain",
                    (x0, side * (width(x0, z0) + 1.5), z0),
                    (x1, side * (width(x1, z1) + 1.5), z1),
                    6 if j in (3, 8) else 3.6,
                    cut=0.0,
                )

    # Raised plates in three strakes, each at its own depth, so the long sides are layered.
    lo, hi = (-624, -250) if bow else (250, 645)
    for side in (-1, 1):
        for n, (z, tall) in enumerate(((31, 46), (128, 40), (186, 44))):
            x = lo + n * 17
            while x < hi - 40:
                long_ = min(rnd.choice((44, 58, 76)), hi - x)
                mid = x + long_ / 2
                cut_out = side == hole_side and hole[0] - long_ / 2 - 4 < mid < hole[1] + long_ / 2 + 4
                row = min(range(len(LEVELS)), key=lambda k: abs(LEVELS[k] - z))
                cut_out = cut_out or (x + long_ - ragged[row]) * out < long_ or (x - ragged[row]) * out < 0
                if rnd.random() < 0.72 and not cut_out:
                    paint = paint_at(z)[0]
                    deep = rnd.choice((5, 8))
                    w.box(
                        paint,
                        rnd.choice(("calm", "split", "patched")),
                        (long_ - 5, deep, tall),
                        move(mid, side * (width(mid, z) + deep / 2), z),
                        (0.96, 1),
                        cut=1.8 if z < 60 else 0.0,
                        sides="plain",
                    )
                x += long_ + rnd.choice((0, 0, 18))
        # Pilasters every so often, from the ground to the rail.
        for x in (-618, -366, -296) if bow else (300, 566, 622):
            if side == hole_side and hole[0] - 14 < x < hole[1] + 14:
                continue
            w.box("red", "plain", (13, 12, 100), move(x, side * (width(x, 40) + 4), 36), cut=1.6)
            w.box("teal", "plain", (13, 12, 124), move(x, side * (width(x, 160) + 4), 166), cut=1.6)

    # Frames and deck beams inside the hold, and the topside tanks of a bulk carrier.
    frames = range(-600, -250, 52) if bow else range(262, 600, 52)
    for x in frames:
        for side in (-1, 1):
            if not (side == hole_side and hole[0] - 6 < x < hole[1] + 6):
                w.box("red", "steel", (7, 12, 210), move(x, side * (B - 8), 85), cut=0.0)
                w.box("red", "plain", (16, 4, 210), move(x, side * (B - 15), 85), cut=0.0)
            else:
                w.bar("red", "rust", (x, side * (B - 7), 222), (x + rnd.uniform(-8, 8), side * (B + 6), 190), 8, cut=1)
        w.box("red", "steel", (8, 2 * B - 8, 13), move(x, 0, 220), cut=0.0)
    a, b = (-636, high_end + out * 6) if bow else (high_end, 600)
    for side in (-1, 1):
        parts = [(a, b)] if side != hole_side else [(a, hole[0]), (hole[1], b)]
        for x0, x1 in parts:
            steps = max(1, round((x1 - x0) / 90))
            for i in range(steps):
                u, v = x0 + (x1 - x0) * i / steps, x0 + (x1 - x0) * (i + 1) / steps
                q = [(u, side * (B - 4), 174), (v, side * (B - 4), 174), (v, side * 94, 220), (u, side * 94, 220)]
                if side > 0:
                    q = [q[1], q[0], q[3], q[2]]
                w.face("teal", "patched", q)
                w.face("teal", "old", [q[1], q[0], q[3], q[2]])
                w.bar("red", "steel", q[0], q[1], 7)
    # The torn end: frame rings, stringers that stick out, bent plates and hanging beams.
    xe = low_end + out * 8
    for side in (-1, 1):
        w.box("red", "plain", (12, 18, 150), move(xe, side * (B - 9), 40), (0.8, 0.8), cut=2)
        w.bar("red", "rust", (xe, side * (B - 9), 112), (xe - out * 22, side * (B - 4), 168), 10, cut=1)
        for z, long_ in ((24, 30), (70, 18), (118, 42), (168, 24), (226, 48)):
            tip = Vector((xe - out * (long_ - 14), side * (B - 2 + rnd.uniform(-2, 9)), z + rnd.uniform(-14, 10)))
            w.bar(paint_at(z)[0], "steel", (xe + out * 10, side * (B - 6), z), tip, 8, 6)
        for z, row in ((58, 4), (130, 7), (205, 10)):
            w.box(
                paint_at(z)[0],
                "plain",
                (30, 3, 24),
                move(ragged[row] - out * 6, side * (B + 7), z)
                @ turn(out * side * rnd.uniform(18, 30))
                @ turn(rnd.uniform(-20, 20), "Y"),
                (0.4, 1),
                (rnd.uniform(-9, 9), 0),
                cut=0.8,
            )
    for side in (-1, 1):
        w.box("red", "steel", (9, 14, 232), move(brk + out * 62, side * (B - 7), 96), cut=1.4)
    w.box("red", "steel", (9, 2 * B - 6, 12), move(brk + out * 62, 0, 221), cut=1.4)
    w.box("red", "plain", (14, 2 * B - 6, 18), move(high_end + out * 12, 0, 219), cut=2)
    w.box("ochre", "hazard", (15, 2 * B - 8, 5), move(high_end + out * 12, 0, 219))
    w.box("bone", "plain", (16, 2 * B - 30, 4), move(high_end + out * 12, 0, 208), cut=0.8)
    for y in (-105, -55, 5, 62, 112):
        tip = (brk - out * rnd.uniform(4, 30), y + rnd.uniform(-14, 14), rnd.uniform(188, 236))
        tip = (tip[0] - brk + high_end + out * 8, tip[1], tip[2])
        w.bar("red", "rust", (high_end + out * 12, y, 222), tip, 7, cut=0.8)
        w.bar("red", "rust", tip, (tip[0] - out * 6, tip[1] + 3, tip[2] - rnd.uniform(14, 34)), 2.4)
    # What is left of the bulkhead hangs from the top.
    for k, y in enumerate((-112, -76, -40, 46, 82, 116)):
        tall = (58, 36, 22, 30, 24, 52)[k]
        w.box(
            "teal",
            "ribbed",
            (7, 34, tall),
            move(high_end + out * 8, y, 222 - tall / 2),
            (1, 0.45 + 0.1 * (k % 3)),
            (0, rnd.uniform(-7, 7)),
            cut=1,
        )

    # The bulkhead at the end of the hold, with its stiffeners.
    xb = BOW_HOLD if bow else AFT_HOLD
    w.box("teal", "ribbed", (10, 2 * B - 10, 260), move(xb, 0, 98), cut=1)
    for y in (-105, -52, 0, 52, 105):
        w.box("red", "steel", (8, 9, 214), move(xb - out * 8, y, 104), cut=0.0)
    for z in (62, 150):
        w.box("red", "plain", (7, 2 * B - 24, 8), move(xb - out * 11, 0, z), cut=0.0)
    w.block((14, 2 * B, 266), move(xb, 0, 98))

    # Solid shapes: the sides, the deck and the lintel over the hole. The hold stays open.
    for z0, z1, end in ((-36, 104, low_end), (104, 230, high_end)):
        lo, hi = sorted((xb, end))
        for side in (-1, 1):
            parts = [(lo, hi)] if side != hole_side else [(lo, hole[0]), (hole[1], hi)]
            for x0, x1 in parts:
                w.block((x1 - x0, 18, z1 - z0), move((x0 + x1) / 2, side * (B - 5), (z0 + z1) / 2))
    w.block((hole[1] - hole[0], 18, 48), move((hole[0] + hole[1]) / 2, hole_side * (B - 5), 206))
    lo, hi = sorted((xb, high_end))
    w.block((hi - lo, 2 * B, 16), move((lo + hi) / 2, 0, 227))


def torn_hole(w, x0, x1, side):
    """Peeled plates and a bent girder around the hole in a side."""
    rnd = w.random
    y = side * (B + 2)
    for k, x in enumerate(range(x0 + 18, x1 - 10, 29)):
        deep = rnd.uniform(18, 34)
        w.box(
            paint_at(160)[0],
            "rust",
            (25, 4, deep),
            move(x, y + side * deep * 0.3, 185 - deep * 0.25)
            @ turn(side * rnd.uniform(30, 55), "X")
            @ turn(180 + rnd.uniform(-14, 14), "Y"),
            (0.35, 1),
            (rnd.uniform(-7, 7), 0),
            cut=1,
        )
    for x, s in ((x0, -1), (x1, 1)):
        w.box("bone", "plain", (11, 13, 188), move(x + s * 5, side * (B + 2), 78), cut=1.8)
        for z, deep in ((34, 22), (96, 30), (146, 18)):
            w.box(
                paint_at(z)[0],
                "rust",
                (deep, 4, 34),
                move(x + s * 2, side * (B + 8), z) @ turn(s * side * 38),
                (1, 1),
                (-s * 8, 0),
                cut=1,
            )
    w.bar("red", "rust", (x0 - 4, side * (B + 5), 184), (x0 + 74, side * (B + 9), 172), 9, cut=1.4)
    w.bar("red", "rust", (x0 + 74, side * (B + 9), 172), (x0 + 96, side * (B + 20), 154), 9, cut=1.4)


def hatch(w, x, long_, z=DECK + 4, shift=0.0, tilt=0.0):
    """A hatch: coaming with stays, and two folding covers with ribs."""
    w.trim = 0.0
    w.box("ochre", "plain", (long_, 196, 16), move(x, 0, z + 8), (0.98, 0.99), cut=1.6, sides="plain")
    for side in (-1, 1):
        line(w, "bone", [(x - long_ / 2 - 5, side * 108, z), (x + long_ / 2 + 5, side * 108, z)], 40)
    for i in range(4):
        for side in (-1, 1):
            w.box(
                "teal",
                "steel",
                (8, 14, 20),
                move(x + (i - 1.5) * long_ / 4.2, side * 102, z + 9),
                (1, 0.4),
                (0, -side * 4),
                cut=0.0,
            )
    for n, side in enumerate((-1, 1)):
        frame = move(x + shift * n, side * 49, z + 22) @ turn(tilt * side, "X") @ turn(shift * n * 0.25)
        w.box("ochre", "ribbed", (long_ - 6, 95, 13), frame, (0.96, 0.95), cut=2, sides="plain")
        for i in (-1, 0, 1):
            w.box("ochre", "plain", (9, 88, 7), frame @ move(i * long_ * 0.31, 0, 9), (0.8, 0.96), cut=0.0)
    w.block((long_, 196, 36), move(x, 0, z + 17))


def crane(w, x, y, jib_to, z=DECK + 4):
    """A deck crane: a pedestal, a turning house and a jib on a ram."""
    w.trim = 0.0
    w.tube("ochre", "armor", [(27, z), (21, z + 12), (20, z + 60), (26, z + 68)], move(x, y), 6, 4)
    for h in (z + 4, z + 36, z + 66):
        w.tube("ochre", "steel", [(21, h - 4), (29, h - 2), (29, h + 2), (21, h + 4)], move(x, y), 6, 4)
    face = math.degrees(math.atan2(jib_to[1] - y, jib_to[0] - x))
    house = move(x, y, z + 92) @ turn(face)
    w.box("ochre", "shell", (66, 48, 44), house @ move(-6), (0.82, 0.86), cut=2.4)
    w.box("bone", "plain", (10, 8, 7), house @ move(31, 22, -4))
    w.box("slate", "machine", (10.4, 8.4, 2.2), house @ move(31, 22, -3))
    w.box("ochre", "plain", (16, 14, 1), house @ move(30, 23, -8))
    for dz in (-10, 2, 12):
        for i in range(6):
            w.box("slate", "machine", (2.2, 0.4, 2), house @ move(-28 + i * 9, -22.5 + 0.02 * dz, dz), bare="tb")
    for h in (z + 38, z + 69):
        w.tube("slate", "steel", [(20, h - 1), (33, h - 1), (33, h)], move(x, y), 6, 2)
        line(
            w,
            "bone",
            [(x + math.cos(i * math.pi / 6) * 32, y + math.sin(i * math.pi / 6) * 32, h) for i in range(13)],
            40,
        )
    for dx in (-0.4, 0.4):
        w.rod("bone", (x + dx, y - 28, z), (x + dx, y - 28, z + 69), 0.16)
    line(
        w,
        "bone",
        [
            tuple(house @ Vector(p))
            for p in ((-36, -22, 22), (22, -22, 22), (22, 22, 22), (-36, 22, 22), (-36, -22, 22))
        ],
        40,
    )
    w.box("ochre", "plain", (20, 50, 14), house @ move(-38, 0, 24), (0.8, 0.9), cut=1.4)
    w.truss("ochre", (x, y, z + 108), jib_to, 17, 34, 3.6)
    foot = house @ Vector((28, 0, -14))
    mid = Vector((x, y, z + 108)).lerp(Vector(jib_to), 0.34)
    w.bar("bone", "plain", foot, foot.lerp(mid, 0.55), 11, cut=1.2)
    w.bar("bone", "plain", foot.lerp(mid, 0.5), mid, 6, cut=0.8)
    mast = house @ Vector((-20, 0, 66))
    w.bar("ochre", "steel", house @ Vector((-20, 0, 20)), mast, 8, cut=1)
    w.bar("ochre", "steel", mast, jib_to, 2.2)
    w.box("ochre", "steel", (20, 24, 16), move(*jib_to) @ turn(face), (0.7, 0.8), cut=1.4)
    w.block((62, 62, 118), move(x, y, z + 59), "Cylinder")


def anchor(w, frame):
    w.bar("red", "rust", frame @ Vector((0, 0, 0)), frame @ Vector((0, 0, 82)), 13, cut=2)
    w.bar("red", "rust", frame @ Vector((-28, 0, 68)), frame @ Vector((28, 0, 68)), 8, cut=1.4)
    for s in (-1, 1):
        p, q = Vector((s * 26, 0, 8)), Vector((s * 42, 0, 34))
        w.bar("red", "rust", frame @ Vector((0, 0, 0)), frame @ p, 13, cut=2)
        w.bar("red", "rust", frame @ p, frame @ q, 10, cut=1.6)
        w.box("red", "steel", (20, 7, 24), frame @ move(s * 42, 0, 40), (0.15, 0.8), (-s * 3, 0), cut=1.2)
    w.tube("red", "steel", [(8, -4), (13, -3), (13, 3), (8, 4)], frame @ move(0, 0, 88) @ turn(90, "X"), 4, 4)


def chain(w, points, size=15):
    total = 0
    for p, q in zip(points, points[1:]):
        p, q = Vector(p), Vector(q)
        n = max(1, round((q - p).length / (size * 0.85)))
        for i in range(n):
            flat_ = (total + i) % 2
            w.box(
                "red",
                "rust",
                (size * 0.62 if flat_ else 3.6, 3.6 if flat_ else size * 0.62, size * 1.1),
                along(p.lerp(q, i / n), q) @ move(0, 0, size * 0.45),
                (0.8, 0.8),
                cut=0.0,
            )
        total += n


def bow_half(w):
    lean = turn(-8, "X")
    w.base = lean
    w.span = 56
    half(w, True)
    torn_hole(w, *BOW_HOLE, -1)
    hatch(w, -368, 68)
    hatch(w, -505, 100, shift=14, tilt=4)
    crane(w, -440, 52, (-618, 30, 336))
    w.trim = 1.0
    # A second crane broke off its pedestal: only the stump is left, and torn deck around it.
    w.tube(
        "ochre",
        "rust",
        [(26, DECK), (20, DECK + 12), (21, DECK + 40)],
        move(-600, -60),
        6,
        4,
        keep=lambda a, j: not (j == 1 and a < 3),
    )
    for i in range(6):
        a = i * 1.05
        w.box(
            "ochre",
            "rust",
            (4, 17, 22),
            move(-600 + math.cos(a) * 20, -60 + math.sin(a) * 20, DECK + 46) @ turn(math.degrees(a)) @ turn(22, "Y"),
            (1, 0.3),
            cut=0.6,
        )
    w.block((48, 48, 50), move(-600, -60, DECK + 25), "Cylinder")

    # The forecastle: a break bulkhead, windlasses, bitts, a foremast and portholes.
    w.box("bone", "armor", (14, 2 * width(-688, 240) - 10, 34), move(-684, 0, 250), (0.9, 0.97), cut=2, sides="plain")
    for side in (-1, 1):
        drum = move(-742, side * 34, top(-742) + 3) @ turn(90, "X")
        w.tube("teal", "machine", [(2, -4), (3, -3), (1.6, -2), (1.6, 2), (3, 3), (2, 4)], drum, 5, 3, caps="steel")
        for x in (-790, -753, -716, -690, -665):
            z = top(x)
            y = side * (width(x, z) - 9)
            for dx in (-1.6, 1.6):
                w.tube("teal", "steel", [(0.7, z), (0.7, z + 1.4), (1.1, z + 1.8)], move(x + dx, y), 4, 2)
        for x in range(-785, -690, 9):
            for dz in (-62, -44, -26):
                pane(w, x, top(x) + dz, side)
        # Hawse pipes, with a heavy collar.
        x, z = -786, 196
        y = side * (width(x, z) + 2)
        slope = math.degrees(math.atan2(width(x + 16, z) - width(x - 16, z), 32))
        hawse = move(x, y, z) @ turn(side * slope) @ turn(-90 * side, "X")
        w.tube("bone", "steel", [(20, -8), (24, -2), (23, 5), (13, 9), (11, 2)], hawse, 6, 4)
        w.tube("teal", "machine", [(12, 1), (12, 2)], hawse, 6, 4, caps="machine")
        # Draft marks down the stem.
        for k in range(5):
            z = 20 + k * 24
            w.box("bone", "steel", (3, 1, 1.6), move(-752, side * (width(-752, z) + 0.5), z), cut=0.0)
    w.truss("bone", (-800, 0, top(-800)), (-800, 0, 420), 15, 24, 3)
    w.bar("bone", "plain", (-800, -44, 385), (-800, 44, 385), 5, cut=0.8)
    w.box("ochre", "plain", (5, 5, 4), move(-800, 0, 422), (0.6, 0.6), cut=1.2)
    for y in (-42, 42):
        w.bar("bone", "plain", (-800, y, 385), (-726, y * 1.8, top(-726)), 1.6)
    w.block((18, 18, 135), move(-800, 0, 360))

    # Solid bow ahead of the hold.
    for x0, x1 in ((-694, -640), (-742, -694), (-786, -742), (-804, -786)):
        mid = (x0 + x1) / 2
        wide = 2 * width(mid, 110)
        high = top(mid) + 26
        w.block((x1 - x0, wide, high), move(mid, 0, high / 2 - 34))

    # The anchor that still hangs.
    y = width(-784, 150) + 17
    anchor(
        w,
        move(-778, y - 9, 150)
        @ turn(math.degrees(math.atan2(width(-760, 150) - width(-800, 150), 40)))
        @ Matrix.Scale(0.4, 4),
    )
    w.base = Matrix()
    # The other one lies on the ground under its chain.
    hawse = lean @ Vector((-788, -(width(-786, 196) + 8), 194))
    chain(w, [hawse, (-802, -124, 92), (-806, -138, 14), (-770, -168, 4), (-722, -172, 4)], 7.5)
    anchor(w, move(-722, -170, 7) @ turn(-92) @ turn(83, "Y") @ Matrix.Scale(0.45, 4))
    w.block((96, 80, 22), move(-680, -170, 6))


def lifeboats(w, side):
    """Boats of 11 meters in their davits, four on each of two boat decks."""
    for z in (DECK + 50, DECK + 90):
        wide = 125 if z < DECK + 60 else 113
        y = side * (wide + 19)
        w.box("bone", "plain", (92, 24, 1.2), move(700, side * (wide + 11), z))
        line(w, "bone", [(654, side * (wide + 23), z + 0.6), (746, side * (wide + 23), z + 0.6)], 40)
        for k in range(4):
            x = 667 + k * 22
            boat = move(x, y, z + 5) @ turn(90, "Y")
            w.tube("ochre", "plain", [(0.3, -7), (1.7, -5), (2.1, 0), (1.7, 5), (0.3, 7)], boat, 4, 2)
            w.box("bone", "plain", (6, 2.6, 1.2), move(x, y, z + 7.2), (0.8, 0.7))
            for dx in (-5, 5):
                w.rod("slate", (x + dx, y - side * 4, z), (x + dx, y - side * 3, z + 9), 0.5)
                w.rod("slate", (x + dx, y - side * 3, z + 9), (x + dx, y, z + 9), 0.4)


def castle(w):
    w.trim = 0.0
    z = DECK + 4
    tiers = ((684, 118, 250, 48), (680, 106, 226, 46), (676, 96, 204, 42))
    for n, (x, long_, wide, tall) in enumerate(tiers):
        w.box("bone", "calm", (long_, wide, tall), move(x, 0, z + tall / 2), (0.97, 0.98), cut=2, sides="plain")
        w.box("bone", "plain", (long_ + 18, wide + 20, 5), move(x - 2, 0, z + tall), cut=1)
        floor = tall / 10
        for k in range(10):
            zz = z + k * floor + 1.4
            for side in (-1, 1):
                for i in range(int((long_ - 12) // 7)):
                    pane(w, x - long_ / 2 + 9 + i * 7, zz, side, wide / 2 * (1 - 0.02 * (zz - z) / tall), 2.6)
            for face, hx in ((-1, x - long_ / 2), (1, x + long_ / 2)):
                for i in range(int((wide - 16) // 8)):
                    y = -wide / 2 + 10 + i * 8
                    xx = hx - face * long_ * 0.015 * (zz - z) / tall + face * 0.35
                    q = [(xx, y, zz), (xx, y + 3, zz), (xx, y + 3, zz + 2), (xx, y, zz + 2)]
                    w.face("slate", "machine", q if face > 0 else q[::-1])
        for k in (0, 1, 2):
            zz = z + tall * k / 3
            hx, hy = long_ / 2 + 6, wide / 2 + 6
            if k:
                w.box("bone", "plain", (long_ + 12, wide + 12, 1), move(x - 2, 0, zz))
            else:
                hx, hy = long_ / 2 + 8, wide / 2 + 9
            line(
                w,
                "bone",
                [
                    (x - 2 - hx, -hy, zz + 0.5),
                    (x - 2 + hx, -hy, zz + 0.5),
                    (x - 2 + hx, hy, zz + 0.5),
                    (x - 2 - hx, hy, zz + 0.5),
                    (x - 2 - hx, -hy, zz + 0.5),
                ],
                40,
            )
        for side in (-1, 1):
            door(w, meters(x - long_ / 2 - 0.3, side * 30, z) @ turn(180), "ochre")
        w.block((long_, wide, tall + 4), move(x, 0, z + tall / 2))
        z += tall
    # The bridge: a glass band that leans out, wings over both sides and a roof.
    w.box("bone", "plain", (80, 214, 10), move(668, 0, z + 7), cut=1.6)
    w.box("bone", "calm", (70, 206, 24), move(668, 0, z + 24), (1.08, 1.02), cut=0.0)
    for k in range(4):
        zz = z + 14.5 + k * 5.4
        lean = (zz - z - 12) / 24
        x0, hw = 632.6 - 2.8 * lean, 103 * (1 + 0.02 * lean)
        for i in range(24 if k < 3 else 1):
            y, ww = (-hw + 4 + i * (2 * hw - 8) / 24, 4.5) if k < 3 else (-hw + 3, 2 * hw - 6)
            w.face(
                "slate",
                "machine",
                [(x0, y + ww, zz), (x0, y, zz), (x0 - 0.3, y, zz + 2.4), (x0 - 0.3, y + ww, zz + 2.4)],
            )
        for side in (-1, 1):
            for i in range(9):
                pane(w, 640 + i * 7, zz, side, hw + 0.4, 3, 2.2)
    for side in (-1, 1):
        w.box("bone", "shell", (38, 44, 9), move(660, side * 128, z + 6), cut=1.4)
        w.box("teal", "plain", (44, 4, 3), move(660, side * 150, z + 12), cut=0.0)
        line(
            w,
            "bone",
            [
                (640, side * 106, z + 11),
                (640, side * 150, z + 11),
                (680, side * 150, z + 11),
                (680, side * 106, z + 11),
            ],
            40,
        )
        w.bar("teal", "steel", (660, side * 144, z + 2), (668, side * 102, z - 34), 8, cut=1)
        w.block((44, 48, 30), move(660, side * 129, z + 14))
    w.box("bone", "shell", (96, 232, 12), move(670, 0, z + 43), (0.9, 0.94), cut=2.4)
    line(
        w,
        "bone",
        [(627, -108, z + 49), (713, -108, z + 49), (713, 108, z + 49), (627, 108, z + 49), (627, -108, z + 49)],
        40,
    )
    w.box("teal", "plain", (48, 90, 12), move(682, 0, z + 54), (0.8, 0.85), cut=1.4)
    w.block((92, 224, 50), move(670, 0, z + 25))
    roof = z + 49
    # Mast with yards, a radar bar and lamps.
    w.truss("bone", (668, 0, roof), (668, 0, 505), 16, 22, 1.8)
    for h, half_ in ((roof + 40, 66), (492, 40)):
        w.bar("bone", "plain", (668, -half_, h), (668, half_, h), 5, cut=0.8)
        for y in (-half_, half_):
            w.box("ochre", "plain", (3, 3, 4), move(668, y, h + 4), (0.6, 0.6), cut=0.8)
            w.bar("bone", "plain", (668, y, h), (710, y * 0.9, roof), 1.4)
    w.box("teal", "steel", (34, 34, 5), move(652, 0, roof + 58), cut=0.8)
    w.box("ochre", "plain", (6, 60, 4), move(646, 0, roof + 68) @ turn(24), (0.7, 0.96), cut=1)
    w.box("bone", "plain", (26, 26, 10), move(668, 0, 508), (0.5, 0.5), cut=1.2)
    w.bar("bone", "plain", (668, 0, 505), (668, 0, 520), 3.5)
    w.block((24, 24, 520 - roof), move(668, 0, (520 + roof) / 2))
    for side in (-1, 1):
        lifeboats(w, side)
        w.block((80, 36, 34), move(700, side * 150, DECK + 68))
    # Zigzag stair towers up the after side of the castle.
    flights(w, 750 * M, -80 * M, 134 * M, meters(0, 0, DECK + 4), 5.0)
    # The funnel, raked aft.
    funnel = move(778, 0, DECK) @ turn(6, "Y")
    w.box("bone", "calm", (66, 104, 34), move(778, 0, DECK + 18), (0.82, 0.85), cut=2)
    for side in (-1, 1):
        for i in range(7):
            for k in range(3):
                pane(w, 756 + i * 7, DECK + 6 + k * 9, side, 52 - (6 + k * 9) * 0.2, 3)
    for h, r in ((126, 40), (182, 42)):
        ring = [
            tuple(funnel @ Vector((math.cos(i * math.pi / 8) * r, math.sin(i * math.pi / 8) * r * 1.3, h)))
            for i in range(17)
        ]
        line(w, "bone", ring, 9)
    for dy in (-0.4, 0.4):
        w.rod("bone", funnel @ Vector((-36, dy, 34)), funnel @ Vector((-34, dy, 182)), 0.16)
    oval = funnel @ Matrix.Scale(1.3, 4, Y)
    w.tube("red", "armor", [(34, 30), (32, 80), (31, 126)], oval, 8, 2)
    w.tube("bone", "plain", [(31, 126), (30.5, 150)], oval, 8, 2)
    w.tube("teal", "machine", [(30.5, 150), (30, 180)], oval, 8, 2)
    w.tube("teal", "steel", [(30, 180), (34, 182), (34, 189), (24, 189), (22, 165)], oval, 8, 2)
    for h in (34, 82, 126, 150):
        w.tube(
            "ochre" if h == 126 else "teal", "steel", [(31, h - 5), (36, h - 3), (36, h + 3), (31, h + 5)], oval, 8, 2
        )
    for y in (-11, 11):
        w.pipe("teal", "steel", funnel @ Vector((0, y, 165)), funnel @ Vector((5, y, 212)), 7, 2, 4, flange=30)
    w.pipe("red", "plain", (818, -50, DECK), (822, -46, DECK + 130), 6, 2, 4, flange=40)
    w.block((70, 90, 190), move(788, 0, DECK + 95))


def stern_gear(w):
    w.trim = 1.0
    """Deadwood, propeller and rudder under the counter."""
    w.box("red", "old", (64, 20, 100), move(724, 0, 30), (1.3, 0.8), (10, 0), cut=2.4)
    w.box("red", "steel", (150, 18, 16), move(770, 0, 0), cut=2)
    shaft = move(752, 0, 52) @ turn(90, "Y")
    w.tube("red", "machine", [(19, -12), (16, 8), (11, 30)], shaft, 5, 4)
    w.tube("ochre", "steel", [(13, 30), (16, 36), (15, 52), (9, 62), (2, 67)], shaft, 5, 4, caps="steel")
    for i in range(4):
        blade = move(796, 0, 52) @ turn(i * 90 + 18, "X")
        w.box("ochre", "plain", (7, 22, 26), blade @ move(0, 3, 24) @ turn(28), (1, 2.0), (0, 3), cut=1.6)
        w.box("ochre", "plain", (5, 45, 22), blade @ move(0, 8, 47) @ turn(28), (0.8, 0.5), (0, 3), cut=1.6)
    w.box("red", "shell", (26, 11, 108), move(836, 0, 54), (0.8, 0.8), (-4, 0), cut=2.4)
    w.pipe("red", "steel", (832, 0, 100), (832, 0, 138), 6)
    for z in (20, 70):
        w.box("ochre", "steel", (34, 15, 8), move(828, 0, z), cut=1)
    w.block((150, 22, 112), move(778, 0, 46))
    w.block((22, 100, 100), move(796, 0, 52))
    # Solid stern behind the hold, stepped with the counter.
    for x0, x1, low in ((607, 690, -34), (690, 742, -10), (742, 790, 62), (790, 848, 120)):
        mid = (x0 + x1) / 2
        w.block((x1 - x0, 2 * width(mid, max(70, low + 40)) - 8, DECK + 4 - low), move(mid, 0, (DECK + 4 + low) / 2))


def stern_half(w):
    w.span = 56
    half(w, False)
    torn_hole(w, *AFT_HOLE, 1)
    hatch(w, 334, 100, shift=-12, tilt=-3)
    hatch(w, 554, 82)
    castle(w)
    stern_gear(w)
    # The collapsed crane: its pedestal snapped, the house tipped over and the jib lies across the hatches and over the side.
    z = DECK + 4
    w.tube("ochre", "rust", [(27, z), (20, z + 10), (20, z + 34)], move(466, 40), 6, 4)
    for i in range(7):
        a = i * 0.9
        w.box(
            "ochre",
            "rust",
            (4, 17, 20),
            move(466 + math.cos(a) * 19, 40 + math.sin(a) * 19, z + 40) @ turn(math.degrees(a)) @ turn(24, "Y"),
            (1, 0.3),
            cut=0.6,
        )
    fallen = move(452, -28, z + 32) @ turn(-118) @ turn(34, "Y") @ turn(16, "X")
    w.box("ochre", "shell", (66, 48, 44), fallen, (0.82, 0.86), cut=2.4)
    w.box("ochre", "plain", (20, 50, 14), fallen @ move(-38, 0, 18), (0.8, 0.9), cut=1.4)
    w.tube("ochre", "machine", [(20, -36), (22, -22)], fallen, 6, 4, caps="machine")
    w.truss("ochre", (440, -50, z + 46), (392, -172, z + 38), 17, 34, 3.6)
    w.truss("ochre", (392, -172, z + 38), (352, -222, 178), 16, 30, 3.4)
    w.box("ochre", "steel", (22, 24, 16), move(350, -224, 172) @ turn(-125) @ turn(50, "Y"), (0.7, 0.8), cut=1.4)
    chain(w, [(350, -224, 168), (352, -220, 128)], 6)
    w.block((62, 62, 66), move(456, -12, z + 33))
    w.block((28, 28, 132), along((440, -50, z + 46), (392, -172, z + 38)) @ move(0, 0, 66))
    w.block((26, 26, 110), along((392, -172, z + 38), (352, -222, 178)) @ move(0, 0, 55))


def beside(w):
    """What broke off: a hatch cover that leans on the hull, and torn plates on the ground."""
    rnd = w.random
    for x, y, tilt, spin in ((470, -(B + 30), 66, 4), (-330, B + 38, -62, -5)):
        frame = move(x, y, 44) @ turn(spin) @ turn(tilt, "X")
        w.box("teal", "ribbed", (100, 100, 12), frame, (0.95, 0.95), cut=2.4, sides="plain")
        for i in (-1, 0, 1):
            w.box("teal", "steel", (9, 92, 8), frame @ move(i * 32, 0, 9), (0.8, 0.96), cut=0.0)
        for s in (-1, 1):
            w.box("ochre", "hazard", (102, 9, 16), frame @ move(0, s * 48), cut=1.2)
        w.block((100, 100, 22), frame)
    # Low torn plate at the edges of the open middle.
    for x, y, t, paint in (
        (-196, 150, 20, "red"),
        (-150, -182, 70, "teal"),
        (-60, 214, 44, "red"),
        (44, -224, 12, "red"),
        (120, 190, 80, "teal"),
        (184, -160, 35, "bone"),
        (200, 148, 63, "red"),
    ):
        frame = move(x, y, 5) @ turn(t)
        w.box(
            paint,
            "rust",
            (rnd.uniform(46, 66), rnd.uniform(26, 40), 7),
            frame @ turn(rnd.uniform(-7, 7), "Y"),
            (0.7, 0.6),
            (rnd.uniform(-9, 9), 5),
            cut=1.4,
        )
        w.bar(paint, "steel", frame @ Vector((-34, -14, 2)), frame @ Vector((30, -20, 9)), 7, cut=1)
        w.box(paint, "old", (22, 30, 4), frame @ move(24, 16, 8) @ turn(24, "X"), (0.3, 1), cut=0.6)
        w.block((56, 36, 22), frame @ move(0, 0, 3))
    for x, y in ((-520, -235), (-420, 238), (-90, -150), (90, 140), (330, 236), (610, -228)):
        w.spot(x, y)


def landmark():
    w = Wreck("BrokenShip", seed=31, base=Matrix(), span=14)
    bow_half(w)
    stern_half(w)
    beside(w)
    dock_foot(w)
    return w
