"""Long Shadow: the Colossus seeker. A sundial: cast blocks at the breech, and a long dark blade under the barrel with a thin burning edge."""

import math

from mathutils import Matrix

from kit.kit import Part, box
from kit.seeker import base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, cross, flank_slab, right, top

GRADE = "Colossus"
GLOW = "#ffb02e"


def build():
    p = Part("ColossusSeeker", (8, 20, 8), seed=1008)
    base(p, "Long leash", PLATE, box(-3.95, -3.95, 3.95, 3.95, 1.15))
    # Cast blocks in steps, with deep joints between them.
    for k, (y0, y1, w, h) in enumerate(((-9.3, -7.4, 3.0, 2.9), (-7.2, -4.2, 3.6, 3.5))):
        for z0, z1 in ((-h, -0.12), (0.12, h)):
            flank_slab(p, "Primary", 1.45, box(y0, z0, y1, z1, 0.35), w - 1.45, 0.3)
        p.slab("Primary", top(2.4), box(-1.6, y0, 1.6, y1, 0.3), h - 2.35, 0.25)
        p.slab("Primary", bottom(-2.4), box(-1.6, y0, 1.6, y1, 0.3), h - 2.35, 0.25)
    # The dial on both sides of the breech: an arc of hours and its pointer.
    for side, sign in SIDES:
        place = side(3.55 * sign) @ Matrix.Translation((-5.7 * sign, -1.4, 0))
        for i in range(7):
            a = math.pi * (0.06 + 0.88 * i / 6)
            at = place @ Matrix.Rotation(a, 4, "Z")
            p.slab("Accent", at, box(0.85, -0.12, 1.4 if i % 3 else 1.25, 0.12, 0.04), 0.32, 0.06)
        p.slab("Accent", place, [(-1.35, -0.45), (1.35, -0.45), (1.35, -0.15), (-1.35, -0.15)], 0.3, 0.07)
        p.slab("Accent", place @ Matrix.Rotation(1.15 if sign > 0 else math.pi - 1.15, 4, "Z") @ Matrix.Translation((0, 0, -0.1)), [(0, -0.2), (0.85, -0.05), (0.85, 0.05), (0, 0.2)], 0.48, 0.03)
    # The collar around the barrel, a block with stepped sides.
    p.slab("Primary", cross(4.6), box(-2.2, -2.4, 2.2, 1.9, 0.6), 1.5, 0.3, both=True)
    p.slab("Primary", cross(5.4), box(-1.6, -1.8, 1.6, 1.4, 0.5), 2.0, 0.3, both=True)
    # The shadow: a blade that gets longer and thinner to the front, between two lines of light.
    blade = [(2.6, -3.7), (6.0, -3.5), (9.9, -1.15), (9.9, -0.85), (7.0, -0.75), (4.4, -0.75), (2.6, -1.5)]
    p.slab("Primary", right(-0.4), blade, 0.8, 0.16, both=True)
    rim = [(3.2, -3.95), (6.1, -3.75), (9.95, -1.4), (9.95, -1.08), (6.0, -3.25), (3.2, -3.4)]
    p.slab("Glow", right(-0.17), rim, 0.34, 0.05, both=True)
    for side, sign in SIDES:
        streak = [(4.9, -1.35), (9.2, -1.06), (9.2, -0.98), (4.9, -1.1)]
        p.slab("Glow", side(0.36 * sign), streak if sign > 0 else [(-a, b) for a, b in reversed(streak)], 0.16, 0.03)
        p.slab("Accent", side(0.36 * sign), box(3.3 * sign - 0.4, -2.9, 3.3 * sign + 0.4, -1.7, 0.15), 0.35, 0.1)
        p.bolt(side(0.71 * sign), 3.3 * sign, -2.3, 0, 0.2)
    for s in (1, -1):
        p.hose([(s * 1.4, -3.9, -2.2), (s * 1.75, -0.6, -3.2), (s * 1.5, 2.6, -2.2), (s * 1.0, 4.2, -1.6)], 0.2, "Detail", 10)
    p.vent(top(2.5, -1.2), 1.7, 1.8, 3, "Accent")
    return p
