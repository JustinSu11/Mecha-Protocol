"""Beastmaster: three claws tore through the armor of every side, and green light shines out."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "Warlord"
COLORS = ("#35432f", "#5d4a37", "#a5803f", "#17191c", "#4b5056")
GLOW = "#7ddc3c"


def build():
    p = block("WarlordFrame3", 7, 8.9)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, cut=3.0)
            continue
        # Every slash is widest at its top and closes toward the bottom.
        tops, feet = (-3.2, 1.6, 6.4), (-6.6, -1.8, 3.0)
        lefts = [(-14, -14)] + [(t + 0.7, f + 0.1) for t, f in zip(tops, feet)]
        rights = [(t - 0.7, f - 0.1) for t, f in zip(tops, feet)] + [(14, 14)]
        for (t0, f0), (t1, f1) in zip(lefts, rights):
            panel(p, "Primary", side, [(f0, -5.2), (f1, -5.2), (t1, 12), (t0, 12)], seam=[0.3, 0, 0, 0], cut=3.0)
        panel(p, "Secondary", side, [(-12, -12), (12, -12), (12, -5.2), (-12, -5.2)], seam=0.3, cut=3.0)
    return worn(p, 7)
