"""Wingclipper: the God flak gun. Wings folded along a temple, with golden shears open across both sides of the rack."""

import math

from kit.flak import at, base
from kit.kit import Part, box
from kit.weapon import SIDES, collar, cross, flank, front, right, top

GRADE = "God"
GLOW = "#ffd766"


def build():
    p = Part("GodFlak", (12, 30, 14), seed=569)
    arch = [(-4.9, -5.0), (4.9, -5.0), (4.9, 3.0), (3.4, 4.7), (0, 5.6), (-3.4, 4.7), (-4.9, 3.0)]
    base(p, "Flak", arch, arch, (0, 0))
    # The shears: two crossed blades with ring handles on a white panel.
    flank(p, 3.0, box(-13.2, -3.6, -5.2, 6.4, 1.2), 1.1, rivets=False, layer=None)
    for side, sign in SIDES:
        place = side(4.15 * sign)
        for s in (1, -1):
            u, v = math.cos(0.5 * s), math.sin(0.5 * s)
            blade = [(-0.4, -0.35), (3.0, -0.28), (3.7, 0.1), (3.0, 0.34), (-0.4, 0.35), (-2.4, 0.2), (-2.4, -0.2)]
            def turn(points, u=u, v=v):
                return [(sign * (-9.0 + a * u - b * v), 1.3 + a * v + b * u) for a, b in (points if sign > 0 else reversed(points))]
            p.slab("Glow", place, turn(blade), 0.32 + 0.08 * s, 0.07)
            loop = [(-3.25 + math.cos(a) * 1.0, math.sin(a) * 1.0) for a in (math.pi * 2 * i / 14 for i in range(14))]
            p.band("Glow", place, turn(loop), 0, 0.26, 0, 0.36)
        p.bolt(place, sign * -9.0, 1.3, 0.38, 0.34)
    # Wings: feathers in two rows along the barrels.
    for s in (1, -1):
        for row, (count, z, long) in enumerate(((5, 2.4, 6.2), (4, 1.3, 4.6))):
            for i in range(count):
                tip = 6.0 + long - i * 0.75
                drop = i * 0.75
                f = [(s * (4.0 + row * 0.5), 4.6, z - drop * 0.6), (s * (4.5 + row * 0.45), (4.6 + tip) / 2, z + 0.5 - drop), (s * (4.3 + row * 0.35), tip, z + 0.7 - drop * 1.25)]
                p.horn("Primary" if row == 0 else "Accent", f, [0.62, 0.66, 0.05], 6, 0.3, (0, 0, 1))
        p.slab("Primary", right(s * 3.9 - 0.8), [(3.4, -3.2), (5.6, -2.4), (5.9, 3.0), (3.4, 3.8)], 1.6, 0.3, both=True)
        with p.placed(at(s * 2.3)):
            collar(p, "Primary", 4.2, 6.0, 1.2, 1.2, 0.6, sides=30, chamfer=0.2)
            collar(p, "Accent", 10.2, 10.7, 1.2, 1.2, 0.5, sides=30)
            for k in range(8):
                a = math.pi * (k + 0.5) / 4
                c, t = math.cos(a), math.sin(a)
                p.horn("Accent", [(c * 1.4, 10.5, t * 1.4), (c * 1.75, 11.1, t * 1.75), (c * 1.8, 11.9, t * 1.8)], [0.4, 0.42, 0.04], 6, 0.35, (-t, 0, c))
    p.armor("Primary", top(4.0), [(-2.9, -3.8), (2.9, -3.8), (2.9, 3.0), (0, 4.8), (-2.9, 3.0)], 0.9, rivets=False)
    p.slab("Accent", top(4.8), [(0, -2.4), (0.45, -0.45), (2.0, 0), (0.45, 0.45), (0, 2.4), (-0.45, 0.45), (-2.0, 0), (-0.45, -0.45)], 0.35, 0.08)
    p.slab("Primary", front(5.2), [(-3.0, 1.6), (3.0, 1.6), (3.0, 2.8), (0, 4.4), (-3.0, 2.8)], 1.0, 0.25)
    p.slab("Primary", cross(-11.9), box(-3.2, -3.4, 3.2, 3.6, 1.1), 1.2, 0.32, both=True)
    for x in (-1, 1):
        column = [(0, 0.75), (0.08, 0.75), (0.12, 0.48), (0.5, 0.54), (0.86, 0.46), (0.9, 0.75), (1, 0.75)]
        p.turned("Primary", (x * 2.4, -13.6, -3.4), (x * 2.4, -13.6, 3.4), column, 18)
        p.ball("Accent", (x * 2.4, -13.6, 3.9), 0.65, 16)
    return p
