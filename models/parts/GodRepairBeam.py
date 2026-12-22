"""Aqua Vitae: the God repair beam. A still for the water of life: a round pot over a brick fire, a swan neck, and a tank of spirit."""

import math

from mathutils import Vector

from kit.blend import FLAT, scars_on, spot
from kit.kit import Part, box
from kit.mender import ingot
from kit.seeker import base
from kit.weapon import SIDES

GRADE = "God"
GLOW = "#86e6a8"
#         polished pewter, fire brick, copper, dark iron, brass
COLORS = ("#b7bdbb", "#93503c", "#b8703f", "#1c2022", "#d0a650")
C, R = Vector((0, -6.55, 0.35)), 3.08


def build():
    p = Part("GodRepairBeam", (8, 20, 8), seed=1203)
    base(p, back=-5.0)
    with p.group("Tank of glowing spirit"):
        p.turned("Glow", (0, 5.0, 0), (0, 8.2, 0), [(0, 2.75), (1, 2.75)], 36)
    with p.group("Pewter tank ends"):
        p.turned("Primary", (0, 4.2, 0), (0, 5.3, 0), [(0, 2.2), (0.3, 3.0), (0.8, 3.1), (1, 2.9)], 36)
        p.turned("Primary", (0, 7.9, 0), (0, 9.2, 0), [(0, 2.9), (0.15, 3.1), (0.4, 3.0), (0.75, 2.1), (1, 1.2)], 36)
    with p.group("Copper hoops and ribs"):
        for y in (5.2, 6.6, 8.0):
            p.loft("Accent", FLAT, [[tuple(spot(math.tau * i / 36, r, y + d)) for i in range(36)] for d, r in ((-0.28, 2.7), (-0.28, 3.05), (-0.16, 3.2), (0.16, 3.2), (0.28, 3.05), (0.28, 2.7))])
        for i in range(6):
            a = math.tau * (i + 0.5) / 6
            p.turned("Accent", spot(a, 2.95, 5.0), spot(a, 2.95, 8.2), [(0, 0.22), (1, 0.22)], 8)
    with p.group("Closed tap"):
        p.turned("Accent", (0, 9.0, 0), (0, 10, 0), [(0, 1.15), (0.3, 1.15), (0.4, 0.7), (0.7, 0.7), (0.8, 0.9), (1, 0.4)], 20)
        p.turned("Detail", (-1.3, 9.45, 0), (1.3, 9.45, 0), [(0, 0.3), (0.1, 0.36), (0.2, 0.2), (0.8, 0.2), (0.9, 0.36), (1, 0.3)], 10)
    with p.group("Round pot"):
        steps = [math.pi * (i + 0.5) / 12 for i in range(12)]
        p.turned("Primary", C - Vector((0, 0, R * 0.85)), C + Vector((0, 0, R * 0.85)), [((1 - math.cos(x)) / 2, math.sin(x) * R) for x in steps], 32)
        scars_on(p, lambda u, v: C + Vector((math.cos(u) * math.cos(v) * R, math.sin(u) * math.cos(v) * R, math.sin(v) * R * 0.85)), (-1.0, -0.4), (0.3, 0.7), 4, "Accent")
        p.turned("Accent", C + Vector((0, 0, -0.45)), C + Vector((0, 0, 0.0)), [(0, R + 0.02), (0.2, R + 0.18), (0.8, R + 0.18), (1, R + 0.02)], 32)
        for i in range(16):
            a = math.tau * i / 16
            q = C + Vector((math.cos(a) * (R + 0.14), math.sin(a) * (R + 0.14), -0.22))
            p.turned("Detail", q, q + Vector((math.cos(a), math.sin(a), 0)) * 0.14, [(0, 0.15), (1, 0.08)], 8)
    with p.group("Three round windows"):
        for way in ((1, -0.15, 0.35), (-1, -0.15, 0.35), (0, -1, 0.35)):
            w = Vector(way).normalized()
            q = C + Vector((w.x * R, w.y * R, w.z * R * 0.85))
            p.turned("Detail", q - w * 0.35, q + w * 0.22, [(0, 1.05), (0.6, 1.08), (1, 0.92), (1, 0.7), (0.7, 0.66)], 24)
            p.turned("Glow", q - w * 0.3, q + w * 0.05, [(0, 0.7), (1, 0.62)], 20)
    with p.group("Swan neck"):
        p.turned("Accent", C + Vector((0, 0, 2.2)), C + Vector((0, 0, 3.0)), [(0, 1.7), (0.4, 1.5), (0.7, 1.1), (1, 0.85)], 24)
        p.horn("Accent", [(0, -6.6, 3.1), (0, -5.6, 3.33), (0, -4.0, 3.35), (0, 0.0, 3.35), (0, 3.2, 3.35), (0, 4.5, 3.1), (0, 4.9, 2.2)], [0.62, 0.6, 0.56, 0.52, 0.5], 14)
        for y in (-3.2, 0.2, 3.2):
            p.turned("Detail", (0, y - 0.3, 3.35), (0, y + 0.3, 3.35), [(0, 0.6), (0.15, 0.62), (0.85, 0.62), (1, 0.6)], 14)
    with p.group("Brick fire box"):
        for row in range(2):
            z = -3.9 + row * 0.85
            for i in range(12):
                a0, a1 = (math.tau * (i + k + row * 0.5) / 12 for k in (0.03, 0.97))
                rings = []
                for h, d in ((0.0, 0.06), (0.07, 0), (0.73, 0), (0.8, 0.06)):
                    far = 3.3 - d
                    rings.append([(math.cos(t) * r, -6.6 + math.sin(t) * r, z + h) for t, r in ((a0, far), ((a0 + a1) / 2, far), (a1, far), (a1, 2.2), (a0, 2.2))])
                p.loft("Secondary", FLAT, rings)
        p.turned("Hardware", (0, -6.6, -3.8), (0, -6.6, -1.9), [(0, 2.5), (1, 2.5)], 24)
    with p.group("Spirit safe under the shell"):
        ingot(p, "Accent", [(4.1, 0.9, -3.95, -3.0), (4.3, 1.1, -3.95, -2.9), (6.0, 1.1, -3.95, -2.9), (6.2, 0.9, -3.95, -3.0)], 0.2)
        for _, s in SIDES:
            p.loft("Glow", FLAT, [[(s * (1.0 + d), a, b) for a, b in (box(4.6, -3.75, 5.7, -3.15, 0.1) if s > 0 else box(4.6, -3.75, 5.7, -3.15, 0.1)[::-1])] for d in (0, 0.16)])
    with p.group("Black core with the light strip"):
        ingot(p, "Hardware", [(3.9, 1.7, -2.4, 2.4), (4.5, 1.7, -2.4, 2.4)], 0.6)
    return p
