"""The blast furnace of an old steelworks: the cast house on thick columns that a mech drives through, the fat furnace with
its bustle pipe, the uptakes and the one huge downcomer into the dust catcher, three hot-blast stoves in a row and the
broken skip hoist bridge.

Real references: https://en.landschaftspark.de/en/industrial-heritage-circuit/blast-furnace-5
https://en.landschaftspark.de/en/industrial-heritage-circuit/casting-house
https://voelklinger-huette.org/en/weltkulturerbe/orte-und-schauplaetze/hochofengruppe/
https://sites.google.com/site/reploglesteel/blast-furnace-plant-drawings
"""

import math
from wrecks import *
from mathutils import Vector, Matrix

C = Vector((0, -20, 0))  # the axis of the furnace
TAU = 2 * math.pi
FAT = 1.12


def V(*p):
    return Vector(p)


def at(a, r, z):
    return Vector((C.x + math.cos(a) * r, C.y + math.sin(a) * r, z))


def rod(w, paint, p, q, t, kind="steel"):
    w.bar(paint, kind, p, q, t)


def solid_along(w, p, q, a, b=None):
    n = (V(*q) - V(*p)).length
    w.block((a, b or a, n), along(p, q) @ move(0, 0, n / 2))


def sweep(w, paint, pts, radius, sides=12, kind="calm", flange=3, ring="slate"):
    """A bent pipe through points, with a flange at every `flange` points."""
    pts = [V(*p) for p in pts]
    sides = max(6, sides - 3)
    side = None
    grid = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side is None:
            side = d.orthogonal().normalized()
        side = (side - d * side.dot(d)).normalized()
        other = d.cross(side)
        grid.append(
            [
                p + (side * math.cos(-TAU * j / sides) + other * math.sin(-TAU * j / sides)) * radius
                for j in range(sides + 1)
            ]
        )
    w.surface(paint, kind, grid, (1, 3))
    if flange:
        for i in range(0, len(pts), flange):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            collar(w, ring, pts[i] - d * 3, pts[i] + d * 3, radius, max(3, radius * 0.22), sides)


