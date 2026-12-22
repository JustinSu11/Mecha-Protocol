"""Last Rites: the Extinction repair beam. A cemetery angel folds its wings around a tomb and keeps one light burning."""

import math

from mathutils import Vector

from kit.blend import FLAT, scars, spot
from kit.kit import Part, box
from kit.mender import coil, ingot
from kit.seeker import base
from kit.weapon import SIDES, cross, right, top

GRADE = "Extinction"
GLOW = "#9fd0ff"
#         gray marble, lichen, old bronze, black, dried rose
COLORS = ("#a6a8a1", "#6f7862", "#8d7748", "#1b1b1d", "#9c4b45")


def build():
    p = Part("ExtinctionRepairBeam", (8, 20, 8), seed=1103)
    base(p, scratch="Secondary", back=-6.0, cuts=())
    with p.group("Bronze coil"):
        coil(p, "Accent", 4.1, 6.3, 2.05, 4)
    with p.group("Stone collar"):
        p.turned("Primary", (0, 3.9, 0), (0, 4.5, 0), [(0, 2.4), (0.3, 3.0), (0.7, 3.0), (1, 2.5)], 24)
        p.turned("Primary", (0, 6.1, 0), (0, 7.0, 0), [(0, 2.3), (0.3, 2.75), (0.6, 2.75), (1, 2.0)], 24)
    with p.group("Bud of five petals"):
        for i in range(5):
            a = math.tau * i / 5 + math.pi / 2
            side = (-math.sin(a), 0, math.cos(a))
            p.bent("Primary", [spot(a, 1.5, 6.6), spot(a, 2.45, 7.6), spot(a, 2.35, 8.7), spot(a, 1.55, 9.6), spot(a, 1.8, 9.85)], [1.0, 1.65, 1.4, 0.6, 0.08], 0.26, side, 0.07)
    with p.group("The last light"):
        p.turned("Hardware", (0, 6.8, 0), (0, 7.6, 0), [(0, 0.8), (0.7, 0.8), (1, 0.45)], 16)
        p.horn("Glow", [(0, 7.4, 0), (0, 8.1, 0.05), (0.05, 8.9, 0.1), (0, 9.7, 0)], [0.42, 0.85, 0.55, 0.04], 14)
    with p.group("Tomb"):
        ingot(p, "Primary", [(-9.7, 2.4, -3.9, -1.7), (-9.4, 2.7, -3.95, -1.5), (-4.6, 2.7, -3.95, -1.5), (-4.3, 2.4, -3.9, -1.7)], 0.3)
        ingot(p, "Accent", [(-9.75, 2.6, -2.1, -1.55), (-9.6, 2.85, -2.2, -1.45), (-4.5, 2.85, -2.2, -1.45), (-4.35, 2.6, -2.1, -1.55)], 0.15)
        for x in (-1.5, 0, 1.5):
            p.slab("Secondary", cross(-9.6, x, -3.0), box(-0.5, -0.55, 0.5, 0.55, 0.2), 0.22, 0.05)
    with p.group("Robe with folds"):
        rings = []
        for z, w, l in ((-1.6, 2.3, 2.3), (-0.6, 2.05, 2.0), (0.4, 2.2, 1.8), (1.1, 1.9, 1.5), (1.6, 1.0, 1.0)):
            ring = []
            for i in range(28):
                a = math.tau * i / 28
                fold = 1 + (0.07 if i % 2 else -0.05) * (1.0 if z < 1 else 0.2)
                ring.append((math.cos(a) * w * fold, -6.7 + math.sin(a) * l * fold, z))
            rings.append(ring)
        p.loft("Primary", FLAT, rings)
    with p.group("Head under a hood"):
        rings = []
        for y, w, lo, hi in ((-8.35, 1.5, 0.75, 3.75), (-7.9, 1.72, 0.7, 3.92), (-6.6, 1.65, 0.7, 3.85), (-5.6, 1.2, 0.8, 3.2), (-5.1, 0.5, 1.2, 2.4)):
            m, h = (lo + hi) / 2, (hi - lo) / 2
            rings.append([(math.cos(math.tau * i / 22) * w, y, m + math.sin(math.tau * i / 22) * h) for i in range(22)])
        p.loft("Primary", FLAT, rings)
        p.turned("Hardware", (0, -8.2, 2.2), (0, -8.42, 2.2), [(0, 1.2), (1, 1.15)], 22)
        scars(p, right(1.64, -7.1, 2.4), 0.5, 0.4, 3, "Secondary")
    with p.group("Stone face with closed eyes"):
        rings = []
        for y, w, lo, hi in ((-8.3, 1.02, 0.95, 3.35), (-8.75, 1.0, 0.98, 3.25), (-9.1, 0.78, 1.15, 3.0), (-9.3, 0.42, 1.5, 2.6)):
            m, h = (lo + hi) / 2, (hi - lo) / 2
            rings.append([(math.cos(math.tau * i / 20) * w, y, m + math.sin(math.tau * i / 20) * h) for i in range(20)])
        p.loft("Primary", FLAT, rings)
        p.horn("Primary", [(0, -9.1, 2.75), (0, -9.38, 2.2), (0, -9.42, 1.95)], [0.08, 0.12, 0.15], 8)
        p.bent("Hardware", [(-0.28, -9.24, 1.55), (0, -9.36, 1.5), (0.28, -9.24, 1.55)], [0.08, 0.18, 0.08], 0.16, (0, 0, 1), 0.02)
        for _, s in SIDES:
            p.bent("Hardware", [(s * 0.18, -9.36, 2.46), (s * 0.45, -9.26, 2.28), (s * 0.74, -9.0, 2.46)], [0.08, 0.2, 0.08], 0.24, (0, 0, 1), 0.02)
    with p.group("Folded hands"):
        for _, s in SIDES:
            p.horn("Primary", [(s * 1.95, -7.6, 0.5), (s * 1.75, -8.6, -0.7), (s * 0.55, -9.0, -0.9)], [0.55, 0.52, 0.36], 10)
            p.bent("Primary", [(s * 0.2, -9.0, -1.1), (s * 0.18, -9.15, -0.2), (s * 0.08, -9.1, 0.75)], [0.6, 0.62, 0.2], 0.3, (0, 1, 0), 0.08)
    with p.group("Two folded wings"):
        for _, s in SIDES:
            for row, (n, z0, y0, long) in enumerate(((5, 2.2, -5.0, 4.4), (4, 2.6, -4.9, 3.1), (3, 2.9, -4.8, 1.9))):
                for k in range(n):
                    t = k / max(n - 1, 1)
                    root = Vector((s * (2.55 + row * 0.34), y0 - 0.1 * k, z0 - t * (3.4 - row * 0.5)))
                    tip = root + Vector((s * (0.25 - 0.12 * row), -long * (1 - 0.32 * t), -1.3 + 0.7 * t))
                    tip.y = max(tip.y, -9.85)
                    p.bent("Primary" if (k + row) % 4 else "Secondary", [root, root.lerp(tip, 0.5), root.lerp(tip, 0.85), tip], [1.0, 1.15, 0.85, 0.12], 0.32, (0, 0.35, 0.94), 0.06)
            p.horn("Primary", [(s * 1.9, -4.7, 2.9), (s * 3.1, -4.7, 2.6), (s * 3.45, -4.75, 1.0), (s * 3.3, -4.8, -1.4)], [0.5, 0.62, 0.55, 0.3], 8)
    with p.group("Wreath of dried roses"):
        for i in range(9):
            a = math.tau * i / 9
            q = Vector((math.cos(a) * 0.95, 0.3 + math.sin(a) * 1.5, 3.58))
            p.ball("Detail" if i % 3 == 0 else "Secondary", q, 0.36, 8)
        p.loop("Secondary", [Vector((math.cos(math.tau * i / 20) * 0.95, 0.3 + math.sin(math.tau * i / 20) * 1.5, 3.5)) for i in range(20)], 0.22, 8)
    with p.group("Name plate, worn blank"):
        p.slab("Accent", top(3.42, -2.7), box(-1.0, -0.6, 1.0, 0.6, 0.15), 0.2, 0.04)
        p.slab("Hardware", top(3.6, -2.7), box(-0.7, -0.1, 0.3, 0.1), 0.06, 0.01)
    return p
