"""Plague of Locusts: the Cataclysm seeker. A locust sits on the gun, and its eye of glowing facets is as big as the gun itself."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT, scars_on
from kit.kit import Part, box
from kit.seeker import barrel, base, bowl
from kit.weapon import SIDES, top

GRADE = "Cataclysm"
GLOW = "#c9f031"
#         locust green, straw, red brown, black, pale vein
COLORS = ("#76813a", "#c09a45", "#7d3d22", "#191914", "#ddd29b")


def build():
    p = Part("CataclysmSeeker", (8, 20, 8), seed=902)
    base(p, high=3.0, cuts=(), back=-6.5)
    with p.group("Barrel through the eye"):
        barrel(p, "Hardware", [(4.6, 1.0), (8.7, 0.85), (8.9, 1.02), (9.8, 1.02), (10, 0.9)], 0.5)
    with p.group("Head"):
        bowl(p, "Primary", ((3.9, 2.3), (4.4, 3.2), (5.6, 3.7), (6.9, 3.75), (7.2, 3.6)), 0.6)
        p.bent("Secondary", [(-2.0, 4.6, 2.75), (-1.2, 6.0, 3.65), (0, 6.3, 3.78), (1.2, 6.0, 3.65), (2.0, 4.6, 2.75)], [0.6, 0.9, 1.0, 0.9, 0.6], 0.25, (0, 1, 0.2), 0.06)
        scars_on(p, lambda u, v: Vector((math.cos(u) * 3.72, v, math.sin(u) * 3.72)), (0.2, 0.9), (5.8, 6.7), 4)
    with p.group("Eye with 39 facets"):
        p.turned("Accent", (0, 5.0, 0), (0, 7.5, 0), [(0, 2.95), (0.6, 2.95), (0.72, 2.5), (0.88, 1.8), (1, 1.1)], 36)
        for r, count in ((1.4, 9), (2.05, 13), (2.65, 17)):
            y = 7.5 - 0.31 * (r - 0.9) ** 2
            for i in range(count):
                a = math.tau * (i + (0.5 if count == 13 else 0)) / count
                c = Vector((math.cos(a) * r, y, math.sin(a) * r))
                way = Vector((math.cos(a) * 0.6 * (r - 0.9), 1, math.sin(a) * 0.6 * (r - 0.9))).normalized()
                p.turned("Glow", c - way * 0.4, c + way * 0.2, [(0, 0.36), (0.75, 0.36), (1, 0.18)], 6)
    with p.group("Jaws and feelers"):
        for _, s in SIDES:
            p.horn("Accent", [(s * 2.3, 6.2, -3.0), (s * 2.3, 8.3, -3.1), (s * 0.7, 9.7, -2.3)], [0.75, 0.65, 0.06], 6, 0.7, (0, 0, 1))
            p.horn("Accent", [(s * 1.4, 5.8, 3.4), (s * 2.0, 7.8, 3.8), (s * 2.9, 9.9, 3.5)], [0.3, 0.2, 0.07], 8)
    with p.group("Belly in six rings"):
        for k in range(6):
            y1, w = -4.2 - k * 0.93, 2.35 - k * 0.27
            y0 = y1 - 1.05
            rings = []
            for y, d in ((y0, -0.35), (y0 + 0.25, -0.05), (y1 - 0.1, 0.0), (y1, -0.25)):
                rings.append([(a, y, b + 0.05 + k * 0.05) for a, b in box(-(w + d), -(w + d) * 1.15, w + d, (w + d) * 1.15, w * 0.6)])
            p.loft("Secondary" if k % 2 == 0 else "Primary", FLAT, rings)
    with p.group("Two folded wings"):
        for _, s in SIDES:
            wing = [(0.05, -2.9), (1.4, -2.2), (2.5, -5.0), (2.6, -8.0), (1.6, -9.75), (0.3, -9.4)]
            place = Matrix.Translation((0, 0, 3.45)) @ Matrix.Rotation(s * 0.34, 4, "Y") @ top(0)
            outline = [(x, y) for x, y in wing][::-1] if s > 0 else [(-x, y) for x, y in wing]
            p.slab("Primary", place, outline, 0.4, 0.1, both=True)
            for k in range(4):
                a, b = (s * 0.35, -3.4 - k * 0.5, 0.42), (s * (2.35 - k * 0.45), -5.6 - k * 1.25, 0.42)
                p.turned("Detail", place @ Vector(a), place @ Vector(b), [(0, 0.13), (1, 0.07)], 6)
    with p.group("Collar over the back"):
        rings = [[(x, y, z) for x, z in ((-1.7, 2.4), (1.7, 2.4), (1.75, 3.0), (0.6, h), (-0.6, h), (-1.75, 3.0))] for y, h in ((-3.3, 3.75), (-2.6, 3.95), (1.4, 3.9), (3.3, 3.6), (3.8, 3.1))]
        p.loft("Accent", FLAT, rings)
        p.turned("Secondary", (0, -3.0, 3.86), (0, 3.2, 3.6), [(0, 0.12), (0.5, 0.14), (1, 0.08)], 6)
    with p.group("Two jumping legs"):
        for _, s in SIDES:
            hip, knee, foot = Vector((s * 2.6, -4.6, -1.6)), Vector((s * 3.2, -9.1, 1.4)), Vector((s * 3.3, -4.6, -3.6))
            p.horn("Primary", [hip, hip.lerp(knee, 0.35), hip.lerp(knee, 0.7), knee], [0.8, 1.25, 0.8, 0.5], 8, 0.55, (0, 0.55, 0.83))
            for k in range(4):
                c = hip.lerp(knee, 0.2 + k * 0.14) + Vector((s * 0.55, 0, 0))
                p.bent("Accent", [c + Vector((0, -0.35, -0.55)), c + Vector((s * 0.12, 0.1, 0)), c + Vector((0, -0.35, 0.55))], [0.12, 0.26, 0.12], 0.14, (0, 1, 0.3), 0.03)
            p.turned("Secondary", knee - Vector((0.6, 0, 0)), knee + Vector((0.6, 0, 0)), [(0, 0.5), (0.2, 0.72), (0.8, 0.72), (1, 0.5)], 14)
            p.horn("Accent", [knee, knee.lerp(foot, 0.5) + Vector((0, 0, -0.2)), foot], [0.42, 0.36, 0.24], 6)
            for k in range(5):
                c = knee.lerp(foot, 0.25 + k * 0.14) + Vector((0, 0, -0.15))
                p.horn("Accent", [c, c + Vector((0, -0.35, -0.45)), c + Vector((0, -0.45, -0.85))], [0.18, 0.11, 0.02], 6)
            p.horn("Accent", [foot, foot + Vector((-s * 0.5, 0.2, 0.1)), Vector((s * 1.6, -4.3, -2.6))], [0.24, 0.3, 0.3], 6)
    return p
