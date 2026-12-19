"""Eruptor: the Colossus splash launcher. A revolving cylinder as heavy as a furnace, with lava in the vents on its flanks."""

import math

from kit.kit import Part, box
from kit.launcher import cylinder, pivot, plug, shell, spine
from kit.weapon import bottom, collar, cross, flank, left, right, top, tube

GRADE = "Colossus"
GLOW = "#ff6a10"


def build():
    p = Part("ColossusLauncher", (14, 28, 14), seed=239)
    spine(p, [(-12.0, -4.8), (4.6, -5.2), (4.6, 5.2), (-12.0, 4.6)])
    heavy = [(-6.2, -4.0), (-4.0, -6.4), (4.6, -6.4), (6.2, -4.8), (6.2, 4.8), (4.6, 6.4), (-4.0, 6.4), (-6.2, 4.0)]
    pivot(p, heavy, [(-a, b) for a, b in reversed(heavy)])
    for out, z in ((top, 5.0), (bottom, -5.0)):
        p.armor("Primary", out(z), box(-4.2, -5.0, 4.2, 3.8, 1.2), 1.2, layer="Primary", chips=1)

    cylinder(p, 4.8, 10.2, -0.4, 6.2, 6, 1.45)
    # Lava in the six flutes, behind two bars each.
    for i in range(6):
        a = math.pi * 2 * i / 6
        c, s = math.cos(a), math.sin(a)
        p.horn("Glow", [(c * 4.9, 6.2, s * 4.9 - 0.4), (c * 5.45, 7.4, s * 5.45 - 0.4), (c * 5.4, 8.8, s * 5.4 - 0.4), (c * 5.0, 9.8, s * 5.0 - 0.4)], [0.5, 0.85, 0.85, 0.5], 8, 0.5, (-s, 0, c))
        for y in (7.2, 8.6):
            p.horn("Hardware", [(c * 5.5 + s * 1.5, y, s * 5.5 - c * 1.5 - 0.4), (c * 6.1, y, s * 6.1 - 0.4), (c * 5.5 - s * 1.5, y, s * 5.5 + c * 1.5 - 0.4)], [0.28], 8)
    # A crater for a muzzle.
    tube(p, "Primary", [(9.6, 4.4, 4.4), (11.2, 4.0, 4.0), (13.0, 4.7, 4.7), (13.7, 4.9, 4.9), (14, 4.7, 4.7), (14, 3.5, 3.5), (10.4, 3.1, 3.1)], 0.6, 36)
    shell(p, "Accent", (0, 10.6, 0.6), 2.7, (0, 1, 0))
    collar(p, "Accent", 10.4, 11.4, 4.15, 4.15, 0.5, z=0.6, sides=36)
    for i in range(14):
        a = math.pi * 2 * i / 14
        p.boulder("Primary" if i % 2 else "Secondary", (math.cos(a) * 4.75, 13.0, math.sin(a) * 4.75 + 0.6), (0.85, 0.85, 0.85))

    # Yoke beams hold the crater to the body.
    for x in (-1, 1):
        p.slab("Primary", right(x * 6.0 - 0.55), [(3.0, -1.4), (10.6, -1.4), (12.4, -0.6), (12.4, 1.0), (10.6, 2.2), (3.0, 2.2)], 1.1, 0.28, both=True)
        p.slab("Primary", right(4.6) if x > 0 else right(-6.6), box(11.0, -0.6, 12.4, 1.2, 0.3), 2.0, 0.2, both=True)
        for y in (6.0, 8.0, 10.0):
            p.bolt(right(6.55) if x > 0 else left(-6.55), y * x, 0.4, -0.1, 0.4)

    # Furnace at the back: two stacks, stepped slabs, four struts.
    p.slab("Primary", cross(-5.9), p.chipped(box(-5.2, -5.6, 5.2, 4.6, 1.4), 2), 3.0, 0.45, both=True)
    p.slab("Secondary", cross(-8.8), box(-4.6, -5.0, 4.6, 4.0, 1.2), 0.8, 0.2, both=True)
    p.slab("Primary", cross(-9.5), p.chipped(box(-4.9, -5.2, 4.9, 4.2, 1.4), 2), 2.8, 0.45, both=True)
    stack = [(0, 1.5), (0.1, 1.7), (0.3, 1.7), (0.34, 1.45), (0.6, 1.35), (0.64, 1.6), (0.75, 1.6), (0.8, 1.4), (0.92, 1.75), (1, 1.75), (1, 1.2), (0.7, 1.1), (0.7, 0.05)]
    for x in (-2.3, 2.3):
        p.turned("Hardware", (x, -8.6, 3.4), (x, -9.6, 6.3), stack, 24)
    flank(p, 4.9, box(-11.6, -3.8, -6.6, 2.6, 1.1), 1.0, layer="Secondary", chips=1)
    plug(p, -12.2, 2.7, 3.5, 12, -0.5)
    return p
