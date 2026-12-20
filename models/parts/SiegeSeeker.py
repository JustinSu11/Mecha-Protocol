"""Falconer: the Siege seeker. The big eye under a falcon's hood with a crest, and the talons that grip the frame like a glove."""

import math

from kit.kit import Part, box
from kit.seeker import base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, flank, flank_slab, top

GRADE = "Siege"


def build():
    p = Part("SiegeSeeker", (8, 20, 8), seed=1006)
    shield = [(-3.95, -1.5), (-2.3, -3.95), (2.3, -3.95), (3.95, -2.3), (3.95, 2.3), (2.3, 3.95), (-2.3, 3.95), (-3.95, 2.3)]
    base(p, "Wide eye", PLATE, shield)
    p.turned("Accent", (0, 5.0, 0), (0, 7.7, 0), [(0, 2.7), (0.45, 2.7), (0.72, 2.3), (0.9, 1.6), (1, 1.0)], 36)
    # The hood: curved plates over the eye that leave it free in front, and a beak below the barrel.
    for i in range(5):
        a = math.pi * (0.1 + 0.2 * i)
        c, s = math.cos(a), math.sin(a)
        path = [(c * 2.4, 3.5, s * 2.4), (c * 3.4, 4.9, s * 3.4), (c * 3.55, 7.0, s * 3.55), (c * 2.75, 9.0, s * 2.75)]
        p.horn("Primary", path, [0.6, 1.2, 1.15, 0.3], 6, 0.34, (-s, 0, c))
    p.horn("Accent", [(0, 6.4, -3.4), (0, 8.4, -3.2), (0, 9.6, -2.1)], [0.75, 0.6, 0.06], 6, 0.6, (1, 0, 0))
    # The crest: feathers on top of the hood that lean back.
    for i, (x, long) in enumerate(((-0.75, 2.6), (0, 3.8), (0.75, 2.6))):
        p.horn("Accent", [(x * 0.5, 4.6, 3.0), (x, 4.0 - long * 0.5, 3.55), (x * 1.5, 4.2 - long, 3.3 + 0.2 * (i % 2))], [0.35, 0.55, 0.08], 6, 0.35, (1, 0, 0))
    # Thick plates with the slits of a castle.
    flank(p, 1.5, [(-9.2, -2.6), (-8.2, -3.5), (-4.4, -3.5), (-4.4, 3.5), (-8.2, 3.5), (-9.2, 2.6)], 1.3, chips=1)
    for side, sign in SIDES:
        place = side(1.5 * sign)
        for z in (-1.4, 1.4):
            p.slab("Accent", place, box(-6.6 * sign - 0.75, z - 0.75, -6.6 * sign + 0.75, z + 0.75, 0.2), 1.55, 0.12)
            p.slab("Detail", place, box(-6.6 * sign - 0.12, z - 0.5, -6.6 * sign + 0.12, z + 0.5), 1.66, 0.04)
    for k in range(4):
        p.slab("Primary", top(2.8, 0, 0), box(-1.8, -8.6 + k * 2.0, 1.8, -7.3 + k * 2.0, 0.2), 1.05, 0.18)
    p.slab("Primary", top(2.8), box(-1.8, -8.6, 1.8, 2.6, 0.4), 0.55, 0.15)
    p.slab("Primary", bottom(-2.8), box(-1.8, -8.4, 1.8, 2.8, 0.5), 0.7, 0.2)
    # Talons that come from below and close around the frame, with straps.
    for s in (1, -1):
        for y in (4.0, 5.0):
            p.horn("Accent", [(s * 0.8, y - 0.8, -3.4), (s * 2.2, y, -3.3), (s * 2.9, y + 0.2, -2.0), (s * 2.2, y + 0.4, -0.9)], [0.4, 0.42, 0.34, 0.05], 6, 0.8, (0, 1, 0))
        p.hose([(s * 1.0, 3.0, -3.3), (s * 1.6, 0.4, -3.8), (s * 1.2, -3.4, -3.7), (s * 1.0, -6.0, -3.4)], 0.13, "Detail", 8)
    # A small lamp behind bars on the right.
    flank_slab(p, "Primary", 1.5, box(3.2, -1.1, 4.5, 1.1, 0.25), 1.0, 0.15)
    p.caged_glow((2.5, 3.85, -0.7), (2.5, 3.85, 0.7), 0.42, 8, "Accent")
    return p
