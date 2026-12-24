"""A giant observation wheel that came off its axle on one side. It leans, the bottom of its rim is torn out and its broken
ends are dug into the ground, one A-frame still carries the hub and the other has buckled across it.
Real references: https://en.wikipedia.org/wiki/Pripyat_amusement_park (hung cabins, lattice wheel, gone to rust),
https://www.arup.com/projects/the-london-eye and https://www.arup.com/projects/singapore_flyer (two rim chords, hub and
spindle, thin spokes, A-frame legs)."""

import math
from wrecks import *
from mathutils import Vector, Matrix

HIGH, OUT, IN, DEEP, HUNG = 230, 265, 233, 37, 282  # hub height, rim chords, half the space between rims, cabin circle
LEAN = move(0, 40, 0) @ turn(12, "X")
FROM, TO = -68, 248  # the rim, in degrees; the bottom is torn out


def at(a, r, y=0.0):
    a = math.radians(a)
    return LEAN @ Vector((math.cos(a) * r, y, HIGH + math.sin(a) * r))


def meters(points):
    """Studs as meters, for the kit's people-sized parts."""
    return [METER.inverted() @ Vector(p) for p in points]


def rail_(w, points, paint="ochre", gap=6.0, frame=Matrix()):
    rail(w, paint, meters([frame @ Vector(p) for p in points]), METER, gap, bars=1)


def flight(w, p, q, paint="ochre", wide=1.6):
    """A stair as one closed sloped beam with two thin rails."""
    p, q = Vector(p), Vector(q)
    d = q - p
    side = Vector((-d.y, d.x, 0)).normalized() * wide / 2
    w.bar("slate", "steel", p, q, wide, 0.5)
    for s in (-1, 1):
        w.rod(paint, p + side * s + Vector((0, 0, 1.4)), q + side * s + Vector((0, 0, 1.4)), 0.2)
        for t in (0.0, 0.5, 1.0):
            w.rod(paint, p.lerp(q, t) + side * s, p.lerp(q, t) + side * s + Vector((0, 0, 1.4)), 0.2)


