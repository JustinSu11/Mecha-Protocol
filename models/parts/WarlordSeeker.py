"""Bounty Hunter: a burning eye between two black lids that never blink, over one thick barrel with cooling rings."""

from kit.tracker import ball, bearings, case, collars, fin, fork, frame, lens, muzzle, pipe, receiver, start, wear

GRADE = "Warlord"
MUZZLE = (0, 9.9, -1.6)
COLORS = ("#7d1f1c", "#2c2a2e", "#b98a35", "#17181b", "#8b8580")
GLOW = "#5a5cff"


def build():
    p = start("WarlordSeeker")
    with p.group("Housing"):
        receiver(p, 7, [(-9.4, 0.9, -2.2, -0.4), (-6.8, 1.9, -3.4, 0.2), (-0.6, 2.2, -3.5, 0.2), (2.8, 1.7, -2.8, -0.3)], 0.5)
    wear(p, 7)
    with p.group("Barrel"):
        pipe(p, "Glow", 2.6, 6.6, [(0, 0.95), (1, 0.95)], 0, -1.6)
        collars(p, "Primary", 0, -1.6, 2.9, 7.3, 4, 1.3, 0.75)
        muzzle(p, 0, -1.6, 1.0, 9.9, 0.85, 0.62)
        pipe(p, "Accent", 8.4, 9.0, [(0, 0.95), (0.25, 1.28), (0.75, 1.28), (1, 0.95), (0, 0.95)], 0, -1.6)
    with p.group("Eye"):
        ball(p, "Hardware", -0.4, 1.7, 1.75, seam=False)
        lens(p, 1.0, 1.7, 1.45, 7, "Accent", long=1.1)
        fork(p, "Hardware", -0.4, 1.7, 1.95, -0.2, 0.8, 0.4)
    with p.group("Lids"):
        p.bent("Secondary", [(0, 3.6, 2.95), (0, 1.6, 3.65), (0, -1.0, 3.75), (0, -3.6, 3.1), (0, -6.8, 1.9), (0, -9.6, 1.6)], [2.0, 3.6, 4.3, 3.6, 2.2, 0.5], 0.5, (1, 0, 0), 0.14)
        p.bent("Secondary", [(0, 4.0, 0.35), (0, 2.6, -0.1), (0, 1.0, -0.2)], [2.0, 3.6, 3.8], 0.5, (1, 0, 0), 0.14)
        fin(p, "Secondary", 2.3, [(1.8, 1.0), (1.4, 2.4), (-1.6, 3.4), (-5.4, 2.6), (-8.8, 2.9), (-5.6, 0.9), (-1.6, 0.4)], 0.5, 0.12)
        fin(p, "Glow", 2.0, [(-2.4, 0.9), (-2.4, 2.4), (-5.2, 1.9), (-5.4, 1.1)], 0.45, 0.04)
    with p.group("Bearings"):
        bearings(p, -3.4, -1.6, 2.0)
    return p
