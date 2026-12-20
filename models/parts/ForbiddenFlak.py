"""Icarus: the Forbidden flak gun. Broken wings of slate, and wax that still glows as it drips off two fat barrels."""

import math

from kit.flak import at, base, roof
from kit.kit import Part, box
from kit.weapon import collar, cross, front, right, top

GRADE = "Forbidden"
GLOW = "#f7ab3c"


def build():
    p = Part("ForbiddenFlak", (12, 30, 14), seed=571)
    base(p, "Airburst", [(-5.3, -3.4), (-2.6, -5.2), (4.2, -4.9), (5.4, -1.0), (4.6, 4.9), (-0.8, 5.3), (-4.8, 4.8)], [(-5.0, -4.9), (1.4, -5.3), (5.2, -4.0), (4.8, 3.4), (2.2, 5.3), (-4.6, 4.7)], (1, 2))
    r = p.random
    for s in (1, -1):
        with p.placed(at(s * 2.65)):
            collar(p, "Primary", 5.2, 7.0, 1.65, 1.65, 0.5, sides=8, chamfer=0.14)
            collar(p, "Accent", 9.4, 9.8, 1.6, 1.6, 0.4, sides=26)
            # The wax lies on top of the barrel, runs down both sides and hangs below it.
            p.horn("Glow", [(0, 7.2, 1.7), (0.2, 8.6, 1.75), (-0.2, 10.0, 2.0), (0.15, 12.0, 2.3), (0, 14.3, 2.3)], [0.3, 0.75, 0.55, 0.8, 0.2], 10, 0.45, (1, 0, 0))
            for k in range(6):
                y = 7.7 + k * 1.22 + r.uniform(-0.2, 0.2)
                wide = 2.3 if y > 10.2 else 1.72
                for way in (1, -1) if k % 3 else (1 - k % 2 * 2,):
                    end = (0.9, -0.2, 0.5, -1.1, 0.7, -0.6)[(k + (way > 0) * 2 + (s > 0) * 3) % 6]
                    path = [(math.cos(a) * wide, y + r.uniform(-0.1, 0.1), math.sin(a) * wide) for a in (math.pi / 2 - way * (math.pi / 2 - end) * t / 5 for t in range(6))]
                    p.horn("Glow", path, [0.5, 0.36, 0.26, 0.24, 0.3, 0.3], 8, 0.7, (0, 1, 0))
                if k % 2:
                    low = r.uniform(0.5, 1.2)
                    p.horn("Glow", [(0, y, -1.5), (0, y, -wide - low * 0.4), (0, y, -wide - low)], [0.42, 0.26, 0.05], 8)
        # The wing: slate feathers that spread back from the pivot. The outer ones are broken off.
        for i, (long, rise) in enumerate(((9.0, 5.6), (8.8, 3.8), (6.8, 2.0), (8.2, 0.0), (5.4, -2.0))):
            y, z = -5.6, 2.6 - i * 1.25
            end = y - long
            broken = i in (2, 4)
            tip = [(end, z + rise * 0.5 + 0.5), (end + 0.5, z + rise * 0.5 - 0.1), (end + 0.1, z + rise * 0.5 - 0.6)] if broken else [(end, z + rise * 0.55)]
            f = [(y, z - 0.7), (y, z + 0.7), ((y + end) / 2, z + rise * 0.3 + 0.85)] + tip + [((y + end) / 2, z + rise * 0.3 - 0.65)]
            p.slab("Primary", right(s * (5.55 - 0.16 * i) - 0.22), f, 0.44, 0.1, both=True)
        p.slab("Accent", right(s * 4.6 - 1.15), box(-6.4, -3.7, -5.3, 4.1, 0.4), 2.3, 0.18, both=True)
    p.armor("Primary", top(4.0), [(-3.0, -11.6), (2.6, -11.0), (3.1, -5.4), (0.4, -3.8), (-2.8, -4.6)], 1.0, layer="Primary", chips=1)
    p.armor("Primary", top(4.0), [(-2.8, -3.4), (0.8, -2.8), (3.1, -4.2), (2.8, 3.0), (0.6, 4.6), (-3.0, 2.6)], 1.2, chips=1)
    # Slate blades stand up along the roof like a crest.
    for x, y, tall, lean in ((-1.9, -9.2, 6.7, -0.5), (1.6, -7.2, 6.2, 0.4), (-0.6, -1.6, 6.8, -0.3), (1.9, 1.0, 6.0, 0.5)):
        p.slab("Primary", right(x - 0.3), [(y - 1.0, 4.4), (y + 1.1, 4.4), (y + 0.5 + lean, tall - 0.9), (y - 0.5 + lean, tall)], 0.6, 0.14, both=True)
    p.slab("Primary", front(5.2), [(-3.1, 2.1), (3.0, 1.9), (2.4, 4.2), (0.4, 3.4), (-2.6, 4.4)], 0.9, 0.2)
    p.slab("Primary", cross(-11.8), [(-3.3, -2.0), (-1.2, -3.7), (2.9, -3.3), (3.4, 1.2), (1.4, 3.7), (-2.8, 3.2)], 1.3, 0.32, both=True)
    p.hose([(1.6, -12.8, -1.6), (2.6, -14.0, -2.8), (2.2, -11.0, -4.8), (1.2, -8.8, -4.0)], 0.26)
    return p
