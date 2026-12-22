"""Grenadier: the Military splash launcher. A wartime submarine: a riveted hull with a wooden deck, a conning tower with periscopes for
a sight, and one open torpedo tube."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars_on, spot
from kit.kit import Part, box
from kit.launcher import barrel, base, shell
from kit.weapon import SIDES, collar, right, top

GRADE = "Military"
MUZZLE = (0, 14, 0)
GLOW = "#ff5640"
#         sea gray, deck wood, red lead below the water line, black, bare steel
COLORS = ("#56626a", "#8c7350", "#7d3529", "#191b1d", "#9aa0a3")


def build():
    p = Part("MilitaryLauncher", (14, 28, 14), seed=409)
    base(p, "Primary", scratch="Detail", back=-7.5, high=4.7, cuts=(), front=3.9)
    with p.group("Long torpedo tube"):
        steps = [(3.1, 4.6), (3.7, 5.0), (4.5, 5.0), (4.8, 4.1), (11.4, 3.7), (11.6, 4.15), (12.3, 4.15), (12.5, 3.8), (13.5, 3.8), (14, 3.5)]
        barrel(p, "Primary", steps, 0.75, 9.0)
        for y, r in ((6.6, 3.99), (9.0, 3.85)):
            collar(p, "Detail", y, y + 0.4, r - 0.04, r - 0.04, 0.24, sides=40, chamfer=0.07)
        for i in range(16):
            p.turned("Detail", spot(math.tau * i / 16, 4.05, 11.95), spot(math.tau * i / 16, 4.4, 11.95), [(0, 0.24), (1, 0.18)], 6)
        scars_on(p, round_face([(4.8, 4.1), (11.4, 3.7)]), (0, math.tau), (5.2, 11.0), 12, "Detail")
    with p.group("Red keel"):
        p.loft("Accent", FLAT, [[(-w, y, -hi), (-w * 0.55, y, -lo), (w * 0.55, y, -lo), (w, y, -hi)] for y, w, hi, lo in ((-6.4, 3.0, 4.2, 6.1), (-5.0, 3.4, 4.2, 6.6), (3.6, 3.4, 4.2, 6.4), (4.9, 1.6, 3.6, 5.2), (5.8, 0.5, 3.6, 4.4))])
    with p.group("Tube door, swung open"):
        c = Vector((5.35, 11.95, 0))
        p.turned("Accent", c + Vector((-0.45, 0, 0)), c + Vector((0.45, 0, 0)), [(0, 1.95), (0.35, 1.95), (0.45, 1.55), (0.8, 1.5), (0.85, 0.7), (1, 0.6)], 28)
        p.slab("Primary", top(-0.35, 12.0), box(3.4, -0.55, 5.2, 0.55, 0.12), 0.7, 0.1, both=True)
    with p.group("Loaded round shell"):
        shell(p, "Accent", (0, 10.7, 0), 2.6)
    with p.group("Wooden deck"):
        for i in range(5):
            x = (i - 2) * 1.12
            p.slab("Secondary", top(4.66), box(x - 0.5, -5.8 + 0.3 * abs(i - 2), x + 0.5, 4.4 - 0.5 * abs(i - 2), 0.1), 0.3, 0.06)
        for y in (-5.0, 3.1):
            p.slab("Detail", top(4.9), box(-2.6, y - 0.16, 2.6, y + 0.16, 0.05), 0.2, 0.04)
    with p.group("Conning tower with periscopes"):
        def ring(z, k, back):
            half = [(1.25, 3.2), (1.6, 2.0), (1.6, -1.6), (0.9, -3.0)]
            points = [(x * k, y * k) for x, y in half] + [(-x * k, y * k) for x, y in reversed(half)]
            return [(x, y + back, z) for x, y in reversed(points)]
        p.loft("Primary", FLAT, [ring(4.8, 1.0, 0), ring(5.75, 0.94, 0), ring(5.8, 1.08, 0), ring(6.1, 1.08, 0), ring(6.1, 0.92, 0), ring(5.9, 0.9, 0)])
        for y in (-0.6, 1.0):
            p.turned("Hardware", (0, y, 5.7), (0, y, 7.0), [(0, 0.38), (0.6, 0.38), (0.7, 0.26), (1, 0.26)], 12)
            p.turned("Glow", (0, y + 0.1, 6.75), (0, y + 0.5, 6.75), [(0, 0.2), (1, 0.2)], 10)
        for x in (-1, 1):
            p.turned("Detail", (x * 1.1, -2.2, 5.8), (x * 1.1, -2.2, 6.9), [(0, 0.12), (1, 0.08)], 6)
    with p.group("Stern with two propellers"):
        p.turned("Primary", (0, -5.8, 0), (0, -13.2, 0), [(0, 5.2), (0.1, 5.3), (0.45, 4.6), (0.75, 3.0), (1, 1.3)], 36)
        p.turned("Detail", (0, -8.6, 0), (0, -9.0, 0), [(0, 4.7), (0.2, 4.95), (0.8, 4.9), (1, 4.6)], 36)
        for side, s in SIDES:
            p.slab("Primary", top(-0.3), [(a * s, b) for a, b in [(1.0, -9.6), (6.6, -11.0), (6.6, -13.2), (1.0, -13.0)]][:: -s], 0.6, 0.14, both=True)
            c = Vector((s * 4.4, -12.6, -2.4))
            p.turned("Hardware", (s * 3.0, -8.2, -2.4), c, [(0, 0.55), (0.7, 0.55), (0.75, 0.75), (1, 0.7)], 14)
            for k in range(4):
                a = math.tau * k / 4 + 0.4
                u, t = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
                p.bent("Detail", [c + u * 0.4, c + u * 1.4 + t * 0.2, c + u * 2.3 + t * 0.6], [0.8, 1.4, 0.7], 0.22, t * 0.8 + Vector((0, 0.6, 0)), 0.06)
            p.turned("Detail", c + Vector((0, 0.3, 0)), c - Vector((0, 0.9, 0)), [(0, 0.7), (0.5, 0.7), (1, 0.2)], 14)
        for s in (1, -1):
            p.slab("Primary", right(-0.3), [(-9.4, 2.4 * s), (-13.0, 1.0 * s), (-13.9, 5.6 * s), (-11.6, 5.8 * s)][:: -s], 0.6, 0.14, both=True)
    with p.group("Drain slots along the hull"):
        for side, s in SIDES:
            for i in range(5):
                y = -6.7 - 0.36 * i
                x = s * math.sqrt((5.3 - (-6.54 - y) * 0.27) ** 2 - 4.0)
                p.slab("Glow" if i == 0 else "Hardware", side(x - s * 0.3, y, 2.0), box(-0.12, -0.4, 0.12, 0.4, 0.05), 0.36, 0.03)
    return p
