"""Hush: the God EMP. A raised finger of light in the opening under the dome, on a hand of marble, with a closed veil around the rest."""

import math

from mathutils import Matrix, Vector

from kit.block import TOP, on
from kit.emp import base, circle
from kit.kit import Part

GRADE = "God"
GLOW = "#fff1cf"


def build():
    p = Part("GodEmp", (14, 14, 14), seed=1311)
    base(p, "EMP")
    # The veil: folds of marble that hang from the dome on every side but the front.
    count = 22
    for i in range(count):
        a = math.pi / 2 + math.radians(48) + math.radians(264) * i / (count - 1)
        c, s = math.cos(a), math.sin(a)
        r = 5.75 if i % 2 else 5.3
        p.horn("Primary", [(c * r, s * r, 1.4), (c * (r - 0.15), s * (r - 0.15), -1.6), (c * (r + 0.1), s * (r + 0.1), -4.9)], [0.62, 0.66, 0.78], 8, 0.75, (-s, c, 0))
        if i % 2:
            p.ball("Accent", (c * 5.9, s * 5.9, -5.0), 0.42, 10)
    # A gold rope ties the veil back on both sides of the opening.
    for k in (1, -1):
        a = math.pi / 2 + k * math.radians(46)
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 6.1, s * 6.1, 1.0), (c * 6.3, s * 6.3, -1.2), (c * 6.0, s * 6.0, -3.0), (c * 6.2, s * 6.2, -4.6)], [0.3, 0.24, 0.3, 0.12], 8)
        for z in (-1.2, -3.0):
            p.ball("Accent", (c * 6.15, s * 6.15, z), 0.42, 10)
    # The hand: a wrist out of the foot, a palm, three bent fingers, a thumb and the finger that is raised.
    y = 4.6
    p.turned("Accent", (0, y, -5.0), (0, y, -4.2), [(0, 1.25), (0.3, 1.45), (0.7, 1.45), (1, 1.2)], 20)
    with p.placed(Matrix.Translation((0.2, 0, -1.45))):
        p.horn("Primary", [(0, y, -3.3), (0, y, -2.9), (0, y, -2.2), (0, y, -1.4)], [0.95, 1.0, 1.3, 1.15], 12, 0.6, (1, 0, 0))
        p.horn("Glow", [(-0.75, y, -1.7), (-0.75, y, -0.2), (-0.75, y + 0.05, 1.2), (-0.75, y + 0.1, 2.35)], [0.46, 0.44, 0.4, 0.22], 12)
        for k in range(3):
            x = -0.05 + k * 0.62
            top = -0.75 - k * 0.14
            p.horn("Primary", [(x, y, -1.7), (x, y + 0.2, top), (x, y + 0.95, top - 0.1), (x, y + 1.05, top - 1.0), (x, y + 0.6, top - 1.35)], [0.36, 0.36, 0.34, 0.31, 0.22], 10)
        p.horn("Primary", [(-1.1, y, -2.9), (-1.5, y + 0.6, -2.2), (-0.8, y + 1.2, -1.75), (0.1, y + 1.35, -1.7)], [0.42, 0.4, 0.35, 0.22], 10)
    # Petals of marble with gold ribs on the dome, and three thin arcs above the finger.
    for i in range(10):
        a = math.tau * (i + 0.5) / 10
        if abs(a - math.pi / 2) < 0.4:
            continue
        points = []
        for t in (0.02, 0.3, 0.6, 0.9, 1.2):
            points.append((math.cos(a) * 6.0 * math.cos(t), math.sin(a) * 6.0 * math.cos(t), 1.7 + 3.8 * math.sin(t)))
        p.horn("Primary", points, [1.25, 1.35, 1.1, 0.75, 0.15], 8, 0.3, (-math.sin(a), math.cos(a), 0))
        p.horn("Accent", [Vector(q) * 1.035 for q in points], [0.18, 0.18, 0.16, 0.12, 0.05], 6)
    for r in (0.9, 1.6, 2.3):
        arc = []
        for i in range(15):
            turn = math.radians(10 + 160 * i / 14)
            x, z = math.cos(turn) * r, 2.1 + math.sin(turn) * r
            arc.append((x, 5.92 * math.sqrt(1 - (x / 5.9) ** 2 - ((z - 1.6) / 3.7) ** 2), z))
        p.horn("Accent", arc, [0.15], 6)
    p.band("Accent", on(TOP, 5.2), circle(1.9, 24), 0, 0.45, 0, 0.5)
    return p
