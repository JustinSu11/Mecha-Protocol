"""Rabble Rouser: a drum gun with a pierced heat shield, near black red with pink light in its seams."""

from kit.scatter import barrel, case, pipe, shield, start

GRADE = "Warlord"
MUZZLE = (0, 11.9, 1.5)
COLORS = ("#5e221c", "#4a3a3c", "#a5803f", "#17191c", "#4b5056")
GLOW = "#ff4fa0"


def build():
    p = start("WarlordScattergun", 7, [(-11.7, 3.4, -1.2, 3.2), (-9.8, 4.3, -2.2, 4.8), (-3.0, 4.4, -2.6, 4.8), (0.6, 3.8, -2.2, 4.3)])
    r, z = 2.35, 1.5
    with p.group("Barrel"):
        barrel(p, 11.9, r, z=z)
    with p.group("Collar"):
        pipe(p, "Accent", 0.9, 2.9, [(0, r + 0.9), (0.08, r + 1.05), (0.55, r + 1.05), (0.62, r + 0.7), (0.92, r + 0.6), (1, r + 0.4)], z=z)
    with p.group("Heat shield"):
        shield(p, "Primary", 3.2, 8.2, r + 0.45, z)
    with p.group("Muzzle brake"):
        pipe(p, "Primary", 8.8, 11.5, [(0, 2.8), (0.3, 3.4), (0.48, 3.4), (0.5, 2.95), (0.62, 2.95), (0.64, 3.4), (0.95, 3.4), (1, 3.25), (1, 2.3), (0, 2.3)], z=z, sides=8)
    with p.group("Drum"):
        drum = [(0, 1.8), (0.03, 2.7), (0.08, 3.0), (0.24, 3.0), (0.27, 2.7), (0.33, 2.7), (0.36, 3.0), (0.64, 3.0), (0.67, 2.7), (0.73, 2.7), (0.76, 3.0), (0.92, 3.0), (0.97, 2.7), (1, 1.8)]
        p.turned("Primary", (-4.2, 4.6, -1.95), (4.2, 4.6, -1.95), drum, 28)
        for s in (1, -1):
            p.turned("Accent", (s * 4.0, 4.6, -1.95), (s * 4.5, 4.6, -1.95), [(0, 1.2), (0.7, 1.2), (1, 1.0)], 6)
        case(p, "Hardware", [(0.4, 2.6, -2.6, 0.2), (3.0, 2.2, -2.4, 0.2)])
    return p
