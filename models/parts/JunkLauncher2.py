"""Three old oil drums welded into one barrel. Fat grenades stand in a rack on both sides."""

from kit.bazooka import hoop, loaded, saddle, spine, start, tray, wear
from kit.kit import box, frame
from kit.scatter import pipe

GRADE = "Junk"
MUZZLE = (0, 13.9, 0.8)
COLORS = ("#3f6b78", "#b0452c", "#c2913d", "#17191c", "#6d6a66")


def build():
    p = start("JunkLauncher2", 1)
    z = 0.8
    with p.group("Oil drums"):
        for i, (y0, y1, c) in enumerate(((-13.0, -5.2, "Primary"), (-4.9, 2.9, "Secondary"), (3.2, 11.4, "Primary"))):
            r = 4.0 - i * 0.12
            third = (y1 - y0) / 3
            pipe(p, c, y0, y1, [(0, r - 0.35), (0.02, r), (0.98, r), (1, r - 0.35)] if i < 2 else [(0, r - 0.35), (0.02, r), (1, r), (1, 3.0), (0.3, 3.0), (0.3, 0.03)], z=z)
            for y in (y0 + third - 0.3, y0 + 2 * third - 0.3):
                hoop(p, c, y, y + 0.6, r + 0.3, r - 0.3, z)
            hoop(p, "Hardware", y1 - 0.2, y1 + 0.5, r + 0.25, r - 0.7 if i < 2 else 3.0, z)
    with p.group("Mouth"):
        hoop(p, "Accent", 11.6, 13.9, 4.3, 2.95, z, edge=0.4)
    with p.group("Loaded"):
        loaded(p, 1, 11.0, 2.6, z)
    with p.group("Straps"):
        for y in (-9.6, 7.0):
            for x in (-2.2, 2.2):
                p.slab("Hardware", frame((x - 0.4, y, z), (0, 1, 0), (0, 0, 1)), box(-0.5, 2.6, 0.5, 4.4, 0.1), 0.8, 0.1)
    wear(p, 1)
    with p.group("Bearings"):
        saddle(p, -1.0, z, 4.0, 2.6)
    with p.group("Grenades"):
        tray(p, 1, 5.3, (-10.8, -8.5, -6.2), -1.8, 1.05, 4.6)
        spine(p, -11.8, -5.2, 4.5, -3.6, -2.0, "Hardware")
    with p.group("Bung"):
        p.turned("Accent", (0, -9.0, z + 3.8), (0, -9.0, z + 5.0), [(0, 1.0), (0.6, 1.0), (1, 0.7)], 6)
        pipe(p, "Hardware", -13.95, -12.8, [(0, 2.0), (0.3, 2.6), (1, 2.6)], z=z, sides=8)
    return p
