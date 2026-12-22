"""A muscle car: two racing stripes run over the block from front to back, with a hatch in each flank."""

from kit.hull import WHOLE, around, block, panel, sides, worn

GRADE = "Street"
COLORS = ("#c4922e", "#cfcabc", "#93342c", "#17191c", "#4b5056")


def build():
    p = block("StreetFrame2", 3, 8.9)
    for i, side in enumerate(sides()):
        if i < 2:
            # A round-cornered hatch in each flank.
            panel(p, "Primary", side, WHOLE, 9.5, 8.5, seam=0, cut=3.0)
            panel(p, "Secondary", side, around((0, 0), 6.6, 8, 0.3927), 9.95, 8.5)
            continue
        for low, high, channel in ((-14, -5.6, "Primary"), (-5.6, -1.5, "Secondary"), (-1.5, 1.5, "Primary"), (1.5, 5.6, "Secondary"), (5.6, 14, "Primary")):
            panel(p, channel, side, [(low, -14), (high, -14), (high, 14), (low, 14)], edge=0, cut=3.0)
    return worn(p, 3)
