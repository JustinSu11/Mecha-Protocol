"""Rain of Ruin. Three black barrels inside broken armor that floats apart, with red light where the pieces used to touch."""

import math

from kit.scatter import case
from kit.siege import barrel, frame, hoop, leaning, shell, spot, start

GRADE = "Forbidden"
STYLE = "Carpet"
COLORS = ("#25232c", "#4a3a6a", "#8b8a92", "#17191c", "#4b5056")
GLOW = "#aa1e14"


def build():
    p = start("ForbiddenMortar")
    with p.group("Broken ring"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -9.0), [(0, 6.0), (0.3, 6.6), (1, 6.6)], 9)
        p.turned("Glow", (0, 0, -9.05), (0, 0, -8.6), [(0, 5.8), (1, 5.8)], 32)
        for i in range(5):
            a0 = 72 * i + 6
            out = [(math.cos(math.radians(a0 + k * 12)) * 7.8, math.sin(math.radians(a0 + k * 12)) * 7.8) for k in range(6)]
            inner = [(math.cos(math.radians(a0 + k * 12)) * 5.6, math.sin(math.radians(a0 + k * 12)) * 5.6) for k in range(5, -1, -1)]
            p.slab("Primary", frame((0, 0, -8.7 + (i % 2) * 0.5), (1, 0, 0), (0, 1, 0)), out + inner, 1.2, 0.2)
    with p.group("Three barrels"), p.placed(leaning(STYLE)):
        case(p, "Glow", [(-13.6, 4.9, -1.9, 1.9), (-3.6, 5.2, -2.1, 2.1)], corner=0.5)
        for x in (-3.5, 0, 3.5):
            barrel(p, "Hardware", 9.0, 1.75, 1.42, x=x, sides=28, deep=2.9)
            hoop(p, "Accent", -0.9, 0.06, 2.3, 1.67, 0, x, 6, 0.25)
    with p.group("Floating armor"), p.placed(leaning(STYLE)):
        for z, sign in ((-2.6, -1), (2.6, 1)):
            for points in ([(-5.6, -14.0), (-1.4, -14.6), (-0.6, -9.6), (-5.9, -8.6)], [(-0.9, -14.6), (5.4, -14.0), (5.9, -10.2), (0.0, -9.8)], [(-5.9, -8.0), (0.2, -9.2), (1.2, -4.2), (-5.4, -2.6)], [(0.9, -9.3), (5.9, -9.6), (5.6, -2.8), (1.9, -4.0)]):
                p.slab("Primary", frame((0, 0, z), (1, 0, 0), (0, 1, 0)), points, sign * 1.0 if sign > 0 else 1.0, 0.25) if sign > 0 else p.slab("Primary", frame((0, 0, z), (1, 0, 0), (0, 1, 0)), points, -1.0, 0.0)
    with p.group("Claws"):
        for s in (1, -1):
            for f in (1, -1):
                p.horn("Secondary", [(s * 6.4, f * 5.0, -7.6), (s * 6.8, f * 4.4 + 0.6, -3.2), spot(STYLE, 6.4 if f > 0 else 9.8, -f * 1.6, s * 6.0)], [1.2, 1.1, 0.3], 6, 0.7)
    with p.group("Next three shells"), p.placed(leaning(STYLE)):
        for x in (-3.5, 0, 3.5):
            shell(p, (x, -12.6, 5.3), (x, -4.6, 5.3), 1.3, 12)
    return p
