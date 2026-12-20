"""Blacksmith: the Siege repair beam. A forge with an anvil on its roof, a hammer on each side and the fire behind a grate."""

from kit.kit import Part, box
from kit.mender import base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, flank, right, top

GRADE = "Siege"


def build():
    p = Part("SiegeRepairBeam", (8, 20, 8), seed=1106)
    base(p, "Surge", PLATE, PLATE)
    # The anvil, with its horn to the front.
    p.slab("Primary", top(2.8), box(-1.8, -8.6, 1.8, 2.8, 0.5), 0.3, 0.1)
    anvil = [(-7.4, 2.9), (-4.6, 2.9), (-5.0, 3.15), (-5.0, 3.35), (-4.0, 3.5), (-2.3, 3.75), (-2.2, 3.95), (-7.6, 3.95), (-7.6, 3.5), (-7.0, 3.35), (-7.0, 3.15)]
    p.slab("Accent", right(-0.85), anvil, 1.7, 0.1, both=True)
    for y in (-7.8, -4.0):
        p.slab("Primary", top(3.0), box(-1.7, y - 0.35, 1.7, y + 0.35, 0.1), 0.35, 0.08)
    # The forge: thick walls with a trim, and the hammer that hangs on them.
    flank(p, 1.5, [(-9.3, -2.6), (-8.3, -3.6), (-4.3, -3.6), (-4.3, 3.0), (-8.3, 3.0), (-9.3, 2.0)], 1.2, chips=1)
    for side, sign in SIDES:
        c = -6.7 * sign
        place = side(2.7 * sign)
        p.slab("Accent", place, [(c - 0.22, -2.9), (c + 0.22, -2.9), (c + 0.16, 1.0), (c - 0.16, 1.0)], 0.55, 0.1)
        p.slab("Primary", place, box(c - 1.35, 0.7, c + 1.35, 2.0, 0.25), 1.1, 0.2)
        p.slab("Accent", place, box(c + 0.95, 0.85, c + 1.6, 1.85, 0.1), 1.0, 0.12)
        p.slab("Accent", place, box(c - 1.6, 0.85, c - 0.95, 1.85, 0.1), 1.0, 0.12)
        for z in (-1.9, -0.4):
            p.slab("Detail", place, box(c - 0.55, z - 0.18, c + 0.55, z + 0.18, 0.06), 0.75, 0.06)
    # Plates around the coil like the hoops of a barrel, and the fire under them.
    for i in (-1, 1):
        p.slab("Primary", right(i * 1.5 - 0.5), [(3.6, 2.2), (6.9, 2.8), (6.9, 3.6), (6.2, 3.95), (4.2, 3.95), (3.6, 3.4)], 1.0, 0.2, both=True)
    p.slab("Primary", bottom(-2.6), box(-2.1, 3.4, 2.1, 7.2, 0.5), 1.0, 0.25)
    p.slab("Glow", bottom(-3.55), box(-1.2, 4.1, 1.2, 6.5, 0.2), 0.14, 0.03)
    for x in (-0.9, -0.3, 0.3, 0.9):
        p.slab("Accent", bottom(-3.5), box(x - 0.12, 3.9, x + 0.12, 6.7), 0.3, 0.05)
    # The heat in the throat of the trumpet, behind the grate.
    p.turned("Glow", (0, 7.7, 0), (0, 7.95, 0), [(0, 1.56), (1, 1.5)], 36)
    p.slab("Primary", bottom(-2.8), box(-1.8, -8.4, 1.8, 2.6, 0.5), 0.8, 0.2)
    for s in (1, -1):
        p.hose([(s * 1.3, -2.0, 3.0), (s * 1.5, 0.6, 3.6), (s * 1.4, 3.0, 3.4), (s * 1.5, 4.0, 3.0)], 0.2, "Detail", 10)
    return p
