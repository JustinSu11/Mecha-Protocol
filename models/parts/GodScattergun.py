"""Thunderclap: a noble over and under gun. Two long barrels with a rib on top end in small flares, over floating white plates."""

from kit.kit import box, frame
from kit.scatter import case, ring
from kit.shotgun import bearings, bore, receiver, rib, saddle, start

GRADE = "God"
MUZZLE = (0, 11.9, 0.9)
COLORS = ("#e9e4d8", "#2f7f86", "#c08a2c", "#22252c", "#8d8a80")
GLOW = "#ffd23a"


def build():
    p = start("GodScattergun")
    top, low = 2.15, -0.5
    with p.group("Receiver"):
        receiver(p, 11, [(-11.8, 1.5, -1.4, 2.4), (-9.6, 2.1, -2.7, 3.4), (-3.4, 2.3, -2.7, 3.7), (-1.4, 2.1, -2.2, 3.5)], 0.35)
    with p.group("Barrels"):
        for z in (top, low):
            bore(p, "Hardware", -2.2, 11.95, 1.15, 0, z, 1.62)
            ring(p, "Accent", 7.9, 8.6, 1.42, 0.9, 0, z, less=0.12)
            ring(p, "Accent", 11.1, 11.8, 1.78, 1.3, 0, z, less=0.12)
    with p.group("Rib"):
        rib(p, "Accent", -1.0, 11.0, top + 1.05, 0.4, 9)
    with p.group("Front"):
        for y0, y1, w in ((-1.0, 0.9, 1.85), (1.3, 3.2, 1.75), (3.6, 5.6, 1.6)):
            case(p, "Primary", [(y0, w, low - 1.5, 1.2), (y1, w - 0.12, low - 1.35, 1.2)], corner=0.5)
        case(p, "Glow", [(-0.8, 1.5, low - 1.2, 1.0), (5.3, 1.3, low - 1.1, 1.0)], corner=0.5)
        case(p, "Accent", [(5.7, 1.6, low - 1.35, 1.25), (6.5, 1.5, low - 1.25, 1.2)], corner=0.5)
    with p.group("Side plates"):
        for s in (1, -1):
            p.slab("Accent", frame((s * 2.42 - 0.15, -6.4, 2.35), (0, 1, 0), (0, 0, 1)), [(-3.6, -0.3), (2.6, -0.5), (3.2, 0.3), (1.6, 0.75), (-3.0, 0.55)], 0.3, 0.05)
    with p.group("Bearings"):
        bearings(p, -3.0, 0.0, 2.1)
    with p.group("Shells"):
        saddle(p, 2.15, -10.0, 4, -0.5, 1.45, 11)
    return p
