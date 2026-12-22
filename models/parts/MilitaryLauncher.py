"""Grenadier: a long bazooka. One straight tube with a flared back, a thick sleeve at the mouth, a sight and a box magazine."""

import math

from kit.bazooka import grenade, hoop, saddle, sleeve, start, tube, wear
from kit.kit import box, frame
from kit.scatter import case, flank, pipe

GRADE = "Military"
MUZZLE = (0, 13.9, -1.0)
COLORS = ("#59633f", "#8a8d86", "#c9a552", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = start("MilitaryLauncher", 5)
    z = -1.0
    with p.group("Tube"):
        tube(p, "Hardware", -10.5, 13.9, 2.35, z, hole=1.95, deep=8)
    with p.group("Armor"):
        sleeve(p, 5, -8.6, 7.6, 2.75, z, cuts=3)
    with p.group("Mouth"):
        hoop(p, "Primary", 8.6, 12.4, 3.35, 2.1, z, edge=0.45)
        hoop(p, "Secondary", 12.7, 13.9, 3.1, 2.0, z, edge=0.3)
        for i in range(6):
            a = math.tau * (i + 0.5) / 6
            c, s = math.cos(a), math.sin(a)
            p.slab("Hardware", frame((c * 3.3, 10.5, z + s * 3.3), (0, 1, 0), (-s, 0, c)), box(-1.1, -0.4, 1.1, 0.4, 0.3), 0.2, 0.04)
    wear(p, 5)
    with p.group("Back blast"):
        pipe(p, "Primary", -13.95, -8.9, [(0, 3.9), (0.05, 4.0), (0.2, 3.75), (0.72, 2.7), (0.8, 2.95), (1, 2.95), (1, 2.0), (0.7, 1.9), (0.12, 3.2), (0, 3.4)], z=z, sides=36)
        pipe(p, "Hardware", -11.2, -10.0, [(0, 0.03), (0, 2.2), (1, 2.2)], z=z)
    with p.group("Bearings"):
        saddle(p, -2.2, z, 2.75, 4.0)
    with p.group("Magazine"):
        side = frame((-1.65, 0, z), (0, 1, 0), (0, 0, 1))
        case(p, "Hardware", [(0.9, 1.9, z + 2.0, z + 3.5), (6.4, 1.9, z + 2.0, z + 3.5)], corner=0.25)
        p.slab("Primary", side, [(1.2, 3.2), (6.0, 3.2), (5.0, 7.2), (0.2, 7.2)], 3.3, 0.3)
        p.slab("Secondary", frame((-1.8, 0, z), (0, 1, 0), (0, 0, 1)), [(1.0, 4.2), (6.0, 4.2), (5.85, 4.9), (0.8, 4.9)], 3.6, 0.1)
        for s in (1, -1):
            p.slab("Glow", flank(s, 1.62, 3.0, z + 6.0), box(-1.4, -0.2, 1.4, 0.2), 0.25, 0.03)
        grenade(p, (0, 0.2, z + 7.0), (0, 5.4, z + 7.0), 1.05, 5)
    with p.group("Sight"):
        p.slab("Hardware", frame((-3.05, -5.6, z + 2.2), (0, 1, 0), (0, 0, 1)), [(-1.4, -2.6), (1.4, -2.6), (0.8, 2.0), (-0.8, 2.0)], 0.7, 0.1)
        pipe(p, "Hardware", -8.0, -3.4, [(0, 0.8), (0.05, 0.95), (0.3, 0.95), (0.35, 0.75), (0.7, 0.75), (0.76, 1.05), (1, 1.05), (1, 0.8), (0.92, 0.8), (0.92, 0.03)], -2.7, z + 4.5, sides=20)
        pipe(p, "Glow", -3.85, -3.7, [(0, 0.78), (1, 0.78)], -2.7, z + 4.5, sides=20)
    return p
