"""Girder Gun: the Salvage railgun. Two girders of a harbor crane are the rails. The machine house with its cab and the
counterweights sit at the back, and the hook still hangs underneath."""

from mathutils import Vector

from kit.blend import core, scars, side_mount, slots
from kit.kit import Part, box
from kit.railgun import conductor
from kit.weapon import SIDES, cross, flip, left, out, right, top

GRADE = "Salvage"
MUZZLE = (0, 23.5, 0)
#         crane orange, faded sea blue, gray steel, black, wire rope
COLORS = ("#b14a22", "#2f5276", "#85888a", "#1b1b1c", "#6d6a62")


def girder(p, s):
    """An I-beam that lies flat: two flanges, a web and ribs."""
    low, high = 1.3, 4.3
    p.slab("Primary", right(-2.2), flip([(3, low), (23.2, low), (24, low + 0.55), (3, low + 0.55)], s), 4.4, 0.1, both=True)
    p.slab("Primary", right(-2.2), flip([(3, high - 0.55), (22.4, high - 0.55), (21.6, high), (3, high)], s), 4.4, 0.1, both=True)
    p.slab("Primary", right(-0.5), flip([(3, low + 0.3), (23.4, low + 0.3), (22.2, high - 0.3), (3, high - 0.3)], s), 1.0, 0.1, both=True)
    for y in (6.4, 9.8, 13.2, 16.6, 20.0):
        for x in (-2.0, 0.4):
            p.slab("Primary", right(x), flip(box(y - 0.22, low + 0.4, y + 0.22, high - 0.4), s), 1.6, 0.05, both=True)


def build():
    p = Part("SalvageRailgun", (10, 48, 10), seed=223)
    with p.group("Black core"):
        core(p, -14.0, 5.0, 1.95, strip="Accent")
    with p.group("Shared weapon mount"):
        side_mount(p, "Accent", side=5.0, inner=2.35)
    with p.group("Two crane girders"):
        for s in (1, -1):
            girder(p, s)
            conductor(p, s, 1.3, 1.5, "Accent", 5.0, 22.4)
            scars(p, out(s)(4.3 * s, 13.0), 1.3, 7.0, 8, "Accent")
    with p.group("Splice plates"):
        for s in (1, -1):
            for side, sign in SIDES:
                y = 14.9 * sign
                p.slab("Secondary", side(1.9 * sign), flip(box(y - 1.35, 1.75, y + 1.35, 3.85, 0.3), s), 0.62, 0.12)
                for a in (-0.75, 0.75):
                    p.bolt(side(2.52 * sign), y + a, 2.8 * s, 0, 0.3)
    with p.group("Muzzle buffers"):
        for s in (1, -1):
            shoe = [(20.6, 1.5), (23.3, 1.5), (23.3, 3.2), (22.4, 4.55), (20.6, 4.55)]
            for x in (-2.75, 1.65):
                p.slab("Secondary", right(x), flip(shoe, s), 1.1, 0.16, both=True)
            stripe = [(-1.6, -0.5), (-0.7, -0.5), (0.3, 0.6), (-0.6, 0.6)]
            for x in (-0.5, 1.2):
                p.slab("Accent", out(s)(4.28 * s, 19.2, 0), [(a + x, b) for a, b in stripe], 0.12, 0.03)
    with p.group("Machine house"):
        p.slab("Primary", right(-2.9), [(-17.6, -3.6), (-5.2, -3.6), (-4.6, -3.0), (-4.6, 3.4), (-5.8, 4.4), (-17.6, 4.4)], 5.8, 0.3, both=True)
        slots(p, 4.4, (-7.4, -8.8), 1.5, under=False)
        for y in (-12.4, -14.4, -16.4):
            p.slab("Hardware", top(4.4, y), box(-2.0, -0.3, 2.0, 0.3, 0.1), 0.35, 0.06)
        scars(p, right(2.9, -11.0, -1.9), 4.4, 1.1, 8, "Accent")
        scars(p, left(-2.9, -11.0, 0.8), 4.4, 2.0, 8, "Accent")
        for a in range(3):
            p.slab("Hardware", left(-2.88, -7.4 - a * 1.3, 0.6), box(-0.42, -1.9, 0.42, 1.9, 0.2), 0.14, 0.04)
    with p.group("Crane cab"):
        cab = [(-15.6, 0.0), (-8.0, 0.0), (-7.0, 1.0), (-7.8, 3.7), (-15.6, 3.7)]
        p.slab("Secondary", right(2.7), cab, 2.0, 0.24)
        for y0, y1, tilt in ((-15.0, -12.7, 0), (-12.2, -9.9, 0), (-9.4, -7.8, 0.5)):
            p.slab("Hardware", right(4.68), [(y0, 1.1), (y1, 1.1), (y1 - tilt, 3.1), (y0, 3.1)], 0.12, 0.04)
        p.slab("Accent", right(2.7), [(-15.9, 3.65), (-7.4, 3.65), (-7.4, 4.0), (-15.9, 4.0)], 2.2, 0.08)
    with p.group("Counterweights"):
        for k in range(4):
            y = -17.4 - 1.65 * k
            p.slab("Secondary" if k % 2 else "Accent", cross(y), p.chipped(box(-4.3, -4.5, 4.3, 4.6, 1.1), 2), 1.45, 0.24, both=True)
        p.slab("Hardware", cross(-17.0), box(-2.4, -2.6, 2.4, 2.6, 0.4), 6.6, 0.1)
        for x in (-2.6, 2.6):
            for z in (-2.8, 2.9):
                p.turned("Hardware", (x, -17.2, z), (x, -24.0, z), [(0, 0.45), (0.94, 0.45), (0.94, 0.75), (1, 0.75)], 6)
    with p.group("Hook block"):
        c = Vector((0, -10.6, -3.25))
        p.slab("Accent", right(-1.0, c.y, c.z), box(-1.5, -0.9, 1.5, 0.3, 0.4), 2.0, 0.14, both=True)
        hook = [c + Vector((0, a, b)) for a, b in ((-0.1, -0.5), (0.0, -0.95), (0.9, -1.2), (2.0, -1.15), (2.5, -0.55), (2.0, 0.0))]
        p.horn("Hardware", hook, [0.42, 0.42, 0.42, 0.36, 0.14], 10)
    with p.group("Boom stays"):
        for x in (-1.5, 1.5):
            p.turned("Accent", (x, -5.0, 4.05), (x, -5.0, 4.85), [(0, 0.5), (0.8, 0.5), (1, 0.35)], 12)
            p.turned("Accent", (x, 11.4, 4.2), (x, 11.4, 4.9), [(0, 0.5), (0.8, 0.5), (1, 0.35)], 12)
            p.horn("Hardware", [(x, -5.0, 4.66), (x, 3.0, 4.6), (x, 11.4, 4.68)], [0.17], 8)
    return p
