"""A thin barrel runs through five broken rings that float around it, each one tighter than the last."""

import math

from kit.scatter import FLAT, pipe, ring
from kit.shotgun import bearings, choke, receiver, saddle, start

GRADE = "Forbidden"
MUZZLE = (0, 11.9, 0.8)
COLORS = ("#3a1f1c", "#c93a22", "#6b6460", "#17191c", "#4b5056")
GLOW = "#aa1e14"


def build():
    p = start("ForbiddenScattergun3")
    z = 0.8
    with p.group("Receiver"):
        receiver(p, 12, [(-11.8, 1.7, -1.4, 2.0), (-10.0, 2.3, -2.4, 3.2), (-4.4, 2.3, -2.4, 3.4), (-3.0, 2.0, -1.8, 3.0)], 0.2)
    with p.group("Barrel"):
        choke(p, "Hardware", -3.2, 11.95, 1.3, 0, z, "Hardware")
        for y in (-0.2, 2.4, 5.0):
            pipe(p, "Glow", y, y + 0.6, [(0, 1.37), (1, 1.37)], 0, z)
        for y in (-1.2, 1.4, 4.0):
            ring(p, "Hardware", y, y + 0.7, 1.55, 1.2, 0, z, less=0.08)
    with p.group("Broken rings"):
        for i, (y, r) in enumerate(((-1.6, 4.0), (1.0, 3.6), (3.6, 3.15), (6.1, 2.7), (8.5, 2.2))):
            start_at = 40 + i * 67
            for k, (a0, a1) in enumerate(((0, 130), (150, 215), (235, 330))):
                pts = [math.radians(start_at + a0 + (a1 - a0) * j / 8) for j in range(9)]
                inner, outer = r - 0.75, r
                outline = [(math.cos(a) * outer, math.sin(a) * outer) for a in pts] + [(math.cos(a) * inner, math.sin(a) * inner) for a in reversed(pts)]
                rings = [[(x, yy, up + z) for x, up in outline] for yy in (y + k * 0.15, y + 1.3 + k * 0.15)]
                p.loft("Primary" if k else "Accent", FLAT, rings)
    with p.group("Bearings"):
        bearings(p, -4.4, 0.4, 2.0)
    with p.group("Shells"):
        saddle(p, 2.15, -10.6, 4, 0.0, 1.4, 12)
    return p
