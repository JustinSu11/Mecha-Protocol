"""Bucket of Bolts: a sawed-off double barrel, side by side, with two hammers and wire around its wooden front."""

from kit.kit import box, frame
from kit.scatter import case, flank, pipe, ring
from kit.shotgun import bearings, bore, receiver, rib, saddle, start, wear

GRADE = "Junk"
MUZZLE = (0, 11.9, 1.0)
COLORS = ("#8a4a2c", "#a8372a", "#c2913d", "#17191c", "#6d6a66")


def build():
    p = start("JunkScattergun")
    z, x = 1.0, 1.42
    with p.group("Receiver"):
        receiver(p, 1, [(-11.6, 1.7, -1.6, 1.6), (-10.4, 2.3, -2.7, 2.5), (-5.0, 2.7, -3.0, 3.0), (-2.6, 2.9, -2.6, 2.7)])
    wear(p, 1, 60)
    with p.group("Barrels"):
        bore(p, "Hardware", -3.0, 11.95, 1.4, -x, z)
        bore(p, "Detail", -3.0, 11.3, 1.4, x, z)
        for y in (1.2, 9.2):
            for s in (1, -1):
                ring(p, "Accent" if y > 5 else "Hardware", y, y + 0.7, 1.62, 1.1, s * x, z, less=0.1)
    with p.group("Rib"):
        p.slab("Hardware", frame((0, 4.4, z + 1.05), (0, 1, 0), (1, 0, 0)), box(-6.9, -0.42, 6.9, 0.42), 0.55, 0.08)
    with p.group("Wooden front"):
        case(p, "Primary", [(-2.4, 2.5, -2.4, 0.2), (2.0, 2.4, -2.0, 0.3), (6.2, 1.6, -0.9, 0.3)], corner=0.45)
        for i in range(4):
            case(p, "Detail", [(0.6 + i * 0.55, 2.52, -2.32 + i * 0.03, 0.42), (0.95 + i * 0.55, 2.5, -2.28 + i * 0.03, 0.42)], corner=0.45)
    with p.group("Hammers"):
        for s in (1, -1):
            p.slab("Hardware", frame((s * 1.2 - 0.35, -9.0, 2.2), (0, 1, 0), (0, 0, 1)), [(-0.9, 0), (0.7, 0), (0.5, 1.2), (-0.5, 2.1), (-1.5, 2.4), (-1.6, 1.9), (-0.7, 1.4)], 0.7, 0.1)
    with p.group("Hinge"):
        p.turned("Accent", (-3.1, -3.4, -1.9), (3.1, -3.4, -1.9), [(0, 0.7), (0.04, 0.85), (0.96, 0.85), (1, 0.7)], 16)
    with p.group("Bearings"):
        bearings(p, -3.2, 0.4, 2.4)
    with p.group("Shells"):
        saddle(p, 2.45, -9.9, 3, -0.2, 1.5, 1)
    return p
