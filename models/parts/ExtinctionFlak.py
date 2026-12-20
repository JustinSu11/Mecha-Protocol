"""Empty Sky: the Extinction flak gun. The skeleton of a bird around two thin barrels, and a ring of pale light with
nothing in it."""

import math

from kit.flak import at, base, roof
from kit.kit import Part
from kit.weapon import around, collar, cross, flank, front, top

GRADE = "Extinction"
GLOW = "#d3dae3"


def build():
    p = Part("ExtinctionFlak", (12, 30, 14), seed=563)
    hip = [(-5.3, -3.0), (-3.2, -5.2), (2.8, -5.2), (5.2, -3.4), (4.8, 0), (5.2, 3.2), (3.0, 5.2), (-3.2, 5.2), (-5.3, 3.4), (-4.9, 0)]
    base(p, "High angle", hip, [(-a, b) for a, b in reversed(hip)], (0, 0))
    # The empty ring: light on the inside of the sight, held by two claws.
    collar(p, "Glow", -3.45, -2.65, 1.02, 1.02, 0.2, z=5.4, sides=36, chamfer=0.05)
    for x in (-1, 1):
        p.horn("Accent", [(x * 1.0, -3.0, 4.0), (x * 1.75, -3.0, 4.7), (x * 1.8, -3.0, 5.7), (x * 1.2, -3.0, 6.7)], [0.42, 0.4, 0.3, 0.04], 8)
    # The spine along the roof, with ribs that close around the body.
    for i in range(6):
        y = -11.2 + i * 1.3
        p.slab("Primary", top(4.0), [(-0.9, y - 0.5), (0.9, y - 0.5), (0.65, y + 0.5), (-0.65, y + 0.5)], 1.0, 0.2)
        p.horn("Accent", [(0, y, 4.6), (0, y - 0.5, 5.6), (0, y - 1.4, 6.3 - 0.1 * i)], [0.5, 0.36, 0.04], 6, 0.5, (0, 1, 0))
        if i < 5:
            for x in (-1, 1):
                rib = [(x * 0.6, y, 4.5), (x * 3.2, y - 0.1, 4.3), (x * 4.5, y - 0.2, 1.6), (x * 4.3, y + 0.1, -1.6), (x * 3.0, y + 0.5, -4.3), (x * 1.2, y + 0.9, -5.2)]
                p.horn("Accent", rib, [0.36, 0.42, 0.42, 0.38, 0.3, 0.04], 8, 0.8)
    flank(p, 3.0, [(-11.8, -2.6), (-10.8, -3.4), (-6.2, -3.4), (-5.8, -2.6), (-5.8, 2.6), (-6.2, 3.2), (-10.8, 3.2), (-11.8, 2.6)], 0.7, layer=None, rivets=False)
    # Wing bones run along the barrels and end in claws.
    for s in (1, -1):
        p.bones("Primary", [(s * 3.2, 3.6, 1.8), (s * 3.9, 7.2, 2.6), (s * 3.4, 10.8, 1.4), (s * 2.5, 13.2, 0.9)], [0.95, 0.8, 0.65, 0.45], "Accent")
        for k in range(4):
            y = 5.2 + k * 1.9
            p.horn("Accent", [(s * 3.7, y, 2.2 - k * 0.25), (s * 4.7, y - 0.9, 1.0 - k * 0.2), (s * 4.9, y - 2.4, -0.9)], [0.36, 0.3, 0.04], 6, 0.6)
        with p.placed(at(s * 2.0)):
            collar(p, "Primary", -0.4, 1.4, 0.95, 0.95, 0.7, sides=12, chamfer=0.25)
            collar(p, "Primary", 9.8, 10.9, 0.75, 0.75, 0.4, sides=12, chamfer=0.14)
    # The skull below the barrels.
    p.horn("Accent", [(0, 4.6, -3.2), (0, 6.4, -3.3), (0, 8.2, -3.9), (0, 10.6, -5.4)], [1.5, 1.45, 0.8, 0.05], 10, 0.85)
    for x in (-1, 1):
        p.turned("Primary", (x * 1.0, 6.2, -2.7), (x * 1.5, 6.4, -2.5), [(0, 0.5), (0.6, 0.55), (0.6, 0.36), (0.4, 0.05)], 14)
    p.slab("Primary", front(5.2), [(-3.0, 1.2), (3.0, 1.2), (2.4, 3.8), (0, 3.2), (-2.4, 3.8)], 0.8, 0.2)
    p.slab("Primary", cross(-11.8), [(-3.3, -1.4), (-2.0, -3.6), (2.0, -3.6), (3.3, -1.4), (3.3, 1.4), (2.0, 3.6), (-2.0, 3.6), (-3.3, 1.4)], 1.2, 0.32, both=True)
    for i in range(4):
        a = math.pi * (i + 0.5) / 2
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 3.0, -12.6, s * 3.0), (c * 3.6, -14.0, s * 3.6), (c * 2.8, -14.9, s * 2.8)], [0.55, 0.45, 0.04], 8)
    return p
