"""Bucket of Bolts: the Junk scattergun. A rusted tank with hoops and brace rods is its wide barrel, and an open bin of loose
bolts feeds it."""

import math

from mathutils import Vector

from kit.blend import FLAT, core, round_face, scars, scars_on, shells, side_mount, slots, spot, turn
from kit.kit import Part, box
from kit.scattergun import round_bores
from kit.weapon import collar, cross, left, right, top, tube

GRADE = "Junk"
MUZZLE = (0, 12, 0)
#         rust, galvanized steel, faded blue paint, oily black, old bolts
COLORS = ("#8a4a2b", "#83888a", "#3f5f70", "#1d1b1a", "#a08a66")


def build():
    p = Part("JunkScattergun", (12, 24, 10), seed=101)
    with p.group("Black core with a bare strip"):
        core(p, -10.4, 4.0, strip="Secondary")
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)], "Accent")
        slots(p, 4.28, (-1.6, 0.6))
        p.patch("Primary", top(4.3), 0.2, -3.6, 2.2, 1.4, 0.12)
        scars(p, top(4.31), 1.3, 2.6, 7)
    with p.group("Shared weapon mount"):
        side_mount(p)
    with p.group("Rusted tank barrel with three hoops"):
        tube(p, "Primary", [(3.2, 3.5, 3.5), (3.7, 3.9, 3.9), (11.6, 4.55, 4.55), (12, 4.45, 4.45), (12, 4.05, 4.05), (7.4, 3.6, 3.6)], sides=20)
        for y, r in ((4.3, 3.98), (7.7, 4.24), (11.1, 4.52)):
            collar(p, "Secondary", y - 0.32, y + 0.32, r - 0.12, r - 0.12, 0.45, sides=20)
        for i in range(8):
            a, b = turn(i, 8), turn(i + 0.5, 8)
            for from_, to in ((a, b), (b, turn(i + 1, 8))):
                p.horn("Secondary", [spot(from_, 4.05, 4.4), spot((from_ + to) / 2, 4.05, 6.0), spot(to, 4.3, 7.6)], [0.11] * 3, 6)
        scars_on(p, round_face([(3.7, 3.9), (11.6, 4.55)]), (0, math.tau), (4.8, 10.4), 16)
        p.patch("Accent", right(4.18, 9.4, 0.2), 0, 0, 2.0, 2.4, 0.1)
    with p.group("Eight bores"):
        round_bores(p, 7.8, 3.7)
    with p.group("Open bin of loose bolts"):
        # Four walls that lean out, one with its corner bent down.
        low, high = 3.0, 3.6
        for a, wide in ((0, 5.6), (1, 5.4), (2, 5.6), (3, 5.4)):
            d, s = Vector((math.cos(a * math.pi / 2), math.sin(a * math.pi / 2), 0)), Vector((-math.sin(a * math.pi / 2), math.cos(a * math.pi / 2), 0))
            c = Vector((0, -8.0, 0))
            tall = 3.6 if a == 0 else 4.6
            p.bent("Primary", [c + d * low + Vector((0, 0, 1.6)), c + d * (low + high) / 2 + Vector((0, 0, 3.0)), c + d * high + Vector((0, 0, tall))], [wide + 0.4, wide + 1.0, wide + 1.7], 0.36, s, 0.1)
        p.loft("Primary", FLAT, [[(a, b - 8.0, z) for a, b in box(-w, -w, w, w, 0.8)] for z, w in ((-3.6, 2.6), (-3.0, 3.2), (1.6, 3.2), (2.2, 3.0))])
        for s in (right(3.22, -8.0, -0.9), left(-3.22, -8.0, -0.9)):
            scars(p, s, 2.2, 1.6, 7)
        p.slab("Secondary", cross(-11.1), box(-2.6, -2.6, 2.6, 0.6, 0.6), 0.5, 0.12)
        for i in range(17):
            a, r = i * 2.4, 0.35 + 2.7 * math.sqrt(i / 17)
            tip = Vector((p.random.uniform(-0.5, 0.5), p.random.uniform(-0.5, 0.5), 1)).normalized()
            at = Vector((math.cos(a) * r, -8.0 + math.sin(a) * r, 2.0))
            channel = "Detail" if i % 3 else "Secondary"
            p.turned(channel, at, at + tip * p.random.uniform(1.5, 1.9), [(0, 0.3), (1, 0.3)], 8)
            p.turned(channel, at + tip * 1.6, at + tip * 2.2, [(0, 0.62), (0.75, 0.62), (1, 0.5)], 6)
    return p
