"""Judgment: the God ram plate. A marble prow with a tall golden keyhole, and wings whose gold lines fan out from it."""

import math

from mathutils import Matrix, Vector

from kit.block import FRONT, on
from kit.kit import Part, box
from kit.ram import carrier, half, wing

GRADE = "God"
GLOW = "#ffcf5a"


def build():
    p = Part("GodRamPlate", (24, 8, 16), seed=811)
    carrier(p)
    # The prow: a door with an arch.
    arch = [(-3.1, -7.95), (3.1, -7.95), (3.5, -7.2), (3.5, 4.4)]
    arch += [(math.cos(math.pi * i / 12) * 3.5, 4.4 + math.sin(math.pi * i / 12) * 3.5) for i in range(1, 12)] + [(-3.5, 4.4), (-3.5, -7.2)]
    p.slab("Primary", on(FRONT, -1.1), arch, 3.9, 0.35, both=True)
    p.band("Accent", on(FRONT, 2.8), arch, 0.45, 0.95, 0, 0.3)
    # The keyhole, in a golden collar.
    turn = [math.radians(-62 + 304 * i / 22) for i in range(23)]
    hole = [(-1.75, -5.2), (1.75, -5.2)] + [(math.cos(a) * 1.75, 2.9 + math.sin(a) * 1.75) for a in turn]
    p.slab("Glow", on(FRONT, 2.6), hole, 0.5, 0.06)
    p.band("Accent", on(FRONT, 2.8), hole, -0.5, 0.06, 0, 1.0)
    p.shared.add("Glow")
    for s in (1, -1):
        at = wing(s, (3.0, 1.1), (11.7, -1.3))
        # Three leaves of marble, the last one behind the others.
        for k, (x0, x1, low, high, lift) in enumerate(((5.6, 8.9, -6.4, 7.9, 0.0), (2.7, 6.4, -7.1, 6.6, 0.55), (0.0, 3.5, -7.7, 5.4, 1.1))):
            rise = 1.4 if k == 0 else 0.9
            leaf = [(x0, low + 0.2), (x1 - 0.9, low), (x1, low + 1.2), (x1, high - rise * 0.45), (x1 - 0.8, high), (x0, high - rise)]
            place = at.copy()
            place.translation += at.to_3x3() @ Vector((0, 0, lift))
            p.slab("Primary", place, half(leaf, s), 0.85, 0.2, both=True)
            # The gold stays off the back.
            face = place @ Matrix.Translation((0, 0, 0.4))
            rim = [(x0, high - rise - 0.75), (x1 - 0.95, high - 0.75), (x1 - 0.35, high - rise * 0.45 - 0.3), (x1 - 0.8, high - 0.1), (x0, high - rise - 0.1)]
            p.slab("Accent", face, half(rim, s), 0.65, 0.1)
            # The fan: every line points back to the middle of the keyhole, and they get wider on the way out.
            a, b = x0 + (0.25 if k == 2 else 0.95), x1 - 0.35
            for slope in (-0.72, -0.44, -0.16, 0.12, 0.4):
                z0, z1 = 0.6 + slope * (a + 3.0), 0.6 + slope * (b + 3.0)
                w0, w1 = 0.05 + 0.03 * (a + 3.0), 0.05 + 0.03 * (b + 3.0)
                if min(z0, z1) > low + 1.6 and max(z0, z1) < high - rise - 1.1:
                    p.slab("Accent", face, half([(a, z0 - w0), (b, z1 - w1), (b, z1 + w1), (a, z0 + w0)], s), 0.6, 0.04)
        # A golden edge that cuts the ground.
        edge = at.copy()
        edge.translation += at.to_3x3() @ Vector((0, 0, -0.1))
        p.slab("Accent", edge, half([(0.2, -7.95), (7.2, -7.95), (8.8, -6.8), (8.8, -6.2), (0.2, -6.6)], s), 0.95, 0.25, both=True)
    p.slab("Accent", on(FRONT, 2.3), box(-3.3, -7.95, 3.3, -6.7, 0.35), 1.2, 0.25, both=True)
    return p
