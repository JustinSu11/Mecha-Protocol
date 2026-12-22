"""Two barrels side by side pass through three gold halos and end in small flares."""

import math

from kit.scatter import pipe, ring
from kit.shotgun import bearings, bore, clamp, receiver, saddle, start

GRADE = "God"
MUZZLE = (0, 11.9, 0.8)
COLORS = ("#d9e4dc", "#3f9c86", "#b48a35", "#22252c", "#8d8a80")
GLOW = "#5af0c8"


def build():
    p = start("GodScattergun3")
    z = 0.8
    with p.group("Receiver"):
        receiver(p, 11, [(-11.8, 1.6, -1.2, 1.6), (-9.6, 2.6, -2.4, 2.8), (-4.2, 2.9, -2.6, 3.2), (-2.4, 2.8, -2.0, 2.8)], 0.55)
    with p.group("Barrels"):
        for x in (-1.45, 1.45):
            bore(p, "Hardware", -3.0, 11.95, 1.2, x, z, 1.42)
            ring(p, "Accent", 11.2, 11.9, 1.5, 1.05, x, z, less=0.1)
            for y in (1.2, 4.7):
                pipe(p, "Glow", y, y + 0.7, [(0, 1.27), (1, 1.27)], x, z)
        for y0, y1 in ((-1.8, -0.2), (2.6, 3.8), (5.8, 6.8)):
            clamp(p, y0, 2.9, z - 1.45, z + 1.45, "Primary", y1 - y0, 0.8)
    with p.group("Halos"):
        for y, r in ((1.2, 4.1), (4.8, 3.7), (8.2, 3.3)):
            ring(p, "Accent", y, y + 0.5, r, r - 0.45, 0, z, 40, 0.1)
            for a in (0, 180) if y > 8 else (0, 90, 180, 270):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                inner = 1.25 if a in (90, 270) else 2.3
                p.turned("Accent", (c * inner, y + 0.25, z + s * inner), (c * (r - 0.3), y + 0.25, z + s * (r - 0.3)), [(0, 0.22), (1, 0.16)], 8)
    with p.group("Bearings"):
        bearings(p, -3.2, 0.4, 2.7)
    with p.group("Shells"):
        saddle(p, 2.6, -9.9, 4, -0.1, 1.4, 11)
    return p
