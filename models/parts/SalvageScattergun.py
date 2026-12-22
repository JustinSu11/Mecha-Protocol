"""Hail Mary: one huge bell on a low box, held by two straps, with its shells lying across the roof."""

from kit.kit import box
from kit.scatter import pipe, roof, start

GRADE = "Salvage"
MUZZLE = (0, 11.9, 0.2)
COLORS = ("#a5642f", "#4d5f6e", "#c9c6bd", "#17191c", "#4b5056")


def build():
    p = start("SalvageScattergun", 2, [(-11.9, 3.9, -3.6, 1.2), (-10.9, 4.4, -4.2, 2.4), (-2.0, 4.4, -4.2, 2.6), (0.6, 3.9, -3.6, 2.2)], 0.3, clips=False)
    z = 0.2
    with p.group("Bell"):
        pipe(p, "Primary", 1.0, 11.9, [(0, 2.6), (0.04, 2.9), (0.3, 2.95), (0.55, 3.25), (0.78, 3.85), (0.93, 4.55), (0.96, 4.7), (0.99, 4.7), (1, 4.5), (1, 4.2), (0.8, 3.3), (0.55, 2.4), (0.4, 2.2), (0.4, 0.03)], z=z, sides=32)
    with p.group("Straps"):
        for y in (1.0, 4.4):
            pipe(p, "Accent", y, y + 1.3, [(0, 3.15), (0.12, 3.35), (0.88, 3.35), (1, 3.15)], z=z, sides=32)
    with p.group("Brace rods"):
        for x in (-3.3, 3.3):
            pipe(p, "Hardware", -0.5, 6.6, [(0, 0.55), (0.9, 0.55), (0.91, 0.8), (1, 0.7)], x, -2.4, x * 0.92, 12)
    with p.group("Shells on the roof"):
        for i in range(4):
            y = -9.4 + i * 1.9
            p.turned("Secondary", (-2.4, y, 3.2), (1.0, y, 3.2), [(0, 0.7), (0.05, 0.85), (1, 0.85)], 14)
            p.turned("Accent", (0.95, y, 3.2), (2.4, y, 3.2), [(0, 0.88), (0.7, 0.88), (0.72, 1.0), (0.95, 1.0), (1, 0.9)], 14)
        for x in (-1.5, 0.3):
            p.slab("Hardware", roof(x, 0, 0), box(-10.7, 2.0, -2.4, 4.3, 0.5), 0.5, 0.1)
    return p
