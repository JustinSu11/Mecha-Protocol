"""War Elephant: two curved tusks with molten tips at the knee, a ringed trunk down the front and a broad foot with nails."""

from mathutils import Vector

from kit import quadleg
from kit.shell import shell

GRADE = "Warlord"
COLORS = ("#33303a", "#4a4450", "#c4481f", "#17171b", "#8c8791")
GLOW = "#ff7a33"


def build():
    p = quadleg.new("WarlordQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 7)
    with p.piece("Shin"):
        quadleg.shin(p, 7)
        for s in (1, -1):
            # The ear: a long blade in the accent color along each side.
            shell(p, "Accent", [(-5.6, s * 2.3, 20.6), (1.6, s * 4.1, 14.6), (6.6, s * 3.9, 3.0)], [(0.3, 1.5), (0.55, 2.4), (0.25, 0.7)], quadleg.OUT)
            # The tusk leaves its socket below the knee, dips and curves up again to a molten tip.
            root = Vector((2.4, s * 4.4, 10.4))
            p.turned("Hardware", root + Vector((-1.5, 0, 1.4)), root + Vector((0.7, 0, -0.8)), [(0, 1.3), (0.5, 1.7), (0.8, 1.7), (1, 1.4)], 16)
            p.horn("Secondary", [root, (5.6, s * 6.2, 5.6), (9.6, s * 7.2, 5.0), (11.6, s * 7.0, 9.0)], [1.25, 1.2, 0.95, 0.72], 12)
            p.horn("Glow", [(11.4, s * 7.03, 8.4), (12.1, s * 6.7, 11.2), (11.6, s * 6.0, 14.4)], [0.68, 0.5, 0.08], 12)
            # Twin pistons carry the load of a Hauler.
            p.piston((1.2, s * 3.3, 9.0), (5.6, s * 3.0, -10.4), 0.9)
    with p.piece("Foot"):
        quadleg.foot(p, 7, toes=(0.95, -0.95, 2.05, -2.05, 3.14))
        p.turned("Secondary", (7, 0, -15.2), (7, 0, -18.4), [(0, 3.1), (0.3, 3.6), (0.8, 4.0), (1, 3.7)], 20)
    return p
