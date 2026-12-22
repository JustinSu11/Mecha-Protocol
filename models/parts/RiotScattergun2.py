"""A flat pan of shells lies on top of a slim barrel with cooling fins, and a carry bar runs beside it."""

import math

from kit.scatter import pipe, ring
from kit.shotgun import bar, bearings, bore, clamp, fins, receiver, start, wear

GRADE = "Riot"
MUZZLE = (0, 11.9, 0.4)
COLORS = ("#2f5d8c", "#d9dbd6", "#e0b23a", "#17191c", "#4b5056")
GLOW = "#6fb4ff"


def build():
    p = start("RiotScattergun2")
    z = 0.4
    with p.group("Receiver"):
        receiver(p, 4, [(-11.8, 1.5, -1.6, 1.4), (-10.0, 2.1, -2.4, 2.0), (-3.2, 2.2, -2.4, 2.2), (-1.6, 1.9, -1.8, 2.0)], 0.3)
    wear(p, 4)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.2, 11.95, 1.15, 0, z)
        fins(p, "Primary", -1.0, 5.4, 9, 1.75, 0, z, 0.36)
        ring(p, "Accent", 10.4, 11.5, 1.45, 0.95, 0, z, less=0.12)
    with p.group("Gas tube"):
        pipe(p, "Hardware", -2.0, 9.0, [(0, 0.55), (1, 0.55)], 0, z - 1.95)
        clamp(p, 6.4, 0.95, z - 2.6, z + 0.6, "Accent", 0.9, 0.5)
    with p.group("Pan"):
        p.turned("Primary", (0, -6.4, 2.1), (0, -6.4, 2.7), [(0, 3.4), (0.5, 3.9), (1, 3.9)], 40)
        for i in range(12):
            a = math.tau * i / 12
            c, s = math.cos(a), math.sin(a)
            p.turned("Secondary", (c * 1.2, -6.4 + s * 1.2, 3.3), (c * 2.95, -6.4 + s * 2.95, 3.3), [(0, 0.45), (0.06, 0.6), (1, 0.6)], 14)
            p.turned("Accent", (c * 2.9, -6.4 + s * 2.9, 3.3), (c * 3.8, -6.4 + s * 3.8, 3.3), [(0, 0.62), (0.7, 0.62), (0.72, 0.72), (1, 0.72)], 14)
        p.turned("Primary", (0, -6.4, 2.6), (0, -6.4, 4.3), [(0, 1.5), (0.8, 1.5), (1, 1.2)], 24)
        p.turned("Accent", (0, -6.4, 4.2), (0, -6.4, 4.7), [(0, 0.8), (0.6, 0.8), (1, 0.6)], 6)
    with p.group("Bearings"):
        bearings(p, -1.6, -0.4, 1.8)
    with p.group("Lights"):
        bar(p, "Glow", 2.2, -10.0, -5.0, -0.4, 0.4, 0.2, 0.03)
    return p
