"""Lockbox: one huge padlock. Stacked steel plates, a lit keyhole, and a shackle that pops up to open it."""

import math

from kit.crate import eight, flat, front, side, tub
from kit.kit import Part, box

SIZE = (11.0, 7.4, 11.0)
LOOK = ("#2fa07a", "#33454f", "#ffd84f", "#c9ffe6", "#1b262c", "#aab6ba")
OPEN = ("slide", (0, 0, 2.5))
X, Y = 5.0, 3.0


def body():
    p = Part("Lockbox", SIZE, seed=21)
    # The plates, pressed together with a groove between each two.
    rings, z = [], -4.1
    for _ in range(8):
        rings += [(z, eight(X - 0.16, Y - 0.16, 1.1)), (z + 0.08, eight(X, Y, 1.15)), (z + 0.5, eight(X, Y, 1.15)), (z + 0.58, eight(X - 0.16, Y - 0.16, 1.1))]
        z += 0.62
    tub(p, "Detail", rings, 0.85, -0.6)
    p.slab("Glow", flat(0, 0, -0.65), eight(X - 1.15, Y - 1.15, 0.6), 1.1, 0.2)
    # The rubber bumper it stands on.
    p.slab("Secondary", flat(0, 0, -5.2), eight(X + 0.3, Y + 0.3, 1.3), 1.5, 0.3, both=True)
    for x in (-3, 0, 3):
        for s in (1, -1):
            p.slab("Hardware", flat(x, s * (Y - 0.2), -5.35), box(-0.8, -0.65, 0.8, 0.65, 0.2), 0.7, 0.12)
    # The lock on the front: a shield with the keyhole in a turning ring.
    f = front(Y - 0.05, 0, -1.55)
    shield = [(-2.1, -2.0), (2.1, -2.0), (3.0, -1.1), (3.0, 1.5), (2.3, 2.2), (-2.3, 2.2), (-3.0, 1.5), (-3.0, -1.1)]
    p.armor("Primary", f, shield, 0.6)
    p.turned("Hardware", f @ _v(0, 0.1, 0.5), f @ _v(0, 0.1, 1.05), [(0, 1.75), (0.7, 1.75), (1, 1.55)], 40)
    p.turned("Accent", f @ _v(0, 0.1, 0.95), f @ _v(0, 0.1, 1.4), [(0, 1.4), (0.6, 1.4), (1, 1.2)], 40)
    p.turned("Hardware", f @ _v(0, 0.1, 1.3), f @ _v(0, 0.1, 1.5), [(0, 1.05), (1, 1.0)], 32)
    p.turned("Glow", f @ _v(0, 0.38, 1.4), f @ _v(0, 0.38, 1.6), [(0, 0.4), (1, 0.36)], 24)
    p.slab("Glow", f, [(-0.38, -0.65), (0.38, -0.65), (0.2, 0.4), (-0.2, 0.4)], 1.6, 0.04)
    for i in range(8):
        a = math.pi / 4 * i + math.pi / 8
        p.bolt(f, math.cos(a) * 1.58, 0.1 + math.sin(a) * 1.58, 0.98, 0.13)
    # Sides: a bolted green cheek with a vent, held by the rods that run through all plates.
    for s in (1, -1):
        c = side(s * (X - 0.05), 0, -1.7)
        p.slab("Primary", c, box(-1.5, -1.6, 1.5, 1.7, 0.45), 0.45, 0.14)
        p.band("Accent", c, box(-1.5, -1.6, 1.5, 1.7, 0.45), 0.12, 0.38, 0.45, 0.12)
        p.vent(c @ _m(0, 0.05, 0.42), 1.8, 2.0, 5)
        for y in (1, -1):
            p.turned("Hardware", (s * (X - 0.75), y * (Y - 0.75), 0.55), (s * (X - 0.75), y * (Y - 0.75), 0.98), [(0, 0.42), (0.7, 0.42), (1, 0.3)], 16)
    # Dents and repairs: this one has been hit before.
    p.patch("Hardware", f, -3.75, 1.35, 1.0, 1.3, 0.12)
    p.patch("Hardware", f, 3.8, -1.5, 1.0, 1.1, -0.1, welded=True)
    b = front(-Y + 0.05, 0, -1.6) @ _turn()
    p.slab("Primary", b, box(-3, -1.8, 3, 1.8, 0.6), 0.4, 0.14)
    p.vent(b @ _m(0, 0, 0.36), 4.2, 2.2, 6)
    return p


def _v(x, y, z):
    from mathutils import Vector

    return Vector((x, y, z))


def _m(x, y, z):
    from mathutils import Matrix

    return Matrix.Translation((x, y, z))


def _turn():
    from mathutils import Matrix

    return Matrix.Rotation(math.pi, 4, "Y")


def lid():
    p = Part("LockboxLid", SIZE, seed=22)
    # The top plate, with a collar for each leg of the shackle.
    p.slab("Primary", flat(0, 0, 1.02), eight(X + 0.15, Y + 0.15, 1.2), 1.0, 0.25, both=True)
    p.band("Accent", flat(), eight(X + 0.15, Y + 0.15, 1.2), 0.4, 0.75, 2.02, 0.14)
    p.slab("Secondary", flat(0, 0, 2.0), eight(X - 1.0, Y - 1.0, 0.7), 0.35, 0.14)
    for x in (-X + 1.05, X - 1.05):
        for y in (-Y + 0.95, Y - 0.95):
            p.bolt(flat(x, y, 2.0), 0, 0, 0, 0.26)
    leg = 2.75
    for s in (1, -1):
        p.turned("Hardware", (s * leg, 0, 1.9), (s * leg, 0, 2.95), [(0, 1.5), (0.45, 1.5), (0.55, 1.32), (0.9, 1.32), (1, 1.15)], 28)
        p.turned("Accent", (s * leg, 0, 2.9), (s * leg, 0, 3.15), [(0, 1.14), (0.6, 1.14), (1, 1.0)], 28)
        # What the plate pulls out: the end of the leg, notched for the bolt.
        p.turned("Detail", (s * leg, 0, 1.2), (s * leg, 0, 0.35), [(0, 0.82), (0.35, 0.82), (0.42, 0.58), (0.7, 0.58), (0.77, 0.82), (0.95, 0.82), (1, 0.7)], 24)
    crown = 3.35
    arc = [(-leg, 0, 2.6), (-leg, 0, crown)]
    arc += [(-math.cos(math.pi / 6 * i) * leg, 0, crown + math.sin(math.pi / 6 * i) * 2.35) for i in range(1, 6)]
    arc += [(leg, 0, crown), (leg, 0, 2.6)]
    p.horn("Detail", arc, [0.86], 24)
    # An armored sleeve around the top of the shackle.
    top = [(-math.cos(a) * leg, 0, crown + math.sin(a) * 2.35) for a in (math.pi * k for k in (0.3, 0.4, 0.5, 0.6, 0.7))]
    p.horn("Primary", top, [1.08, 1.12, 1.12, 1.12, 1.08], 24)
    for k in (0.3, 0.7):
        a = math.pi * k
        d = 0.05 if k < 0.5 else -0.05
        q = [(-math.cos(a + e) * leg, 0, crown + math.sin(a + e) * 2.35) for e in (-0.06 - d, 0.06 - d)]
        p.turned("Accent", q[0], q[1], [(0, 1.14), (0.15, 1.24), (0.85, 1.24), (1, 1.14)], 24)
    return p
