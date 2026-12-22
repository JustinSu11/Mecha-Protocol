"""Warlord's Welcome: a fat tube under a heavy armored brow, fed by two rows of round shells along its flanks."""

from kit.kit import box
from kit.scatter import case, flank, pipe
from kit.splash import cone, jacket, shot, start, tube, wear, yoke

GRADE = "Warlord"
MUZZLE = (0, 12.6, 0.4)
COLORS = ("#3b3440", "#6b4a52", "#b98a35", "#17191c", "#4b5056")
GLOW = "#ff2f3f"


def build():
    p = start("WarlordLauncher", 7)
    z = 0.4
    with p.group("Tube"):
        tube(p, "Hardware", -6.0, 12.6, 3.9, 3.2, z, lip=0.35)
    with p.group("Jacket"):
        jacket(p, 7, [(-10.0, 3.2, z - 3.6, z + 3.4), (-7.2, 4.5, z - 4.7, z + 5.0), (2.0, 4.5, z - 4.7, z + 5.6), (6.4, 4.2, z - 4.3, z + 5.0)])
    wear(p, 7)
    with p.group("Brow"):
        case(p, "Primary", [(1.6, 3.4, z + 4.4, z + 6.2), (4.0, 4.4, z + 4.2, z + 6.55), (13.9, 3.0, z + 4.45, z + 5.2)], corner=0.45)
        for s in (1, -1):
            p.loft("Primary", flank(s, 4.0, 0, 0), [[(s * y, u, x) for y, u in (((4.4, z + 4.9), (4.4, z + 0.2), (7.2, z - 1.0), (12.4, z + 2.6), (12.9, z + 4.7))[:: s])] for x in (0, 0.9)])
        case(p, "Accent", [(9.6, 3.75, z + 5.0, z + 5.75), (11.0, 3.6, z + 4.95, z + 5.65)], corner=0.4)
    with p.group("Chin"):
        case(p, "Accent", [(7.0, 3.0, z - 5.4, z - 3.4), (11.6, 2.4, z - 4.9, z - 3.6)], corner=0.45)
    with p.group("Yoke"):
        yoke(p, 4.3, z - 0.6, -0.4)
    with p.group("Side rows"):
        for s in (1, -1):
            p.slab("Hardware", flank(s, 3.7, -7.4, z - 0.6), box(-3.3, -1.9, 3.3, 1.9, 0.5), 1.0, 0.12)
            for y in (-8.8, -5.9):
                shot(p, s * 5.2, y, z - 0.6, 1.4, 7)
            p.slab("Accent", flank(s, 5.7, -7.35, z - 0.6), box(-3.2, -0.3, 3.2, 0.3, 0.1), 0.9, 0.08)
    with p.group("Blast cones"):
        for s in (1, -1):
            cone(p, "Hardware", -13.9, -8.6, 2.3, 1.5, z + 0.2, s * 2.1, "Glow")
    return p
