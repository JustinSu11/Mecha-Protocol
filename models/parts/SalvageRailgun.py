"""Girder Gun: a capacitor block as big as a truck engine, with two short, square girders in front."""

from kit.kit import box
from kit.railgun import Railgun, block, round_piece, side

GRADE = "Salvage"
MUZZLE = (0, 23.4, 0)
COLORS = ("#b0602a", "#4d5f6e", "#c9c6bd", "#17191c", "#4a3a26")


def build():
    p = Railgun("SalvageRailgun", 2, [(-7, 3.0), (6, 3.0), (21.6, 2.7)], [(3.2, 2.2), (3.4, 2.2), (3.0, 2.0)], [(-7, -3.0), (6, -3.0), (21.6, -2.7)], [(3.2, 2.2), (3.4, 2.2), (3.0, 2.0)])
    p.frame()
    p.shells()
    p.rails()
    with p.group("Capacitor block"):
        block(p, "Hardware", [(-22.8, 3.7, -3.7, 3.7), (-6.0, 3.7, -3.7, 3.7)])
        for y0, y1 in ((-23.8, -17.6), (-16.9, -11.6), (-10.9, -5.8)):
            block(p, "Primary" if y0 > -20 else "Secondary", [(y0, 4.0, -4.2, 4.2), (y0 + 0.5, 4.5, -4.8, 4.8), (y1 - 0.5, 4.5, -4.8, 4.8), (y1, 4.0, -4.2, 4.2)])
    with p.group("Vents"):
        for s in (1, -1):
            for i in range(4):
                p.slab("Hardware", side(s, 4.4, -14.25, -2.4 + i * 1.6), box(-1.9, -0.35, 1.9, 0.35, 0.15), 0.3, 0.05)
    with p.group("Square bands"):
        for s in (1, -1):
            for y in (9.0, 18.4):
                z = sorted((s * 1.3, s * 4.95))
                block(p, "Accent", [(y, 3.7, *z), (y + 1.5, 3.7, *z)])
    p.worn()
    return p
