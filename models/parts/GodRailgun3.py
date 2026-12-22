"""A great sword: a cross guard at the hub, a split blade in front, and cells down the grip."""

from kit.railgun import Railgun, block, cell, rail, round_piece, side
from kit.shell import shell

GRADE = "God"
MUZZLE = (0, 23.4, 0)
COLORS = ("#dfe3e6", "#b48a35", "#4a4f5c", "#17191c", "#4b5056")
GLOW = "#fff050"


def build():
    p = Railgun("GodRailgun3", 11)
    p.frame(-18, "plate")
    with p.group("Split blade"):
        for s in (1, -1):
            for y0, y1, h0, h1 in ((2.4, 8.6, 4.8, 4.5), (9.3, 15.4, 4.45, 4.1), (16.1, 23.8, 4.05, 1.5)):
                p.slab("Primary", side(1, -1.1, 0, 0), [(y0, 1.7 * s), (y1 if h1 > 2 else y1 - 1.5, 1.7 * s), (y1, h1 * s), (y0, h0 * s)][::s] if h1 > 2 else [(y0, 1.7 * s), (y1, 1.4 * s), (y1 - 3.0, 3.3 * s), (y0, h0 * s)][::s], 2.2, 0.5)
            p.slab("Glow", side(1, -0.6, 0, 0), [(2.0, 1.6 * s), (22.0, 1.6 * s), (19.0, 3.2 * s), (2.0, 4.0 * s)][::s], 1.2, 0.1)
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 21.6, "Glow")
    with p.group("Cross guard"):
        for s in (1, -1):
            shell(p, "Secondary", [(0, 0.4, s * 1.8), (0, 1.0, s * 3.6), (0, 3.6, s * 4.8)], [(2.9, 1.4), (2.4, 1.3), (0.7, 0.4)], (0, -1, 0), side=(1, 0, 0))
            p.slab("Secondary", side(s, 2.0, 0, 0), [(s * y, z) for y, z in ((-3.4, -3.4), (2.4, -3.0), (3.6, 0), (2.4, 3.0), (-3.4, 3.4))[::s]], 1.2, 0.2)
    with p.group("Cells in the grip"):
        for i in range(5):
            cell(p, (-2.3, -17.2 + i * 2.9, 0), (2.3, -17.2 + i * 2.9, 0), 1.35)
        for s in (1, -1):
            for y0, y1 in ((-18.6, -11.6), (-11.0, -4.2)):
                block(p, "Primary", [(y0, 1.5, *sorted((s * 1.8, s * 3.0))), (y1, 1.7, *sorted((s * 1.8, s * 3.2)))], 0.5)
            block(p, "Glow", [(-18.2, 1.2, *sorted((s * 1.0, s * 2.4))), (-4.4, 1.2, *sorted((s * 1.0, s * 2.4)))], 0.3)
    with p.group("Pommel"):
        round_piece(p, "Secondary", -23.8, -17.4, [(0, 0.8), (0.2, 2.2), (0.55, 2.8), (0.85, 2.3), (1, 1.5)], sides=8)
    return p
