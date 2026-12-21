"""Lockbox: a steel crate with one job, staying shut. Stacked plates, straps all around and a huge padlock on the front."""

import math

from mathutils import Matrix, Vector

from kit.crate import cap, eight, flat, front, grab, guards, pins, side, strap, tub
from kit.kit import Part, box

SIZE = (13.4, 11.3, 10.2)
LOOK = ("#2fa07a", "#33454f", "#ffd84f", "#c9ffe6", "#1b262c", "#aab6ba")
OPEN = ("turn", (0, -3.95, 1.0), (1, 0, 0), 72)
X, Y = 5.3, 3.8
STRAPS = (-3.0, 3.0)


def body():
    p = Part("Lockbox", SIZE, seed=21)
    # The plates, pressed together with a groove between each two.
    rings, z = [], -4.4
    for _ in range(7):
        rings += [(z, eight(X - 0.14, Y - 0.14, 0.6)), (z + 0.08, eight(X, Y, 0.62)), (z + 0.66, eight(X, Y, 0.62)), (z + 0.74, eight(X - 0.14, Y - 0.14, 0.6))]
        z += 0.77
    tub(p, "Detail", rings, 0.8, -0.5)
    p.slab("Glow", flat(0, 0, -0.55), eight(X - 1.1, Y - 1.1, 0.5), 1.0, 0.2)
    guards(p, "Primary", X, Y, -4.6, 0.7, 1.35, 0.3)
    p.band("Secondary", flat(), eight(X, Y, 0.62), -0.2, 0.5, -4.7, 0.8)
    p.band("Accent", flat(), eight(X, Y, 0.62), -0.14, 0.45, 0.62, 0.35)
    for a in (1, -1):
        for b in (1, -1):
            p.slab("Hardware", flat(a * 4.1, b * 2.8, -5.1), box(-1.0, -0.8, 1.0, 0.8, 0.25), 0.6, 0.12)
        c = side(a * (X - 0.05), 0, -1.6)
        p.slab("Primary", c, box(-1.8, -1.4, 1.8, 1.4, 0.4), 0.3, 0.1)
        grab(p, c @ Matrix.Translation((0, 0.1, 0.25)), 2.4, 0.9, 0.2)
    for x in STRAPS:
        strap(p, "Secondary", x, 1.0, [(Y - 0.02, 0.85), (Y - 0.02, -4.3)], 0.26, 0.08)
        for z in (-0.2, -2.0, -3.6):
            p.bolt(front(Y + 0.22, x, z), 0, 0, 0, 0.2)
    # The padlock: its own laminated body, a lit keyhole and a shackle through the staple.
    f = front(Y + 0.1, 0, -2.35)
    p.slab("Hardware", front(Y - 0.05, 0, -1.6), box(-2.1, -2.3, 2.1, 2.2, 0.4), 0.22, 0.08)
    shape = [(-1.75, -1.35), (1.75, -1.35), (1.95, -1.1), (1.95, 0.9), (1.6, 1.25), (-1.6, 1.25), (-1.95, 0.9), (-1.95, -1.1)]
    for i in range(4):
        p.slab("Primary" if i % 2 else "Secondary", f @ Matrix.Translation((0, 0, i * 0.34)), shape, 0.36, 0.07, both=True)
    p.band("Accent", f, shape, 0.1, 0.4, 1.36, 0.14)
    at = lambda z: f @ Vector((0, -0.1, z))
    p.turned("Hardware", at(1.3), at(1.62), [(0, 0.95), (0.7, 0.95), (1, 0.82)], 32)
    p.turned("Glow", f @ Vector((0, 0.08, 1.6)), f @ Vector((0, 0.08, 1.72)), [(0, 0.3), (1, 0.27)], 20)
    p.slab("Glow", f, [(-0.28, -0.65), (0.28, -0.65), (0.15, 0.1), (-0.15, 0.1)], 1.72, 0.03)
    arc = [(-1.15, 0, 1.0), (-1.15, 0, 1.7)] + [(-math.cos(math.pi / 6 * i) * 1.15, 0, 1.7 + math.sin(math.pi / 6 * i) * 1.15) for i in range(1, 6)] + [(1.15, 0, 1.7), (1.15, 0, 1.0)]
    p.horn("Detail", [(x, Y + 0.78, -2.35 + z) for x, _, z in arc], [0.36], 18)
    # The staple it hangs from.
    p.slab("Hardware", front(Y, 0, 0.1), box(-0.55, -0.45, 0.55, 0.45, 0.12), 0.45, 0.08)
    p.turned("Hardware", (-0.4, Y + 0.78, 0.1), (0.4, Y + 0.78, 0.1), [(0, 0.3), (0.15, 0.4), (0.85, 0.4), (1, 0.3)], 16)
    p.slab("Hardware", front(Y + 0.35, 0, 0.1), box(-0.3, -0.3, 0.3, 0.3, 0.08), 0.4, 0.05)
    p.slab("Primary", front(-Y + 0.04, 0, -1.6) @ Matrix.Rotation(math.pi, 4, "Y"), box(-3, -1.8, 3, 1.8, 0.5), 0.3, 0.1)
    pins(p, 1.0, -3.95, [(-3.9, -1.6), (1.6, 3.9)], 0.4)
    return p


def lid():
    p = Part("LockboxLid", SIZE, seed=22)
    # A thick stepped lid.
    outside = [(1.06, eight(X + 0.05, Y + 0.05, 0.6)), (2.1, eight(X + 0.05, Y + 0.05, 0.6)), (2.75, eight(X - 0.65, Y - 0.65, 0.55)), (3.0, eight(X - 0.9, Y - 0.9, 0.5))]
    cap(p, "Primary", outside, 0.9, 1.7)
    p.band("Accent", flat(), eight(X, Y, 0.62), -0.14, 0.45, 1.1, 0.3)
    guards(p, "Secondary", X, Y, 1.15, 2.15, 1.35, 0.3, False)
    top = eight(X - 1.5, Y - 1.35, 0.45)
    p.slab("Detail", flat(0, 0, 2.95), top, 0.3, 0.1)
    p.band("Secondary", flat(), top, 0.12, 0.45, 3.25, 0.14)
    for x in STRAPS:
        strap(p, "Secondary", x, 1.0, [(Y + 0.03, 1.12), (Y + 0.03, 2.1), (Y - 0.67, 2.75), (Y - 0.92, 3.0), (-Y + 0.92, 3.0), (-Y + 0.67, 2.75), (-Y - 0.03, 2.1), (-Y - 0.03, 1.4)], 0.32, 0.08)
        for y in (-1.9, 0, 1.9):
            p.bolt(flat(x, y, 3.3), 0, 0, 0, 0.22)
    # The hasp over the staple.
    p.slab("Hardware", front(Y + 0.03, 0, 1.6), box(-1.0, -0.45, 1.0, 0.45, 0.14), 0.4, 0.1)
    p.slab("Accent", front(Y + 0.36, 0, 1.5), box(-0.55, -0.85, 0.55, 0.4, 0.12), 0.26, 0.08)
    for x in (-0.75, 0.75):
        p.bolt(front(Y + 0.4, x, 1.6), 0, 0, 0, 0.15)
    pins(p, 1.0, -3.95, [(-1.5, 1.5)], 0.4)
    return p
