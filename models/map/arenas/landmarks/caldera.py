"""A giant drill rig that stands over a lake of lava like a jack-up platform: four racked legs, a deep deck and a tall
derrick. Real references: https://www.rigzone.com/training/insight?insight_id=339 (jack-up legs, jacking houses, cantilever
deck), https://modalpoint.com/blog/jack-up-rig-anatomy (helideck, cranes, flare, pipe deck),
https://en.wikipedia.org/wiki/Kola_Superdeep_Borehole (a tall clad derrick over one very deep hole)."""

import math
from wrecks import *
from mathutils import Vector, Matrix

UNDER, TOP = 225, 280  # the deck
LEG = 150  # the legs stand at x and y of plus and minus this
SAG = (
    Matrix.Translation((-100, -100, 252))
    @ Matrix.Rotation(math.radians(7), 4, Vector((1, -1, 0)).normalized())
    @ Matrix.Translation((100, 100, -252))
)
FOOT, HEAD, H0, H1 = TOP, 696, 65, 23  # the derrick: bottom, top and half width at both


def ring(w, paint, kind, z0, z1, r, frame=Matrix(), panels=6, faces=4, caps=None):
    was, w.span = w.span, 60
    w.tube(paint, kind, [(r, z0), (r, z1)], frame, panels, faces, caps=caps)
    w.span = was


def rod(w, paint, p, q, r, sides=8, caps=None, kind="plain"):
    """A plain run of pipe in one length, which costs few triangles. Its ends are inside something else or capped."""
    was, w.span = w.span, 400
    w.tube(paint, kind, [(r, 0), (r, (Vector(q) - Vector(p)).length)], along(p, q), 1, sides, caps=caps)
    w.span = was


def meters(points):
    """Studs as meters, for the kit's people-sized parts."""
    return [METER.inverted() @ Vector(p) for p in points]


def rail_(w, points, paint="bone", gap=16.0, frame=Matrix()):
    rail(w, paint, meters([frame @ Vector(p) for p in points]), METER, gap, bars=1)


def flight(w, p, q, paint="bone", wide=1.6):
    """A stair as one closed sloped beam with two thin rails."""
    p, q = Vector(p), Vector(q)
    d = q - p
    side = Vector((-d.y, d.x, 0)).normalized() * wide / 2
    w.bar("slate", "steel", p, q, wide, 0.5)
    for s in (-1, 1):
        w.rod(paint, p + side * s + Vector((0, 0, 1.4)), q + side * s + Vector((0, 0, 1.4)), 0.2)
        for t in (0.0, 1.0):
            w.rod(paint, p.lerp(q, t) + side * s, p.lerp(q, t) + side * s + Vector((0, 0, 1.4)), 0.2)


def zigzag(w, f, low, high, run=12.0, rise=12.0, paint="bone"):
    """A stair tower: flights to and fro in front of the frame's X-Z plane (+Y is away from the wall), with landings."""
    n = max(1, round((high - low) / rise))
    for i in range(n):
        a, b = low + (high - low) * i / n, low + (high - low) * (i + 1) / n
        way = 1 if i % 2 else -1
        y = 1.2 if i % 2 else 3.4
        flight(w, f @ Vector((-run / 2 * way, y, a)), f @ Vector((run / 2 * way, y, b)), paint)
        w.box("slate", "steel", (2.4, 4.8, 0.4), f @ move((run / 2 + 1) * way, 2.3, b), bare="b")
    for x in (-run / 2 - 2.4, run / 2 + 2.4):
        w.rod("slate", f @ Vector((x, 4.6, low)), f @ Vector((x, 4.6, high + 1.4)), 0.5)


def door_(w, frame):
    """A person's door in a wall that faces +X of the frame."""
    door(w, frame @ METER, "slate")


def lamp_(w, x, y, turned=0.0, z=0.0):
    here = move(x, y, z) @ turn(turned)
    w.rod("slate", here @ Vector((0, 0, -1)), here @ Vector((0, 0, 10.4)), 0.45)
    w.rod("slate", here @ Vector((0, 0, 10.4)), here @ Vector((2.6, 0, 10.9)), 0.3)
    w.box("bone", "calm", (1.4, 0.6, 0.4), here @ move(2.8, 0, 10.8))


def lifeboat(w, f):
    """A closed lifeboat, 11 m long, hung from two davits. It lies along X, and +Y is away from the rig."""
    w.box("orange", "calm", (12.6, 4, 2), f @ move(0, 0, 0), (1.0, 1.0), cut=0.0)
    w.box("orange", "calm", (10, 3.2, 1.6), f @ move(0, 0, -1.8) @ turn(180, "X"), (0.8, 0.5), bare="b")
    w.box("orange", "calm", (10.5, 3.6, 1.8), f @ move(0, 0, 1.9), (0.7, 0.55), bare="b")
    w.box("slate", "machine", (2.2, 2.2, 1), f @ move(2.4, 0, 3.2), bare="b")
    for x in (-5, 5):
        w.rod("slate", f @ Vector((x, -5, 9)), f @ Vector((x, 0.5, 9)), 0.6)
        w.rod("slate", f @ Vector((x, 0, 9)), f @ Vector((x, 0, 2)), 0.2)


