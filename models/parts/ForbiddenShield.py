"""Untouchable: the Forbidden shield. A jellyfish drifts over its own foot. Nobody who touched one of its arms has done it twice."""

import math

from mathutils import Vector

from kit.block import TOP
from kit.dish import base
from kit.kit import Part

GRADE = "Forbidden"
GLOW = "#ff5f7e"
#         deep wine, dark flesh, pale bell, black, bone pink
COLORS = ("#5a1e34", "#331826", "#b98a90", "#121115", "#d9aeb0")


def ring(r, z, n=32, wave=0.0, waves=16):
    return [(math.cos(a) * (r + wave * math.cos(a * waves)), math.sin(a) * (r + wave * math.cos(a * waves)), z) for a in (math.tau * i / n for i in range(n))]


def build():
    p = Part("ForbiddenShield", (14, 14, 14), seed=98)
    base(p)
    p.shared = set()
    bell = [(6.1, 1.9), (6.35, 2.6), (5.95, 3.9), (4.9, 5.2), (3.2, 6.2), (1.4, 6.75), (0.3, 6.85)]
    with p.group("Bell"):
        inside = [(0.3, 5.0), (2.8, 4.6), (4.6, 3.6), (5.5, 2.4), (5.8, 1.9)]
        flat = TOP.copy()
        flat.identity()
        p.loft("Primary", flat, [ring(r, z) for r, z in inside + bell])
    with p.group("Sixteen stripes over the bell"):
        for i in range(16):
            a = math.tau * i / 16
            path = [Vector((math.cos(a) * r, math.sin(a) * r, z)) + Vector((math.cos(a), math.sin(a), 0.6)) * 0.05 for r, z in bell[1:-1]]
            p.horn("Accent", path, [0.34, 0.3, 0.2, 0.08] if i % 2 else [0.26, 0.2, 0.06], 6, 0.5, (-math.sin(a), math.cos(a), 0))
    with p.group("Ring of light under the rim"):
        flat = TOP.copy()
        flat.identity()
        p.loft("Glow", flat, [ring(r, z, 48, 0.12, 16) for r, z in ((5.75, 1.95), (6.15, 1.95), (6.15, 1.55), (5.75, 1.55), (5.75, 1.95))], False)
    with p.group("Heart that glows"):
        p.turned("Glow", (0, 0, 1.4), (0, 0, 4.9), [(0, 0.5), (0.2, 1.5), (0.5, 1.9), (0.8, 1.6), (1, 1.0)], 20)
        for i in range(8):
            a = math.tau * i / 8
            q = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((1.0, 1.3), (1.85, 2.4), (2.05, 3.4), (1.6, 4.7))]
            p.horn("Secondary", q, [0.3, 0.26, 0.26, 0.3], 8)
    with p.group("Trunk and four curled arms"):
        p.turned("Secondary", (0, 0, -3.0), (0, 0, 1.9), [(0, 2.7), (0.12, 2.5), (0.3, 1.5), (0.6, 1.15), (0.85, 1.3), (1, 1.7)], 18)
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            path = []
            for k in range(8):
                t = k / 7
                r, b = 1.4 + 1.9 * math.sin(t * 2.6), a + t * 1.5
                path.append((math.cos(b) * r, math.sin(b) * r, 1.8 - t * 4.4))
            p.horn("Accent", path, [0.75, 0.6, 0.62, 0.45, 0.4, 0.2], 8, 0.6)
    with p.group("Twelve stinging threads"):
        for i in range(12):
            a = math.tau * (i + 0.25) / 12
            side = 1 if i % 2 else -1
            low = (-3.2, -4.4, -2.0)[i % 3]
            path = []
            for k in range(6):
                t = k / 5
                b, r = a + side * 0.12 * math.sin(t * 7), 5.95 - 0.7 * math.sin(t * 2.4)
                path.append((math.cos(b) * r, math.sin(b) * r, 1.8 + (low - 1.8) * t))
            p.horn("Primary", path, [0.24, 0.2, 0.17, 0.12], 6)
            p.ball("Glow", path[-1], 0.27, 8)
    with p.group("Black foot with the light strip"):
        p.turned("Hardware", (0, 0, -3.2), (0, 0, -1.9), [(0, 3.4), (0.3, 3.6), (0.7, 3.3), (1, 2.2)], 20)
        p.turned("Glow", (0, 0, -2.75), (0, 0, -2.5), [(0, 3.45), (0.2, 3.62), (0.8, 3.62), (1, 3.4)], 24)
    return p
