"""Bone Rain: a heavy barrel over two shell tubes, under long bone plates that float like a rib cage."""

from kit.scatter import pipe, ring
from kit.shotgun import bearings, bore, clamp, receiver, saddle, start, tubemag

GRADE = "Extinction"
MUZZLE = (0, 11.9, 1.2)
COLORS = ("#c9bc9c", "#8a3a22", "#9a7430", "#17191c", "#4b5056")
GLOW = "#d28214"


def build():
    p = start("ExtinctionScattergun")
    z, tube = 1.2, -1.4
    with p.group("Receiver"):
        receiver(p, 10, [(-11.8, 1.6, -1.6, 2.0), (-9.4, 2.3, -2.6, 3.2), (-3.4, 2.4, -2.6, 3.4), (-1.6, 2.2, -2.0, 3.0)], 0.55)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.0, 11.95, 1.4, 0, z)
        ring(p, "Accent", 10.8, 11.6, 1.65, 1.1, 0, z, less=0.12)
        for y in (0.2, 1.95, 3.7, 5.45):
            pipe(p, "Glow", y, y + 0.5, [(0, 1.5), (1, 1.5)], 0, z)
    with p.group("Two tubes"):
        for x in (-1.05, 1.05):
            tubemag(p, 7.6, tube, x, 0.85, cap="Accent")
        clamp(p, 5.6, 1.9, tube - 0.9, z + 0.8, "Accent", 0.9, 0.5)
    with p.group("Ribs"):
        for y in (-0.4, 4.6):
            p.turned("Accent", (0, y, z + 1.2), (0, y, z + 3.0), [(0, 0.5), (1, 0.4)], 12)
        for i in range(5):
            y = -0.6 + i * 1.75
            r = 2.5 - i * 0.12
            for s in (1, -1):
                p.horn("Primary", [(s * 0.35, y - 0.9, z + r + 0.7), (s * r * 0.8, y - 0.3, z + r * 0.8), (s * r * 1.08, y + 0.5, z - 0.2), (s * r * 0.95, y + 1.3, z - 1.5)], [0.5, 0.55, 0.42, 0.12], 6, 0.6, wide=(0, 1, 0))
        p.horn("Primary", [(0, -2.0, z + 3.0), (0, 2.6, z + 3.2), (0, 7.4, z + 2.5), (0, 9.6, z + 1.8)], [0.6, 0.6, 0.45, 0.12], 6)
    with p.group("Bearings"):
        bearings(p, -3.2, 0.2, 2.2)
    with p.group("Shells"):
        saddle(p, 2.2, -10.0, 4, -0.4, 1.4, 10)
    return p
