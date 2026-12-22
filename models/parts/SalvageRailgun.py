"""Girder Gun: the Salvage railgun. A harbor crane: lattice girders along both thick rails, the cab on the side and a stack of
counterweights at the back."""

from mathutils import Vector

from kit.kit import Part, box
from kit.railgun import KEEL, cuff, gun
from kit.shell import CHIPS, chips
from kit.weapon import SIDES, cross, right, top

GRADE = "Salvage"
MUZZLE = (0, 23.0, 0)
#         crane orange, faded sea blue, dirty white, black, bare steel
COLORS = ("#c0641f", "#33485c", "#d9d4c4", "#1b1b1c", "#8d9092")

SPINE = [(0, -16.4, 2.9), (0, -10, 2.7), (0, -2, 2.6), (0, 8, 2.35), (0, 23.4, 2.1)]
WIDTHS = [(2.4, 2.2), (2.6, 2.5), (2.6, 2.5), (2.2, 2.2), (1.8, 1.6)]
LOW_LINE = [*KEEL[:2], (0, 8, -2.35), (0, 20.8, -2.05)]
LOW = [(1.6, 1.4), (2.4, 2.4), (2.1, 2.1), (1.7, 1.5)]


def build():
    p = Part("SalvageRailgun", (10, 48, 10), seed=223)
    gun(p, 2, SPINE, WIDTHS, LOW_LINE, LOW, back=-17.5, strip="Detail")
    with p.group("Lattice girders"):
        for side, s in SIDES:
            for z in (0.95, 3.0):
                p.horn("Detail", [(s * 2.75, 4.0, z), (s * 2.55, 13.0, z), (s * 2.2, 21.6, z * 0.97)], [0.24], 8)
            for i in range(8):
                y = 4.6 + 2.1 * i
                x = s * (2.75 - 0.031 * i * 2.1)
                a, b = (0.95, 3.0) if i % 2 else (3.0, 0.95)
                p.turned("Detail", (x, y, a), (x, y + 2.1, b), [(0, 0.2), (1, 0.2)], 8)
            for y in (4.8, 21.2):
                p.turned("Hardware", (s * 1.2, y, 2.0), (s * 2.7, y, 2.0), [(0, 0.45), (0.8, 0.45), (0.82, 0.7), (1, 0.7)], 8)
                p.turned("Hardware", (s * 2.5, y, 0.8), (s * 2.5, y, 3.15), [(0, 0.3), (1, 0.3)], 8)
    with p.group("Crane bands"):
        cuff(p, 18.6, 1, 2.0, 3.75)
        cuff(p, 17.0, -1, 1.9, 3.6)
    with p.group("Crane cab"):
        cab = [(-15.6, 0.0), (-8.0, 0.0), (-7.0, 1.0), (-7.8, 3.7), (-15.6, 3.7)]
        p.slab("Secondary", right(1.6), cab, 3.1, 0.24)
        for y0, y1, tilt in ((-15.0, -12.7, 0), (-12.2, -9.9, 0), (-9.4, -7.8, 0.5)):
            p.slab("Hardware", right(4.68), [(y0, 1.1), (y1, 1.1), (y1 - tilt, 3.1), (y0, 3.1)], 0.12, 0.04)
        p.slab("Hardware", right(1.9), [(-15.9, 3.65), (-7.4, 3.65), (-7.4, 4.0), (-15.9, 4.0)], 3.0, 0.08)
    with p.group("Counterweights"):
        for k in range(4):
            y = -16.9 - 1.75 * k
            p.slab("Secondary", cross(y), box(-4.1, -4.4, 4.1, 4.5, 1.3), 1.45, 0.28, both=True)
        p.slab("Hardware", cross(-15.0), box(-2.4, -2.6, 2.4, 2.6, 0.4), 8.4, 0.1)
        for x in (-2.6, 2.6):
            for z in (-2.8, 2.9):
                p.turned("Hardware", (x, -16.8, z), (x, -24.0, z), [(0, 0.45), (0.94, 0.45), (0.94, 0.75), (1, 0.75)], 6)
        p.slab("Accent", top(4.45, -20.2), box(-1.3, -3.4, 1.3, 3.4, 0.3), 0.3, 0.08)
    with p.group("Hook block"):
        c = Vector((0, -10.6, -3.25))
        p.slab("Accent", right(-1.0, c.y, c.z), box(-1.5, -0.9, 1.5, 0.3, 0.4), 2.0, 0.14, both=True)
        hook = [c + Vector((0, a, b)) for a, b in ((-0.1, -0.5), (0.0, -0.95), (0.9, -1.2), (2.0, -1.15), (2.5, -0.55), (2.0, 0.0))]
        p.horn("Hardware", hook, [0.42, 0.42, 0.42, 0.36, 0.14], 10)
    chips(p, CHIPS[1], 5)
    chips(p, 14, 7, "Secondary")
    return p
