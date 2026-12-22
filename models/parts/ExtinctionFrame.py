"""Fossil Frame: bone plates stand side by side like ribs and float around amber light."""

from kit.hull import OUT, SIDES, block, corners, piece, sides, worn

GRADE = "Extinction"
COLORS = ("#c2b294", "#8d8069", "#7d5a34", "#17191c", "#4b5056")
GLOW = "#d28214"


def build():
    p = block("ExtinctionFrame", 10, 8.1)
    hull = corners(3.0)
    for x, y in ((SIDES[0], SIDES[2]), (SIDES[2], SIDES[1]), (SIDES[1], SIDES[3]), (SIDES[3], SIDES[0])):
        piece(p, "Primary", hull + [(-x, -5.0), (-y, -5.0)])
    for a, b, c in sides():
        # The gaps are wide, so the light between the ribs still shows in daylight.
        # Each rib is rounded: its long edges lie lower than its middle.
        for low, high in ((-3.4, -0.8), (0.8, 3.4)):
            mid = (low + high) / 2
            planes = [(b, high), (-b, -low), (a + b * 0.35, OUT + 0.35 * mid + 0.3), (a - b * 0.35, OUT - 0.35 * mid + 0.3)]
            # The ribs of the sides run up over the edge, so those on top only fill the middle.
            ends = [(-a, -4.9)] if a.z == 0 else [(-a, -8.5), (c, 4.5), (-c, 4.5)]
            piece(p, "Primary", hull + planes + ends)
    return worn(p, 10)
