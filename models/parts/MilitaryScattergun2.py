"""Two tube magazines lie side by side under one long barrel, behind a low wedge of a body."""

from kit.shotgun import bearings, choke, clamp, port, pump, receiver, rib, saddle, start, tubemag, wear

GRADE = "Military"
MUZZLE = (0, 11.9, 1.6)
COLORS = ("#7a7050", "#a3352a", "#c7c2ad", "#17191c", "#4b5056")
GLOW = "#c8ff8a"


def build():
    p = start("MilitaryScattergun2")
    z, tube = 1.6, -0.9
    with p.group("Receiver"):
        receiver(p, 5, [(-11.8, 2.0, -2.0, 0.2), (-7.0, 2.4, -2.4, 2.9), (-2.8, 2.5, -2.4, 3.6), (-1.2, 2.2, -2.0, 3.2)], 0.3)
    wear(p, 5)
    with p.group("Barrel"):
        choke(p, "Hardware", -2.0, 11.95, 1.3, 0, z, "Accent")
        rib(p, "Hardware", -0.8, 6.6, z + 1.2, 0.3, 7, 0.4)
    with p.group("Two tubes"):
        for x in (-1.1, 1.1):
            tubemag(p, 8.8, tube, x, 0.95, cap="Accent")
        clamp(p, 6.2, 2.1, tube - 1.1, z + 0.6, "Primary", 1.0, 0.6)
    with p.group("Pump"):
        pump(p, "Primary", 0.0, 5.6, 2.5, tube - 1.6, tube + 1.2, 6, 0.4)
    with p.group("Ejection port"):
        port(p, 2.4, -4.8, 1.8, 2.8, 1.1)
    with p.group("Bearings"):
        bearings(p, -2.2, -0.2, 2.2)
    with p.group("Shells"):
        saddle(p, 2.1, -10.0, 4, -0.9, 1.45, 5)
    return p
