"""Lifeline: the Warlord repair beam. A winch with a braided cord of light that is wound along the rod, and a grappling hook under it."""

import math

from mathutils import Matrix

from kit.kit import Part, box
from kit.mender import base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, cross, flank, flank_slab, right, top

GRADE = "Warlord"
GLOW = "#35c46a"


def braid(p, channel, path, r, strands=3, turns=7):
    """A cord of strands that are twisted around each other along a path."""
    for k in range(strands):
        points = []
        for i, (x, y, z) in enumerate(path):
            a = turns * math.tau * i / len(path) + math.tau * k / strands
            points.append((x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, z + math.sin(a) * r * 0.55))
        p.horn(channel, points, [r * 0.7], 6)


def build():
    p = Part("WarlordRepairBeam", (8, 20, 8), seed=1107)
    base(p, "Long beam", PLATE, [(-3.95, -2.2), (-2.3, -3.95), (2.6, -3.95), (4.6, -1.2), (4.6, 1.2), (2.6, 3.95), (-2.3, 3.95), (-3.95, 2.2)])
    # The cord: five loose turns around the rod, from the winch to the last ring.
    count = 64
    path = []
    for i in range(count + 1):
        t = i / count
        a = t * 5 * math.tau + math.pi / 2
        r = 1.15 - 0.35 * t
        path.append((math.cos(a) * r, 4.3 + t * 4.9, math.sin(a) * r))
    p.horn("Glow", path, [0.22], 6)
    braid(p, "Glow", [(0, 4.3 - k * 0.35, 1.15 + math.sin(k * 0.42) * 1.4) for k in range(9)], 0.26)
    # The winch on the roof: a drum between two cheeks, with more of the cord on it.
    p.slab("Primary", top(2.5), box(-1.8, -8.6, 1.8, 2.0, 0.5), 0.4, 0.12)
    for s in (1, -1):
        p.slab("Primary", right(s * 1.35 - 0.25), [(-2.2, 2.7), (2.0, 2.7), (1.2, 3.95), (-1.4, 3.95)], 0.5, 0.12, both=True)
    p.turned("Accent", (-1.2, -0.1, 3.0), (1.2, -0.1, 3.0), [(0, 0.5), (1, 0.5)], 16)
    for k in range(5):
        x = -0.88 + k * 0.44
        p.turned("Glow", (x - 0.2, -0.1, 3.0), (x + 0.2, -0.1, 3.0), [(0, 0.66), (0.3, 0.86), (0.7, 0.86), (1, 0.66)], 18)
    # Pointed shields on the breech, and a crown around its end.
    flank(p, 1.5, [(-9.0, -1.2), (-7.0, -3.4), (-4.3, -3.4), (-4.3, 3.4), (-7.0, 3.4), (-9.0, 1.2)], 1.3, layer="Primary")
    for side, sign in SIDES:
        knot = [(math.cos(math.tau * i / 6) * 0.75, math.sin(math.tau * i / 6) * 0.75) for i in range(6)]
        p.slab("Accent", side(2.9 * sign) @ Matrix.Translation((-6.4 * sign, 0, 0)), knot, 0.6, 0.14)
    for i in range(5):
        a = math.pi * (0.02 + 0.96 * i / 4)
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 1.5, -8.3, s * 1.7), (c * 2.3, -9.0, s * 2.5), (c * 2.3, -9.95, s * 3.1)], [0.42, 0.36, 0.04], 6, 0.5, (-s, 0, c))
    for k, y in enumerate((-7.2, -4.4, -2.6)):
        p.slab("Primary", top(2.8), [(-1.6, y - 0.8), (1.6, y - 0.8), (1.6, y + 0.2), (0, y + 1.1), (-1.6, y + 0.2)] if k < 2 else box(-1.0, -2.9, 1.0, -2.3, 0.1), 0.6, 0.15)
    # The hook, with three flukes, under the rod.
    p.slab("Primary", cross(4.7), box(-1.5, -2.5, 1.5, -0.4, 0.5), 1.4, 0.25, both=True)
    p.turned("Accent", (0, 3.6, -2.7), (0, 7.6, -2.7), [(0, 0.25), (0.02, 0.38), (0.9, 0.3), (1, 0.4)], 12)
    for a in (-math.pi / 2, math.pi / 6, math.pi * 5 / 6):
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(0, 7.4, -2.7), (c * 0.6, 8.1, -2.7 + s * 0.55), (c * 1.25, 7.5, -2.7 + s * 1.05), (c * 1.3, 6.6, -2.7 + s * 1.1)], [0.3, 0.3, 0.26, 0.04], 6)
    p.slab("Primary", bottom(-2.5), box(-1.7, -8.2, 1.7, 3.6, 0.5), 0.6, 0.2)
    flank_slab(p, "Accent", 1.45, [(3.3, -0.9), (4.6, -0.5), (4.6, 0.5), (3.3, 0.9)], 0.5, 0.12)
    return p
