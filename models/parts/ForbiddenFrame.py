"""Null Frame: black plates around an opening on every side. There is nothing inside but light."""

from kit.hull import block, corners, piece, sides, wedge, worn

GRADE = "Forbidden"
COLORS = ("#231f29", "#cdc8b4", "#5c1a2e", "#101114", "#4b5056")
GLOW = "#af78ff"
OPEN = 3.9


def build():
    p = block("ForbiddenFrame", 12, 7.4)
    for a, b, c in sides():
        for u, v in ((b, c), (-b, c), (c, b), (-c, b)):
            # The plate leans in toward the opening, like the edge of a funnel.
            rim = [(-u, -OPEN), (v - u, -0.35), (-v - u, -0.35), (a - u * 0.42, 9.95 - 0.42 * 7.2)]
            piece(p, "Primary", wedge(a, b, c, 0.6) + rim + corners(2.4))
    return worn(p, 12)
