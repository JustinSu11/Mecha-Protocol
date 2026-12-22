"""A box magazine curves forward under a square body, and the barrel ends in a crown of teeth."""

import math

from kit.kit import box, frame
from kit.scatter import case, ring
from kit.shotgun import bar, bearings, bore, boxmag, port, receiver, start, wear

GRADE = "Riot"
MUZZLE = (0, 11.9, 1.9)
COLORS = ("#3c3f45", "#c8372e", "#b8bcb8", "#17191c", "#4b5056")
GLOW = "#ff7a6a"


def build():
    p = start("RiotScattergun3")
    z = 1.9
    with p.group("Receiver"):
        receiver(p, 4, [(-11.8, 1.4, -0.9, 2.6), (-10.8, 1.9, -1.4, 3.6), (-3.0, 2.0, -1.4, 3.9), (-1.4, 1.8, -1.0, 3.7)], 0.15)
    wear(p, 4)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.0, 11.2, 1.25, 0, z)
        for i in range(6):
            a = math.tau * i / 6
            p.slab("Accent", frame((math.cos(a) * 1.25, 10.9, z + math.sin(a) * 1.25), (0, 1, 0), (-math.sin(a), 0, math.cos(a))), [(-0.9, -0.55), (0.4, -0.55), (1.0, 0), (0.4, 0.55), (-0.9, 0.55)], 0.45, 0.08)
        ring(p, "Accent", 8.8, 10.2, 1.7, 1.0, 0, z, less=0.15)
    with p.group("Hand guard"):
        for y0, y1 in ((-1.2, 1.2), (1.7, 3.9), (4.4, 6.4)):
            case(p, "Primary", [(y0, 1.75, z - 2.9, z + 1.6), (y1, 1.7, z - 2.75, z + 1.55)], corner=0.4)
        case(p, "Hardware", [(-1.0, 1.4, z - 2.6, z + 1.2), (6.2, 1.3, z - 2.4, z + 1.2)], corner=0.4)
        bar(p, "Glow", 1.72, -0.8, 5.8, z - 0.6, 0.3, 0.15, 0.02)
        p.slab("Hardware", frame((0, -2.6, z + 2.35), (0, 1, 0), (1, 0, 0)), box(-7.0, -0.5, 8.6, 0.5), 0.7, 0.08)
    with p.group("Box magazine"):
        boxmag(p, "Secondary", -8.6, -1.2, 3.4, 2.4, 3.5, 1.3, 3)
    with p.group("Ejection port"):
        port(p, 1.95, -6.2, 2.2, 3.2, 1.2)
    with p.group("Bearings"):
        bearings(p, -1.8, 0.2, 1.7)
    return p
