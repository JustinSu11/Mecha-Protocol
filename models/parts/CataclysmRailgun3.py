"""A thick screw winds around the back, and two flat rails run out like the tines of a fork."""

import math

from kit.railgun import Railgun, block, round_piece, scope

GRADE = "Cataclysm"
MUZZLE = (0, 23.4, 0)
COLORS = ("#8a6a34", "#55504a", "#2f5a52", "#17191c", "#4b5056")
GLOW = "#ffc02a"


def build():
    p = Railgun("CataclysmRailgun3", 9, [(-4, 2.2), (6, 2.3), (22.6, 1.8)], [(3.9, 1.2), (3.6, 1.2), (3.2, 1.1), (2.6, 0.8)], [(-4, -2.2), (6, -2.3), (22.6, -1.8)], [(3.9, 1.2), (3.6, 1.2), (3.2, 1.1), (2.6, 0.8)])
    p.frame(-23, "round")
    p.shells()
    p.rails()
    with p.group("Core"):
        round_piece(p, "Hardware", -23.0, -3.6, [(0, 0.6), (0.2, 2.0), (1, 2.6)], sides=24)
        round_piece(p, "Glow", -20.0, -5.0, [(0, 1.7), (0.2, 2.3), (1, 2.75)], sides=24)
    with p.group("Screw"):
        turns, n = 4, 72
        path = []
        for i in range(n + 1):
            t = i / n
            a, r = math.tau * turns * t, 1.7 + 2.5 * min(t * 2.2, 1) - 0.3 * max(t - 0.8, 0) * 5
            path.append((math.cos(a) * r, -23.0 + 18.8 * t, math.sin(a) * r))
        p.horn("Primary", path, [0.5, 0.75, 0.75, 0.75, 0.6], 8)
    with p.group("Sight"):
        scope(p, -5.0, 13.0, 0, 4.4, 3.0, 0.9)
    with p.group("Green tips"):
        for s in (1, -1):
            z = sorted((s * 1.2, s * 3.1))
            block(p, "Accent", [(18.0, 3.2, *z), (19.6, 3.1, *z)], 0.5)
    p.worn()
    return p
