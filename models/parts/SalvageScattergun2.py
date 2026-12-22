"""Two flared barrels side by side over a row of springs, behind a hinge as thick as a truck axle."""

from kit.scatter import pipe, ring
from kit.shotgun import bearings, bore, clamp, fins, receiver, saddle, start, wear

GRADE = "Salvage"
MUZZLE = (0, 11.9, 1.2)
COLORS = ("#4c6a72", "#b0562c", "#c9b98c", "#17191c", "#6d6a66")


def build():
    p = start("SalvageScattergun2")
    z = 1.2
    with p.group("Receiver"):
        receiver(p, 2, [(-11.6, 1.8, -1.0, 1.8), (-9.4, 2.7, -2.4, 3.0), (-4.4, 3.0, -2.6, 3.2), (-2.6, 2.9, -2.0, 2.9)], 0.45)
    wear(p, 2, 50)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            bore(p, "Hardware", -3.0, 11.95, 1.3, x, z, 1.75)
            ring(p, "Secondary", 7.6, 8.8, 1.55, 1.0, x, z, less=0.15)
            ring(p, "Accent", 11.3, 11.95, 1.9, 1.3, x, z, less=0.12)
        clamp(p, 3.4, 3.2, z - 1.6, z + 1.6, "Primary", 1.6, 0.6)
    with p.group("Springs"):
        for x in (-1.2, 1.2):
            pipe(p, "Hardware", -2.0, 6.8, [(0, 0.5), (1, 0.5)], x, -1.3)
            fins(p, "Accent", -1.4, 5.4, 11, 0.85, x, -1.3, 0.34, 18)
            pipe(p, "Hardware", 5.4, 6.9, [(0, 0.9), (0.9, 0.9), (1, 0.7)], x, -1.3, sides=8)
        clamp(p, 5.8, 1.6, -1.7, 1.0, corner=0.3)
    with p.group("Hinge"):
        p.turned("Accent", (-3.5, -3.2, -2.1), (3.5, -3.2, -2.1), [(0, 0.8), (0.04, 1.0), (0.96, 1.0), (1, 0.8)], 8)
    with p.group("Bearings"):
        bearings(p, -3.2, 0.9, 2.7)
    with p.group("Shells"):
        saddle(p, 2.6, -9.6, 3, -0.2, 1.5, 2)
    return p
