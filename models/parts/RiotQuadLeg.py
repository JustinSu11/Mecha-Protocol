"""Roadblock: a police checkpoint. Slanted warning stripes on the shin, a skirt of concrete barriers and a spike strip."""

import math

from mathutils import Matrix, Vector

from kit import quadleg
from kit.kit import box, frame
from kit.shell import chips, shell

GRADE = "Riot"
COLORS = ("#d8d6cd", "#7f848a", "#d2521f", "#1d2126", "#a8abb0")


def build():
    p = quadleg.new("RiotQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 4)
    with p.piece("Shin"):
        place = quadleg.shin(p, 4)
        # Three bands around the blade, like the ones on a barrier.
        wider = [(a + 0.14, b + 0.14) for a, b in quadleg.WIDTHS]
        for t in (0.46, 0.57, 0.86):
            shell(p, "Accent", quadleg.SHIN, wider, quadleg.OUT, t, t + 0.055)
        # The lamp on its bracket, as on top of a barrier.
        lamp = place(0.73) @ Matrix.Translation((0, 0, 0.1))
        p.slab("Hardware", lamp, box(-1.5, -0.8, 1.5, 0.8, 0.25), 0.7, 0.15)
        p.turned("Glow", lamp @ Vector((0, 0, 0.6)), lamp @ Vector((0, 0, 1.5)), [(0, 0.62), (0.7, 0.55), (1, 0.3)], 14)
        for x in (-0.85, 0.85):
            p.hose([lamp @ Vector((x, 0, 0.5)), lamp @ Vector((x, 0, 1.75)), lamp @ Vector((x * 0.2, 0, 1.8))], 0.12, "Hardware", clamps=False)
    with p.piece("Foot"):
        quadleg.foot(p, 4)
        # Four barriers with the bent foot of a road barrier, and spikes between them.
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            o, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            wall = Matrix.Translation(Vector((7, 0, 0)))
            outline = [(2.4, -14.6), (3.0, -14.4), (3.6, -17.0), (4.2, -18.4), (4.2, -19.6), (2.6, -19.6)]
            rings = [[tuple(o * x + side * w * (0.8 if abs(z) < 15 else 1) + Vector((0, 0, z))) for x, z in outline] for w in (-2.3, 2.3)]
            p.loft("Secondary", wall, rings)
            face = frame(wall @ (o * 3.25 + Vector((0, 0, -15.7))), side, (0, 0, 1))
            p.slab("Accent", face, [(-1.4, -0.5), (0.2, -0.5), (0.9, 0.6), (-0.7, 0.6)], 0.35, 0.05)
        for i in range(4):
            a = math.tau * i / 4 + 0.05
            o = Vector((math.cos(a), math.sin(a), 0))
            root = Vector((7, 0, -17.8)) + o * 2.8
            p.horn("Hardware", [root, root + o * 0.8 + Vector((0, 0, -0.6)), root + o * 1.2 + Vector((0, 0, -2.0))], [0.8, 0.6, 0.1], 6)
        chips(p, 6, 3, "Secondary")
    return p
