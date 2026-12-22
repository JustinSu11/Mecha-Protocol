"""The punching arm: a gorilla's arm with a shoulder guard, a short upper arm, and a forearm that gets wider toward a huge fist.

It is built in three pieces that turn at the shoulder, the elbow and the wrist. Each piece hangs down (-Z) from its own joint, and
the front is +Y. The finish is that of kit/shell.py. Every design has its own guard, forearm and fist."""

import math

from mathutils import Vector

from kit.kit import box, frame
from kit.shell import CHIPS, GROOVE, KEEL, SECTION, SQUARE, chips, plating, shell

SIDE, FRONT, UP = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
UPPER, FORE = 21.0, 27.0  # from joint to joint


def at(x, y, z):
    return Vector((x, y, z))


def bar(p, a, b, w, d, channel="Hardware"):
    a, b = Vector(a), Vector(b)
    from kit.shell import FLAT

    p.loft(channel, FLAT, [[(q.x + x, q.y + y, q.z) for x, y in box(-w, -d, w, d, 0.35)] for q in (a, b)])


def hub(p, middle, half, r, cap="Accent"):
    """A round joint across the arm, with a bolted cap on both ends."""
    middle = Vector(middle)
    for s in (1, -1):
        p.turned("Hardware", middle, middle + SIDE * (s * half), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86), (1, r * 0.57), (0.92, r * 0.5)], 32)
        p.ring_of_bolts(frame(middle + SIDE * (s * (half - 0.18)), FRONT * s, UP), r * 0.72, 8, 0.05, 0.28)
        p.turned(cap, middle + SIDE * (s * half * 0.84), middle + SIDE * (s * (half + 0.02)), [(0, r * 0.46), (0.85, r * 0.46), (1, r * 0.38)], 24)


def around(p, channel, angle, points, sizes, section=SECTION, start=0.0, end=1.0):
    """A shell on one side of the arm. The angle goes from the front (0) to the right. The points are (how far out, up)."""
    o = Vector((math.sin(angle), math.cos(angle), 0))
    return shell(p, channel, [Vector((0, 0, z)) + o * r for r, z in points], sizes, o, start, end, o.cross(UP), section)


def armored(p, grade, angle, points, sizes, section=SECTION, lift=1.0):
    """The same, cut the way the grade is."""
    o = Vector((math.sin(angle), math.cos(angle), 0))
    return plating(p, grade, [Vector((0, 0, z)) + o * r for r, z in points], sizes, o, lift, o.cross(UP), section)