def panes(w, frame, long, high, floor=4.1):
    """Rows of windows on a wall that faces +Y of the frame, one dark strip a floor with posts in front."""
    for k in range(int(high // floor)):
        w.box("slate", "machine", (long, 0.3, 2.0), frame @ move(0, 0, 2.0 + k * floor), bare="bs")
    for i in range(int(long // 4) + 1):
        w.box(
            "bone",
            "calm",
            (0.5, 0.3, high - 1),
            frame @ move(-long / 2 + i * long / max(1, int(long // 4)), 0.2, high / 2),
            bare="bst",
        )


def door_(w, frame):
    """A person's door in a wall that faces +X of the frame."""
    door(w, frame @ METER, "slate")


def lamp_(w, x, y, turned=0.0, z=0.0):
    here = move(x, y, z) @ turn(turned)
    w.rod("slate", here @ Vector((0, 0, -1)), here @ Vector((0, 0, 10.4)), 0.45)
    w.rod("slate", here @ Vector((0, 0, 10.4)), here @ Vector((2.6, 0, 10.9)), 0.3)
    w.box("bone", "calm", (1.4, 0.6, 0.4), here @ move(2.8, 0, 10.8))


def car_(w, x, y, turned):
    car(w, w.random.choice(FREIGHT), move(x, y) @ turn(turned) @ METER)


def solid_bar(w, p, q, wide, deep=None):
    w.block(
        (wide, deep or wide, (Vector(q) - Vector(p)).length),
        along(p, q) @ move(0, 0, (Vector(q) - Vector(p)).length / 2),
    )


def girder(w, paint, p, q, wide, plate="bone", skip=()):
    """A box girder: four rails with braces, collars and some cover plates."""
    p, q = Vector(p), Vector(q)
    length = (q - p).length
    w.truss(paint, p, q, wide, wide * 1.15, wide * 0.13, "plain")
    f = along(p, q)
    n = max(2, int(length // 62))
    for i in range(n + 1):
        z = min(max(i * length / n, 4), length - 4)
        for s in (-1, 1):
            w.box(paint, "plain", (wide + 9, 5, 7), f @ move(0, s * (wide / 2 + 1), z), cut=0.0)
            w.box(paint, "plain", (5, wide - 2, 7), f @ move(s * (wide / 2 + 1), 0, z), cut=0.0)
    for i in range(n):
        if i in skip:
            continue
        z = (i + 0.5) * length / n
        s = -1 if i % 2 else 1
        w.box(
            plate,
            "shell",
            (wide * 0.9, 3.5, length / n * 0.72),
            f @ move(0, s * (wide / 2 + 2.5), z),
            (0.86, 1),
            cut=0.8,
        )
        w.box(
            plate,
            "shell",
            (3.5, wide * 0.8, length / n * 0.55),
            f @ move(-s * (wide / 2 + 2.5), 0, z),
            (1, 0.8),
            cut=0.8,
        )


def torn(w, paint, p, towards, n=6, reach=34, thick=5):
    """Bent and split steel at a broken end."""
    d = (Vector(towards) - Vector(p)).normalized()
    for _ in range(n):
        r = w.random.uniform
        a = Vector(p) + Vector((r(-9, 9), r(-9, 9), r(-9, 9)))
        b = a + d * r(10, reach * 0.6) + Vector((r(-6, 6), r(-6, 6), r(-5, 5)))
        c = b + d * r(4, reach * 0.35) + Vector((r(-14, 14), r(-14, 14), r(-18, 6)))
        w.bar(paint, "rust", a, b, thick)
        w.bar(paint, "rust", b, c, thick * 0.6)


def rim(w):
    n = 40
    angles = [FROM + (TO - FROM) * i / n for i in range(n + 1)]
    for side in (-DEEP, DEEP):
        for i, (a, b) in enumerate(zip(angles, angles[1:])):
            w.bar("bone", "plain", at(a - 0.4, OUT, side), at(b + 0.4, OUT, side), 12.5, cut=1.2)
            w.bar("bone", "plain", at(a - 0.4, IN, side), at(b + 0.4, IN, side), 10, cut=0.0)
            w.bar("bone", "plain", at(a, IN, side), at(a, OUT, side), 5.5)
            w.bar("bone", "plain", at(a, IN, side), at(b, OUT, side) if i % 2 else at(a, OUT, side), 4.5)
            if not i % 2:
                w.bar("bone", "plain", at(b, IN, side), at(a, OUT, side), 4.5)
            if i % 5 == 2:  # splice plates with flanges
                m = (a + b) / 2
                s = 1 if side > 0 else -1
                w.box(
                    "ochre",
                    "plain",
                    (44, 6, 36),
                    LEAN
                    @ move(math.cos(math.radians(m)) * 249, side + s * 6, HIGH + math.sin(math.radians(m)) * 249)
                    @ turn(90 - m, "Y"),
                    (0.82, 1),
                    cut=1.2,
                )
                for r in (IN, OUT):
                    w.bar("ochre", "steel", at(m - 2.2, r, side), at(m + 2.2, r, side), 15, cut=1.2)
        for end, step in ((FROM, -1), (TO, 1)):
            for r in (IN, OUT):
                torn(w, "bone", at(end, r, side), at(end + step * 9, r, side), 4, 30)
    for i, a in enumerate(angles):  # the two rims are tied together between the cabins
        k = (a + 90 - 8.18) / 16.36
        if i in (0, n) or abs(k - math.floor(k) - 0.5) < 0.25:
            w.bar("bone", "plain", at(a, OUT, -DEEP), at(a, OUT, DEEP), 6)
            w.bar("bone", "plain", at(a, IN, -DEEP), at(a, IN, DEEP), 5)
            w.bar("bone", "plain", at(a, IN, -DEEP), at(a, OUT, DEEP), 3.5)
    for k in range(22):  # lamps between the cabins
        a = -90 + 16.36 * k
        if FROM + 4 < a < TO - 4:
            for side in (-DEEP, DEEP):
                p = at(a, OUT + 10, side)
                w.box("bone", "calm", (3, 3, 2), along(at(a, OUT, side), p) @ move(0, 0, 8), (0.55, 0.55), bare="b")
    count = 18
    for i in range(count):
        a = FROM + (TO - FROM) * (i + 0.5) / count
        long_ = 2 * 252 * math.sin(math.radians((TO - FROM) / count / 2)) + 6
        rad = math.radians(a)
        w.block(
            (34, 2 * DEEP + 10, long_), LEAN @ move(math.cos(rad) * 249, 0, HIGH + math.sin(rad) * 249) @ turn(-a, "Y")
        )


def hub(w):
    axle = LEAN @ move(0, 0, HIGH) @ turn(-90, "X")  # its z runs along the wheel's axis, toward +y
    w.tube("bone", "shell", [(30, -52), (34, -36), (34, 36), (30, 52)], axle, 8, 4)
    for z in (-42, 42):
        w.tube("ochre", "steel", [(30, z - 7), (53, z - 5), (53, z + 5), (30, z + 7)], axle, 10, 3)
        for i in range(30):
            t = axle @ turn(i * 12) @ move(47, 0, z + (5.2 if z > 0 else -5.2))
            w.box("slate", "machine", (2, 2.4, 0.4), t, bare="b" if z > 0 else "t")
    for s in (-1, 1):
        w.tube(
            "red",
            "plain",
            [(30, s * 50), (22, s * 56), (22, s * 74), (16, s * 80), (16, s * 92), (10, s * 96)][::s],
            axle,
            8,
            3,
        )
        w.tube("bone", "steel", [(10, s * 96), (4, s * 101)][::s], axle, 8, 3, caps="machine")
    w.block((106, 106, 98), axle, "Cylinder")
    w.block((44, 44, 196), axle, "Cylinder")


def spokes(w):
    for side in (-1, 1):
        for i in range(20):
            a = i * 18 + (4.5 if side > 0 else -4.5)
            if not FROM + 3 < (a + 90) % 360 - 90 < TO - 3:
                continue
            lace = a + (24 if i % 2 else -24)
            foot, tip = at(lace, 47, side * 44), at(a, IN, side * DEEP)
            snapped = (side > 0 and i in (2, 8, 17)) or (side < 0 and i in (5, 6, 13)) or (225 < a % 360 < 315)
            if snapped:
                w.bar("bone", "plain", foot, foot.lerp(tip, 0.22), 4.6)
                w.bar("bone", "rust", foot.lerp(tip, 0.22), foot.lerp(tip, 0.3) + Vector((0, side * 9, -16)), 3.4)
                if not 225 < a % 360 < 315:  # the rest hangs from the rim
                    mid = tip.lerp(foot, 0.25) + Vector((0, side * 6, -34))
                    low = mid + Vector((w.random.uniform(-9, 9), side * 5, -w.random.uniform(35, 70)))
                    low.z = max(low.z, 8)
                    w.bar("bone", "plain", tip, mid, 4.6)
                    w.bar("bone", "plain", mid, low, 4.6)
            else:
                w.bar("bone", "plain", foot, tip, 4.8)
                m = foot.lerp(tip, 0.55)
                w.box(
                    "ochre", "steel", (8, 8, 16), along(foot, tip) @ move(0, 0, (m - foot).length), (0.8, 0.8), cut=0.8
                )


def gondola(w, f, paint, roof, broken=False):
    """A car of the wheel for some 60 people: 12 long, 17 wide along the axle, three floors of windows. On its middle."""
    w.span = 14
    w.box("bone", "front", (12, 17, 8.2), f @ move(0, 0, 2), bare="bt")
    w.box(paint, "calm", (12.8, 17.8, 4.2), f @ move(0, 0, -4.1), (1.04, 1.02))
    w.span = 40
    w.box("bone", "calm", (13.4, 18.4, 0.8), f @ move(0, 0, -6.5))
    w.box(paint, "calm", (13.8, 18.8, 3), f @ move(0, 0, 7.4), (0.74, 0.82), bare="b")
    if not broken:
        w.box(roof, "calm", (13.2, 18.2, 0.5), f @ move(0, 0, -1.9), bare="bt")


def cabins(w):
    count = 48
    for k in range(count):
        a = FROM + 3 + (TO - FROM - 6) * k / (count - 1)
        p = at(a, OUT + 17)
        if p.z < 9 or k in (9, 10, 30):
            continue
        roll, broken = w.random.uniform(-4, 4), k % 11 == 4
        if broken:
            roll = 28
        f = Matrix.Translation(p) @ turn(roll, "Y")
        paint, roof = ("red", "bone") if k % 2 else ("teal", "ochre")
        gondola(w, f, paint, roof, broken)
        w.block((13, 18, 14), f)
        for s in (-1, 1):  # the hangers on both sides, from the outer rim
            w.rod("bone", at(a, OUT, s * DEEP), p + Vector((0, s * 9.6, 0)), 1.3)
        w.rod("slate", p + Vector((0, -DEEP, 0)), p + Vector((0, DEEP, 0)), 0.9)
    # One end of the torn rim left a heap of cars on the ground.
    p = at(-90 + 8.18 + 16.36, HUNG)
    p.z = 17
    f = Matrix.Translation(p) @ turn(27, "Y")
    for dx, dy, z, t, roll in (
        (-14, -11, -9, 8, 4),
        (13, -9, -6, 96, -24),
        (2, 12, -9, 5, 12),
        (-5, -2, 6, 50, 34),
        (9, 6, 17, -35, -18),
    ):
        gondola(w, f @ move(dx, dy, z) @ turn(t) @ turn(roll, "Y"), "red", "bone", broken=True)
    w.block((57, 45, 54), f @ move(0, 0, 3))


def standing(w):
    apex_y, apex_z = 82, 247
    for s in (-1, 1):
        foot, head = Vector((s * 215, 188, -10)), Vector((s * 42, apex_y + 6, apex_z - 4))
        girder(w, "bone", foot, head, 32, "ochre" if s < 0 else "bone")
        solid_bar(w, foot, head, 36)
        w.box("bone", "concrete", (68, 68, 28), move(s * 215, 188, 3), (0.76, 0.76), cut=2.5)
        w.box("ochre", "hazard", (44, 44, 5), move(s * 214, 187, 19), (0.9, 0.9), cut=1.2)
        rail_(w, [(s * 215 + x, 188 + y, 17.5) for x, y in ((-26, -26), (26, -26), (26, 26), (-26, 26), (-26, -26))])
        x = s * 215
        panes(w, move(x, 188 + 30.6, -2), 40, 18, 8)
        door_(w, move(x + s * 31, 188 + 10, 0) @ turn(0 if s > 0 else 180))
        flight(w, (x - s * 12, 188 + 37, 0), (x + s * 20, 188 + 34, 17.5))
        lamp_(w, x + s * 24, 188 + 24, 90, 17)
        w.block((68, 68, 30), move(s * 215, 188, 4))

    # The cross beam, high enough for a mech, and braces up to the bearing.
    def leg(s, z):
        t = (z + 10) / (apex_z + 6)
        return Vector((s * (215 - 173 * t), 188 - 100 * t, z))

    w.truss("bone", leg(-1, 173), leg(1, 173), 18, 26, 3.6, "plain")
    w.box("red", "hazard", (110, 1.2, 5.5), move(0, leg(1, 173).y + 10, 173))
    walk = leg(1, 173).y
    w.box("slate", "steel", (112, 5, 0.6), move(0, walk - 1, 186))
    rail_(w, [(-56, walk + 1.4, 186.3), (56, walk + 1.4, 186.3)])
    solid_bar(w, leg(-1, 173), leg(1, 173), 20)
    for s in (-1, 1):
        w.bar("bone", "plain", leg(s, 180), leg(-s, 230), 7, cut=0.8)
    # The bearing that holds the spindle.
    w.armor("red", (104, 46, 52), move(0, apex_y + 4, apex_z), (0.8, 0.85), holes=0)
    w.box("ochre", "steel", (120, 54, 8), move(0, apex_y + 4, apex_z - 29), cut=1.2)
    w.tube(
        "ochre",
        "steel",
        [(24, -3), (27, 0), (27, 6), (18, 10)],
        move(0, apex_y + 27, apex_z - 4) @ turn(-90, "X"),
        8,
        3,
        caps="steel",
    )
    w.block((106, 50, 62), move(0, apex_y + 4, apex_z))
    # A service deck with its rail, and the ladder up one leg.
    w.box("ochre", "steel", (130, 26, 4), move(0, apex_y + 40, apex_z - 30), cut=0.8)
    z = apex_z - 28
    rail_(w, [(-65, apex_y + 28, z), (-65, apex_y + 53, z), (65, apex_y + 53, z), (65, apex_y + 28, z)])
    # Control rooms under the bearing, floor over floor.
    panes(w, move(0, apex_y + 28.2, apex_z - 25), 60, 22)
    for dx in (-42, 0, 42):
        lamp_(w, dx, apex_y + 46, 90, z)
    # Stairs zigzag up both legs, with a landing at every turn.
    for s in (-1, 1):
        d = (leg(s, 222) - leg(s, 30)).normalized()
        off, sideways = Vector((0, 27, 7)), Vector((-s * 5, 0, 0))
        points = [leg(s, z_) + off + sideways * (1 if i % 2 else -1) for i, z_ in enumerate(range(22, 223, 20))]
        for a, b in zip(points, points[1:]):
            flight(w, a, b, wide=3)
            w.box("ochre", "calm", (13, 7, 0.5), move(*b))
            w.rod("slate", b, b + Vector((0, -10, -3)), 0.6)
            rail_(w, [b + Vector((-6.5, 2.6, 0.3)), b + Vector((6.5, 2.6, 0.3))])
        flight(w, (s * 232, 222, -1), points[0])
    w.pipe("red", "plain", leg(-1, 6) + Vector((0, 24, 0)), leg(-1, 190) + Vector((0, 22, 0)), 5.5, 1, 6, flange=64)


def buckled(w):
    # One leg kinked and fell over the spindle.
    foot, knee, head = Vector((270, -205, -10)), Vector((118, -180, 186)), Vector((-52, -70, 258))
    girder(w, "bone", foot, knee - (knee - foot).normalized() * 12, 30, "ochre", skip=(3,))
    girder(w, "bone", knee + (head - knee).normalized() * 14, head, 27, "bone", skip=(1,))
    solid_bar(w, foot, knee, 34)
    solid_bar(w, knee, head, 31)
    torn(w, "bone", knee, knee + Vector((-1, 1, 1)), 7, 36)
    torn(w, "bone", knee, knee + Vector((1, -1, -0.4)), 5, 30)
    torn(w, "bone", head, head + (head - knee), 6, 34)
    w.armor("red", (56, 44, 40), along(knee, head) @ move(0, 0, (head - knee).length - 40), (0.85, 0.85), holes=0.2)
    # Its partner snapped: the stump stands, the rest lies on the ground.
    foot, end = Vector((-270, -205, -10)), Vector((-214, -188, 104))
    girder(w, "bone", foot, end, 30, "ochre")
    solid_bar(w, foot, end, 34)
    torn(w, "bone", end, end + (end - foot), 9, 44)
    for x in (270, -270):
        y = -205
        w.box("bone", "concrete", (58, 58, 26), move(x, y, 2), (0.76, 0.76), cut=2.5)
        w.box("ochre", "hazard", (40, 40, 8), move(x, y, 17), (0.9, 0.9), cut=1.2)
        w.block((58, 58, 28), move(x, y, 3))
    p, q = Vector((-298, -168, 12)), Vector((-170, -218, 9))
    girder(w, "bone", p, q, 26, "bone", skip=(0,))
    solid_bar(w, p, q, 30)
    torn(w, "bone", p, p + (p - q), 6, 28)
    # A cross beam hangs off the hub.
    p, q = Vector((-30, -72, 250)), Vector((-168, -108, 168))
    girder(w, "ochre", p, q, 16, "ochre")
    solid_bar(w, p, q, 19)
    torn(w, "ochre", q, q + Vector((-0.4, 0, -1)), 6, 40, 4)


def platform(w):
    deck = 40
    w.base = move(0, 14)
    for s in (-1, 1):
        sag = turn(0) if s < 0 else move(137, 106, deck) @ turn(9, "Y") @ move(-137, -106, -deck)
        x = s * 137
        for i in range(5):
            if s > 0 and i == 1:
                continue
            w.box("bone", "calm", (20.4, 86, 1.6), sag @ move(x - 42 + i * 21, 106, deck), cut=0.0)
        for y in (65, 147):
            w.box("red", "plain", (108, 6, 5), sag @ move(x, y, deck - 3))
        for dx in (-48, 0, 48):
            for y in (68, 144):
                top = sag @ Vector((x + dx, y, deck - 6))
                w.bar("red", "steel", (top.x, y, -8), top, 4)
            w.bar("red", "steel", (x + dx, 68, 2), sag @ Vector((x + dx, 144, deck - 9)), 1.6)
        # Under the deck: offices and ticket halls, floor over floor, some gone.
        for i in range(6):
            if (i + (s > 0)) % 4 != 2:
                w.span = 14
                w.box(
                    "teal" if i % 2 else "bone",
                    "front",
                    (17, 5, 27.4),
                    sag @ move(x - 44 + i * 17.6, 147, 14.2),
                    bare="bs",
                )
                if i % 2:
                    door_(w, sag @ move(x - 44 + i * 17.6, 149.6, 0.5) @ turn(90))
                w.span = 40
        w.box("slate", "calm", (104, 6, 0.6), sag @ move(x, 152, 13.7))
        rail_(w, [(x - 52, 154.8, 14), (x + 52, 154.8, 14)], frame=sag)
        rails = [((x - 52, 149), (x + 52, 149))] if s < 0 else [((x + 0, 149), (x + 52, 149))]
        for (a, b), (c, d) in rails + [((s * 189, 149), (s * 189, 68))]:
            rail_(w, [(a, b, deck + 0.8), (c, d, deck + 0.8)], frame=sag)
        rail_(w, [(x - 52, 64, deck + 0.8), (x + 52, 64, deck + 0.8)], frame=sag)
        # Waiting halls and lamps on the deck.
        for dx in (-30, 8):
            w.span = 14
            w.box("bone", "front", (26, 14, 9), sag @ move(x + dx, 78, deck + 5), bare="b")
            w.span = 40
            w.box("red" if s < 0 else "teal", "calm", (29, 17, 1.2), sag @ move(x + dx, 78, deck + 10))
        for dx in (-50, -22, 6, 34):
            lamp_(w, *(sag @ Vector((x + dx, 144, deck + 0.8))).xy, 90, (sag @ Vector((x + dx, 144, deck + 0.8))).z)
        w.block((106, 88, deck + 4), move(x, 106, (deck + 4) / 2 - 2))
    w.rod("ochre", (98, 149, 42), (118, 172, 18), 0.3)  # a rail torn off
    # The entrance hall with a zigzag of stairs up to the left half.
    w.span = 14
    w.box("bone", "front", (52, 56, 18), move(-128, 178, 8), bare="b")
    w.span = 40
    w.box("red", "calm", (55, 59, 1.4), move(-128, 178, 17.6))
    rail_(w, [(-154, 149, 18.3), (-154, 206, 18.3), (-101, 206, 18.3), (-101, 149, 18.3)])
    door_(w, move(-128, 206.4, 0) @ turn(90))
    flight(w, (-158, 215, 0), (-126, 209, 9), wide=3)
    flight(w, (-126, 209, 9), (-99, 213, 18.3), wide=3)
    flight(w, (-108, 190, 18.3), (-146, 170, 29), wide=3)
    flight(w, (-146, 165, 29), (-108, 151, 41), wide=3)
    w.block((52, 56, 20), move(-128, 178, 8))
    # The station house, at the left end: twelve floors under a striped roof.
    f = move(-232, 108, 0) @ turn(-12)
    w.box("bone", "concrete", (58, 56, 10), f @ move(0, 0, 2))
    w.span = 14
    w.box("teal", "front", (48, 46, 54.8), f @ move(0, 0, 34), bare="b")
    w.span = 40
    for z in (20.4, 34.1, 47.8, 61.5):
        w.box("ochre", "calm", (51, 49, 0.8), f @ move(0, 0, z))
        if z < 60:
            rail_(w, [(-25, -24, z + 0.4), (25, -24, z + 0.4), (25, 24, z + 0.4), (-25, 24, z + 0.4)], frame=f)
    w.box("red", "calm", (54, 52, 3), f @ move(0, 0, 63))
    for x in (-24, -8, 8, 24):
        for y in (-23.4, 23.4):
            w.box("teal", "calm", (1.6 if abs(x) < 20 else 3, 1.2, 54.8), f @ move(x, y, 34), bare="bt")
    for i in range(12):
        a = turn(i * 30)
        r = 34.6 if i % 2 else 30
        w.rod(
            "ochre", f @ move(0, 0, 66.6) @ a @ Vector((r, 0, 0)), f @ move(0, 0, 90.6) @ a @ Vector((2.2, 0, 0)), 0.8
        )
    for i in range(6):  # a striped tent roof
        a = turn(i * 60)
        w.face(
            "red" if i % 2 else "bone",
            "plain",
            [
                f @ move(0, 0, 66) @ a @ Vector((30, -17.3, 0)),
                f @ move(0, 0, 66) @ a @ Vector((30, 17.3, 0)),
                f @ move(0, 0, 90) @ a @ Vector((2, 1.2, 0)),
                f @ move(0, 0, 90) @ a @ Vector((2, -1.2, 0)),
            ],
            0.0,
        )
    for i in range(4):
        door_(w, f @ turn(i * 90) @ move(29.2 if not i % 2 else 28.2, 8, 7))
    flight(w, f @ Vector((44, -20, 0)), f @ Vector((31, 6, 7)), wide=3)
    w.rod("ochre", f @ Vector((0, 0, 86)), f @ Vector((5, 0, 112)), 0.6)
    w.box("red", "steel", (9, 0.4, 5), f @ move(8, 0, 108), (0.3, 1), cut=0.0)
    w.block((56, 54, 74), f @ move(0, 0, 36))
    w.base = Matrix()


def street(w):
    """What shows how big it all is: cars, lamps, huts and containers against the station and behind the legs."""
    for i in range(16):
        if i % 5 != 3:
            car_(w, -66 + i * 9, 174 + (i % 3), 90 + w.random.uniform(-6, 6))
    for x in range(-90, 100, 36):
        lamp_(w, x, 170, 90)
    for x, y, t, floors in ((-285, 135, 80, 3), (262, 100, -95, 2), (205, -168, 170, 2)):
        hut(w, "bone", move(x, y) @ turn(t) @ METER, floors)
    for x, y, t, high in ((172, 182, 10, 2), (178, 215, 4, 1), (-178, -170, -40, 2), (60, -205, 25, 1)):
        for k in range(high):
            container(w, w.random.choice(FREIGHT), move(x, y, 1.5 + k * 3) @ turn(t + k * 4) @ METER)
    for x, y in ((-270, 160), (-190, 225), (240, 150), (-240, -185), (245, -170), (20, -175)):
        lamp_(w, x, y, w.random.uniform(0, 360))


def fallen(w):
    # Gondolas that hit the ground, in two heaps.
    for (x, y, yaw), paint, roof in (((-118, -211, 12), "red", "bone"), ((218, -208, -10), "teal", "ochre")):
        base = move(x, y) @ turn(yaw)
        for dx, dy, z, t, roll in (
            (-17, -11, 6, 8, 3),
            (-16, 12, 8, -14, 24),
            (13, -9, 9, 100, -32),
            (12, 13, 5, 30, 80),
            (-8, 2, 19, 55, 14),
            (10, 3, 17, -40, 58),
        ):
            gondola(w, base @ move(dx, dy, z) @ turn(t) @ turn(roll, "Y"), paint, roof, broken=True)
        w.block((56, 45, 50), base @ move(0, 0, 18) @ turn(74 if x < 0 else -12, "Y"))
        for _ in range(9):
            r = w.random.uniform
            c = Vector((x + r(-48, 48), y + r(-8, 26), 1.0))
            w.box(
                w.random.choice((paint, "bone", roof)),
                "old",
                (r(3, 9), r(2, 6), 0.6),
                Matrix.Translation(c) @ turn(r(0, 180)) @ turn(r(-18, 18), "X"),
                (0.6, 0.8),
                cut=0.0,
            )
        torn(w, "bone", (x + 20, y, z + 18), (x + 40, y + 8, z + 24), 4, 24, 2)

    # A piece of the torn rim, flat on the ground.
    def on(a, r):
        a = math.radians(a)
        return Vector((142 + math.cos(a) * r, -50 + math.sin(a) * r, 6))

    arc = [250 + i * 8 for i in range(6)]
    for r in (185, 157):
        for a, b in zip(arc, arc[1:]):
            if not (r == 157 and a > 276):
                w.bar("bone", "plain", on(a, r), on(b, r) + Vector((0, 0, w.random.uniform(-2, 4))), 10, cut=1.0)
    for i, a in enumerate(arc):
        w.bar("bone", "plain", on(a, 157), on(a + (9 if i % 2 else 0), 185), 4.5)
    up = Vector((0, 0, 27))  # its second chord, with a splice plate still on it
    w.bar("bone", "plain", on(arc[0], 185) + up, on(arc[2], 185) + up, 8, cut=1.0)
    w.bar("bone", "plain", on(arc[2], 185) + up, on(arc[4], 185) + up * 0.7, 8, cut=1.0)
    for i, a in enumerate(arc[:5]):
        top = on(a, 185) + up * (0.7 if i == 4 else 1)
        w.bar("bone", "plain", on(a, 185), top, 5)
        if i < 4:
            w.bar("bone", "plain", on(a, 185), on(arc[i + 1], 185) + up * (0.7 if i == 3 else 1), 4)
    w.box(
        "ochre",
        "shell",
        (38, 5, 30),
        along(on(arc[1], 190), on(arc[2], 190)) @ turn(90, "Y") @ move(-14, 0, 16),
        (0.85, 1),
        cut=1.0,
    )
    for a in (arc[0], arc[-1]):
        torn(w, "bone", on(a, 185), on(a + (-9 if a == arc[0] else 9), 185), 4, 26, 4)
    for a, b in ((250, 270), (270, 290)):
        solid_bar(w, on(a, 171), on(b, 171), 36, 12)
        solid_bar(w, on(a, 185) + up * 0.55, on(b, 185) + up * 0.55, 8, 30)


def four_paints(w):
    """The kit's cars, doors and containers bring paints of their own: they take ours, so that there are four."""
    for paint, cut in list(w.meshes):
        new = {"slate": "teal", "orange": "ochre"}.get(paint)
        if new:
            verts, faces, uvs, round_ = w.meshes.pop((paint, cut))
            to = w.meshes.setdefault((new, cut), ([], [], [], []))
            n = len(to[0])
            to[0].extend(verts)
            to[1].extend(tuple(n + i for i in f) for f in faces)
            to[2].extend(uvs)
            to[3].extend(round_)


def landmark():
    w = Wreck("GiantWheel", seed=21, base=Matrix(), span=40)
    w.trim = 0.0  # no cut edges: the triangles go into windows, rails and stairs
    rim(w)
    spokes(w)
    hub(w)
    cabins(w)
    standing(w)
    buckled(w)
    platform(w)
    fallen(w)
    street(w)
    for x, y in ((0, 185), (0, -130), (-300, 82), (300, 82), (280, 140), (-290, 190)):
        w.spot(x, y)
    four_paints(w)
    return w
