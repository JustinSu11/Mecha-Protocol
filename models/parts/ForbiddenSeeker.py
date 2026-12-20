"""Fate: the Forbidden seeker. A die sunk into the breech, and the thread of fate, wound on a spool, spun along the barrel and about to be cut."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, box
from kit.seeker import base, lens
from kit.small import PLATE
from kit.weapon import SIDES, bottom, cross, flank, top

GRADE = "Forbidden"
GLOW = "#a24dff"

# Each face of the die: the way it looks, its up, and the pips on it.
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 5: [(-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)]}
PIPS[6] = [(x, y) for x in (-1, 1) for y in (-1, 0, 1)]


def build():
    p = Part("ForbiddenSeeker", (8, 20, 8), seed=1012)
    base(p, "Seeker", PLATE, [(-3.95, -2.6), (-2.8, -3.5), (-0.6, -3.95), (2.2, -3.9), (3.95, -2.0), (3.95, 1.4), (4.9, 2.4), (2.2, 3.95), (-2.4, 3.95), (-3.95, 2.0)], (2, 2))
    lens(p)
    # The die stands on an edge in its socket, so three faces show from the side.
    die = Matrix.Translation((0, -6.2, 1.75)) @ Matrix.Rotation(0.5, 4, "Z") @ Matrix.Rotation(0.32, 4, "X")
    h = 1.6
    p.slab("Accent", die @ Matrix.Translation((0, 0, -h)), box(-h, -h, h, h, 0.28), 2 * h, 0.28, both=True)
    turns = ((6, Matrix.Identity(4)), (5, Matrix.Rotation(math.pi / 2, 4, "X")), (3, Matrix.Rotation(math.pi / 2, 4, "Y")))
    turns += ((1, Matrix.Rotation(-math.pi / 2, 4, "X")), (2, Matrix.Rotation(-math.pi / 2, 4, "Y")))
    for count, turn in turns:
        face = die @ turn
        for x, y in PIPS[count]:
            a, b = face @ Vector((x * 0.78, y * 0.78, h - 0.1)), face @ Vector((x * 0.78, y * 0.78, h + 0.14))
            p.turned("Glow", a, b, [(0, 0.3), (0.7, 0.3), (1, 0.2)], 12)
    # Five fingers of bone hold it.
    for i in range(5):
        a = 0.35 + math.tau * i / 5
        c, s = math.cos(a), math.sin(a)
        out = min(1.0, 3.3 / max(abs(c) * 3.0, 0.01))
        p.horn("Accent", [(c * 2.2 * out, -6.2 + s * 2.4, 0.4), (c * 2.75 * out, -6.2 + s * 2.9, 1.8), (c * 1.9, -6.2 + s * 2.0, 3.3)], [0.5, 0.42, 0.08], 6, 0.65, (-s, c, 0))
    # Broken slate, in layers that don't line up.
    for s in (1, -1):
        flank_side = [(-9.0, -2.4), (-6.4, -3.1), (-4.2, -2.6), (-4.3, 0.2), (-5.6, 0.8), (-8.0, 0.3), (-9.0, -0.4)]
        place, sign = SIDES[0] if s > 0 else SIDES[1]
        points = flank_side if sign > 0 else [(-a, b) for a, b in reversed(flank_side)]
        p.slab("Primary", place(1.5 * sign), p.chipped(points, 1, 0.5), 1.2, 0.25)
        p.slab("Primary", place(1.5 * sign) @ Matrix.Translation((-0.3 * sign, 0.1, 0)), [(a * 0.8 - 1.3 * sign, b * 0.7 - 0.3) for a, b in points], 1.7, 0.2)
    p.slab("Primary", top(2.8), p.chipped([(-1.8, -3.6), (1.6, -3.4), (1.9, 1.6), (0.6, 4.2), (-1.2, 3.4), (-1.9, 1.0)], 2, 0.5), 0.8, 0.2)
    p.slab("Primary", bottom(-2.8), p.chipped([(-1.7, -8.2), (1.8, -7.8), (1.6, 1.8), (0.2, 4.4), (-1.6, 2.2)], 2, 0.5), 0.8, 0.2)
    p.slab("Primary", cross(6.0), [(-1.5, -2.7), (0.6, -3.2), (1.8, -2.0), (1.5, 1.3), (-0.4, 2.2), (-1.8, 1.0)], 1.2, 0.25, both=True)
    # The spool under the barrel, the thread that winds around the barrel, and the shears that wait for it.
    p.turned("Accent", (-1.5, 4.3, -3.0), (1.5, 4.3, -3.0), [(0, 0.8), (0.12, 0.9), (0.2, 0.4), (0.24, 0.62), (0.76, 0.62), (0.8, 0.4), (0.88, 0.9), (1, 0.8)], 18)
    turns = [(0.3, 4.9, -2.6)]
    for i in range(22):
        a = i * 0.62 - math.pi / 2
        turns.append((math.cos(a) * 1.2, 5.4 + i * 0.16, math.sin(a) * 1.2))
    p.hose(turns, 0.12, "Detail", 8, clamps=False)
    for s in (1, -1):
        p.horn("Accent", [(-1.5, 4.8, s * 0.5 - 0.6), (-2.3, 6.6, s * 1.3 - 0.4), (-1.9, 9.3, s * 0.25 - 0.1)], [0.4, 0.45, 0.06], 6, 0.35, (0, 0, 1))
    p.turned("Accent", (-2.6, 5.6, -0.5), (-1.2, 5.6, -0.5), [(0, 0.42), (0.2, 0.5), (0.8, 0.5), (1, 0.4)], 14)
    flank(p, 1.5, [(3.6, -1.6), (5.0, -1.2), (4.8, 0.4), (3.8, 0.7)], 0.45, rivets=False, trim="Primary")
    return p
