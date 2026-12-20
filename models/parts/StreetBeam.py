"""Truck Axle: the Street beam. A differential in the middle, leaf springs, and a heavy brake drum with fins at both ends."""

from mathutils import Vector

from kit.block import BACK, BOTTOM, FRONT, LEFT, RIGHT, on
from kit.kit import Part, box
from kit.panel import spine

GRADE = "Street"


def build():
    p = Part("StreetBeam", (40, 12, 8), seed=751)
    spine(p)
    # The differential: a bulge with a bolted cover at the front and the back.
    bulge = [(0, 2.2), (0.12, 2.5), (0.28, 3.1), (0.42, 3.4), (0.58, 3.4), (0.72, 3.1), (0.88, 2.5), (1, 2.2)]
    p.turned("Primary", (-6.4, 0, 0), (6.4, 0, 0), bulge, 24)
    for face in (FRONT, BACK):
        cover = [(0, 3.2), (0.45, 3.2), (0.5, 3.45), (0.65, 3.45), (0.72, 2.9), (0.86, 2.6), (1, 1.2)]
        p.turned("Primary", face @ Vector((0, 0, 1.0)), face @ Vector((0, 0, 5.7)), cover, 28)
        p.ring_of_bolts(on(face, 4.0), 3.1, 10, 0, 0.3)
        p.turned("Accent", face @ Vector((0, 0, 5.5)), face @ Vector((0, 0, 5.95)), [(0, 1.1), (0.6, 1.1), (1, 0.8)], 6)
    for s in (1, -1):
        # The drum is the weight.
        drum = [(0, 2.4), (0.04, 3.2), (0.12, 3.5), (0.9, 3.5), (0.96, 3.2), (1, 2.4)]
        p.turned("Primary", (s * 11.4, 0, 0), (s * 18.9, 0, 0), drum, 32)
        for i in range(5):
            x = 12.6 + i * 1.25
            for y in (1, -1):
                fin = [(0.9, -3.3), (3.2, -3.3), (5.7, -2.2), (5.7, 2.2), (3.2, 3.3), (0.9, 3.3)]
                fin = [(v * y, w) for v, w in fin][::y]
                p.slab("Accent", on(RIGHT if s > 0 else LEFT, x), fin, 0.5, 0.12, both=True)
        # Two leaf springs, clamped to the axle.
        for y in (1, -1):
            for k in range(4):
                half = 3.3 - k * 0.65
                arc = [(half * i / 4, 0.16 * (half * i / 4) ** 2 - 0.62 * k) for i in range(-4, 5)]
                leaf = arc + [(u, v + 0.7) for u, v in reversed(arc)]
                p.slab("Accent", on(FRONT if y > 0 else BACK, 4.0, 0, s * y * 8.2, 0.6), leaf, 1.3, 0.1, both=True)
            p.slab("Primary", on(BOTTOM, 0.9, 0, s * 8.2, y * 3.2), box(-0.9, -2.4, 0.9, 2.4, 0.3), 1.6, 0.25, both=True)
            for x in (-0.5, 0.5):
                p.turned("Detail", (s * 8.2 + x, y * 5.4, -2.9), (s * 8.2 + x, y * 5.4, 1.6), [(0, 0.3), (0.06, 0.45), (0.14, 0.45), (0.16, 0.25), (0.9, 0.25), (1, 0.15)], 8)
        # A brake line from the differential to the drum.
        line = [(s * 3.4, -1.8, 2.8), (s * 6.0, -2.4, 2.9), (s * 9.0, -2.2, 2.9), (s * 12.2, -1.6, 3.2)]
        p.hose(line, 0.3)
    return p
