"""A round shaft with a star of long cooling vanes, wide jaws at the muzzle and the sight underneath."""

from kit.railgun import Railgun, block, round_piece, scope, side
from kit.scatter import around

GRADE = "Riot"
MUZZLE = (0, 23.4, 0)
COLORS = ("#d8d8d2", "#b3372c", "#30363d", "#17191c", "#4b5056")
GLOW = "#ff8a7a"


def build():
    p = Railgun("RiotRailgun3", 4, [(-4, 2.2), (6, 2.4), (17, 2.3), (23.2, 1.6)], [(1.6, 1.0), (1.9, 1.3), (1.9, 1.4), (2.8, 1.9), (0.4, 0.4)], [(-4, -2.2), (6, -2.4), (17, -2.3), (23.2, -1.6)], [(1.6, 1.0), (1.9, 1.3), (1.9, 1.4), (2.8, 1.9), (0.4, 0.4)])
    p.frame(-23, "hex")
    p.shells()
    p.rails(black=False)
    with p.group("Shaft"):
        round_piece(p, "Primary", -20.6, -3.8, [(0, 1.4), (0.05, 1.9), (0.45, 1.9), (0.48, 1.6), (0.52, 1.6), (0.55, 2.1), (0.95, 2.4), (1, 2.0)], sides=24)
        round_piece(p, "Glow", -12.5, -11.9, [(0, 1.75), (1, 1.75)], sides=24)
    with p.group("Cooling vanes"):
        for a in (90, 45, 135, 0, 180, 225, 315):
            with p.placed(around(a)):
                p.slab("Secondary" if a in (90, 0, 180) else "Primary", side(1, -0.35, 0, 0), [(-22.6, 1.0), (-7.0, 1.6), (-9.0, 3.9), (-19.4, 4.5), (-22.6, 3.4)], 0.7, 0.15)
    with p.group("End cap"):
        round_piece(p, "Accent", -23.8, -20.6, [(0, 1.2), (0.2, 2.0), (0.8, 2.4), (1, 2.0)], sides=8)
    with p.group("Sight underneath"):
        scope(p, -8.0, 9.0, 0, -4.35, -2.6, 0.95)
    with p.group("Rings"):
        for y in (-4.6, 9.6):
            for s in (1, -1):
                z = sorted((s * 1.2, s * 4.0))
                block(p, "Accent", [(y, 2.3, *z), (y + 1.2, 2.3, *z)], 0.5)
    p.worn()
    return p
