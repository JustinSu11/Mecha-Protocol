"""Faultline Frame: one block of black basalt, broken along three crooked faults with lava in them."""

from kit.hull import block, corners, piece, split, worn

GRADE = "Cataclysm"
COLORS = ("#27262a", "#57504b", "#6e625a", "#17191c", "#4a4542")
GLOW = "#ff320e"


def build():
    p = block("CataclysmFrame", 9, 9.0)
    for planes, side in split(corners(2.6), [((1, 0.45, 0.55), -1.8)], 0.8):
        cracks = [((-0.5, 1, 0.4), 2.4)] if side[0] < 0 else [((0.35, -0.6, 1), 1.6), ((-0.2, 1, 0.55), -2.6)]
        for part, _ in split(planes, cracks, 0.6):
            piece(p, "Primary", part)
    return worn(p, 9)
