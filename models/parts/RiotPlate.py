"""Crowd Shield: the Riot plate. A prison cell door made of a few big blocks: four corners, a panel, a lit window behind bars and one
heavy bolt."""

from mathutils import Vector

from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box
from kit.panel import bracket

GRADE = "Riot"
GLOW = "#ffa53d"
#         institution green, rusted straps, worn steel, gaps, rivets
COLORS = ("#6b8477", "#4a3830", "#a3a7a2", "#1b1d1f", "#94683f")


def at(x, y, z):
    return FRONT @ Vector((x, y, z))


def bar(p, channel, a, b, r, sides=14):
    """A round bar with a collar at both ends."""
    d = (Vector(b) - Vector(a)).length
    e = min(0.42 / d, 0.2)
    p.turned(channel, at(*a), at(*b), [(0, r * 1.45), (e * 0.7, r * 1.45), (e, r), (1 - e, r), (1 - e * 0.7, r * 1.45), (1, r * 1.45)], sides)


def build():
    p = Part("RiotPlate", (20, 4, 20), seed=9)
    bracket(p)
    p.shared = set()
    with p.group("Black backing"):
        p.slab("Hardware", on(FRONT, -0.6), box(-9.3, -9.3, 9.3, 9.3, 2.2), 1.0, 0.15, both=True)
    with p.group("Frame of four corners and four bars"):
        for t in range(4):
            c = [(9.8, 3.4), (9.8, 7.3), (7.3, 9.8), (3.4, 9.8), (3.4, 7.7), (5.9, 7.0), (7.0, 5.9), (7.7, 3.4)]
            p.slab("Primary", on(FRONT, -0.6, t), p.chipped(c, 2, 0.8), 2.22, 0.42, both=True)
            p.slab("Secondary", on(FRONT, -0.3, t), box(-3.1, 7.8, 3.1, 9.5, 0.3), 1.7, 0.3)
            p.bolt(on(FRONT, 1.52, t), 7.45, 7.45, 0, 0.42)
            scars(p, on(FRONT, 1.62, t, 8.4, 5.2), 0.7, 1.3, 4, "Accent")
    with p.group("Door panel"):
        p.slab("Primary", on(FRONT, 0.3), p.chipped([(-6.6, -5.3), (-5.3, -6.6), (5.3, -6.6), (6.6, -5.3), (6.6, 0.2), (5.9, 0.9), (-5.9, 0.9), (-6.6, 0.2)], 2, 0.8), 0.95, 0.35)
        p.slab("Hardware", on(FRONT, 1.2), box(-5.4, -5.3, 5.4, -4.4, 0.2), 0.12, 0.04)
        for x in (-3.6, -1.2, 1.2, 3.6):
            p.slab("Secondary", on(FRONT, 1.2), [(x - 0.9, -5.2), (x + 0.3, -5.2), (x + 0.9, -4.5), (x - 0.3, -4.5)], 0.26, 0.08)
        scars(p, on(FRONT, 1.25, 0, 0, -3.3), 5.4, 0.8, 9, "Accent")
        # Five days, counted.
        for i in range(5):
            p.slab("Hardware", on(FRONT, 1.18), [(-5.6 + i * 0.5, -4.1), (-5.42 + i * 0.5, -4.1), (-5.38 + i * 0.5, -3.0), (-5.56 + i * 0.5, -3.0)], 0.14, 0.02)
    with p.group("Window with five bars, lit from behind"):
        w = box(-6.6, 1.5, 6.6, 6.8, 1.2)
        p.slab("Glow", on(FRONT, 0.35), box(-5.6, 2.4, 5.6, 5.9, 0.4), 0.15, 0.04)
        p.band("Secondary", FRONT, w, 0, 1.0, 0.35, 1.2)
        for i in range(5):
            x = -4.2 + i * 2.1
            if i == 3:
                p.horn("Accent", [at(x, 2.1, 1.0), at(x + 0.7, 3.4, 1.2), at(x + 0.6, 4.8, 1.2), at(x, 6.2, 1.0)], [0.5], 12)
            else:
                bar(p, "Accent", (x, 2.0, 1.0), (x, 6.3, 1.0), 0.48, 12)
    with p.group("One heavy bolt"):
        p.turned("Accent", at(-4.6, -1.8, 1.35), at(9.0, -1.8, 1.35), [(0, 0.5), (0.02, 0.62), (0.97, 0.62), (1, 0.5)], 14)
        for x in (-2.9, 3.4):
            p.slab("Secondary", on(FRONT, 0.9), box(x - 0.85, -3.0, x + 0.85, -0.6, 0.35), 1.08, 0.25)
        p.slab("Secondary", on(FRONT, 0.9), box(7.4, -3.1, 9.5, -0.5, 0.4), 1.08, 0.25)
    return p
