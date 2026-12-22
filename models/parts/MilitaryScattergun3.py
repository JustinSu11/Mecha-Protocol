"""Four rods run beside the bare barrel and lean in to the tip. A box of shells hangs on the right."""

import math

from kit.kit import frame
from kit.scatter import ring
from kit.shotgun import bar, bearings, choke, port, receiver, saddle, start, wear

GRADE = "Military"
MUZZLE = (0, 11.9, 1.0)
COLORS = ("#4e5b62", "#d07a35", "#9b8f6c", "#17191c", "#4b5056")
GLOW = "#ffb26a"


def build():
    p = start("MilitaryScattergun3")
    z = 1.0
    with p.group("Receiver"):
        receiver(p, 5, [(-11.8, 1.7, -1.0, 2.6), (-9.6, 2.2, -2.2, 3.6), (-3.6, 2.4, -2.4, 3.8), (-1.8, 2.3, -1.8, 3.6)], 0.5)
    wear(p, 5)
    with p.group("Barrel"):
        choke(p, "Hardware", -2.2, 11.95, 1.35, 0, z, "Hardware")
    with p.group("Rods"):
        for a in (45, 135, 225, 315):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.turned("Accent", (c * 2.5, -2.4, z + s * 2.5), (c * 1.45, 9.4, z + s * 1.45), [(0, 0.42), (1, 0.42)], 14)
        ring(p, "Primary", 3.0, 4.2, 2.5, 1.0, 0, z, 8, 0.2)
        ring(p, "Primary", 8.6, 9.8, 1.95, 0.9, 0, z, 8, 0.2)
        ring(p, "Primary", -2.4, -0.9, 3.0, 1.0, 0, z, 8, 0.25)
    with p.group("Ejection port"):
        port(p, 2.3, -6.4, 2.2, 3.0, 1.2)
    with p.group("Shell box"):
        p.slab("Primary", frame((-1.6, 0, 0), (0, 1, 0), (0, 0, 1)), [(-10.0, -1.8), (-4.4, -1.8), (-4.4, -4.5), (-9.4, -4.5)], 3.2, 0.25)
        bar(p, "Glow", 1.62, -9.0, -5.2, -3.0, 0.35, 0.15, 0.02)
        for i in range(4):
            bar(p, "Hardware", 1.62, -8.9 + i * 1.2, -8.4 + i * 1.2, -3.8, 0.7, 0.2, 0.03)
    with p.group("Bearings"):
        bearings(p, -3.0, 0.4, 2.1)
    with p.group("Shells"):
        saddle(p, 2.1, -10.0, 3, -0.4, 1.45, 5)
    return p
