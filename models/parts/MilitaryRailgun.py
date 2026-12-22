"""Overwatch: a flat olive hood over the breech, square armored cheeks on the rails, and two rows of cells along the side."""

from kit.railgun import Railgun, block

GRADE = "Military"
MUZZLE = (0, 23.4, 0)
COLORS = ("#6c7551", "#8a8d86", "#d8d2bd", "#17191c", "#55524d")
GLOW = "#ffe27a"


def build():
    p = Railgun("MilitaryRailgun", 5, [(-19, 2.3), (-10, 2.9), (4, 2.7), (22.6, 2.05)], [(2.6, 1.2), (3.9, 1.9), (3.9, 2.1), (2.5, 1.9), (1.8, 1.7)], [(-16, -2.6), (-4, -2.8), (8, -2.5), (22.6, -2.0)], [(2.2, 1.5), (2.7, 2.0), (2.5, 2.1), (2.0, 1.8), (1.6, 1.5)])
    p.frame(-20)
    p.shells()
    p.second_plate(0.1, 0.27)
    p.rails()
    with p.group("Cheeks"):
        for s in (1, -1):
            z = sorted((s * 1.35, s * 4.6))
            block(p, "Primary", [(11.4, 2.5, *z), (12.6, 3.1, *z), (17.2, 3.1, *z), (18.4, 2.6, *z)], corner=0.35)
            block(p, "Accent", [(14.2, 3.25, z[0] - 0.05, z[1] + 0.12), (15.6, 3.25, z[0] - 0.05, z[1] + 0.12)], corner=0.35)
    with p.group("Two rows of cells"):
        for s in (1, -1):
            for i in range(5):
                y = -16.6 + i * 2.6
                p.turned("Hardware", (s * 1.2, y, -0.3), (s * 4.3, y, -0.3), [(0, 1.15), (0.6, 1.15), (0.66, 0.95), (0.76, 0.95), (0.82, 1.15), (0.95, 1.15), (1, 0.95)], 18)
                p.turned("Accent", (s * 4.1, y, -0.3), (s * 4.45, y, -0.3), [(0, 0.55), (1, 0.5)], 12)
    p.worn()
    return p
