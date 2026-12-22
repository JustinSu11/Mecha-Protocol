"""A broken black wheel stands around the rails, and four hooks reach through it to the muzzle."""

import math

from kit.railgun import FLAT, Railgun, block, rail, round_piece
from kit.shell import plating

GRADE = "Forbidden"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2a1c22", "#7a6a6e", "#a02438", "#17191c", "#4b5056")
GLOW = "#ff0a5a"


def build():
    p = Railgun("ForbiddenRailgun3", 12)
    p.frame(-22, "hex")
    with p.group("Core"):
        round_piece(p, "Glow", -21.0, -4.0, [(0, 0.7), (0.4, 1.7), (1, 1.9)], sides=20)
        for i in range(5):
            y = -20.4 + i * 3.4
            r = 1.7 + i * 0.22
            round_piece(p, "Secondary", y, y + 1.5, [(0, r), (0.2, r + 0.35), (0.8, r + 0.35), (1, r)], sides=8)
    with p.group("Broken wheel"):
        for y, k in ((7.6, 1.0), (12.4, 0.86)):
            for i in range(4):
                arc = [math.radians(90 * i + 12 + 70 * j / 8 + (y - 10)) for j in range(9)]
                r = 4.9 * k
                outline = [(math.cos(a) * r, math.sin(a) * r) for a in arc] + [(math.cos(a) * (r - 0.95), math.sin(a) * (r - 0.95)) for a in reversed(arc)]
                p.loft("Primary" if i % 4 else "Accent", FLAT, [[(x, y + d, z) for x, z in outline] for d in (0, 1.9)])
    with p.group("Four hooks"):
        for s in (1, -1):
            for x in (1, -1):
                line = [(x * 1.4, -9, s * 1.6), (x * 2.5, 0, s * 2.7), (x * 2.2, 12, s * 2.7), (x * 0.7, 23.8, s * 1.5)]
                plating(p, 12, line, [(1.0, 1.0), (1.5, 1.6), (1.1, 1.2), (0.2, 0.3)], (0, 0, s), 0.4, (1, 0, 0))
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 20.4, "Glow")
            for y in (4.4, 16.4):
                block(p, "Hardware", [(y, 2.0, *sorted((s * 1.3, s * 2.4))), (y + 1.2, 2.0, *sorted((s * 1.3, s * 2.4)))], 0.3)
    return p