def ladder(w, paint, p, q, side, wide=0.7):
    p, q, s = Vector(p), Vector(q), Vector(side).normalized() * wide / 2
    for k in (-1, 1):
        w.rod(paint, p + s * k, q + s * k, 0.2)
    for i in range(int((q - p).length // 3)):
        a = p + (q - p).normalized() * (i * 3 + 1.5)
        w.rod(paint, a - s, a + s, 0.12)


def leg_piece(w, x, y, z0, z1, teeth=True):
    """A stretch of a racked leg: a plated core, four chords, their racks and crossed braces on every side."""
    high = z1 - z0
    w.box("slate", "machine", (42, 42, high), move(x, y, (z0 + z1) / 2), cut=0.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(w, "slate", (x + sx * 26, y + sy * 26, z0), (x + sx * 26, y + sy * 26, z1), 8.5, 8)
            for i in range(int((high - 8) // 29)):
                w.box("slate", "calm", (7, 6, 7), move(x + sx * 33.5, y + sy * 26, z0 + 9 + i * 29), (0.8, 1), cut=0.0)
    n = max(1, round(high / 72))
    for side in range(4):
        f = move(x, y) @ turn(side * 90)
        for i in range(n):
            a, b = z0 + i * high / n, z0 + (i + 1) * high / n
            w.bar("slate", "calm", f @ Vector((28, -22, a + 4)), f @ Vector((28, 22, b - 4)), 5, 4)
            w.bar("slate", "calm", f @ Vector((28, 22, a + 4)), f @ Vector((28, -22, b - 4)), 5, 4)
            w.box("slate", "calm", (7, 16, 16), f @ move(29, 0, (a + b) / 2) @ turn(45, "X"), cut=0.0)


def legs(w):
    for x in (-LEG, LEG):
        for y in (-LEG, LEG):
            sagged = x < 0 and y < 0
            top = 214 if sagged else UNDER + 6
            leg_piece(w, x, y, -40, top)
            # Armored sleeves: the foot, one band in the middle and the collar under the deck.
            for z, tall in ((2, 56), (92, 30), (172, 34)):
                for side in range(4):
                    f = move(x, y, z) @ turn(side * 90)
                    w.box("slate", "shell", (9, 60, tall), f @ move(32, 0, 0), (0.9, 0.94), cut=1.8, sides="plain")
                    w.box("slate", "steel", (4, 44, 5), f @ move(35, 0, tall / 2 - 7), cut=0.0)
            w.box("bone", "hazard", (74, 74, 5), move(x, y, 32), (0.95, 0.95))
            # A landing round the foot, with its door and lamps.
            w.box("slate", "steel", (86, 86, 1.2), move(x, y, 36), bare="")
            rail_(w, [(x + a, y + b, 36.6) for a, b in ((-42, -42), (42, -42), (42, 42), (-42, 42), (-42, -42))])
            for side in range(4):
                f = move(x, y) @ turn(side * 90)
                if side % 2:
                    door_(w, f @ move(37, 33, 36.6))
                lamp_(w, *(f @ Vector((41, -38, 0))).xy, side * 90, 36.6)
            w.block((72, 72, top + 40), move(x, y, (top - 40) / 2))
    # Braces between the legs, all high over the mechs, and struts up to the deck.
    for side in range(4):
        f = turn(side * 90)
        sag = side in (0, 3)
        w.pipe("slate", "plain", f @ Vector((-115, -150, 184)), f @ Vector((115, -150, 184)), 8, 1, 8)
        for k in (-1, 1):
            rod(w, "slate", f @ Vector((k * 116, -150, 178)), f @ Vector((k * 52, -150, 220)), 6.5, 8)
            rod(w, "slate", f @ Vector((0, -150, 186)), f @ Vector((k * 50, -150, 220)), 4.5, 6)
            w.box("slate", "calm", (26, 6, 24), f @ move(k * 103, -150, 190), (0.6, 1), cut=0.0)
        w.block((230, 16, 16), f @ move(0, -150, 184))


def access(w):
    for x, y, t in ((-LEG, -LEG, 180), (LEG, -LEG, 180), (LEG, LEG, 0), (-LEG, LEG, 0)):
        sagged = x < 0 and y < 0
        f = move(x, y + (-37 if t else 37)) @ turn(t)
        zigzag(w, f, 36, 200 if sagged else UNDER)
    for side in (0, 1, 2, 3):
        f = turn(side * 90)
        w.box("slate", "steel", (228, 4, 0.5), f @ move(0, -159, 186), bare="")
        rail_(w, [(-114, -161, 186.3), (114, -161, 186.3)], frame=f)
        if side in (1, 2):
            flight(w, f @ Vector((-60, -162, 186.3)), f @ Vector((-12, -162, 222)))


def jack_houses(w):
    """The houses that hold the legs, and what is left of the legs above the deck."""
    for x, y, high in ((150, 150, 408), (-150, 150, 384), (150, -150, 352)):
        for side in range(4):
            f = move(x, y) @ turn(side * 90)
            w.box("bone", "shell", (9, 76, 46), f @ move(38, 0, TOP + 21), (0.85, 0.82), cut=1.8, sides="plain")
            w.box("slate", "calm", (12, 14, 58), f @ move(40, 0, TOP + 20), (0.7, 0.6), (-2, 0), cut=0.0)
            for k in (-24, 24):
                ring(w, "red", "machine", -5, 5, 6, f @ move(45, k, TOP + 20) @ turn(90, "Y"), 1, 8, "steel")
        for side in range(4):
            f = move(x, y) @ turn(side * 90)
            if side % 2:
                door_(w, f @ move(43, 29, TOP + 0.6))
            w.box("slate", "steel", (6, 86, 0.6), f @ move(45, 0, TOP + 44.6), bare="")
            rail_(w, [f @ Vector((47.6, -43, TOP + 45)), f @ Vector((47.6, 43, TOP + 45))])
        zigzag(w, move(x, y - 43) @ turn(180), TOP, TOP + 45)
        w.block((84, 84, 48), move(x, y, TOP + 23))
        leg_piece(w, x, y, TOP, high)
        w.box("slate", "steel", (68, 68, 9), move(x, y, high + 3), (0.84, 0.84), cut=1.6)
        w.box("bone", "hazard", (40, 40, 12), move(x, y, high + 12), (0.7, 0.7), cut=1.2)
        ring(w, "red", "calm", high + 17, high + 27, 6, move(x, y), 3, 4, "steel")
        w.block((68, 68, high - TOP - 40), move(x, y, (high + TOP + 50) / 2))
    # The fourth leg snapped: a jagged stump through the sagged corner.
    base = w.base
    w.base = SAG
    for side in range(4):
        f = move(-150, -150) @ turn(side * 90)
        w.box("bone", "shell", (9, 70, 22), f @ move(36, 0, TOP + 9), (0.85, 0.85), cut=1.6, sides="plain")
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        p = Vector((-150 + sx * 26, -150 + sy * 26, TOP - 8))
        high = (44, 22, 58, 30)[i]
        w.pipe("slate", "plain", p, p + Vector((sx * 3, -sy * 2, high)), 8.5, 2, 5)
        w.bar("slate", "rust", p + Vector((sx * 3, -sy * 2, high)), p + Vector((sx * 15, sy * 4, high + 16)), 6, 3)
    w.block((72, 72, 40), move(-150, -150, TOP + 18))
    w.base = base
    # The piece that broke off lies over the deck behind it.
    a, b = Vector((-92, -128, TOP + 16)), Vector((28, -112, TOP + 36))
    w.truss("slate", a, b, 36, 34, 6)
    for k in (-1, 1):
        w.bar("slate", "rust", b + Vector((0, k * 16, 10)), b + Vector((22, k * 27, 26 * k)), 5, 3)
    w.block((44, 44, (b - a).length), along(a, b) @ move(0, 0, (b - a).length / 2))


def deck_slab(w, x0, x1, y0, y1, edges=""):
    """A piece of the deck: a plated top over deep girders, with a plated side on every outer edge ('swen')."""
    cx, cy, wide, deep = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    nx, ny = max(1, round(wide / 66)), max(1, round(deep / 66))
    w.box("slate", "machine", (wide - 8, deep - 8, 34), move(cx, cy, 250), cut=0.0)
    for i in range(nx):
        for j in range(ny):
            w.box(
                "slate",
                "old" if (i * 3 + j) % 4 == 0 else "shell",
                (wide / nx - 2, deep / ny - 2, 10),
                move(x0 + (i + 0.5) * wide / nx, y0 + (j + 0.5) * deep / ny, TOP - 6 + ((i + j) % 2) * 1.2),
                cut=1.2,
                sides="plain",
            )
    # Girders under it.
    for i in range(nx + 1):
        x = min(max(x0 + i * wide / nx, x0 + 5), x1 - 5)
        w.box("slate", "steel", (8, deep - 6, 12), move(x, cy, 229), cut=0.0)
        w.box("slate", "steel", (13, deep - 6, 3), move(x, cy, 223), cut=0.0)
    for j in range(ny + 1):
        y = min(max(y0 + j * deep / ny, y0 + 5), y1 - 5)
        w.box("slate", "steel", (wide - 6, 7, 9), move(cx, y, 230), cut=0.0)
    for side in edges:
        along_x = side in "sn"
        long = wide if along_x else deep
        out = {
            "s": move(cx, y0) @ turn(-90),
            "n": move(cx, y1) @ turn(90),
            "w": move(x0, cy) @ turn(180),
            "e": move(x1, cy),
        }[side]
        n = max(1, round(long / 48))
        for i in range(n):
            at = (i + 0.5) * long / n - long / 2
            paint = "bone" if i % 3 else "slate"
            was, w.span = w.span, 14
            if i % 3 == 1:  # a stretch of the deck's side is a house front, floor over floor
                w.box("bone", "front", (7, long / n - 3, 40), out @ move(-1.6, at, 250), bare="btw")
            else:
                w.span = was
                w.box(paint, "shell", (7, long / n - 3, 40), out @ move(-2, at, 250), sides="plain")
            w.span = was
            w.box("slate", "calm", (9, 6, 52), out @ move(-1, at - long / n / 2 + 3, 252), cut=0.0)
            for z in (242.5, 258) if i % 3 != 1 else ():
                w.box("slate", "machine", (0.6, long / n - 9, 2), out @ move(1.8, at, z), bare="bt")
            if i % 3 == 0 and side in "sn":
                door_(w, out @ move(2, at + 8, 232))
            if i % 2 == 0:
                lamp_(w, *(out @ Vector((-6, at, 0))).xy, 0, TOP)
        w.box("red", "calm", (10, long, 7), out @ move(-1, 0, TOP - 4), cut=1.0)
        w.box("slate", "calm", (12, long, 6), out @ move(-2, 0, 229), cut=1.0)
        rod(w, "red", out @ Vector((7, -long / 2 + 6, 237)), out @ Vector((7, long / 2 - 6, 237)), 3.6, 6, "steel")
        rail_(w, [out @ Vector((-1, -long / 2 + 3, TOP)), out @ Vector((-1, long / 2 - 3, TOP))])
        w.box("slate", "steel", (5, long - 6, 0.6), out @ move(5, 0, 231), bare="")
        rail_(w, [out @ Vector((7.2, -long / 2 + 3, 231.3)), out @ Vector((7.2, long / 2 - 3, 231.3))])
    w.block((wide, deep, 55), move(cx, cy, 252.5))


def deck(w):
    w.span = 70
    deck_slab(w, -100, -26, -200, 200, "sn")
    deck_slab(w, 26, 200, -200, 200, "sen")
    deck_slab(w, -26, 26, 26, 200, "n")
    deck_slab(w, -26, 26, -200, -26, "s")
    deck_slab(w, -200, -100, -100, 200, "wn")
    base = w.base
    w.base = SAG
    deck_slab(w, -200, -102, -200, -102, "sw")
    w.base = base
    w.span = 30
    # Cables and a hose that were torn out of the corner.
    for x, y, z in ((-192, -122, 207), (-188, -108, 212), (-120, -188, 210)):
        p = SAG @ Vector((x, y, 232))
        q = p + Vector((w.random.uniform(-14, -4), w.random.uniform(-10, 4), -w.random.uniform(36, 62)))
        w.bar("red", "rust", p, q, 3)
        w.box("red", "steel", (7, 7, 9), move(*q), (0.7, 0.7), cut=0.0)
    # Torn steel along the break.
    for i in range(9):
        t = -196 + i * 11.5 + w.random.uniform(-3, 3)
        for p, q in (
            (
                (-101, t, 262),
                (-101 - w.random.uniform(10, 28), t + w.random.uniform(-8, 8), 262 - w.random.uniform(8, 34)),
            ),
            (
                (t, -101, 250),
                (t + w.random.uniform(-8, 8), -101 - w.random.uniform(10, 24), 250 - w.random.uniform(8, 30)),
            ),
        ):
            w.bar("red", "rust", p, q, 3.4, 5)
    for p, q in (((-100, -188, 278), (-134, -192, 292)), ((-188, -100, 279), (-197, -134, 270))):
        w.bar("slate", "rust", p, q, 7, 12, cut=0.8)


def half(z):
    return H0 + (H1 - H0) * (z - FOOT) / (HEAD - FOOT)


def side(k, u, z, out=0.0):
    """A point on face k of the derrick (0 south, then east, north, west), u from -1 to 1 across it."""
    h = half(z)
    return turn(k * 90) @ Vector((u * h, -h - out, z))


def cladding(w, k, z0, z1, paint="orange", torn=None):
    """Ribbed wind wall on one face, in three strips. `torn` cuts the strips to these (low, high) shares of the height."""
    for i in range(3):
        u0, u1 = -0.96 + i * 0.64, -0.96 + (i + 1) * 0.64 - 0.04
        parts = [(0, 1, 1)] if torn is None else torn[i]
        for a, b, b2 in parts:
            la, hb, hb2 = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b, z0 + (z1 - z0) * b2
            q = [side(k, u0, la, 6), side(k, u1, la, 6), side(k, u1, hb2, 6), side(k, u0, hb, 6)]
            w.face(paint, "ribbed", q, 0.0)
            back = [side(k, u1, la, 3.5), side(k, u0, la, 3.5), side(k, u0, hb, 3.5), side(k, u1, hb2, 3.5)]
            w.face(paint, "rust", back, 0.0)
            for p, r in ((q[0], q[1]), (q[1], q[2]), (q[3], q[2]), (q[0], q[3])):
                w.bar(paint, "calm", p, r, 2.6)
            if hb - la > 34:
                w.bar(
                    paint, "calm", side(k, u0, (la + min(hb, hb2)) / 2, 7), side(k, u1, (la + min(hb, hb2)) / 2, 7), 3
                )


def derrick(w):
    levels = [FOOT, 352, 418, 478, 533, 583, 629, 667, HEAD]
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for sx, sy in corners:
        p, q = Vector((sx * H0, sy * H0, FOOT)), Vector((sx * H1, sy * H1, HEAD))
        w.bar("orange", "calm", p, q, 11, cut=1.2)
        w.block((11, 11, (q - p).length), along(p, q) @ move(0, 0, (q - p).length / 2))
        w.box(
            "orange", "shell", (24, 24, 26), move(sx * 64, sy * 64, FOOT + 12), (0.7, 0.7), (-sx * 2, -sy * 2), cut=1.6
        )
    for j, z in enumerate(levels):
        for k in range(4):
            w.bar("orange", "calm", side(k, -1, z), side(k, 1, z), 7)
            if j + 1 < len(levels):
                z1 = levels[j + 1]
                w.bar("orange", "calm", side(k, -1, z), side(k, 1, z1), 4.4)
                w.bar("orange", "calm", side(k, 1, z), side(k, -1, z1), 4.4)
                w.box(
                    "orange",
                    "calm",
                    (13, 4, 13),
                    along(side(k, -1, (z + z1) / 2), side(k, 1, (z + z1) / 2))
                    @ move(0, 0, half((z + z1) / 2))
                    @ turn(45, "Y"),
                    cut=0.6,
                )
    # The wind walls. A big piece is torn off the south face.
    cladding(w, 2, 310, 418)
    cladding(w, 3, 310, 418)
    cladding(w, 1, 310, 352)
    cladding(w, 1, 352, 418, torn=([(0, 1, 1)], [(0, 0.8, 0.45)], [(0, 0.3, 0.55)]))
    cladding(w, 0, 310, 418, torn=([(0, 0.95, 0.66)], [(0, 0.3, 0.12)], [(0, 0.16, 0.42), (0.8, 1, 1)]))
    cladding(w, 3, 418, 478, "bone", torn=([(0, 1, 1)], [(0, 1, 1)], [(0, 0.7, 0.35)]))
    cladding(w, 2, 418, 478, "bone")
    cladding(w, 0, 418, 478, "bone", torn=([(0, 0.6, 0.9)], [(0, 0.22, 0.08)], []))
    for k in (0, 2, 3):
        w.block(
            (half(448) * 1.9, 5, 30 if k == 0 else 60),
            turn(k * 90) @ move(0, -half(448) - 5, 433 if k == 0 else 448) @ turn(-5.7, "X"),
        )
    for k in range(4):
        if k:
            w.block((half(364) * 1.9, 5, 108), turn(k * 90) @ move(0, -half(364) - 5, 364) @ turn(-5.7, "X"))
        else:  # the torn face is only whole at its foot
            w.block((half(331) * 1.9, 5, 42), move(0, -half(331) - 5, 331) @ turn(-5.7, "X"))
    # The stand house higher up, clad on all sides but one corner.
    for k in range(4):
        cladding(
            w,
            k,
            533,
            583,
            "bone" if k % 2 else "orange",
            torn=([(0, 1, 1)], [(0, 1, 1)], [(0, 0.35, 0.65)]) if k == 0 else None,
        )
        w.block((half(558) * 1.9, 5, 50), turn(k * 90) @ move(0, -half(558) - 5, 558) @ turn(-5.7, "X"))
    # Galleries with rails, and the board that holds the standing pipes.
    for z, out in ((418, 14), (533, 22), (667, 15)):
        h = half(z) + out
        for k in range(4):
            f = turn(k * 90)
            w.box("slate", "calm", (h * 2 + 3, out + 3, 5), f @ move(0, -h + out / 2, z - 1), cut=1.0)
            rail_(w, [f @ Vector((-h, -h, z + 1.5)), f @ Vector((h, -h, z + 1.5))])
            for u in (-0.8, 0.8):
                w.bar("orange", "calm", f @ Vector((u * h, -h + 3, z - 3)), side(k, u, z - 22), 3.4)
    for i in range(5):
        w.bar("slate", "calm", (-60 + i * 12, -half(533) - 52, 531), (-60 + i * 12, -half(533) - 20, 531), 4)
    w.bar("slate", "calm", (-63, -half(533) - 52, 531), (-9, -half(533) - 52, 531), 5)
    for x in (-60, -12):
        w.bar("orange", "calm", (x, -half(533) - 50, 529), (x * 0.6, -half(500), 500), 3)
    # Stands of drill pipe in the derrick.
    for i in range(9):
        x, y = -36 + (i % 5) * 7.5, 22 + (i // 5) * 9
        rod(w, "red", (x, y, FOOT), (x * 0.6 - 2, y * 0.6, 534 + (i % 3) * 3), 3.4, 5, "steel")
    w.block((40, 20, 250), move(-20, 24, FOOT + 125))
    # Stairs up the west face, gallery by gallery, and a hut with windows on each gallery.
    for low, high, out in ((TOP, 418, 9), (418, 533, 11), (533, 667, 9)):
        n = round((high - low) / 10)
        for i in range(n):
            a, b = low + (high - low) * i / n, low + (high - low) * (i + 1) / n
            way, lane = (1 if i % 2 else -1), out + (0 if i % 2 else 2.2)
            flight(w, side(3, -0.22 * way, a, lane), side(3, 0.22 * way, b, lane))
    for z, out in ((418, 14), (533, 22)):
        for k in (1, 2, 3):
            f = turn(k * 90) @ move(half(z) * 0.45, -half(z) - out / 2 - 1, z + 1.5)
            w.box("bone", "front", (27.4, out - 4, 9), f @ move(0, 0, 4.5), bare="b")
            w.box("red", "calm", (29, out - 2, 0.8), f @ move(0, 0, 9.4))
    # The crown: its deck, the sheaves and a gin pole.
    w.box("orange", "shell", (68, 68, 9), move(0, 0, HEAD + 2), cut=1.4)
    w.box("slate", "calm", (56, 30, 6), move(0, 0, HEAD + 9), cut=1.0)
    for x in (-18, -6, 6, 18):
        ring(w, "slate", "machine", -3, 3, 13, move(x, 0, HEAD + 19) @ turn(90, "Y"), 5, 4, "steel")
    for k in (-1, 1):
        for x in (-25, 25):
            w.bar("orange", "calm", (x, k * 18, HEAD + 6), (x * 0.9, 0, HEAD + 38), 5)
        w.bar("orange", "calm", (-23, 0, HEAD + 37), (23, 0, HEAD + 37), 5)
    rail_(
        w,
        [
            (-34, -34, HEAD + 6.5),
            (34, -34, HEAD + 6.5),
            (34, 34, HEAD + 6.5),
            (-34, 34, HEAD + 6.5),
            (-34, -34, HEAD + 6.5),
        ],
    )
    w.bar("red", "steel", (20, 20, HEAD + 6), (22, 22, HEAD + 60), 3)
    ring(w, "red", "calm", HEAD + 58, HEAD + 66, 4.5, move(22, 22), 3, 4, "steel")
    w.block((68, 68, 30), move(0, 0, HEAD + 11))
    # The travelling block on its lines, and the top drive.
    for x in (-12, -4, 4, 12):
        w.bar("slate", "calm", (x, 0, 498), (x, 0, HEAD + 6), 1.6)
    w.box("orange", "hazard", (36, 20, 36), move(0, 0, 480), (0.7, 0.8), cut=2.0)
    ring(w, "slate", "machine", -12, 12, 13, move(0, 0, 500) @ turn(90, "X"), 5, 4, "steel")
    w.bar("slate", "calm", (0, 0, 462), (0, 0, 438), 9, cut=1.0)
    w.box("red", "shell", (30, 28, 40), move(0, 0, 420), (0.85, 0.85), cut=1.8)
    ring(w, "slate", "calm", 386, 400, 14, panels=4, caps="machine")
    w.block((36, 30, 130), move(0, 0, 447))
    # The torn wall hangs by one corner, and another piece lies on the deck.
    hang = [(-4, -82, 352), (46, -88, 346), (38, -126, 288), (-10, -116, 296)]
    a, b, c, d = (Vector(p) for p in hang[::-1])
    w.face("orange", "ribbed", [a, b, c, d], 0.0)
    off = Vector((0, 3, 0))
    w.face("orange", "rust", [b + off, a + off, d + off, c + off], 0.0)
    for p, r in ((a, b), (b, c), (c, d), (d, a), ((a + d) / 2, (b + c) / 2)):
        w.bar("orange", "calm", p, r, 3)
    w.block((48, 6, 66), move(18, -103, 321) @ turn(-32, "X"))
    f = move(-52, -102, TOP + 6) @ turn(24) @ turn(8, "Y")
    w.box("orange", "corrugated", (62, 38, 4), f, cut=0.8)
    for y in (-18, 0, 18):
        w.box("orange", "calm", (66, 3, 4), f @ move(0, y, 3), cut=0.4)


def drill_string(w):
    # The string, with its couplings, from the top drive down into the lake.
    rod(w, "red", (0, 0, -40), (0, 0, 390), 8.5, 10)
    for z in (-14, 114, 138, 162, 252, 292, 334, 374):
        w.tube("slate", "steel", [(8.5, z - 6), (12.5, z - 4), (12.5, z + 4), (8.5, z + 6)], panels=3, faces=4)
    # The drill head: a narrow armored housing just over the ground.
    w.tube("slate", "shell", [(17, 14), (19, 30), (19, 78), (15, 94), (10, 102)], panels=5, faces=3)
    for z in (20, 44, 70, 88):
        w.tube(
            "red" if z in (44, 70) else "slate",
            "steel",
            [(18.5, z - 5), (23, z - 3), (23, z + 3), (18.5, z + 5)],
            panels=5,
            faces=3,
        )
    for i in range(8):
        f = turn(i * 45)
        w.bar("bone", "steel", f @ Vector((20.5, 0, 46)), f @ Vector((20.5, 0, 68)), 3.5)
        w.box("slate", "steel", (7, 7, 20), f @ move(13, 0, 4) @ turn(-24, "Y"), (0.25, 0.4), cut=0.0)
    ring(w, "slate", "machine", -12, 16, 13, panels=4)
    w.block((46, 46, 118), move(0, 0, 43), "Cylinder")
    w.block((18, 18, 260), move(0, 0, 230), "Cylinder")
    # The blowout preventer hangs under the deck, over every mech.
    w.tube("red", "shell", [(16, 172), (27, 180), (27, 205), (18, 212), (22, 226)], panels=6, faces=4, caps="steel")
    for z in (182, 204):
        w.tube("slate", "steel", [(26, z - 3), (31, z - 2), (31, z + 2), (26, z + 3)], panels=6, faces=4)
    for k in range(4):
        f = turn(45 + k * 90)
        w.pipe("slate", "steel", f @ Vector((24, 0, 193)), f @ Vector((44, 0, 193)), 6, 2, 4)
        w.bar("bone", "steel", f @ Vector((29, 0, 205)), f @ Vector((72, 0, 224)), 2.4)
    w.block((58, 58, 54), move(0, 0, 199), "Cylinder")


def cabin(w):
    """The control cabin and quarters on the north east, stepped, with windows."""
    for x, y, z, wide, deep, tall, paint in (
        (88, 115, TOP, 70, 76, 42, "bone"),
        (86, 118, TOP + 42, 62, 66, 36, "bone"),
        (78, 112, TOP + 78, 46, 46, 32, "red"),
    ):
        high = tall - 2
        w.span = 14
        w.box("bone", "front", (wide, deep, high), move(x, y, z + high / 2), bare="b")
        w.span = 30
        w.box(paint if paint == "red" else "slate", "calm", (wide + 7, deep + 7, 2), move(x, y, z + tall - 1))
        rail_(
            w,
            [
                (x + a * (wide / 2 + 3), y + b * (deep / 2 + 3), z + tall)
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))
            ],
        )
        door_(w, move(x, y - deep / 2) @ turn(-90) @ move(0.3, 12, z + 0.4))
        w.block((wide, deep, tall), move(x, y, z + tall / 2))
    zigzag(w, move(88, 115 - 38) @ turn(180), TOP, TOP + 42)
    for x, y in ((66, 100), (90, 126)):
        w.bar("slate", "steel", (x, y, TOP + 110), (x, y, TOP + 148), 2.4)
    ring(w, "slate", "machine", 0, 14, 8, move(92, 100, TOP + 110), 4, 4, "steel")


def helipad(w):
    """Half a helideck, out over the north west corner."""
    cx, cy, z, r = -168, 176, 356, 74
    pts = [
        Vector((cx + r * math.cos(math.pi / 8 + i * math.pi / 4), cy + r * math.sin(math.pi / 8 + i * math.pi / 4), z))
        for i in range(8)
    ]
    c = Vector((cx, cy, z))
    for i in (0, 1, 2, 3, 4):  # the other half is gone
        a, b = pts[i], pts[(i + 1) % 8]
        m, n = c.lerp(a, 0.5), c.lerp(b, 0.5)
        for q in ((m, a, b, n), (c, m, n, c.lerp((a + b) / 2, 0.02))):
            w.face("bone", "calm", [q[0], q[1], q[2], q[3]], 0.0)
            w.face("slate", "rust", [p - Vector((0, 0, 5)) for p in (q[1], q[0], q[3], q[2])], 0.0)
        w.bar("bone", "hazard", a, b, 8, 7, cut=0.8)
        w.bar("slate", "steel", c - Vector((0, 0, 7)), a - Vector((0, 0, 7)), 7)
        w.bar("bone", "steel", c.lerp(a, 0.5) + Vector((0, 0, 1)), c.lerp(b, 0.5) + Vector((0, 0, 1)), 3, 6)
    w.bar("bone", "steel", (cx - 14, cy - 2, z + 2), (cx - 14, cy + 34, z + 2), 3, 7)
    for a, b in ((pts[5], c), (pts[0], c)):
        for k in range(5):
            p = a.lerp(b, (k + 0.5) / 5)
            w.bar(
                "red",
                "rust",
                p,
                p + Vector((w.random.uniform(-4, 16), w.random.uniform(-22, -5), w.random.uniform(-22, 4))),
                3,
            )
    for x, y, tx, ty in (
        (-190, 195, -196, 170),
        (-135, 195, -150, 192),
        (-190, 130, -196, 110),
        (-150, 150, -150, 110),
    ):
        w.truss("slate", (tx, ty, TOP - 4), (x, y, z - 9), 9, 34, 2.6)
    w.block((130, 90, 10), move(cx, cy + 28, z - 2))
    # The other half fell onto the deck.
    f = move(-150, 44, TOP + 12) @ turn(12) @ turn(11, "Y")
    w.box("bone", "calm", (74, 62, 5), f, (0.8, 0.8), cut=1.0)
    for y in (-30, 0, 30):
        w.box("slate", "steel", (84, 5, 7), f @ move(0, y, -4), cut=0.6)
    w.box("bone", "hazard", (8, 56, 7), f @ move(-38, 0, 2), cut=0.6)
    w.block((74, 62, 14), f)


def flare(w):
    """The flare boom, scorched black, far out over the south east corner."""
    a, b = Vector((178, -186, TOP - 8)), Vector((318, -326, 436))
    w.truss("slate", a, a.lerp(b, 0.5), 30, 42, 4.6, "machine")
    w.truss("slate", a.lerp(b, 0.5), b, 21, 36, 3.8, "machine")
    w.pipe("red", "rust", a + Vector((0, 0, 22)), b + Vector((0, 0, 15)), 5, 2, 4, flange=80)
    top = Vector((186, -194, 410))
    w.truss("slate", (184, -192, TOP), top, 16, 38, 3)
    for t in (0.55, 0.95):
        w.bar("slate", "steel", top, a.lerp(b, t) + Vector((0, 0, 8)), 2.6)
    tip = move(b.x, b.y, b.z)
    w.tube("slate", "machine", [(9, -6), (14, 8), (14, 26), (20, 40)], tip, 5, 4)
    w.tube("slate", "rust", [(18, 40), (8, 24)], tip, 5, 4)
    for z in (10, 26):
        w.tube("red", "steel", [(13, z - 3), (18, z - 2), (18, z + 2), (13, z + 3)], tip, 5, 4)
    for i in range(6):
        f = tip @ turn(i * 60)
        w.bar("slate", "steel", f @ Vector((17, 0, 34)), f @ Vector((25, 0, 56)), 3)
    w.block((28, 28, (b - a).length), along(a, b) @ move(0, 0, (b - a).length / 2))
    w.block((34, 34, 46), tip @ move(0, 0, 18), "Cylinder")


def pedestal(w, x, y, high, facing):
    w.tube("slate", "shell", [(19, TOP), (15, TOP + 14), (15, high)], move(x, y), 4, 5)
    w.tube(
        "slate",
        "steel",
        [(15, high - 6), (25, high - 3), (25, high + 4), (15, high + 6)],
        move(x, y),
        6,
        4,
        caps="machine",
    )
    f = move(x, y, high + 6) @ turn(facing)
    w.box("orange", "shell", (46, 34, 26), f @ move(-6, 0, 13), (0.82, 0.88), cut=1.8)
    for k in (-9, 9):
        w.box("bone", "front", (14, 9, 13.7), f @ move(14, k, 14), bare="b")
    door_(w, f @ move(-6, -17.4, 0.5) @ turn(-90))
    rail_(w, [f @ Vector((a, b, 0.6)) for a, b in ((-40, -24), (26, -24), (26, 24), (-40, 24), (-40, -24))])
    w.box("slate", "steel", (68, 50, 0.6), f @ move(-7, 0, 0.3))
    w.box("red", "rust", (16, 36, 18), f @ move(-33, 0, 10), (0.8, 0.9), cut=1.4)
    for k in (-10, 10):
        w.bar("orange", "calm", f @ Vector((-20, k, 24)), f @ Vector((-4, k, 56)), 5)
    w.block((34, 34, high - TOP), move(x, y, (high + TOP) / 2), "Cylinder")
    w.block((60, 36, 30), f @ move(-10, 0, 14))
    return f @ Vector((14, 0, 12)), f @ Vector((-4, 0, 56))


def cranes(w):
    # One arm broke and hangs over the east edge.
    foot, mast = pedestal(w, 172, 30, 322, 0)
    knee = Vector((236, 30, 346))
    end = Vector((272, 14, 168))
    w.truss("orange", foot, knee, 22, 28, 4, "calm")
    w.truss("orange", knee + Vector((6, -2, -8)), end, 19, 30, 3.6, "calm")
    w.box("slate", "steel", (20, 30, 20), move(*knee) @ turn(30, "Y"), cut=1.4)
    w.bar("slate", "steel", mast, knee, 2.4)
    w.bar("slate", "steel", mast, end + Vector((-6, 14, 40)), 1.6)
    w.bar("slate", "steel", end, end + Vector((2, 0, -30)), 1.6)
    w.box("red", "hazard", (6, 4, 8), move(*(end + Vector((2, 0, -34)))), (0.7, 0.8), cut=1.2)
    for p, q in ((foot, knee), (knee + Vector((6, -2, -8)), end)):
        w.block((24, 24, (q - p).length), along(p, q) @ move(0, 0, (q - p).length / 2))
    # The other still stands, on the west side.
    foot, mast = pedestal(w, -166, 92, 340, 205)
    end = Vector((-318, 24, 466))
    w.truss("orange", foot, end, 20, 32, 3.8, "calm")
    w.bar("slate", "steel", mast, end, 2.0)
    w.bar("slate", "steel", end, end + Vector((0, 0, -96)), 1.6)
    w.box("red", "hazard", (6, 6, 8), move(end.x, end.y, end.z - 100), (0.7, 0.7), cut=1.2)
    ring(w, "slate", "machine", -5, 5, 10, move(*end) @ turn(25) @ turn(90, "X"), 4, 4, "steel")
    w.block((22, 22, (end - foot).length), along(foot, end) @ move(0, 0, (end - foot).length / 2))


def pipe_stack(w, frame, long, across, rows):
    """A rack of drill pipe: many thin lengths."""
    wide = across * 13.4
    many = int(wide // 4.4)
    for row in range(4):
        for i in range(many - row):
            y = (i - (many - row - 1) / 2) * 4.4
            z = 3 + row * 3.8 + (rows - 3) * 0.1
            shift = w.random.uniform(-6, 6)
            rod(
                w,
                "red",
                frame @ Vector((-long / 2 + shift, y, z)),
                frame @ Vector((long / 2 + shift, y, z)),
                1.9,
                5,
                "steel",
            )
    for x in (-long * 0.33, long * 0.33):
        w.box("slate", "steel", (3, wide + 8, 1.6), frame @ move(x, 0, 0.8))
        for k in (-1, 1):
            w.box("slate", "steel", (2, 2, rows * 12), frame @ move(x, k * (wide / 2 + 3), rows * 6), (0.8, 0.8))
    w.block((long + 10, wide + 8, rows * 11.6 + 4), frame @ move(0, 0, rows * 5.8 + 3))


def gear(w):
    pipe_stack(w, move(58, -162, TOP), 190, 5, 3)
    pipe_stack(w, move(112, -88, TOP), 112, 3, 2)
    for x, y, high, base in (
        (10, -176, 4, 16),
        (10, -162, 3, 16),
        (38, -148, 4, 16),
        (60, -174, 2, 16),
        (108, -176, 5, 16),
        (108, -148, 3, 16),
        (92, -96, 3, 16),
        (108, -82, 2, 16),
        (-60, -170, 2, 0),
        (-130, 20, 3, 0),
        (-166, 30, 2, 0),
        (90, 170, 3, 0),
        (130, 186, 2, 0),
    ):
        for k in range(high):
            container(
                w,
                w.random.choice(FREIGHT),
                move(x + w.random.uniform(-2, 2), y, TOP + base + 1.6 + k * 3)
                @ turn(0 if base else 90 * (y < 100))
                @ METER,
            )
    # Some rolled off and hang over the edge.
    for p, q in (((-46, -162, TOP + 9), (-66, -258, 244)), ((-12, -150, TOP + 7), (-22, -244, 232))):
        w.pipe("red", "rust", p, q, 5.6, 2, 5, flange=44)
    # Tanks on the east side.
    for x, y, r, high in ((158, -40, 26, 66), (112, -20, 21, 52)):
        f = move(x, y, TOP)
        w.tube("bone", "shell", [(r, 0), (r, high / 2), (r, high)], f, 5, 4)
        w.tube("bone", "plain", [(r, high), (r * 0.7, high + 9), (r * 0.2, high + 13)], f, 5, 4, caps="steel")
        for z in (6, high / 2, high - 3):
            w.tube("slate", "steel", [(r, z - 3), (r + 3, z - 2), (r + 3, z + 2), (r, z + 3)], f, 5, 4)
        ladder(w, "slate", (x + r + 5, y, TOP), (x + r + 5, y, TOP + high + 8), (0, 1, 0))
        rail_(
            w,
            [
                (x + math.cos(i * math.pi / 6) * (r + 1), y + math.sin(i * math.pi / 6) * (r + 1), TOP + high + 0.5)
                for i in range(13)
            ],
        )
        w.block((r * 2 + 6, r * 2 + 6, high + 8), f @ move(0, 0, high / 2 + 4), "Cylinder")
    w.pipe("red", "plain", (158, -40, TOP + 70), (158, -40, TOP + 92), 5, 2, 5)
    w.pipe("red", "plain", (158, -40, TOP + 92), (66, 8, TOP + 92), 5, 2, 5, flange=40)
    # A tank lies on the sagged corner, and winches stand by the edges.
    f = SAG @ move(-138, -186, TOP + 17) @ turn(-30) @ turn(90, "Y")
    w.tube("bone", "old", [(17, -30), (17, 0), (17, 30)], f, 5, 4)
    for z, k in ((-30, -1), (30, 1)):
        w.tube("bone", "plain", [(17, z), (11, z + k * 7), (3, z + k * 10)][::k], f, 5, 4)
        w.tube("slate", "steel", [(17, z - 3), (20, z - 2), (20, z + 2), (17, z + 3)], f, 5, 4)
    w.block((34, 34, 76), f, "Cylinder")
    for x, y, t in ((-160, -26, 0), (-68, 164, 90), (20, 168, 90)):
        f = move(x, y, TOP) @ turn(t)
        for k in (-1, 1):
            w.box("slate", "shell", (30, 7, 30), f @ move(0, k * 20, 14), (0.55, 1), cut=1.2)
        ring(w, "slate", "machine", -17, 17, 9, f @ move(0, 0, 18) @ turn(90, "X"), 4, 5)
        ring(w, "red", "rust", -12, 12, 12.5, f @ move(0, 0, 18) @ turn(90, "X"), 4, 5, "machine")
        w.box("orange", "hazard", (16, 10, 18), f @ move(0, 30, 10), cut=1.0)
        w.bar("slate", "steel", f @ Vector((12, 0, 18)), f @ Vector((52, 0, 1)), 1.6)
        w.block((34, 56, 34), f @ move(0, 3, 16))
    # Shale shakers and a mud house at the north.
    w.box("orange", "shell", (66, 46, 38), move(-28, 138, TOP + 19), (0.92, 0.86), cut=1.8)
    w.box("slate", "calm", (48, 30, 7), move(-28, 138, TOP + 41), cut=0.8)
    w.block((66, 46, 46), move(-28, 138, TOP + 22))
    for x in (-46, -10):
        w.pipe("red", "plain", (x, 115, TOP + 24), (x, 70, TOP + 24), 6, 2, 5, flange=22)
    # The ramp that fed pipes into the derrick.
    for x in (20, 46):
        w.bar("orange", "calm", (x, -130, TOP + 4), (x, -68, TOP + 36), 5, 8)
    for i in range(7):
        w.bar("slate", "steel", (20, -126 + i * 9, TOP + 7 + i * 4.6), (46, -126 + i * 9, TOP + 7 + i * 4.6), 3)


def boats(w):
    for x in (-60, -30, 40, 70, 100):
        lifeboat(w, move(x, -209, 214) @ turn(180))
    for y in (-40, 0, 70, 110):
        lifeboat(w, move(209, y, 214) @ turn(-90))
    for x in (-40, 0, 80):
        lifeboat(w, move(x, 209, 214))


def fallen(w):
    """Pieces of wall that dropped into the lake, hard against the legs so that nothing gets stuck beside them."""
    for x, y, t, tip in ((-197, 130, 93, 8), (197, -130, 87, -7)):
        f = move(x, y, -13) @ turn(t) @ turn(tip, "Y")
        w.box("orange", "corrugated", (56, 36, 6), f, cut=0.8)
        for k in (-18, 0, 18):
            w.box("orange", "steel", (60, 4, 7), f @ move(0, k, 3), cut=0.6)
        w.bar("red", "rust", f @ Vector((24, 10, 3)), f @ Vector((32, 18, 22)), 4)
        w.block((58, 36, 10), f)


def four_paints(w):
    """The kit's cars, doors and containers bring paints of their own: they take ours, so that there are four."""
    for paint, cut in list(w.meshes):
        new = {"ochre": "orange", "teal": "slate"}.get(paint)
        if new:
            verts, faces, uvs, round_ = w.meshes.pop((paint, cut))
            to = w.meshes.setdefault((new, cut), ([], [], [], []))
            n = len(to[0])
            to[0].extend(verts)
            to[1].extend(tuple(n + i for i in f) for f in faces)
            to[2].extend(uvs)
            to[3].extend(round_)


def landmark():
    w = Wreck("DrillRig", seed=31, base=Matrix(), span=30)
    w.trim = 0.0  # no cut edges: the triangles go into windows, rails and stairs
    w.span = 45
    legs(w)
    access(w)
    boats(w)
    w.span = 50
    jack_houses(w)
    deck(w)
    derrick(w)
    drill_string(w)
    cabin(w)
    helipad(w)
    w.span = 80
    flare(w)
    cranes(w)
    w.span = 60
    gear(w)
    fallen(w)
    for x, y in ((0, -255), (255, 20), (-255, -20), (-20, 255), (90, 245), (-245, 60)):
        w.spot(x, y)
    four_paints(w)
    return w
