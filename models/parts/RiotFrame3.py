"""A white and a dark blue half on every side that grip each other with broad teeth."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "Riot"
COLORS = ("#c9c6bd", "#34435a", "#c8552a", "#17191c", "#4b5056")


def build():
    p = block("RiotFrame3", 4, 9.0)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Secondary", side, WHOLE, cut=3.2)
            continue
        for way, channel in ((-1, "Primary"), (1, "Secondary")):
            # Each half is one plate, and its teeth sit flush against it.
            panel(p, channel, side, [(way * 3.2, -12), (way * 12, -12), (way * 12, 12), (way * 3.2, 12)], seam=0, edge=0.3, cut=3.2)
            for v in (-5, 5) if way < 0 else (-10, 0, 10):
                tooth = [(way * 3.2, v - 3.5), (way * 3.2, v + 3.5), (-way * 3.2, v + 1.5), (-way * 3.2, v - 1.5)]
                panel(p, channel, side, tooth, seam=[0, 0.6, 0.6, 0.6], edge=0.3, cut=3.2)
    return worn(p, 4)
