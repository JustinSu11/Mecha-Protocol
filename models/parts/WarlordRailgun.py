"""Decree: the Warlord railgun. A plain one, with a wax-red seal on both sides of the breech and rails like two halberds."""

import math

from kit.kit import Part, box
from kit.railgun import RAILS, base, clamp, mantlet, shoe
from kit.weapon import SIDES, bottom, cross, flank, flank_slab, flip, out, right, top

GRADE = "Warlord"
GLOW = "#ff3324"


def build():
    p = Part("WarlordRailgun", (10, 48, 10), seed=311)
    half, _ = RAILS["Railgun"]
    shield = [(-5.8, -2.4), (-3.6, -4.7), (3.6, -4.7), (5.6, -2.0), (5.6, 2.0), (3.6, 4.7), (-3.6, 4.7), (-5.8, 2.4)]
    base(p, "Railgun", [(-a, b) for a, b in reversed(shield)], shield)

    # Pointed plates along the body, like a row of shields.
    w = 2.5
    for side, z in ((top, 2.1), (bottom, -2.1)):
        for y in (-19.6, -11.0):
            plate = [(-w, y), (w, y), (w, y + 5.8), (1.0, y + 8.0), (-1.0, y + 8.0), (-w, y + 5.8)]
            p.armor("Primary", side(z), plate, 1.2, layer="Primary", chips=1)
    flank(p, 1.9, [(-12.6, -2.6), (-6.0, -2.6), (-6.0, 2.6), (-12.6, 2.6)], 1.0, chips=1)

    # The seal: light behind a scalloped disk with a crossed stamp, and two ribbons below it.
    for side, sign in SIDES:
        c = -16.9 * sign
        place = side(1.9 * sign)
        turns = [math.pi * 2 * i / 28 for i in range(28)]
        rim = [(c + math.cos(a) * (2.65 + i % 2 * 0.35), math.sin(a) * (2.65 + i % 2 * 0.35)) for i, a in enumerate(turns)]
        p.slab("Primary", place, box(c - 3.6, -3.4, c + 3.6, 3.4, 1.4), 0.8, 0.25)
        p.slab("Glow", place, rim, 1.25, 0.12)
        disk = [(c + math.cos(a) * 2.2, math.sin(a) * 2.2) for a in turns]
        p.band("Accent", place, disk, 0.0, 0.45, 1.2, 0.45)
        for turn in (0.6, 2.54):
            u, v = math.cos(turn), math.sin(turn)
            sword = ((-1.9, -0.18), (1.2, -0.28), (1.9, 0), (1.2, 0.28), (-1.9, 0.18))
            p.slab("Accent", place, [(c + u * a - v * b, v * a + u * b) for a, b in sword], 1.6 + turn * 0.04, 0.08)
        for k, (x, low) in enumerate(((-1.2, -4.9), (0.4, -4.5))):
            ribbon = [(c + x, low + 0.6), (c + x + 0.5, low + 1.1), (c + x + 1.0, low + 0.6), (c + x + 0.9, -2.2), (c + x + 0.1, -2.2)]
            p.slab("Accent", place, ribbon, 1.0 - k * 0.1, 0.08)
    p.slab("Primary", cross(-19.8), box(-3.2, -3.2, 3.2, 3.2, 1.2), 1.8, 0.35, both=True)
    # A crown around the breech.
    for i in range(7):
        a = math.pi * (0.02 + 0.96 * i / 6)
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 2.2, -20.4, s * 2.2), (c * 3.3, -21.8, s * 3.2), (c * 3.5, -23.6, s * 3.9)], [0.6, 0.5, 0.05], 6, 0.45, (-s, 0, c))

    mantlet(p, [(-2.2, -4.6), (2.2, -4.6), (3.8, -2.4), (3.8, 2.4), (2.2, 4.6), (-2.2, 4.6), (-3.8, 2.4), (-3.8, -2.4)])
    for s in (1, -1):
        p.armor("Primary", out(s)(2.9 * s), [(-1.9, 6.0), (1.9, 6.0), (1.9, 11.6), (0.7, 14.0), (-0.7, 14.0), (-1.9, 11.6)], 0.9)
        for y in (15.6, 18.2):
            clamp(p, s, y, half, 1.3, 3.0, 0.6)
        # The axe blade of the halberd, and its spike.
        p.slab("Primary", right(-0.5), flip([(19.8, 2.8), (23.2, 2.8), (23.9, 4.7), (22.4, 4.2), (20.8, 4.3), (19.3, 4.8)], s), 1.0, 0.3, both=True)
        shoe(p, s, half, [(19.8, 1.5), (23.2, 1.5), (23.9, 2.1), (23.0, 3.1), (19.8, 3.1)], 0.45, "Accent")
    flank_slab(p, "Accent", 3.0, [(4.4, -1.6), (7.6, -0.9), (8.8, 0), (7.6, 0.9), (4.4, 1.6)], 1.0)
    for x in (-1, 1):
        p.hose([(x * 2.8, -6.2, -3.0), (x * 3.2, -2.0, -4.6), (x * 2.8, 2.4, -4.6), (x * 2.2, 5.0, -3.6)], 0.24)
    p.vent(top(3.5, -7.0), 2.2, 2.6, 4, "Detail")
    return p
