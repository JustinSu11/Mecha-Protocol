"""Trench Broom: a pump gun with a pierced heat shield, a tube magazine and a choke that narrows the muzzle."""

from kit.kit import box, frame
from kit.scatter import case, pipe, ring
from kit.shotgun import bearings, bore, port, pump, receiver, saddle, shroud, start, wear

GRADE = "Military"
MUZZLE = (0, 11.9, 1.9)
COLORS = ("#59633f", "#a3352a", "#c9a552", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = start("MilitaryScattergun")
    z, tube = 1.9, -0.75
    with p.group("Receiver"):
        receiver(p, 5, [(-11.8, 1.5, -1.8, 2.2), (-9.8, 2.1, -2.8, 3.5), (-3.4, 2.2, -2.8, 3.7), (-1.6, 2.0, -2.4, 3.5)], 0.32)
    wear(p, 5)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.0, 11.95, 1.4, 0, z, 1.12)
        ring(p, "Accent", 10.2, 10.9, 1.45, 1.0, 0, z, less=0.12)
    with p.group("Heat shield"):
        shroud(p, "Primary", -1.2, 6.8, 1.95, z, 5)
        for y in (-1.3, 6.4):
            ring(p, "Hardware", y, y + 0.6, 2.1, 1.2, 0, z, less=0.1)
    with p.group("Tube magazine"):
        pipe(p, "Hardware", -2.0, 9.6, [(0, 1.0), (0.93, 1.0), (0.94, 1.2), (0.99, 1.2), (1, 1.0)], z=tube)
        ring(p, "Hardware", 7.6, 8.5, 1.35, 0.8, 0, tube, less=0.12)
        ring(p, "Hardware", 7.6, 8.5, 1.65, 1.2, 0, z, less=0.12)
        p.slab("Hardware", frame((-0.65, 8.05, (z + tube) / 2), (0, 1, 0), (0, 0, 1)), box(-0.4, -0.8, 0.4, 0.8), 1.3, 0.06)
    with p.group("Pump"):
        pump(p, "Primary", 0.6, 6.0, 1.95, -2.55, 0.35, 8)
        for s in (1, -1):
            p.slab("Detail", frame((s * 1.35 - 0.15, -0.8, tube + 0.2), (0, 1, 0), (0, 0, 1)), box(-1.4, -0.25, 1.6, 0.25), 0.3, 0.04)
    with p.group("Ejection port"):
        port(p, 2.15, -5.6, 2.2, 3.0, 1.2)
    with p.group("Bearings"):
        bearings(p, -3.0, -0.5)
    with p.group("Shells"):
        saddle(p, 2.0, -10.2, 4, -0.7, 1.45, 5)
    return p
