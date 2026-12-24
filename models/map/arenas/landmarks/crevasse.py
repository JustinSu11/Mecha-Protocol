"""A crashed heavy-lift rocket, broken in two: the nose half stands buried in the ice, the engine half lies as a tube that
a mech drives through (in at the torn end, out through the tear near the engines).

Proportions and structure from the Saturn V first stage (five F-1 engines in a cross, four conical engine fairings with
fins, ribbed intertank, rings and stringers inside, domed tank bulkheads), and the outside pipe runs of the Soviet N1
and Energia. Real references: https://en.wikipedia.org/wiki/S-IC https://www.nasa.gov/wp-content/uploads/static/history/SP-4206/ch7.htm
https://en.wikipedia.org/wiki/N1_(rocket) https://www.russianspaceweb.com/energia.html
"""

import math
from wrecks import *
from mathutils import Vector, Matrix

ZC, RO, RI = 95.0, 115.0, 103.0  # middle of the lying tube (sunk 20), its outer and inner radius
TEAR = (-472.0, -285.0)
X0 = -522.5  # where the lying tube starts, behind the engines

# The paints of cars and containers: no red and teal, which would each add two meshes to a model that long.
FREIGHT = ("ochre", "bone", "orange", "bone", "slate", "orange")


M = 1 / METER.to_scale()[0]  # meters in one stud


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


def window(w, frame, wide=2.0, high=2.0):
    """A window 2 studs high on a face that looks along the frame's +X."""
    w.face(
        "slate",
        "machine",
        [
            frame @ Vector(v)
            for v in ((0.5, -wide / 2, 0), (0.5, wide / 2, 0), (0.5, wide / 2, high), (0.5, -wide / 2, high))
        ],
    )


def hatch_door(w, frame):
    """A door for people in the skin of a rocket, with its platform: the frame's +X points out."""
    door(w, frame @ METER, "ochre")
    w.box("slate", "steel", (5, 7, 0.5), frame @ move(2.5, 0, -0.3))
    line(w, "bone", [tuple(frame @ Vector(v)) for v in ((0, -3.5, 0), (5, -3.5, 0), (5, 3.5, 0), (0, 3.5, 0))], 40)


def salvage(w):
    """The salvage crew's site, which shows how huge the rocket is: stair towers, walkways, containers, huts and lamps."""
    rnd = w.random
    w.span, w.trim = 14, 0.0
    # Up onto the lying tube, and a walkway along its back.
    flights(w, -500 * M, -125 * M, 228 * M, METER, 12.0)
    flights(w, -215 * M, 125 * M, 228 * M, METER, 12.0)
    for x, side in ((-500, -1), (-215, 1)):
        w.box("slate", "steel", (6, 125, 0.8), move(x, side * 63, 229))
        line(w, "bone", [(x - 3, side * 4, 229), (x - 3, side * 122, 229)], 30)
        line(w, "bone", [(x + 3, side * 4, 229), (x + 3, side * 122, 229)], 30)
    w.box("slate", "steel", (318, 6, 0.8), move(-353, 0, 229))
    for x in range(-500, -190, 62):
        w.bar("slate", "steel", (x, 0, 205), (x, 0, 229), 2.4)
    for y in (-3, 3):
        line(w, "bone", [(-512, y, 229), (-194, y, 229)], 45)
    # A scaffold tower beside the standing half, with gangways to it.
    flights(w, 428 * M, -112 * M, 330 * M, METER, 13.0)
    for z in (115, 215, 325):
        x = 368 + z * 0.315
        w.bar("slate", "steel", (428, -110, z), (x, -74 if z < 200 else -86, z), 5, 0.7)
        for dx in (-2.5, 2.5):
            line(w, "bone", [(428 + dx, -110, z + 0.3), (x + dx, -74 if z < 200 else -86, z + 0.3)], 20)
    for x, y, t, n in (
        (-462, 121, 0, 2),
        (-447, 121, 0, 3),
        (-432, 121, 0, 1),
        (-300, 121, 0, 2),
        (-285, 121, 0, 2),
        (-505, -121, 0, 1),
        (-236, -124, 0, 2),
        (-160, -124, 0, 3),
        (-145, -124, 0, 2),
        (300, -112, 0, 2),
        (316, -112, 0, 3),
        (470, -94, 0, 2),
        (300, 112, 0, 3),
        (316, 112, 0, 1),
        (470, 100, 20, 2),
    ):
        for k in range(n):
            container(w, rnd.choice(FREIGHT), meters(x + rnd.uniform(-0.6, 0.6), y, 1.5 + 3 * k) @ turn(t))
    hut(w, "bone", meters(-362, 126, 0) @ turn(180), 2)
    hut(w, "ochre", meters(-205, -126, 0), 1)
    for x, y, t in ((-492, 136, 5), (-330, 134, -8), (-258, 132, 84), (-190, -140, 30), (455, -100, 160)):
        car(w, rnd.choice(FREIGHT), meters(x, y, 0) @ turn(t))
    for x, y in (
        (-520, 130),
        (-400, 136),
        (-220, 136),
        (-512, -130),
        (-230, -142),
        (300, -92),
        (300, 92),
        (470, -96),
        (460, 100),
    ):
        w.bar("slate", "steel", (x, y, -1), (x, y, 10.4), 0.4)
        w.box("bone", "calm", (1.4, 1.0, 0.4), move(x, y, 10.5))


def sec(a, r, x=0.0):
    """A point of the lying tube. 0 degrees is +Y, 90 the top. The belly is squashed flat, so a mech has a floor."""
    a = math.radians(a)
    c, s = math.cos(a), math.sin(a)
    if s < 0:
        c, s = math.copysign(abs(c) ** 0.5, c), -(abs(s) ** 0.5)
    return Vector((x, c * r, ZC + s * r))


