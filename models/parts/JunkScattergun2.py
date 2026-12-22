"""A pump gun made of water pipe: threaded couplings on the barrel, a tap on the side and a wooden block as the pump."""

import math

from kit.kit import box, frame
from kit.scatter import case, pipe
from kit.shotgun import bar, bearings, bore, clamp, receiver, saddle, start, tubemag, wear

GRADE = "Junk"
MUZZLE = (0, 11.9, 1.7)
COLORS = ("#5b6f68", "#a8372a", "#c2913d", "#17191c", "#6d6a66")


def build():
    p = start("JunkScattergun2")
    z, tube = 1.7, -0.9
    with p.group("Receiver"):
        receiver(p, 1, [(-11.4, 1.9, -2.2, 2.4), (-10.6, 2.2, -2.6, 2.9), (-3.4, 2.2, -2.6, 2.9), (-2.4, 1.9, -2.2, 2.6)], 0.15)
    wear(p, 1, 60)
    with p.group("Pipe barrel"):
        bore(p, "Detail", -2.8, 11.9, 1.35, 0, z)
        for y in (-1.6, 4.6, 9.7):
            pipe(p, "Accent", y, y + 1.5, [(0, 1.5), (0.1, 1.75), (0.9, 1.75), (1, 1.5), (1, 1.2), (0, 1.2)], 0, z, sides=8)
    with p.group("Tube magazine"):
        tubemag(p, 8.6, tube, r=0.95, cap="Accent")
        clamp(p, 6.6, 1.5, tube - 1.2, z + 0.3, corner=0.3)
    with p.group("Wooden pump"):
        case(p, "Primary", [(0.2, 1.7, tube - 1.6, tube + 1.1), (3.0, 1.9, tube - 1.8, tube + 1.1), (6.0, 1.6, tube - 1.5, tube + 1.0)], corner=0.35)
        for y in (1.2, 2.4, 3.6, 4.8):
            bar(p, "Hardware", 1.82, y, y + 0.4, tube - 0.3, 1.6, 0.3, 0.04)
    with p.group("Tap"):
        p.turned("Accent", (0, -7.0, 2.6), (0, -7.0, 4.2), [(0, 0.7), (0.5, 0.7), (0.55, 0.4), (1, 0.4)], 12)
        p.loop("Primary", [(math.cos(math.tau * i / 24) * 1.35, -7.0 + math.sin(math.tau * i / 24) * 1.35, 4.05) for i in range(24)], 0.3, 8)
        for a in (0, 1):
            p.slab("Primary", frame((0, -7.0, 4.35), (a, 1 - a, 0), (1 - a, -a, 0)), box(-1.3, -0.2, 1.3, 0.2), 0.3, 0.05)
    with p.group("Bearings"):
        bearings(p, -3.2, 0.2, 1.9)
    with p.group("Shells"):
        saddle(p, 2.0, -10.0, 4, -0.4, 1.45, 1)
    return p
