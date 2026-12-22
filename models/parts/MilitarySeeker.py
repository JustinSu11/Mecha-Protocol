"""Wolfpack: the Military seeker. A dispatch rider's motorcycle, and the big headlamp is full of muzzles."""

import math

from mathutils import Vector

from kit.blend import FLAT, scars_on
from kit.kit import Part, box
from kit.seeker import base, block, cell, spots
from kit.weapon import SIDES, collar

GRADE = "Military"
GLOW = "#ffe3a0"
#         army green, chrome, saddle leather, black rubber, cream line
COLORS = ("#59633f", "#a3a6a3", "#6d4226", "#1a1b1a", "#cfc29a")


def build():
    p = Part("MilitarySeeker", (8, 20, 8), seed=502)
    base(p, cuts=())
    with p.group("Headlamp shell"):
        p.turned("Primary", (0, 4.3, 0), (0, 8.7, 0), [(0, 1.7), (0.1, 2.4), (0.35, 3.3), (0.65, 3.75), (1, 3.8)], 36)
    with p.group("Chrome ring"):
        barrel_ring = [(8.3, 3.8), (8.4, 3.95), (9.0, 3.95), (9.2, 3.8), (9.2, 3.62), (8.4, 3.55)]
        p.loft("Secondary", FLAT, [[(math.cos(math.tau * i / 36) * r, y, math.sin(math.tau * i / 36) * r) for i in range(36)] for y, r in barrel_ring])
    with p.group("Nineteen muzzles, twelve lit"):
        for n, (x, z) in enumerate(spots()):
            cell(p, "Hardware", x, z, 10.0 if n < 7 else 9.7, 8.0 if n >= 7 else 7.0, lit=n >= 7)
    with p.group("Handlebar"):
        p.horn("Secondary", [(-3.6, 4.05, 2.78), (-2.6, 4.5, 3.1), (-1.2, 4.9, 3.6), (1.2, 4.9, 3.6), (2.6, 4.5, 3.1), (3.6, 4.05, 2.78)], [0.24] * 3, 10)
        for _, s in SIDES:
            p.turned("Hardware", (s * 2.75, 4.35, 3.03), (s * 3.8, 3.98, 2.74), [(0, 0.42), (0.1, 0.36), (0.85, 0.36), (1, 0.44)], 12)
        block(p, "Hardware", 4.4, 5.4, 0.7, 2.6, 3.85, 0.2, 0.1)
    with p.group("Fuel tank"):
        rings = []
        for y, w, lo, hi in ((-8.3, 0.7, 1.5, 2.3), (-7.7, 1.5, 1.2, 3.0), (-6.4, 2.6, 0.9, 3.75), (-5.2, 2.75, 0.9, 3.9), (-4.5, 2.2, 1.0, 3.6), (-4.2, 1.6, 1.3, 3.1)):
            m, h = (lo + hi) / 2, (hi - lo) / 2
            rings.append([(math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)) * w, y, m + math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)) * h) for a in (math.tau * (i + 0.5) / 20 for i in range(20))])
        p.loft("Primary", FLAT, rings)
        p.turned("Secondary", (0, -5.3, 3.7), (0, -5.3, 4.0), [(0, 0.62), (0.6, 0.62), (1, 0.5)], 16)
        scars_on(p, lambda u, v: Vector((2.72, -5.3 + u, 2.3 + v)), (-0.7, 0.5), (-0.4, 0.4), 4)
    with p.group("Rubber knee pads"):
        for _, s in SIDES:
            p.bent("Hardware", [(s * 1.9, -7.2, 2.0), (s * 2.65, -6.3, 2.1), (s * 2.85, -5.1, 2.1)], [0.7, 1.3, 0.8], 0.25, (0, 0, 1), 0.08)
    with p.group("Saddle"):
        rings = []
        for y, w, hi in ((-10.0, 1.6, 1.9), (-9.6, 2.5, 2.3), (-8.6, 2.6, 2.2), (-7.6, 1.6, 1.7), (-7.2, 1.0, 1.4)):
            rings.append([(x, y, z) for x, z in ((-w * 0.8, 0.9), (w * 0.8, 0.9), (w, 1.2), (w * 0.75, hi), (-w * 0.75, hi), (-w, 1.2))])
        p.loft("Accent", FLAT, rings)
        for _, s in SIDES:
            p.horn("Secondary", [(s * 1.2, -9.2, 1.0), (s * 1.2, -9.2, -0.8)], [0.4, 0.4, 0.4], 10)
    with p.group("Engine with two finned cylinders"):
        block(p, "Hardware", -8.9, -4.3, 2.1, -2.9, 1.0, 0.7)
        for _, s in SIDES:
            steps = [(0, 1.0)]
            for k in range(6):
                t = 0.12 + k * 0.13
                steps += [(t, 1.0), (t, 1.62), (t + 0.07, 1.62), (t + 0.07, 1.0)]
            p.turned("Secondary", (s * 1.6, -6.2, -0.9), (s * 3.55, -6.2, -0.9), steps + [(1, 1.0)], 24)
            p.turned("Primary", (s * 3.3, -6.2, -0.9), (s * 3.95, -6.2, -0.9), [(0, 1.5), (0.4, 1.5), (0.8, 1.15), (1, 0.7)], 24)
            p.turned("Detail", (s * 3.8, -6.2, -0.9), (s * 3.98, -6.2, -0.9), [(0, 0.3), (0.5, 0.3), (1, 0.2)], 6)
    with p.group("Two exhaust pipes"):
        for _, s in SIDES:
            p.horn("Secondary", [(s * 2.6, -5.4, -2.0), (s * 2.65, -5.6, -3.0), (s * 2.6, -7.0, -3.25), (s * 2.6, -8.2, -3.2)], [0.42] * 3, 12)
            p.turned("Secondary", (s * 2.6, -7.9, -3.2), (s * 2.6, -9.92, -3.05), [(0, 0.45), (0.12, 0.68), (0.85, 0.7), (0.9, 0.55), (1, 0.55), (1, 0.38), (0.7, 0.36), (0.7, 0.02)], 16)
        block(p, "Hardware", -8.6, -7.9, 2.9, -3.4, -2.6, 0.15, 0.08)
    with p.group("Cream line on the shells"):
        for z in (3.43, -3.43):
            place = box(-0.2, -1.8, 0.2, 3.2, 0.08)
            p.loft("Detail", FLAT, [[(a, b, z + d) for a, b in place] for d in (-0.05, 0.05)])
    with p.group("Black core with the light strip"):
        collar(p, "Hardware", 4.4, 5.0, 1.5, 1.5, 0.3, sides=24)
    return p
