"""Falconer: the Siege seeker. The eye of a hawk as big as the gun, with its brow, its beak and the leather straps it was tied with."""

import math

from mathutils import Vector

from kit.blend import FLAT, scars, scars_on, spot
from kit.kit import Part, box, frame
from kit.seeker import barrel, base, bowl
from kit.weapon import SIDES, left, right, top

GRADE = "Siege"
GLOW = "#ffab2e"
#         hawk brown, beak yellow, cream breast, black, red leather
COLORS = ("#74492a", "#d8a52b", "#cdbb95", "#1c1917", "#94382a")


def feather(p, channel, root, tip, wide, out, thick=0.28):
    """One feather that narrows to a point."""
    a, b = Vector(root), Vector(tip)
    side = (b - a).cross(Vector(out)).normalized()
    p.bent(channel, [a, a.lerp(b, 0.55), a.lerp(b, 0.85), b], [wide * 0.8, wide, wide * 0.7, 0.12], thick, side, 0.06)


def build():
    p = Part("SiegeSeeker", (8, 20, 8), seed=602)
    base(p, scratch="Accent", back=-8.0)
    with p.group("Barrel through the pupil"):
        barrel(p, "Hardware", [(4.6, 1.1), (8.6, 0.85), (8.8, 1.0), (9.8, 1.0), (10, 0.9)], 0.5)
    with p.group("Feathered head"):
        p.turned("Primary", (0, 3.9, 0), (0, 6.9, 0), [(0, 2.7), (0.18, 3.2), (0.6, 3.9), (0.85, 3.95), (1, 3.7)], 14)
        for i in range(14):
            a = math.tau * (i + 0.5) / 14
            if 0.3 < a % math.pi < math.pi - 0.3 and math.sin(a) > 0:
                continue
            feather(p, "Accent" if i % 2 else "Primary", spot(a, 3.72, 6.5), spot(a, 2.7, 3.7), 1.5, spot(a, 1, 0), 0.24)
    with p.group("Yellow ring around the eye"):
        bowl(p, "Secondary", ((5.0, 3.0), (6.6, 3.6), (7.3, 3.6), (7.8, 3.3)), 0.55)
    with p.group("Glowing iris"):
        p.turned("Glow", (0, 5.0, 0), (0, 7.5, 0), [(0, 2.7), (0.6, 2.7), (0.82, 2.3), (0.95, 1.7), (1, 1.2)], 36)
    with p.group("Black pupil"):
        p.turned("Hardware", (0, 6.4, 0), (0, 7.95, 0), [(0, 1.62), (0.6, 1.62), (0.85, 1.35), (1, 0.9)], 28)
    with p.group("Heavy brow"):
        p.horn("Primary", [(-3.45, 5.9, 0.9), (-2.7, 7.6, 2.2), (0, 8.7, 3.15), (2.7, 7.6, 2.2), (3.45, 5.9, 0.9)], [0.35, 0.7, 0.8, 0.7, 0.35], 6)
        scars_on(p, lambda u, v: Vector((u, 7.9 + 0.6 * (1 - abs(u) / 2.0) + 0.25, 3.2 + v)), (-1.4, 1.4), (-0.1, 0.2), 3, "Accent")
    with p.group("Hooked beak"):
        p.horn("Secondary", [(0, 6.6, -2.7), (0, 8.4, -2.35), (0, 9.4, -2.75), (0, 9.7, -3.8)], [1.15, 1.0, 0.65, 0.08], 10, 0.85, (1, 0, 0))
        for _, s in SIDES:
            p.turned("Hardware", (s * 0.4, 8.0, -1.95), (s * 0.95, 8.15, -1.85), [(0, 0.24), (1, 0.18)], 10)
    with p.group("Feathered back"):
        rings = []
        for y, w, h in ((-8.3, 1.7, 1.9), (-7.4, 2.4, 2.5), (-5.4, 2.8, 2.9), (-4.3, 2.4, 2.6)):
            rings.append([(a, y, b + 0.15) for a, b in box(-w, -h, w, h, w * 0.45)])
        p.loft("Accent", FLAT, rings)
        for row, (z, n) in enumerate(((-0.3, 2), (0.8, 3), (1.8, 2))):
            for k in range(n):
                x = (k - (n - 1) / 2) * 1.15
                feather(p, "Primary" if row == 1 else "Accent", (x * 0.8, -8.1 - row * 0.12, z), (x, -8.7 - row * 0.14, z - 1.9), 1.2, (0, -1, 0), 0.3)
    with p.group("Two folded wings"):
        for _, s in SIDES:
            tips = ((-9.9, 1.5, 3.05), (-9.2, 0.4, 3.2), (-8.3, -0.7, 3.35), (-7.3, -1.7, 3.5))
            for k, (y, z, x) in enumerate(tips):
                root = Vector((s * (x - 0.05), -4.5, 2.2 - k * 1.0))
                feather(p, "Accent" if k % 2 else "Primary", root, (s * (x - 0.55), y, z), 1.7, (s, 0, 0.12), 0.34)
            shoulder = [(-6.6, 0.2), (-5.4, -1.5), (-4.4, -2.0), (-4.2, 1.8), (-4.9, 2.7), (-6.2, 2.5), (-6.9, 1.4)]
            place = right(3.45) if s > 0 else left(-3.45)
            p.slab("Primary", place, shoulder if s > 0 else [(-a, b) for a, b in reversed(shoulder)], 0.5, 0.2)
            scars(p, right(3.94, -5.4, 0.6) if s > 0 else left(-3.94, -5.4, 0.6), 0.7, 0.8, 3, "Accent")
    with p.group("Five tail feathers"):
        for k in (0, 4, 1, 3, 2):
            x, d = (k - 2) * 0.8, abs(k - 2)
            feather(p, "Accent" if k % 2 else "Primary", (x * 0.7, -5.4, 3.3 - d * 0.2), (x * 1.5, -9.95 + d * 0.35, 2.7 - d * 0.22), 1.35, (0, 0, 1), 0.36)
    with p.group("Leather straps and the bell"):
        p.slab("Detail", top(-3.3, -5.4), box(-1.9, -0.4, 1.9, 0.4, 0.1), 0.65, 0.06)
        p.horn("Detail", [(1.2, -5.3, -3.0), (1.6, -7.0, -3.4), (1.3, -9.2, -3.3)], [0.26, 0.26, 0.2], 6, 0.5, (1, 0, 0))
        p.ball("Secondary", (-0.8, -6.5, -3.0), 0.85, 16)
        p.slab("Hardware", frame((-0.8, -6.5, -3.82), (1, 0, 0), (0, -1, 0)), box(-0.1, -0.6, 0.1, 0.6), 0.1, 0.02, both=True)
    return p
