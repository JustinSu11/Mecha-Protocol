"""Rabble Rouser: a fast drum gun. Two thin barrels run through a pierced shroud, and the drum below shows its shells."""

import math

from kit.kit import box, frame
from kit.scatter import case, pipe, ring
from kit.shotgun import bearings, bore, port, receiver, start, wear

GRADE = "Warlord"
MUZZLE = (0, 11.9, 1.7)
COLORS = ("#5e221c", "#c43a2c", "#a5803f", "#17191c", "#4b5056")
GLOW = "#ff4fa0"


def build():
    p = start("WarlordScattergun")
    top, low = 2.75, 0.45
    with p.group("Receiver"):
        receiver(p, 7, [(-11.8, 1.6, -0.9, 2.8), (-9.8, 2.2, -1.6, 4.3), (-3.6, 2.4, -1.6, 4.6), (-1.2, 2.1, -1.0, 4.4)], 0.32)
    wear(p, 7)
    with p.group("Barrels"):
        for z in (top, low):
            bore(p, "Hardware", -2.0, 11.95, 1.12, 0, z)
            ring(p, "Accent", 11.0, 11.6, 1.34, 0.9, 0, z, less=0.1)
    with p.group("Shroud"):
        for y0, y1 in ((-0.9, 0.3), (2.0, 2.9), (4.6, 5.5), (7.2, 8.4)):
            case(p, "Primary", [(y0, 1.75, low - 1.55, top + 1.55), (y1, 1.7, low - 1.5, top + 1.5)], corner=0.6)
        for s in (1, -1):
            p.slab("Primary", frame((s * 1.7 - 0.22, 3.7, (top + low) / 2), (0, 1, 0), (0, 0, 1)), box(-4.5, -0.55, 4.6, 0.55, 0.2), 0.45, 0.06)
            p.slab("Glow", frame((s * 1.95 - 0.06, 3.7, (top + low) / 2), (0, 1, 0), (0, 0, 1)), box(-4.0, -0.14, 4.0, 0.14), 0.12, 0.02)
        p.slab("Primary", frame((0, 3.7, top + 1.42), (0, 1, 0), (1, 0, 0)), box(-4.5, -0.6, 4.6, 0.6, 0.2), 0.4, 0.06)
    with p.group("Drum"):
        y0, y1, z, r = -9.2, -3.8, -2.3, 2.65
        for a, b in ((y0, y0 + 0.7), (y1 - 0.7, y1)):
            pipe(p, "Primary", a, b, [(0, r - 0.2), (0.2, r), (0.8, r), (1, r - 0.2)], z=z, sides=32)
        pipe(p, "Hardware", y0 + 0.3, y1 - 0.3, [(0, 0.9), (1, 0.9)], z=z)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            x, up = math.cos(a) * 1.82, math.sin(a) * 1.82
            pipe(p, "Accent", y0 + 0.5, y0 + 1.5, [(0, 0.66), (1, 0.66)], x, z + up, sides=14)
            pipe(p, "Secondary", y0 + 1.4, y1 - 0.4, [(0, 0.62), (1, 0.62)], x, z + up, sides=14)
        pipe(p, "Accent", y1 - 0.2, y1 + 0.35, [(0, 0.95), (0.7, 0.95), (1, 0.75)], z=z, sides=6)
        pipe(p, "Accent", y0 - 0.35, y0 + 0.2, [(0, 0.75), (0.3, 0.95), (1, 0.95)], z=z, sides=6)
    with p.group("Ejection port"):
        port(p, 2.3, -6.6, 2.4, 3.0, 1.2)
    with p.group("Bearings"):
        bearings(p, -1.4, 1.6, 1.9)
    return p
