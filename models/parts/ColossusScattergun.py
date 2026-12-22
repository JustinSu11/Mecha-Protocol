"""Rockslide: four barrels in one wide row, joined by a heavy comb that opens toward the front."""

from kit.kit import frame
from kit.scatter import ring
from kit.shotgun import bore, clamp, receiver, roofshells, start, wear

GRADE = "Colossus"
MUZZLE = (0, 11.9, 0.8)
COLORS = ("#2f4a3d", "#b5703c", "#5d646b", "#17191c", "#4b5056")
GLOW = "#ff5a1e"


def build():
    p = start("ColossusScattergun")
    z, xs = 0.8, (-3.3, -1.1, 1.1, 3.3)
    with p.group("Receiver"):
        receiver(p, 8, [(-11.8, 2.4, -1.4, 2.0), (-9.6, 3.6, -2.2, 3.0), (-3.6, 4.3, -2.2, 3.2), (-2.0, 4.4, -1.6, 2.8)], 0.5)
    wear(p, 8)
    with p.group("Four barrels"):
        for x in xs:
            bore(p, "Hardware", -2.6, 11.95 - abs(x) * 0.45, 0.98, x, z, 1.24)
            ring(p, "Accent", 11.1 - abs(x) * 0.45, 11.8 - abs(x) * 0.45, 1.36, 0.95, x, z, less=0.1)
    with p.group("Comb"):
        for y, t in ((-1.4, 1.6), (2.0, 1.2), (4.6, 1.0)):
            clamp(p, y, 4.75, z - 1.4, z + 1.4, "Primary", t, 0.6)
        for x in (-2.2, 0, 2.2):
            p.slab("Primary", frame((x - 0.25, 0, z + 1.0), (0, 1, 0), (0, 0, 1)), [(-1.0, 0), (6.0, 0), (4.6, 1.0), (-0.6, 1.4)], 0.5, 0.08)
    with p.group("Shells on the roof"):
        roofshells(p, -9.6, 4, 3.5, long=4.6, r=0.66)
    with p.group("Bearings"):
        for s in (1, -1):
            p.turned("Hardware", (s * 4.0, -3.6, 0.6), (s * 5.8, -3.6, 0.6), [(0, 1.6), (0.3, 1.6), (0.35, 2.15), (0.9, 2.15), (1, 1.95)], 28)
            p.turned("Accent", (s * 5.7, -3.6, 0.6), (s * 6, -3.6, 0.6), [(0, 1.15), (0.6, 1.15), (1, 0.95)], 6)
    return p
