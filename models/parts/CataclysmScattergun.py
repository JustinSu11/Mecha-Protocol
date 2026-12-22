"""Shrapnel Storm: a revolver shotgun. A cylinder of eight shells turns behind one long barrel with fins."""

from kit.scatter import case, pipe, ring
from kit.shotgun import bar, bearings, bore, clamp, cylinder, fins, receiver, start, wear

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 2.4)
COLORS = ("#24474a", "#a8482f", "#c79a4a", "#17191c", "#4b5056")
GLOW = "#5fe6ff"


def build():
    p = start("CataclysmScattergun")
    z, axis = 2.4, 0.0
    with p.group("Barrel"):
        bore(p, "Hardware", -3.0, 11.95, 1.25, 0, z)
        fins(p, "Primary", 0.2, 6.2, 8, 1.85, 0, z, 0.4)
        ring(p, "Accent", 10.6, 11.6, 1.55, 1.0, 0, z, less=0.12)
    with p.group("Cylinder"):
        cylinder(p, -8.6, -3.6, axis, 3.7, 8, 9, size=1.02)
    with p.group("Frame"):
        receiver(p, 9, [(-11.8, 1.5, -1.8, 2.8), (-10.4, 2.0, -3.2, 4.4), (-9.2, 2.0, -3.4, 4.8), (-8.8, 1.9, -3.2, 4.8)], 0.35)
        case(p, "Primary", [(-9.6, 1.1, 3.7, 4.9), (-0.6, 1.1, 3.6, 4.8)], corner=0.4)
        case(p, "Hardware", [(-3.3, 1.9, -4.4, 4.0), (-1.8, 1.8, -3.4, 4.0)], corner=0.4)
        case(p, "Hardware", [(-10.6, 1.0, -4.8, -3.7), (-1.9, 1.0, -4.8, -3.7)], corner=0.3)
        bar(p, "Glow", 1.1, -8.4, -1.6, 4.3, 0.3, 0.2, 0.02)
    wear(p, 9)
    with p.group("Ejector rod"):
        pipe(p, "Hardware", -2.0, 7.4, [(0, 0.75), (0.9, 0.75), (0.92, 1.0), (1, 0.8)], 0, z - 2.4)
        clamp(p, 5.4, 0.95, z - 3.2, z + 0.4, "Accent", 1.0, 0.4)
    with p.group("Bearings"):
        bearings(p, -1.4, 0.8, 1.8)
    return p
