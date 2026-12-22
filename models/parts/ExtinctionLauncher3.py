"""One wide black barrel with a pale open mouth, between two long scythe blades that reach past it."""

from kit.bazooka import grenade, hoop, loaded, saddle, start
from kit.kit import box, frame
from kit.scatter import flank, pipe

GRADE = "Extinction"
MUZZLE = (0, 13.9, 0)
COLORS = ("#2e3a36", "#b9c4b0", "#5a6660", "#17191c", "#4b5056")
GLOW = "#46e678"


def build():
    p = start("ExtinctionLauncher3", 10)
    with p.group("Barrel"):
        pipe(p, "Hardware", -9.6, 12.4, [(0, 2.6), (0.1, 3.0), (0.5, 3.2), (0.62, 3.9), (1, 4.2), (1, 3.6), (0.66, 3.4), (0.66, 0.03)], z=0)
        for y0, y1, r in ((-9.4, -6.8, 3.6), (-6.2, -3.8, 3.7), (0.9, 3.5, 4.0), (4.3, 6.9, 4.4), (7.7, 9.9, 4.7)):
            hoop(p, "Primary", y0, y1, r, 2.9, sides=8, edge=0.4)
        for y, r in ((-6.85, 3.2), (3.45, 3.45), (6.85, 4.05)):
            hoop(p, "Glow", y, y + 0.9, r, 2.9, edge=0.05)
    with p.group("Mouth"):
        hoop(p, "Secondary", 10.6, 12.9, 5.0, 3.5, sides=8, edge=0.45)
        hoop(p, "Glow", 8.6, 9.2, 3.62, 3.2, edge=0.05)
        loaded(p, 10, 10.4, 2.7, 0, 5.2)
    with p.group("Scythes"):
        for s in (1, -1):
            for w, c, d in ((1.1, "Primary", 0.0), (0.5, "Secondary", 0.45)):
                outline = [(-13.6, 2.2), (-10.0, 4.7), (-3.0, 5.7), (4.0, 6.6), (9.0, 6.75), (13.7, 6.2), (11.2, 5.5 - d), (8.0, 5.3 - d), (3.0, 5.0 - d), (-3.0, 4.3 - d), (-9.0, 3.2 - d)]
                p.slab(c, frame((-w / 2 * s, 0, 0), (0, 1, 0), (0, 0, s)), outline, w, 0.2 if w > 1 else 0.1)
            for y in (-7.6, 5.6):
                p.turned("Hardware", (0, y, s * 2.8), (0, y, s * 5.0), [(0, 1.0), (1, 0.8)], 10)
    with p.group("Back"):
        pipe(p, "Primary", -13.6, -9.2, [(0, 1.8), (0.1, 2.6), (0.7, 3.4), (1, 3.2)], z=0, sides=8)
        pipe(p, "Glow", -13.95, -13.2, [(0, 1.2), (1, 1.6)], z=0, sides=8)
    with p.group("Bearings"):
        saddle(p, -1.4, 0, 3.1, 2.8)
    with p.group("Grenades"):
        for s in (1, -1):
            for h in (1.45, -1.45):
                grenade(p, (s * 5.2, -12.0, h), (s * 5.2, -5.0, h), 1.3, 10)
            for y in (-10.6, -7.6):
                p.slab("Hardware", flank(s, 2.4, y, 0), box(-0.45, -2.2, 0.45, 2.2, 0.2), 2.6, 0.1)
    return p
