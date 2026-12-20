"""Field Plate: the Military plate. A light lattice of ribs with open cells, a folding spade and a lamp clipped onto it."""

from mathutils import Vector

from kit.block import FRONT, on
from kit.kit import Part, box
from kit.panel import bracket

GRADE = "Military"


def build():
    p = Part("MilitaryPlate", (20, 4, 20), seed=719)
    bracket(p)
    rim = box(-9.8, -9.8, 9.8, 9.8, 1.8)
    p.band("Primary", FRONT, rim, 0, 1.9, -0.6, 1.8)
    p.band("Accent", FRONT, rim, 0.6, 1.0, 1.2, 0.16)
    # Upright ribs in front of flat ones. The holes between them go right through.
    for i in range(4):
        y = -6.0 + i * 4.0
        p.slab("Primary", on(FRONT, -0.5, 0, 0, y), p.chipped(box(-8.4, -0.75, 8.4, 0.75, 0.2), 1), 0.9, 0.2, both=True)
    for i in range(5):
        x = -6.4 + i * 3.2
        p.slab("Primary", on(FRONT, 0.2, 0, x), box(-0.65, -8.4, 0.65, 8.4, 0.2), 1.0, 0.25, both=True)
        for k in range(4):
            p.rivet(on(FRONT, 1.2, 0, x), 0, -6.0 + k * 4.0, 0, 0.2)
    # Plates on the corners and a number plate.
    for turn in range(4):
        corner = [(4.6, 9.0), (9.0, 4.6), (9.0, 7.9), (7.9, 9.0)]
        p.slab("Primary", on(FRONT, 1.0, turn), corner, 0.55, 0.2)
        p.bolt(on(FRONT, 1.55, turn), 7.5, 7.5, 0, 0.36)
    p.armor("Primary", on(FRONT, 0.9, 0, 3.4, 3.4), box(-3.6, -2.4, 3.6, 2.4, 0.8), 0.6)
    for x, h in ((-1.8, 1.0), (-0.6, 0.5), (0.6, 1.0), (1.8, 0.75)):
        p.slab("Accent", on(FRONT, 1.45, 0, 3.4 + x, 3.4), box(-0.32, -h, 0.32, h, 0.1), 0.22, 0.06)
    # The spade, in two clips.
    p.turned("Accent", FRONT @ Vector((-4.8, -1.6, 1.45)), FRONT @ Vector((-4.8, 6.4, 1.45)), [(0, 0.3), (0.9, 0.3), (0.91, 0.45), (1, 0.4)], 12)
    p.slab("Accent", on(FRONT, 1.3, 0, -4.8, -4.2), [(-1.6, 2.4), (-1.6, -1.2), (0, -3.2), (1.6, -1.2), (1.6, 2.4), (0.5, 3.0), (-0.5, 3.0)], 0.4, 0.12, both=True)
    for y in (0.4, 4.6):
        p.slab("Primary", on(FRONT, 1.0, 0, -4.8, y), box(-1.3, -0.4, 1.3, 0.4, 0.15), 0.95, 0.15, both=True)
    # The lamp.
    p.slab("Primary", on(FRONT, 0.9, 0, 3.4, -4.6), box(-2.4, -1.3, 2.4, 1.3, 0.4), 0.5, 0.15, both=True)
    p.caged_glow(FRONT @ Vector((1.8, -4.6, 1.45)), FRONT @ Vector((5.0, -4.6, 1.45)), 0.5, 8, "Accent")
    return p
