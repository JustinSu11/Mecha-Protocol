"""A square barrel welded from plates, with a box of loose shells on top of the breech."""

from kit.kit import box
from kit.scatter import case, duct, flank, start

GRADE = "Junk"
MUZZLE = (0, 11.9, -0.8)
COLORS = ("#a07b32", "#6d3a26", "#6b7a80", "#17191c", "#4b5056")


def build():
    p = start("JunkScattergun3", 1, [(-11.9, 4.2, -4.6, 0.6), (-10.9, 4.6, -4.9, 1.2), (-0.6, 4.6, -4.9, 1.6), (0.8, 4.2, -4.4, 1.2)], 0.18, clips=False, hold="fork")
    z = -0.9
    with p.group("Square barrel"):
        duct(p, "Hardware", [(0.4, 2.9, z - 2.9, z + 2.9), (11.9, 2.9, z - 2.9, z + 2.9)], 0.65, 3.4, 0.12)
    with p.group("Welded plates"):
        case(p, "Primary", [(1.6, 2.6, z + 2.6, z + 3.5), (7.4, 2.4, z + 2.6, z + 3.5)], corner=0.25)
        for s in (1, -1):
            p.slab("Secondary", flank(s, 2.75, 5.4 + s, z), box(-3.2, -2.1, 3.2, 2.1, 0.35), 0.75, 0.12)
            p.slab("Primary", flank(s, 2.75, 10.2, z), box(-1.0, -2.6, 1.0, 2.6, 0.2), 0.6, 0.1)
    with p.group("Shell box"):
        for y in (-9.9, -3.9):
            case(p, "Secondary", [(y, 2.9, 0.8, 4.0), (y + 0.6, 2.9, 0.8, 4.0)], corner=0.1)
        for s in (1, -1):
            case_z = 0.8 if s > 0 else 0.6
            p.slab("Secondary", flank(s, 2.5, -6.6, 2.2), box(-3.1, -1.6, 3.1, case_z, 0.1), 0.45, 0.06)
    with p.group("Loose shells"):
        for i in range(4):
            for x in (-1.25, 1.25):
                y = -8.7 + i * 1.6
                pipe_z = (3.9, 4.3, 3.7, 4.1)[(i + (x > 0)) % 4]
                p.turned("Accent", (x, y, 0.9), (x, y, pipe_z), [(0, 0.7), (0.72, 0.7), (0.73, 0.78), (0.96, 0.78), (1, 0.66)], 12)
    return p
