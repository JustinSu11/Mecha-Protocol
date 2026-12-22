"""A burst of ice needles at the back, and two long needles as rails."""

import math

from kit.railgun import Railgun, crystal, round_piece

GRADE = "Extinction"
MUZZLE = (0, 23.4, 0)
COLORS = ("#c4d8e0", "#6d8796", "#2f4656", "#17191c", "#4b5056")
GLOW = "#8fdcff"


def build():
    p = Railgun("ExtinctionRailgun2", 10, [(-6, 2.2), (4, 2.6), (12, 2.4), (23.2, 1.6)], [(1.6, 1.2), (2.7, 2.0), (2.2, 1.7), (1.4, 1.1), (0.25, 0.3)], [(-6, -2.2), (4, -2.6), (12, -2.4), (23.2, -1.6)], [(1.6, 1.2), (2.7, 2.0), (2.2, 1.7), (1.4, 1.1), (0.25, 0.3)])
    p.frame(-16, "hex")
    p.shells()
    p.rails(black=False)
    with p.group("Capacitor"):
        round_piece(p, "Glow", -15.6, -5.0, [(0, 1.6), (0.2, 2.2), (0.8, 2.2), (1, 1.6)])
        for y in (-14.6, -10.4, -6.4):
            round_piece(p, "Hardware", y, y + 1.4, [(0, 2.2), (0.15, 2.5), (0.85, 2.5), (1, 2.2)])
    with p.group("Ice needles"):
        for i, (a, long, out, r) in enumerate(((90, 17.5, 4.5, 1.5), (45, 13.0, 4.6, 1.2), (135, 14.0, 4.6, 1.2), (0, 10.0, 4.6, 1.0), (180, 11.0, 4.6, 1.0), (270, 14.5, 4.4, 1.3), (225, 9.0, 4.6, 1.0), (315, 9.8, 4.6, 1.0), (110, 9.0, 4.7, 0.9), (68, 10.5, 4.7, 0.9))):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            crystal(p, "Secondary" if i % 3 == 1 else "Primary", (c * 1.7, -6.0, s * 1.7), (c * out, -6.0 - long, s * out), r)
    with p.group("Small shards"):
        for x in (1, -1):
            for y, z in ((3.0, 2.8), (9.0, 2.6), (5.0, -2.8)):
                crystal(p, "Accent", (x * 1.6, y, z), (x * 3.8, y - 3.6, z * 1.45), 0.6)
    return p
