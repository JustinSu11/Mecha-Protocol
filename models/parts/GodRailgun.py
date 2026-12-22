"""Judgment Bolt: marble plates that float in steps, and two pairs of golden wings swept back from the hub."""

from kit.shell import shell
from kit.railgun import UP, Railgun, round_piece

GRADE = "God"
MUZZLE = (0, 23.4, 0)
COLORS = ("#e0ddd5", "#b9b3a2", "#c79a3a", "#17191c", "#4b5056")
GLOW = "#50beff"


def build():
    p = Railgun("GodRailgun", 11, [(-15, 2.2), (-3, 2.4), (10, 2.5), (22.6, 2.0)], [(1.6, 1.4), (3.1, 2.4), (2.9, 2.4), (2.3, 2.0), (1.6, 1.6)], [(-15, -2.4), (-6, -2.4), (6, -2.45), (22.6, -2.0)], [(1.4, 1.3), (2.6, 2.3), (2.7, 2.4), (2.0, 1.9), (1.6, 1.6)])
    p.frame(-20)
    p.shells()
    p.rails()
    p.cuffs()
    with p.group("Golden wings"):
        for s in (1, -1):
            for up, back, wide in ((3.0, -23.8, 1.7), (-1.6, -20.5, 1.3)):
                shell(p, "Accent", [(s * 3.0, 3, up * 0.6), (s * 3.9, -8, up * 0.95), (s * 4.45, back, up * 1.35)], [(0.42, 0.6), (0.5, wide), (0.42, 0.6)], UP, side=(1, 0, 0))
    with p.group("Column of cells"):
        for i in range(4):
            y = -19.6 + i * 3.4
            round_piece(p, "Hardware", y, y + 2.9, [(0, 1.7), (0.06, 1.95), (0.3, 1.95), (0.36, 1.6), (0.64, 1.6), (0.7, 1.95), (0.94, 1.95), (1, 1.7)])
            round_piece(p, "Glow", y + 1.1, y + 1.8, [(0, 1.75), (1, 1.75)])
    return p
