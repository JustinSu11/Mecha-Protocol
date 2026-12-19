"""Singularity Seed: the Forbidden splash launcher. Claws hold a black bead inside a broken shell, and a hair-thin violet halo
runs around it. Nothing on the gun is symmetrical except the halo."""

import math

from kit.kit import Part, box
from kit.launcher import fat_tube, pivot, plug, shell, spine
from kit.weapon import bottom, collar, cross, flank, top, tube

GRADE = "Forbidden"
GLOW = "#a13dff"


def build():
    p = Part("ForbiddenLauncher", (14, 28, 14), seed=263)
    spine(p, [(-12.0, -4.4), (4.4, -5.0), (4.4, 4.8), (-4.6, 4.8), (-5.4, -0.6), (-12.0, -0.6)])
    shard = [(-6.6, -1.4), (-4.4, -5.4), (0.4, -6.4), (6.0, -4.8), (5.4, -0.6), (6.6, 2.8), (3.4, 6.0), (-3.4, 6.2)]
    pivot(p, shard, [(-6.4, 2.6), (-5.6, -4.2), (-1.0, -6.4), (4.4, -5.6), (6.4, -1.2), (5.0, 5.0), (-1.6, 6.2)], chips=(1, 1))
    p.armor("Primary", top(4.6), [(-4.0, -4.4), (4.0, -4.4), (4.2, 0.0), (1.4, 4.6), (-2.4, 3.4), (-4.2, 0.4)], 1.1, layer="Secondary")
    p.armor("Primary", bottom(-4.8), [(-4.0, -5.0), (4.0, -5.0), (4.2, 0.2), (1.6, 4.8), (-1.6, 4.8), (-4.2, 0.2)], 1.1)

    # A fat tube that is split along the top, with plates like broken slate.
    fat_tube(p, "Secondary", 4.0, 13.6, 4.2, 0.9, lip=0.2)
    collar(p, "Hardware", 4.6, 5.8, 4.2, 4.2, 1.0, sides=8, chamfer=0.25)
    for i in range(7):
        a = math.pi * (0.68 + 1.64 * i / 6)
        c, s = math.cos(a), math.sin(a)
        reach = (13.9, 12.6, 14.0, 13.2, 12.4, 14.0, 12.9)[i]
        p.horn("Primary", [(c * 5.3, 4.4, s * 5.3), (c * 5.9, 7.2, s * 5.9), (c * 5.4, 10.4, s * 5.4), (c * 4.5, reach, s * 4.5)], [1.3, 1.75, 1.35, 0.05], 6, 0.28, (-s, 0, c))
        p.horn("Accent", [(c * 6.0, 5.6, s * 6.0), (c * 6.3, 7.4, s * 6.3), (c * 5.8, 10.0, s * 5.8)], [0.05, 0.22, 0.04], 6)
    for x, z in ((1.7, 4.2), (-1.7, 4.2)):
        p.horn("Hardware", [(x, 5.6, z), (x * 1.1, 8.0, z + 0.7), (x * 0.9, 12.4, z + 0.1)], [0.55, 0.6, 0.35], 8)
        for k in range(4):
            p.slab("Hardware", cross(7.0 + k * 1.5, 0, 4.45), box(-1.9, -0.25, 1.9, 0.25, 0.1), 0.4, 0.06, both=True)

    # The seed on its altar behind the pivot.
    y, z, r = -8.6, 2.7, 1.75
    p.slab("Primary", cross(-5.4), p.chipped(box(-4.6, -5.0, 4.6, -0.2, 1.2), 1), 6.8, 0.4, both=True)
    p.turned("Hardware", (0, y, -0.6), (0, y, 0.8), [(0, 3.6), (0.2, 3.9), (0.5, 3.9), (0.6, 3.3), (0.8, 3.2), (1, 2.4)], 10)
    p.ball("Hardware", (0, y, z), r, 28)
    ring = [(math.cos(t * math.pi / 18) * 3.1, y + math.sin(t * math.pi / 18) * 3.0, z + math.sin(t * math.pi / 18 + 0.5) * 0.7) for t in range(37)]
    p.horn("Glow", ring, [0.11], 8)
    p.horn("Glow", [(a * 0.82, y + (b - y) * 0.82, z + (c - z) * 0.82) for a, b, c in ring], [0.05], 6)
    # The shell that broke: five claws around the bead. They touch it at their tips.
    for i, high in enumerate((6.2, 5.0, 6.7, 4.4, 5.8)):
        a = math.pi * 2 * i / 5 + 0.3
        c, s = math.cos(a), math.sin(a)
        tip = 2.6 if high < 5.5 else 1.3
        p.horn("Primary", [(c * 2.9, y + s * 2.9, 0.4), (c * 4.1, y + s * 4.0, 2.0), (c * 3.6, y + s * 3.5, 4.2), (c * tip, y + s * tip, high)], [0.8, 0.95, 0.75, 0.05], 6, 0.35, (-s, c, 0))
    for k, (x, at) in enumerate(((1, -1.6), (-1, -2.6))):
        p.horn("Primary", [(x * 4.2, -7.0, at), (x * 6.0, -9.0, at - 0.8), (x * 6.2, -11.4, at - 2.0), (x * 5.0, -13.6 + k * 0.8, at - 3.6)], [1.1, 0.95, 0.6, 0.05], 6, 0.5)
        for j in range(2):
            p.hose([(x * (1.2 + j), -11.6, -1.0), (x * (1.6 + j), -13.1, -0.6 - j * 0.3), (x * (1.4 + j), -13.3, -2.4), (x * (0.8 + j), -12.0, -3.8)], 0.26)
    flank(p, 4.4, [(-11.4, -3.2), (-9.8, -4.6), (-6.2, -4.6), (-5.8, -0.6), (-9.6, -0.8)], 0.9, layer="Secondary")
    plug(p, -12.0, 1.9, 2.3, 8, -2.6)
    return p
