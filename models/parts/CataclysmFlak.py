"""Meteor Shower: the Cataclysm flak gun. Four mouths lit teal, with frozen tails of light that run back over cracked
armor."""

import math

from kit.flak import at, base
from kit.kit import Part
from kit.weapon import collar, cross, flank, front, top

GRADE = "Cataclysm"
GLOW = "#25dccb"


def build():
    p = Part("CataclysmFlak", (12, 30, 14), seed=557)
    base(p, "Pom-pom", [(-5.2, -4.6), (-1.4, -5.3), (4.9, -4.8), (5.3, 1.2), (4.0, 5.2), (-3.0, 5.0), (-5.4, 3.0)], [(-5.3, -3.2), (-3.4, -5.2), (3.4, -5.0), (5.3, -3.8), (4.8, 4.8), (0.6, 5.3), (-4.8, 4.6)], (3, 3))
    r = p.random
    for x, z in ((x, z) for x in (-2.1, 2.1) for z in (-2.15, 2.15)):
        with p.placed(at(x, z)):
            collar(p, "Glow", 14.35, 14.8, 1.4, 1.4, 0.32, sides=26, chamfer=0.08)
            # The tail: three streaks that run back from the mouth, away from the middle of the gun.
            home = math.atan2(z, x)
            for k, long in ((-1, r.uniform(3.2, 4.4)), (0, r.uniform(5.4, 6.4)), (1, r.uniform(3.0, 4.6))):
                a = home + k * 0.55
                c, s = math.cos(a), math.sin(a)
                path = [(c * 1.6, 14.5, s * 1.6), (c * 1.62, 14.5 - long * 0.35, s * 1.62), (c * 1.68, 14.5 - long * 0.7, s * 1.68), (c * 1.75, 14.5 - long, s * 1.75)]
                p.horn("Glow", path, [0.3, 0.32, 0.2, 0.03], 8)
            collar(p, "Primary", 9.0, 10.6, 1.25, 1.25, 0.34, sides=8, chamfer=0.1)
    # Torn plates over the front, and the rock that tore them.
    torn = [[(-4.9, 0.5), (-0.4, 0.3), (-0.7, 4.6), (-2.4, 5.4), (-4.4, 4.4)], [(0.1, 0.5), (4.8, 0.2), (4.9, 3.6), (3.0, 4.9), (0.5, 5.1)], [(-4.6, -4.2), (-1.6, -4.9), (-0.2, -4.4), (-0.4, -0.3), (-4.8, -0.2)], [(0.3, -4.8), (3.6, -4.6), (4.8, -2.6), (4.6, -0.4), (0.0, -0.2)]]
    for k, plate in enumerate(torn):
        p.slab("Primary", front(7.9 - k * 0.1), p.chipped(plate, 2, 0.5), 0.75 + 0.12 * k, 0.16)
    for s in (1, -1):
        for x, y, z, size in ((4.7, -8.0, 2.0, (1.1, 1.5, 1.2)), (4.4, -10.8, -0.6, (1.3, 1.3, 1.5)), (4.6, -7.4, -1.8, (1.0, 1.1, 0.9))):
            p.boulder("Primary", (s * x, y, z), size)
    flank(p, 3.0, [(-12.0, -3.2), (-8.8, -3.8), (-5.8, -3.4), (-5.8, 2.8), (-7.6, 3.8), (-12.2, 3.3)], 0.9, chips=2)
    p.armor("Primary", top(4.0), [(-3.2, -2.2), (0.2, -2.2), (-0.5, 1.4), (0.4, 4.8), (-2.2, 4.8), (-3.2, 3.2)], 0.9, chips=1)
    p.armor("Primary", top(4.0), [(0.7, -2.2), (3.2, -2.2), (3.2, 3.0), (2.0, 4.8), (0.9, 4.8), (0.1, 1.4)], 1.15, layer=None, chips=1)
    for i in range(5):
        a = math.pi * (0.1 + 0.2 * i)
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 2.6, -11.8, s * 2.8), (c * 3.8, -13.0, s * 4.2), (c * 4.6, -14.6, s * 5.4 + (i % 2) * 0.6)], [0.75, 0.6, 0.05], 6, 0.45, (-s, 0, c))
    p.slab("Primary", cross(-11.8), p.chipped([(-3.3, -3.5), (2.8, -3.7), (3.4, -1.0), (3.1, 3.4), (-2.6, 3.7), (-3.5, 1.6)], 2), 1.3, 0.32, both=True)
    p.hose([(1.6, -12.6, -2.4), (2.8, -13.6, -3.8), (2.4, -9.0, -5.0), (1.4, -7.0, -4.0)], 0.28)
    p.hose([(-1.6, -12.6, -2.4), (-2.6, -13.2, -4.0), (-2.4, -10.0, -4.8), (-1.4, -8.2, -4.0)], 0.28)
    return p
