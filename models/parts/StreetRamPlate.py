"""Road Grader: the Street ram plate. A road crew's grader blade, as deep as its block. It took a traffic cone along."""

import math

from kit.armor import at, lamp, rod, stack, strip
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box
from kit.ram import carrier, sheet, skin

GRADE = "Street"
#         roadwork yellow, cone orange, worn steel, black iron, dark gray paint
COLORS = ("#d4a024", "#d2572b", "#b2b3ad", "#26282b", "#4a5054")


def blade(x, t):
    """The same curve all the way across, like a sheet that was rolled."""
    return 0.9 + 4.0 * (t - 0.62) ** 2 + 0.6 * (1 - t) ** 3, -6.6 + 12.2 * t


def edge(x, t):
    return blade(x, t)[0] + 0.3, blade(x, t)[1] - 0.8


def build():
    p = Part("StreetRamPlate", (24, 8, 16), seed=83)
    carrier(p)
    p.shared = set()
    with p.group("Black core with a bare metal strip"):
        p.slab("Hardware", on(FRONT, -0.9), box(-10.6, -6.4, 10.6, 5.6, 0.8), 1.5, 0.15, both=True)
    with p.group("Deep rolled blade"):
        sheet(p, "Primary", -10.9, 10.9, blade, 0.5, 0.0, 1.0, 14, 4, back=-0.6)
        for x in (-6.4, 0.5, 6.2):
            scars(p, skin(blade, x, 0.5, 0.02), 2.4, 1.4, 5, "Accent")
        scars(p, skin(blade, 3.0, 0.24, 0.02), 4.2, 0.8, 8, "Accent")
    with p.group("Two end plates with stripes"):
        for s in (1, -1):
            x0, x1 = sorted((s * 10.7, s * 11.9))
            line = [(-0.8, -7.2), (3.2, -7.2), (3.6, -5.8), (2.4, -2.0), (2.2, 2.6), (3.0, 6.0), (2.2, 6.6), (-0.8, 6.6)]
            p.loft("Hardware", FRONT, [[(x, y, z) for z, y in line] for x in (x0, x1)])
            for k in range(3):
                y = -5.0 + k * 4.0
                p.slab("Primary", on(FRONT, 1.0), [(s * 11.3 - 0.5, y - 0.9), (s * 11.3 + 0.5, y - 0.1), (s * 11.3 + 0.5, y + 1.3), (s * 11.3 - 0.5, y + 0.5)], 2.3 if k == 0 else 1.5, 0.1)
    with p.group("Cutting edge in four pieces"):
        for i in range(4):
            x = -7.95 + i * 5.3
            sheet(p, "Accent", x - 2.55, x + 2.55, edge, 0.9, 0.0, 0.15, 3)
            for k in (-1.6, 0, 1.6):
                p.bolt(skin(edge, x + k, 0.09), 0, 0, 0, 0.26)
    with p.group("Top beam with a strip and two cylinders"):
        p.slab("Hardware", on(FRONT, -0.7), box(-10.6, 5.6, 10.6, 7.6, 0.5), 2.9, 0.4, both=True)
        strip(p, [(-5.0, 6.6), (5.0, 6.6)], 0.35, 2.15, "Accent")
        for s in (1, -1):
            p.piston(at(s * 7.6, 5.9, 1.4), at(s * 7.6, 0.6, 1.4), 0.75, 0.4)
            p.slab("Hardware", on(FRONT, 0.6), box(s * 7.6 - 1.1, -0.6, s * 7.6 + 1.1, 1.2, 0.4), 1.2, 0.25)
    with p.group("Two work lamps"):
        for s in (1, -1):
            lamp(p, s * 7.6, 6.7, 1.9, 0.9, "Primary", 0.8, "Accent")
    with p.group("Traffic cone, stuck on the edge"):
        # It leans against the blade with its foot on the cutting edge.
        a, b = at(-3.4, -5.4, 2.45), at(-2.0, 1.3, 1.9)
        side = [(0, 1.3), (0.1, 1.3), (0.11, 1.15), (0.3, 0.92), (0.96, 0.28), (1, 0.2)]
        p.turned("Secondary", a, b, side, 20)
        d = b - a
        p.turned("Accent", a + d * 0.42, a + d * 0.62, [(0, 0.82), (0.05, 0.85), (0.95, 0.63), (1, 0.6)], 20)
        p.turned("Secondary", a - d * 0.05, a + d * 0.02, [(0, 1.4), (0.2, 1.5), (0.8, 1.5), (1, 1.4)], 8)
    return p
