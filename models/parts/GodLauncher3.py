"""Six grenades float in a ring around the barrel, and layered feathers of armor open behind the mouth."""

from kit.bazooka import around, grenade, hoop, loaded, saddle, start
from kit.scatter import pipe

GRADE = "God"
MUZZLE = (0, 13.9, 0)
COLORS = ("#efe6d6", "#b06a4a", "#c9a13a", "#22252c", "#8d8a80")
GLOW = "#fff0d2"


def build():
    p = start("GodLauncher3", 11)
    with p.group("Barrel"):
        pipe(p, "Hardware", -10.0, 13.4, [(0, 2.8), (0.6, 2.8), (0.7, 3.4), (1, 3.8), (1, 3.2), (0.6, 2.4), (0.6, 0.03)], z=0)
        for y in (-7.2, -4.6):
            hoop(p, "Glow", y, y + 0.6, 3.0, 2.4, edge=0.05)
        loaded(p, 11, 12.4, 2.5)
    with p.group("Mouth"):
        hoop(p, "Primary", 11.0, 13.95, 4.9, 3.3, edge=0.6)
        hoop(p, "Accent", 10.2, 11.2, 4.4, 3.2, edge=0.25)
        hoop(p, "Accent", 13.3, 14.0, 4.0, 3.2, edge=0.2)
    with p.group("Feathers"):
        for row, (y, r, long) in enumerate(((9.6, 3.6, 5.4), (6.8, 3.4, 4.8))):
            for c, s in around(8, row * 22.5):
                path = [(c * (r + o), y - long * t, s * (r + o)) for t, o in ((0, 0.1), (0.35, 0.9), (0.7, 1.9), (1, 3.1 - row * 0.4))]
                p.bent("Primary" if row == 0 else "Secondary", path, [1.6, 2.1, 1.7, 0.3], 0.35, (-s, 0, c), 0.08)
    with p.group("Ring of grenades"):
        for c, s in around(6, 0 + 30):
            grenade(p, (c * 4.9, -11.6, s * 4.9), (c * 4.9, -4.0, s * 4.9), 1.5, 11, 24)
        for y in (-13.0, -3.6):
            hoop(p, "Accent", y, y + 0.7, 5.6, 4.6, edge=0.2)
            for c, s in around(6, 0):
                p.turned("Accent", (c * 1.6, y + 0.35, s * 1.6), (c * 4.8, y + 0.35, s * 4.8), [(0, 0.45), (1, 0.3)], 10)
    with p.group("Back"):
        pipe(p, "Primary", -13.6, -9.4, [(0, 1.8), (0.2, 2.8), (0.8, 3.2), (1, 2.8)], z=0)
        pipe(p, "Accent", -13.95, -13.2, [(0, 0.9), (0.4, 1.3), (1, 1.3)], z=0, sides=6)
    with p.group("Bearings"):
        saddle(p, -0.8, 0, 3.0, 2.8)
    return p
