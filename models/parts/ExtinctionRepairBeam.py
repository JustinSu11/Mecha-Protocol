"""Last Rites: the Extinction repair beam. A coffin for a breech, candles on its roof and a small lantern that hangs under the coil."""

import math

from mathutils import Matrix

from kit.kit import Part, box
from kit.mender import base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, cross, flank, right, top

GRADE = "Extinction"
GLOW = "#9fd0ff"


def build():
    p = Part("ExtinctionRepairBeam", (8, 20, 8), seed=1110)
    base(p, "Repair beam", PLATE, PLATE, (2, 1))
    # The core in the fork: a closed bud of bone.
    for i in range(5):
        a = math.tau * i / 5
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 0.5, 6.9, s * 0.5), (c * 0.75, 7.9, s * 0.75), (c * 0.15, 9.3, s * 0.15)], [0.4, 0.45, 0.06], 6, 0.6, (-s, 0, c))
    # The coffin around the breech: a lid on each side, with a narrow foot at the back.
    for side, sign in SIDES:
        lid = [(-9.5, -1.5), (-5.8, -3.2), (-4.2, -2.3), (-4.2, 2.3), (-5.8, 3.2), (-9.5, 1.5)]
        place = side(1.45 * sign)
        points = lid if sign > 0 else [(-a, b) for a, b in reversed(lid)]
        p.armor("Primary", place, points, 1.0, layer="Primary")
        # A figure with folded hands on the lid: ribs, arms and a skull, in relief.
        at = place @ Matrix.Translation((-6.4 * sign, 0, 1.3))
        f = lambda x: x * sign
        p.slab("Accent", at, box(min(f(0.55), f(1.45)), -0.45, max(f(0.55), f(1.45)), 0.45, 0.2), 0.45, 0.14)
        robe = [(0.45, -0.75), (0.45, 0.75), (-0.1, 0.95), (-2.1, 0.4), (-2.1, -0.4), (-0.1, -0.95)]
        p.slab("Accent", at, [(f(a), b) for a, b in (robe if sign > 0 else robe[::-1])], 0.28, 0.08)
        for s in (1, -1):
            with_turn = at @ Matrix.Translation((f(-0.35), 0, 0)) @ Matrix.Rotation(s * 0.6, 4, "Z")
            p.slab("Accent", with_turn, box(-0.15, -0.75, 0.15, 0.75, 0.06), 0.42 + 0.06 * s, 0.06)
        for k in range(2):
            p.slab("Primary", at, box(min(f(-1.2 - k * 0.45), f(-1.35 - k * 0.45)), -0.6, max(f(-1.2 - k * 0.45), f(-1.35 - k * 0.45)), 0.6, 0.03), 0.34, 0.04)
    # Candles of different heights on the roof, in wax that has run down.
    p.slab("Primary", top(2.8), box(-1.7, -8.4, 1.7, 2.2, 0.5), 0.3, 0.1)
    for x, y, h in ((-0.9, -7.4, 0.55), (0.5, -6.9, 0.8), (-0.2, -5.6, 0.45), (0.9, -5.2, 0.6), (-0.9, -0.6, 0.7), (0.1, 0.2, 0.5), (0.9, -0.2, 0.8)):
        p.turned("Accent", (x, y, 2.95), (x, y, 3.1 + h), [(0, 0.5), (0.18, 0.46), (0.3, 0.3), (0.9, 0.28), (0.95, 0.33), (1, 0.2)], 12)
        p.turned("Detail", (x, y, 3.05 + h), (x, y, 3.12 + h), [(0, 0.08), (1, 0.04)], 6)
    # The lantern: a wick behind six bars, a roof and a ring, on a chain.
    y = 5.2
    p.turned("Accent", (0, y, -2.45), (0, y, -2.15), [(0, 0.55), (0.5, 0.4), (1, 0.2)], 12)
    p.turned("Accent", (0, y, -3.95), (0, y, -3.72), [(0, 0.6), (0.4, 0.85), (1, 0.85)], 6)
    p.turned("Accent", (0, y, -2.72), (0, y, -2.4), [(0, 0.9), (0.3, 0.9), (1, 0.4)], 6)
    p.turned("Glow", (0, y, -3.75), (0, y, -2.68), [(0, 0.32), (0.35, 0.42), (0.7, 0.28), (1, 0.08)], 12)
    for i in range(6):
        a = math.tau * i / 6
        p.turned("Accent", (math.cos(a) * 0.72, y + math.sin(a) * 0.72, -3.78), (math.cos(a) * 0.72, y + math.sin(a) * 0.72, -2.66), [(0, 0.07), (1, 0.07)], 6)
    for s in (1, -1):
        p.horn("Accent", [(s * 0.2, 3.2, -2.5), (s * 1.0, 4.0, -2.6), (s * 0.35, y, -2.35)], [0.3, 0.22, 0.16], 8)
        # Beads that hang between the pivot and the coil.
        for k in range(9):
            t = k / 8
            p.ball("Accent", (s * (1.6 + 0.45 * math.sin(math.pi * t)), 3.6 + t * 2.7, 1.3 - 1.6 * math.sin(math.pi * t) * 0.8), 0.2, 8)
        rib = [(s * 0.6, 4.9, 2.2), (s * 2.5, 5.0, 2.2), (s * 2.7, 5.1, 0.2), (s * 2.0, 5.2, -1.5)]
        p.horn("Accent", rib, [0.35, 0.38, 0.32, 0.08], 8, 0.8, (0, 1, 0))
    p.slab("Accent", right(-0.55), [(3.2, 2.2), (6.2, 2.0), (6.2, 2.6), (4.6, 3.3), (3.2, 3.3)], 1.1, 0.15, both=True)
    p.slab("Primary", bottom(-2.8), p.chipped(box(-1.7, -8.2, 1.7, 2.6, 0.5), 2, 0.5), 0.7, 0.2)
    p.slab("Primary", cross(3.4), box(-2.3, -2.5, 2.3, 2.5, 0.8), 0.7, 0.2, both=True)
    flank(p, 1.45, [(2.4, -1.6), (3.6, -1.2), (3.6, 1.2), (2.4, 1.6)], 0.8, rivets=False, trim="Primary")
    return p