def upper(p, grade, design):
    """The shoulder's ball, a guard over it and a short, thick upper arm. The body is on the left (-X)."""
    p.turned("Hardware", (-9, 0, 0), (0, 0, 0), [(0, 5.4), (0.2, 5.4), (0.25, 4.4), (0.6, 4.4), (0.65, 5.0), (1, 5.0)], 32)
    hub(p, (0, 0, 0), 6.0, 5.2)
    bar(p, (0, 0, 0), (0, 0, -UPPER), 2.9, 2.7)
    for s in (1, -1):
        p.piston((s * 2.4, -4.0, -3.5), (s * 2.4, -3.6, -UPPER + 2.2), 1.15)
    bar(p, (0, -3.8, -4.4), (0, -3.8, -2.6), 3.8, 1.5)
    bar(p, (0, -3.4, -UPPER + 1.4), (0, -3.4, -UPPER + 3.2), 3.8, 1.5)
    if design == "scrap":
        # One car-body guard that sits crooked, and a plain sleeve.
        shell(p, "Secondary", [at(-4.5, 0, 7.4), at(3, 0.4, 8.6), at(8.6, 0.6, 3.6), at(9.4, 0.4, -5.0)], [(6.2, 1.2), (7.6, 1.7), (7.8, 1.8), (6.0, 1.2)], at(0.6, 0, 1), side=FRONT, section=SQUARE)
        shell(p, "Primary", [at(6.0, -1.8, 10.0), at(10.6, -1.8, 5.0), at(11.2, -1.8, -1.0)], [(2.2, 0.5), (2.6, 0.7), (2.2, 0.5)], at(1, 0, 0.7), side=FRONT, section=SQUARE)
        around(p, "Primary", 0, [(2.6, -6.4), (3.2, -11), (2.8, -16.6)], [(4.6, 2.4), (5.0, 3.0), (4.4, 2.4)], SQUARE)
        around(p, "Secondary", math.pi / 2, [(2.6, -8.0), (3.0, -11.6), (2.6, -15.8)], [(3.6, 1.8), (4.0, 2.2), (3.4, 1.8)], SQUARE)
    elif design == "ram":
        # A round, layered guard like a tank's mantlet.
        for i, (r, z, c) in enumerate(((8.9, 0, "Primary"), (8.2, -4.6, "Secondary"))):
            shell(p, c, [at(-4 + i * 5, 0, 8.4 - i * 3.6), at(4 + i * 2, 0, 8.6 + z * 0.7), at(r, 0, 3.4 + z), at(r + 0.5, 0, -4.4 + z)], [(5.0, 1.0), (7.4, 1.7), (7.6, 1.8), (5.6, 1.1)], at(0.7, 0, 1), side=FRONT)
        around(p, "Primary", 0, [(2.4, -6.0), (3.4, -11), (2.6, -17)], [(4.0, 2.0), (4.8, 3.0), (3.8, 2.2)])
        around(p, "Primary", math.pi / 2, [(2.8, -9.0), (3.3, -12.4), (2.8, -17)], [(3.4, 1.7), (4.0, 2.3), (3.2, 1.7)])
    elif design == "beast":
        # Three blades that sweep back over the shoulder like raised fur.
        for i, (y, k) in enumerate(((5.2, 0.86), (0.0, 1.0), (-5.0, 0.92))):
            shell(p, "Accent" if i == 1 else "Primary", [at(8.6, y * 0.8, -6.5), at(9.0, y, 1.6), at(6.2, y - 0.8, 8.4), at(2.0 - i, y - 4.6, 13.8 * k)], [(1.0, 0.8), (3.0, 1.7), (2.7, 1.5), (0.3, 0.3)], at(1, 0, 0.6), side=FRONT, section=KEEL)
        shell(p, "Secondary", [at(-3.5, 0, 6.2), at(3.0, 0, 7.2), at(7.0, 0, 2.6), at(7.4, 0, -4.0)], [(4.4, 1.0), (6.2, 1.5), (6.6, 1.6), (5.0, 1.0)], at(0.7, 0, 1), side=FRONT)
        armored(p, grade, 0, [(2.2, -5.0), (3.4, -10.6), (2.4, -17.4)], [(3.6, 1.8), (4.8, 3.2), (3.2, 2.0)], KEEL)
        around(p, "Secondary", math.pi / 2, [(2.8, -8.0), (3.4, -12), (2.8, -17.4)], [(2.6, 1.4), (3.8, 2.2), (2.4, 1.4)], KEEL)
    else:
        # A ring of plates around a bright shoulder.
        p.turned("Glow", (0.4, 0, 0), (7.4, 0, 0), [(0, 5.6), (0.6, 5.6), (1, 4.6)], 32)
        p.turned("Hardware", (6.6, 0, 0), (8.6, 0, 0), [(0, 5.0), (0.4, 5.2), (0.7, 4.6), (1, 3.4)], 32)
        p.turned("Accent", (8.2, 0, 0), (9.0, 0, 0), [(0, 2.8), (0.7, 2.8), (1, 2.2)], 24)
        for i in range(5):
            a = math.radians(-100 + i * 50)
            o = at(0.25, math.sin(a), math.cos(a)).normalized()
            across = o.cross(SIDE).normalized()
            shell(p, "Primary" if i % 2 == 0 else "Accent", [o * 8.6 - SIDE * 3.5, o * 9.6 + SIDE * 2.6, o * 7.4 + SIDE * 8.2], [(2.9, 1.0), (4.0, 1.7), (1.5, 0.8)], o, side=across)
        armored(p, grade, 0, [(2.4, -8.4), (3.2, -12), (2.6, -17.6)], [(3.6, 1.8), (4.6, 2.7), (3.4, 2.0)], SECTION)
        around(p, "Primary", math.pi / 2, [(3.8, -8.8), (4.4, -12.4), (3.8, -17.2)], [(3.0, 1.5), (3.8, 2.0), (2.8, 1.4)])
    hub(p, (0, 0, -UPPER), 5.6, 4.6)


