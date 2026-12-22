"""Six cells sit in a ring behind the hub like the chambers of a revolver."""

from kit.railgun import Railgun, block, cell, round_piece, side
from kit.scatter import around

GRADE = "Military"
MUZZLE = (0, 23.4, 0)
COLORS = ("#4c5a4a", "#a59a78", "#d8d2c0", "#17191c", "#4b5056")
GLOW = "#c8ff8a"


def build():
    p = Railgun("MilitaryRailgun2", 5, [(-4, 2.4), (6, 2.6), (22.6, 1.9)], [(3.0, 1.6), (3.0, 1.8), (2.4, 1.6), (1.2, 1.0)], [(-4, -2.4), (6, -2.6), (22.6, -1.9)], [(3.0, 1.6), (3.0, 1.8), (2.4, 1.6), (1.2, 1.0)])
    p.frame(-22, "plate")
    p.shells()
    p.rails()
    with p.group("Ring of cells"):
        for i in range(6):
            with p.placed(around(60 * i)):
                cell(p, (0, -19.6, 3.35), (0, -7.0, 3.35), 1.45)
    with p.group("Cell plates"):
        for y in (-20.6, -14.0, -7.6):
            round_piece(p, "Primary", y, y + 1.5, [(0, 3.9), (0.2, 4.4), (0.8, 4.4), (1, 3.9)], sides=12)
    with p.group("Back cap"):
        round_piece(p, "Secondary", -23.8, -20.4, [(0, 1.8), (0.3, 2.2), (0.35, 3.4), (1, 3.8)], sides=12)
    with p.group("Cheeks"):
        for s in (1, -1):
            p.slab("Secondary", side(s, 2.3, 0, 0), [(s * y, z) for y, z in ((5.6, 1.4), (13.4, 1.4), (12.0, 3.2), (6.8, 3.6))[::s]], 0.8, 0.15)
    with p.group("Bone bands"):
        for s in (1, -1):
            z = sorted((s * 1.2, s * 4.1))
            block(p, "Accent", [(16.4, 2.4, *z), (17.8, 2.2, *z)], 0.5)
    p.worn()
    return p
