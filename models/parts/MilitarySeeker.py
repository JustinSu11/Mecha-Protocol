"""Wolfpack: seven short barrels in a honeycomb, the outer ones a step behind, under a steel camera ball in an armored fork."""

import math

from kit.tracker import ball, bearings, box, case, flank, fork, frame, lens, muzzle, receiver, start, wear

GRADE = "Military"
MUZZLE = (0, 9.9, -1.35)
COLORS = ("#5d6640", "#b9b49f", "#c08a2c", "#1c1e20", "#8b8f90")
GLOW = "#ffd25a"


def build():
    p = start("MilitarySeeker")
    with p.group("Housing"):
        receiver(p, 5, [(-9.6, 1.6, -2.8, -0.2), (-7.6, 2.2, -3.6, 0.5), (0.4, 2.4, -3.7, 0.5), (2.6, 2.2, -3.4, 0.3)], 0.35)
    wear(p, 5)
    with p.group("Seven barrels"):
        muzzle(p, 0, -1.35, 1.0, 9.9, 0.74, 0.5, sides=6)
        for i in range(6):
            a = math.tau * i / 6
            muzzle(p, math.cos(a) * 1.62, -1.35 + math.sin(a) * 1.62, 1.0, 9.1 if i % 3 else 8.6, 0.74, 0.5, sides=6)
        case(p, "Primary", [(3.4, 2.75, -4.0, 1.0), (6.4, 2.75, -4.0, 1.0)], corner=0.6)
        case(p, "Secondary", [(4.4, 2.85, -4.0, 1.1), (5.2, 2.85, -4.0, 1.1)], corner=0.6)
    with p.group("Fork"):
        fork(p, "Hardware", -0.9, 2.05, 2.2, 0.0, 0.9, 0.55)
        case(p, "Hardware", [(-2.4, 2.4, -0.2, 0.65), (0.4, 2.4, -0.2, 0.65)], corner=0.3)
    with p.group("Camera"):
        ball(p, "Primary", -0.9, 2.05, 1.85)
        lens(p, 0.7, 2.05, 1.5, 5, long=1.5)
        p.slab("Primary", frame((-1.2, 0.2, 3.35), (1, 0, 0), (0, 1, 0)), box(0, 0, 2.4, 2.4, 0.3), 0.3, 0.08)
    with p.group("Battery"):
        for y in (-7.4, -5.6):
            case(p, "Secondary", [(y, 1.5, 0.3, 1.7), (y + 1.4, 1.5, 0.3, 1.7)], corner=0.3)
        for s in (1, -1):
            p.slab("Glow", flank(s, 1.4, -5.8, 1.05), box(-1.3, -0.14, 1.3, 0.14), 0.2, 0.03)
    with p.group("Bearings"):
        bearings(p, -3.2, -1.4, 2.1)
    return p
