"""Hurricane: four blades turn around a bright eye on every side."""

import math

from kit.hull import block, panel, sides, worn

GRADE = "Cataclysm"
COLORS = ("#1f3c47", "#a9bcc0", "#6e625a", "#17191c", "#4b5056")
GLOW = "#5fe6ff"


def build():
    p = block("CataclysmFrame2", 9, 8.9)
    r, turn = 2.3, math.radians(24)
    for side in sides():
        ways = [(math.cos(turn + math.pi / 2 * i), math.sin(turn + math.pi / 2 * i)) for i in range(4)]
        for i, (x, y) in enumerate(ways):
            # A blade lies outside of one line of the tilted eye and runs along the next.
            along = (-y, x)
            points = [(x * d + along[0] * s, y * d + along[1] * s) for d, s in ((r, -30), (40, -30), (40, r), (r, r))]
            panel(p, "Secondary" if i % 2 else "Primary", side, points, seam=0.7, cut=3.0)
    return worn(p, 9)
