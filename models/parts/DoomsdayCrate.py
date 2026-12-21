"""Doomsday Crate: a clock wired to two rockets. Its hours are the twelve grades. The ones it can hold are lit, and it is
almost midnight. The face drops open."""

import math

from mathutils import Matrix, Vector

from kit.crate import back, flat, front, stripes
from kit.kit import Part, box, frame

SIZE = (13.4, 9.0, 11.6)
LOOK = ("#e06a24", "#343a42", "#efe2c4", "#ff3018", "#1a1d22", "#9aa1a6")
OPEN = ("turn", (0, 2.35, -3.75), (1, 0, 0), -92)
move = Matrix.Translation
R, MID = 4.25, 0.25


def body():
    p = Part("DoomsdayCrate", SIZE, seed=41)
    c = Vector((0, 0, MID))
    a, b = c + Vector((0, -3.0, 0)), c + Vector((0, 2.2, 0))
    f = lambda y: (y + 3.0) / 5.2
    # The drum: hollow in front, ribbed around, stepped at the back.
    out = [(f(2.2), 3.45), (f(2.2), R - 0.1), (f(2.0), R), (f(1.2), R), (f(1.1), R - 0.3), (f(0.7), R - 0.3), (f(0.6), R), (f(-0.4), R), (f(-0.5), R - 0.3), (f(-0.9), R - 0.3), (f(-1.0), R), (f(-1.9), R), (f(-2.2), R - 0.5), (0, R - 1.2)]
    p.turned("Primary", a, b, [(f(0.2), 3.45)] + out, 56)
    p.turned("Glow", c + Vector((0, 0.1, 0)), c + Vector((0, 0.9, 0)), [(0, 3.2), (0.8, 3.2), (1, 3.0)], 40)
    # Clockwork in front of the light.
    for x, z, r, n in ((-1.1, 0.75, 1.35, 14), (1.15, -0.55, 1.55, 16), (-0.9, -1.75, 0.85, 10)):
        g = front(0.85, x, MID + z)
        p.turned("Hardware", g @ Vector((0, 0, 0)), g @ Vector((0, 0, 0.35)), [(0, r * 0.86), (0.8, r * 0.86), (1, r * 0.8)], 28)
        for i in range(n):
            p.slab("Hardware", g @ Matrix.Rotation(2 * math.pi / n * i, 4, "Z") @ move((r * 0.82, 0, 0.02)), box(0, -0.13, r * 0.2, 0.13, 0.04), 0.3, 0.04)
        p.turned("Accent", g @ Vector((0, 0, 0.3)), g @ Vector((0, 0, 0.6)), [(0, r * 0.35), (0.7, r * 0.35), (1, r * 0.24)], 16)
    # The base: a wide foot with warning stripes, and the hinge of the face.
    foot = [(-4.6, -3.2), (4.6, -3.2), (4.6, 2.6), (4.1, 3.1), (3.5, 3.1), (3.3, 1.6), (-3.3, 1.6), (-3.5, 3.1), (-4.1, 3.1), (-4.6, 2.6)]
    p.slab("Secondary", flat(0, 0, -5.4), foot, 0.95, 0.2, both=True)
    stripes(p, "Primary", front(1.57, 0, -4.92), 6.2, 0.6, 10)
    for s in (1, -1):
        p.slab("Secondary", frame((s * 2.6 - 0.5, 0, 0), (0, 1, 0), (0, 0, 1)), [(-2.7, -4.6), (1.9, -4.6), (1.5, -3.0), (0.6, -2.4), (-1.6, -2.4), (-2.4, -3.0)], 1.0, 0.18, both=True)
        p.turned("Hardware", (s * 1.3, 2.35, -3.75), (s * 2.7, 2.35, -3.75), [(0, 0.34), (0.1, 0.42), (0.9, 0.42), (1, 0.34)], 16)
        p.slab("Hardware", frame((s * 2.0 - 0.45, 0, 0), (0, 1, 0), (0, 0, 1)), [(0.9, -4.6), (1.6, -4.6), (2.25, -4.1), (2.25, -3.5), (0.9, -3.5)], 0.9, 0.12, both=True)
        # A rocket on each side, clamped to the drum.
        x = s * 5.45
        low, high = -4.9, 5.1
        t = lambda z: (z - low) / (high - low)
        p.turned("Accent", (x, -0.3, low), (x, -0.3, high), [(t(-4.0), 0.9), (t(-3.9), 1.08), (t(2.6), 1.08), (t(2.7), 0.95)], 28)
        p.turned("Primary", (x, -0.3, 2.65), (x, -0.3, high), [(0, 1.0), (0.05, 1.1), (0.2, 1.08), (0.45, 0.88), (0.7, 0.58), (0.9, 0.25), (1, 0.08)], 28)
        p.turned("Hardware", (x, -0.3, -4.95), (x, -0.3, -3.95), [(0, 0.85), (0.1, 0.9), (0.7, 0.62), (1, 0.75)], 24)
        p.turned("Glow", (x, -0.3, -5.0), (x, -0.3, -4.8), [(0, 0.55), (1, 0.6)], 20)
        for z in (1.7, -1.3):
            p.turned("Hardware", (x, -0.3, z), (x, -0.3, z + 0.75), [(0, 1.14), (0.1, 1.26), (0.9, 1.26), (1, 1.14)], 28)
            p.slab("Hardware", frame((min(s * 3.4, s * 5.0), 0, 0), (0, 1, 0), (0, 0, 1)), box(-0.9, z + 0.05, 0.3, z + 0.7, 0.12), 1.6, 0.08, both=True)
            p.bolt(front(0.85, x, z + 0.37), 0, 0, 0, 0.2)
        for i in range(4):
            turn = math.pi / 4 + math.pi / 2 * i
            m = move((x, -0.3, 0)) @ Matrix.Rotation(turn, 4, "Z")
            way = m.to_3x3() @ Vector((1, 0, 0))
            p.slab("Primary", frame(m @ Vector((0, 0.12, 0)), way, (0, 0, 1)), [(0.9, -4.3), (1.75, -5.0), (1.8, -4.0), (1.0, -2.4)], 0.24, 0.06, both=True)
        p.band("Primary", move((x, -0.3, 0)), [(math.cos(math.pi / 14 * i) * 1.13, math.sin(math.pi / 14 * i) * 1.13) for i in range(28)], 0, 0.2, 0.4, 0.4)
        # The wires that set it off.
        for d in (0, 0.45):
            p.hose([(x - s * 0.2, -0.5 - d, 3.4), (x - s * 0.9, -0.6 - d, 4.9 + d * 0.5), (s * 2.6, -0.8 - d, 5.1 + d * 0.5), (s * 1.6, -0.9 - d, 4.1)], 0.17, "Hardware" if d else "Primary")
    # The siren on top.
    p.turned("Hardware", (0, -0.5, 4.2), (0, -0.5, 4.95), [(0, 1.35), (0.5, 1.35), (0.65, 1.05), (1, 1.0)], 28)
    p.caged_glow((0, -0.5, 4.9), (0, -0.5, 5.7), 0.85, 8)
    p.turned("Hardware", (0, -0.5, 5.65), (0, -0.5, 6.0), [(0, 0.92), (0.4, 0.92), (1, 0.55)], 24)
    q = back(-2.95, 0, MID)
    p.turned("Secondary", q @ Vector((0, 0, 0)), q @ Vector((0, 0, -0.001)) + Vector((0, -0.5, 0)), [(0, 2.6), (0.6, 2.6), (1, 2.3)], 36)
    return p


