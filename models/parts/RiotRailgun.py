"""Curfew: the Riot railgun. A town siren: two stacked white saucers at the back, and long thin rails under a scope."""

import math

from mathutils import Vector

from kit.blend import core, scars, scars_on, shells, side_mount, slots
from kit.kit import Part
from kit.railgun import rails, scope
from kit.weapon import SIDES, flip, out, right

GRADE = "Riot"
MUZZLE = (0, 23.0, 0)
GLOW = "#3f8cff"
#         siren white, steel blue, signal red, black, gray steel
COLORS = ("#c9ccc8", "#34506f", "#a8322a", "#1b1c1f", "#7b8084")


def build():
    p = Part("RiotRailgun", (10, 48, 10), seed=229)
    with p.group("Black core with the light strip"):
        core(p, -16.0, 6.4, 1.95)
    with p.group("Upper and lower shell"):
        shells(p, [(-13.2, 2.1, 2.3), (-12.4, 2.3, 2.8), (3.8, 2.3, 2.8), (5.6, 2.1, 2.3)])
        slots(p, 2.78, (1.2, 2.5), 1.0)
        for side, s in SIDES:
            for k in range(3):
                y = (-7.4 - 1.5 * k) * s
                p.slab("Accent", side(2.24 * s), [(y - 0.7, 0.9), (y + 0.1, 0.9), (y + 0.7, 1.55), (y - 0.1, 1.55)], 0.16, 0.04)
    with p.group("Shared weapon mount"):
        side_mount(p, "Hardware", side=5.0, inner=2.35)
    with p.group("Two long rails"):
        rails(p, "Primary", [(3.6, 1.2), (23.2, 1.2), (24, 1.45), (24, 1.9), (22.8, 2.5), (3.6, 2.5)], 1.15, y1=23.0)
        for s in (1, -1):
            scars(p, out(s)(2.5 * s, 12), 0.6, 7.0, 7, "Hardware")
    with p.group("Blue rail bands"):
        for s in (1, -1):
            for y in (6.2, 12.4, 18.6):
                hoop = [(-1.3, 1.35), (-1.3, 2.3), (-0.95, 2.66), (0.95, 2.66), (1.3, 2.3), (1.3, 1.35)]
                p.bent("Secondary", [Vector((a, y, b * s)) for a, b in hoop], [1.3] * 6, 0.34, (0, 1, 0))
            for x in (-1.5, 1.0):
                p.slab("Accent", right(x), flip([(21.0, 1.3), (23.8, 1.5), (23.8, 1.95), (22.6, 2.75), (21.0, 2.75)], s), 0.5, 0.1, both=True)
    with p.group("Two siren saucers"):
        c = Vector((0, -19.1, 0))
        steps = [(0.0, 4.2), (0.1, 4.78), (0.36, 4.85), (0.4, 4.72), (0.46, 4.72), (0.5, 4.85), (0.62, 4.75), (0.86, 3.4), (1, 2.6)]
        for s in (1, -1):
            a, b = c + Vector((0, 0, 0.95 * s)), c + Vector((0, 0, 4.35 * s))
            p.turned("Primary", a, b, steps, 40)
            p.turned("Secondary", b - Vector((0, 0, 0.1 * s)), c + Vector((0, 0, 4.95 * s)), [(0, 1.9), (0.6, 1.9), (1, 1.5)], 24)
            for i in range(8):
                t = math.tau * (i + 0.5) / 8
                q = c + Vector((math.cos(t) * 3.9, math.sin(t) * 3.9, 3.2 * s))
                p.turned("Hardware", q, q + Vector((math.cos(t) * 0.15, math.sin(t) * 0.15, 0.6 * s)), [(0, 0.24), (1, 0.2)], 6)

            def face(t, k, s=s):
                r, z = 4.7 - k * 1.3, 3.05 + k * 0.8
                return c + Vector((math.cos(t) * r, math.sin(t) * r, z * s))

            if s > 0:
                scars_on(p, lambda t, k: face(-t, k), (0, math.tau), (0.15, 0.8), 8, "Hardware")
    with p.group("Light between the saucers"):
        p.turned("Hardware", c - Vector((0, 0, 1.1)), c + Vector((0, 0, 1.1)), [(0, 2.6), (1, 2.6)], 28)
        p.turned("Glow", c - Vector((0, 0, 0.45)), c + Vector((0, 0, 0.45)), [(0, 3.7), (1, 3.7)], 32)
        for i in range(14):
            t = math.tau * i / 14
            q = c + Vector((math.cos(t) * 3.85, math.sin(t) * 3.85, 0))
            p.turned("Hardware", q - Vector((0, 0, 1.2)), q + Vector((0, 0, 1.2)), [(0, 0.22), (1, 0.22)], 6)
    with p.group("Scope"):
        scope(p, 4.05, channel="Hardware")
        for y in (-10.6, -4.6):
            p.slab("Secondary", right(-0.7), [(y - 1.0, 2.6), (y + 1.0, 2.6), (y + 0.5, 3.4), (y + 0.5, 4.5), (y - 0.5, 4.5), (y - 0.5, 3.4)], 1.4, 0.12, both=True)
    return p