def fore(p, grade, design):
    """The forearm: the widest part of the arm, and widest near the wrist."""
    bar(p, (0, 0, 0), (0, 0, -FORE), 3.4, 3.2)
    p.turned("Hardware", (0, 0, -FORE + 2.6), (0, 0, -FORE - 0.6), [(0, 5.4), (0.3, 6.2), (0.45, 5.4), (0.6, 6.2), (0.8, 5.6), (1, 5.0)], 32)
    half = math.pi / 2
    if design == "scrap":
        # A square chute of odd panels, with the inside left open over two pistons.
        around(p, "Primary", 0, [(3.4, 1.0), (4.6, -9), (5.2, -23)], [(5.2, 2.4), (6.6, 3.6), (7.6, 4.2)], SQUARE, 0, 0.42)
        around(p, "Secondary", 0, [(3.4, 1.0), (4.6, -9), (5.2, -23)], [(5.2, 2.4), (6.6, 3.6), (7.6, 4.2)], SQUARE, 0.46, 1)
        around(p, "Primary", half, [(3.4, -3.0), (4.8, -11), (5.6, -23)], [(4.4, 2.2), (6.0, 3.2), (7.2, 3.6)], SQUARE)
        around(p, "Accent", half, [(6.6, -13), (7.8, -16), (8.6, -20)], [(3.0, 1.2), (3.6, 1.6), (3.8, 1.6)], SQUARE)
        around(p, "Secondary", math.pi, [(3.2, -2.0), (4.4, -10), (5.0, -22)], [(4.8, 2.0), (5.8, 3.0), (6.8, 3.4)], SQUARE)
        for y in (2.6, -2.6):
            p.piston((-5.2, y, -3.0), (-6.6, y, -23.4), 1.4)
        bar(p, (-3.6, 0, -4.2), (-3.6, 0, -2.2), 2.6, 4.2)
        bar(p, (-4.6, 0, -24.4), (-4.6, 0, -22.4), 3.4, 4.6)
        p.hose([at(-4.0, -5.0, -1.0), at(-8.4, -5.6, -9), at(-7.6, -5.0, -20)], 0.8)
    elif design == "ram":
        # A sleeve with a second, wider one around it, like a gun that recoils.
        a, b = at(0, 0, -2.4), at(0, 0, -FORE + 2.0)
        p.turned("Secondary", a, a.lerp(b, 0.5), [(0, 4.6), (0.08, 5.6), (0.9, 6.0), (1, 5.6)], 36)
        for i in range(4):
            around(p, "Primary", half * i, [(5.0, -9.0), (5.8, -15), (6.0, -24.6)], [(3.8, 1.8), (5.0, 2.6), (5.4, 2.7)])
        p.turned("Accent", at(0, 0, -20.0), at(0, 0, -21.6), [(0, 8.4), (0.15, 9.0), (0.85, 9.0), (1, 8.4)], 8)
        for s in (1, -1):
            p.piston((s * 5.4, -5.4, -2.4), (s * 6.4, -6.4, -20.0), 1.1)
            bar(p, (s * 4.2, -4.4, -3.6), (s * 4.2, -4.4, -2.0), 2.2, 2.2)
    elif design == "beast":
        # Long scales with light between them, and a blade that stands up behind the elbow.
        for i, (angle, c) in enumerate(((0, None), (half, None), (math.pi, "Secondary"), (-half, "Secondary"))):
            line, sizes = [(3.4, 1.0), (5.6, -9.0), (6.6, -18), (5.4, -25.4)], [(2.6, 1.6), (5.6, 3.2), (6.6, 3.7), (4.8, 2.6)]
            if c:
                around(p, c, angle, [(3.2, -2.0), (4.8, -10), (5.4, -18), (4.8, -25)], [(2.4, 1.4), (4.8, 2.6), (5.6, 3.0), (4.2, 2.2)], KEEL)
            else:
                armored(p, grade, angle, line, sizes, KEEL)
        shell(p, "Accent", [at(0, -8.4, -19), at(0, -10.0, -9), at(0, -9.4, 1.0), at(0, -6.4, 11.5)], [(0.8, 0.8), (1.9, 2.2), (1.7, 2.0), (0.25, 0.3)], -FRONT, side=SIDE, section=KEEL)
        bar(p, (0, -5.4, -11.0), (0, -5.4, -7.0), 1.6, 3.4)
    else:
        # A bright core in a shell of plates that hang free.
        p.turned("Glow", at(0, 0, -1.5), at(0, 0, -FORE + 1.4), [(0, 3.4), (0.3, 5.0), (0.8, 6.0), (1, 5.0)], 32)
        for i in range(6):
            angle = i * math.tau / 6
            c = "Primary" if i % 2 == 0 else "Secondary"
            for j, (t, u) in enumerate(((0, 0.29), (0.34, 0.66), (0.71, 1))):
                around(p, "Accent" if (i % 2 and j == 1) else c, angle, [(5.0, 0.4), (7.2, -9), (8.6, -18), (7.6, -25)], [(2.0, 1.0), (3.2, 1.7), (4.0, 2.0), (3.3, 1.5)], SECTION, t, u)
        for z, r in ((-7.6, 5.6), (-17.0, 6.8)):
            p.turned("Hardware", at(0, 0, z), at(0, 0, z - 1.0), [(0, r), (0.3, r + 0.5), (0.7, r + 0.5), (1, r)], 32)


