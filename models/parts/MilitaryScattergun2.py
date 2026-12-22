"""A low sloped wedge that runs straight into a six-sided muzzle, with cooling slots along it."""

from kit.kit import box
from kit.scatter import barrel, case, flank, ring, start

GRADE = "Military"
MUZZLE = (0, 11.95, -0.4)
COLORS = ("#7a7050", "#3f4438", "#c7c2ad", "#17191c", "#4b5056")
GLOW = "#c8ff8a"


def build():
    p = start("MilitaryScattergun2", 5, [(-11.9, 3.8, -3.8, 0.8), (-9.0, 4.4, -4.4, 3.0), (-2.0, 4.5, -4.4, 4.4), (0.6, 4.2, -4.0, 4.0)], 0.3, clips=False, hold="fork")
    z = -0.4
    with p.group("Barrel"):
        barrel(p, 11.95, 1.9, z=z)
    with p.group("Wedge"):
        case(p, "Primary", [(0.8, 4.0, z - 3.4, z + 4.2), (9.4, 2.2, z - 2.1, z + 2.2)], corner=0.3)
    with p.group("Muzzle"):
        ring(p, "Accent", 9.2, 11.4, 2.75, 1.8, 0, z, 6, 0.3)
    with p.group("Cooling slots"):
        for s in (1, -1):
            for i in range(5):
                y = 1.8 + i * 1.5
                x = 4.0 - (y - 0.8) * 0.209
                p.slab("Hardware", flank(s, x - 0.18, y, z + 0.2), [(q[0] + q[1] * 0.35 * s, q[1]) for q in box(-0.38, -1.7 + i * 0.16, 0.38, 1.7 - i * 0.16, 0.2)], 0.36, 0.06)
    with p.group("Top rail"):
        for i in range(6):
            y = -8.4 + i * 1.5
            up = min(2.9 + (y + 9.0) * 0.2, 4.4)
            case(p, "Hardware", [(y, 0.9, up - 0.7, up + 0.5), (y + 0.85, 0.9, up - 0.7, up + 0.55)], corner=0.25)
    with p.group("Light"):
        for s in (1, -1):
            p.slab("Glow", flank(s, 4.3, -8.4, -1.2), box(-2.0, -0.2, 2.0, 0.2), 0.35, 0.04)
    return p
