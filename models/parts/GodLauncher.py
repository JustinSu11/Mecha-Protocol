"""Chorus of Suns: the God splash launcher. The rose window of a cathedral turns around the barrel, with a sun in six of its round panes,
and stone spires carry it."""

import math

from mathutils import Vector

from kit.blend import spot
from kit.kit import Part, box, frame
from kit.launcher import barrel, base, plate, shell
from kit.weapon import SIDES, collar, cross, top

GRADE = "God"
MUZZLE = (0, 14, 0)
GLOW = "#ffc84a"
#         pale limestone, cobalt glass, gold leading, dark stone, ruby glass
COLORS = ("#d8d0bd", "#2b56a8", "#c99b3b", "#2a2930", "#a02c3e")


def build():
    p = Part("GodLauncher", (14, 28, 14), seed=421)
    base(p, scratch="Accent")
    with p.group("Upper and lower shell"):
        for y in (0.2, 2.6):
            q = [(math.cos(math.tau * k / 16) * (1.3 if k % 2 == 0 else 0.75), math.sin(math.tau * k / 16) * (1.3 if k % 2 == 0 else 0.75)) for k in range(16)]
            p.slab("Accent", top(5.68, y), q, 0.2, 0.05)
    with p.group("Stone ring of the rose window"):
        steps = [(5.0, 5.9), (5.3, 6.6), (6.6, 6.6), (6.8, 6.3), (8.6, 6.3), (8.8, 6.75), (10.0, 6.75), (10.3, 6.4)]
        barrel(p, "Primary", steps, 0.5, 9.4, 48)
        p.turned("Hardware", (0, 5.0, 0), (0, 9.5, 0), [(0, 5.8), (1, 5.95)], 48)
        for i in range(24):
            p.turned("Accent", spot(math.tau * i / 24, 6.25, 7.7), spot(math.tau * i / 24, 6.62, 7.7), [(0, 0.42), (0.6, 0.42), (1, 0.2)], 8)
    with p.group("Glass petals in gold"):
        for i in range(12):
            a = math.tau * i / 12
            v = (math.cos(a), 0, math.sin(a))
            place = frame((0, 9.45, 0), Vector(v).cross(Vector((0, 1, 0))), v)
            petal = [(-0.28, 2.3), (0.28, 2.3), (0.62, 3.6), (0.42, 4.1), (0, 4.35), (-0.42, 4.1), (-0.62, 3.6)]
            if (place.to_3x3() @ Vector((0, 0, 1))).y < 0:
                place = frame((0, 9.45, 0), -(Vector(v).cross(Vector((0, 1, 0)))), v)
            p.slab("Secondary" if i % 2 else "Detail", place, petal, 0.4, 0.08)
            b = a + math.pi / 12
            p.bent("Accent", [spot(b, 2.2, 9.75), spot(b, 3.4, 9.85), spot(b, 4.5, 9.8)], [0.24, 0.3, 0.4], 0.6, (-math.sin(b), 0, math.cos(b)), 0.08)
    with p.group("Six suns and six panes"):
        for i in range(12):
            a = math.tau * (i + 0.5) / 12 + math.pi / 12
            c = spot(a, 5.25, 9.4)
            up = Vector((0, 1, 0))
            p.turned("Accent", c, c + up * 0.95, [(0, 1.12), (0.85, 1.12), (1, 0.98), (1, 0.84), (0.6, 0.82)], 20)
            if i % 2:
                steps = [(0, 0.8), (0.5, 0.8), (0.8, 0.6), (1, 0.25)]
                p.turned("Glow", c, c + up * 1.35, steps, 16)
            else:
                p.turned("Secondary" if i % 4 else "Detail", c, c + up * 0.6, [(0, 0.86), (1, 0.8)], 16)
    with p.group("Barrel in the middle"):
        barrel(p, "Primary", [(8.8, 2.3), (12.4, 2.3), (12.7, 2.8), (13.6, 2.8), (14, 2.55)], 0.6, 10.4, 32)
        for y in (10.6, 11.7):
            collar(p, "Accent", y, y + 0.4, 2.28, 2.28, 0.26, sides=32)
        shell(p, "Accent", (0, 11.9, 0), 1.6, sides=18)
    with p.group("Gothic breech"):
        plate(p, "Primary", -12.6, -6.0, 4.6, 5.0, 1.2, 0.4)
        for side, s in SIDES:
            for y in (-10.9, -7.8):
                window = [(-0.9, -3.2), (0.9, -3.2), (0.9, 0.8), (0.55, 1.8), (0, 2.5), (-0.55, 1.8), (-0.9, 0.8)]
                p.slab("Accent", side(s * 4.55), [(y * s + a * 1.25, b * 1.1 + 0.1) for a, b in window], 0.4, 0.1)
                p.slab("Glow" if y < -9 else "Secondary", side(s * 4.9), [(y * s + a * 0.85, b * 0.9 - 0.05) for a, b in window], 0.2, 0.05)
                p.slab("Accent", side(s * 5.05), [(y * s + a, b) for a, b in box(-0.09, -3.0, 0.09, 2.1)], 0.16, 0.03)
        p.turned("Primary", (0, -12.4, 0), (0, -14, 0), [(0, 3.6), (0.3, 3.6), (0.45, 3.0), (1, 2.7)], 32)
        p.turned("Glow", (0, -13.7, 0), (0, -14, 0), [(0, 1.9), (1, 1.8)], 28)
        for k in range(6):
            a = math.tau * k / 6
            p.bent("Accent", [spot(a, 0.2, -13.95), spot(a, 2.3, -13.95)], [0.24, 0.24], 0.1, (-math.sin(a), 0, math.cos(a)), 0.02)
    with p.group("Four spires"):
        for x in (-3.5, 3.5):
            for y in (-11.6, -7.0):
                p.slab("Primary", top(4.4, y, x), box(-0.85, -0.85, 0.85, 0.85, 0.3), 0.9, 0.12)
                p.turned("Primary", (x, y, 5.2), (x, y, 6.8), [(0, 0.8), (0.12, 0.62), (1, 0.12)], 8)
                p.turned("Accent", (x, y, 6.5), (x, y, 7.0), [(0, 0.12), (0.4, 0.3), (0.7, 0.3), (1, 0.05)], 8)
        for s in (-1, 1):
            p.bent("Primary", [(s * 4.4, -6.4, 3.2), (s * 5.6, -5.4, 1.8), (s * 6.0, -5.3, -1.2), (s * 5.9, -5.6, -4.6)], [0.9] * 4, 0.6, (0, 1, 0), 0.15)
            p.slab("Primary", cross(-5.0, s * 5.9, -4.8), box(-0.6, -0.9, 0.6, 0.9, 0.2), 1.3, 0.12, both=True)
            p.slab("Primary", cross(-5.4, s * 5.0, -3.6), box(-1.2, -0.4, 1.2, 0.4, 0.1), 0.6, 0.1, both=True)
    return p
