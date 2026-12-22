"""Curfew: a needle. Both rails are as thin as they can be, with two fins on the tail and a long scope."""

from kit.shell import shell
from kit.railgun import SCOPE, UP, Railgun, block, round_piece

GRADE = "Riot"
MUZZLE = (0, 23.4, 0)
COLORS = ("#c9cac5", "#5f7183", "#c8552a", "#17191c", "#55524d")
GLOW = "#6fb4ff"


def build():
    p = Railgun("RiotRailgun", 4, [(-16, 1.9), (-6, 2.1), (4, 2.1), (22.8, 1.75)], [(1.6, 1.0), (2.8, 1.8), (2.6, 1.7), (1.6, 1.3), (0.9, 0.8)], [(-20, -1.9), (-8, -2.3), (4, -2.2), (22.8, -1.75)], [(0.7, 0.8), (2.4, 2.0), (2.6, 2.3), (1.5, 1.4), (0.9, 0.8)])
    p.frame()
    p.shells()
    p.rails()
    with p.group("Tail fins"):
        for s in (1, -1):
            shell(p, "Secondary", [(s * 1.3, -7, 1.6), (s * 2.6, -15, 2.4), (s * 4.2, -23.6, 4.1)], [(0.7, 1.0), (0.7, 1.9), (0.42, 0.7)], UP, side=(1, 0, 0))
    with p.group("Scope"):
        round_piece(p, "Hardware", -13, 5, SCOPE, z=4.2)
        round_piece(p, p.strip, 4.3, 4.6, [(0, 0.48), (1, 0.48)], z=4.2, sides=16)
        for y in (-9.5, 0.5):
            block(p, "Hardware", [(y, 0.35, 2.6, 4.0), (y + 2, 0.35, 2.6, 4.0)])
    with p.group("Knife under the muzzle"):
        shell(p, "Accent", [(0, 6, -3.4), (0, 14, -3.7), (0, 22.5, -2.8)], [(0.3, 0.4), (0.45, 1.3), (0.2, 0.4)], (0, 0, -1), side=(1, 0, 0))
    with p.group("Bands"):
        for s in (1, -1):
            z = sorted((s * 1.2, s * 3.7))
            block(p, "Accent", [(9.4, 2.1, *z), (10.8, 2.0, *z)])
    p.worn()
    return p
