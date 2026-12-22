"""A slim pump gun under one long hooked blade that comes down past the muzzle."""

import math

from kit.kit import box, frame
from kit.scatter import case, ring
from kit.shotgun import bearings, bore, clamp, receiver, saddle, start, tubemag

GRADE = "Extinction"
MUZZLE = (0, 11.9, 0.4)
COLORS = ("#2e3a36", "#b9c4b0", "#5a6660", "#17191c", "#4b5056")
GLOW = "#4dff9a"


def build():
    p = start("ExtinctionScattergun3")
    z, tube = 0.4, -2.0
    with p.group("Receiver"):
        receiver(p, 10, [(-11.8, 1.3, -2.2, 0.8), (-9.4, 1.9, -3.4, 2.0), (-3.6, 2.0, -3.4, 2.3), (-2.0, 1.8, -3.0, 2.0)], 0.4)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.4, 11.95, 1.2, 0, z)
        ring(p, "Secondary", 6.8, 7.6, 1.45, 0.95, 0, z, less=0.12)
        for a in (-20, 20, 160, 200):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.slab("Glow", frame((c * 1.1, 2.0, z + s * 1.1), (0, 1, 0), (-s, 0, c)), box(-3.6, -0.13, 3.6, 0.13), 0.25, 0.02)
    with p.group("Tube magazine"):
        tubemag(p, 7.6, tube, r=0.9, cap="Secondary")
        clamp(p, 5.8, 1.15, tube - 1.05, z + 0.6, "Hardware", 0.9, 0.5)
    with p.group("Pump"):
        for y in (0.0, 1.5, 3.0):
            case(p, "Primary", [(y, 1.7, tube - 1.4, tube + 1.0), (y + 1.1, 1.55, tube - 1.3, tube + 1.0)], corner=0.5)
        case(p, "Glow", [(0.1, 1.35, tube - 1.1, tube + 0.8), (4.0, 1.3, tube - 1.05, tube + 0.8)], corner=0.5)
    with p.group("Hooked blade"):
        for w, c, d in ((0.7, "Primary", 0), (0.3, "Secondary", -0.55)):
            p.slab(c, frame((-w / 2, 0, 0), (0, 1, 0), (0, 0, 1)), [(-9.6, 2.0), (-6.0, 3.6), (0.0, 4.4 + d * 0.3), (6.0, 4.6 + d * 0.3), (10.4, 3.4 + d * 0.3), (11.7, 1.5), (9.6, 2.4 + d), (5.4, 3.2 + d), (0.0, 3.0 + d), (-3.0, 2.2 + d)], w, 0.12)
        for y in (-4.0, 0.6, 4.6):
            p.turned("Hardware", (0, y, z + 0.8), (0, y, 3.4), [(0, 0.45), (1, 0.35)], 10)
    with p.group("Bearings"):
        bearings(p, -3.2, -0.8, 1.8)
    with p.group("Shells"):
        saddle(p, 1.8, -10.0, 4, -1.0, 1.45, 10)
    return p
