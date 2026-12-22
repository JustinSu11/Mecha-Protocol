"""Iron Throne: four layers of dark scale armor, each flaring over the one below, with fire between them."""

from kit.hull import OUT, SIDES, between, block, corners, lean, piece, worn
from mathutils import Vector

GRADE = "Warlord"
COLORS = ("#5e221c", "#3a3540", "#a5803f", "#17191c", "#55524d")
GLOW = "#ff4fa0"


def build():
    p = block("WarlordFrame", 7, 8.25, 4.3)
    edges = [-OUT, -4.6, 0.6, 5.6, OUT]
    lean_in = 0.3
    for i, (low, high) in enumerate(zip(edges, edges[1:])):
        rims = [(n + Vector((0, 0, 2 * lean_in)), far + 2 * lean_in * low) for n, far in corners(4.4, upright=True)]
        layer = rims + between(low, high, 0.95) + lean(lean_in, low)
        piece(p, "Secondary" if i % 2 else "Primary", layer + ([(n, d) for n, d in corners(2) if n.z > 0] if i == 3 else []))
    return worn(p, 7)