def shell(w, point, around, stations, keep, bands, inner_paint, edge_paint="slate"):
    """A thick skin with holes. point(i, j, inner) with i around and j along. bands: (first j, last j, paint, kind)."""
    cells = len(stations) - 1
    kept = lambda i, j: 0 <= j < cells and keep(i % around, j)
    for first, last, paint, kind in bands:
        grid = [[point(i, j, False) for j in range(first, last + 1)] for i in range(around + 1)]
        w.surface(paint, kind, grid, (4, 3), lambda i, j, first=first: kept(i, j + first))
    for first in range(0, cells, 6):  # the inside, in courses
        last = min(first + 6, cells)
        grid = [[point(i, j, True) for j in range(first, last + 1)] for i in range(around, -1, -1)]
        w.surface(inner_paint, "old", grid, (4, 3), lambda i, j, first=first: kept(around - 1 - i, j + first))
    for i in range(around):  # the broken edges show the thickness
        for j in range(cells):
            if not kept(i, j):
                continue
            for ni, nj, a, b in (
                (i - 1, j, (i, j + 1), (i, j)),
                (i + 1, j, (i + 1, j), (i + 1, j + 1)),
                (i, j - 1, (i, j), (i + 1, j)),
                (i, j + 1, (i + 1, j + 1), (i, j + 1)),
            ):
                if not kept(ni, nj):
                    q = [point(*a, False), point(*b, False), point(*b, True), point(*a, True)]
                    middle = (point(i, j, False) + point(i + 1, j + 1, True)) / 2
                    normal = (q[1] - q[0]).cross(q[3] - q[0]) + (q[3] - q[2]).cross(q[1] - q[2])
                    if normal.dot((q[0] + q[1] + q[2] + q[3]) / 4 - middle) < 0:
                        q = q[::-1]
                    w.face(edge_paint, "rust", q, 0.0)


def chain(w, paint, points, radius, collar=True, faces=5, kind="steel"):
    """A bent line through points, with a collar at every joint."""
    for p, q in zip(points, points[1:]):
        p, q = Vector(p), Vector(q)
        w.tube(paint, kind, [(radius, 0), (radius, (q - p).length)], along(p, q), 2, faces)
        if collar:
            w.tube(
                paint,
                "steel",
                [(radius, -3), (radius * 1.35, -2), (radius * 1.35, 2), (radius, 3)],
                along(p, q),
                2,
                faces,
            )
    end = along(points[-2], points[-1]) @ move(0, 0, (Vector(points[-1]) - Vector(points[-2])).length)
    w.tube(paint, "steel", [(radius * 1.35, -4), (radius * 1.35, 2), (radius * 0.5, 4)], end, 2, faces, caps="machine")


def fin(w, frame, root, span, tip, sweep, bend=0.0):
    """A swept fin in the frame's XZ plane: X along the rocket, Z outward. `bend` folds the outer half."""

    def slab(f, x0, c0, x1, c1, h, thick, paint, kind):
        low = [(x0, -thick / 2, 0), (x0 + c0, -thick / 2, 0), (x0 + c0, thick / 2, 0), (x0, thick / 2, 0)]
        high = [(x1, -thick * 0.3, h), (x1 + c1, -thick * 0.3, h), (x1 + c1, thick * 0.3, h), (x1, thick * 0.3, h)]
        p = [f @ Vector(v) for v in low + high]
        for q in ((0, 1, 5, 4), (2, 3, 7, 6)):
            w.face(paint, kind, [p[i] for i in q], 1.0)
        for q in ((1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)):
            w.face("slate", "steel", [p[i] for i in q], 1.0)
        for s in (-1, 1):  # a frame of spars and ribs on both sides
            y0, y1 = s * (thick / 2 + 1), s * (thick * 0.3 + 1)
            w.bar("slate", "steel", f @ Vector((x0 + 3, y0, 0)), f @ Vector((x1 + 3, y1, h)), 6, 4)
            for t in (0.3, 0.68, 0.97):
                xa, c = x0 + (x1 - x0) * t, c0 + (c1 - c0) * t
                y = y0 + (y1 - y0) * t
                w.bar("slate", "steel", f @ Vector((xa, y, h * t)), f @ Vector((xa + c, y, h * t)), 4, 3)
            w.bar("slate", "steel", f @ Vector((x0 + c0 * 0.62, y0, 0)), f @ Vector((x1 + c1 * 0.62, y1, h)), 4, 3)

    mid = span * 0.5
    cm = root + (tip - root) * 0.5
    slab(frame, 0, root, sweep * 0.5, cm, mid, 13, "orange", "shell")
    outer = frame @ move(sweep * 0.5, 0, mid) @ turn(bend, "X")
    slab(outer, 0, cm, sweep * 0.5, tip, mid, 9, "bone" if bend else "orange", "patched" if bend else "shell")
    w.block((root * 0.85, 13, mid), frame @ move(root / 2 + sweep * 0.2, 0, mid / 2))
    w.block((cm * 0.8, 10, mid), outer @ move(cm / 2 + sweep * 0.2, 0, mid / 2))
    if bend:
        w.bar(
            "slate",
            "steel",
            frame @ Vector((sweep * 0.5, 0, mid)),
            frame @ Vector((sweep * 0.5 + cm, 0, mid)),
            11,
            cut=1,
        )


