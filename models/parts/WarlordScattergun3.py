"""The whole back is one big cylinder of shells, and one thin barrel and its gas tube reach far out of it."""

from kit.scatter import case, pipe, ring
from kit.shotgun import bar, bearings, bore, clamp, cylinder, receiver, start, wear

GRADE = "Warlord"
MUZZLE = (0, 11.9, 1.6)
COLORS = ("#2b2f45", "#c98f2e", "#8f8a7a", "#17191c", "#4b5056")
GLOW = "#5a5cff"


def build():
    p = start("WarlordScattergun3")
    z = 1.6
    with p.group("Cylinder"):
        cylinder(p, -10.6, -4.2, 0.0, 4.4, 9, 7, size=1.1)
    with p.group("Frame"):
        case(p, "Hardware", [(-11.8, 1.6, -2.2, 3.0), (-10.4, 2.0, -3.0, 4.5)], corner=0.4)
        receiver(p, 7, [(-11.0, 1.2, 4.0, 4.9), (-3.6, 1.4, 3.8, 5.0), (0.0, 1.2, 3.0, 4.4)], 0.3)
        case(p, "Hardware", [(-4.0, 1.9, -2.8, 4.4), (-1.6, 1.8, -2.0, 4.2)], corner=0.4)
        case(p, "Primary", [(-1.9, 2.0, -2.0, 3.9), (0.4, 1.8, -1.6, 3.6)], corner=0.5)
    wear(p, 7)
    with p.group("Barrel"):
        bore(p, "Hardware", -1.0, 11.95, 1.25, 0, z)
        for y in (3.0, 5.4):
            ring(p, "Primary", y, y + 1.3, 1.75, 1.0, 0, z, 8, 0.2)
        pipe(p, "Primary", 8.6, 11.2, [(0, 1.5), (0.1, 1.7), (0.9, 1.7), (1, 1.5), (1, 1.0), (0, 1.0)], 0, z, sides=8)
        for y in (9.2, 10.2):
            bar(p, "Glow", 1.68, y, y + 0.45, z, 0.9, 0.2, 0.02)
    with p.group("Gas tube"):
        pipe(p, "Hardware", -1.0, 8.2, [(0, 0.7), (0.9, 0.7), (0.92, 0.95), (1, 0.8)], 0, z - 2.2)
        clamp(p, 5.4, 0.9, z - 2.9, z + 0.4, "Accent", 1.3, 0.4)
    with p.group("Bearings"):
        bearings(p, -1.4, 0.9, 1.8)
    return p
