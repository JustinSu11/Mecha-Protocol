"""Bounty Hunter: the Warlord seeker. A wanted poster smolders on both sides of the breech, over a belt of rounds and a pair of cuffs."""

import math

from mathutils import Matrix

from kit.kit import Part, box
from kit.seeker import EYE, base, lens
from kit.small import PLATE
from kit.weapon import SIDES, bottom, collar, cross, flank, top

GRADE = "Warlord"
GLOW = "#ff7a2a"


def build():
    p = Part("WarlordSeeker", (8, 20, 8), seed=1007)
    base(p, "Seeker", PLATE, [(-3.95, -2.2), (-2.3, -3.95), (2.6, -3.95), (4.6, -1.2), (4.6, 1.2), (2.6, 3.95), (-2.3, 3.95), (-3.95, 2.2)])
    lens(p)
    # The poster: burning edges behind torn paper, with a skull and two bars of text on it.
    for side, sign in SIDES:
        c = -6.5 * sign
        place = side(1.5 * sign) @ Matrix.Translation((c, 0, 0)) @ Matrix.Rotation(0.07 * sign, 4, "Z")
        p.slab("Primary", place, box(-2.3, -3.4, 2.3, 3.4, 0.7), 0.9, 0.2)
        burnt = [(-1.75, -2.9), (-0.9, -2.65), (-0.2, -2.95), (0.8, -2.7), (1.75, -2.9), (1.6, -1.2), (1.8, 0.4), (1.62, 1.5), (1.75, 2.9)]
        burnt += [(0.6, 2.75), (-0.4, 2.95), (-1.75, 2.85), (-1.6, 1.0), (-1.8, -0.6)]
        p.slab("Glow", place, burnt, 1.12, 0.06)
        p.slab("Accent", place, [(x * 0.84, y * 0.9) for x, y in burnt], 1.3, 0.06)
        skull = [(-0.45, -0.9), (0.45, -0.9), (0.5, -0.3), (0.85, 0.1), (0.85, 0.9), (0.45, 1.35), (-0.45, 1.35), (-0.85, 0.9), (-0.85, 0.1), (-0.5, -0.3)]
        p.slab("Primary", place, skull, 1.5, 0.08)
        for x in (-0.4, 0.4):
            p.slab("Accent", place, box(x - 0.2, 0.25, x + 0.2, 0.7, 0.08), 1.56, 0.03)
        for y, w in ((1.95, 1.1), (-1.5, 1.0), (-2.05, 0.7)):
            p.slab("Primary", place, box(-w, y - 0.16, w, y + 0.16, 0.05), 1.45, 0.05)
        for x in (-1.95, 1.95):
            for y in (-3.0, 3.0):
                p.bolt(place, x, y, 0.9, 0.2)
    # A belt of rounds over the roof.
    p.slab("Primary", top(2.8), [(-1.9, -8.4), (1.9, -8.4), (1.9, 2.4), (1.0, 4.0), (-1.0, 4.0), (-1.9, 2.4)], 0.5, 0.18)
    for i in range(9):
        y = -7.4 + i * 1.12
        p.turned("Accent", (-1.3, y, 3.45), (1.5, y, 3.45), [(0, 0.36), (0.06, 0.42), (0.1, 0.34), (0.62, 0.34), (0.7, 0.26), (0.9, 0.18), (1, 0.06)], 12)
    # The brim of a hat over the eye.
    x, z = EYE
    brim = [(x - 1.35, 4.2), (x + 1.35, 4.2), (x + 1.4, 8.4), (x + 0.8, 9.3), (x - 0.8, 9.3), (x - 1.4, 8.4)]
    p.slab("Primary", top(z + 1.15), brim, 0.35, 0.12)
    # The collar that the barrel comes out of, and two spikes that show it belongs to a warlord.
    p.slab("Primary", cross(6.0), box(-1.9, -2.9, 1.9, 1.35, 0.8), 1.3, 0.25, both=True)
    for s in (1, -1):
        p.horn("Accent", [(s * 1.5, 5.2, -2.2), (s * 2.6, 6.6, -2.9), (s * 2.4, 8.8, -2.5)], [0.55, 0.45, 0.05], 6, 0.6, (0, 0, 1))
    # The cuffs, on a bar under the frame.
    p.slab("Primary", bottom(-2.8), box(-1.4, -7.9, 1.4, 3.4, 0.5), 0.45, 0.15)
    for k, y in enumerate((-6.0, -4.3)):
        with p.placed(Matrix.Translation((0.3 - 0.6 * k, y, -3.0)) @ Matrix.Rotation(0.5 - k, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")):
            collar(p, "Accent", -0.2, 0.2, 0.62, 0.62, 0.22, sides=20, chamfer=0.07)
    flank(p, 1.5, [(4.0, -1.0), (4.6, -1.5), (5.4, -1.2), (5.4, 0.9), (4.6, 1.2), (4.0, 0.8)], 0.5, rivets=False)
    return p
