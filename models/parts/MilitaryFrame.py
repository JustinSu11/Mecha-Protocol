"""Steel Core: two thick clean shells with sloped sides, closed around a black belt."""

from kit.hull import AXES, OUT, block, corners, between, lean, piece, split, worn

GRADE = "Military"
COLORS = ("#59633f", "#8a8d86", "#cfc8ae", "#17191c", "#55524d")
GLOW = "#ffe27a"


def build():
    p = block("MilitaryFrame", 5, 8.8)
    hull = corners(3.6) 
    piece(p, "Primary", hull + between(2.2, OUT) + lean(0.12, 2.2))
    piece(p, "Primary", hull + between(-OUT, -2.2) + lean(-0.12, -2.2))
    # The belt is set back, with one gray plate on each side.
    for way in AXES[:4]:
        side = way.cross((0, 0, 1))
        piece(p, "Secondary", [(way, 9.5), (-way, -8), (side, 5.6), (-side, 5.6), ((0, 0, 1), 1.75), ((0, 0, -1), 1.75)])
        piece(p, "Glow", [(way, 9.2), (-way, -8), (side, 7.6), (-side, -6.2), ((0, 0, 1), 0.5), ((0, 0, -1), 0.5)])
    return worn(p, 5)
