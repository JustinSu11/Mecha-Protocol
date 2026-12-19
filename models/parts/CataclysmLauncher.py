"""Firebloom: the Cataclysm splash launcher. A wide burst: the muzzle is a flower of scorched plates, hot pink at the root
and yellow at the tips."""

import math

from kit.kit import Part, box
from kit.launcher import pivot, plug, shell, spine
from kit.weapon import around, bottom, collar, right, top, tube

GRADE = "Cataclysm"
GLOW = "#ff3d7f"


def build():
    p = Part("CataclysmLauncher", (14, 28, 14), seed=241)
    spine(p, [(-6.0, -3.0), (-5.0, -5.0), (4.4, -5.0), (4.4, 5.0), (-5.0, 5.0), (-6.0, 3.0)])
    torn = [(-5.6, -4.4), (-3.0, -6.3), (4.2, -5.9), (6.4, -3.0), (5.6, 1.0), (6.6, 3.4), (4.0, 6.2), (-4.2, 5.9), (-6.2, 2.0)]
    pivot(p, torn, [(-a, b) for a, b in reversed(torn)], chips=(2, 2))
    p.armor("Primary", top(4.8), [(-4.1, -5.0), (4.1, -5.0), (4.1, 1.6), (1.8, 4.2), (-2.2, 3.2), (-4.1, 1.0)], 1.15, layer="Primary", chips=2)
    p.armor("Primary", bottom(-4.8), box(-4.1, -5.0, 4.1, 3.6, 1.2), 1.15, chips=2)

    # The throat is hot, and seen between the petals.
    tube(p, "Hardware", [(3.8, 3.9, 3.9), (7.0, 3.7, 3.7), (9.4, 4.0, 4.0), (9.6, 3.6, 3.6), (6.0, 3.2, 3.2)], sides=36)
    tube(p, "Glow", [(6.4, 3.75, 3.75), (6.4, 4.0, 4.0), (9.2, 4.3, 4.3), (9.2, 3.95, 3.95)], sides=36, caps=False)
    collar(p, "Accent", 4.4, 6.2, 3.9, 3.9, 0.9, sides=36, chamfer=0.3)
    shell(p, "Accent", (0, 8.2, 0), 3.35, (0, 1, 0))
    # Two rows of petals on hinges. Each has a spine of light and a yellow tip.
    for count, turn, reach, spread, size in ((6, 0.0, 14.0, 6.5, 2.5), (6, 0.5, 12.6, 6.2, 2.1)):
        for i in range(count):
            a = math.pi * 2 * (i + turn) / count
            c, s = math.cos(a), math.sin(a)
            wide = (-s, 0, c)
            at = lambda r, y: (c * r, y, s * r)
            mid = spread - (0.35 if turn else 0.1)
            p.horn("Primary", [at(4.3, 5.8), at(5.2, 8.2), at(mid, 10.6), at(spread, reach - 0.6)], [0.9, size, size * 0.95, 0.5], 6, 0.2, wide)
            p.horn("Accent", [at(mid + 0.02, 10.9), at(spread + 0.05, reach - 1.1), at(spread, reach - 0.02)], [size * 0.66, 0.62, 0.05], 6, 0.3, wide)
            p.horn("Glow", [at(4.0, 7.0), at(4.85, 9.0), at(mid - 0.55, 10.6), at(spread - 0.4, reach - 1.6)], [0.5, 0.55, 0.4, 0.06], 6, 0.5, wide)
            q = around(a, 4.5, 5.6)
            p.slab("Hardware", q, box(-0.7, -0.9, 0.7, 0.9, 0.25), 0.75, 0.12)
            p.bolt(q, 0, 0, 0.75, 0.3)

    # A cracked pressure tank behind the pivot, with light in the cracks.
    p.turned("Hardware", (0, -11.6, 0), (0, -5.0, 0), [(0, 3.0), (0.08, 3.8), (0.2, 4.2), (0.8, 4.2), (0.92, 4.0), (1, 3.8)], 36)
    for i in range(7):
        a = math.pi * 2 * i / 7 + 0.3
        c, s = math.cos(a), math.sin(a)
        b = a + p.random.uniform(0.12, 0.3)
        e = a - p.random.uniform(0.05, 0.2)
        p.horn("Glow", [(c * 4.15, -5.8, s * 4.15), (math.cos(b) * 4.2, -7.4, math.sin(b) * 4.2), (math.cos(e) * 4.2, -8.8, math.sin(e) * 4.2), (math.cos(b) * 3.9, -10.8, math.sin(b) * 3.9)], [0.06, 0.3, 0.26, 0.05], 6, 0.7)
        if math.sin(a + 0.45) > -0.75:
            f = a + 0.45
            p.slab("Primary", around(f, 4.1, -8.0), [(-2.6, -0.9), (-0.8, -1.35), (2.2, -0.9), (2.6, 0.5), (1.0, 1.3), (-1.9, 0.9)], 1.1 if i % 2 else 0.8, 0.22)
    for x in (-1, 1):
        p.piston((x * 4.8, -10.6, -2.6), (x * 4.9, -4.4, -3.4), 0.7, 0.35)
        p.slab("Hardware", right(x * 4.4 - 0.7), box(-11.2, -3.4, -10.0, -1.8, 0.3), 1.4, 0.14, both=True)
    plug(p, -11.4, 2.3, 2.75, 10)
    return p
