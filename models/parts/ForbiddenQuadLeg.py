"""Fifth Horseman: the barding of a dead warhorse. Black plates drift off a sick white core, over a hoof with a burning shoe."""

import math

from mathutils import Vector

from kit import quadleg
from kit.shell import FLAT, shell

GRADE = "Forbidden"
COLORS = ("#25222a", "#cfc6ae", "#6e1f2c", "#121115", "#9a917d")
GLOW = "#e4ffd2"


def build():
    p = quadleg.new("ForbiddenQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 12)
    with p.piece("Shin"):
        place = quadleg.shin(p, 12, points=[q + Vector((-0.3, 0, -0.4)) for q in quadleg.SHIN])
        for s in (1, -1):
            # The scythe: a long thin blade that sweeps from the knee down the side and out past the shin.
            p.horn("Secondary", [(-5.4, s * 3.0, 20.2), (1.0, s * 5.0, 15.4), (5.6, s * 5.2, 7.0), (5.8, s * 5.6, -2.0), (3.8, s * 6.2, -8.6)], [0.35, 1.5, 1.35, 0.8, 0.06], 8, 0.3)
            # Ribs of the barding, held by the red strap.
            for t in (0.52, 0.6, 0.8):
                shell(p, "Accent", [place(t, s) @ Vector((s * 2.0, 0.6, 0.6)), place(t, s) @ Vector((0, 0, 1.2)), place(t, s) @ Vector((s * -1.8, -0.8, 0.6))], [(0.3, 0.25), (0.5, 0.4), (0.12, 0.1)], (0, s, 0), side=(0, 0, 1))
        # The mane: thin blades that stand up along the ridge.
        for i in range(7):
            root = place(0.52 + 0.03 * i)
            p.horn("Accent", [root @ Vector((0, 0, 0.2)), root @ Vector((0, -0.9, 1.1)), root @ Vector((0.3 * (-1) ** i, -2.0, 1.5))], [0.75, 0.5, 0.05], 6, 0.35)
    with p.piece("Foot"):
        # One hoof instead of claws: it widens to the sole and is cut open at the back.
        p.turned("Hardware", (7, 0, -13), (7, 0, -16.6), [(0, 2.9), (0.12, 3.3), (0.35, 3.3), (0.42, 2.7), (0.6, 2.7), (0.7, 3.1), (1, 2.6)], 20)
        rings = []
        for z, r in ((-15.4, 2.5), (-15.8, 2.9), (-20.2, 4.0), (-20.6, 3.8)):
            # The hoof's outline from above: round in front, with a notch behind.
            ring = [(7 + math.cos(a) * r, math.sin(a) * r * 1.08, z) for a in (math.tau * (k / 22 - 0.5) * 0.9 for k in range(23))]
            rings.append([*ring, (7 - r * 0.35, 0, z)])
        p.loft("Primary", FLAT, rings[::-1])
        # The shoe on the sole, burning, and its nails up the wall of the hoof.
        shoe = [math.tau * (k / 24 - 0.5) * 0.82 for k in range(25)]
        rings = []
        for z, far in ((-21.95, 0), (-20.5, 0.12)):
            ring = [(7 + math.cos(a) * (4.15 + far), math.sin(a) * (4.4 + far), z) for a in shoe]
            rings.append(ring + [(7 + math.cos(a) * 2.7, math.sin(a) * 2.9, z) for a in shoe[::-1]])
        p.loft("Glow", FLAT, rings)
        for k in range(-3, 4):
            a = 0.33 * k
            p.turned("Glow", (7 + math.cos(a) * 3.95, math.sin(a) * 4.25, -20.3), (7 + math.cos(a) * 3.5, math.sin(a) * 3.8, -18.2), [(0, 0.3), (0.7, 0.24), (1, 0.05)], 6)
    return p
