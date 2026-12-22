"""Rain of Ruin: the Forbidden mortar. Three black candles that should never be lit together, and the wax has run down over everything."""

import math

from mathutils import Vector

from kit.blend import FLAT, spot
from kit.kit import Part
from kit.mortar import DECK, TUBES, base, gun, pipe
from kit.weapon import SIDES, collar, cross

GRADE = "Forbidden"
STYLE = "Carpet"
GLOW = "#ff3a4a"
#         black wax, blood wax, old silver, black iron, tarnish
COLORS = ("#322c33", "#6e1a24", "#a3a1a8", "#0f0e11", "#77747c")


def drip(p, channel, path, w, thick=0.32, wide=None):
    """Wax that ran down and set in a drop."""
    path = [Vector(q) for q in path]
    p.horn(channel, path, [w * 0.7, w * 0.8, w * 0.75, w], 8, thick, wide)
    end, way = path[-1], (path[-1] - path[-2]).normalized()
    p.turned(channel, end - way * w * 0.6, end + way * w * 1.1, [(0, w * 0.7), (0.4, w), (0.75, w * 0.8), (1, w * 0.25)], 10)


def build():
    p = Part("ForbiddenMortar", (16, 20, 20), seed=523)
    base(p, STYLE)
    with p.group("Three black candles"):
        for x in TUBES:
            with p.placed(pipe(STYLE, x)):
                gun(p, STYLE, "Primary", [(-14.2, 1.4), (-13.8, 1.62), (-0.5, 1.62), (-0.15, 1.68), (0, 1.56)], None, 28)
                p.turned("Glow", (0, -7.3, 0), (0, -0.9, 0), [(0, 1.2), (0.55, 1.2), (0.75, 0.7), (0.9, 0.3), (1, 0.06)], 14)
                collar(p, "Glow", -0.5, -0.2, 1.52, 1.52, 0.2, sides=28, chamfer=0.03)
    with p.group("Wax that ran down"):
        for x in TUBES:
            with p.placed(pipe(STYLE, x)):
                for k in range(8):
                    a = math.tau * k / 8 + p.random.uniform(-0.15, 0.15)
                    long = p.random.uniform(2.0, 6.5)
                    r = 1.66
                    drip(p, "Secondary", [spot(a, 1.6, -0.35), spot(a, r, -0.8 - long * 0.3), spot(a + 0.05, r, -0.8 - long * 0.7), spot(a, r, -0.8 - long)], p.random.uniform(0.3, 0.46), 0.45, (-math.sin(a), 0, math.cos(a)))
    with p.group("Silver cups"):
        for x in TUBES:
            with p.placed(pipe(STYLE, x)):
                p.turned("Accent", (0, -11.0, 0), (0, -8.2, 0), [(0, 1.0), (0.1, 1.66), (0.35, 1.7), (0.6, 1.72), (0.9, 1.74), (1, 1.72), (0.95, 1.5)], 24)
    with p.group("Arms of the candelabra"):
        for _, s in SIDES:
            p.horn("Accent", [(0, -0.8, DECK + 0.4), (s * 2.6, 0.6, DECK + 0.5), (s * 5.2, 2.6, DECK + 1.6), (s * 4.6, 4.2, DECK + 3.6), (s * 3.0, 3.6, DECK + 4.4)], [0.55, 0.6, 0.55, 0.45, 0.25], 10)
        with p.placed(pipe(STYLE)):
            for y in (-3.8,):
                for s in (1, -1):
                    bar = [(-5.4, 1.45 * s), (5.4, 1.45 * s), (5.6, 1.8 * s), (5.0, 2.2 * s), (-5.0, 2.2 * s), (-5.6, 1.8 * s)]
                    p.slab("Hardware", cross(y), bar[::s], 0.9, 0.14, both=True)
    with p.group("Pool of wax on the deck"):
        n = 40
        for y0, k in ((5.0, 1), (-6.0, -1)):
            edge = [(math.cos(math.tau * i / n) * (5.8 + 0.7 * math.sin(i * 1.7) + 0.4 * math.sin(i * 0.9)), y0 + math.sin(math.tau * i / n) * (2.2 + 0.25 * math.sin(i * 2.3))) for i in range(n)]
            c = Vector((0, y0))
            p.loft("Secondary", FLAT, [[(c.x + (x - c.x) * q, c.y + (y - c.y) * q, z) for x, y in edge] for z, q in ((DECK - 0.4, 1), (DECK + 0.15, 1), (DECK + 0.4, 0.93))])
        for x, long in ((-5.0, 1.6), (-3.1, 2.8), (-1.2, 1.4), (0.9, 3.2), (2.7, 1.8), (4.8, 2.6)):
            drip(p, "Secondary", [(x, 7.0, DECK + 0.2), (x, 8.3, DECK - 0.1), (x, 9.0, DECK - 0.9), (x, 9.05, DECK - 0.9 - long)], 0.5, 0.6, (1, 0, 0))
    with p.group("Burnt down candles"):
        for x, y, h, r in ((-5.0, 5.6, 2.6, 0.95), (4.7, 5.9, 1.7, 1.05), (-2.6, 6.4, 1.3, 0.8), (2.2, 6.6, 2.2, 0.75), (-4.4, -6.4, 3.4, 1.1), (0.2, -7.0, 4.4, 1.2), (4.3, -6.3, 2.6, 1.0)):
            p.turned("Primary", (x, y, DECK), (x, y, DECK + h), [(0, r * 1.25), (0.12, r * 1.02), (0.9, r), (1, r * 0.86), (0.93, r * 0.6)], 18)
            p.turned("Glow", (x, y, DECK + h - 0.4), (x, y, DECK + h + 1.3), [(0, r * 0.3), (0.25, r * 0.42), (0.5, r * 0.3), (0.8, r * 0.12), (1, 0.03)], 10)
    with p.group("Seal on the front"):
        p.turned("Accent", (0, 8.7, -5.6), (0, 9.25, -5.6), [(0, 1.0), (0.5, 1.0), (1, 0.8)], 24)
        for k in range(3):
            a = math.pi / 2 + math.tau * k / 3
            u, v = (math.cos(a) * 0.72, math.sin(a) * 0.72), (math.cos(a + math.tau / 3) * 0.72, math.sin(a + math.tau / 3) * 0.72)
            p.bent("Glow", [(u[0], 9.27, -5.6 + u[1]), (v[0], 9.27, -5.6 + v[1])], [0.14, 0.14], 0.12, (v[1] - u[1], 0, -(v[0] - u[0])), 0.02)
    return p
