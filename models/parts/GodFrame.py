"""Halo Frame: six domed plates and eight corners that float around a core of light, so that a ring of light runs around every side."""

from kit.hull import AXES, OUT, block, corners, piece, worn
from mathutils import Vector

GRADE = "God"
COLORS = ("#dcd8cc", "#b48a35", "#5fa79b", "#17191c", "#55524d")
GLOW = "#fff0d2"
CUT = 2.32 * OUT


def build():
    p = block("GodFrame", 11, 8.0)
    gap = 0.9
    for a in AXES:
        others = [b for b in AXES if a.dot(b) == 0]
        planes = [(b - a, -gap) for b in others]
        planes += [(a + b + c, CUT - gap) for b in others for c in others if b.dot(c) == 0]
        # The plate is domed: its rim lies lower than its middle.
        planes += [(a + b * 0.24, OUT + 0.24 * 3.6) for b in others]
        piece(p, "Primary", planes + corners(3.0))
    for x in (1, -1):
        for y in (1, -1):
            for z in (1, -1):
                v = Vector((x, y, z))
                piece(p, "Secondary", [(-v, -CUT - gap), (v, 2.72 * OUT)] + corners(1.6))
    return worn(p, 11)
