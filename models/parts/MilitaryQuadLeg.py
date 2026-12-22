"""Gun Emplacement: a coastal battery. The knee is the breech of a naval gun, and a pillbox skirt with spikes guards the foot."""

import math

from mathutils import Matrix, Vector

from kit import quadleg
from kit.kit import box, frame
from kit.shell import chips

GRADE = "Military"
COLORS = ("#7d8659", "#5b6344", "#d9d4c4", "#1e2124", "#a9aca6")


def build():
    p = quadleg.new("MilitaryQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 5)
    with p.piece("Shin"):
        place = quadleg.shin(p, 5)
        for s in (1, -1):
            # The breech: a bolted ring with a cut-open screw inside, as on a 15 inch gun.
            def at(y, s=s):
                return quadleg.KNEE + Vector((0, s * y, 0))

            p.turned("Secondary", at(3.4), at(5.0), [(0, 4.3), (0.25, 4.6), (0.75, 4.6), (1, 4.2)], 28)
            ring = frame(at(5.0), (-s, 0, 0), (0, 0, 1))
            p.ring_of_bolts(ring, 3.85, 12, 0.0, 0.26)
            # The lever that swings the breech open.
            p.slab("Hardware", ring, [(-0.6, 0.6), (0.6, 0.6), (0.9, 4.0), (0.3, 4.9), (-0.9, 4.4)], 0.9, 0.15)
        # The firing slit of a pillbox with its small guarded lamp.
        slit = place(0.76) @ Matrix.Translation((0, 0, 0.2))
        p.slab("Hardware", slit, box(-1.9, -0.75, 1.9, 0.75, 0.25), 0.6, 0.1)
        p.slab("Glow", slit, box(-1.2, -0.22, 1.2, 0.22, 0.1), 0.75, 0.05)
        chips(p, 12, 3)
    with p.piece("Foot"):
        quadleg.foot(p, 5)
        # The skirt: six slanted slabs around the ankle, each with a spike below it.
        for i in range(6):
            a = math.tau * (i + 0.5) / 6
            o, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            slab = frame(Vector((7, 0, -13.9)) + o * 2.2, side, Vector((0, 0, 1)) - o * 0.45)
            p.slab("Primary", slab, [(-1.75, -4.0), (1.75, -4.0), (1.9, -3.0), (1.3, 0.6), (-1.3, 0.6), (-1.9, -3.0)], 0.7, 0.18)
            p.rivets(slab, [Vector((-1.1, -3.2)), Vector((1.1, -3.2))], 0.7)
            tip = Vector((7, 0, -17.2)) + o * 3.4
            p.horn("Hardware", [tip, tip + o * 0.7 + Vector((0, 0, -1.6)), tip + o * 0.6 + Vector((0, 0, -3.4))], [0.7, 0.55, 0.12], 6)
    return p
