"""Crowd Shield: the Riot plate. Three stacked layers with a wide bevel, a barred viewport and bumpers at the bottom."""

from mathutils import Vector

from kit.block import FRONT, on
from kit.kit import Part, box, inset
from kit.panel import bracket

GRADE = "Riot"


def build():
    p = Part("RiotPlate", (20, 4, 20), seed=709)
    bracket(p)
    shield = [(-9.8, -8.0), (-8.0, -9.8), (8.0, -9.8), (9.8, -8.0), (9.8, 6.4), (6.4, 9.8), (-6.4, 9.8), (-9.8, 6.4)]
    p.slab("Primary", on(FRONT, -0.6), shield, 0.95, 0.35, both=True)
    second = [(v.x, v.y) for v in inset(shield, 0.8)]
    p.slab("Primary", on(FRONT, 0.3), second, 0.75, 0.5)
    p.band("Accent", FRONT, second, 0.6, 1.0, 1.05, 0.16)
    p.rivets(on(FRONT, 1.2), inset(second, 0.8), 0)
    # The third layer is in two halves, with the viewport between them.
    for half in ([(-7.2, -6.6), (-5.8, -7.6), (5.8, -7.6), (7.2, -6.6), (7.2, 1.2), (-7.2, 1.2)], [(-7.2, 5.4), (7.2, 5.4), (7.2, 5.9), (5.4, 7.7), (-5.4, 7.7), (-7.2, 5.9)]):
        p.slab("Primary", on(FRONT, 1.0), half, 0.7, 0.3)
    p.band("Accent", on(FRONT, 0, 0, 0, 3.3), box(-7.0, -1.8, 7.0, 1.8, 0.6), 0, 0.5, 1.05, 0.75)
    for x in (-5.2, -2.6, 0, 2.6, 5.2):
        p.slab("Accent", on(FRONT, 1.15, 0, x, 3.3), box(-0.25, -1.5, 0.25, 1.5, 0.1), 0.6, 0.1, both=True)
    # Lights behind bars in both lower corners, over the bumpers.
    for s in (1, -1):
        p.caged_glow(FRONT @ Vector((s * 3.6, -5.4, 1.35)), FRONT @ Vector((s * 6.2, -5.4, 1.35)), 0.5, 8, "Accent")
        for x in (3.3, 6.2):
            p.slab("Accent", on(FRONT, 1.2, 0, s * x if s > 0 else s * x - 0.3, -5.4), box(0, -0.65, 0.3, 0.65, 0.08), 0.7, 0.08, both=True)
        p.slab("Primary", on(FRONT, 0.2, 0, s * 5.0, -8.8), box(-2.4, -0.9, 2.4, 0.9, 0.5), 1.7, 0.35, both=True)
    # A slanted stripe across the middle.
    for i in range(4):
        p.slab("Accent", on(FRONT, 1.65, 0, -4.5 + i * 3, -1.4), [(-1.2, -1.5), (0.1, -1.5), (1.2, 1.5), (-0.1, 1.5)], 0.22, 0.06)
    return p