def lid():
    p = Part("DoomsdayCrateLid", SIZE, seed=42)
    c = front(2.25, 0, MID)
    at = lambda x, y, z: c @ Vector((x, y, z))
    circle = lambda r, n=56: [(math.cos(2 * math.pi / n * i) * r, math.sin(2 * math.pi / n * i) * r) for i in range(n)]
    p.turned("Hardware", at(0, 0, 0), at(0, 0, 0.6), [(0, 4.0), (0.3, 4.15), (1, 4.15)], 56)
    p.band("Primary", c, circle(4.5), 0, 0.85, 0.05, 1.15)
    p.turned("Accent", at(0, 0, 0.5), at(0, 0, 0.75), [(0, 3.7), (0.6, 3.7), (1, 3.62)], 56)
    for i in range(12):
        p.bolt(c, math.cos(math.pi / 6 * i + math.pi / 12) * 4.08, math.sin(math.pi / 6 * i + math.pi / 12) * 4.08, 1.17, 0.16)
    # Hour n is grade n. This crate holds 5 to 12, so those are lit.
    for hour in range(1, 13):
        # The plane's u runs to the crate's left, so the hours turn the other way in it.
        m = c @ Matrix.Rotation(math.pi / 2 - math.pi / 6 * hour, 4, "Z")
        big = hour % 3 == 0
        p.slab("Hardware", m, box(2.35 if big else 2.55, -0.36 if big else -0.27, 3.45, 0.36 if big else 0.27, 0.08), 0.9, 0.05)
        if hour >= 5:
            p.slab("Glow", m, box(2.47 if big else 2.67, -0.24 if big else -0.16, 3.33, 0.24 if big else 0.16, 0.06), 1.0, 0.04)
    # Minutes to midnight. In this plane, a turn to the plus side is a turn back.
    for turn, long, wide, z in ((math.pi / 2, 1.95, 0.4, 1.0), (math.pi / 2 + 0.42, 3.0, 0.26, 1.2)):
        m = c @ Matrix.Rotation(turn, 4, "Z")
        p.slab("Hardware", m, [(-0.8, -wide * 0.6), (0.2, -wide * 0.55), (long - 0.65, -wide * 0.55), (long - 0.65, -wide * 1.1), (long, 0), (long - 0.65, wide * 1.1), (long - 0.65, wide * 0.55), (0.2, wide * 0.55), (-0.8, wide * 0.6)], z, 0.06)
    p.turned("Primary", at(0, 0, 0.6), at(0, 0, 1.55), [(0, 0.62), (0.8, 0.62), (1, 0.45)], 28)
    p.bolt(c, 0, 0, 1.5, 0.24)
    p.slab("Hardware", frame((-1.2, 0, 0), (0, 1, 0), (0, 0, 1)), [(2.05, -4.1), (2.75, -4.05), (3.1, -3.2), (2.3, -3.2)], 2.4, 0.1, both=True)
    return p
