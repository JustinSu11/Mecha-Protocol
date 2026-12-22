"""Judgment Bolt: the God railgun. A church organ: a row of five gold pipes on each side of a white gun whose plates float around
the light, and a rose window at the back."""

import math

from mathutils import Vector

from kit.kit import Part, box
from kit.railgun import KEEL, gun
from kit.shell import shell
from kit.weapon import right

GRADE = "God"
MUZZLE = (0, 23.0, 0)
GLOW = "#8fe6ff"
#         white marble, organ gold, the same gold, black, brass
COLORS = ("#dcdad4", "#c1922f", "#c1922f", "#17181b", "#8f7440")

SPINE = [(0, -21.0, 3.3), (0, -14, 2.7), (0, -4, 2.5), (0, 8, 2.2), (0, 23.2, 1.85)]
WIDTHS = [(1.3, 1.2), (1.9, 1.9), (2.3, 2.1), (1.9, 1.8), (1.3, 1.2)]
LOW = [(1.3, 1.4), (2.2, 2.1), (1.7, 1.7), (1.2, 1.1)]
# How high each pipe reaches, from the front to the back.
PIPES = (1.6, 2.7, 3.9, 2.7, 1.6)


def build():
    p = Part("GodRailgun", (10, 48, 10), seed=269)
    gun(p, 11, SPINE, WIDTHS, KEEL, LOW, back=-21)
    with p.group("Two rows of organ pipes"):
        for s in (1, -1):
            for i, h in enumerate(PIPES):
                x, y = s * 3.5, -5.8 - 2.5 * i
                p.turned("Secondary", (x, y, -3.6), (x, y, h), [(0, 0.35), (0.22, 1.08), (0.9, 1.08), (0.91, 1.22), (0.97, 1.22), (1, 1.1), (1, 0.8), (0.93, 0.78)], 18)
                p.slab("Hardware", right(s * 4.42 - 0.12), box(y - 0.42, -1.5, y + 0.42, -0.95, 0.06), 0.24, 0.03, both=True)
            p.slab("Primary", right(s * 3.3 - 0.95), box(-17.4, -3.2, -4.2, -2.2, 0.25), 1.9, 0.2, both=True)
    with p.group("Gold wings"):
        for s in (1, -1):
            shell(p, "Accent", [(s * 3.0, 1.5, 3.6), (s * 2.9, 8.0, 3.1), (s * 2.0, 21.0, 2.1)], [(0.7, 0.5), (1.1, 0.7), (0.15, 0.3)], (s, 0, 0.3), side=(0, 0, 1))
            p.turned("Hardware", (s * 1.2, 5.0, 2.4), (s * 2.9, 5.0, 3.3), [(0, 0.4), (1, 0.4)], 10)
    with p.group("Rose window"):
        c = Vector((0, 0, -0.6))
        p.turned("Primary", c + Vector((0, -20.2, 0)), c + Vector((0, -23.2, 0)), [(0, 2.6), (0.2, 3.9), (0.8, 4.1), (1, 3.8), (1, 3.1), (0.8, 3.0)], 8)
        p.turned("Glow", c + Vector((0, -22.4, 0)), c + Vector((0, -22.7, 0)), [(0, 3.1), (1, 3.1)], 28)
        for i in range(8):
            a = math.tau * i / 8
            d = Vector((math.cos(a), 0, math.sin(a)))
            p.turned("Accent", c + d * 0.5 + Vector((0, -23.0, 0)), c + d * 3.3 + Vector((0, -23.0, 0)), [(0, 0.22), (1, 0.22)], 8)
        p.turned("Accent", c + Vector((0, -22.5, 0)), c + Vector((0, -24, 0)), [(0, 0.95), (0.6, 0.95), (1, 0.55)], 16)
    return p
