"""Square blocks that step down from the breech to the muzzle, with cells standing in an armored tray."""

from kit.railgun import Railgun, block, cell, rail

GRADE = "Military"
MUZZLE = (0, 23.4, 0)
COLORS = ("#7b6d4f", "#38423c", "#b8542f", "#17191c", "#4b5056")
GLOW = "#ffc46a"


def build():
    p = Railgun("MilitaryRailgun3", 5)
    p.frame(-20, "hex")
    with p.group("Steps"):
        for s in (1, -1):
            for y0, y1, w, h in ((-3.4, 4.6, 3.9, 4.9), (5.0, 10.6, 3.2, 4.3), (11.0, 16.4, 2.6, 3.7), (16.8, 22.4, 2.0, 3.1)):
                z = sorted((s * 1.25, s * h))
                block(p, "Primary", [(y0, w - 0.35, z[0] + (0.35 if s < 0 else 0), z[1] - (0.35 if s > 0 else 0)), (y0 + 0.5, w, *z), (y1, w, *z)], 0.3)
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 23.2, "Glow")
    with p.group("Tray"):
        block(p, "Secondary", [(-23.4, 3.2, -3.4, -0.2), (-22.6, 3.9, -4.2, 0.4), (-4.2, 3.9, -4.2, 0.4), (-3.4, 3.4, -3.6, 0.0)], 0.25)
    with p.group("Standing cells"):
        for i in range(4):
            for x in (-1.9, 1.9):
                cell(p, (x, -20.4 + i * 4.3, 0.0), (x, -20.4 + i * 4.3, 4.7), 1.5)
    with p.group("Orange clips"):
        for i in range(3):
            block(p, "Accent", [(-19.4 + i * 4.3, 2.6, 1.6, 2.5), (-17.1 + i * 4.3, 2.6, 1.6, 2.5)], 0.3)
    p.worn()
    return p
