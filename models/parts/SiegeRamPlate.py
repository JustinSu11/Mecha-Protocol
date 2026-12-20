"""Gate Crusher: the Siege ram plate. Four courses of solid steel behind the head of a battering ram, held by iron straps."""

from mathutils import Matrix

from kit.block import FRONT, TOP, on
from kit.kit import Part, box
from kit.ram import carrier, half, wing

GRADE = "Siege"


def build():
    p = Part("SiegeRamPlate", (24, 8, 16), seed=806)
    carrier(p)
    # Solid steel, deeper at the bottom.
    for k, nose in enumerate((2.2, 2.0, 1.8, 1.6)):
        end = 11.95 if k % 2 == 0 else 11.6
        # Three blocks to a course, so the edges between them stay sharp.
        z = -7.95 + k * 3.98
        p.slab("Primary", on(TOP, z), [(-4.85, -1.3), (4.85, -1.3), (4.85, nose), (-4.85, nose)], 3.95, 0.35, both=True)
        p.slab("Primary", on(TOP, z), [(4.75, -1.3), (end, -1.3), (end, -0.3), (4.75, nose - 0.1)], 3.95, 0.35, both=True)
        p.slab("Primary", on(TOP, z), [(-end, -1.3), (-4.75, -1.3), (-4.75, nose - 0.1), (-end, -0.3)], 3.95, 0.35, both=True)
    # The head of the ram.
    head = [(0, 6.4), (0.42, 6.4), (0.48, 6.1), (0.49, 5.3), (0.64, 5.3), (0.7, 4.9), (0.71, 4.1), (0.86, 4.1), (0.91, 3.7), (0.92, 2.5), (1, 2.2), (1, 0.2)]
    p.turned("Primary", (0, 1.2, 0), (0, 3.98, 0), head, 40)
    for y, r in ((2.65, 5.25), (3.2, 4.05)):
        p.turned("Accent", (0, y, 0), (0, y + 0.42, 0), [(0, r), (0.2, r + 0.2), (0.8, r + 0.2), (1, r - 0.1)], 40)
    p.ring_of_bolts(on(FRONT, 2.5), 5.8, 16, 0, 0.32)
    for i in range(8):
        wedge = on(FRONT, 3.4) @ Matrix.Rotation(0.785 * i, 4, "Z")
        p.slab("Accent", wedge, [(2.3, -0.35), (3.8, -0.55), (3.8, 0.55), (2.3, 0.35)], 0.5, 0.12)
    for s in (1, -1):
        at = wing(s, (4.8, 1.75), (11.8, -0.3))
        # Straps over the courses.
        for x in (2.6, 5.9):
            p.slab("Accent", at @ Matrix.Translation((0, 0, -0.2)), half(box(x - 0.6, -7.6, x + 0.65, 7.6, 0.4), s), 0.75, 0.2)
            for z in (-6.5, -4.0, 4.0, 6.5):
                p.bolt(at, -s * x, z, 0.55, 0.36)
        # A furnace slit on each side, between the straps.
        x0, x1 = 3.5, 5.0
        for z in (-2.2, 0.6):
            axis = at.to_3x3()
            low = at @ Matrix.Translation((-s * (x0 + x1) / 2, z, 0.55))
            p.caged_glow(low.translation, low.translation + axis.col[1] * 1.9, 0.5, 8, "Accent")
        for z in (-2.5, -0.35, 0.2, 2.4):
            p.slab("Accent", at @ Matrix.Translation((0, 0, -0.1)), half(box(3.4, z, 5.1, z + 0.4, 0.1), s), 1.15, 0.12)
    return p
