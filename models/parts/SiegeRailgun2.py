"""Two round rails like telescopes, with a thick ring at every step and a sight on a tall mast."""

from kit.railgun import Railgun, block, rail, round_piece, scope, side

GRADE = "Siege"
MUZZLE = (0, 23.4, 0)
COLORS = ("#7c4a32", "#59636a", "#c9a24a", "#17191c", "#4b5056")
GLOW = "#ffd86b"


def build():
    p = Railgun("SiegeRailgun2", 6)
    p.frame(-20, "round")
    with p.group("Telescope rails"):
        for s in (1, -1):
            z = s * 2.75
            round_piece(p, "Primary", -21.0, 23.4, [(0, 1.2), (0.02, 1.7), (0.5, 1.7), (0.52, 1.5), (0.74, 1.5), (0.76, 1.3), (0.97, 1.3), (1, 1.1)], 0, z, 24)
    with p.group("Rings"):
        for s in (1, -1):
            for y, r in ((-18.5, 2.1), (-10.5, 2.1), (6.5, 2.0), (12.4, 1.85), (18.6, 1.7)):
                round_piece(p, "Accent", y, y + 1.6, [(0, r - 0.3), (0.2, r), (0.8, r), (1, r - 0.3)], 0, s * 2.75, 24)
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 22.6, "Glow")
    with p.group("Breech"):
        block(p, "Secondary", [(-16.6, 2.6, -4.0, 4.0), (-15.8, 3.2, -4.4, 4.4), (-4.4, 3.2, -4.4, 4.4), (-3.6, 2.6, -4.0, 4.0)], 0.55)
    with p.group("Side braces"):
        for s in (1, -1):
            p.slab("Secondary", side(s, 2.4, 0, 0), [(s * y, z) for y, z in ((3.0, -2.6), (8.6, -2.6), (8.6, -1.4), (6.4, 0), (8.6, 1.4), (8.6, 2.6), (3.0, 2.6))[::s]], 0.9, 0.15)
    with p.group("Sight"):
        scope(p, -14.0, 8.0, 2.4, 4.0, 1.0, 1.1, 3)
    p.worn()
    return p
