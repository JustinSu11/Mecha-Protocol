"""Lamp Post: slim round rails with collars, and a row of four tall cells standing on its back."""

from kit.railgun import Railgun, round_piece

GRADE = "Street"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2f6350", "#c9bf9f", "#3a66a0", "#17191c", "#55524d")


def build():
    p = Railgun("StreetRailgun", 3, [(-12.5, 1.6), (-4, 2.0), (6, 2.4), (21.6, 2.1)], [(1.5, 1.2), (2.4, 1.9), (2.2, 1.9), (1.7, 1.5), (1.5, 1.4)], [(-23.5, -3.0), (-14, -2.9), (4, -2.5), (21.6, -2.1)], [(1.2, 1.0), (2.9, 2.0), (3.1, 2.2), (1.9, 1.8), (1.5, 1.4)])
    p.frame(-22.5)
    p.shells()
    p.rails()
    with p.group("Row of cells"):
        for i in range(4):
            y = -21.0 + i * 3.0
            p.turned("Hardware", (0, y, 0.4), (0, y, 3.6), [(0, 1.25), (0.2, 1.25), (0.26, 1.05), (0.4, 1.05), (0.46, 1.25), (1, 1.25)], 20)
            p.turned("Secondary", (0, y, 3.4), (0, y, 4.9), [(0, 1.3), (0.15, 1.42), (0.6, 1.42), (0.7, 1.2), (1, 0.8)], 20)
    with p.group("Cables"):
        for s in (1, -1):
            p.hose([(s * 1.1, -20.6, 1.4), (s * 2.1, -16, 0.2), (s * 2.2, -9, 0.2), (s * 1.8, -4, 0.8)], 0.32)
    with p.group("Collars"):
        for z in (3.0, -3.0):
            for y in (8.5, 13.5, 18.5):
                round_piece(p, "Accent", y, y + 1.2, [(0, 1.55), (0.15, 1.8), (0.85, 1.8), (1, 1.55)], z=z)
    p.worn()
    return p
