"""Gate Crusher: the Siege ram plate. A battering ram in the shape it is named after: a bronze head with two curled horns on oak beams."""

import math

from mathutils import Vector

from kit.armor import at, disc, tube
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box
from kit.ram import carrier

GRADE = "Siege"
GLOW = "#ffb13d"
#         tarred oak, black iron, old bronze, soot, bright bronze
COLORS = ("#5d4632", "#4a4e52", "#a87a3a", "#1a1a1b", "#d3a85a")


def horn(s, t):
    """A ram's horn: one turn and a bit around the ear, and it comes forward at its tip."""
    a = 2.6 - t * 5.4
    r = 3.9 - 1.9 * t
    return Vector((s * (5.3 + math.cos(a) * r), 0.9 + math.sin(a) * r, 0.8 + 1.8 * t))


def build():
    p = Part("SiegeRamPlate", (24, 8, 16), seed=86)
    carrier(p)
    p.shared = set()
    with p.group("Black core with the light strip"):
        p.slab("Hardware", on(FRONT, -0.9), box(-10.8, -6.6, 10.8, 6.6, 0.6), 1.2, 0.15, both=True)
        p.slab("Glow", on(FRONT, 0.2), box(-10.9, -0.2, 10.9, 0.2), 0.3, 0.05, both=True)
    with p.group("Four oak beams"):
        for y, h, out in ((5.5, 3.3, 1.5), (2.0, 3.3, 1.8), (-2.0, 3.3, 1.8), (-5.5, 3.3, 1.5)):
            half = 11.8 if abs(y) < 4 else 11.3
            p.slab("Primary", on(FRONT, -0.7), p.chipped(box(-half, y - h / 2, half, y + h / 2, 0.35), 3, 0.6), out + 0.4, 0.4, both=True)
            for s in (1, -1):
                # Long cracks in the grain.
                for k in range(2):
                    x, dy = s * p.random.uniform(7.0, 9.0), p.random.uniform(-0.9, 0.9)
                    p.slab("Hardware", on(FRONT, out - 0.36), [(x - 1.6, y + dy), (x, y + dy - 0.1), (x + 1.5, y + dy + 0.05), (x, y + dy + 0.12)], 0.1, 0.01)
    with p.group("Four iron straps"):
        for s in (1, -1):
            for x in (10.2, 3.2):
                p.slab("Secondary", on(FRONT, 1.0), box(s * x - 0.8, -7.4, s * x + 0.8, 7.4, 0.3), 0.75, 0.2)
                for y in (-6.4, -3.6, 3.6, 6.4):
                    p.turned("Secondary", at(s * x, y, 1.6), at(s * x, y, 2.2), [(0, 0.55), (0.4, 0.5), (1, 0.12)], 8)
    with p.group("Bronze head"):
        rings = []
        for z, w, h, y in ((0.8, 3.3, 4.6, 0.6), (1.5, 3.2, 4.5, 0.5), (2.3, 2.6, 3.7, 0.0), (3.1, 1.9, 2.5, -1.2), (3.65, 1.45, 1.7, -2.1), (3.8, 0.9, 1.1, -2.3)):
            shape = [(0.55, 1), (0.95, 0.55), (1, 0.05), (0.72, -0.62), (0.45, -1), (-0.45, -1), (-0.72, -0.62), (-1, 0.05), (-0.95, 0.55), (-0.55, 1)]
            rings.append([(a * w, y + b * h, z) for a, b in shape])
        p.loft("Accent", FRONT, rings)
        # The brow, the nostrils and the mouth.
        for s in (1, -1):
            tube(p, "Accent", [(s * 2.7, 1.3, 2.1), (s * 1.8, 2.0, 2.65), (s * 0.7, 1.9, 2.8)], [0.3, 0.5, 0.35], 8)
            tube(p, "Hardware", [(s * 0.95, -1.75, 3.55), (s * 0.65, -2.0, 3.8), (s * 0.35, -2.3, 3.8)], [0.12, 0.24, 0.1], 8)
        tube(p, "Hardware", [(-1.2, -3.0, 3.2), (0, -3.35, 3.55), (1.2, -3.0, 3.2)], [0.1, 0.17, 0.1], 8)
        p.slab("Detail", on(FRONT, 2.45), [(-0.5, 0.4), (0.5, 0.4), (0.85, 2.6), (0, 3.4), (-0.85, 2.6)], 0.45, 0.15, both=True)
    with p.group("Two eyes that glow"):
        for s in (1, -1):
            p.turned("Glow", at(s * 1.75, 0.7, 1.9), at(s * 1.95, 0.75, 2.75), [(0, 0.55), (0.6, 0.55), (0.9, 0.35), (1, 0.1)], 12)
    with p.group("Two curled horns"):
        for s in (1, -1):
            points = [horn(s, i / 16) for i in range(17)]
            tube(p, "Accent", points, [1.25, 1.35, 1.25, 1.0, 0.7, 0.2], 12)
            # The rings that a ram grows, one for each year.
            for k in range(1, 9):
                t = k / 11
                c, d = horn(s, t), (horn(s, t + 0.01) - horn(s, t - 0.01)).normalized() * 0.2
                r = 1.45 - 0.85 * max(t - 0.3, 0)
                p.turned("Detail", at(*(c - d)), at(*(c + d)), [(0, r * 0.9), (0.3, r * 1.02), (0.7, r * 1.02), (1, r * 0.9)], 14)
    return p
