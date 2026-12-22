"""Two flat saucers full of shells stand on both sides, behind a square barrel shroud with three windows."""

import math

from kit.scatter import pipe
from kit.shotgun import bar, bearings, bore, clamp, receiver, start, wear

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 1.2)
COLORS = ("#4d5230", "#a33a2a", "#c7b23a", "#17191c", "#4b5056")
GLOW = "#d8ff3a"


def build():
    p = start("CataclysmScattergun3")
    top, low = 2.3, 0.1
    with p.group("Receiver"):
        receiver(p, 9, [(-11.8, 1.4, -1.6, 2.6), (-10.4, 1.8, -2.8, 3.8), (-3.0, 1.9, -2.8, 4.2), (-1.2, 1.8, -2.0, 3.9)], 0.15)
    wear(p, 9)
    with p.group("Barrels"):
        for z in (top, low):
            bore(p, "Hardware", -2.0, 11.95, 1.05, 0, z)
    with p.group("Shroud"):
        for y in (-1.0, 1.8, 4.6):
            clamp(p, y, 1.65, low - 1.6, top + 1.6, "Primary", 0.9, 0.15)
        bar(p, "Primary", 1.5, -0.8, 5.4, top + 1.2, 0.8, 0.4)
        bar(p, "Primary", 1.5, -0.8, 5.4, low - 1.2, 0.8, 0.4)
        pipe(p, "Accent", 9.4, 11.4, [(0, 1.2), (0.1, 1.35), (0.9, 1.35), (1, 1.2), (1, 0.85), (0, 0.85)], 0, top, sides=6)
        pipe(p, "Accent", 9.4, 11.4, [(0, 1.2), (0.1, 1.35), (0.9, 1.35), (1, 1.2), (1, 0.85), (0, 0.85)], 0, low, sides=6)
    with p.group("Saucers"):
        for s in (1, -1):
            p.turned("Primary", (s * 1.8, -6.6, 0.4), (s * 2.4, -6.6, 0.4), [(0, 3.2), (0.5, 3.6), (1, 3.6)], 36)
            for i in range(10):
                a = math.tau * i / 10
                c, v = math.cos(a), math.sin(a)
                p.turned("Secondary", (s * 2.9, -6.6 + c * 1.2, 0.4 + v * 1.2), (s * 2.9, -6.6 + c * 2.7, 0.4 + v * 2.7), [(0, 0.45), (0.06, 0.55), (1, 0.55)], 12)
                p.turned("Accent", (s * 2.9, -6.6 + c * 2.6, 0.4 + v * 2.6), (s * 2.9, -6.6 + c * 3.5, 0.4 + v * 3.5), [(0, 0.58), (0.7, 0.58), (0.72, 0.68), (1, 0.68)], 12)
            p.turned("Primary", (s * 2.3, -6.6, 0.4), (s * 3.9, -6.6, 0.4), [(0, 1.4), (0.8, 1.4), (1, 1.1)], 24)
            p.turned("Glow", (s * 3.8, -6.6, 0.4), (s * 4.0, -6.6, 0.4), [(0, 0.7), (1, 0.7)], 16)
    with p.group("Bearings"):
        bearings(p, -1.6, 1.2, 1.7)
    return p
