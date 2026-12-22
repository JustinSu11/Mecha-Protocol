"""Decree: the Warlord railgun. An iron hand press that prints the warlord's orders: its screw and columns stand open at the back,
and the block of type under the platen is still red hot."""

import math

from mathutils import Vector

from kit.blend import coil
from kit.kit import Part, box
from kit.railgun import KEEL, KEEL_WIDTHS, WIDTHS, cuff, gun
from kit.shell import CHIPS, chips, shell
from kit.weapon import SIDES, cross, top

GRADE = "Warlord"
MUZZLE = (0, 23.0, 0)
GLOW = "#ff5a3c"
#         dark press iron, royal purple, seal red, black, worn steel
COLORS = ("#2f2b38", "#4d3f63", "#b8322a", "#141317", "#8a8480")

SPINE = [(0, -9.0, 2.9), (0, -5, 2.7), (0, 0, 2.5), (0, 9, 2.2), (0, 23.6, 1.75)]
LOW = [(0, -8.6, -2.6), *KEEL[1:]]


def build():
    p = Part("WarlordRailgun", (10, 48, 10), seed=241)
    gun(p, 7, SPINE, [(2.2, 2.2), (2.4, 2.4), *WIDTHS[2:]], LOW, [(1.9, 2.0), *KEEL_WIDTHS[1:]], back=-9)
    with p.group("Long side blades"):
        for s in (1, -1):
            shell(p, "Accent", [(s * 2.2, -6.0, 3.2), (s * 2.5, 2.0, 2.8), (s * 1.6, 15.0, 2.3)], [(0.5, 0.5), (0.9, 0.7), (0.2, 0.3)], (s, 0, 0.25), side=(0, 0, 1))
    with p.group("Outer columns"):
        for x in (-3.5, 3.5):
            for z in (-3.0, 3.0):
                p.turned("Secondary", (x, -21.0, z), (x, -4.0, z), [(0, 0.95), (0.06, 0.95), (0.08, 0.62), (0.44, 0.7), (0.46, 0.95), (0.52, 0.95), (0.54, 0.7), (0.9, 0.62), (0.92, 0.95), (1, 0.95)], 14)
    with p.group("Crown of the press"):
        crown = [(-4.6, -3.4), (-3.4, -4.6), (3.4, -4.6), (4.6, -3.4), (4.6, 2.4), (3.6, 3.7), (2.2, 3.9), (0.9, 4.95), (-0.9, 4.95), (-2.2, 3.9), (-3.6, 3.7), (-4.6, 2.4)]
        p.slab("Primary", cross(-20.4), crown, 2.5, 0.35, both=True)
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
        p.turned("Secondary", (0, -13.6, 0), (0, -11.4, 0), [(0, 1.8), (0.15, 2.1), (0.8, 2.1), (1, 2.6)], 20)
    with p.group("Press bar"):
        for s in (-1, 1):
            p.horn("Hardware", [(s * 1.2, -12.6, 0), (s * 3.2, -13.2, 0), (s * 4.3, -14.8, 0), (s * 4.35, -17.6, 0)], [0.5, 0.42, 0.42, 0.42], 10)
            p.turned("Accent", (s * 4.35, -17.2, 0), (s * 4.35, -19.0, 0), [(0, 0.45), (0.15, 0.62), (0.8, 0.55), (1, 0.35)], 12)
    with p.group("Platen"):
        p.slab("Secondary", cross(-9.6), box(-4.3, -4.4, 4.3, 4.4, 0.9), 1.7, 0.3, both=True)
        p.band("Accent", cross(-9.6), box(-4.3, -4.4, 4.3, 4.4, 0.9), 0.4, 0.8, 1.7, 0.14)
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
    with p.group("Red bands"):
        cuff(p, 18.4, 1, 1.4, 3.2)
        cuff(p, 16.6, -1, 1.3, 3.1)
    chips(p, CHIPS[6], 5)
    return p
