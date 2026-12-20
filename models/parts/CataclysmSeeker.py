"""Plague of Locusts: the Cataclysm seeker. A locust as a gun: a huge eye of glowing facets, folded wings on the roof and jumping legs on the sides."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, box
from kit.seeker import base
from kit.small import PLATE
from kit.weapon import bottom, cross, flank, top

GRADE = "Cataclysm"
GLOW = "#c9f031"


def build():
    p = Part("CataclysmSeeker", (8, 20, 8), seed=1009)
    base(p, "Wide eye", PLATE, [(-3.95, -2.3), (-2.3, -3.95), (2.3, -3.95), (3.95, -2.3), (3.95, 2.3), (2.3, 3.95), (-2.3, 3.95), (-3.95, 2.3)], (2, 2))
    # The eye: a dark bowl, and rings of facets that each look a little to the side.
    p.turned("Accent", (0, 5.0, 0), (0, 7.3, 0), [(0, 2.7), (0.5, 2.7), (0.75, 2.35), (0.92, 1.7), (1, 1.0)], 36)
    for r, count in ((1.3, 9), (1.9, 13), (2.45, 17)):
        y = 7.3 - 0.45 * (r - 0.9) ** 2
        for i in range(count):
            a = math.tau * (i + (0.5 if r == 1.9 else 0)) / count
            spot = Vector((math.cos(a) * r, y, math.sin(a) * r))
            way = Vector((math.cos(a) * 0.62 * (r - 0.9), 1, math.sin(a) * 0.62 * (r - 0.9))).normalized()
            p.turned("Glow", spot - way * 0.35, spot + way * 0.2, [(0, 0.33), (0.75, 0.33), (1, 0.17)], 6)
    # Jaws and feelers.
    for s in (1, -1):
        p.horn("Accent", [(s * 2.0, 6.4, -2.9), (s * 2.1, 8.4, -2.9), (s * 0.9, 9.5, -1.9)], [0.6, 0.5, 0.05], 6, 0.7, (0, 0, 1))
        p.horn("Accent", [(s * 1.3, 5.6, 3.3), (s * 1.9, 7.6, 3.75), (s * 2.6, 9.7, 3.4)], [0.28, 0.18, 0.06], 8)
        # The jumping leg: a thick thigh up to a high knee, and a thin shin with thorns.
        hip, knee, foot = Vector((s * 2.2, -3.9, -1.2)), Vector((s * 3.1, -8.9, 2.9)), Vector((s * 3.2, -3.2, -3.5))
        p.horn("Primary", [hip, hip.lerp(knee, 0.4), knee], [0.7, 1.05, 0.5], 6, 0.65, (0, 0.6, 0.8))
        p.horn("Accent", [knee, knee.lerp(foot, 0.5) + Vector((0, 0.2, 0)), foot], [0.42, 0.34, 0.2], 6)
        p.turned("Accent", knee - Vector((0.6, 0, 0)), knee + Vector((0.6, 0, 0)), [(0, 0.45), (0.2, 0.62), (0.8, 0.62), (1, 0.45)], 14)
        for k in range(5):
            at = knee.lerp(foot, 0.2 + k * 0.15)
            p.horn("Accent", [at, at + Vector((0, -0.55, -0.35)), at + Vector((0, -0.75, -0.75))], [0.16, 0.1, 0.02], 6)
        # Wings, folded over the roof, with veins.
        wing = [(0.1, 3.0), (1.5, 2.2), (2.2, -2.0), (2.0, -7.6), (1.1, -9.6), (0.1, -8.2)]
        outline = wing[::-1] if s > 0 else [(-x, y) for x, y in wing]
        place = Matrix.Translation((0, 0, 3.05)) @ Matrix.Rotation(s * 0.2, 4, "Y") @ top(0)
        p.slab("Primary", place, outline, 0.4, 0.12, both=True)
        for k in range(4):
            a, b = (s * 0.5, 1.6 - k * 0.6, 0.45), (s * (1.75 - k * 0.22), -3.0 - k * 1.7, 0.45)
            p.turned("Accent", place @ Vector(a), place @ Vector(b), [(0, 0.1), (1, 0.06)], 6)
    p.slab("Accent", top(2.8), box(-0.5, -8.0, 0.5, 3.4, 0.2), 0.8, 0.15)
    # The belly, in rings.
    for k in range(6):
        y = -7.8 + k * 2.0
        p.slab("Primary", bottom(-2.7), [(-1.7, y), (1.7, y), (1.5, y + 1.7), (-1.5, y + 1.7)], 0.75 + 0.08 * (k % 2), 0.22)
    flank(p, 1.5, [(-8.6, -2.6), (-4.3, -2.6), (-4.3, -0.2), (-6.0, 1.6), (-8.6, 1.9)], 0.7, chips=1, rivets=False)
    p.slab("Primary", cross(4.6), box(-2.3, -3.0, 2.3, 3.0, 0.9), 0.9, 0.2, both=True)
    return p
