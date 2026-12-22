"""Bucket of Bolts: a pump shotgun with a pierced heat shield, in rust and mismatched blue."""

from kit.scatter import barrel, forend, pipe, shield, start

GRADE = "Junk"
MUZZLE = (0, 11.9, 1.2)
COLORS = ("#8a4a2b", "#3f5f70", "#c79a35", "#17191c", "#4b5056")


def build():
    p = start("JunkScattergun", 1, [(-11.9, 3.5, -2.9, 3.0), (-10.7, 4.2, -3.6, 4.0), (-1.6, 4.4, -3.8, 4.7), (0.9, 3.7, -3.2, 4.1)])
    r, z = 2.45, 1.2
    with p.group("Barrel"):
        barrel(p, 11.9, r, z=z)
    with p.group("Collar"):
        pipe(p, "Accent", 1.2, 3.2, [(0, r + 0.9), (0.08, r + 1.05), (0.55, r + 1.05), (0.62, r + 0.7), (0.92, r + 0.6), (1, r + 0.4)], z=z)
    with p.group("Heat shield"):
        shield(p, "Secondary", 3.3, 9.0, r + 0.45, z)
    with p.group("Magazine tube"):
        pipe(p, "Hardware", 0.4, 10.6, [(0, 1.45), (1, 1.45)], z=-2.75)
        pipe(p, "Accent", 10.0, 11.3, [(0, 1.6), (0.1, 1.7), (0.6, 1.7), (0.7, 1.45), (0.95, 1.4), (1, 1.2)], z=-2.75)
    with p.group("Pump"):
        forend(p, "Primary", 2.6, 8.6, 2.75, -4.85, -1.0, 4)
    return p
