"""Tectonic Leg: two plates of black crust grind past each other down the shin, and the lava between them shows."""

import math

from mathutils import Matrix, Vector

from kit import quadleg
from kit.kit import frame

GRADE = "Cataclysm"
COLORS = ("#2d2b2e", "#5a4a42", "#8a7a6a", "#171619", "#6f6864")
GLOW = "#ff4412"


def build():
    p = quadleg.new("CataclysmQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 9)
    with p.piece("Shin"):
        place = quadleg.shin(p, 9)
        for s in (1, -1):
            face = place(0.66, s) @ Matrix.Translation((0, 0, 0.15))
            # The fault: a jagged line of lava, with a slab of crust on both sides. One slab has slid up.
            fault = [(-0.5, -7.0), (0.5, -4.6), (-0.6, -2.4), (0.7, 0.2), (-0.3, 2.6), (0.8, 5.0), (0.2, 7.4)]
            wide = [(x - 0.95, y) for x, y in fault]
            p.slab("Glow", face, [(x + 0.95, y) for x, y in fault] + wide[::-1], 1.0, 0.05)
            right = [(x + 0.62, y) for x, y in fault]
            p.slab("Secondary", face @ Matrix.Translation((0, 0.5, 0)), right + [(2.5, 6.6), (2.9, 1.0), (2.6, -6.0)], 1.2, 0.25)
            left = [(x - 0.62, y) for x, y in fault]
            p.slab("Primary", face @ Matrix.Translation((0, -0.5, 0)), [(-2.4, -6.2), *left, (-2.7, 6.2), (-2.9, 0.4)], 1.6, 0.25)
        # Broken crust stands up along the ridge.
        for i, t in enumerate((0.34, 0.42, 0.5, 0.58, 0.66, 0.74)):
            root = place(t)
            x = 1.1 if i % 2 else -1.1
            p.turned("Secondary", root @ Vector((x, 0, -0.5)), root @ Vector((x * 1.4, 0.9, 1.7 + 0.5 * (i % 3))), [(0, 1.15), (0.7, 0.95), (1, 0.6)], 6)
    with p.piece("Foot"):
        quadleg.foot(p, 9)
        # The skirt: basalt columns of different heights, and spikes of crust below them.
        for i in range(10):
            a = math.tau * (i + 0.5) / 10
            x, y = 7 + math.cos(a) * 3.2, math.sin(a) * 3.2
            p.turned("Secondary" if i % 3 else "Primary", (x, y, -18.6 - 0.4 * (i % 2)), (x, y, -14.8 + 0.7 * ((i * 7) % 3)), [(0, 0.95), (0.05, 1.08), (0.94, 1.08), (1, 0.9)], 6)
            if i % 2:
                p.horn("Hardware", [(x, y, -18.4), (7 + math.cos(a) * 3.9, math.sin(a) * 3.9, -19.8), (7 + math.cos(a) * 4.1, math.sin(a) * 4.1, -21.4)], [0.75, 0.5, 0.08], 6)
        p.turned("Glow", (7, 0, -14.4), (7, 0, -15.6), [(0, 2.9), (1, 3.0)], 20)
    return p
