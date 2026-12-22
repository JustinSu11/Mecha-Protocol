"""Fire Hydrant: cast iron with bolted flanges. The knee has the outlet caps with their nuts, and jets sit in the shin and foot."""

from mathutils import Vector

from kit import quadleg
from kit.kit import frame
from kit.shell import chips

GRADE = "Street"
COLORS = ("#b23a2e", "#d9d3c4", "#dfae3a", "#1f2226", "#a9a9a4")


def build():
    p = quadleg.new("StreetQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 3)
    with p.piece("Shin"):
        place = quadleg.shin(p, 3)
        for s in (1, -1):
            # The outlet: a flange, a ribbed cap and the five-sided nut that the wrench turns.
            a = quadleg.KNEE + Vector((0, s * 5.0, 0))
            p.turned("Secondary", a, a + Vector((0, s * 0.8, 0)), [(0, 3.1), (0.2, 3.3), (0.8, 3.3), (1, 3.0)], 24)
            p.turned("Accent", a + Vector((0, s * 0.7, 0)), a + Vector((0, s * 1.9, 0)), [(0, 2.3), (0.3, 2.3), (0.35, 2.0), (0.7, 1.9), (1, 1.3)], 12)
            p.turned("Hardware", a + Vector((0, s * 1.8, 0)), a + Vector((0, s * 2.7, 0)), [(0, 0.75), (0.8, 0.65), (1, 0.45)], 5)
            p.ring_of_bolts(frame(a + Vector((0, s * 0.8, 0)), (-s, 0, 0), (0, 0, 1)), 2.75, 8, 0.0, 0.26)
            # A flared jet under each side of the shin, pointing down and back.
            top = place(0.7, s) @ Vector((0, 0, 0.2))
            low = Vector((-0.9, s * 0.5, -4.6))
            p.turned("Hardware", top, top + low, [(0, 1.0), (0.3, 1.35), (0.5, 1.2), (0.6, 1.05), (1, 1.6), (1, 1.25), (0.6, 0.6)], 18)
            p.turned("Accent", top + low * 0.32, top + low * 0.44, [(0, 1.4), (0.2, 1.5), (0.8, 1.5), (1, 1.3)], 18)
        # The bolted flange where the barrel meets the shoe.
        p.turned("Secondary", (6.5, 0, -9.4), (6.5, 0, -10.6), [(0, 3.9), (0.15, 4.15), (0.85, 4.15), (1, 3.9)], 24)
        p.ring_of_bolts(frame((6.5, 0, -9.4), (1, 0, 0), (0, 1, 0)), 3.5, 10, 0.0, 0.3)
        chips(p, 30, 3)
    with p.piece("Foot"):
        quadleg.foot(p, 3)
        p.turned("Hardware", (7, 0, -18.2), (7, 0, -20.8), [(0, 1.7), (0.5, 1.6), (1, 2.1), (1, 1.7), (0.5, 1.0)], 20)
    return p
