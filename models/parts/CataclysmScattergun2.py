"""Three thin barrels in an open cage that spins, fed from a drum of shells underneath."""

import math

from kit.scatter import pipe, ring
from kit.shotgun import bearings, bore, clamp, cylinder, port, receiver, start, wear

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 1.6)
COLORS = ("#7a2f4a", "#c23a3a", "#e0a040", "#17191c", "#4b5056")
GLOW = "#ff4678"


def build():
    p = start("CataclysmScattergun2")
    z = 1.6
    with p.group("Receiver"):
        receiver(p, 9, [(-11.8, 1.8, -0.4, 3.2), (-9.8, 2.4, -1.4, 4.4), (-3.6, 2.6, -1.4, 4.7), (-1.6, 2.5, -1.0, 4.3)], 0.55)
    wear(p, 9)
    with p.group("Three barrels"):
        for i in range(3):
            a = math.tau * i / 3 + math.pi / 2
            x, up = math.cos(a) * 1.4, z + math.sin(a) * 1.4
            bore(p, "Hardware", -2.0, 11.95, 1.05, x, up)
            ring(p, "Accent", 10.8, 11.5, 1.24, 0.85, x, up, less=0.1)
    with p.group("Cage"):
        for y, r in ((-1.6, 2.95), (2.4, 2.85), (5.6, 2.75)):
            clamp(p, y, r, z - r, z + r, "Primary", 0.9, 0.75)
        for i in range(3):
            a = math.tau * i / 3 - math.pi / 2
            c, s = math.cos(a) * 2.35, math.sin(a) * 2.35
            p.horn("Accent", [(c, -1.2, z + s), (c * 1.1, 2.8, z + s * 1.1), (c, 6.2, z + s)], [0.4, 0.45, 0.4], 6)
        pipe(p, "Glow", -1.0, 6.0, [(0, 0.5), (1, 0.5)], 0, z)
    with p.group("Drum"):
        cylinder(p, -9.4, -4.0, -2.45, 2.45, 7, 9)
    with p.group("Ejection port"):
        port(p, 2.5, -6.6, 2.6, 3.0, 1.2)
    with p.group("Bearings"):
        bearings(p, -2.2, 1.2, 2.4)
    return p
