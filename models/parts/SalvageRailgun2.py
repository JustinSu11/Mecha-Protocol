"""Two fat round capacitors lie side by side, and the rails taper to a flat point."""

from kit.railgun import Railgun, block, round_piece

GRADE = "Salvage"
MUZZLE = (0, 23.4, 0)
COLORS = ("#8c8f86", "#2f5a63", "#c7722c", "#17191c", "#4b5056")


def build():
    p = Railgun("SalvageRailgun2", 2, [(-8, 2.4), (4, 2.6), (22.6, 1.9)], [(2.4, 1.6), (4.0, 2.0), (2.4, 1.4), (1.3, 0.9)], [(-8, -2.4), (4, -2.6), (22.6, -1.9)], [(2.4, 1.6), (4.0, 2.0), (2.4, 1.4), (1.3, 0.9)])
    p.frame(-20, "plate")
    p.shells()
    p.rails()
    with p.group("Two capacitors"):
        for s in (1, -1):
            round_piece(p, "Secondary", -23.6, -7.0, [(0, 1.6), (0.03, 2.1), (0.08, 2.4), (0.24, 2.4), (0.26, 2.15), (0.32, 2.15), (0.34, 2.4), (0.66, 2.4), (0.68, 2.15), (0.74, 2.15), (0.76, 2.4), (0.92, 2.4), (0.97, 2.1), (1, 1.6)], s * 2.5, 0.4, 28)
            round_piece(p, "Accent", -23.9, -23.2, [(0, 0.9), (0.4, 1.1), (1, 1.1)], s * 2.5, 0.4, 6)
    with p.group("Saddle"):
        for y in (-20.6, -10.6):
            block(p, "Hardware", [(y, 4.95, -3.0, 0.4), (y + 1.6, 4.95, -3.0, 0.4)], 0.35)
            block(p, "Accent", [(y, 1.3, 2.2, 3.3), (y + 1.6, 1.3, 2.2, 3.3)], 0.35)
    with p.group("Bands"):
        for s in (1, -1):
            z = sorted((s * 1.2, s * 4.0))
            block(p, "Accent", [(15.4, 2.4, *z), (17.2, 2.2, *z)], 0.45)
    p.worn()
    return p
