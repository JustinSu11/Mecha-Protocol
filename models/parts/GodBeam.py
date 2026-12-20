"""Pillar of Heaven: the God beam. Two fluted marble pillars that lie side by side, with light in every groove."""

import math

from mathutils import Vector

from kit.block import BACK, BOTTOM, FRONT, TOP, on
from kit.kit import Part, box
from kit.panel import spine

GRADE = "God"
GLOW = "#ffe9a8"


def build():
    p = Part("GodBeam", (40, 12, 8), seed=773)
    spine(p)
    for y in (1, -1):
        c = Vector((0, y * 3.75, 0))
        # The shaft is thickest in the middle, as on a temple.
        shaft = [(0, 1.5), (0.02, 1.62), (0.5, 1.8), (0.98, 1.62), (1, 1.5)]
        p.turned("Primary", c + Vector((-16.2, 0, 0)), c + Vector((16.2, 0, 0)), shaft, 24)
        for i in range(12):
            a = math.pi * i / 6
            out = Vector((0, math.cos(a), math.sin(a)))
            # Ribs of marble. Between them the light lies deeper.
            q = [c + Vector((x, 0, 0)) + out * r for x, r in ((-15.6, 1.6), (0, 1.84), (15.6, 1.6))]
            p.horn("Primary", q, [0.26, 0.3, 0.26], 6)
            a += math.pi / 12
            out = Vector((0, math.cos(a), math.sin(a)))
            if out.y * y > -0.3:
                q = [c + Vector((x, 0, 0)) + out * r for x, r in ((-15.0, 1.62), (0, 1.82), (15.0, 1.62))]
                p.horn("Glow", q, [0.05, 0.17, 0.05], 6)
        for s in (1, -1):
            # Base and capital: three rings and a square slab, with a scroll.
            rings = [(0, 1.7), (0.1, 2.15), (0.28, 2.15), (0.36, 1.8), (0.5, 1.8), (0.6, 2.2), (0.85, 2.2), (1, 1.9)]
            p.turned("Accent", c + Vector((s * 15.2, 0, 0)), c + Vector((s * 17.6, 0, 0)), rings, 24)
            p.slab("Primary", on(TOP, -3.3, 0, s * 18.4, y * 3.9), box(-1.1, -1.9, 1.1, 1.9, 0.3), 6.6, 0.3, both=True)
            for z in (1, -1):
                p.slab("Primary", on(TOP, z * 3.1 - 0.5, 0, s * 18.2, y * 3.9), box(-1.5, -2.05, 1.5, 2.05, 0.35), 1.0, 0.25, both=True)
            p.slab("Accent", on(FRONT if y > 0 else BACK, 5.6, 0, s * y * 18.4), [(0, -1.7), (0.75, 0), (0, 1.7), (-0.75, 0)], 0.38, 0.15)
            for z in (1, -1):
                curl = []
                for i in range(9):
                    t, r = i * math.pi / 4, 1.25 - i * 0.125
                    curl.append(Vector((s * (17.2 + math.sin(t) * r), y * 5.6, z * (1.9 + math.cos(t) * r))))
                p.horn("Accent", curl, [0.38, 0.38, 0.38, 0.36, 0.34, 0.32, 0.3, 0.3, 0.3], 8)
        for x in (-8.2, 8.2):
            p.turned("Accent", c + Vector((x - 0.6, 0, 0)), c + Vector((x + 0.6, 0, 0)), [(0, 1.85), (0.2, 2.2), (0.8, 2.2), (1, 1.85)], 24)
    # Golden clasps hold the pillars together, with a leaf on each.
    for x in (-8.2, 8.2, -5.0, 5.0):
        for face in (TOP, BOTTOM):
            wide = abs(x) > 6
            p.slab("Accent" if wide else "Primary", on(face, 1.6, 0, x), box(-0.7, -3.7, 0.7, 3.7, 0.2), 1.3, 0.2, both=True)
            if wide:
                for s in (1, -1):
                    leaf = [(x, s * 0.6, 3.0), (x, s * 2.2, 3.5), (x, s * 4.4, 2.9)]
                    z = 1 if face is TOP else -1
                    p.horn("Primary", [Vector((u, v, w * z)) for u, v, w in leaf], [0.5, 0.9, 0.06], 6, 0.35, Vector((1, 0, 0)))
    return p
