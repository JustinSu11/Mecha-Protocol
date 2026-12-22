"""Last Light: the Extinction railgun. A giant ammonite, black with gold in its seams, still keeps the last light in its middle. Plates
of bone float around that light all the way to the muzzle."""

import math

from mathutils import Vector

from kit.blend import FLAT
from kit.kit import Part
from kit.railgun import KEEL, cuff, gun
from kit.weapon import SIDES

GRADE = "Extinction"
MUZZLE = (0, 22.0, 0)
GLOW = "#ffd27a"
#         bone, fossil black, dull gold, black, gray stone
COLORS = ("#cfc2a2", "#262422", "#b0862e", "#131314", "#77716a")

SPINE = [(0, -14.4, 3.2), (0, -7, 2.8), (0, 0, 2.5), (0, 9, 2.3), (0, 23.2, 1.9)]
WIDTHS = [(1.6, 1.6), (2.5, 2.2), (2.5, 2.2), (2.2, 2.0), (1.6, 1.4)]
LOW = [(1.5, 1.5), (2.4, 2.2), (2.0, 1.9), (1.4, 1.3)]
C = Vector((0, -19.03, 0.55))
TURNS = 3.0


def spiral(t):
    """The middle of the shell's tube at t from 0 (the eye) to 1 (the mouth), and its radius."""
    grow = 0.62 ** (TURNS * (1 - t))
    a = math.tau * TURNS * (t - 1) - 0.5 * math.pi
    r = 4.17 * grow
    return C + Vector((0, math.cos(a) * r, math.sin(a) * r)), 1.3 * grow, Vector((0, math.cos(a), math.sin(a)))


def ring(t, fat=1.0, wide=2.05, sides=14):
    q, r, d = spiral(t)
    r *= fat
    return [tuple(q + d * math.cos(math.tau * i / sides) * r + Vector((math.sin(math.tau * i / sides) * r * wide, 0, 0))) for i in range(sides)]


def build():
    p = Part("ExtinctionRailgun", (10, 48, 10), seed=263)
    gun(p, 10, SPINE, WIDTHS, KEEL, LOW, back=-16)
    with p.group("Ammonite shell"):
        n = 110
        p.loft("Secondary", FLAT, [ring(i / n) for i in range(n + 1)])
        p.loft("Hardware", FLAT, [ring(1 - 0.002, 0.8), ring(1.004, 0.72)])
    with p.group("Gold ribs"):
        t = 0.99
        while t > 0.3:
            step = 0.0028 / (0.25 + t * 0.75)
            p.loft("Accent", FLAT, [ring(t - step, 1.0), ring(t - step * 0.5, 1.075), ring(t + step * 0.5, 1.075), ring(t + step, 1.0)])
            t -= 0.0175
    with p.group("Last light in the eye"):
        for s in (1, -1):
            p.turned("Glow", C + Vector((s * 0.2, 0, 0)), C + Vector((s * 1.6, 0, 0)), [(0, 0.95), (0.7, 0.95), (1, 0.5)], 20)
            for k in range(3):
                a = math.tau * k / 3 + 0.4
                d = Vector((0, math.cos(a), math.sin(a)))
                p.horn("Accent", [C + d * 0.15 + Vector((s * 1.7, 0, 0)), C + d * 0.8 + Vector((s * 1.55, 0, 0)), C + d * 1.55 + Vector((s * 1.05, 0, 0))], [0.12, 0.2, 0.2], 8)
    with p.group("Long tusks"):
        for side, s in SIDES:
            p.turned("Hardware", (s * 1.8, 3.2, 0), (s * 3.3, 4.6, 0), [(0, 1.0), (0.5, 1.35), (0.85, 1.35), (1, 1.0)], 16)
            p.horn("Primary", [(s * 3.0, 4.2, 0), (s * 4.05, 9.0, -0.8), (s * 3.9, 15.0, -0.6), (s * 2.7, 20.6, 0.9)], [1.0, 0.9, 0.6, 0.08], 12)
            p.turned("Accent", (s * 3.0, 4.35, 0), (s * 3.45, 5.6, -0.15), [(0, 1.1), (0.3, 1.2), (0.7, 1.2), (1, 1.05)], 16)
    with p.group("Gold bands"):
        cuff(p, 5.6, -1, 2.15, 4.3)
    return p
