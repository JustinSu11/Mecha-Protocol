"""A bare barrel in a cage of four rods that lean in to the muzzle, fed from an ammo box on the side."""

from kit.kit import box
from kit.scatter import around, barrel, case, flank, pipe, ring, start

GRADE = "Military"
MUZZLE = (0, 11.9, 0.6)
COLORS = ("#4e5b62", "#9b8f6c", "#d07a35", "#17191c", "#4b5056")
GLOW = "#ffb26a"


def build():
    p = start("MilitaryScattergun3", 5, [(-10.8, 3.0, -1.4, 3.0), (-9.0, 3.8, -2.6, 4.0), (-1.0, 3.9, -3.0, 4.2), (0.8, 3.4, -2.4, 3.6)], 0.6, clips=False, hold="round")
    z = 0.6
    with p.group("Barrel"):
        barrel(p, 11.9, 1.75, z=z)
        for y in (2.8, 4.3, 5.8, 7.3):
            ring(p, "Hardware", y, y + 0.7, 2.25, 1.7, 0, z, less=0.15)
    with p.group("Cage"):
        for a in (45, 135, 225, 315):
            with p.placed(around(a, z)):
                p.turned("Accent", (0, 0.4, 3.7), (0, 9.8, 2.3), [(0, 0.5), (0.05, 0.6), (0.95, 0.5), (1, 0.4)], 12)
        ring(p, "Primary", 1.0, 2.4, 4.2, 3.2, 0, z, 8, 0.3)
        ring(p, "Primary", 8.8, 11.2, 2.95, 1.7, 0, z, 8, 0.4)
    with p.group("Ammo box"):
        case(p, "Secondary", [(-9.6, 3.4, -4.95, -2.0), (-4.4, 3.4, -4.95, -2.0)], corner=0.12)
        case(p, "Hardware", [(-7.6, 3.55, -4.5, -2.2), (-6.4, 3.55, -4.5, -2.2)], corner=0.12)
    with p.group("Back cap"):
        pipe(p, "Hardware", -11.9, -10.0, [(0, 1.6), (0.15, 2.0), (0.6, 2.0), (0.7, 1.7), (1, 1.7)], z=0.8, sides=20)
    with p.group("Light"):
        for s in (1, -1):
            p.slab("Glow", flank(s, 3.7, -7.8, 1.0), box(-1.4, -0.2, 1.4, 0.2), 0.35, 0.04)
    return p
