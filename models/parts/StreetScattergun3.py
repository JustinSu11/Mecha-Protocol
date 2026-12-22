"""Two barrels side by side, cut back at the top, with a hinge under the breech."""

from kit.scatter import case, flank, pipe, start

GRADE = "Street"
MUZZLE = (0, 11.9, 0.4)
COLORS = ("#5d4a72", "#c8a24a", "#9aa39f", "#17191c", "#4b5056")


def build():
    p = start("StreetScattergun3", 3, [(-11.9, 3.4, -0.8, 2.2), (-8.4, 4.6, -2.0, 3.6), (-2.0, 4.7, -2.8, 3.8), (1.0, 4.4, -2.4, 3.0)], 0.7, clips=False, hold="fork")
    z = 0.4
    with p.group("Two barrels"):
        for s in (1, -1):
            pipe(p, "Hardware", 0.4, 11.9, [(0, 2.05), (0.6, 1.9), (0.85, 1.65), (0.97, 1.6), (1, 1.45), (1, 1.05), (0.8, 1.15), (0.8, 0.03)], s * 2.3, z, s * 1.75)
    with p.group("Choke sleeves"):
        for s in (1, -1):
            pipe(p, "Primary", 7.6, 11.4, [(0, 2.0), (0.05, 2.3), (0.35, 2.25), (0.4, 1.95), (0.5, 1.95), (0.55, 2.15), (0.95, 1.85), (1, 1.7), (1, 1.5), (0, 1.5)], s * 1.97, z, s * 1.78)
    with p.group("Half jacket"):
        case(p, "Primary", [(0.6, 4.3, z - 2.7, z - 0.4), (5.6, 3.9, z - 2.4, z - 0.4), (7.0, 3.0, z - 2.0, z - 0.6)], corner=0.6)
    with p.group("Top rib"):
        case(p, "Secondary", [(0.2, 0.7, z + 0.6, z + 2.5), (10.8, 0.5, z + 0.6, z + 1.7)], corner=0.3)
    with p.group("Hinge"):
        p.turned("Secondary", (-3.0, 1.0, -2.9), (3.0, 1.0, -2.9), [(0, 0.9), (0.05, 1.15), (0.3, 1.15), (0.33, 0.9), (0.67, 0.9), (0.7, 1.15), (0.95, 1.15), (1, 0.9)], 16)
        p.piston((0, -7.6, -2.6), (0, 0.4, -3.0), 0.8)
    with p.group("Hammers"):
        for s in (1, -1):
            p.slab("Accent", flank(1, s * 1.9 - 0.4, 0, 0), [(-8.4, 2.6), (-6.6, 2.6), (-6.9, 4.0), (-8.8, 4.95), (-9.2, 4.4)], 0.8, 0.12)
    return p