def collar(w, paint, p, q, r, out, sides=12):
    n = (q - p).length
    w.tube(
        paint, "steel", [(r - 0.5, 0), (r + out, 1), (r + out, n - 1), (r - 0.5, n)], along(p, q), 4, max(2, sides // 4)
    )


def bezier(a, b, c, d, n):
    a, b, c, d = V(*a), V(*b), V(*c), V(*d)
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(a * (1 - t) ** 3 + b * 3 * (1 - t) ** 2 * t + c * 3 * (1 - t) * t * t + d * t**3)
    return out


# What people use, in design studs: 1 m = 1.143, a person is 2 tall, a floor 4.1, a stair 1.4 wide.
def rails(w, pts, gap=12.0, skip=()):
    """A handrail 1.24 high: thin posts and one bar."""
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        if i in skip:
            continue
        n = max(1, round((q - p).length / gap))
        for k in range(n):
            a = p.lerp(q, k / n)
            w.rod("ochre", a, a + V(0, 0, 1.24), 0.2)
        w.rod("ochre", p + V(0, 0, 1.24), q + V(0, 0, 1.24), 0.22)


def flight(w, p, q, wide=1.4):
    """One flight of stairs: a closed sloped beam with two thin rails."""
    side = (q - p).cross(Z).normalized() * wide / 2
    w.face("slate", "steel", [p - side, p + side, q + side, q - side], 0.0)
    w.face("slate", "steel", [p + side - Z * 0.7, p - side - Z * 0.7, q - side - Z * 0.7, q + side - Z * 0.7], 0.0)
    for e in (-side, side):
        w.rod("ochre", p + e + Z * 1.24, q + e + Z * 1.24, 0.18)


def zigzag(w, foot, along_x, z1, run=6.0):
    """A stair tower against a wall that faces -Y: one flight a floor of 4.1, landings and four thin posts."""
    x, y, z0 = foot
    n = max(1, round((z1 - z0) / 4.1))
    h = (z1 - z0) / n
    for i in range(n):
        a, b = (0, run) if i % 2 == 0 else (run, 0)
        d = 0 if i % 2 == 0 else 1.6
        flight(w, V(x + along_x * a, y - d, z0 + i * h), V(x + along_x * b, y - d, z0 + (i + 1) * h))
        u, v, t = x + along_x * (b + (0.8 if b else -0.8)), y - 0.8, z0 + (i + 1) * h
        w.face(
            "slate",
            "steel",
            [V(u - 0.9, v - 1.6, t), V(u + 0.9, v - 1.6, t), V(u + 0.9, v + 1.6, t), V(u - 0.9, v + 1.6, t)],
            0.0,
        )
    for a in (-1.8, run + 1.8):
        for b in (0.9, -2.5):
            w.rod("slate", V(x + along_x * a, y + b, z0 - 2), V(x + along_x * a, y + b, z1 + 1.3), 0.5)


def ladder(w, p, q, side):
    p, q, side = V(*p), V(*q), V(*side) * 0.35
    for e in (-side, side):
        w.rod("ochre", p + e, q + e, 0.22)
    n = int((q - p).length / 3.0)
    for i in range(1, n):
        a = p.lerp(q, i / n)
        w.rod("ochre", a - side, a + side, 0.16)


def windows(w, x0, x1, y, z0, z1, out=-1, step=4.1, lit=0.12):
    """Floors of windows 2 high on a wall that faces along Y: a dark strip and a thin mullion every few studs."""
    z = z0
    while z + 2 <= z1:

        def quad(a, b, c, d, off, paint, kind):
            pts = [V(a, y + out * off, c), V(b, y + out * off, c), V(b, y + out * off, d), V(a, y + out * off, d)]
            w.face(paint, kind, pts if out < 0 else [pts[1], pts[0], pts[3], pts[2]], 0.0)

        n = max(1, round((x1 - x0) / 6.0))
        k = (x1 - x0) / n
        quad(x0, x1, z, z + 2, 0.15, "slate", "machine")
        for i in range(n + 1):
            quad(x0 + i * k - 0.15, x0 + i * k + 0.15, z, z + 2, 0.3, "bone", "calm")
        for i in range(n):
            if w.random.random() < lit:
                quad(x0 + i * k + 0.2, x0 + (i + 1) * k - 0.2, z + 0.1, z + 1.9, 0.22, "orange", "calm")
        z += step


def door_at(w, x, y, z, turned=-90):
    """A door for people, 2.5 high, in a wall; turned -90 faces -Y."""
    door(w, move(x, y, z) @ turn(turned) @ METER, "bone", 1.1, 2.2)


def street_lamp(w, x, y, z=0.0, dx=1.8):
    w.rod("slate", V(x, y, z - 0.5), V(x, y, z + 10.4), 0.45)
    w.rod("slate", V(x, y, z + 10.4), V(x + dx, y, z + 10.8), 0.3)
    w.box("bone", "calm", (1.6, 0.8, 0.45), move(x + dx, y, z + 10.7), cut=0.0)


def gallery(w, z, inner, outer, n=20, gone=()):
    """A round platform with its brackets and rail."""
    k = TAU / n
    for i in range(n):
        if i in gone:
            continue
        a, b = i * k, (i + 1) * k
        w.face(
            "slate", "steel", [at(a, inner, z + 4), at(a, outer, z + 4), at(b, outer, z + 4), at(b, inner, z + 4)], 0.0
        )
        w.face(
            "slate", "steel", [at(a, outer, z - 1), at(a, inner, z - 1), at(b, inner, z - 1), at(b, outer, z - 1)], 0.0
        )
        w.face(
            "ochre",
            "calm",
            [at(a, outer, z + 2.4), at(b, outer, z + 2.4), at(b, outer, z + 4.2), at(a, outer, z + 4.2)],
            0.0,
        )
        w.face(
            "slate",
            "steel",
            [
                at(a, outer - 0.2, z - 1),
                at(b, outer - 0.2, z - 1),
                at(b, outer - 0.2, z + 4),
                at(a, outer - 0.2, z + 4),
            ],
            0.0,
        )
        rod(w, "slate", at(a, inner - 1, z - 24), at(a, outer - 3, z - 2), 3.6)
        rod(w, "slate", at(a, inner - 1, z - 2), at(a, outer - 1, z - 2), 3.6)
    ring = [at(i * k, outer - 0.6, z + 4.1) for i in range(n + 1)]
    for i in range(1, n, 4):  # doors into the furnace and lamps at the edge
        if i not in gone:
            a = (i + 0.5) * k
            door(w, move(C.x, C.y) @ turn(math.degrees(a)) @ move(inner + 1.6, 0, z + 4) @ METER, "bone")
            p = at(a, outer - 2, z + 4)
            w.rod("slate", p, p + V(0, 0, 7), 0.4)
            w.box("bone", "calm", (1.5, 1.5, 0.8), move(*(p + V(0, 0, 7.2))), cut=0.0)
    rails(w, ring, skip=gone)
    for i in gone:  # the rail of the lost piece hangs down, bent
        p, q = ring[i], ring[i] + (ring[i + 1] - ring[i]) * 0.3 + V(0, 0, -7)
        w.rod("ochre", p + V(0, 0, 1.24), q, 0.22)
        w.rod("ochre", p, q + V(0, 0, -1.2), 0.22)


def stair(w, r, z0, z1, a0):
    """A stair 1.4 wide that winds up around the furnace, on thin brackets; r is a function of the height."""
    n = max(1, round((z1 - z0) * 1.45 / 9))
    a, last = a0, None
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        rr = r(z)
        p = at(a, rr + 7, z)
        if last is not None:
            flight(w, last, p)
        w.rod("slate", at(a, rr - 3, z - 5), p - V(0, 0, 0.7), 0.6)
        w.rod("slate", at(a, rr - 3, z - 0.7), p - V(0, 0, 0.7), 0.6)
        last = p
        a += (z1 - z0) / n * 1.45 / (rr + 7)


def cast_house(w):
    ys = (-123, 83)  # the middle of the two walls: the way between them is 170 wide
    for y in ys:
        out = -1 if y < 0 else 1
        face = y + out * 11
        for x in (-108, -36, 36, 108):  # thick columns
            w.box("slate", "machine", (24, 30, 152), move(x, y, 84), cut=0.0)
            for side in (-1, 1):
                w.box("slate", "steel", (34, 7, 156), move(x, y + side * 16, 82), cut=1.2)
            w.box("slate", "steel", (42, 42, 18), move(x, y, 3), (0.86, 0.86), cut=1.5)
            w.box("ochre", "hazard", (37, 41, 5), move(x, y, 20), cut=0.0)
            w.box("slate", "steel", (36, 40, 10), move(x, y, 159), (1.2, 1.05), cut=1.2)
            for z in (60, 105):
                w.box("slate", "steel", (36, 40, 5), move(x, y, z), cut=0.8)
            w.block((36, 40, 166), move(x, y, 83))
        for i, x in enumerate((-72, 0, 72)):  # the walls between them
            torn = (y < 0 and i == 2) or (y > 0 and i == 0)
            w.box("slate", "machine", (50, 14, 160), move(x, y, 80), cut=0.0)
            for k, (z, tall) in enumerate(((27, 50), (80, 52), (135, 52))):
                if torn and k == 1:
                    for dx in (-14, 8):
                        rod(w, "orange", V(x + dx, face - out * 2, 52), V(x + dx + 8, face - out * 2, 108), 4)
                    w.box(
                        "slate",
                        "corrugated",
                        (30, 3, 40),
                        move(x + 16, face + out * 5, 68) @ turn(24, "Y") @ turn(14 * out, "Z"),
                        (0.5, 1),
                        cut=0.0,
                    )
                    continue
                w.box(
                    "slate",
                    "ribbed" if k else "armor",
                    (47, 6, tall - 3),
                    move(x, face - out * (k % 2) * 3, z),
                    cut=1.2,
                )
                rod(w, "slate", V(x - 24, face + out * 2, z + tall / 2), V(x + 24, face + out * 2, z + tall / 2), 5)
            if not torn:  # floors of windows, the upper ones lit by the furnace
                windows(w, x - 19, x + 19, face + out * 3.2, 96, 156, out, 8.2, 0.3)
                windows(w, x - 19, x + 19, face + out * 3.2, 14, 40, out, 8.2, 0.05)
            w.block((48, 26, 162), move(x, y, 81))
        for x in (-72, 0, 72):  # doors for people at the foot, each with a gangway and its stair above
            door_at(w, x - 14, face + out * 3.4, 0, 90 * out)
        # The crane girder along the top, with stripes.
        w.box("slate", "steel", (248, 34, 14), move(0, y, 171), cut=1.5)
        w.box("ochre", "hazard", (248, 3, 5), move(0, y + out * 19, 171), cut=0.0)
        windows(w, -116, 116, y + out * 17.2, 171.5, 175.5, out, 8, 0.2)
    # The floor above, on girders: nothing hangs under 160.
    for x in (-108, -54, 0, 54, 108):
        w.box("slate", "steel", (11, 180, 13), move(x, -20, 171), cut=1)
        for y in (-100, 60):
            rod(w, "slate", V(x, y - 4 if y < 0 else y + 4, 150), V(x, y + (26 if y < 0 else -26), 167), 6)
    for x in (-99, -33, 33, 99):
        for y in (-106, -20, 66):
            w.box("slate", "slab" if x % 2 else "armor", (65, 84, 10), move(x, y, 183), cut=1.4)
    w.block((246, 246, 24), move(0, -20, 177))
    # Both mouths of the hall.
    for x in (-124, 124):
        w.box("ochre", "hazard", (6, 176, 16), move(x, -20, 170), cut=1.2)
        for y in (-92, 52):
            rod(w, "ochre", V(x, y, 164), V(x, y + (-13 if y < 0 else 13), 140), 6)
        for y in (-55, -20, 15):
            w.box("slate", "steel", (3, 4, 3), move(x + (3 if x > 0 else -3), y, 170), cut=0.0)
            w.box("orange", "plain", (1, 3, 2), move(x + (5 if x > 0 else -5), y, 170), cut=0.0)
    edge = [
        V(-121, -141, 188),
        V(-84, -141, 188),
        V(-42, -141, 188),
        V(0, -141, 188),
        V(42, -141, 188),
        V(84, -141, 188),
        V(121, -141, 188),
        V(121, -100, 188),
        V(121, -60, 188),
        V(121, -20, 188),
        V(121, 20, 188),
        V(121, 60, 188),
        V(121, 101, 188),
        V(63, 101, 188),
        V(0, 101, 188),
        V(-63, 101, 188),
        V(-121, 101, 188),
        V(-121, 60, 188),
        V(-121, 20, 188),
        V(-121, -20, 188),
        V(-121, -60, 188),
        V(-121, -100, 188),
        V(-121, -141, 188),
    ]
    rails(w, edge, skip=(4, 19))
    w.rod("ochre", edge[4] + V(0, 0, 1.24), edge[4] + V(5, -3, -6), 0.22)
    # A stair tower up the front, and a second one at the other mouth.
    zigzag(w, (64, -158.5, 0), -1, 188)
    zigzag(w, (-115, 106, 0), 1, 188)
    for x, y0, y1 in ((61, -159, -141), (-112, 101, 105)):  # gangways from the stair tops to the floor's edge
        w.face("slate", "steel", [V(x - 1, y0, 188), V(x + 1, y0, 188), V(x + 1, y1, 188), V(x - 1, y1, 188)], 0.0)
    for k, (x, high) in enumerate(((-58, 46), (-6, 100), (46, 152))):
        w.box("slate", "ribbed", (50, 13, high), move(x, -150, high / 2 - 2), cut=1)
        w.block((52, 20, high), move(x, -151, high / 2))
        windows(w, x - 22, x + 22, -156.6, 5, high - 5, -1)
        door_at(w, x - 18 + 36 * (k == 0), -156.8, 0)
        rails(w, [V(x - 24, -156, high - 1.5), V(x + 24, -156, high - 1.5)])
    # A cabin under the top of the stair, so that no mech gets caught between it and the winch house.
    w.box("slate", "calm", (48, 14, 154), move(95, -150, 75), (0.96, 1), cut=1)
    windows(w, 76, 114, -157.1, 17, 146, -1)
    door_at(w, 80, -159.3, 0)
    for z in (50, 102, 150):
        w.box("slate", "steel", (50, 17, 5), move(95, -150, z), cut=0.0)
    w.box("ochre", "hazard", (50, 18, 5), move(95, -150, 9), cut=0.0)
    w.block((50, 20, 154), move(95, -151, 77))


def furnace(w):
    """The body, the bustle pipe, the galleries and the stairs. It is drawn FAT times wider than the numbers below."""
    w.span = 28
    w.base = move(C.x, C.y) @ Matrix.Diagonal((FAT, FAT, 1, 1)) @ move(-C.x, -C.y)
    profile = [
        (80, 188),
        (80, 244),
        (84, 250),
        (98, 294),
        (101, 326),
        (96, 336),
        (67, 454),
        (56, 470),
        (56, 500),
        (42, 522),
        (26, 532),
    ]
    hole = lambda a, j: not (j in (5,) and 4.45 < a < 5.05) and not (j == 5 and 4.3 < a < 4.45)
    w.tube("orange", "armor", profile[:6], C_move(), 10, 3)
    # The shaft in four courses, one plate torn out of it.
    shaft = [(96 + (67 - 96) * i / 4, 336 + 118 * i / 4) for i in range(5)]
    torn = lambda a, j: not ((j == 1 and 4.28 < a < 5.02) or (j == 2 and 4.45 < a < 4.86))
    w.tube("orange", "armor", shaft, C_move(), 9, 3, keep=torn)
    w.tube("slate", "machine", [(r - 11, z) for r, z in shaft], C_move(), 9, 3)
    for a in (4.3, 4.52, 4.74, 4.96):
        rod(w, "orange", at(a, 88, 364), at(a, 74, 428), 4.5)
    for z, r in ((372, 84), (398, 78)):
        for a in (4.3, 4.52, 4.74):
            rod(w, "slate", at(a, r, z), at(a + 0.22, r, z), 4)
    w.box(
        "orange",
        "patched",
        (44, 4, 36),
        move(C.x, C.y) @ turn(math.degrees(5.06) - 90) @ move(0, 90, 362) @ turn(34, "Y") @ turn(16, "X"),
        (0.6, 1),
        cut=0.8,
    )
    w.tube("orange", "old", profile[6:], C_move(), 8, 4, caps="machine")
    # Ribs down the shaft.
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        if 4.2 < a < 5.1:
            continue
        rod(w, "orange", at(a, 98, 338), at(a, 69, 453), 5)
    for r, z, out, tall in (
        (80, 190, 9, 12),
        (80, 240, 6, 10),
        (98, 296, 7, 9),
        (100, 334, 8, 12),
        (81.5, 395, 6, 9),
        (67, 455, 8, 11),
        (56, 500, 9, 9),
    ):
        w.tube(
            "slate",
            "steel",
            [(r - 1, z - tall / 2), (r + out, z - tall / 2 + 2), (r + out, z + tall / 2 - 2), (r - 1, z + tall / 2)],
            C_move(),
            10,
            3,
        )
    # The bustle pipe and its nozzles.
    ring = [at(TAU * i / 24, 103, 270) for i in range(25)]
    sweep(w, "orange", ring, 14, 10, flange=4)
    for i in range(14):
        a = TAU * (i + 0.25) / 14
        sweep(
            w, "orange", bezier(at(a, 105, 262), at(a, 107, 232), at(a, 100, 222), at(a, 80, 216), 5), 5.5, 8, flange=0
        )
        collar(w, "slate", at(a, 86, 217), at(a, 79, 216), 6, 4, 8)
        rod(w, "slate", at(a, 101, 283), at(a, 90, 296), 3.5)
        if i % 2:
            w.box("ochre", "steel", (7, 9, 9), move(C.x, C.y) @ turn(math.degrees(a)) @ move(116, 0, 270), cut=0.8)
    for i in range(14):  # tap coolers on the hearth
        a = TAU * (i + 0.75) / 14
        w.box(
            "slate", "calm", (7, 20, 30), move(C.x, C.y) @ turn(math.degrees(a)) @ move(81, 0, 214), (0.8, 0.85), cut=1
        )
    gallery(w, 300, 98, 119, 20, gone=(17,))
    gallery(w, 408, 76, 104, 16)
    gallery(w, 496, 55, 90, 14, gone=(10,))
    stair(w, lambda z: 100, 190, 298, 2.5)
    stair(w, lambda z: 101 if z < 338 else 96 - (z - 336) * 0.246, 304, 406, 0.5)
    stair(w, lambda z: 96 - (z - 336) * 0.246, 412, 494, 2.4)
    w.base = Matrix()
    for z, d, tall in (
        (216, 164, 56),
        (270, 234, 28),
        (314, 200, 60),
        (367, 184, 46),
        (413, 162, 46),
        (463, 138, 54),
        (515, 104, 40),
    ):
        w.block((d * FAT, d * FAT, tall), move(C.x, C.y, z), "Cylinder")


def C_move():
    return move(C.x, C.y)


def top(w):
    meet = V(-14, -34, 620)
    for a in (0.7, 2.25, 3.75, 0.05):
        p0, p1 = at(a, 40, 510), at(a, 54, 566)
        pts = [p0, p0.lerp(p1, 0.5)] + bezier(p1, at(a, 62, 598), meet.lerp(at(a, 40, 626), 0.6), meet, 7)
        sweep(w, "orange", pts, 12, 10, flange=3)
        collar(w, "slate", p0, p0 + V(0, 0, 9), 13, 5)
        solid_along(w, p0, p1, 24)
        solid_along(w, p1, p1.lerp(meet, 0.75), 24)
    w.tube("orange", "vents", [(13, -18), (24, -10), (25, 10), (15, 19)], move(*meet), 4, 4, caps="steel")
    w.block((46, 46, 36), move(*meet), "Cylinder")
    for x in (-30, 26):  # bleeder stacks with their valve caps
        y = C.y + 30
        w.pipe("orange", "plain", (x, y, 515), (x, y, 646), 6.5, 2, 4, flange=44)
        w.tube("slate", "steel", [(5, 644), (12, 649), (12, 653), (3, 659)], move(x, y), 4, 3, caps="steel")
        rod(w, "slate", V(x, y, 600), V(x, y - 22, 622), 2)
        w.block((14, 14, 140), move(x, y, 586))
    # The head of the hoist: two posts and two sheaves.
    for y in (-66, -34):
        rod(w, "slate", V(62, y, 500), V(36, y - 4, 590), 7)
        rod(w, "slate", V(14, y, 522), V(36, y - 4, 590), 6)
    for x, y, z in ((36, -70, 590), (36, -40, 590)):
        wheel = move(x, y, z) @ turn(40) @ turn(90, "X")
        w.tube("ochre", "steel", [(15, -3), (19, -2), (19, 2), (15, 3)], wheel, 6, 3)
        w.tube("slate", "machine", [(5, -5), (5, 5)], wheel, 4, 3, caps="steel")
        for i in range(6):
            rod(w, "ochre", wheel @ turn(i * 60) @ V(4, 0, 0), wheel @ turn(i * 60) @ V(16, 0, 0), 2.4)
    rod(w, "slate", V(36, -74, 590), V(36, -36, 590), 5)
    w.block((40, 46, 90), move(38, -54, 558))
    # The one huge downcomer.
    down = bezier(meet, (-92, -94, 637), (-152, -152, 540), (-150, -150, 318), 24)
    sweep(w, "orange", down, 23, 14, flange=4)
    for i in range(0, 24, 4):
        solid_along(w, down[i], down[i + 4], 42)
    # A walk on top of it, and struts that hold it off the shaft.
    walk = [p + V(-7, 7, 23) for p in down[2:15]]
    rails(w, walk, skip=(7,))
    for i in (7, 12):
        rod(w, "slate", down[i] + V(10, 10, -16), at(3.9, 88 if i == 12 else 70, 410 if i == 12 else 492), 6)


def dust_catcher(w):
    D = move(-150, -150)
    w.tube("slate", "armor", [(39, -6), (39, 30), (36, 62), (39, 68)], D, 8, 3, caps="steel")
    for i in range(8):
        w.box("slate", "steel", (7, 11, 62), D @ turn(i * 45) @ move(37.5, 0, 30), (0.7, 0.8), cut=0.0)
    w.tube("ochre", "hazard", [(38, 50), (40, 51), (40, 55), (38, 56)], D, 8, 3)
    w.tube("slate", "old", [(9, 68), (13, 82), (45, 150)], D, 8, 3)
    for i in range(6):
        a = math.radians(i * 60 + 15)
        rod(
            w,
            "slate",
            V(-150 + math.cos(a) * 34, -150 + math.sin(a) * 34, 66),
            V(-150 + math.cos(a) * 43, -150 + math.sin(a) * 43, 156),
            7,
        )
    w.tube("bone", "armor", [(45, 150), (45, 206), (45, 262)], D, 8, 3)
    w.tube("orange", "old", [(45, 262), (27, 302), (24, 318), (20, 320)], D, 8, 3, caps="steel")
    for z in (152, 206, 262):
        w.tube("slate", "steel", [(44, z - 5), (49, z - 3), (49, z + 3), (44, z + 5)], D, 8, 3)
    w.tube("slate", "steel", [(45, 184), (62, 184), (62, 188), (45, 188)], D, 8, 2)
    rails(w, [V(-150 + math.cos(TAU * i / 16) * 61, -150 + math.sin(TAU * i / 16) * 61, 188) for i in range(17)])
    ladder(w, (-196, -150, 0), (-196, -150, 188), (0, 1, 0))
    for z in range(30, 190, 30):
        w.rod("slate", V(-196, -150, z), V(-188, -150, z), 0.4)
    for z in (70, 152, 262):  # small platforms with a rail
        rails(w, [V(-150 + math.cos(TAU * i / 16) * 50, -150 + math.sin(TAU * i / 16) * 50, z + 5) for i in range(17)])
    w.pipe("slate", "plain", (-150, -150, 10), (-150, -150, 70), 9, 2, 4)
    w.block((80, 80, 74), D @ move(0, 0, 35), "Cylinder")
    w.block((56, 56, 80), D @ move(0, 0, 112), "Cylinder")
    w.block((92, 92, 116), D @ move(0, 0, 206), "Cylinder")
    w.block((60, 60, 56), D @ move(0, 0, 292), "Cylinder")


def stoves(w):
    R = 38
    xs = (-105, -10, 85)
    for n, x in enumerate(xs):
        y = 150
        S = move(x, y)
        broken = n == 2
        rings = [(R, z) for z in (0, 62, 124, 186, 248, 310, 366)]
        ha = 0.95  # the hole faces out, to +x and +y

        def keep(a, j, ha=ha):
            if not broken:
                return True
            d = abs((a - ha + math.pi) % TAU - math.pi)
            if j == 5:
                return math.sin(a * 5) < 0.75 or d > 1.5
            return d > {2: 0.55, 3: 0.95, 4: 0.7}.get(j, 0) + 0.12 * math.sin(a * 13 + j)

        if broken:
            rings = [(R, 31 * k) for k in range(12)] + [(R, 366)]
            keep = lambda a, j, ha=ha: (
                (
                    j < 11
                    and abs((a - ha + math.pi) % TAU - math.pi)
                    > (0, 0, 0, 0, 0.35, 0.7, 0.6, 1.0, 0.9, 0.7, 0.4)[j] + 0.2 * math.sin(a * 13 + j * 2)
                )
                or (j == 11 and math.sin(a * 5) < 0.6)
            )
        w.tube("bone", "armor", rings, S, 7, 4, keep=keep)
        for z in (8, 124, 248, 362):
            if broken and z > 120:
                w.tube(
                    "slate",
                    "steel",
                    [(R - 1, z - 4), (R + 4.5, z - 2), (R + 4.5, z + 2), (R - 1, z + 4)],
                    S,
                    7,
                    4,
                    keep=lambda a, j: abs((a - ha + math.pi) % TAU - math.pi) > 0.7,
                )
            else:
                w.tube("slate", "steel", [(R - 1, z - 4), (R + 4.5, z - 2), (R + 4.5, z + 2), (R - 1, z + 4)], S, 7, 4)
        for i in range(8):
            a = TAU * (i + 0.3) / 8
            if broken and abs((a - ha + math.pi) % TAU - math.pi) < 1.15:
                continue
            w.bar(
                "bone",
                "steel",
                (x + math.cos(a) * (R + 1), y + math.sin(a) * (R + 1), 10),
                (x + math.cos(a) * (R + 1), y + math.sin(a) * (R + 1), 360),
                3.6,
            )
        w.tube("slate", "steel", [(R + 4, -6), (R + 4, 14), (R, 20)], S, 7, 4)
        w.tube(
            "ochre",
            "hazard",
            [(R + 0.5, 297), (R + 1.5, 298), (R + 1.5, 302), (R + 0.5, 303)],
            S,
            7,
            4,
            keep=lambda a, j: not broken or abs((a - ha + math.pi) % TAU - math.pi) > 1.1,
        )
        if broken:
            w.tube("slate", "machine", [(R - 15, 8), (R - 15, 174), (R - 15, 340)], S, 7, 3)
            w.tube("slate", "rust", [(R - 1, 340), (R - 1, 366)], S, 7, 4, inside=True)
            # the firebrick lining behind the hole, with ragged courses
            w.tube(
                "orange",
                "wall",
                [(R - 10, 124 + 6 * k) for k in range(32)],
                S,
                7,
                4,
                keep=lambda a, j: (
                    abs((a - ha + math.pi) % TAU - math.pi) < 1.15 + 0.1 * math.sin(a * 23 + j * 3)
                    and w.random.random() > 0.06
                ),
            )
            for k in range(45):  # the checkerwork seen from above
                a, r = w.random.uniform(0, TAU), math.sqrt(w.random.random()) * (R - 12)
                w.box(
                    "orange",
                    "rust",
                    (8, 8, w.random.uniform(5, 16)),
                    move(x + math.cos(a) * r, y + math.sin(a) * r, 342) @ turn(math.degrees(a)),
                    cut=0.0,
                )
            w.face(
                "slate",
                "machine",
                [(x - 26, y - 26, 340), (x + 26, y - 26, 340), (x + 26, y + 26, 340), (x - 26, y + 26, 340)],
                0.0,
            )
            for a, z, tip in (
                (ha - 1.0, 236, 38),
                (ha + 1.05, 210, -30),
                (ha + 0.3, 122, 130),
            ):  # torn plates that hang out
                w.box(
                    "bone",
                    "patched",
                    (3, 28, 44),
                    S
                    @ turn(math.degrees(a))
                    @ move(R + 5.5, 0, z)
                    @ turn(tip if abs(tip) < 90 else 34, "Y")
                    @ turn(tip * 0.4, "X"),
                    (1, 0.45),
                    cut=0.0,
                )
            for a in (0.35, 0.95, 1.6):  # bare bent bands of the shell
                p = V(x + math.cos(a) * R, y + math.sin(a) * R, 186)
                w.bar("slate", "steel", p, p + V(math.cos(a) * 9, math.sin(a) * 9, -34), 3)
            w.block((R * 2, R * 2, 372), S @ move(0, 0, 186), "Cylinder")
        else:
            dome = [(R, 366), (R + 1, 374), (36, 388), (29, 405), (18, 417), (7, 423)]
            w.tube("bone", "armor", dome, S, 7, 4, caps="steel")
            for i in range(7):
                a = TAU * i / 7
                for (r0, z0), (r1, z1) in zip(dome[1:], dome[2:]):
                    w.bar(
                        "slate",
                        "steel",
                        (x + math.cos(a) * r0, y + math.sin(a) * r0, z0),
                        (x + math.cos(a) * r1, y + math.sin(a) * r1, z1),
                        3,
                    )
            w.tube("slate", "machine", [(9, 420), (9, 432), (14, 433), (14, 438), (5, 442)], S, 4, 4, caps="steel")
            w.block((R * 2, R * 2, 386), S @ move(0, 0, 193), "Cylinder")
            w.block((50, 50, 40), S @ move(0, 0, 404), "Cylinder")
        # A platform near the top, and a valve on the branch.
        deck = 322
        if not broken:
            w.tube("slate", "steel", [(R, deck), (R + 16, deck), (R + 16, deck + 4), (R, deck + 4)], S, 7, 4)
            rails(
                w,
                [
                    V(x + math.cos(TAU * i / 14) * (R + 15.5), y + math.sin(TAU * i / 14) * (R + 15.5), deck + 4)
                    for i in range(15)
                ],
            )
            door(w, S @ turn(90) @ move(R + 0.6, 0, deck + 4) @ METER, "slate")
        if not broken:  # a ladder up the back
            ladder(w, (x, y + R + 5, 0), (x, y + R + 5, 326), (1, 0, 0))
            door(w, S @ turn(90) @ move(R + 4.5, 9, 0) @ METER, "slate")
        sweep(w, "orange", [V(x, y - R + 4, 236), V(x, 104, 236), V(x, 98, 236)], 11, 10, flange=2)
        valve(w, V(x, 102, 236), V(0, 0, 1))
    # The hot blast main behind the furnace, into the bustle pipe.
    main = [V(x, 96, 236) for x in range(-112, 93, 17)]
    sweep(w, "orange", main, 13, 10, flange=4)
    solid_along(w, main[0], main[-1], 26)
    sweep(w, "orange", bezier((0, 96, 236), (0, 112, 262), (0, 112, 272), (0, 88, 270), 8), 12, 10, flange=4)
    # Walks from stove to stove, one broken off.
    for x0, x1, sag in ((-51, -64, 0), (44, 31, -46)):
        x0, x1 = sorted((x0, x1))
        a, b = V(x0 - 8, 150, 326), V(x1 + 8, 150, 326 + sag)
        w.bar("slate", "steel", a, b, 2, 5)
        for side in (-2.5, 2.5):
            rails(w, [a + V(0, side, 1), b + V(0, side, 1)])
            w.bar("slate", "steel", a + V(0, side, -6), b + V(0, side, -6), 1.2)
            for k in range(5):
                w.rod("slate", a.lerp(b, k / 4) + V(0, side, 0), a.lerp(b, k / 4) + V(0, side, -6), 0.6)
    # The dome that slid off, lying beside its stove.
    fallen = move(162, 146, 30) @ turn(80) @ turn(110, "Y") @ move(0, 0, -24)
    dome = [(R, 0), (R + 1, 8), (36, 22), (29, 39), (18, 51), (7, 57)]
    w.tube("bone", "armor", dome, fallen, 7, 4, caps="steel", keep=lambda a, j: not (j == 2 and 1.0 < a < 1.9))
    w.tube("bone", "rust", [(r - 3, z) for r, z in dome], fallen, 7, 4, inside=True)
    w.tube("slate", "steel", [(R - 4, -5), (R + 4.5, -3), (R + 4.5, 3), (R - 4, 5)], fallen, 7, 4)
    for i in range(7):
        a = TAU * i / 7
        for (r0, z0), (r1, z1) in zip(dome[1:], dome[2:]):
            w.bar(
                "slate",
                "steel",
                fallen @ V(math.cos(a) * r0, math.sin(a) * r0, z0),
                fallen @ V(math.cos(a) * r1, math.sin(a) * r1, z1),
                3,
            )
    w.tube("slate", "machine", [(9, 54), (9, 66), (14, 68), (5, 74)], fallen, 4, 4, caps="steel")
    w.block((70, 70, 56), move(161, 146, 30), "Cylinder")
    for k in range(34):
        x, y = w.random.uniform(128, 190), w.random.uniform(180, 192) if k % 2 else w.random.uniform(104, 120)
        w.box(
            "orange",
            "plain",
            (3.2, 2, 1.6),
            move(x, y, w.random.uniform(0, 2)) @ turn(w.random.uniform(0, 180)) @ turn(w.random.uniform(-25, 25), "X"),
            cut=0.0,
        )


def valve(w, p, up):
    """A valve: a body between flanges, a stem, a small platform with its rail and a handwheel for a person."""
    w.box("slate", "steel", (18, 30, 30), move(*p), (0.8, 0.8), cut=2)
    top_ = p + up * 15
    w.rod("slate", top_, top_ + up * 2.4, 0.5)
    w.tube("ochre", "steel", [(0.9, -0.2), (1.2, 0), (0.9, 0.2)], move(*(top_ + up * 2.4)), 3, 2)
    rails(w, [top_ + V(*c, 0) for c in ((-6, -10), (6, -10), (6, 10), (-6, 10), (-6, -10))])


def gas_main(w):
    pts = [V(-150, -112, 250)] + bezier((-150, -100, 250), (-170, -85, 250), (-172, -70, 250), (-172, -40, 250), 5)
    pts += [V(-172, y, 250) for y in (0, 40, 80, 110)] + bezier(
        (-172, 118, 250), (-172, 145, 250), (-160, 150, 250), (-138, 150, 250), 5
    )
    sweep(w, "orange", pts, 15, 10, flange=4)
    for a, b in ((0, 4), (4, 6), (6, 10), (10, len(pts) - 1)):
        solid_along(w, pts[a], pts[b], 28)
    for y in (-60, 60):  # brackets from the hall
        w.bar("slate", "steel", (-121, y, 176), (-172, y, 234), 7)
        w.bar("slate", "steel", (-121, y, 234), (-176, y, 234), 7)
        w.bar("slate", "steel", (-121, y, 172), (-121, y, 236), 8)
    valve(w, V(-172, 20, 250), V(0, 0, 1))


def bridge_piece(w, p, q, ragged=(), wide=42, deep=34):
    """A length of the hoist bridge: two side girders, ties, and the two rails of the skip."""
    d = q - p
    n = max(1, round(d.length / 34))
    side = d.cross(Z).normalized()
    up = side.cross(d).normalized()
    if up.z < 0:
        up = -up
    pt = lambda t, s, h: p + d * t + side * (s * wide / 2) + up * h
    for s in (-1, 1):
        w.bar("ochre", "calm", pt(0, s, 0), pt(1, s, 0), 8)
        w.bar("ochre", "calm", pt(0, s, deep), pt(1 - (0.14 if (s > 0 and "end" in ragged) else 0), s, deep), 7)
        for i in range(n + 1):
            t = i / n
            if not (s > 0 and "end" in ragged and i == n):
                w.bar("slate", "steel", pt(t, s, 0), pt(t, s, deep), 4)
            if i < n:
                a, b = (0, deep) if i % 2 else (deep, 0)
                w.bar("slate", "steel", pt(t, s, a), pt((i + 1) / n, s, b), 3.4)
        # A walk beside the skip rails, with a thin rail for people.
        end = 0.86 if (s > 0 and "end" in ragged) else 1
        w.bar("ochre", "calm", pt(0, s * 1.06, 4), pt(end, s * 1.06, 4), 1.2, 1.6)
        rails(w, [pt(0, s * 1.1, 4.6), pt(end, s * 1.1, 4.6)])
        w.bar("ochre", "steel", pt(0, s * 0.5, 7), pt(1, s * 0.5, 7), 3.6)
    for i in range(int(d.length / 13) + 1):
        t = min(1, i * 13 / d.length)
        w.bar("slate", "steel", pt(t, -1, 3), pt(t, 1, 3), 3.2)
    for i in range(n + 1):
        w.bar("slate", "steel", pt(i / n, -1, -2), pt(i / n, 1, -2), 5)
    return pt


def hoist(w):
    foot, head = V(148, -154, 4), V(34, -52, 540)
    on = lambda t: foot.lerp(head, t)
    bend = on(0.38)
    end = on(0.56)
    upper = on(0.82)
    low = V(188, -112, 322)  # the broken length above the break swung out and hangs from what is left at the top
    bridge_piece(w, foot, end, ragged=("end",))
    bridge_piece(w, upper + V(6, -4, -6), low, ragged=("end",))
    pt = bridge_piece(w, head, upper, ragged=("end",))
    for p, q in ((foot, end), (upper, low), (upper, head)):  # the girders stand on the outer side of their line
        d = (q - p).normalized()
        up = d.cross(Z).normalized().cross(d)
        up = up if up.z > 0 else -up
        solid_along(w, p + up * 17, q + up * 17, 48, 36)
    for s in (-1, 1):  # torn rails and cables
        w.bar("ochre", "steel", pt(1, s * 0.5, 7), pt(1, s * 0.5, 7) + V(8 * s, -6, -34 - 8 * s), 3.6)
        w.bar("slate", "steel", pt(1, s, 0), pt(1, s, 0) + V(16, -10 * s, -28), 5)
        w.bar("slate", "steel", V(36, -55 + s * 15, 588), low.lerp(upper, 0.2) + V(s * 8, s * 16, 26), 2.4)  # cables
        w.bar("ochre", "steel", end + V(s * 9, s * 11, 8), end + V(8 * s + 6, s * 14, -40 - 14 * s), 3.6)
    w.bar("slate", "steel", head + V(0, 0, 30), V(10, -38, 500), 7)
    # The skip car, stuck on the lower part.
    d = (end - foot).normalized()
    side = d.cross(Z).normalized()
    up = side.cross(d).normalized()
    if up.z < 0:
        up = -up
    frame = Matrix.Translation(on(0.5) + up * 14) @ Matrix((d, side, up)).transposed().to_4x4() @ turn(14, "X")
    w.box("ochre", "calm", (18, 11, 9), frame, (1.15, 1.2), cut=0.6)
    w.box("slate", "machine", (16, 9, 1), frame @ move(0, 0, 5), cut=0.0)
    for x in (-6, 6):
        for y in (-7, 7):
            w.tube("slate", "steel", [(3, -1), (3, 1)], frame @ move(x, y, -4) @ turn(90, "X"), 4, 2, caps="steel")
    # Where it rests on the cast house roof.
    w.box("slate", "steel", (30, 34, bend.z - 188), move(bend.x, bend.y, (bend.z + 188) / 2), (0.7, 0.7), cut=1.2)
    for dx, dy in ((-18, -18), (18, -18), (18, 18), (-18, 18)):
        rod(w, "slate", V(bend.x + dx, bend.y + dy, 188), V(bend.x, bend.y, bend.z + 4), 5)
    # The winch house at the foot.
    w.armor("slate", (56, 54, 74), move(146, -150, 33), (0.88, 0.88), holes=0.0)
    w.box("ochre", "hazard", (60, 58, 5), move(146, -150, 5), cut=1.2)
    windows(w, 126, 166, -176.3, 10, 66, -1, 8.2)
    door_at(w, 160, -177.6, 0)
    rails(w, [V(122, -174, 70.5), V(170, -174, 70.5), V(170, -126, 70.5), V(122, -126, 70.5), V(122, -174, 70.5)])
    for y in (-178, -150):
        w.tube(
            "ochre",
            "steel",
            [(15, -3), (18, 0), (15, 3)],
            move(130, y + 14, 82) @ turn(-40) @ turn(90, "X"),
            4,
            3,
            caps="machine",
        )
    w.block((58, 54, 80), move(146, -150, 38))


def litter(w):
    """What fell off: a shell plate, a length of pipe, a bent girder."""
    plate = move(-56, -181, 9) @ turn(14) @ turn(9, "X")
    w.box("orange", "patched", (62, 24, 5), plate, (0.8, 0.9), cut=1.2)
    w.box("orange", "armor", (30, 22, 5), plate @ move(38, 0, 6) @ turn(-28, "Y"), (0.6, 0.8), cut=1.2)
    w.block((66, 26, 12), plate)
    lying = move(30, -178, 14) @ turn(-5) @ turn(90, "Y")
    w.tube("orange", "old", [(15, -28), (15, 0), (15, 28)], lying, 4, 3)
    w.tube("slate", "rust", [(12, -28), (12, 28)], lying, 4, 3, inside=True)
    for z in (-28, 4):
        w.tube("slate", "steel", [(14, z - 3), (19, z - 1), (19, z + 2), (14, z + 4)], lying, 4, 3)
    w.block((30, 30, 58), lying, "Cylinder")
    for p, q in (((92, -190, 3), (126, -184, 6)), ((126, -184, 6), (144, -160, 30))):
        w.bar("slate", "rust", p, q, 8)


def foot(w):
    """What people left at its foot: lamps, cars and freight containers, clear of the way through. None of it is solid: a mech steps over it."""
    for x, y in ((-112, -172), (-28, -172), (24, -166), (122, -184), (-130, 118), (130, 100), (-192, -112), (118, 168)):
        street_lamp(w, x, y)
    for k, (x, y, t) in enumerate(((-74, -186, 8), (-62, -188, 3), (8, -190, -6), (108, -186, 12), (-135, 100, 96))):
        car(
            w,
            ("teal", "bone", "ochre", "slate", "red")[k].replace("teal", "slate").replace("red", "orange"),
            move(x, y) @ turn(t) @ METER,
        )
    for x, y, z, t in ((-100, -188, 0, 2), (-100, -188, 2.96, 2), (66, -190, 0, -4)):
        frame = move(x, y, z + 1.5) @ turn(t)
        w.box("bone" if z else "orange", "ribbed", (13.9, 2.8, 2.96), frame, ends="doors")


def landmark():
    w = Wreck("BlastFurnace", seed=21, base=Matrix(), span=14)
    w.trim = 0.0  # no cut edges: nobody sees 1 stud of bevel on a giant, and they cost a third of the triangles
    w.span = 20
    cast_house(w)
    furnace(w)
    w.span = 30
    top(w)
    dust_catcher(w)
    stoves(w)
    gas_main(w)
    hoist(w)
    w.span = 14
    litter(w)
    foot(w)
    for x, y in ((-172, -30), (-170, 55), (168, -40), (170, 50), (-12, -190), (-98, -186)):
        w.spot(x, y)
    return w
