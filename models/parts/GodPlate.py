"""Aegis: the God plate. A round shield of white and gold, and the face in its middle turns whoever looks at it to stone."""

import math

from kit.armor import at, backing, disc, tube
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part

GRADE = "God"
GLOW = "#ffe39a"
#         white enamel, deep bronze, gold, dark iron, pale gold
COLORS = ("#ece6d6", "#8a6a35", "#cfa24a", "#1e1f22", "#e6cf94")


def build():
    p = Part("GodPlate", (20, 4, 20), seed=76)
    backing(p, 9.2, 3.0)
    with p.group("White shield with a golden rim"):
        p.turned("Primary", at(0, 0, -0.5), at(0, 0, 1.1), [(0, 9.0), (0.3, 9.5), (0.65, 9.5), (0.8, 8.6), (1, 5.6), (1, 1)], 48)
        p.band("Accent", FRONT, disc(9.9, 48), 0, 1.1, 0.0, 1.0)
        for k in range(4):
            scars(p, on(FRONT, 0.92, k, 7.5, 1.4), 0.5, 1.2, 3, "Secondary")
    with p.group("Four corners"):
        for k in range(4):
            c = [(9.8, 5.0), (9.8, 8.0), (8.0, 9.8), (5.0, 9.8), (7.4, 7.4)]
            p.slab("Primary", on(FRONT, -0.6, k), c, 1.3, 0.25, both=True)
    with p.group("Ring of light"):
        p.band("Glow", FRONT, disc(8.35, 48), 0, 0.32, 0.7, 0.3)
    with p.group("Fourteen snakes for hair"):
        for i in range(14):
            a = math.tau * (i + 0.5) / 14
            u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            side = 1 if i % 2 else -1
            path = []
            for t, sway, z in ((3.2, 0, 1.25), (4.4, 0.55, 1.45), (5.6, -0.5, 1.45), (6.6, 0.45, 1.4), (7.4, 0.75, 1.45)):
                path.append((u[0] * t + v[0] * sway * side, u[1] * t + v[1] * sway * side, z))
            tube(p, "Accent", path, [0.62, 0.52, 0.45, 0.4, 0.34], 8)
            x, y, z = path[-1]
            head = [(x, y, z), (x + v[0] * side * 0.35 + u[0] * 0.25, y + v[1] * side * 0.35 + u[1] * 0.25, z + 0.05), (x + v[0] * side * 0.8 + u[0] * 0.2, y + v[1] * side * 0.8 + u[1] * 0.2, z)]
            tube(p, "Accent", head, [0.34, 0.5, 0.12], 8)
    with p.group("Golden face"):
        rings = []
        for z, k in ((0.8, 1.0), (1.25, 1.0), (1.5, 0.9), (1.68, 0.7), (1.74, 0.4)):
            rings.append([(math.cos(t) * 3.1 * k, (math.sin(t) * (3.7 if math.sin(t) > 0 else 4.2)) * k, z) for t in (math.tau * n / 28 for n in range(28))])
        p.loft("Accent", FRONT, rings)
        # The brows run into the nose.
        for s in (1, -1):
            tube(p, "Accent", [(s * 2.2, 0.9, 1.45), (s * 1.3, 1.45, 1.66), (s * 0.45, 1.0, 1.68), (s * 0.12, 0.3, 1.68)], [0.16, 0.26, 0.24, 0.2], 8)
        tube(p, "Accent", [(0, 1.0, 1.68), (0, 0.0, 1.66), (0, -0.85, 1.58)], [0.22, 0.28, 0.36], 8)
        tube(p, "Secondary", [(-1.0, -1.95, 1.58), (-0.4, -1.72, 1.74), (0, -1.82, 1.76), (0.4, -1.72, 1.74), (1.0, -1.95, 1.58)], [0.08, 0.2, 0.16, 0.2, 0.08], 8)
        tube(p, "Secondary", [(-0.9, -2.05, 1.58), (0, -2.35, 1.74), (0.9, -2.05, 1.58)], [0.08, 0.24, 0.08], 8)
    with p.group("Two eyes that glow"):
        for s in (1, -1):
            c = s * 1.28
            p.slab("Glow", on(FRONT, 1.45), [(c - 0.8, 0.4), (c, 0.08), (c + 0.8, 0.4), (c, 0.82)], 0.32, 0.08)
    return p
