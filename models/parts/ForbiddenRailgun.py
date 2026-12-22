"""Null Lance: four thin rails around an empty middle, and a tail that splits in two."""

from kit.shell import plating, shell
from kit.railgun import DOWN, UP, Railgun, block, rail

GRADE = "Forbidden"
MUZZLE = (0, 23.4, 0)
COLORS = ("#25232c", "#8b8a92", "#7c1f33", "#17191c", "#4b5056")
GLOW = "#af78ff"


def build():
    p = Railgun("ForbiddenRailgun", 12)
    p.frame(-16)
    with p.group("Four rails"):
        for s, out in ((1, UP), (-1, DOWN)):
            for x in (1, -1):
                line = [(x * 2.2, -8, s * 1.9), (x * 2.7, 4, s * 2.4), (x * 2.3, 14, s * 2.2), (x * 1.7, 23.6, s * 1.75)]
                plating(p, 12, line, [(1.5, 1.4), (1.6, 2.0), (1.3, 1.6), (0.35, 0.5)], out, 0.5, (1, 0, 0))
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 20.5, "Glow")
            for y in (8.5, 14.5):
                z = sorted((s * 1.3, s * 2.5))
                block(p, "Hardware", [(y, 2.6, *z), (y + 1.3, 2.6, *z)])
    with p.group("Split tail"):
        for x in (1, -1):
            shell(p, "Primary", [(x * 1.6, -5, 1.4), (x * 2.9, -13, 1.9), (x * 4.2, -23.7, 4.0)], [(1.2, 1.3), (1.4, 1.9), (0.42, 0.55)], UP, side=(1, 0, 0))
            shell(p, "Accent", [(x * 1.6, -6, -1.4), (x * 2.7, -12, -1.9), (x * 3.6, -19.5, -3.8)], [(0.9, 1.0), (1.0, 1.5), (0.42, 0.5)], DOWN, side=(1, 0, 0))
    with p.group("Core"):
        p.turned("Glow", (0, -15.5, 0), (0, -5, 0), [(0, 1.0), (0.1, 1.75), (0.9, 1.75), (1, 1.2)], 20)
        for y in (-14.6, -10.6, -6.6):
            p.turned("Hardware", (0, y, 0), (0, y + 1.3, 0), [(0, 1.9), (0.15, 2.15), (0.85, 2.15), (1, 1.9)], 20)
    return p
