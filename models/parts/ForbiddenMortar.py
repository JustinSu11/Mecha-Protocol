"""Rain of Ruin: the Forbidden mortar. Three pipes in black slate, with red light that runs down them like rain."""

import math

from mathutils import Matrix

from kit.kit import Part
from kit.mortar import DECK, TUBES, base, pipe
from kit.weapon import around, bottom, collar, cross, top

GRADE = "Forbidden"
GLOW = "#ff1f3d"


def build():
    p = Part("ForbiddenMortar", (16, 20, 20), seed=463)
    base(p, "Carpet", [(-5.2, -7.0), (3.8, -7.2), (5.0, -3.4), (3.6, 0.4), (4.2, 3.0), (0.8, 4.2), (-3.4, 3.6), (-3.9, -1.0)], 1)
    r = p.random
    for k, x in enumerate(TUBES):
        with p.placed(pipe("Carpet", x)):
            collar(p, "Primary", -2.4, -1.2, 1.6, 1.6, 0.5, sides=8, chamfer=0.16)
            collar(p, "Accent", -0.7, -0.1, 1.6, 1.6, 0.22, sides=24)
            # The rain: thin lines that wander down the pipe and join.
            for i in range(7):
                a = math.pi * 2 * i / 7 + k
                start = r.uniform(-1.2, -0.8)
                end = r.uniform(-9.2, -5.4)
                path = []
                for j in range(6):
                    b = a + r.uniform(-0.16, 0.16)
                    path.append((math.cos(b) * 1.68, start + (end - start) * j / 5, math.sin(b) * 1.68))
                p.horn("Glow", path, [0.05, 0.09, 0.13, 0.16, 0.05], 6)
            # Blades of slate around the mouth. The three pipes have them at different heights.
            for i in range(4):
                a = math.pi * (0.25 + i / 2) + (k - 1) * 0.3
                c, s = math.cos(a), math.sin(a)
                tip = (0.75, 0.2, 0.5)[k] - (i % 2) * 0.5
                p.horn("Primary", [(c * 1.8, -4.6, s * 1.8), (c * 2.2, -2.6, s * 2.2), (c * 2.1, -0.8, s * 2.1), (c * 1.9, tip, s * 1.9)], [0.3, 0.75, 0.6, 0.04], 6, 0.35, (-s, 0, c))
    with p.placed(pipe("Carpet")):
        for side, z, shape in ((top, 1.55, [(-4.8, -9.4), (3.6, -8.6), (4.8, -6.2), (1.2, -4.9), (-3.9, -5.4)]), (bottom, -1.55, [(-4.6, -8.8), (4.8, -9.6), (4.2, -5.6), (0.4, -4.7), (-4.8, -6.4)])):
            p.armor("Primary", side(z), shape, 0.8, chips=1)
    # Cracks in the base where the light drains away.
    for s in (1, -1):
        p.slab("Primary", top(DECK - 0.05), [(s * x, s * y) for x, y in [(-6.0, 5.4), (-0.6, 5.4), (-1.5, 7.1), (-0.9, 8.9), (-4.2, 8.9), (-6.0, 6.8)]], 1.0, 0.25)
        p.slab("Primary", top(DECK - 0.05), [(s * x, s * y) for x, y in [(0.1, 5.4), (6.0, 5.4), (6.0, 6.8), (4.2, 8.9), (0.0, 8.9), (-0.7, 7.1)]], 1.35, 0.25)
        crack = [(s * -0.2, s * 5.0, -6.75), (s * -1.0, s * 7.1, -6.7), (s * -0.4, s * 9.0, -6.75)]
        p.horn("Glow", crack, [0.3, 0.4, 0.25], 6)
    # Slabs of slate stand around it like gravestones. None leans the same way.
    for x, y, tall, lean in ((-6.3, -5.4, 4.4, -0.16), (-3.3, -8.0, 2.6, 0.1), (3.6, -7.8, 5.2, -0.08), (6.4, -5.2, 2.2, 0.14), (6.3, 5.6, 0.6, -0.1), (-6.2, 5.7, -1.6, 0.12)):
        m = cross(y + 0.5, x) @ _turn(0.25 * (1 if x * y > 0 else -1))
        p.slab("Primary", m, [(-1.1, -7.4), (1.1, -7.4), (1.0 + lean * 3, tall - 1.6), (lean * 5, tall), (-1.0 + lean * 4, tall - 0.8)], 0.9, 0.22, both=True)
    for x in (-1, 1):
        p.hose([(x * 2.0, -6.6, -6.4), (x * 3.0, -5.8, -4.6), (x * 2.4, -4.6, -3.6)], 0.24)
    return p


def _turn(angle):
    return Matrix.Rotation(angle, 4, "Y")
