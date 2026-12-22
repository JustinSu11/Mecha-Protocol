"""Spine of the Mountain: a row of thick vertebrae down its back, two huge coils behind the hub, and a hammer for a muzzle."""

from kit.shell import FLAT
from kit.railgun import Railgun, block, round_piece

GRADE = "Colossus"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2f4a3d", "#5d646b", "#b5703c", "#17191c", "#55524d")
GLOW = "#3cdcbe"


def build():
    p = Railgun("ColossusRailgun", 8, [(-9, 2.1), (4, 2.3), (19.5, 2.2)], [(2.6, 1.5), (3.0, 1.6), (2.6, 1.5)], [(-9, -2.6), (4, -2.6), (19.5, -2.3)], [(2.9, 2.3), (3.3, 2.3), (2.7, 2.0)])
    p.frame(-22)
    p.shells()
    p.rails(black=False)
    with p.group("Vertebrae"):
        for i in range(7):
            y = -5.6 + i * 3.7
            k = 1 - i * 0.045
            p.loft("Secondary", FLAT, [[(a * w * k, y + back, 2.7 + up) for a, back in ((-1, -1.35), (1, -1.35), (0.8, 1.35), (-0.8, 1.35))] for w, up in ((2.1, 0), (2.0, 1.1), (1.0, 2.2))])
    with p.group("Two coils"):
        for y in (-18.6, -11.4):
            coil = [(0, 2.4), (0.03, 3.2)]
            for i in range(5):
                coil += [(0.05 + i * 0.18, 3.35), (0.17 + i * 0.18, 3.35), (0.18 + i * 0.18, 2.9), (0.22 + i * 0.18, 2.9)]
            p.turned("Accent", (-4.1, y, 0), (4.1, y, 0), [*coil, (0.97, 3.2), (1, 2.4)], 28)
            for s in (1, -1):
                p.turned("Hardware", (s * 3.9, y, 0), (s * 4.7, y, 0), [(0, 2.2), (0.7, 2.2), (1, 1.9), (1, 1.0), (0.8, 0.9), (0.8, 0.03)], 24)
    with p.group("Back shells"):
        for s in (1, -1):
            z = sorted((s * 3.0, s * 4.7))
            block(p, "Primary", [(-22.8, 2.0, *z), (-20, 2.9, *z), (-9, 2.9, *z), (-7, 2.4, *z)], corner=0.6)
    with p.group("Hammer muzzle"):
        for s in (1, -1):
            z = sorted((s * 1.2, s * 4.95))
            block(p, "Primary", [(17.6, 2.8, *z), (18.6, 3.9, *z), (22.6, 3.9, *z), (23.6, 3.3, z[0] + 0.3, z[1] - 0.3)], corner=0.45)
    p.worn()
    return p
