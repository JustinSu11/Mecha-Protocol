"""Overwatch: the Military railgun. A big searchlight from the war stands at the back in its yoke, with two rows of batteries to
feed it."""

import math

from mathutils import Vector

from kit.blend import core, scars, scars_on, shells, side_mount, slots
from kit.kit import Part, box
from kit.railgun import rails
from kit.weapon import SIDES, out, right, top

GRADE = "Military"
MUZZLE = (0, 23.0, 0)
GLOW = "#ffe9a8"
#         olive drab, bare steel, sand yellow, black, dark olive
COLORS = ("#59603a", "#878a85", "#b39a5a", "#1b1c1a", "#3b4029")


def build():
    p = Part("MilitaryRailgun", (10, 48, 10), seed=233)
    with p.group("Black core with the light strip"):
        core(p, -15.0, 6.4, 1.95)
    with p.group("Upper and lower shell"):
        shells(p, [(-4.6, 2.25, 3.4), (-4.2, 2.25, 3.8), (4.4, 2.25, 3.8), (6.0, 2.1, 3.0)])
        slots(p, 3.78, (-2.4, -1.1), 1.0)
        for i in range(2):
            p.slab("Accent", top(3.8, 1.6 + 1.3 * i), [(-1.0, -0.4), (0, 0.1), (1.0, -0.4), (1.0, 0.1), (0, 0.6), (-1.0, 0.1)], 0.12, 0.03)
    with p.group("Shared weapon mount"):
        side_mount(p, side=5.0, inner=2.35)
    with p.group("Two short rails"):
        rails(p, "Primary", [(3.6, 1.3), (22.8, 1.3), (24, 1.7), (24, 2.5), (22.4, 3.4), (3.6, 3.4)], 1.65, y1=22.6)
        for s in (1, -1):
            scars(p, out(s)(3.4 * s, 13), 1.0, 7.0, 9)
    with p.group("Rail jackets"):
        for s in (1, -1):
            for y in (8.0, 18.6):
                hoop = [(-1.85, 1.6), (-1.85, 3.1), (-1.4, 3.62), (1.4, 3.62), (1.85, 3.1), (1.85, 1.6)]
                p.bent("Accent", [Vector((a, y, b * s)) for a, b in hoop], [1.1] * 6, 0.4, (0, 1, 0))
            for y in (10.6, 12.2, 13.8, 15.4):
                p.slab("Hardware", out(s)(3.38 * s, y), box(-1.2, -0.4, 1.2, 0.4, 0.15), 0.14, 0.03)
    with p.group("Rows of batteries"):
        for x in (-3.35, 3.35):
            for i in range(3):
                y = -6.2 - 2.45 * i
                up = 0.9 if i != 1 else 0.0  # every other cap stands higher, so the row shows from above
                p.turned("Primary", (x, y, -2.9), (x, y, 2.9 + up), [(0, 1.0), (0.03, 1.12), (0.12, 1.12), (0.14, 1.0), (0.42, 1.0), (0.44, 1.12), (0.56, 1.12), (0.58, 1.0), (0.86, 1.0), (0.88, 1.12), (0.97, 1.12), (1, 1.0)], 16)
                p.turned("Hardware", (x, y, 2.85 + up), (x, y, 3.5 + up), [(0, 0.5), (0.6, 0.5), (0.65, 0.3), (1, 0.3)], 10)
            p.horn("Accent", [(x, -4.9, 3.3), (x, -6.2, 4.25), (x, -8.65, 3.35), (x, -11.1, 4.25), (x, -12.4, 3.3)], [0.16], 8)
            for z in (-2.0, 2.0):
                p.slab("Accent", right(x - 1.18), box(-12.3, z - 0.28, -4.8, z + 0.28, 0.1), 2.36, 0.08, both=True)
        p.slab("Primary", top(1.9, -8.7), box(-2.6, -4.0, 2.6, 4.2, 0.5), 1.7, 0.25)
        p.slab("Primary", top(-3.6, -8.7), box(-2.6, -4.0, 2.6, 4.2, 0.5), 1.7, 0.25, both=True)
    drum = [(-13.6, 2.6), (-14.4, 3.9), (-15.0, 4.25), (-20.6, 4.25), (-20.8, 4.62), (-21.9, 4.62), (-22.0, 4.4)]
    with p.group("Searchlight drum"):
        a, b = drum[0][0], drum[-1][0]
        inside = [(-22.0, 3.95), (-21.0, 3.9), (-20.6, 3.0)]
        steps = [((y - a) / (b - a), r) for y, r in drum + inside]
        p.turned("Primary", (0, a, 0), (0, b, 0), steps, 36)
        for y in (-16.2, -17.4, -18.6):
            p.slab("Hardware", top(4.2, y), box(-1.5, -0.36, 1.5, 0.36, 0.12), 0.2, 0.04)
        scars_on(p, lambda t, y: Vector((math.sin(t) * 4.25, y, math.cos(t) * 4.25)), (0.5, 1.4), (-20.0, -15.6), 10)
        p.turned("Primary", (0, -18.0, 4.1), (0, -18.0, 4.2), [(0, 0.2), (1, 0.2)], 6)
    with p.group("Lens and shutter"):
        p.turned("Glow", (0, -21.0, 0), (0, -21.5, 0), [(0, 3.92), (0.4, 3.92), (1, 3.2)], 32)
        for i in range(-2, 3):
            w = math.sqrt(4.0**2 - (i * 1.4) ** 2)
            p.slab("Hardware", right(i * 1.4 - 0.11), box(-22.3, -w, -21.2, w, 0.1), 0.22, 0.05, both=True)
        p.turned("Hardware", (0, -21.6, 0), (0, -22.9, 0), [(0, 0.9), (0.6, 0.9), (1, 0.5)], 12)
    with p.group("Yoke"):
        for side, s in SIDES:
            arm = [(-12.6 * s, -4.5), (-12.6 * s, -3.4), (-16.6 * s, 1.3), (-18.6 * s, 1.3), (-19.6 * s, -0.4), (-18.2 * s, -4.5)][:: -s]
            p.slab("Accent", side(4.15 * s), arm, 0.6, 0.12)
            p.turned("Hardware", (4.0 * s, -17.6, 0), (4.95 * s, -17.6, 0), [(0, 1.1), (0.7, 1.1), (1, 0.7)], 12)
        p.slab("Accent", top(-4.85, -15.2), box(-4.6, -2.9, 4.6, 2.5, 0.5), 0.7, 0.14, both=True)
        p.slab("Hardware", right(-1.6), [(-15.0, -4.4), (-8.0, -4.0), (-8.0, -3.0), (-13.2, -2.0)], 3.2, 0.12, both=True)
    return p
