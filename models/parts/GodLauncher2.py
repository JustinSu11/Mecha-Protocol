"""A white gate of three arches over one wide barrel, with a round magazine on both sides."""

import math

from kit.bazooka import hoop, loaded, saddle, spine, start, wheel
from kit.kit import frame
from kit.scatter import FLAT, case, pipe

GRADE = "God"
MUZZLE = (0, 13.9, 0)
COLORS = ("#e4e8ea", "#4a7fb0", "#c19a45", "#22252c", "#8d8a80")
GLOW = "#50beff"


def build():
    p = start("GodLauncher2", 11)
    with p.group("Barrel"):
        pipe(p, "Hardware", -6.0, 13.4, [(0, 3.6), (0.8, 3.9), (1, 3.9), (1, 3.3), (0.5, 3.3), (0.5, 0.03)], z=0)
        for y in (1.2, 4.6, 8.0):
            hoop(p, "Glow", y, y + 1.0, 4.05, 3.5, edge=0.05)
        loaded(p, 11, 12.0, 2.9)
    with p.group("Arches"):
        for y, r in ((-0.6, 5.0), (2.8, 5.15), (6.2, 5.3), (9.6, 5.5)):
            pts = [math.radians(a) for a in range(-52, 233, 15)]
            rings = [[(math.cos(a) * q, yy, math.sin(a) * q) for a, q in [(a, r) for a in pts] + [(a, r - 0.9) for a in reversed(pts)]] for yy in (y, y + 1.5)]
            p.loft("Primary", FLAT, rings)
            p.slab("Accent", frame((-0.6, y + 0.75, r - 0.4), (0, 1, 0), (0, 0, 1)), [(-0.9, 0), (0.9, 0), (1.1, 0.9), (0, 1.6), (-1.1, 0.9)], 1.2, 0.12)
        hoop(p, "Primary", 11.6, 13.95, 4.9, 3.25, edge=0.5)
        hoop(p, "Accent", 13.2, 14.0, 4.2, 3.2, edge=0.2)
        spine(p, -1.0, 11.4, 1.0, -4.9, -3.6, "Accent")
    with p.group("Body"):
        for y0, y1 in ((-13.4, -10.8), (-10.2, -7.6), (-7.0, -4.4)):
            case(p, "Primary", [(y0, 2.6, -3.4, 3.8), (y1, 3.0, -3.8, 4.4)], corner=0.6)
        case(p, "Glow", [(-13.0, 2.2, -2.9, 3.2), (-4.0, 2.4, -3.2, 3.6)], corner=0.6)
        pipe(p, "Accent", -13.95, -12.8, [(0, 1.0), (0.4, 1.5), (1, 1.5)], z=0, sides=6)
    with p.group("Magazines"):
        for s in (1, -1):
            wheel(p, s, 5.2, -9.0, 0.2, 4.0, 11)
    with p.group("Bearings"):
        saddle(p, -2.6, 0, 3.8, 2.6)
    return p
