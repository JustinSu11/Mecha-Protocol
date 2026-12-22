"""Scaffold Leg: a building site's scaffold clamped around a leg, with planks for a shin guard and two jacks that carry the load."""

from mathutils import Matrix, Vector

from kit import quadleg
from kit.kit import box
from kit.shell import chips

GRADE = "Salvage"
COLORS = ("#c08a35", "#8b6a4f", "#c9c6bb", "#25282b", "#a5a7a6")


def build():
    p = quadleg.new("SalvageQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 2)
    with p.piece("Shin"):
        place = quadleg.shin(p, 2)
        for s in (1, -1):

            def at(t, x, s=s):
                return place(t, s) @ Vector((x * s, 0, 1.05))

            # Two standards, four ledgers and a brace in each bay, with a clamp where they cross.
            for x in (-1.7, 1.5):
                p.hose([at(t, x) for t in (0.42, 0.55, 0.7, 0.85, 0.96)], 0.3, "Accent", clamps=False)
            for t in (0.46, 0.62, 0.78, 0.94):
                p.hose([at(t, -2.3), at(t, 2.1)], 0.26, "Accent", clamps=False)
                for x in (-1.7, 1.5):
                    p.ball("Hardware", at(t, x), 0.5, 8)
            for t in (0.46, 0.62, 0.78):
                p.hose([at(t, -1.7), at(t + 0.16, 1.5)], 0.18, "Accent", clamps=False)
            p.piston((-0.6, s * 3.2, 9.6), (5.6, s * 2.8, -10.4), 0.8)
        # Planks tied over the ridge.
        for i, t in enumerate((0.55, 0.63, 0.71)):
            p.slab("Secondary", place(t) @ Matrix.Translation((0, 0, 0.45)), box(-3.1 + 0.25 * (i % 2), -0.68, 2.9 + 0.2 * (i % 2), 0.68, 0.1), 0.75, 0.08)
        chips(p, 40, 3, size=1.2)
    with p.piece("Foot"):
        quadleg.foot(p, 2)
    return p
