"""Pillar of Light: the God blink. A small round temple with four columns, steps and a ring of rays, and a shaft of light in its middle."""

import math

from mathutils import Matrix

from kit.blink import base, wall
from kit.block import TOP, on
from kit.kit import Part, box

GRADE = "God"
GLOW = "#ffe6a8"


def circle(r, sides=32):
    return [(math.cos(math.tau * (i + 0.5) / sides) * r, math.sin(math.tau * (i + 0.5) / sides) * r) for i in range(sides)]


def build():
    p = Part("GodBlink", (14, 14, 14), seed=1211)
    base(p, "Armored")
    # The light, from the floor through the hole in the roof, in a ring of gold at both ends.
    p.turned("Glow", (0, 0, -4.6), (0, 0, 6.9), [(0, 0.85), (0.1, 0.55), (0.9, 0.55), (1, 0.75)], 20)
    for z in (-4.8, 5.6):
        p.band("Accent", on(TOP, z), circle(2.1, 28), 0, 0.8, 0, 0.7)
    # Steps on all four sides.
    p.slab("Primary", on(TOP, -5.3), box(-6.5, -6.5, 6.5, 6.5, 1.0), 0.75, 0.2, both=True)
    p.band("Primary", on(TOP, -4.6), box(-6.0, -6.0, 6.0, 6.0, 1.46), 0, 2.2, 0, 0.7)
    # Columns with flutes around the posts, with gold at the foot and leaves at the top.
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = sx * 5.0, sy * 5.0
            flutes = [(math.cos(math.tau * i / 24) * (1.4 if i % 2 else 1.2), math.sin(math.tau * i / 24) * (1.4 if i % 2 else 1.2)) for i in range(24)]
            p.slab("Primary", on(TOP, -3.9, 0, x, y), flutes, 7.4, 0.06, both=True)
            p.turned("Accent", (x, y, -4.1), (x, y, -3.2), [(0, 1.75), (0.35, 1.85), (0.55, 1.5), (0.75, 1.6), (1, 1.4)], 24)
            p.turned("Accent", (x, y, 2.9), (x, y, 3.7), [(0, 1.4), (0.2, 1.6), (0.45, 1.45), (1, 1.85)], 24)
            for i in range(8):
                a = math.tau * i / 8
                c, s = math.cos(a), math.sin(a)
                p.horn("Accent", [(x + c * 1.35, y + s * 1.35, 2.9), (x + c * 1.6, y + s * 1.6, 3.6), (x + c * 1.95, y + s * 1.95, 3.7)], [0.34, 0.3, 0.06], 6, 0.4, (-s, c, 0))
            p.slab("Primary", on(TOP, 3.6, 0, x, y), box(-1.95, -1.95, 1.95, 1.95, 0.3), 0.6, 0.15, both=True)
    # The beam over the columns, a low roof and the rays.
    p.band("Primary", on(TOP, 4.1), box(-6.7, -6.7, 6.7, 6.7, 1.46), 0, 2.2, 0, 1.5)
    p.band("Accent", on(TOP, 5.5), box(-6.95, -6.95, 6.95, 6.95, 0.9), 0, 1.0, 0, 0.4)
    p.band("Primary", on(TOP, 5.5), circle(4.8), 0, 2.9, 0, 0.7)
    for i in range(16):
        ray = on(TOP, 6.0) @ Matrix.Rotation(math.tau * (i + 0.5) / 16, 4, "Z")
        long = 6.4 if i % 2 else 5.5
        p.slab("Accent", ray, [(2.0, -0.3), (long, -0.05), (long, 0.05), (2.0, 0.3)], 0.45, 0.04, both=True)
    # A sun on the beam on every side, and low walls between the columns with a gate of gold.
    for k in range(4):
        at = wall(k * math.pi / 2, 6.55)
        sun = [(math.cos(math.tau * i / 16) * (1.0 if i % 2 else 0.6), 4.85 + math.sin(math.tau * i / 16) * (1.0 if i % 2 else 0.6)) for i in range(16)]
        p.slab("Accent", at, sun, 0.4, 0.06)
        low = wall(k * math.pi / 2, 4.6)
        p.slab("Primary", low, [(-3.6, -4.2), (3.6, -4.2), (3.6, -2.2), (1.6, -2.9), (-1.6, -2.9), (-3.6, -2.2)], 0.8, 0.18, both=True)
        for x in (-2.7, 2.7):
            p.bolt(low, x, -3.3, 0.8, 0.28)
    return p
