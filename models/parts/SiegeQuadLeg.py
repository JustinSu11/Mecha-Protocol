"""Siege Tower: timber faces under iron straps, battlements around the top of the shin and light behind the arrow slits."""

import math

from mathutils import Matrix, Vector

from kit import quadleg
from kit.kit import box, frame
from kit.shell import chips

GRADE = "Siege"
COLORS = ("#59636d", "#76563a", "#a83a2c", "#1b1e22", "#b0aca2")


def build():
    p = quadleg.new("SiegeQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 6)
    with p.piece("Shin"):
        place = quadleg.shin(p, 6)
        for s in (1, -1):
            # The timber face: four boards held by two iron straps, with an arrow slit in the middle.
            face = place(0.61, s)
            for x in (-1.65, -0.55, 0.55, 1.65):
                p.slab("Secondary", face @ Matrix.Translation((x, 0.12 * (1 if x * x < 1 else -1), -0.6)), box(-0.5, -3.9, 0.5, 3.9, 0.1), 1.7, 0.1)
            for y in (-2.6, 2.6):
                strap = face @ Matrix.Translation((0, y, 1.0))
                p.slab("Hardware", strap, box(-2.4, -0.42, 2.4, 0.42, 0.15), 0.35, 0.08)
                for x in (-1.65, -0.55, 0.55, 1.65):
                    p.rivet(strap, x, 0, 0.35, 0.2)
            p.slab("Hardware", face @ Matrix.Translation((0, 0, 1.0)), box(-0.75, -1.6, 0.75, 1.6, 0.3), 0.35, 0.08)
            p.slab("Glow", face @ Matrix.Translation((0, 0, 1.1)), box(-0.18, -1.15, 0.18, 1.15), 0.35, 0.03)
        # The battlement: a walkway around the shin with eight merlons.
        middle = Vector((6.0, 0, -6.3))
        p.turned("Hardware", middle + Vector((-0.2, 0, -1.2)), middle, [(0, 3.4), (0.6, 4.5), (1, 4.6)], 8)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            o, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            p.slab("Primary", frame(middle + o * 3.75 + Vector((0, 0, -0.6)), side, (0, 0, 1)), [(-1.15, 0), (1.15, 0), (1.15, 2.5), (0.8, 2.8), (-0.8, 2.8), (-1.15, 2.5)], 0.8, 0.15)
        # The banner down the front.
        p.slab("Accent", place(0.88), [(-1.2, -2.6), (0, -1.7), (1.2, -2.6), (1.2, 2.0), (-1.2, 2.0)], 0.3, 0.06)
        chips(p, 8, 3)
    with p.piece("Foot"):
        quadleg.foot(p, 6, toes=(0.8, -0.8, 2.35, -2.35))
        p.turned("Primary", (7, 0, -14.8), (7, 0, -18.0), [(0, 3.1), (0.25, 3.8), (0.8, 3.9), (1, 3.5)], 8)
    return p
