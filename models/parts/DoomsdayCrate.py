"""Doomsday Crate: a bomb crate with a doomsday clock on the front and a rocket strapped to each side. The hours are the
twelve grades. The ones it can hold are lit, and it is almost midnight."""

import math

from mathutils import Matrix, Vector

from kit.crate import cap, eight, flat, front, guards, latch, pins, side, stripes, tub
from kit.kit import Part, box, frame

SIZE = (14.0, 10.1, 10.7)
LOOK = ("#e06a24", "#343a42", "#efe2c4", "#ff3018", "#1a1d22", "#9aa1a6")
OPEN = ("turn", (0, -3.95, 1.4), (1, 0, 0), 70)
X, Y = 4.5, 3.8
MID = -1.75
move = Matrix.Translation


def clock(p):
    c = front(Y + 0.1, 0, MID)
    at = lambda x, y, z: c @ Vector((x, y, z))
    circle = [(math.cos(math.pi / 24 * i) * 2.75, math.sin(math.pi / 24 * i) * 2.75) for i in range(48)]
    p.turned("Hardware", at(0, 0, -0.2), at(0, 0, 0.5), [(0, 2.6), (1, 2.6)], 48)
    p.band("Primary", c, circle, 0, 0.5, -0.1, 0.95)
    p.turned("Accent", at(0, 0, 0.42), at(0, 0, 0.6), [(0, 2.32), (0.6, 2.32), (1, 2.26)], 48)
    for i in range(12):
        a = math.pi / 6 * i + math.pi / 12
        p.rivet(c, math.cos(a) * 2.5, math.sin(a) * 2.5, 0.85, 0.11)
    # Hour n is grade n. This crate holds 5 to 12, so those are lit.
    for hour in range(1, 13):
        m = c @ Matrix.Rotation(math.pi / 2 - math.pi / 6 * hour, 4, "Z")
        wide = 0.28 if hour % 3 == 0 else 0.21
        p.slab("Hardware", m, box(1.4 if hour % 3 == 0 else 1.55, -wide, 2.14, wide, 0.06), 0.7, 0.04)
        if hour >= 5:
            p.slab("Glow", m, box(1.5 if hour % 3 == 0 else 1.65, -wide + 0.09, 2.05, wide - 0.09, 0.04), 0.78, 0.03)
    # Minutes to midnight. In this plane, a turn to the plus side is a turn back.
    for turn, long, wide, z in ((math.pi / 2, 1.2, 0.27, 0.78), (math.pi / 2 + 0.42, 1.85, 0.19, 0.92)):
        m = c @ Matrix.Rotation(turn, 4, "Z")
        p.slab("Hardware", m, [(-0.5, -wide * 0.6), (long - 0.45, -wide * 0.55), (long - 0.45, -wide * 1.1), (long, 0), (long - 0.45, wide * 1.1), (long - 0.45, wide * 0.55), (-0.5, wide * 0.6)], z, 0.04)
    p.turned("Primary", at(0, 0, 0.5), at(0, 0, 1.12), [(0, 0.4), (0.8, 0.4), (1, 0.28)], 24)


