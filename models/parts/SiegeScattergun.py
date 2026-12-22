"""Grapeshot: a stubby siege gun. Its barrel steps down in rings, and two thick recoil tubes sit on its shoulders."""

from kit.kit import box
from kit.scatter import case, flank, pipe, start

GRADE = "Siege"
MUZZLE = (0, 11.9, -0.3)
COLORS = ("#56636f", "#6a5646", "#9a3328", "#17191c", "#4b5056")
GLOW = "#ffb445"


def build():
    p = start("SiegeScattergun", 6, [(-11.9, 3.6, -4.0, 0.6), (-8.6, 4.4, -4.7, 3.0), (-2.4, 4.7, -4.7, 4.6), (1.0, 4.7, -4.4, 3.4)], 0.35, clips=False)
    z = -0.3
    with p.group("Long shells"):
        for s in (1, -1):
            for z in (-2.3, 0.0):
                pipe(p, "Secondary", -11.0, -6.8, [(0, 0.85), (0.04, 1.0), (1, 1.0)], s * 4.6, z, sides=16)
                pipe(p, "Accent", -11.6, -10.4, [(0, 0.95), (0.1, 1.15), (0.8, 1.15), (0.85, 1.05), (1, 1.05)], s * 4.6, z, sides=16)
            p.slab("Hardware", flank(s, 4.0, -8.4, -1.15), box(-0.5, -2.7, 0.5, 2.7, 0.3), 1.95, 0.12)
            p.slab("Glow", flank(s, 5.75, -8.4, -1.15), box(-0.15, -2.0, 0.15, 2.0), 0.24, 0.03)
    with p.group("Stepped barrel"):
        pipe(p, "Primary", 1.0, 11.9, [(0, 3.9), (0.03, 4.1), (0.24, 4.1), (0.27, 3.75), (0.3, 3.55), (0.52, 3.45), (0.55, 3.2), (0.86, 3.05), (0.87, 3.4), (0.9, 3.6), (0.98, 3.6), (1, 3.4), (1, 2.35), (0.8, 2.25), (0.8, 0.03)], z=z, sides=32)
    with p.group("Rings"):
        for y, r in ((3.9, 3.8), (6.8, 3.5)):
            pipe(p, "Accent", y, y + 0.9, [(0, r), (0.2, r + 0.25), (0.8, r + 0.25), (1, r)], z=z, sides=32)
    with p.group("Recoil tubes"):
        for s in (1, -1):
            pipe(p, "Hardware", -1.0, 6.4, [(0, 1.05), (0.72, 1.05), (0.74, 0.65), (0.9, 0.65), (0.91, 1.0), (1, 0.85)], s * 2.7, 3.5, sides=16)
            pipe(p, "Secondary", 0.9, 3.4, [(0, 1.2), (0.06, 1.35), (0.94, 1.35), (1, 1.2)], s * 2.7, 3.5, sides=16)
    with p.group("Bracket"):
        case(p, "Hardware", [(5.4, 3.3, 1.8, 4.3), (6.3, 3.3, 1.8, 4.3)])
    return p
