"""Bone Rain: the Extinction scattergun. The skull of a hunter that died long ago is the wide mouth, and its ribs close around a
black core that still burns."""

from mathutils import Vector

from kit.blend import FLAT, core, scars_on, side_mount
from kit.kit import Part, box
from kit.scattergun import bores
from kit.weapon import SIDES

GRADE = "Extinction"
MUZZLE = (0, 11.8, -0.6)
GLOW = "#a6ff4d"
#         bone, dark stained bone, tar, black, old ivory
COLORS = ("#b3a37d", "#6a573c", "#33291f", "#151514", "#d8cba6")


def skull(p, channel, stations):
    """Stations are (y, half width, bottom, top). The top is narrower than the bottom, and the edges are cut."""
    rings = []
    for y, w, low, high in stations:
        t = high - low
        rings.append([(-w * 0.8, y, low), (w * 0.8, y, low), (w, y, low + t * 0.3), (w * 0.86, y, low + t * 0.7), (w * 0.4, y, high), (-w * 0.4, y, high), (-w * 0.86, y, low + t * 0.7), (-w, y, low + t * 0.3)])
    p.loft(channel, FLAT, rings)


def build():
    p = Part("ExtinctionScattergun", (12, 24, 10), seed=157)
    with p.group("Black core that burns"):
        core(p, -10.4, 7.6)
        p.loft("Glow", FLAT, [[(a, y, b) for a, b in box(-1.4, 2.6, 1.4, 2.95, 0.1)] for y in (-9.4, -5.0)])
    with p.group("Plates over the core"):
        for s in (1, -1):
            for y0, y1 in ((-4.7, -2.4), (-2.2, 0.1), (0.3, 2.8)):
                rings = [[(-2.6, y, 1.0 * s), (2.6, y, 1.0 * s), (2.75, y, 2.6 * s), (1.5, y, h * s), (-1.5, y, h * s), (-2.75, y, 2.6 * s)] for y, h in ((y0, 3.7), (y0 + 0.5, 4.25), (y1, 4.35))]
                p.loft("Accent", FLAT, rings if s > 0 else [list(reversed(r)) for r in rings])
    with p.group("Shared weapon mount"):
        side_mount(p, "Detail")
    with p.group("Skull"):
        skull(p, "Primary", [(3.1, 3.4, 0.9, 4.0), (4.2, 4.5, 0.8, 4.75), (6.0, 4.6, 1.2, 4.9), (7.2, 3.6, 1.5, 4.5), (9.4, 3.3, 1.7, 4.0), (11.2, 2.9, 1.6, 3.7), (11.8, 2.1, 1.8, 3.2)])
        for _, s in SIDES:
            # The eye: a dark socket with an ember in it, under a heavy brow.
            c, d = Vector((s * 3.6, 5.5, 3.1)), Vector((s * 0.92, 0.2, 0.3)).normalized()
            p.turned("Hardware", c - d * 0.4, c + d * 0.95, [(0, 1.15), (0.9, 1.15), (1, 1.0)], 14)
            p.turned("Glow", c, c + d * 1.02, [(0, 0.5), (1, 0.42)], 10)
            p.horn("Primary", [(s * 4.35, 4.0, 3.9), (s * 4.5, 5.4, 4.3), (s * 3.7, 7.0, 4.3)], [0.45, 0.6, 0.25], 6)
            # Nostril, cheek bone and the hinge of the jaw.
            p.turned("Hardware", (s * 1.0, 10.9, 3.0), (s * 1.5, 11.5, 3.75), [(0, 0.5), (1, 0.4)], 8)
            p.horn("Primary", [(s * 4.3, 6.4, 1.8), (s * 5.2, 4.9, 1.2), (s * 4.7, 3.4, -0.2)], [0.45, 0.55, 0.6], 6)
            p.turned("Secondary", (s * 3.2, 3.9, -0.7), (s * 5.3, 3.9, -0.7), [(0, 1.0), (0.8, 1.0), (1, 0.7)], 10)
        scars_on(p, lambda x, y: Vector((x, y, 4.5 - (y - 7.2) * 0.227)), (-1.0, 1.0), (7.6, 9.0), 4)
    with p.group("Lower jaw"):
        for _, s in SIDES:
            rings = []
            for y, x, low, high in ((3.2, 4.2, -3.2, 0.2), (5.0, 4.3, -4.4, -1.6), (8.0, 3.7, -4.6, -2.7), (10.6, 2.9, -4.4, -2.8), (11.8, 1.7, -4.0, -2.8)):
                rings.append([(s * x + a, y, b) for a, b in box(-0.6, low, 0.6, high, 0.3)])
            p.loft("Primary", FLAT, rings)
        p.loft("Primary", FLAT, [[(a, y, b) for a, b in box(-w, -4.3, w, -3.1, 0.3)] for y, w in ((10.4, 2.6), (11.7, 1.7))])
        p.loft("Hardware", FLAT, [[(a, y, b) for a, b in box(-w, -3.9, w, -2.9, 0.2)] for y, w in ((4.0, 3.9), (10.8, 2.5))])
    with p.group("Teeth"):
        for _, s in SIDES:
            for i, y in enumerate((7.4, 8.5, 9.6, 10.6)):
                x = 3.35 - 0.17 * i
                long = 2.0 if i == 2 else 1.3
                p.horn("Detail", [(s * x, y, 1.9), (s * (x + 0.12), y + 0.1, 1.9 - long * 0.6), (s * x, y - 0.1, 1.9 - long - 0.3)], [0.4, 0.33, 0.03], 7)
                if i != 1:
                    x = 3.75 - 0.42 * i
                    p.horn("Detail", [(s * x, y + 0.5, -3.0), (s * (x + 0.1), y + 0.6, -2.0), (s * x, y + 0.4, -1.4)], [0.38, 0.3, 0.03], 7)
        for x in (-1.0, 1.0):
            p.horn("Detail", [(x, 11.3, 1.9), (x, 11.5, 1.1), (x, 11.3, 0.5)], [0.34, 0.27, 0.03], 7)
    with p.group("Eight bores in the throat"):
        bores(p, 8.0, 3.0, 2.0, z=-0.6, channel="Secondary")
    with p.group("Ribs and spine"):
        for i in range(4):
            y = -5.5 - 1.55 * i
            r = 1.0 - 0.06 * i
            for _, s in SIDES:
                points = [(s * 0.5, y, 4.0), (s * 2.9 * r, y - 0.25, 4.0 * r), (s * 4.6 * r, y - 0.5, 1.4), (s * 4.3 * r, y - 0.2, -2.0), (s * 2.0, y + 0.4, -4.2 * r)]
                if i == 2 and s > 0:
                    points = points[:4]
                p.horn("Primary", points, [0.55, 0.6, 0.58, 0.45, 0.14], 8, 0.75, (0, 1, 0))
            p.loft("Secondary", FLAT, [[(a, q, b) for a, b in box(-w, 2.6, w, 4.35, 0.3)] for q, w in ((y - 0.6, 0.75), (y - 0.35, 1.0), (y + 0.35, 1.0), (y + 0.6, 0.75))])
            p.horn("Primary", [(0, y, 4.1), (0, y - 0.3, 4.6), (0, y - 0.7, 4.85)], [0.5, 0.32, 0.04], 6)
        p.turned("Secondary", (0, -10.2, 0), (0, -12, 0), [(0, 2.9), (0.3, 3.0), (0.5, 2.2), (0.8, 1.9), (1, 1.1)], 9)
    return p