def engine(w, frame, out, inner_paint="slate"):
    """An F-1 kind of engine. Its frame: the throat at the origin, the bell opening along +Z."""
    long, exit_ = 86.0, out
    prof = [
        (exit_ * 0.34, 0),
        (exit_ * 0.47, 14),
        (exit_ * 0.63, 33),
        (exit_ * 0.78, 52),
        (exit_ * 0.90, 70),
        (exit_, long),
    ]
    w.tube("slate", "steel", prof, frame, 8, 3)
    w.tube("slate", "rust", [(r - 3, z) for r, z in prof], frame, 8, 3, inside=True)
    w.tube(
        "slate",
        "steel",
        [(exit_ - 3, long), (exit_ + 4, long - 2), (exit_ + 4, long + 4), (exit_ - 2, long + 4)],
        frame,
        8,
        3,
    )
    w.tube("orange", "plain", [(exit_ - 3.5, long + 4.2), (exit_ + 4, long + 4.2)], frame, 8, 3)
    for r, z in prof[1:4]:  # hat bands
        w.tube("slate", "steel", [(r, z - 2.5), (r + 3.5, z - 1.5), (r + 3.5, z + 1.5), (r + 1, z + 2.5)], frame, 8, 3)
    for i in range(10):  # the tubes of the nozzle wall
        a = turn(i * 36)
        for (r0, z0), (r1, z1) in zip(prof[2::1], prof[3::1]):
            w.bar("slate", "steel", frame @ a @ Vector((r0 + 1, 0, z0)), frame @ a @ Vector((r1 + 1, 0, z1)), 2.4)
    # The exhaust manifold around the bell, the chamber, the dome and the turbopump.
    r = prof[2][0]
    w.tube("orange", "plain", [(r, 21), (r + 8, 24), (r + 10, 30), (r + 7, 36), (r + 3, 38)], frame, 8, 3)
    w.tube(
        "slate",
        "machine",
        [(exit_ * 0.22, -30), (exit_ * 0.34, -24), (exit_ * 0.34, -10), (exit_ * 0.25, -4), (exit_ * 0.40, 1)],
        frame,
        6,
        4,
        caps="steel",
    )
    pump = frame @ move(exit_ * 0.46, 0, -16)
    w.tube("slate", "armor", [(9, -16), (13, -10), (13, 10), (9, 16)], pump, 4, 5, caps="steel")
    chain(w, "orange", [pump @ Vector((0, 0, 14)), frame @ Vector((r + 14, 6, 14)), frame @ Vector((r + 6, 2, 28))], 6)
    for a in (100, 220, 300):
        t = turn(a)
        w.bar(
            "slate",
            "steel",
            frame @ t @ Vector((exit_ * 0.3, 0, -24)),
            frame @ t @ Vector((exit_ * 0.62, 0, 20)),
            5,
            cut=0.6,
        )
    w.block((exit_ * 1.75, exit_ * 1.75, long * 0.72), frame @ move(0, 0, long * 0.64), "Cylinder")


