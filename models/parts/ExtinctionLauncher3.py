"""One huge pointed round sits in the end of a long tube, under a blade that runs over the whole gun."""

from kit.bazooka import around, fin, grenade, hoop, saddle, start, tube
from kit.kit import box, frame
from kit.scatter import flank, pipe

GRADE = "Extinction"
MUZZLE = (0, 13.9, -1.0)
COLORS = ("#2e3a36", "#b9c4b0", "#5a6660", "#17191c", "#4b5056")
GLOW = "#46e678"


def build():
    p = start("ExtinctionLauncher3", 10)
    z = -1.0
    with p.group("Tube"):
        tube(p, "Hardware", -11.0, 7.0, 2.6, z, hole=2.1, deep=3)
        for y0, y1 in ((-10.4, -7.4), (-6.9, -4.2), (0.8, 3.4), (3.9, 6.4)):
            hoop(p, "Primary", y0, y1, 3.3, 2.5, z, sides=8, edge=0.4)
        for y in (-7.45, 3.35):
            hoop(p, "Glow", y, y + 0.6, 2.95, 2.3, z, edge=0.05)
        pipe(p, "Primary", -13.95, -10.4, [(0, 3.8), (0.08, 4.0), (0.7, 2.9), (1, 2.8), (1, 2.0), (0.6, 2.0), (0.1, 3.2), (0, 3.4)], z=z, sides=8)
        pipe(p, "Glow", -12.0, -10.8, [(0, 0.03), (0, 2.2), (1, 2.2)], z=z)
    with p.group("Huge round"):
        pipe(p, "Accent", 6.2, 9.0, [(0, 2.0), (0.5, 2.2), (1, 3.5)], z=z)
        pipe(p, "Glow", 8.6, 9.4, [(0, 3.6), (1, 3.7)], z=z)
        pipe(p, "Secondary", 9.2, 13.95, [(0, 3.7), (0.1, 4.1), (0.3, 4.0), (0.6, 2.9), (0.85, 1.4), (1, 0.4)], z=z)
        for c, s in around(4, 45):
            fin(p, "Primary", c, s, 9.2, z, 3.3, [(-2.4, -0.6), (1.6, 0.0), (0.6, 1.3), (-1.8, 1.9), (-2.8, 1.0)], 0.5)
    with p.group("Blade"):
        p.slab("Primary", frame((-0.6, 0, z), (0, 1, 0), (0, 0, 1)), [(-13.0, 3.6), (-9.0, 5.4), (-1.0, 6.6), (6.0, 7.2), (12.6, 6.0), (9.0, 5.8), (4.0, 4.9), (-3.0, 4.6), (-9.0, 3.4)], 1.2, 0.25)
        for y in (-8.0, 2.0):
            p.turned("Hardware", (0, y, z + 2.6), (0, y, z + 5.2), [(0, 1.0), (1, 0.7)], 10)
    with p.group("Bearings"):
        saddle(p, -1.8, z, 2.7, 3.2)
    with p.group("Grenades"):
        for s in (1, -1):
            grenade(p, (s * 4.5, -12.4, z + 0.9), (s * 4.5, -5.2, z + 0.9), 1.3, 10)
            p.slab("Hardware", flank(s, 2.6, -9.0, z + 0.9), box(-0.5, -0.8, 0.5, 0.8, 0.2), 1.4, 0.1)
    return p
