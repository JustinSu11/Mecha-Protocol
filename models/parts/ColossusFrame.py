"""Colossus Core: eight huge stones locked together by a bronze diamond on every side."""

from kit.hull import block, corners, piece, sides, worn
from mathutils import Vector

GRADE = "Colossus"
COLORS = ("#3f5446", "#5d625f", "#b08d57", "#17191c", "#55524d")
GLOW = "#f0b93c"
WIDE = 5.4  # from the middle of a side to the points of its diamond


def build():
    p = block("ColossusFrame", 8, 8.8)
    for x in (1, -1):
        for y in (1, -1):
            for z in (1, -1):
                u, v, w = Vector((x, 0, 0)), Vector((0, y, 0)), Vector((0, 0, z))
                pairs = [(-a - b, -WIDE - 0.7) for a, b in ((u, v), (v, w), (u, w))]
                piece(p, "Primary", corners(3.2) + [(-u, -0.35), (-v, -0.35), (-w, -0.35)] + pairs)
    for a, b, c in sides():
        piece(p, "Accent", [(a, 9.95), (-a, -8), (b + c, WIDE), (b - c, WIDE), (c - b, WIDE), (-b - c, WIDE)])
    return worn(p, 8)
