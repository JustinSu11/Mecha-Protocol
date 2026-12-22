"""A wide barrel under cracked armor. Every crack burns, and the pieces no longer line up."""

import math
import random

from kit.bazooka import hoop, loaded, saddle, start, tray, wear
from kit.scatter import FLAT, pipe

GRADE = "Cataclysm"
MUZZLE = (0, 13.9, 0)
COLORS = ("#3a3236", "#8c3a24", "#c79a4a", "#17191c", "#4b5056")
GLOW = "#ff320e"


def build():
    p = start("CataclysmLauncher2", 9)
    with p.group("Barrel"):
        pipe(p, "Glow", -6.0, 11.8, [(0, 3.6), (0.4, 4.3), (1, 4.6), (1, 3.9), (0.5, 3.8), (0.5, 0.03)], z=0)
        loaded(p, 9, 12.2, 3.2, 0, 7.6)
    with p.group("Cracked armor"):
        dice = random.Random(11)
        for k, (y0, y1, r) in enumerate(((-6.4, -2.2, 4.5), (-1.8, 2.4, 5.0), (2.8, 6.8, 5.3), (7.2, 11.0, 5.5))):
            for i in range(5):
                a0, a1 = math.tau * (i + k * 0.37) / 5 + 0.06, math.tau * (i + 1 + k * 0.37) / 5 - 0.06
                out, slide = dice.uniform(-0.15, 0.4), dice.uniform(-0.3, 0.3)
                pts = [a0 + (a1 - a0) * j / 6 for j in range(7)]
                rings = []
                for y in (y0 + slide, y1 + slide):
                    rings.append([(math.cos(a) * (r + out), y + 0.35 * math.sin(a * 7), math.sin(a) * (r + out)) for a in pts] + [(math.cos(a) * (r + out - 1.0), y + 0.35 * math.sin(a * 7), math.sin(a) * (r + out - 1.0)) for a in reversed(pts)])
                p.loft("Secondary" if (i + k) % 5 == 2 else "Primary", FLAT, rings)
    with p.group("Mouth"):
        hoop(p, "Hardware", 11.2, 13.95, 5.6, 3.78, sides=12, edge=0.6)
        hoop(p, "Accent", 13.3, 14.0, 4.6, 3.7, edge=0.2)
    with p.group("Back"):
        pipe(p, "Primary", -11.0, -6.6, [(0, 3.4), (0.15, 4.1), (0.9, 4.1), (1, 3.7)], z=0, sides=12)
        pipe(p, "Hardware", -13.4, -10.6, [(0, 2.0), (0.2, 2.7), (1, 3.0)], z=0, sides=12)
        pipe(p, "Accent", -13.95, -13.2, [(0, 1.1), (0.4, 1.5), (1, 1.5)], z=0, sides=6)
    wear(p, 9)
    with p.group("Bearings"):
        saddle(p, 0.2, 0, 4.9, 1.6)
    with p.group("Grenades"):
        tray(p, 9, 5.3, (-10.6, -8.2), -0.8, 1.15, 5.0)
    return p
