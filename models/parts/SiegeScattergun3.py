"""A pump gun behind a small gun shield, with a barrel wrapped in thick rings and a pump like a tank tread."""

from kit.kit import box, frame
from kit.scatter import ring
from kit.shotgun import bearings, bore, clamp, pump, receiver, saddle, start, tubemag, wear

GRADE = "Siege"
MUZZLE = (0, 11.9, 1.8)
COLORS = ("#4d5a66", "#a7793a", "#7c2f28", "#17191c", "#4b5056")
GLOW = "#ffb45a"


def build():
    p = start("SiegeScattergun3")
    z, tube = 1.8, -0.9
    with p.group("Receiver"):
        receiver(p, 6, [(-11.8, 1.8, -2.0, 2.2), (-9.8, 2.3, -3.0, 3.4), (-3.4, 2.4, -3.0, 3.6), (-1.8, 2.2, -2.6, 3.4)], 0.2)
    wear(p, 6)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.2, 11.95, 1.4, 0, z)
        for y in (6.2, 7.8, 9.4, 11.0):
            ring(p, "Accent", y, y + 0.8, 1.8, 1.05, 0, z, less=0.15)
    with p.group("Tube magazine"):
        tubemag(p, 8.4, tube, r=1.05)
    with p.group("Pump"):
        pump(p, "Primary", 0.0, 5.4, 2.1, tube - 2.0, tube + 1.15, 5, 0.2)
        clamp(p, 5.9, 1.5, tube - 1.3, z + 0.5, corner=0.3)
    with p.group("Gun shield"):
        clamp(p, -1.6, 1.9, z - 1.2, z + 1.6, "Hardware", 1.3, 0.3)
        for s in (1, -1):
            p.slab("Primary", frame((0, -1.2, 0), (s, 0, 0), (0, 0.35, 1)), [(1.7, 0.4), (4.3, 1.0), (4.5, 3.0), (3.6, 4.6), (1.7, 4.4)], 0.6 * 1, 0.12)
            p.slab("Glow", frame((0, -0.2 if s < 0 else -0.55, 1.0), (s, 0, 0), (0, 0.35, 1)), box(2.3, 1.2, 3.9, 1.5), 0.2, 0.02)
    with p.group("Bearings"):
        bearings(p, -3.4, -0.4, 2.2)
    with p.group("Shells"):
        saddle(p, 2.2, -10.2, 4, -0.8, 1.4, 6)
    return p
