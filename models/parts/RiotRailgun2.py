"""A tall, narrow slab like the side of a knife, with a big sight on its flank."""

from kit.railgun import Railgun, block, rail, round_piece, side

GRADE = "Riot"
MUZZLE = (0, 23.4, 0)
COLORS = ("#23405f", "#d3d6d2", "#e0a030", "#17191c", "#4b5056")
GLOW = "#6fb4ff"


def build():
    p = Railgun("RiotRailgun2", 4)
    p.frame(-18, "plate")
    with p.group("Tall slabs"):
        p.slab("Primary", side(1, -1.3, 0, 0), [(-23.4, 1.2), (3.0, 1.2), (23.0, 1.2), (22.0, 2.6), (6.0, 4.0), (-6.0, 4.9), (-19.0, 4.9)], 2.6, 0.45)
        p.slab("Primary", side(1, -1.3, 0, 0), [(-14.0, -4.9), (8.0, -4.6), (21.0, -2.6), (22.4, -1.2), (3.0, -1.2), (-20.0, -1.2)], 2.6, 0.45)
    with p.group("Side plates"):
        for s in (1, -1):
            p.slab("Secondary", side(s, 1.2, 0, 0), [(s * y, z) for y, z in ((-19.6, 1.9), (-5.0, 1.9), (-7.0, 4.1), (-17.4, 4.1))[::s]], 0.5, 0.12)
            p.slab("Secondary", side(s, 1.2, 0, 0), [(s * y, z) for y, z in ((5.4, -3.8), (17.0, -2.4), (17.6, -1.7), (5.4, -1.7))[::s]], 0.5, 0.12)
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 22.6, "Glow")
    with p.group("Side sight"):
        round_piece(p, "Hardware", -16.0, 6.0, [(0, 0.9), (0.03, 1.2), (0.25, 1.2), (0.28, 0.85), (0.7, 0.85), (0.75, 1.3), (0.98, 1.3), (1, 1.15)], 2.9, 3.4)
        round_piece(p, "Glow", 5.8, 6.15, [(0, 1.0), (1, 1.0)], 2.9, 3.4)
        for y in (-11.0, -2.0):
            p.turned("Hardware", (1.0, y, 3.2), (3.0, y, 3.3), [(0, 0.8), (1, 0.8)], 10)
    with p.group("Yellow edge"):
        block(p, "Accent", [(12.0, 1.7, 1.3, 3.5), (13.2, 1.7, 1.3, 3.4)], 0.3)
        block(p, "Accent", [(14.4, 1.6, 1.3, 3.3), (15.6, 1.6, 1.3, 3.2)], 0.3)
    p.worn()
    return p