def finger(p, x, w, channel, tip="Hardware", bony=0.0, length=1.0):
    """One finger of a closed fist: the first bone runs forward and down from the knuckle, the second one folds back under it."""
    a, b, c, d = at(x, 1.0, -3.4), at(x, 3.6, -11.2 * length), at(x, -1.4, -13.6 * length), at(x, -4.4, -9.4)
    shell(p, channel, [a, a.lerp(b, 0.5) + FRONT * 0.8, b], [(w * 0.92, 2.2), (w, 2.8), (w * 0.96, 2.6)], FRONT, side=SIDE, section=SQUARE)
    shell(p, channel, [b + at(0, 0.4, -0.6), b.lerp(c, 0.5) - UP * (0.5 + bony), c], [(w * 0.96, 2.2 + bony * 0.5), (w, 2.7 + bony), (w * 0.92, 2.2)], -UP, side=SIDE, section=KEEL if bony else SQUARE)
    shell(p, tip, [c, d], [(w * 0.86, 1.8), (w * 0.7, 1.4)], -FRONT, side=SIDE, section=SQUARE)
    p.turned("Hardware", b - SIDE * w * 0.98, b + SIDE * w * 0.98, [(0, 2.1), (1, 2.1)], 20)
    p.turned("Hardware", a + at(-w * 0.98, 0.4, 0), a + at(w * 0.98, 0.4, 0), [(0, 2.4), (1, 2.4)], 20)


def thumb(p, channel, k=1.0):
    """It lies across the front of the fingers, on the side of the body."""
    a, b, c = at(-7.4 * k, 2.4, -3.6), at(-7.6 * k, 6.6, -8.0), at(-2.4, 7.6, -10.0)
    p.ball("Hardware", a, 2.5)
    shell(p, channel, [a, b], [(2.0, 1.9), (2.3, 2.2)], -SIDE + FRONT * 0.5, side=(UP * 0.7 + FRONT * 0.7).normalized(), section=SQUARE)
    p.ball("Hardware", b, 2.1)
    shell(p, channel, [b, c], [(2.2, 1.9), (1.7, 1.5)], FRONT, side=UP, section=SQUARE)


