"""Thunderclap: two flared barrels in white marble and gold, floating around a yellow light."""

from kit.scatter import case, pipe, start

GRADE = "God"
MUZZLE = (0, 11.5, 1.2)
COLORS = ("#dcd8cc", "#5fa79b", "#b48a35", "#17191c", "#4b5056")
GLOW = "#fff050"


def build():
    p = start("GodScattergun", 11, [(-11.8, 3.6, -2.0, 2.2), (-9.4, 4.3, -3.3, 3.9), (-1.4, 4.7, -3.6, 4.4), (1.2, 4.5, -2.4, 3.7)])
    with p.group("Two flared barrels"):
        for s in (1, -1):
            pipe(p, "Hardware", 0.5, 7.2, [(0, 1.85), (1, 1.85)], s * 2.1, 1.2, s * 2.3)
            pipe(p, "Primary", 6.0, 11.55, [(0, 1.8), (0.02, 2.05), (0.35, 2.1), (0.7, 2.35), (0.95, 2.75), (0.97, 2.85), (1, 2.8), (1, 2.45), (0.6, 1.8), (0.3, 1.6), (0.3, 0.03)], s * 2.25, 1.2, s * 2.95)
    with p.group("Collar"):
        case(p, "Accent", [(1.6, 4.75, -1.5, 3.9), (3.4, 4.6, -1.4, 3.8)])
    with p.group("Guard"):
        case(p, "Primary", [(1.4, 3.6, -4.2, -0.8), (4.4, 3.4, -4.0, -0.8), (8.4, 2.4, -2.8, -0.8)])
    return p
