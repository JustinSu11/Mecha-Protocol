"""A pump gun in white and rose. Six petals open around the end of its long barrel."""

import math

from kit.scatter import case, ring
from kit.shotgun import bearings, bore, receiver, saddle, start, tubemag

GRADE = "God"
MUZZLE = (0, 11.9, 1.4)
COLORS = ("#e6e2da", "#c86aa8", "#c19a45", "#22252c", "#8d8a80")
GLOW = "#ffd9f2"


def build():
    p = start("GodScattergun2")
    z, tube = 1.4, -1.2
    with p.group("Receiver"):
        receiver(p, 11, [(-11.8, 1.4, -1.6, 1.8), (-9.4, 2.1, -2.8, 3.2), (-3.4, 2.2, -2.8, 3.5), (-1.6, 2.0, -2.2, 3.2)], 0.65)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.0, 11.4, 1.3, 0, z, 1.5)
        ring(p, "Accent", 6.6, 7.6, 1.6, 1.0, 0, z, less=0.15)
        ring(p, "Accent", 0.6, 1.4, 1.55, 1.0, 0, z, less=0.15)
    with p.group("Petals"):
        for i in range(6):
            a = math.tau * (i + 0.5) / 6
            c, s = math.cos(a), math.sin(a)
            at = lambda r, y: (c * r, y, z + s * r)  # noqa: B023, E731
            p.bent("Primary", [at(1.62, 7.4), at(1.75, 9.0), at(2.2, 10.7), at(3.1, 11.9)], [0.8, 1.7, 1.9, 0.5], 0.3, (-s, 0, c), 0.08)
        ring(p, "Glow", 8.2, 8.7, 1.62, 1.2, 0, z, less=0.05)
    with p.group("Tube magazine"):
        tubemag(p, 6.4, tube, r=0.9, cap="Accent")
    with p.group("Pump"):
        case(p, "Glow", [(-0.4, 1.4, tube - 1.2, tube + 0.8), (4.6, 1.2, tube - 1.1, tube + 0.8)], corner=0.6)
        for y, w in ((-0.6, 1.95), (1.2, 1.85), (3.0, 1.7)):
            case(p, "Primary", [(y, w, tube - 1.7, tube + 1.0), (y + 1.3, w - 0.1, tube - 1.55, tube + 1.0)], corner=0.65)
    with p.group("Gold leaves"):
        for s in (1, -1):
            p.horn("Accent", [(s * 2.15, -3.4, 2.4), (s * 2.35, -6.0, 3.2), (s * 1.9, -9.0, 3.6), (s * 1.1, -11.4, 3.2)], [0.3, 0.42, 0.34, 0.1], 6)
    with p.group("Bearings"):
        bearings(p, -3.0, 0.0, 2.0)
    with p.group("Shells"):
        saddle(p, 2.05, -10.0, 4, -0.5, 1.45, 11)
    return p
