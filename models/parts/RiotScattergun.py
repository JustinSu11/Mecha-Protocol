"""Dispersal Order: a square jacket with cooling slots around the barrel, over two shell drums that hang side by side."""

from kit.scatter import case, ring
from kit.shotgun import bar, bearings, bore, clamp, cylinder, port, receiver, start, wear

GRADE = "Riot"
MUZZLE = (0, 11.9, 2.0)
COLORS = ("#c9cac5", "#c8552a", "#5f7183", "#17191c", "#4b5056")
GLOW = "#6fb4ff"


def build():
    p = start("RiotScattergun")
    z = 2.0
    with p.group("Receiver"):
        receiver(p, 4, [(-11.8, 1.6, -0.6, 2.8), (-10.6, 2.1, -1.2, 3.9), (-3.4, 2.2, -1.2, 4.0), (-1.8, 2.0, -0.6, 3.8)], 0.2)
    wear(p, 4)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.2, 11.95, 1.3, 0, z)
        ring(p, "Secondary", 10.6, 11.4, 1.6, 1.0, 0, z, less=0.12)
    with p.group("Square jacket"):
        for y0, y1 in ((-1.4, 0.4), (7.2, 9.0)):
            case(p, "Primary", [(y0, 1.8, z - 1.8, z + 1.8), (y1, 1.8, z - 1.8, z + 1.8)] if y1 < 5 else [(y0 - 0.6, 1.8, z - 1.8, z + 1.8), (y0 + 0.4, 1.8, z - 1.8, z + 1.8)], corner=0.2)
        for a, b in ((1.55, 1.35), (1.55, -1.35)):
            bar(p, "Primary", a, 0.0, 7.4, z + b, 0.7, 0.45)
        for y in (2.0, 3.8, 5.6):
            clamp(p, y, 1.66, z - 1.66, z + 1.66, "Primary", 0.6, 0.2)
        bar(p, "Glow", 1.84, -1.2, 0.2, z, 0.4, 0.15, 0.02)
    with p.group("Drums"):
        for x in (-1.75, 1.75):
            cylinder(p, -9.4, -4.4, -2.9, 1.95, 6, 4, x, "Accent")
    with p.group("Bearings"):
        bearings(p, -1.6, 0.4, 1.9)
    with p.group("Ejection port"):
        port(p, 2.1, -6.6, 2.2, 3.0, 1.2)
    return p
