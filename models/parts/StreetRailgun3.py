"""A high arched back like a bow, with a row of tubes hanging under it."""

from kit.railgun import Railgun, block, cell

GRADE = "Street"
MUZZLE = (0, 23.4, 0)
COLORS = ("#8e3a48", "#d9c7a0", "#3d6f8a", "#17191c", "#4b5056")


def build():
    p = Railgun("StreetRailgun3", 3, [(-22, -0.4), (-15, 2.8), (-4, 3.6), (10, 3.1), (22.6, 1.9)], [(0.7, 0.8), (1.7, 1.3), (2.1, 1.35), (1.9, 1.3), (1.3, 1.1)], [(1, -2.4), (10, -2.4), (22.6, -1.9)], [(1.8, 1.2), (1.7, 1.2), (1.1, 0.9)])
    p.frame(-15, "hex")
    p.shells()
    p.rails()
    with p.group("Hanging tubes"):
        for i in range(5):
            y = -17.4 + i * 3.0
            low = -4.6 + abs(i - 2) * 0.35
            cell(p, (0, y, low), (0, y, 1.6), 1.25)
    with p.group("Tube rail"):
        block(p, "Secondary", [(-19.6, 1.7, -0.6, 0.6), (-3.4, 1.9, -0.6, 0.6)], 0.4)
    with p.group("Blue collars"):
        for y, z in ((8.4, 4.7), (17.6, 3.8)):
            block(p, "Accent", [(y, 2.2, 1.2, z), (y + 1.4, 2.1, 1.2, z - 0.1)], 0.5)
        block(p, "Accent", [(17.6, 1.8, -3.4, -1.2), (19.0, 1.7, -3.3, -1.2)], 0.5)
    p.worn()
    return p
