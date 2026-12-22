"""A drum stands between two stacked barrels, behind a plated brow."""

from kit.scatter import barrel, case, drum, ring, start

GRADE = "Warlord"
MUZZLE = (0, 11.9, 2.4)
COLORS = ("#6b2f1c", "#b7a68c", "#8f7a3a", "#17191c", "#4b5056")
GLOW = "#ff782d"


def build():
    p = start("WarlordScattergun2", 7, [(-11.9, 2.4, -3.6, 2.6), (-9.6, 3.6, -4.4, 4.0), (-3.0, 4.0, -4.6, 4.7), (-0.6, 3.6, -4.0, 4.4)], 0.3, clips=False, hold="fork")
    with p.group("Two barrels"):
        for z in (2.4, -2.4):
            barrel(p, 11.9, 1.75, z=z)
            ring(p, "Primary", 8.4, 10.8, 2.45, 1.7, 0, z, 8, 0.3)
            ring(p, "Accent", 11.0, 11.6, 2.15, 1.7, 0, z, 8, 0.2)
    with p.group("Drum"):
        drum(p, "Secondary", (-3.9, 3.9, 0), (3.9, 3.9, 0), 3.1)
    with p.group("Brow"):
        case(p, "Primary", [(-0.8, 3.9, 3.3, 4.9), (4.6, 3.2, 3.6, 4.95), (7.6, 2.0, 3.8, 4.7)], corner=0.5)
        case(p, "Primary", [(-0.8, 3.9, -4.9, -3.3), (4.6, 3.2, -4.95, -3.6), (7.6, 2.0, -4.7, -3.8)], corner=0.5)
    with p.group("Seams of light"):
        for s in (1, -1):
            p.turned("Glow", (s * 3.1, 3.9, 0), (s * 3.5, 3.9, 0), [(0, 2.95), (0, 3.2), (1, 3.2), (1, 2.95)], 28)
    return p
