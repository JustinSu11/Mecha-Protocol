"""Six scythe blades twist around a burning core and are the barrel themselves. They open like an iris at the mouth."""

import math

from mathutils import Vector

from kit.bazooka import around, fin, grenade, hoop, loaded, saddle, start
from kit.scatter import pipe

GRADE = "Extinction"
MUZZLE = (0, 13.9, 0)
COLORS = ("#2e3a36", "#b9c4b0", "#5a6660", "#17191c", "#4b5056")
GLOW = "#46e678"


def build():
    p = start("ExtinctionLauncher3", 10)
    with p.group("Core"):
        pipe(p, "Glow", -2.0, 11.0, [(0, 2.8), (0.4, 3.5), (1, 3.9), (1, 3.5), (0.5, 3.3), (0.5, 0.03)], z=0)
        for y, r in ((0.6, 3.6), (4.2, 3.9), (7.8, 4.1)):
            hoop(p, "Hardware", y, y + 1.1, r, 3.2, edge=0.2)
        hoop(p, "Hardware", 10.2, 11.6, 4.3, 3.5, edge=0.3)
        loaded(p, 10, 11.8, 3.1, 0, 6.6)
    with p.group("Blades"):
        for i in range(6):
            for layer, (channel, lift, shift) in enumerate((("Primary", 0.0, 0.0), ("Secondary", -0.32, 0.17))):
                points, sides = [], []
                for y, r, turn in ((-3.6, 3.7, 0), (0.0, 4.6, 26), (3.6, 5.2, 52), (7.2, 5.5, 78), (10.6, 5.7, 104), (13.8, 6.3, 130)):
                    a = math.radians(i * 60 + turn) + shift
                    points.append((math.cos(a) * (r + lift), y - layer * 0.25, math.sin(a) * (r + lift)))
                    lean = a + math.radians(90 - 14)
                    sides.append((math.cos(lean), -0.25, math.sin(lean)))
                p.bent(channel, points, [2.6, 3.7, 4.2, 4.2, 3.3, 0.35], 0.6 if layer == 0 else 0.4, [Vector(v) for v in sides], 0.12)
    with p.group("Turning collars"):
        for y0, y1, r in ((-4.6, -3.0, 5.0), (-6.6, -5.0, 4.6)):
            pipe(p, "Primary", y0, y1, [(0, r - 0.5), (0.3, r), (0.7, r), (1, r - 0.5)], z=0, sides=12)
        hoop(p, "Glow", -5.1, -4.5, 4.5, 3.0, edge=0.05)
        for c, s in around(6, 30):
            fin(p, "Secondary", c, s, -4.8, 0, 4.2, [(-1.9, 0), (1.9, 0), (1.5, 1.0), (-1.2, 1.2)], 0.9)
    with p.group("Grenades"):
        for c, s in around(3, 90):
            grenade(p, (c * 3.0, -13.2, s * 3.0), (c * 3.0, -5.4, s * 3.0), 2.1, 10, 28)
            p.bent("Primary", [(c * 5.3, -13.4, s * 5.3), (c * 5.6, -10.6, s * 5.6), (c * 5.2, -6.2, s * 5.2)], [1.2, 1.9, 1.4], 0.55, (-s, 0, c), 0.12)
        pipe(p, "Glow", -12.6, -6.0, [(0, 1.0), (1, 1.0)], z=0)
        pipe(p, "Primary", -13.95, -12.4, [(0, 3.4), (0.3, 4.9), (0.8, 5.2), (1, 4.8)], z=0, sides=12)
        pipe(p, "Hardware", -6.4, -2.0, [(0, 3.2), (1, 3.2)], z=0)
    with p.group("Bearings"):
        saddle(p, -5.0, 0, 3.6, 1.6, 12)
    return p
