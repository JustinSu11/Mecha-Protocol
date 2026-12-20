"""Fence Hopper: the Street mortar. A slim pipe on a pogo spring, behind a piece of picket fence."""

import math

from mathutils import Matrix

from kit.kit import Part, box
from kit.mortar import DECK, base, deck, pipe, rod
from kit.weapon import around, collar, front, top

GRADE = "Street"


def build():
    p = Part("StreetMortar", (16, 20, 20), seed=419)
    sign = [(math.cos(math.pi / 8 + math.pi / 4 * i) * 3.75, math.sin(math.pi / 8 + math.pi / 4 * i) * 3.75) for i in range(8)]
    base(p, "Quick fuse", sign, 0)
    with p.placed(pipe("Quick fuse")):
        # The pogo spring sits between two plates and goes around the pipe.
        turns = [(math.cos(a) * 3.05, -13.0 + a * 0.165, math.sin(a) * 3.05) for a in (math.pi / 4 * i for i in range(45))]
        p.horn("Accent", turns, [0.3], 10)
        collar(p, "Primary", -13.9, -12.8, 2.25, 2.25, 1.05, sides=24, chamfer=0.2)
        collar(p, "Primary", -7.3, -6.2, 2.25, 2.25, 1.35, sides=24, chamfer=0.2)
        for k, y in enumerate((-1.7, -0.9)):
            collar(p, "Primary" if k else "Accent", y, y + 0.75, 2.25, 2.25, 0.85 + k * 0.25, sides=28, chamfer=0.14)
        for i in range(4):
            a = math.pi * (0.25 + i / 2)
            p.slab("Accent", around(a, 2.6, -4.0) @ _spin(), [(-0.35, -2.4), (0.35, -2.4), (0.35, 2.3), (-0.35, 2.3)], 0.45, 0.1)
        p.armor("Primary", top(2.5), [(-1.7, -6.0), (1.7, -6.0), (1.7, -3.4), (1.0, -2.2), (-1.0, -2.2), (-1.7, -3.4)], 0.8, rivets=True)
    # The fence: pickets on two rails.
    for i in range(6):
        x = -5.0 + i * 2.0
        tall = -2.3 + (0.35 if i % 2 else 0.0)
        p.slab("Primary", front(8.1, x), [(-0.75, -7.3), (0.75, -7.3), (0.75, tall - 0.9), (0, tall), (-0.75, tall - 0.9)], 0.55, 0.12)
        for z in (-5.9, -4.1):
            p.bolt(front(8.65, x), 0, z, 0, 0.22)
    for z in (-6.3, -4.5):
        p.slab("Accent", front(7.5), box(-5.9, z, 5.9, z + 0.8, 0.2), 0.65, 0.12)
    for x in (-4.4, 4.4):
        rod(p, (x, 4.8, -6.9), (x, 7.6, -4.2), 0.45, channel="Accent")
    deck(p, front=False)
    for i in range(5):
        x = -4.4 + i * 2.2
        p.slab("Accent", top(DECK - 0.05), [(x - 0.7, 5.2), (x + 0.1, 5.2), (x + 0.7, 7.0), (x - 0.1, 7.0)], 0.25, 0.06)
    p.hose([(-3.0, -5.4, -6.6), (-2.6, -4.8, -3.4), (-1.4, -3.6, -2.2)], 0.24)
    p.hose([(3.0, -5.4, -6.6), (2.6, -4.8, -3.4), (1.4, -3.6, -2.2)], 0.24)
    return p


def _spin():
    return Matrix.Rotation(-math.pi / 2, 4, "Z")