def lying_half(w):
    R = w.random
    w.span = 28
    xs = [X0 + i * 13.75 for i in range(28)]  # to -151
    around = 48
    step = 360 / around
    end = [-150 - R.choice((0, 8, 16, 30, 44, 58)) for _ in range(around)]
    end = [max(e, -150 - 20) if 30 <= i * step <= 100 else e for i, e in enumerate(end)]
    jag = [(R.uniform(0, 12), R.uniform(0, 12)) for _ in range(around)]

    def keep(i, j):
        a, x = (i + 0.5) * step, (xs[j] + xs[j + 1]) / 2
        if x > end[i]:
            return False
        low = 135 if i % 3 else 142
        if low < a < 292 and TEAR[0] - jag[i][0] < x < TEAR[1] + jag[i][1]:
            return False
        if 50 < a < 66 and -262 < x < -225:  # a hole in the roof that shows the frames
            return False
        return True

    def point(i, j, inner):
        x = xs[j]
        p = sec(i * step, RI if inner else RO, x)
        return p

    def band(x0, x1, paint, kind):
        return (x0, x1, paint, kind)

    shell(
        w,
        point,
        around,
        xs,
        keep,
        [
            band(0, 3, "slate", "shell"),
            band(3, 7, "bone", "shell"),
            band(7, 9, "orange", "shell"),
            band(9, 15, "bone", "shell"),
            band(15, 19, "orange", "plain"),
            band(19, 23, "bone", "shell"),
            band(23, 25, "orange", "plain"),
            band(25, 27, "bone", "shell"),
        ],
        "bone",
    )

    def open_at(a, x):
        i = int((a % 360) / step) % around
        j = max(0, min(len(xs) - 2, int((x - X0) // 13.75)))
        return not keep(i, j) or not keep((i - 1) % around, j)

    def run(paint, kind, a, r, x0, x1, thick, deep=None, cut=0.0):
        """A rail along the tube at an angle, left out where the skin is gone."""
        x, start = x0, None
        while x <= x1 + 0.1:
            gone = open_at(a, x)
            if start is None and not gone:
                start = x
            if start is not None and (gone or x >= x1 - 0.1):
                last = x - 9 if gone else x
                if last > start:
                    w.bar(paint, kind, sec(a, r, start), sec(a, r, last), thick, deep, cut)
                start = None
            x += 9

    # Rings and stringers inside.
    for k, x in enumerate((-472, -430, -388, -346, -304, -262, -220, -186)):
        for n in range(30):
            a0, a1 = n * 12, (n + 1) * 12
            if sec(a0, RI, x).z < -4 and sec(a1, RI, x).z < -4:
                continue
            if open_at((a0 + a1) / 2, x):
                continue
            w.bar("slate", "steel", sec(a0, RI - 3, x), sec(a1, RI - 3, x), 7, 9)
            if n % 5 == 1 and sec(a0, RI, x).z > 20:
                w.box(
                    "orange",
                    "plain",
                    (10, 9, 9),
                    Matrix.Translation(sec(a0, RI - 6, x)) @ turn(a0 - 90, "X"),
                    (0.7, 0.7),
                    cut=0.0,
                )
    for a in range(-30, 250, 20):
        run("slate", "steel", a, RI - 2, -488, -162, 3.5, 5)
    # Outside: the joint rings, the ribs of the intertank, pipe runs and a cable tunnel.
    for x in (X0, -481.25, -426.25, -398.75, -316.25, -261.25, -206.25, -178.75):
        for n in range(30):
            a0, a1 = n * 12, (n + 1) * 12
            if sec(a0, RO, x).z < -6 or open_at((a0 + a1) / 2, x + 2) or open_at((a0 + a1) / 2, x - 2):
                continue
            w.bar("slate", "steel", sec(a0, RO + 2.5, x), sec(a1, RO + 2.5, x), 6, 9)
    for a in range(-10, 200, 12):
        run("orange", "steel", a, RO + 2, -310, -265, 4, 6)
        run("slate", "steel", a + 4, RO + 1.5, -520, -484, 4, 5)
    for a, r, x1 in ((72, 9, -184), (86, 5.5, -200), (22, 7.5, -172), (125, 6, -192)):
        pts = [sec(a, RO + r + 2, x) for x in (-494, -420, -340, -258, x1)]
        chain(w, "slate" if r < 7 else "orange", pts, r, faces=5)
        for x in (-460, -380, -300, -225):
            if not open_at(a, x):
                w.box(
                    "slate",
                    "steel",
                    (10, r * 2.8, r * 2 + 6),
                    Matrix.Translation(sec(a, RO + r * 0.7, x)) @ turn(a - 90, "X"),
                    (0.8, 0.75),
                    cut=0.8,
                )
    # One pipe tore off its clamps and bends away.
    chain(w, "orange", [sec(22, RO + 9.5, -172), (-160, 135, 150), (-152, 158, 112), (-168, 196, 92)], 7.5)
    run("bone", "calm", 101, RO + 6, -518, -190, 22, 11, 1.6)
    # Loose plates that sit proud of the skin.
    for a, x, long_, paint in (
        (45, -455, 44, "bone"),
        (108, -365, 56, "bone"),
        (8, -355, 50, "bone"),
        (52, -345, 36, "slate"),
        (100, -232, 40, "bone"),
        (6, -232, 46, "bone"),
        (160, -232, 44, "bone"),
        (37, -288, 0, ""),
    ):
        if paint:
            w.box(
                paint,
                "patched",
                (long_, 36, 5),
                Matrix.Translation(sec(a, RO + 4, x)) @ turn(a - 90, "X"),
                (0.9, 0.86),
                cut=1.2,
                sides="plain",
            )
    # Doors for people, and rows of small windows.
    for a, x in ((0, -400), (180, -225), (0, -222)):
        hatch_door(w, Matrix.Translation(sec(a, RO + 1, x)) @ turn(a, "Z"))
    for a in (12, 34, 56, 124, 146, 168):
        for k in range(30):
            x = -500 + k * 11
            if not open_at(a, x) and not open_at(a, x + 3) and x < -190:
                p = sec(a, RO + 4.5 if a in (56, 124) else RO + 0.8, x)
                window(w, Matrix.Translation(p) @ turn(a - 90, "X") @ turn(90, "Z"), 2.4)

    # Torn skin that curls out at the open end, with stringers that stick out.
    for a, far, lift in ((12, 20, 26), (58, 14, 20), (96, 8, 40), (132, 16, 34), (166, 20, 30), (192, 16, 22)):
        x0 = end[int(a / step)] - 3
        grid = []
        for k in range(3):
            aa = a - 7 + k * 7
            grid.append(
                [
                    sec(aa, RO + lift * t * t, min(x0 + (far + 12) * t * (1 - abs(k - 1) * 0.35 * t), -141))
                    for t in (0, 0.33, 0.66, 1)
                ]
            )
        w.surface("orange" if a in (96, 166) else "bone", "rust", grid, (2, 3), None, "old")
    for a in (30, 70, 110, 150, 205, -15):
        x0 = end[int((a % 360) / step)] - 14
        p = sec(a, RI + 4, x0)
        q = sec(a + R.uniform(-5, 5), RI + R.uniform(6, 26), min(x0 + R.uniform(24, 40), -141))
        w.bar("slate", "rust", p, q, 4)
    # Torn skin around the side tear: petals bent outward, above head height and at both sides.
    for x, a in ((-455, 139), (-410, 139), (-362, 140), (-318, 139)):
        grid = [
            [sec(a - 17 * t, RO + 34 * t * t, x + u * (1 - 0.5 * t)) for t in (0, 0.33, 0.66, 1)] for u in (16, 0, -16)
        ]
        grid = [[Vector((p.x, p.y, max(p.z, 166))) for p in row] for row in grid]
        w.surface("bone", "old", grid, (2, 3), None, "rust")
    for x in (TEAR[0] - 8, TEAR[1] + 8):
        for a in (158, 186, 214):
            s = 1 if x < -400 else -1
            p = sec(a, RO, x - s * 4)
            w.bar("slate", "rust", p, p + Vector((s * R.uniform(8, 18), -R.uniform(8, 18), R.uniform(-9, 9))), 5, 8)
    # A frame that is still whole spans the tear, bent outward.
    bent = [(-386, sec(132, RI).y, sec(132, RI).z), (-376, -112, 186), (-360, -118, 174), (-344, -120, 160)]
    for p, q in zip(bent, bent[1:]):
        w.bar("slate", "steel", p, q, 9, 11, 1.0)

    # The fuel line hangs out of the tear and runs over the ice.
    chain(
        w,
        "orange",
        [
            (-330, -60, 176),
            (-305, -92, 172),
            (-286, -122, 150),
            (-282, -137, 98),
            (-278, -142, 46),
            (-262, -150, 14),
            (-226, -154, 11),
            (-196, -180, 11),
        ],
        11,
        faces=6,
        kind="corrugated",
    )
    w.block((24, 24, 130), move(-282, -139, 80))
    for p, q in (((-340, -55, 180), (-372, -88, 154)), ((-312, -84, 178), (-318, -126, 150))):
        chain(w, "slate", [p, ((p[0] + q[0]) / 2, q[1] - 8, (p[2] + q[2]) / 2 + 2), q], 3, False, 4)

    # Solid walls: flat pieces around, in three lengths.
    for x0, x1, turns in (
        (X0, TEAR[0], (-60, -30, 0, 30, 60, 90, 120, 150, 180, 210, 240)),
        (TEAR[0], TEAR[1], (-60, -30, 0, 30, 60, 90, 138)),
        (TEAR[1], -180, (-60, -30, 0, 30, 60, 90, 120, 150, 180, 210, 240)),
    ):
        for a0, a1 in zip(turns, turns[1:]):
            p, q = sec(a0, 109, (x0 + x1) / 2), sec(a1, 109, (x0 + x1) / 2)
            mid = (p + q) / 2
            d = q - p
            w.block(
                (x1 - x0, d.length + 3, 12), Matrix.Translation(mid) @ turn(math.degrees(math.atan2(d.z, d.y)), "X")
            )

    # The tank dome behind the engines.
    lying = move(-500, 0, ZC) @ turn(90, "Y")
    w.tube("bone", "calm", [(104, -4), (101, 6), (88, 18), (66, 27), (40, 33), (14, 36)], lying, 10, 4, caps="steel")
    for r, z in ((101, 6), (66, 27)):
        w.tube("slate", "steel", [(r + 1, z - 3), (r - 2, z + 4), (r - 8, z + 7), (r - 11, z + 4)], lying, 10, 4)
    for i in range(10):
        a = turn(i * 36)
        pts = [(101, 7), (88, 20), (66, 29), (40, 35), (17, 38)]
        for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
            w.bar("slate", "steel", lying @ a @ Vector((r0, 0, z0)), lying @ a @ Vector((r1, 0, z1)), 5)
    w.tube("orange", "plain", [(18, 34), (18, 42), (10, 46)], lying, 5, 4, caps="machine")
    w.block((200, 200, 34), lying @ move(0, 0, 14), "Cylinder")
    # The back wall of the thrust structure and its crossed beams.
    ring = [sec(a, RO - 3, X0 + 1) for a in range(0, 360, 15)]
    hub = Vector((X0 + 1, 0, ZC))
    for p, q in zip(ring, ring[1:] + ring[:1]):
        w.face("slate", "machine", [hub, q, p, (hub + p) / 2], 0.0)
        w.face("slate", "machine", [hub, (hub + p) / 2, p, q], 0.0)
    for a in (0, 90):
        w.bar("orange", "plain", sec(a, 108, X0 - 6), sec(a + 180, 108, X0 - 6), 12, 17, 1.4)


def engines(w):
    R = w.random
    tilt = move(-514, 0, ZC) @ turn(-5, "Y") @ turn(7, "X")
    point_out = turn(-90, "Y")  # +Z to -X
    engine(w, tilt @ move(-3, 0, 0) @ point_out, 33)
    for k, a in enumerate((45, 135, 225, 315)):
        y, z = math.cos(math.radians(a)) * 82, math.sin(math.radians(a)) * 76
        swivel = turn((-7, 5, 3, -4)[k], "Y") @ turn((4, -5, 6, 3)[k])
        engine(w, tilt @ move(0, y, z) @ swivel @ point_out, 43)
    # Conical fairings over the outer engines, against the hull.
    for a in (45, 135):
        base = sec(a, RO - 4, -528)
        tipx = -450 if a == 135 else -418
        f = along(base, sec(a, RO - 6, tipx))
        long = (sec(a, RO - 6, tipx) - base).length
        cone = [(30, 0), (28, long * 0.3), (19, long * 0.62), (3, long)]
        w.tube("orange", "shell", cone, f, 7, 3)
        w.tube("slate", "rust", [(r - 3, z) for r, z in cone[:3]], f, 7, 3, inside=True)
        w.tube("slate", "steel", [(27, 0), (31, -2), (33, 3), (30, 8)], f, 7, 3)
        for t, rad in ((0.34, 29), (0.6, 21)):
            w.tube(
                "slate",
                "steel",
                [(rad - 3, long * t), (rad + 2, long * t + 2), (rad + 1, long * t + 7), (rad - 5, long * t + 8)],
                f,
                7,
                3,
            )
    # Two fins that stick up, one of them folded.
    for a, root, span, tipc, bend in ((74, 126, 150, 62, 0.0), (126, 108, 116, 54, 38.0)):
        f = Matrix.Translation(sec(a, RO - 8, X0 - 3)) @ turn(a - 90, "X")
        fin(w, f, root, span, tipc, 8, bend)
    # A stub of a third one, broken off low on the far side.
    f = Matrix.Translation(sec(355, RO - 6, X0 - 1)) @ turn(-95, "X")
    for k, h in enumerate((42, 58, 30, 46, 22)):
        w.box(
            "orange",
            "rust",
            (17, 11, h),
            f @ move(12 + k * 17, 0, h / 2),
            (0.7, 0.7),
            (R.uniform(-5, 5), R.uniform(-4, 4)),
            cut=1,
        )
    w.block((86, 12, 40), f @ move(46, 0, 20))
    # The fin that came off lies flat beside the engines.
    flat_ = move(-548, -196, 6) @ turn(14) @ turn(-90, "X")
    fin(w, flat_, 104, 66, 56, 8)


def nose_half(w):
    R = w.random
    lean = 18.0
    f = move(368, 0, 0) @ turn(lean, "Y")
    w.span, w.trim = 28, 0.6
    around = 40
    step = 360 / around
    ss = [
        -30,
        -12,
        6,
        24,
        46,
        68,
        92,
        116,
        144,
        172,
        200,
        226,
        252,
        278,
        304,
        330,
        356,
        382,
        408,
        426,
        444,
        462,
        480,
        498,
        516,
        534,
        552,
    ]

    def radius(s):
        pts = [(-30, 14), (10, 32), (68, 54), (144, 75), (200, 86), (252, 92), (600, 92)]
        for (s0, r0), (s1, r1) in zip(pts, pts[1:]):
            if s <= s1:
                return r0 + (r1 - r0) * (s - s0) / (s1 - s0)
        return 92

    # The torn edge: highest on the side toward the middle of the map, lower away from it.
    def top(i):
        a = math.radians(i * step)
        notch = 100 * math.exp(-(((i * step - 262) / 30) ** 2))
        return (
            494
            - 26 * math.cos(a)
            - notch
            + (0, 30, 12, -22, 44, -8, -36, 20)[(i // 2) % 8] * (1 if math.cos(a) < 0.3 else 0.35)
        )

    tops = [top(i) for i in range(around)]

    def keep(i, j):
        a, s = (i + 0.5) * step, (ss[j] + ss[j + 1]) / 2
        if s > tops[i]:
            return False
        if 216 < a < 250 and 278 < s < 370 and not (a > 236 and s > 330):  # a hole on the camera side
            return False
        if 36 < a < 90 and 290 < s < 400 and not (a < 55 and s > 356) and not (a > 72 and s < 316):
            return False
        return True

    def at(a, r, s):
        a = math.radians(a)
        return f @ Vector((math.cos(a) * r, math.sin(a) * r, s))

    def point(i, j, inner):
        high = min(ss[j], max(tops[i % around], tops[(i - 1) % around]) + 10)  # or unused points widen the model's box
        return at(i * step, radius(high) - (10 if inner else 0), high)

    n = ss.index
    shell(
        w,
        point,
        around,
        ss,
        keep,
        [
            (n(-30), n(68), "slate", "shell"),
            (n(68), n(144), "bone", "shell"),
            (n(144), n(200), "orange", "shell"),
            (n(200), n(278), "bone", "shell"),
            (n(278), n(330), "slate", "plain"),
            (n(330), n(426), "bone", "shell"),
            (n(426), n(462), "orange", "plain"),
            (n(462), n(552), "bone", "shell"),
        ],
        "bone",
    )

    def gone(a, s):
        i = int((a % 360) / step) % around
        j = max(0, min(len(ss) - 2, sum(1 for v in ss if v <= s) - 1))
        return not keep(i, j) or not keep((i - 1) % around, j)

    def hoop(s, r, thick, deep, paint="slate", cut=1.0):
        for k in range(24):
            a0, a1 = k * 15, (k + 1) * 15
            if gone((a0 + a1) / 2, s) or at(a0, r, s).z < -5:
                continue
            w.bar(paint, "steel", at(a0, r, s), at(a1, r, s), thick, deep)

    def rail(paint, a, off, s0, s1, thick, deep=None, cut=0.0):
        s, start = s0, None
        while s <= s1 + 0.1:
            g = gone(a, s)
            if start is None and not g:
                start = s
            if start is not None and (g or s >= s1 - 0.1):
                last = s - 12 if g else s
                if last > start:
                    for k in range(3):
                        p, q = start + (last - start) * k / 3, start + (last - start) * (k + 1) / 3
                        w.bar(paint, "steel", at(a, radius(p) + off, p), at(a, radius(q) + off, q), thick, deep, cut)
                start = None
            s += 8

    for s in (68, 144, 200, 278, 330, 426, 462):
        hoop(s, radius(s) + 2, 9, 6)
    for k in range(40):  # ribs of the ring between the stages
        rail("slate", k * 9 + 4.5, 2, 282, 326, 4, 6)
    for k in range(12):  # seams on the cone
        rail("slate" if k % 2 else "orange", k * 30 + 15, 1.5, 10, 190, 5, 4)
    # Inside, seen at the torn end: rings, stringers and a tank dome.
    for s in (392, 428, 464, 496):
        hoop(s, 80, 7, 8, cut=0.0)
    for k in range(18):
        rail("slate", k * 20 + 7, -12, 350, 540, 3.5, 5)
    w.tube("orange", "calm", [(83, 396), (76, 376), (56, 362), (30, 354), (10, 352)], f, 8, 4, inside=False)
    w.tube("orange", "old", [(10, 352.5), (30, 354.5), (56, 362.5), (76, 376.5), (83, 396.5)], f, 8, 4, caps=None)
    w.tube("slate", "steel", [(20, 348), (20, 370), (12, 376)], f, 4, 4, caps="machine")
    w.tube("slate", "steel", [(84, 392), (76, 394), (76, 402), (84, 404)], f, 8, 4)
    # Stringers and skin that stick out of the break.
    for k in range(14):
        i = (k * 3 + 1) % around
        a = (i + 0.5) * step
        s = tops[i] - 16
        q = at(
            a + R.uniform(-9, 9),
            86 + R.uniform(-8, 14),
            min(s + R.uniform(30, 62), 550 if math.cos(math.radians(a)) < 0 else 490),
        )
        w.bar("slate", "rust", at(a, 85, s), q, 4.5)
    for a, lift, tall in ((145, 28, 44), (205, 22, 52), (262, 30, 36), (80, 16, 24), (325, 8, 18)):
        s0 = tops[int(a / step)] - 6
        grid = [
            [
                at(a - 9 + k * 9, 92 + lift * t * t, s0 + tall * t * (1 - 0.4 * t * abs(k - 1)))
                for t in (0, 0.33, 0.66, 1)
            ]
            for k in range(3)
        ]
        w.surface("orange" if a == 262 else "bone", "rust", grid, (2, 3), None, "old")
    # Pipes down the outside, with clamps.
    for a, r, paint, s1 in (
        (250 - 40, 8, "orange", 470),
        (282, 6, "slate", 440),
        (160, 7, "orange", 455),
        (40, 7, "slate", 430),
    ):
        pts = [at(a, radius(s) + r + 1, s) for s in (96, 160, 230, 320, s1)]
        chain(w, paint, pts, r)
        for s in (130, 240, 370):
            w.box(
                "slate",
                "steel",
                (r + 6, r * 2.8, 10),
                f @ turn(a) @ move(radius(s) + r * 0.7, 0, s),
                (0.75, 0.8),
                cut=0.8,
            )
    # Cables that hang from the break.
    for a, drop, out in ((196, 118, 30), (232, 74, 18), (150, 90, 26)):
        s = tops[int(a / step)] - 8
        p = at(a, 94, s)
        chain(
            w, "slate", [p, p + Vector((-out * 0.7, 0, -drop * 0.4)), p + Vector((-out * 0.8, 4, -drop))], 3, False, 4
        )
    w.tube(
        "slate",
        "machine",
        [(0.5, 0), (6, 0), (6, 10), (0.5, 11)],
        along(p + Vector((-20, 4, -90)), p + Vector((-20, 4, -100))),
        2,
        4,
    )
    # The dark strip of the hole has its frames, hatches and raised plates on the skin.
    for s in (320, 342, 364):
        for k in range(3):
            w.bar("slate", "steel", at(214 + k * 12, 85, s - 20), at(226 + k * 12, 85, s - 20), 6, 8)
    for a, s, tall, paint in (
        (300, 245, 50, "bone"),
        (195, 360, 56, "bone"),
        (240, 180, 40, "slate"),
        (330, 385, 46, "slate"),
        (120, 250, 52, "bone"),
        (300, 110, 38, "bone"),
        (215, 250, 34, "bone"),
    ):
        w.box(paint, "patched", (5, 40, tall), f @ turn(a) @ move(radius(s) + 2, 0, s), cut=1.2, sides="plain")
    for a, s in ((250, 236), (270, 115), (300, 330), (0, 200)):
        hatch_door(w, f @ turn(a) @ move(radius(s) + 1, 0, s) @ turn(-lean, "Y"))
    # Floors of small windows around the standing half.
    for s in (112, 127, 180, 215, 232, 249, 266, 345, 360, 375, 390, 405, 447, 478, 510):
        for k in range(40):
            a = k * 9 + 4.5
            if not gone(a, s) and not gone(a, s + 3):
                window(w, f @ turn(a) @ move(radius(s) + 0.8, 0, s), 3.6)
    for dy in (-1, 1):
        for p0, p1 in ((70, 150), (150, 250), (250, 350), (350, 440)):
            w.rod(
                "bone",
                f @ turn(268) @ Vector((radius(p0) + 4, dy, p0)),
                f @ turn(268) @ Vector((radius(p1) + 4, dy, p1)),
                0.16,
            )

    # The second hole, on the far side: bare frames, and the skin that peeled off it hangs down.
    for s in (312, 340, 368):
        for k in range(5):
            w.bar("slate", "steel", at(33 + k * 12, 86, s), at(45 + k * 12, 86, s), 6, 9)
    for a in (48, 66, 84):
        w.bar("slate", "steel", at(a, 85, 282), at(a, 85, 408), 5, 7)
    for a0, s0, s1, out, paint in ((58, 292, 150, 44, "bone"), (80, 300, 220, 30, "orange")):
        grid = [
            [
                at(a0 + k * 9, radius(s0) + 2 + out * t * t, s0 + (s1 - s0) * t * (1 - 0.18 * t * k))
                for t in (0, 0.25, 0.5, 0.75, 1)
            ]
            for k in (-1, 0, 1)
        ]
        w.surface(paint, "patched", grid, (2, 4), None, "rust")
        for k in (0, 2):
            for p, q in zip(grid[k], grid[k][1:]):
                w.bar("slate", "steel", p, q, 4)
    # Small thruster pods.
    for a in (255, 75, 165):
        g = f @ turn(a) @ move(radius(230) + 7, 0, 236)
        w.box("slate", "armor", (16, 30, 46), g, (0.6, 0.6), (-3, 0), cut=1.4)
        for y in (-7, 7):
            w.tube("orange", "steel", [(3, 0), (6.5, -10)], g @ move(1, y, -23), 2, 4, caps="machine")
    # Solid shapes: the cone and the body as cylinders, the open end as walls.
    w.block((88, 88, 100), f @ move(0, 0, 40), "Cylinder")
    w.block((146, 146, 90), f @ move(0, 0, 135), "Cylinder")
    w.block((180, 180, 80), f @ move(0, 0, 220), "Cylinder")
    w.block((188, 188, 120), f @ move(0, 0, 320), "Cylinder")
    for k in range(10):
        a = k * 36 + 18
        high = min(tops[int(a / step)], tops[int(a / step) - 1])
        w.block((10, 2 * math.pi * 87 / 10 + 3, high - 380), f @ turn(a) @ move(87, 0, (380 + high) / 2))


def ground_break(w):
    """The ice that the nose pushed up around itself, in two rows of plates."""
    w.span, w.trim = 40, 1.0
    R = w.random
    cx = 368
    for k in range(13):
        a = k * 360 / 13 + R.uniform(-7, 7)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        inner = math.hypot(48 * ca, 42 * sa)
        deep, wide, rise = R.uniform(54, 74), R.uniform(46, 64), R.uniform(22, 40)
        r = inner + deep / 2 - 6
        r = min(r, 104 - deep / 2)
        frame = move(cx + ca * r, sa * r, 4) @ turn(a) @ turn(-rise, "Y") @ turn(R.uniform(-9, 9), "X")
        w.box("bone", "slab", (deep, wide, 13), frame, (0.86, 0.9), cut=2.2)
        w.box("slate", "rust", (deep * 0.8, wide * 0.84, 8), frame @ move(2, 0, -9), (0.8, 0.8), cut=1)
        w.block((deep, wide, 18), frame @ move(0, 0, -3))
        if k % 2:
            s = R.uniform(22, 34)
            g = move(cx + ca * (inner + 6), sa * (inner + 6), 16) @ turn(a + 25) @ turn(-48, "Y")
            w.box("bone", "slab", (s, s * 0.8, 10), g, (0.6, 0.7), cut=1.8)

    # A few slabs of ice were thrown up on end and lean outward from the ring.
    for a, tall, wide in ((128, 80, 36), (232, 66, 40), (286, 48, 30), (68, 56, 32)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        g = move(cx + ca * 74, sa * 74, -6) @ turn(a) @ turn(24, "Y") @ turn(R.uniform(-8, 8), "X")
        w.box("bone", "slab", (17, wide, tall), g @ move(0, 0, tall / 2), (0.55, 0.35), (2, wide * 0.18), cut=2.4)
        w.box(
            "bone",
            "slab",
            (12, wide * 0.5, tall * 0.55),
            g @ move(4, -wide * 0.55, tall * 0.26) @ turn(14, "X"),
            (0.5, 0.3),
            cut=1.8,
        )
        w.block((17, wide * 0.8, tall * 0.85), g @ move(0, 0, tall * 0.42))


def scraps(w):
    R = w.random
    # The escape tower broke off the nose and lies beside it.
    base, tip = Vector((432, -132, 14)), Vector((532, -146, 12))
    w.truss("orange", base, base.lerp(tip, 0.55), 28, 22, 3.2)
    p = base.lerp(tip, 0.55)
    f = along(p, tip)
    long = (tip - p).length
    w.tube("bone", "armor", [(17, 0), (19, 8), (19, long * 0.7), (12, long * 0.86), (3, long)], f, 5, 4)
    w.tube("slate", "steel", [(9, -6), (21, -2), (21, 5), (18, 7)], f, 5, 4, caps="machine")
    w.tube("orange", "plain", [(19.6, long * 0.4), (19.6, long * 0.55)], f, 5, 4)
    w.block(
        ((tip - base).length, 34, 34), Matrix.Translation((base + tip) / 2) @ turn(math.degrees(math.atan2(-14, 100)))
    )
    # Flat bits of skin on the ice, low enough to step over.
    for x, y, s, t, paint in (
        (-116, 190, 46, 20, "bone"),
        (-96, -214, 40, 55, "orange"),
        (206, -196, 50, 12, "bone"),
        (228, 186, 42, 70, "slate"),
        (-215, -200, 62, 34, "bone"),
        (-420, -218, 44, 80, "slate"),
        (-360, 205, 58, 25, "orange"),
        (500, 200, 48, 40, "bone"),
    ):
        frame = move(x, y, 4) @ turn(t) @ turn(R.uniform(-6, 6), "Y")
        w.box(paint, "old", (s, s * 0.66, 5), frame, (0.85, 0.8), (R.uniform(-4, 4), 0), cut=1)
        w.box(
            paint,
            "rust",
            (s * 0.34, s * 0.5, 4),
            frame @ move(-s * 0.6, s * 0.08, 2) @ turn(R.uniform(-30, 30)) @ turn(12, "Y"),
            (0.6, 0.7),
            cut=0.0,
        )
        for k in (-0.22, 0.22)[: 1 + (x < 0)]:
            w.bar("slate", "steel", frame @ Vector((-s * 0.48, s * k, 4)), frame @ Vector((s * 0.52, s * k, 6)), 4)
        w.bar("slate", "rust", frame @ Vector((s * 0.3, 0, 3)), frame @ Vector((s * 0.75, s * 0.3, 9)), 3)
    # A sphere of pressed gas that rolled out, against the hull.
    ball = [(2, -26), (13, -22), (22, -13), (26, 0), (22, 13), (13, 22), (2, 26)]
    g = move(-232, 143, 20)
    w.tube("orange", "plain", ball, g, 6, 4)
    w.tube("slate", "steel", [(25, -4), (29, -2), (29, 2), (25, 4)], g, 6, 4)
    w.tube("slate", "steel", [(7, 24), (7, 32), (4, 33)], g, 3, 4, caps="steel")
    w.block((54, 54, 46), move(-232, 143, 22), "Cylinder")


def landmark():
    w = Wreck("CrashedRocket", seed=31, base=Matrix(), span=14)
    lying_half(w)
    engines(w)
    nose_half(w)
    ground_break(w)
    scraps(w)
    salvage(w)
    for x, y in ((-60, -185), (60, 185), (190, -90), (-200, 215), (-390, -200), (520, 150)):
        w.spot(x, y)
    return w
