"""Four thin pipes around the gap, held by mismatched plates, with a leaning wedge as the back."""

from kit.railgun import Railgun, block, rail, round_piece, side

GRADE = "Junk"
MUZZLE = (0, 23.4, 0)
COLORS = ("#a8843a", "#4b4f55", "#8f3f28", "#17191c", "#4b5056")


def build():
    p = Railgun("JunkRailgun3", 1)
    p.frame(-18, "hex")
    with p.group("Four pipes"):
        for x, z, end in ((1.5, 2.0, 23.6), (-1.5, 2.0, 21.4), (1.5, -2.0, 22.4), (-1.5, -2.0, 23.6)):
            round_piece(p, "Hardware", -4, end, [(0, 0.95), (0.95, 0.95), (0.96, 1.2), (0.99, 1.2), (1, 1.05), (1, 0.6), (0.94, 0.55), (0.94, 0.03)], x, z)
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 20.5, "Detail")
    with p.group("Plates"):
        for y, long, s, w, c in ((4.4, 4.6, 1, 3.2, "Primary"), (10.2, 3.0, 1, 2.9, "Accent"), (15.0, 4.4, 1, 3.0, "Primary"), (5.0, 3.4, -1, 3.0, "Accent"), (9.8, 5.4, -1, 3.1, "Primary"), (17.0, 2.6, -1, 2.8, "Accent")):
            z = sorted((s * 1.9, s * 3.7))
            block(p, c, [(y, w, *z), (y + long, w - 0.2, *z)], 0.5)
    with p.group("Leaning wedge"):
        p.slab("Primary", side(1, -2.9, 0, 0), [(-19.6, -4.8), (-3.0, -3.6), (-2.6, 3.8), (-8.0, 4.6), (-22.8, 1.0)], 5.8, 0.5)
        for s in (1, -1):
            p.slab("Accent", side(s, 2.7, 0, 0), [(s * y, z) for y, z in ((-17.0, -3.2), (-7.0, -2.6), (-8.4, 2.6), (-17.6, 0.6))[::s]], 0.7, 0.15)
    with p.group("Cable"):
        p.hose([(0.8, -20.5, 1.6), (1.2, -13, 4.1), (1.8, -4, 4.3), (1.5, 3.6, 3.2)], 0.45, "Hardware")
    p.worn()
    return p
