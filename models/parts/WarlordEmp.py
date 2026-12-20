"""Silencer: the Warlord EMP. The tower wears a quilted sleeve that is strapped shut, and daggers pin it to the foot."""

import math

from mathutils import Matrix, Vector

from kit.block import TOP, on
from kit.blink import wall
from kit.emp import base, circle
from kit.kit import Part, box

GRADE = "Warlord"
GLOW = "#4b3cff"


def build():
    p = Part("WarlordEmp", (14, 14, 14), seed=1307)
    base(p, "Long jam")
    # The sleeve: six long pads in three rows, with the light of the tower in the seams between them.
    for i in range(6):
        a = math.tau * (i + 0.5) / 6
        for k, (z, high, r) in enumerate(((-2.85, 1.3, 3.05), (-0.1, 1.25, 2.85), (2.5, 1.2, 2.6))):
            w0, w1 = (r + 0.35) * 0.53, (r + 0.15) * 0.53
            at = wall(a, r - 0.1, z)
            # Two sides stay open between the seams, so the windings of the tower show.
            if i in (1, 4):
                continue
            p.slab("Primary", at, [(-w0, -high), (w0, -high), (w1, high), (-w1, high)], 0.95, 0.32, both=True)
            # Quilting: a button in the middle and two creases.
            p.turned("Accent", at @ Vector((0, 0, 0.8)), at @ Vector((0, 0, 1.15)), [(0, 0.3), (0.5, 0.3), (1, 0.16)], 10)
            for q in (0.7, -0.7):
                p.slab("Primary", at @ Matrix.Rotation(q, 4, "Z"), box(-0.1, -1.0, 0.1, 1.0, 0.04), 1.05, 0.05)
        seam = math.tau * i / 6
        c, s = math.cos(seam), math.sin(seam)
        p.horn("Glow", [(c * 3.5, s * 3.5, -4.3), (c * 3.3, s * 3.3, 0), (c * 2.95, s * 2.95, 3.8)], [0.26, 0.24, 0.18], 6)
        for z, r in ((-3.6, 3.72), (-2.2, 3.66), (-0.8, 3.58), (0.6, 3.5), (2.0, 3.36), (3.2, 3.26)):
            # Laces over the seam.
            p.slab("Accent", wall(seam, r - 0.35, z) @ Matrix.Rotation(0.35 if i % 2 else -0.35, 4, "Z"), box(-0.62, -0.12, 0.62, 0.12, 0.05), 0.4, 0.06, both=True)
    # Straps with buckles between the rows.
    for z, r in ((-1.48, 4.05), (1.2, 3.8)):
        p.band("Accent", on(TOP, z - 0.28), circle(r, 24), 0, 0.42, 0, 0.56)
        for side in (math.pi / 2, -math.pi / 2):
            at = wall(side, r - 0.1, z)
            p.band("Accent", at, box(-0.75, -0.6, 0.75, 0.6, 0.18), 0, 0.28, 0, 0.36)
            p.slab("Primary", at, box(-0.1, -0.5, 0.1, 0.5), 0.46, 0.04)
    # Daggers through the skirt of the sleeve, and a pointed crown around the foot.
    for i in range(6):
        a = math.tau * (i + 0.5) / 6
        c, s = math.cos(a), math.sin(a)
        p.turned("Accent", (c * 5.9, s * 5.9, -0.9), (c * 5.35, s * 5.35, -2.2), [(0, 0.3), (0.15, 0.45), (0.3, 0.24), (0.85, 0.24), (1, 0.34)], 10)
        p.horn("Accent", [(c * 5.3 - s * 0.95, s * 5.3 + c * 0.95, -2.1), (c * 5.35, s * 5.35, -2.3), (c * 5.3 + s * 0.95, s * 5.3 - c * 0.95, -2.1)], [0.14, 0.3, 0.14], 8)
        p.horn("Primary", [(c * 5.3, s * 5.3, -2.3), (c * 4.9, s * 4.9, -3.6), (c * 4.45, s * 4.45, -5.0)], [0.5, 0.46, 0.2], 6, 0.35, (-s, c, 0))
    for i in range(12):
        at = wall(math.tau * i / 12, 4.9, -4.8)
        p.slab("Primary", at, [(-1.2, -0.7), (1.2, -0.7), (1.2, 0.3), (0, 1.5 if i % 2 == 0 else 0.7), (-1.2, 0.3)], 0.7, 0.16, both=True)
    # Four plates that muzzle the ring at the top.
    for k in range(4):
        a = math.pi * (k + 0.5) / 2
        c, s = math.cos(a), math.sin(a)
        p.horn("Primary", [(c * 2.4, s * 2.4, 3.9), (c * 3.9, s * 3.9, 4.8), (c * 3.8, s * 3.8, 6.2), (c * 2.4, s * 2.4, 6.75)], [0.8, 0.95, 0.85, 0.2], 8, 0.35, (-s, c, 0))
    return p
