"""Trench Broom: a long barrel with a heavy choke ring and two recoil cylinders, in olive and bone."""

from kit.scatter import barrel, case, pipe, start

GRADE = "Military"
MUZZLE = (0, 11.9, 0.9)
COLORS = ("#59633f", "#8a8d86", "#cfc8ae", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = start("MilitaryScattergun", 5, [(-11.9, 3.0, -2.4, 1.2), (-9.0, 4.0, -3.4, 2.8), (-3.4, 4.4, -3.7, 4.8), (1.6, 3.4, -2.7, 3.7)])
    r, z = 2.05, 0.9
    with p.group("Barrel"):
        barrel(p, 11.9, r, z=z)
    with p.group("Collar"):
        pipe(p, "Accent", 1.9, 3.9, [(0, r + 0.9), (0.08, r + 1.05), (0.55, r + 1.05), (0.62, r + 0.7), (0.92, r + 0.6), (1, r + 0.4)], z=z)
    with p.group("Choke"):
        pipe(p, "Primary", 9.0, 11.97, [(0, r), (0.02, r + 0.7), (0.08, r + 0.9), (0.32, r + 0.9), (0.35, r + 0.55), (0.42, r + 0.55), (0.45, r + 0.9), (0.62, r + 0.9), (0.65, r + 0.55), (0.72, r + 0.55), (0.75, r + 0.9), (0.94, r + 0.9), (1, r + 0.7), (1, r * 0.68), (0.4, r * 0.64), (0.4, 0.03)], z=z)
    with p.group("Recoil cylinders"):
        for s in (1, -1):
            pipe(p, "Hardware", 0.5, 7.6, [(0, 0.85), (0.6, 0.85), (0.62, 0.5), (1, 0.5)], s * 2.0, z - 1.6, sides=14)
        pipe(p, "Accent", 6.9, 7.9, [(0, 2.6), (0.15, 2.8), (0.85, 2.8), (1, 2.6)], z=z)
    with p.group("Guard"):
        case(p, "Primary", [(1.6, 2.9, -4.3, -1.7), (4.0, 2.7, -4.1, -1.7), (6.2, 2.0, -3.0, -1.7)])
    return p