def hand(p, grade, design):
    """The fist. Its knuckles are the lowest point of the hanging arm, and its front when the arm is stretched out."""
    p.ball("Hardware", (0, 0, 0.4), 5.0)
    p.loft("Hardware", frame((0, -0.4, 0), SIDE, FRONT), [[(x * k, y * k, z) for x, y in box(-7.4, -4.4, 7.4, 4.2, 1.6)] for z, k in ((-0.4, 0.8), (-2.0, 1.0), (-9.5, 0.98))])
    if design == "scrap":
        # An engine block with four mismatched pistons as fingers.
        shell(p, "Secondary", [at(0, -3.2, 0.6), at(0, -4.6, -4.6), at(0, -4.0, -9.4)], [(7.4, 1.8), (8.6, 2.6), (7.6, 1.8)], -FRONT, side=SIDE, section=SQUARE)
        for i, x in enumerate((-6.6, -2.2, 2.2, 6.6)):
            finger(p, x, 2.0, ("Primary", "Primary", "Accent", "Secondary")[i])
        thumb(p, "Primary", 1.16)
    elif design == "ram":
        # Three broad fingers behind one flat steel ram.
        shell(p, "Primary", [at(0, -2.8, 0.8), at(0, -4.6, -4.8), at(0, -4.0, -10.4)], [(7.0, 1.8), (8.4, 2.7), (7.6, 1.9)], -FRONT, side=SIDE)
        for x in (-5.8, 0, 5.8):
            finger(p, x, 2.7, "Primary")
        shell(p, "Accent", [at(-9.6, 0.6, -13.6), at(0, 0.6, -14.8), at(9.6, 0.6, -13.6)], [(4.4, 1.6), (5.2, 2.6), (4.4, 1.6)], -UP, side=FRONT, section=SQUARE)
        thumb(p, "Secondary", 1.12)
    elif design == "beast":
        # Four fingers that each end in a pointed knuckle.
        shell(p, "Primary", [at(0, -2.6, 1.6), at(0, -4.8, -4.4), at(0, -3.6, -10.6)], [(5.6, 1.6), (8.4, 2.8), (6.4, 1.8)], -FRONT, side=SIDE, section=GROOVE)
        for i, x in enumerate((-6.6, -2.2, 2.2, 6.6)):
            finger(p, x, 1.95, "Primary" if i % 2 else "Secondary", bony=1.8, length=1.06 if i in (1, 2) else 0.98)
        p.turned("Glow", at(-8.0, 2.2, -5.0), at(8.0, 2.2, -5.0), [(0, 1.9), (1, 1.9)], 18)
        thumb(p, "Accent", 1.14)
    else:
        # Smooth plates over a bright palm.
        p.turned("Glow", at(-8.0, 0.4, -7.4), at(8.0, 0.4, -7.4), [(0, 4.0), (0.1, 4.6), (0.9, 4.6), (1, 4.0)], 28)
        for s in (1, -1):
            p.turned("Hardware", at(s * 7.4, 0.4, -7.4), at(s * 9.2, 0.4, -7.4), [(0, 4.7), (0.5, 4.9), (0.8, 4.3), (1, 3.2)], 28)
        shell(p, "Primary", [at(0, -4.4, 1.8), at(0, -6.4, -4.4), at(0, -5.8, -10.6)], [(6.0, 1.5), (8.6, 2.4), (6.6, 1.5)], -FRONT, side=SIDE)
        shell(p, "Accent", [at(0, -7.4, -0.6), at(0, -8.6, -4.6), at(0, -7.8, -8.6)], [(1.6, 0.8), (3.0, 1.2), (1.4, 0.7)], -FRONT, side=SIDE, section=KEEL)
        for i, x in enumerate((-6.9, -2.3, 2.3, 6.9)):
            finger(p, x, 2.0, "Primary", tip="Accent", bony=0.5)
        thumb(p, "Primary", 1.18)


PIECES = {"Upper": upper, "Fore": fore, "Hand": hand}


def worn(p, grade, seed):
    chips(p, CHIPS[grade - 1], seed)
    if grade < 4:
        chips(p, CHIPS[grade - 1] // 2, seed + 1, "Secondary")
