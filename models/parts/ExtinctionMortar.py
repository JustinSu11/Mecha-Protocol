"""Sky Burial: the Extinction mortar. The last big bird built its nest on a dead power pylon, out of whatever was left."""

import math

from mathutils import Vector

from kit.blend import round_face, scars_on, spot
from kit.kit import Part
from kit.mortar import DECK, base, gun, pipe
from kit.weapon import SIDES, collar

GRADE = "Extinction"
STYLE = "Mortar"
GLOW = "#b28cff"
#         pylon steel, dead branches, bone, black, pale twigs
COLORS = ("#5d666b", "#6b4d33", "#d1c5a5", "#17171a", "#a08a68")


def beam(p, channel, a, b, r=0.32):
    p.turned(channel, a, b, [(0, r), (1, r)], 6)


def build():
    p = Part("ExtinctionMortar", (16, 20, 20), seed=519)
    base(p, STYLE)
    with p.group("Pylon legs with crossed beams"):
        for y in (-1, 1):
            feet = [Vector((s * 6.4, y * 7.6, DECK - 0.4)) for s in (-1, 1)]
            tops = [Vector((s * 4.6, y * 4.6, 1.0)) for s in (-1, 1)]
            for f, t in zip(feet, tops):
                beam(p, "Primary", f, t, 0.5)
            beam(p, "Primary", feet[0], tops[1])
            beam(p, "Primary", feet[1], tops[0])
            beam(p, "Primary", feet[0].lerp(tops[0], 0.5), feet[1].lerp(tops[1], 0.5))
        for _, s in SIDES:
            for y in (-1, 1):
                a, b = Vector((s * 6.4, y * 7.6, DECK - 0.4)), Vector((s * 5.2, 0, -3.4))
                beam(p, "Primary", a, b)
    with p.group("Two cross arms with insulators"):
        for y in (-5.0, 5.0):
            beam(p, "Primary", (-7.4, y, 0.2), (7.4, y, 0.2), 0.45)
            for _, s in SIDES:
                x = s * 7.1
                p.turned("Accent", (x, y, 0.0), (x, y, -3.4), [(0, 0.3), (0.12, 0.3), (0.14, 0.75), (0.24, 0.8), (0.3, 0.35), (0.42, 0.35), (0.44, 0.75), (0.54, 0.8), (0.6, 0.35), (0.72, 0.35), (0.74, 0.75), (0.84, 0.8), (0.92, 0.3), (1, 0.2)], 14)
    with p.group("Nest of dead branches"):
        c = Vector((0, 0.8, 0.7))
        for i in range(130):
            a = p.random.uniform(0, math.tau)
            r = p.random.uniform(4.2, 5.6)
            z = p.random.uniform(-1.6, 1.5) + (r - 4.8) * 0.6
            long = p.random.uniform(0.35, 0.65)
            tilt = p.random.uniform(-0.5, 0.5)
            path = []
            for t in (-1, 0, 1):
                b = a + t * long
                k = r + abs(t) * p.random.uniform(-0.2, 0.45)
                path.append(c + Vector((math.cos(b) * k * 1.12, math.sin(b) * k * 1.12, z + t * tilt)))
            w = p.random.uniform(0.2, 0.42)
            p.horn("Secondary" if i % 4 else "Accent", path, [w, w * 0.9, w * 0.4], 5)
        p.turned("Hardware", (0, 0.8, -1.4), (0, 0.8, 1.5), [(0, 3.9), (0.25, 4.75), (0.7, 5.15), (1, 5.2), (0.8, 4.4)], 26)
    with p.group("Eggs that still glow"):
        for a, r in ((2.05, 3.95), (3.3, 4.05), (4.35, 4.1), (5.5, 4.0), (0.2, 4.0)):
            q = Vector((math.cos(a) * r * 1.05, 0.8 + math.sin(a) * r * 1.05, 1.5))
            up = Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 1)).normalized()
            p.turned("Glow", q - up * 0.6, q + up * 1.7, [(0, 0.5), (0.15, 0.85), (0.4, 1.05), (0.65, 0.92), (0.88, 0.5), (1, 0.15)], 14)
    with p.group("Barrel of bone rings"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Primary", [(-13.2, 2.4), (-12.8, 3.2), (-1.8, 3.2), (-1.6, 3.7), (-0.3, 3.7), (0, 3.45)], "Glow", 36)
        for y in (-5.8, -4.3, -2.8):
            collar(p, "Accent", y, y + 0.8, 3.16, 3.16, 0.32, sides=36, chamfer=0.14)
        scars_on(p, round_face([(-1.6, 3.7), (-0.3, 3.7)]), (0, math.tau), (-1.4, -0.5), 8, "Accent")
    with p.group("Talons around the mouth"), p.placed(pipe(STYLE)):
        for k in range(8):
            a = math.tau * (k + 0.5) / 8
            p.horn("Accent", [spot(a, 3.3, -3.2), spot(a, 4.3, -1.9), spot(a, 4.45, -0.7), spot(a, 3.7, 0.0)], [0.5, 0.5, 0.34, 0.06], 8)
    with p.group("Feathers"):
        for _, s in SIDES:
            for k in range(5):
                a = Vector((s * (1.8 + 0.5 * k), -4.0 + 0.12 * k, 0.2 + 0.2 * k))
                d = Vector((s * (0.25 + 0.16 * k), -0.75, 0.75 - 0.12 * k)).normalized()
                long = 5.4 - 0.45 * k
                end = [a, a + d * long * 0.5 + Vector((0, 0, 0.3)), a + d * long]
                p.bent("Hardware", end, [0.6, 1.25, 0.12], 0.14, Vector((1, 0, -0.3 * s)), 0.04)
                p.horn("Accent", end, [0.13, 0.1, 0.03], 5)
    return p
