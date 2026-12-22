"""One flared barrel in a row of thick ribs, with a pump underneath as big as a flywheel."""

import math

from kit.kit import box, frame
from kit.scatter import ring
from kit.shotgun import bearings, bore, pump, receiver, saddle, start, tubemag, wear

GRADE = "Colossus"
MUZZLE = (0, 11.9, 1.5)
COLORS = ("#4a4034", "#a8452c", "#d0a03c", "#17191c", "#4b5056")
GLOW = "#f0b93c"


def build():
    p = start("ColossusScattergun2")
    z, tube = 1.5, -1.3
    with p.group("Receiver"):
        receiver(p, 8, [(-11.8, 1.8, -1.6, 2.4), (-9.6, 2.5, -2.8, 3.6), (-3.6, 2.6, -2.8, 3.9), (-1.6, 2.4, -2.2, 3.7)], 0.6)
    wear(p, 8)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.0, 11.95, 1.3, 0, z, 1.7)
        ring(p, "Accent", 11.1, 11.95, 1.85, 1.25, 0, z, less=0.12)
    with p.group("Ribs"):
        for i in range(6):
            y = -1.2 + i * 1.75
            r = 2.35 - i * 0.07
            ring(p, "Primary", y, y + 0.95, r, 1.2, 0, z, 10, 0.2)
        for a in (30, 90, 150):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.slab("Glow", frame((c * 1.42, 3.4, z + s * 1.42), (0, 1, 0), (-s, 0, c)), box(-4.2, -0.2, 4.2, 0.2), 0.25, 0.02)
    with p.group("Tube magazine"):
        tubemag(p, 7.4, tube, r=1.0, cap="Accent")
    with p.group("Pump"):
        pump(p, "Primary", 0.8, 5.6, 2.2, tube - 1.9, tube + 0.9, 4, 0.6)
    with p.group("Bearings"):
        bearings(p, -3.2, 0.2, 2.4)
    with p.group("Shells"):
        saddle(p, 2.4, -10.0, 4, -0.4, 1.4, 8)
    return p
