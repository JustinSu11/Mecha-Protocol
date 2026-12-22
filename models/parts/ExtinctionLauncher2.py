"""A long tube frozen into shards of ice. The biggest ones point forward past the mouth."""

import random

from mathutils import Vector

from kit.bazooka import around, grenade, hoop, saddle, start, tube
from kit.kit import box
from kit.scatter import case, flank, pipe

GRADE = "Extinction"
MUZZLE = (0, 13.9, 0)
COLORS = ("#a9c3cf", "#3a5566", "#6f7f86", "#17191c", "#4b5056")
GLOW = "#8cd7ff"


def build():
    p = start("ExtinctionLauncher2", 10)
    with p.group("Tube"):
        tube(p, "Hardware", -12.6, 13.4, 2.7, 0, hole=2.15, deep=8)
        for y in (-0.2, 5.0):
            hoop(p, "Glow", y, y + 0.6, 2.95, 2.3, edge=0.05)
        hoop(p, "Secondary", 11.2, 13.6, 3.4, 2.1, sides=6, edge=0.4)
    with p.group("Shards"):
        dice = random.Random(5)
        for row, (y, long, count, r) in enumerate(((-11.6, 8.0, 6, 2.6), (0.6, 7.6, 6, 2.7), (4.8, 8.2, 5, 2.6))):
            for c, s in around(count, row * 27 + 12):
                n, lean = long * dice.uniform(0.8, 1.05), dice.uniform(1.2, 2.2)
                a, b = Vector((c * r, y, s * r)), Vector((c * (r + lean), y + n, s * (r + lean)))
                p.horn("Primary" if dice.random() < 0.7 else "Secondary", [a, a.lerp(b, 0.35) + Vector((c, 0, s)) * 0.35, a.lerp(b, 0.7) + Vector((c, 0, s)) * 0.2, b], [0.7, 1.15, 0.8, 0.08], 5)
    with p.group("Back"):
        pipe(p, "Secondary", -13.95, -11.0, [(0, 3.4), (0.1, 3.7), (0.6, 3.4), (1, 3.0), (1, 2.2), (0, 2.8)], z=0, sides=6)
    with p.group("Bearings"):
        saddle(p, -2.0, 0, 2.7, 3.6)
    with p.group("Grenades"):
        grenade(p, (0, -5.4, 5.0), (0, 2.6, 5.0), 1.55, 10)
        case(p, "Hardware", [(-3.6, 1.8, 2.6, 5.0), (-2.6, 1.8, 2.6, 5.0)], corner=0.3)
        case(p, "Hardware", [(-0.6, 1.8, 2.6, 5.0), (0.2, 1.8, 2.6, 5.0)], corner=0.3)
        for s in (1, -1):
            grenade(p, (s * 4.6, -12.6, -1.6), (s * 4.6, -5.2, -1.6), 1.35, 10)
            p.slab("Hardware", flank(s, 2.2, -9.2, -1.6), box(-0.5, -0.8, 0.5, 0.8, 0.2), 1.8, 0.1)
    return p
