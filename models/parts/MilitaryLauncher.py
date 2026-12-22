"""Grenadier: a sloped turret with a long stepped barrel, a heavy muzzle brake and a box magazine that leans back on top."""

from kit.kit import box, frame
from kit.scatter import case, flank, pipe
from kit.splash import grenade, jacket, recoil, start, tube, wear, yoke

GRADE = "Military"
MUZZLE = (0, 13.9, -1.2)
COLORS = ("#59633f", "#8a8d86", "#c9a552", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = start("MilitaryLauncher", 5)
    z = -1.2
    with p.group("Turret"):
        jacket(p, 5, [(-13.6, 3.0, z - 2.4, z + 2.4), (-10.6, 4.5, z - 4.4, z + 3.9), (-1.0, 4.7, z - 4.6, z + 4.1), (4.4, 3.1, z - 3.0, z + 2.9)], 0.34)
    wear(p, 5)
    with p.group("Barrel"):
        tube(p, "Hardware", 2.0, 13.9, 2.35, 1.85, z, deep=6.0)
        pipe(p, "Primary", 3.8, 8.0, [(0, 2.9), (0.9, 2.9), (1, 2.6)], z=z, sides=8)
        pipe(p, "Accent", 8.2, 9.0, [(0, 2.6), (0.2, 2.8), (0.8, 2.8), (1, 2.6)], z=z, sides=28)
    with p.group("Muzzle brake"):
        for y0, y1 in ((9.9, 11.1), (11.7, 12.6), (13.1, 13.95)):
            pipe(p, "Secondary", y0, y1, [(0, 3.2), (0.15, 3.6), (0.85, 3.6), (1, 3.3), (1, 2.2), (0, 2.2)], z=z, sides=8)
        for s in (1, -1):
            p.slab("Secondary", frame((0, 11.9, z + s * 2.75), (0, 1, 0), (0, 0, 1)), box(-1.9, -0.45, 1.9, 0.45, 0.1), 2.6, 0.08)
    with p.group("Recoil cylinders"):
        for s in (1, -1):
            recoil(p, s * 2.3, z + 2.9, 1.0, 8.6, 0.72)
    with p.group("Bearings"):
        yoke(p, 4.4, z, -2.4)
    with p.group("Magazine"):
        side = frame((-2.3, 0, z), (0, 1, 0), (0, 0, 1))
        p.slab("Primary", side, [(-8.8, 3.4), (-3.2, 3.4), (-4.4, 7.4), (-10.0, 7.4)], 4.6, 0.3)
        p.slab("Hardware", frame((-2.55, 0, z), (0, 1, 0), (0, 0, 1)), [(-9.2, 4.6), (-3.4, 4.6), (-3.7, 5.5), (-9.5, 5.5)], 5.1, 0.12)
        for x in (-1.1, 1.1):
            grenade(p, (x, -9.6, z + 7.1), (x, -4.6, z + 7.1), 1.0, 5)
    with p.group("Side plates"):
        for s in (1, -1):
            p.slab("Secondary", flank(s, 4.4, -8.4, z - 0.4), [(s * y, u) for y, u in ((-1.9, -2.4), (2.0, -2.4), (2.4, 1.0), (1.4, 2.6), (-1.6, 2.6))[::s]], 0.7, 0.15)
            p.slab("Glow", flank(s, 5.0, -8.3, z + 1.2), box(-1.2, -0.18, 1.2, 0.18), 0.3, 0.03)
    with p.group("Back vents"):
        for i in range(3):
            case(p, "Hardware", [(-13.95, 2.2, z - 1.7 + i * 1.3, z - 0.9 + i * 1.3), (-12.6, 2.2, z - 1.7 + i * 1.3, z - 0.9 + i * 1.3)], corner=0.2)
    return p