def body():
    p = Part("DoomsdayCrate", SIZE, seed=41)
    tub(p, "Secondary", [(-4.7, eight(X, Y, 0.6)), (1.4, eight(X, Y, 0.6))], 0.8, 0.0)
    p.slab("Glow", flat(0, 0, -0.05), eight(X - 1.05, Y - 1.05, 0.5), 0.9, 0.2)
    guards(p, "Primary", X, Y, -4.8, 1.2, 1.2, 0.32)
    for z in (-4.95, 0.75):
        p.band("Hardware", flat(), eight(X, Y, 0.6), -0.18, 0.5, z, 0.6)
    p.slab("Hardware", flat(0, 0, -5.35), eight(X + 0.6, Y + 0.3, 0.8), 0.55, 0.15, both=True)
    clock(p)
    b = front(-Y + 0.05, 0, -1.7) @ Matrix.Rotation(math.pi, 4, "Y")
    p.slab("Primary", b, box(-2.7, -2.0, 2.7, 2.0, 0.5), 0.3, 0.1)
    p.vent(b @ move((0, 0, 0.27)), 3.8, 2.6, 6)
    for s in (1, -1):
        # A rocket on each side, clamped to the crate.
        x, y = s * 5.85, 0.0
        low, high = -4.6, 4.4
        t = lambda z: (z - low) / (high - low)
        p.turned("Accent", (x, y, low), (x, y, high), [(t(-3.9), 0.75), (t(-3.8), 0.95), (t(2.2), 0.95), (t(2.3), 0.8)], 28)
        p.turned("Primary", (x, y, 2.25), (x, y, high), [(0, 0.88), (0.05, 0.98), (0.2, 0.95), (0.45, 0.78), (0.7, 0.52), (0.9, 0.24), (1, 0.08)], 28)
        p.turned("Hardware", (x, y, -4.75), (x, y, -3.85), [(0, 0.76), (0.1, 0.8), (0.7, 0.55), (1, 0.66)], 24)
        p.turned("Glow", (x, y, -4.8), (x, y, -4.62), [(0, 0.48), (1, 0.52)], 20)
        for z in (0.2, -2.9):
            p.turned("Hardware", (x, y, z), (x, y, z + 0.7), [(0, 1.0), (0.1, 1.12), (0.9, 1.12), (1, 1.0)], 28)
            p.slab("Hardware", frame((min(s * 4.3, s * 5.3), 0, 0), (0, 1, 0), (0, 0, 1)), box(-0.9, z + 0.02, 0.9, z + 0.68, 0.12), 1.0, 0.08, both=True)
            p.bolt(front(y + 1.08, x, z + 0.35), 0, 0, 0, 0.18)
        for i in range(4):
            m = move((x, y, 0)) @ Matrix.Rotation(math.pi / 4 + math.pi / 2 * i, 4, "Z")
            way = m.to_3x3() @ Vector((1, 0, 0))
            p.slab("Primary", frame(m @ Vector((0, 0.1, 0)), way, (0, 0, 1)), [(0.8, -4.2), (1.45, -4.85), (1.5, -4.0), (0.88, -2.95)], 0.2, 0.05, both=True)
        p.band("Primary", move((x, y, 0)), [(math.cos(math.pi / 14 * i) * 1.0, math.sin(math.pi / 14 * i) * 1.0) for i in range(28)], 0, 0.18, -1.0, 0.35)
        # The wires from the clock to the rockets.
        for d in (0, 0.4):
            p.hose([(s * 2.3, Y + 0.3, MID + 0.7 + d), (s * 3.6, Y + 1.0, MID + 1.0 + d), (s * 5.3, 2.4, MID + 0.9 + d), (x, 0.85, MID + 0.6 + d)], 0.15, "Hardware" if d else "Primary")
        latch(p, s * 3.7, Y + 0.28, 1.4, True, 0.85)
    pins(p, 1.4, -3.95, [(-3.4, -1.5), (1.5, 3.4)], 0.4)
    return p


def lid():
    p = Part("DoomsdayCrateLid", SIZE, seed=42)
    outside = [(1.48, eight(X + 0.03, Y + 0.03, 0.6)), (2.5, eight(X + 0.03, Y + 0.03, 0.6)), (3.1, eight(X - 0.55, Y - 0.55, 0.5)), (3.3, eight(X - 0.8, Y - 0.8, 0.45))]
    cap(p, "Primary", outside, 0.85, 2.1)
    guards(p, "Secondary", X, Y, 1.6, 2.6, 1.2, 0.32, False)
    p.band("Hardware", flat(), eight(X, Y, 0.6), -0.18, 0.5, 1.48, 0.4)
    # Warning stripes over the clock, and the siren on top.
    q = front(Y - 0.02, 0, 2.2)
    p.slab("Accent", q, box(-2.5, -0.32, 2.5, 0.34, 0.08), 0.16, 0.05)
    stripes(p, "Hardware", q @ move((0, 0.01, 0.12)), 4.7, 0.5, 8)
    top = eight(X - 1.3, Y - 1.2, 0.45)
    p.slab("Secondary", flat(0, 0, 3.2), top, 0.3, 0.1)
    for x in (-2.75, 2.75):
        for y in (-2.1, 2.1):
            p.bolt(flat(x, y, 3.45), 0, 0, 0, 0.22)
    p.turned("Hardware", (0, 0, 3.4), (0, 0, 3.95), [(0, 1.35), (0.5, 1.35), (0.65, 1.05), (1, 1.0)], 28)
    p.caged_glow((0, 0, 3.9), (0, 0, 4.65), 0.85, 8)
    p.turned("Hardware", (0, 0, 4.6), (0, 0, 4.95), [(0, 0.92), (0.4, 0.92), (1, 0.55)], 24)
    for s in (1, -1):
        latch(p, s * 3.7, Y + 0.28, 1.4, False, 0.85)
    pins(p, 1.4, -3.95, [(-1.4, 1.4)], 0.4)
    return p
