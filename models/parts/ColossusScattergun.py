"""Rockslide: a wide, flat mouth like the bucket of a digger, on a broad housing."""

from kit.scatter import band, case, duct, start

GRADE = "Colossus"
MUZZLE = (0, 11.9, 0)
COLORS = ("#2f4a3d", "#5d646b", "#b5703c", "#17191c", "#4b5056")
GLOW = "#ff5a1e"


def build():
    p = start("ColossusScattergun", 8, [(-11.9, 4.0, -2.0, 2.0), (-9.8, 4.8, -3.2, 3.2), (-1.0, 5.0, -3.6, 3.6), (1.0, 4.6, -3.0, 3.0)], 0.7, clips=False)
    with p.group("Exhausts"):
        for s in (1, -1):
            for y in (-9.6, -7.0):
                p.turned("Hardware", (s * 2.0, y, 1.0), (s * 3.6, y - 0.7, 4.3), [(0, 1.1), (0.7, 1.1), (0.72, 1.3), (0.94, 1.3), (1, 1.1), (1, 0.8), (0.75, 0.8), (0.75, 0.03)], 16)
    with p.group("Flat mouth"):
        duct(p, "Primary", [(0.8, 3.6, -2.3, 2.3), (4.2, 3.7, -2.4, 2.4), (8.0, 4.6, -3.1, 3.1), (11.8, 5.9, -4.2, 4.2)], 0.6, 3.6)
    with p.group("Lip"):
        for s in (1, -1):
            case(p, "Accent", [(9.4, 4.6, s * 3.9 - 0.45, s * 3.9 + 0.45), (11.6, 5.0, s * 4.4 - 0.45, s * 4.4 + 0.45)], corner=0.4)
    with p.group("Collar"):
        band(p, 1.4, 3.0, 4.2, -2.9, 2.9)
    with p.group("Rams"):
        for s in (1, -1):
            for z in (3.1, -3.1):
                p.piston((s * 2.6, -0.4, z), (s * 3.3, 8.4, z * 1.12), 0.75)
    with p.group("Splitter"):
        case(p, "Hardware", [(7.0, 0.35, -3.0, 3.0), (10.6, 0.25, -3.5, 3.5)], corner=0.3)
    return p
