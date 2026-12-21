"""Decree: the Warlord railgun. An old iron hand press that prints the warlord's orders. Its two columns run on as the rails, and
the big screw pushes the platen onto a block of glowing type."""

import math

from mathutils import Vector

from kit.blend import coil, core, scars, shells, side_mount, slots
from kit.kit import Part, box
from kit.railgun import conductor
from kit.weapon import SIDES, cross, flip, right, top

GRADE = "Warlord"
MUZZLE = (0, 23.0, 0)
GLOW = "#ff3b2f"
#         dark press iron, royal purple, brass, black, worn steel
COLORS = ("#4a3a3a", "#51306f", "#b4873a", "#17161a", "#8a8480")

COLUMN = [(0, 1.0), (0.4, 1.0), (0.41, 1.45), (0.425, 1.45), (0.43, 1.15), (0.45, 1.15), (0.455, 1.45), (0.47, 1.45), (0.475, 1.0)]
COLUMN += [(0.7, 0.95), (0.705, 1.3), (0.72, 1.3), (0.725, 0.95), (0.9, 0.92)]
COLUMN += [(0.905, 1.3), (0.915, 1.3), (0.92, 1.05), (0.955, 1.55), (0.965, 1.55), (0.97, 1.2), (0.99, 0.8), (1, 0.35)]


def build():
    p = Part("WarlordRailgun", (10, 48, 10), seed=241)
    with p.group("Black core with the light strip"):
        core(p, -5.4, 6.4, 1.95)
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.25, 3.9), (-4.6, 2.25, 4.3), (4.2, 2.25, 4.3), (6.2, 2.0, 4.05)], "Secondary")
        slots(p, 4.28, (-3.0, -1.7), 1.0)
        for i in range(3):
            p.slab("Accent", top(4.28, 0.6 + 1.2 * i), [(-0.9, 0), (0, -0.4), (0.9, 0), (0, 0.4)], 0.14, 0.04)
    with p.group("Shared weapon mount"):
        side_mount(p, "Detail", side=5.0, inner=2.35)
    with p.group("Two press columns"):
        for s in (1, -1):
            z = 2.75 * s
            p.turned("Primary", (0, -21.5, z), (0, 24, z), COLUMN, 20)
            conductor(p, s, 1.35, 0.8, y1=20.6)
            p.slab("Hardware", right(-0.5), flip(box(6.0, 1.5, 20.6, 2.4), s), 1.0, 0.05, both=True)
        for s in (1, -1):
            for y in (13.0, 19.8):
                p.turned("Accent", (0, y - 0.35, 2.75 * s), (0, y + 0.35, 2.75 * s), [(0, 1.0), (0.2, 1.42), (0.8, 1.42), (1, 1.0)], 20)
    with p.group("Outer columns"):
        for x in (-3.5, 3.5):
            for z in (-3.0, 3.0):
                p.turned("Primary", (x, -21.0, z), (x, -4.0, z), [(0, 0.95), (0.06, 0.95), (0.08, 0.62), (0.44, 0.7), (0.46, 0.95), (0.52, 0.95), (0.54, 0.7), (0.9, 0.62), (0.92, 0.95), (1, 0.95)], 14)
    with p.group("Crown of the press"):
        crown = [(-4.6, -3.4), (-3.4, -4.6), (3.4, -4.6), (4.6, -3.4), (4.6, 2.4), (3.6, 3.7), (2.2, 3.9), (0.9, 4.95), (-0.9, 4.95), (-2.2, 3.9), (-3.6, 3.7), (-4.6, 2.4)]
        p.slab("Secondary", cross(-20.4), crown, 2.5, 0.35, both=True)
        p.band("Accent", cross(-20.4), crown, 0.42, 0.85, 2.5, 0.16)
        p.turned("Accent", (0, -22.7, 0), (0, -24, 0), [(0, 2.5), (0.3, 2.5), (0.4, 2.0), (0.7, 2.0), (0.8, 1.5), (1, 1.1)], 24)
        p.turned("Glow", (0, -23.0, 0), (0, -23.25, 0), [(0, 2.25), (1, 2.25)], 24)
        for i in range(8):
            a = math.tau * i / 8
            q = Vector((math.cos(a) * 3.1, -22.7, math.sin(a) * 3.1))
            p.turned("Detail", q, q - Vector((0, 0.5, 0)), [(0, 0.36), (0.7, 0.36), (1, 0.2)], 6)
    with p.group("Big screw"):
        p.turned("Hardware", (0, -21, 0), (0, -11.6, 0), [(0, 1.35), (1, 1.35)], 20)
        coil(p, "Accent", -20.0, -13.4, 1.4, 6, 0.34)
        p.turned("Primary", (0, -13.6, 0), (0, -11.4, 0), [(0, 1.8), (0.15, 2.1), (0.8, 2.1), (1, 2.6)], 20)
    with p.group("Press bar"):
        for s in (-1, 1):
            p.horn("Primary", [(s * 1.2, -12.6, 0), (s * 3.2, -13.2, 0), (s * 4.3, -14.8, 0), (s * 4.35, -17.6, 0)], [0.5, 0.42, 0.42, 0.42], 10)
            p.turned("Accent", (s * 4.35, -17.2, 0), (s * 4.35, -19.0, 0), [(0, 0.45), (0.15, 0.62), (0.8, 0.55), (1, 0.35)], 12)
    with p.group("Platen"):
        p.slab("Primary", cross(-9.6), box(-4.3, -4.4, 4.3, 4.4, 0.9), 1.7, 0.3, both=True)
        p.band("Accent", cross(-9.6), box(-4.3, -4.4, 4.3, 4.4, 0.9), 0.4, 0.8, 1.7, 0.14)
        scars(p, top(4.4, -10.4), 3.0, 0.4, 5, "Detail")
    with p.group("Block of glowing type"):
        p.slab("Hardware", cross(-5.2), box(-3.8, -3.9, 3.8, 3.9, 0.5), 3.4, 0.2, both=True)
        for side, s in SIDES:
            for i in range(5):
                for j in range(2):
                    if (i, j) == (2, 1):
                        continue
                    y, z = -7.8 + 1.2 * j, -2.4 + 1.2 * i
                    p.slab("Glow", side(3.75 * s), [(a * s, b) for a, b in box(y - 0.4, z - 0.4, y + 0.4, z + 0.4, 0.12 + 0.1 * ((i + j) % 3))][:: s], 0.3, 0.06)
        for i in range(5):
            for j in range(2):
                y, x = -7.8 + 1.2 * j, -2.4 + 1.2 * i
                p.slab("Glow", top(3.85, y, x), box(-0.4, -0.4, 0.4, 0.4, 0.12 + 0.1 * ((i + j) % 3)), 0.3, 0.06)
    return p
