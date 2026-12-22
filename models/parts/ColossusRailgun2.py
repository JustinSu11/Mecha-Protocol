"""A column of huge discs behind the hub, and two forked prongs in front."""

from kit.railgun import Railgun, block, round_piece
from kit.shell import shell

GRADE = "Colossus"
MUZZLE = (0, 23.4, 0)
COLORS = ("#39424f", "#c8ccd0", "#5a7fa8", "#17191c", "#4b5056")
GLOW = "#4a8dff"


def build():
    p = Railgun("ColossusRailgun2", 8, [(-3, 2.6), (8, 2.8), (17.5, 2.6)], [(3.2, 2.0), (3.4, 2.1), (3.0, 1.9)], [(-3, -2.6), (8, -2.8), (17.5, -2.6)], [(3.2, 2.0), (3.4, 2.1), (3.0, 1.9)])
    p.frame(-23, "plate")
    p.shells()
    p.rails(black=False)
    with p.group("Column of discs"):
        for i in range(6):
            y = -22.6 + i * 3.1
            r = (3.6, 4.4, 4.95, 4.95, 4.4, 3.7)[i]
            round_piece(p, "Secondary", y, y + 1.9, [(0, r * 0.45), (0.3, r * 0.92), (0.45, r), (0.65, r), (1, r * 0.5)], sides=32)
            round_piece(p, "Glow", y + 1.8, y + 3.2, [(0, 1.7), (1, 1.7)], sides=20)
    with p.group("Forked prongs"):
        for s in (1, -1):
            for x in (1, -1):
                shell(p, "Primary", [(x * 1.9, 15.5, s * 3.0), (x * 2.7, 20, s * 2.9), (x * 1.9, 23.8, s * 2.0)], [(1.1, 1.3), (1.0, 1.2), (0.3, 0.4)], (0, 0, s), side=(1, 0, 0))
    with p.group("Blue collars"):
        for s in (1, -1):
            z = sorted((s * 1.2, s * 4.95))
            block(p, "Accent", [(14.6, 3.6, *z), (16.8, 3.6, *z)], 0.5)
    p.worn()
    return p
