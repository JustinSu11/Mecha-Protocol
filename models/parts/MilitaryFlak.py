"""Skywatch: two long slim barrels with springs and cones, a round drum on each side, and a big ring sight on the roof."""

import math

from kit.antiair import barrel, bearings, case, frame, receiver, ringsight, spring, start, wear

GRADE = "Military"
MUZZLE = (0, 14.9, 0)
COLORS = ("#5d6640", "#b9b49f", "#c08a2c", "#1c1e20", "#8b8f90")
GLOW = "#ffd25a"


def build():
    p = start("MilitaryFlak")
    with p.group("Housing"):
        receiver(p, 5, [(-13.8, 1.6, -1.6, 1.6), (-11.0, 2.7, -2.6, 2.4), (-2.6, 3.0, -2.8, 2.6), (1.2, 2.6, -1.9, 1.7)], 0.4)
    wear(p, 5)
    with p.group("Barrels"):
        for x in (-1.6, 1.6):
            barrel(p, x, 0, 0.0, 14.95, 0.72, 2.0, 2.4)
        case(p, "Hardware", [(8.6, 2.6, -0.5, 0.5), (9.5, 2.6, -0.5, 0.5)], corner=0.4)
    with p.group("Springs"):
        for x in (-1.6, 1.6):
            spring(p, x, 0, 1.8, 7.0, 0.98, 7, 0.22)
    with p.group("Drums"):
        for s in (1, -1):
            y = -8.6
            p.turned("Primary", (s * 2.4, y, 0.4), (s * 4.9, y, 0.4), [(0, 3.2), (0.12, 3.6), (0.88, 3.6), (1, 3.2)], 40)
            p.turned("Hardware", (s * 3.4, y, 0.4), (s * 3.8, y, 0.4), [(0, 3.67), (1, 3.67)], 40)
            p.turned("Accent", (s * 4.8, y, 0.4), (s * 5.4, y, 0.4), [(0, 1.0), (0.6, 1.0), (1, 0.8)], 6)
            for i in range(9):
                a = math.tau * i / 9
                at = (y + math.cos(a) * 2.35, 0.4 + math.sin(a) * 2.35)
                p.turned("Accent", (s * 4.8, *at), (s * 5.15, *at), [(0, 0.52), (0.6, 0.52), (1, 0.4)], 14)
    with p.group("Ring sight"):
        ringsight(p, -1.0, 4.75, 2.05, channel="Hardware")
        p.turned("Hardware", (0, -1.0, 2.0), (0, -1.0, 3.0), [(0, 0.6), (0.6, 0.45), (1, 0.4)], 12)
        p.slab("Hardware", frame((-0.35, 0, 0), (0, 1, 0), (0, 0, 1)), [(-3.4, 2.2), (0.6, 2.2), (0.2, 2.9), (-2.8, 2.9)], 0.7, 0.1)
    with p.group("Bearings"):
        bearings(p, -1.6)
    return p
