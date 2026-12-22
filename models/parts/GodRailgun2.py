"""Eight cells stand like rays around a golden ring behind the hub."""

from kit.railgun import Railgun, block, round_piece
from kit.scatter import around
from kit.shell import shell

GRADE = "God"
MUZZLE = (0, 23.4, 0)
COLORS = ("#ebe4d2", "#d8a23a", "#8a6a3a", "#17191c", "#4b5056")
GLOW = "#ffd24a"


def build():
    p = Railgun("GodRailgun2", 11, [(-3, 2.2), (8, 2.4), (23.4, 1.6)], [(2.0, 1.4), (2.4, 1.8), (1.7, 1.5), (0.4, 0.5)], [(-3, -2.2), (8, -2.4), (23.4, -1.6)], [(2.0, 1.4), (2.4, 1.8), (1.7, 1.5), (0.4, 0.5)])
    p.frame(-20, "round")
    p.shells()
    p.rails(black=False)
    with p.group("Golden ring"):
        for y, r in ((-15.4, 3.4), (-8.4, 3.4)):
            round_piece(p, "Secondary", y, y + 1.5, [(0, r - 0.3), (0.2, r), (0.8, r), (1, r - 0.3), (1, r - 1.1), (0, r - 1.1)], sides=36)
    with p.group("Eight cells"):
        for i in range(8):
            with p.placed(around(45 * i + 22.5)):
                p.turned("Hardware", (0, -10.9, 1.4), (0, -10.9, 5.0), [(0, 0.7), (0.05, 0.9), (0.3, 0.9), (0.35, 0.7), (0.7, 0.7), (0.75, 0.9), (0.95, 0.9), (1, 0.7)], 14)
                p.turned("Glow", (0, -10.9, 2.7), (0, -10.9, 3.9), [(0, 0.8), (1, 0.8)], 14)
                shell(p, "Primary", [(0, -13.2, 3.4), (0, -17.0, 4.2), (0, -21.6, 4.4)], [(0.9, 0.5), (0.9, 0.5), (0.12, 0.2)], (0, 0, 1), side=(1, 0, 0))
    with p.group("Light"):
        round_piece(p, "Glow", -19.6, -4.0, [(0, 0.8), (0.3, 1.9), (0.7, 1.9), (1, 1.4)], sides=24)
    with p.group("Gold bands"):
        for s in (1, -1):
            for y in (4.6, 15.0):
                z = sorted((s * 1.3, s * 4.4))
                block(p, "Secondary", [(y, 2.7 - y * 0.05, *z), (y + 1.2, 2.6 - y * 0.05, *z)], 0.6)
    return p
