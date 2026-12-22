"""A pump gun with a flat mouth that spreads to both sides like a duck bill, bolted on with six studs."""

from kit.scatter import duct, ring
from kit.shotgun import bearings, bore, clamp, pump, receiver, saddle, start, tubemag, wear

GRADE = "Salvage"
MUZZLE = (0, 11.9, 1.7)
COLORS = ("#8f8f88", "#c26a2a", "#2f5c6e", "#17191c", "#6d6a66")


def build():
    p = start("SalvageScattergun3")
    z, tube = 1.7, -0.9
    with p.group("Receiver"):
        receiver(p, 2, [(-11.6, 1.5, -1.6, 1.4), (-9.0, 2.1, -2.7, 3.2), (-3.4, 2.2, -2.8, 3.4), (-2.0, 2.0, -2.2, 3.2)], 0.35)
    wear(p, 2, 50)
    with p.group("Barrel"):
        bore(p, "Hardware", -2.4, 8.6, 1.35, 0, z)
        ring(p, "Accent", 7.4, 8.4, 1.75, 1.2, 0, z, less=0.12)
    with p.group("Duck bill"):
        duct(p, "Secondary", [(7.9, 1.6, z - 1.5, z + 1.5), (9.2, 2.2, z - 1.3, z + 1.3), (11.9, 3.7, z - 1.1, z + 1.1)], 0.32, 2.6, 0.45)
        for s in (1, -1):
            for x in (0.6, 1.7, 2.8):
                p.turned("Accent", (s * x, 9.6 + x * 0.6, z + 1.1), (s * x, 9.6 + x * 0.6, z + 1.5), [(0, 0.3), (0.6, 0.3), (1, 0.2)], 6)
    with p.group("Tube magazine"):
        tubemag(p, 7.2, tube, r=0.95)
        clamp(p, 5.9, 1.3, tube - 1.1, z + 0.4, corner=0.4)
    with p.group("Pump"):
        pump(p, "Primary", -0.4, 4.9, 1.85, tube - 1.75, tube + 1.1, 4, 0.3)
    with p.group("Bearings"):
        bearings(p, -3.0, 0.3)
    with p.group("Shells"):
        saddle(p, 1.95, -10.0, 4, -0.8, 1.45, 2)
    return p
