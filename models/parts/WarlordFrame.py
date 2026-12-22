"""Iron Throne: a solid block of heavy red plates. A dark keystone is driven into every side, and the seam around it burns."""

from kit.hull import OUT, SIDES, block, corners, piece, wedge, sides, worn
from mathutils import Vector

GRADE = "Warlord"
COLORS = ("#5e221c", "#3a3540", "#a5803f", "#17191c", "#55524d")
GLOW = "#e0202e"
SLOPE, DEEP = 1.0, 3.2  # how steep the keystone is, and how far its tip lies below the middle
SEAM = 0.7


def build():
    p = block("WarlordFrame", 7, 8.9, 3.4)
    hull = corners(2.6)
    up = Vector((0, 0, 1))
    for x, y in ((SIDES[0], SIDES[2]), (SIDES[2], SIDES[1]), (SIDES[1], SIDES[3]), (SIDES[3], SIDES[0])):
        piece(p, "Primary", hull + [(-x, -SEAM / 2), (-y, -SEAM / 2), (up - x * SLOPE, -DEEP - SEAM * 0.7), (up - y * SLOPE, -DEEP - SEAM * 0.7)])
    for a, b, _ in sides(SIDES):
        piece(p, "Secondary", hull + [(b - a, 0), (-b - a, 0), (b * SLOPE - up, DEEP), (-b * SLOPE - up, DEEP)])
    return worn(p, 7)
