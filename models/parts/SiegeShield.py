"""Rampart: the Siege shield. A dish of eight armored leaves as big as its block, with battlements on its rim and a furnace in the middle."""

import math

from mathutils import Matrix, Vector

from kit.block import TOP, on
from kit.dish import aim, base, leaf, rib, spot, strut
from kit.kit import Part, box, frame

GRADE = "Siege"


def bowl(r):
    return 0.055 * r * r


def build():
    p = Part("SiegeShield", (14, 14, 14), seed=906)
    p.rays = 1200
    base(p)
    at = aim((0, 3.6, 0.75))
    step = math.pi / 4
    flat = 5.0 * math.tan(step / 2)
    for i in range(8):
        a = step * i - step / 2
        # A thick leaf, and a second layer on its outer half.
        leaf(p, "Primary", at, 1.4, 5.7, a + 0.03, a + step - 0.03, bowl, 0.8, 5, 4)
        leaf(p, "Primary", at, 3.5, 5.5, a + 0.1, a + step - 0.1, lambda r: bowl(r) + 0.35, 0.6, 3, 4)
        rib(p, "Accent", at, a, 1.6, 5.9, bowl, 0.6, 0.75, 0.9)
        for r in (2.6, 4.2, 5.4):
            p.rivet(at @ Matrix.Rotation(a, 4, "Z"), r, 0, bowl(r) + 0.7, 0.24)
        # The rim: a block on each leaf, with two teeth of the battlements.
        block = at @ Matrix.Rotation(a + step / 2, 4, "Z")
        rim = [(4.95, -flat), (5.75, -flat - 0.2), (5.75, flat + 0.2), (4.95, flat)]
        p.slab("Primary", block @ Matrix.Translation((0, 0, 0.2)), rim, 2.6, 0.25, both=True)
        p.slab("Accent", block @ Matrix.Translation((0, 0, 2.5)), box(5.05, -1.6, 5.65, 1.6, 0.15), 0.55, 0.12)
        for s in (1, -1):
            tooth = box(5.6, s * 1.35 - 0.6, 6.2, s * 1.35 + 0.6, 0.15)
            p.slab("Primary", block @ Matrix.Translation((0, 0, 0.5)), tooth, 1.9, 0.2, both=True)
    # The furnace: a drum with a grate.
    v = lambda z: at @ Vector((0, 0, z))
    p.turned("Primary", v(-5.2), v(1.6), [(0, 2.6), (0.06, 3.0), (0.5, 3.0), (0.6, 2.4), (0.9, 2.4), (1, 2.0), (1, 1.6), (0.86, 1.5)], 28)
    p.turned("Glow", v(0.5), v(1.7), [(0, 1.55), (1, 1.4)], 24)
    p.turned("Accent", v(1.4), v(2.0), [(0, 2.15), (0.6, 2.15), (1, 1.95), (1, 1.5), (0, 1.5)], 28)
    for x in (-0.9, -0.3, 0.3, 0.9):
        p.slab("Accent", at @ Matrix.Translation((x, 0, 1.45)), box(-0.13, -1.6, 0.13, 1.6, 0.03), 0.45, 0.06, both=True)
    for i in range(6):
        a = math.pi * i / 3
        p.horn("Accent", [at @ spot(2.4, a, -2.2), at @ spot(3.6, a, -1.8), at @ spot(4.4, a, 0.2)], [0.5], 12)
    # Two buttresses hold it up from behind.
    for s in (1, -1):
        wall = [(-5.6, -2.9), (2.6, -2.9), (2.6, -1.0), (0.6, 2.6), (-2.2, 2.6), (-5.6, -1.4)]
        p.slab("Primary", frame((s * 2.4 - 0.7, 0, 0), (0, 1, 0), (0, 0, 1)), wall, 1.4, 0.35, both=True)
        for y, z in ((-4.4, -2.1), (-3.2, -1.2), (0.6, -2.0)):
            p.bolt(frame((s * 3.1, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.34)
        strut(p, (s * 4.6, -3.6, -2.5), (s * 4.0, 3.5, 2.0), 0.6)
        p.slab("Accent", on(TOP, -2.95, 0, s * 4.6, -3.6), box(-0.9, -0.9, 0.9, 0.9, 0.25), 0.8, 0.15, both=True)
    p.slab("Primary", on(TOP, -3.0), box(-5.2, -4.6, 5.2, 2.4, 1.2), 0.8, 0.25, both=True)
    return p
