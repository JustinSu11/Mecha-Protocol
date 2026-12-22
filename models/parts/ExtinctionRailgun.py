"""Last Light: the upper rail arches like the back of an animal, and black fangs close in on the muzzle."""

from kit.shell import shell
from kit.railgun import UP, Railgun, round_piece

GRADE = "Extinction"
MUZZLE = (0, 23.4, 0)
COLORS = ("#c9bc9c", "#6e675c", "#9a7430", "#17191c", "#4b5056")
GLOW = "#ff8246"


def build():
    p = Railgun("ExtinctionRailgun", 10, [(-19, 0.6), (-13, 2.6), (-4, 3.05), (8, 2.8), (21, 2.2)], [(1.0, 0.8), (3.0, 1.9), (3.6, 2.0), (3.0, 1.9), (2.2, 1.6), (1.4, 1.2)], [(-9, -2.6), (2, -3.0), (12, -2.8), (21, -2.2)], [(1.2, 1.2), (2.9, 2.2), (2.7, 2.2), (2.0, 1.8), (1.4, 1.2)])
    p.frame(-20)
    p.shells()
    p.rails(black=False)
    with p.group("Fangs"):
        for s in (1, -1):
            shell(p, "Hardware", [(0, 17.5, s * 3.4), (0, 21, s * 3.0), (0, 23.9, s * 1.75)], [(1.2, 0.8), (1.1, 0.9), (0.25, 0.25)], (0, 0, s), side=(1, 0, 0))
    with p.group("Ribs"):
        for s in (1, -1):
            for i in range(5):
                y = -17.4 + i * 2.5
                p.horn("Accent", [(s * 1.0, y, 1.8), (s * (3.0 + i * 0.2), y - 0.6, 0.8), (s * (3.0 + i * 0.2), y - 1.0, -1.6), (s * 1.2, y - 0.8, -3.2)], [0.5, 0.65, 0.55, 0.3], 8)
    with p.group("Capacitor"):
        round_piece(p, "Glow", -19.5, -5.5, [(0, 1.7), (1, 1.7)])
        for y in (-20.5, -13.2, -6.6):
            round_piece(p, "Hardware", y, y + 1.6, [(0, 1.9), (0.15, 2.2), (0.85, 2.2), (1, 1.9)])
    with p.group("Tail"):
        shell(p, "Secondary", [(0, -17, -1.2), (0, -21, -0.6), (0, -23.9, 1.6)], [(1.6, 1.3), (1.1, 1.0), (0.2, 0.3)], (0, 0, -1), side=(1, 0, 0))
    return p
