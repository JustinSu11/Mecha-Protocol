"""Two crooked rails strapped to an old round tank."""

from kit.railgun import Railgun, block, round_piece

GRADE = "Junk"
MUZZLE = (0, 23.4, 0)
COLORS = ("#54706a", "#a8552c", "#cfc7b0", "#17191c", "#4b5056")


def build():
    p = Railgun("JunkRailgun2", 1, [(-5, 3.0), (6, 3.2), (15, 2.6), (22.6, 2.1)], [(2.2, 1.4), (2.6, 1.8), (2.0, 1.5), (1.5, 1.3)], [(-5, -2.8), (5, -2.7), (18.6, -2.2)], [(2.2, 1.6), (2.7, 2.2), (2.1, 1.7)])
    p.frame(-16, "plate")
    p.shells()
    p.rails()
    with p.group("Tank"):
        round_piece(p, "Secondary", -23.6, -5.6, [(0, 1.6), (0.03, 3.2), (0.1, 4.3), (0.2, 4.6), (0.8, 4.6), (0.9, 4.3), (0.97, 3.2), (1, 2.4)], sides=32)
    with p.group("Straps"):
        for y in (-20.0, -10.2):
            round_piece(p, "Accent", y, y + 1.3, [(0, 4.6), (0.15, 4.9), (0.85, 4.9), (1, 4.6)], sides=32)
    with p.group("Pipes"):
        for s in (1, -1):
            p.hose([(s * 2.6, -7.0, 2.8), (s * 3.4, -3.0, 3.6), (s * 3.0, 2.0, 3.6), (s * 2.2, 5.0, 3.4)], 0.45, "Hardware")
    with p.group("Clamps"):
        block(p, "Accent", [(9.6, 2.5, 1.2, 4.9), (11.0, 2.4, 1.2, 4.7)])
        block(p, "Accent", [(13.0, 2.6, -4.4, -1.2), (14.6, 2.5, -4.2, -1.2)])
    p.worn()
    return p
