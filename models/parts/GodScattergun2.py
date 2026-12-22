"""A flower of six long petals around a bright bore, on a round floating body."""

from kit.scatter import around, pipe, ring, start
from kit.shell import shell

GRADE = "God"
MUZZLE = (0, 11.0, 0)
COLORS = ("#e6e2da", "#c9a0c8", "#c19a45", "#17191c", "#4b5056")
GLOW = "#ffd9f2"


def build():
    p = start("GodScattergun2", 11, [(-11.4, 1.6, -1.6, 1.6), (-8.4, 3.4, -3.4, 3.4), (-2.6, 4.4, -4.4, 4.4), (0.8, 3.4, -3.4, 3.4)], 0.62, clips=False, hold="round")
    with p.group("Bore"):
        pipe(p, "Hardware", 0.4, 9.6, [(0, 2.0), (0.6, 2.0), (1, 2.7), (1, 2.2), (0.6, 1.5), (0.6, 0.03)], z=0)
        pipe(p, "Glow", 1.4, 8.8, [(0, 2.4), (0.6, 2.4), (1, 2.9), (1, 2.6), (0.6, 2.0), (0, 2.0)], z=0)
    with p.group("Six petals"):
        for i in range(6):
            with p.placed(around(60 * i)):
                shell(p, "Primary", [(0, 1.2, 3.0), (0, 6.0, 3.1), (0, 9.4, 3.7), (0, 11.7, 4.6)], [(1.3, 0.6), (1.6, 0.6), (1.9, 0.5), (0.3, 0.2)], (0, 0, 1), side=(1, 0, 0))
    with p.group("Gold sepals"):
        for i in range(6):
            with p.placed(around(60 * i + 30)):
                shell(p, "Accent", [(0, 0.6, 3.5), (0, 4.0, 3.9), (0, 7.4, 4.2)], [(0.9, 0.5), (0.7, 0.5), (0.1, 0.15)], (0, 0, 1), side=(1, 0, 0))
    with p.group("Tail"):
        ring(p, "Accent", -10.6, -9.6, 3.0, 2.0, 0, 0)
    return p
