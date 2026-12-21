"""Contraband Crate: a violin case that never held a violin. Armored, chained and sealed, with light in its f-holes."""

import math

from mathutils import Matrix, Vector

from kit.crate import flat, front, side
from kit.kit import Part, box, frame, inset

SIZE = (11.0, 7.6, 12.0)
LOOK = ("#d3dedb", "#1d6470", "#f0603c", "#6ff5ff", "#1c2a33", "#8ba3a8")
OPEN = ("turn", (-4.75, 0.35, 0), (0, 0, 1), 112)
move = Matrix.Translation
# Half of the case from the front, (x, z) from the bottom up.
HALF = [(2.4, -4.9), (3.9, -4.1), (4.45, -2.7), (4.1, -1.35), (2.95, -0.45), (2.85, 0.3), (3.65, 1.1), (3.55, 2.1), (2.6, 2.85), (1.5, 3.2), (1.4, 5.5), (1.0, 5.95)]
SHAPE = [(x, z) for x, z in HALF] + [(-x, z) for x, z in reversed(HALF)]


def shell(p, channel, place, steps):
    p.loft(channel, place, [[(a.x, a.y, w) for a in inset(SHAPE, d)] for d, w in steps])


def body():
    p = Part("ContrabandCrate", SIZE, seed=51)
    m = front(0)
    # The back half: hollow, with an inner lip and light all over its floor.
    shell(p, "Primary", m, [(0.75, -1.7), (0.75, 0.2), (0.0, 0.2), (0.0, -1.9), (0.35, -2.3), (0.8, -2.5)])
    p.band("Secondary", m, SHAPE, -0.12, 0.35, -0.75, 0.6)
    p.loft("Glow", m, [[(a.x, a.y, w) for a in inset(SHAPE, 0.95)] for w in (-1.75, -1.1)])
    # Dark padding with the rack that holds the goods.
    for z, w in ((-3.2, 5.6), (-1.6, 5.4), (1.5, 4.4)):
        p.slab("Hardware", front(-1.2, 0, z), box(-w / 2, -0.2, w / 2, 0.2, 0.08), 0.7, 0.08)
    p.slab("Hardware", front(-1.2, 0, 1.5), box(-0.2, -5.0, 0.2, 3.2, 0.08), 0.6, 0.08)
    # Ribs around the back.
    b = m @ Matrix.Rotation(math.pi, 4, "Y") @ move((0, 0, 2.45))
    p.slab("Secondary", b, inset(SHAPE, 1.35), 0.3, 0.12)
    p.vent(b @ move((0, -2.4, 0.28)), 3.6, 2.0, 5)
    # The cradle: clamps that hold it upright.
    p.slab("Hardware", flat(0, -0.2, -5.7), box(-4.3, -3.0, 4.3, 3.2, 0.9), 0.6, 0.18, both=True)
    for s in (1, -1):
        p.slab("Secondary", front(-1.6, 0, 0), _side([(1.9, -5.3), (4.6, -5.3), (5.0, -4.6), (4.95, -2.9), (4.4, -2.6), (4.35, -3.9), (3.4, -4.7), (1.9, -5.1)], s), 1.5, 0.16, both=True)
        p.piston((s * 4.3, -2.3, -5.0), (s * 4.0, -2.3, -2.3), 0.34)
        for z in (-4.4, -3.4):
            p.bolt(side(s * 4.95, -0.85, z), 0, 0, 0, 0.22)
        # Hinges on the left, latches on the right.
    for z in (-2.7, 1.6):
        p.turned("Hardware", (-4.75, 0.35, z - 0.9), (-4.75, 0.35, z - 0.3), [(0, 0.3), (0.12, 0.4), (0.88, 0.4), (1, 0.3)], 16)
        p.turned("Hardware", (-4.75, 0.35, z + 0.3), (-4.75, 0.35, z + 0.9), [(0, 0.3), (0.12, 0.4), (0.88, 0.4), (1, 0.3)], 16)
        x = 4.35 if z < 0 else 3.6
        for d in (-0.6, 0.6):
            p.slab("Hardware", flat(0, 0, z + d - 0.28), [(-4.95, -0.9), (-x + 0.3, -0.9), (-x + 0.3, -0.3), (-4.6, 0.6), (-4.95, 0.6)], 0.56, 0.08, both=True)
        p.slab("Hardware", side(x - 0.05, -0.8, z), box(-0.7, -0.5, 0.6, 0.5, 0.12), 0.4, 0.1)
    # The handle, and the handcuff still locked to it.
    p.slab("Hardware", side(2.9, -0.9, 0), box(-0.6, -1.0, 0.6, 1.0, 0.2), 0.5, 0.1)
    p.horn("Hardware", [(3.2, -0.9, -0.75), (4.7, -0.9, -0.75), (5.05, -0.9, -0.4), (5.05, -0.9, 0.5), (4.7, -0.9, 0.85), (3.2, -0.9, 0.85)], [0.26], 12)
    p.turned("Accent", (5.05, -0.9, -0.45), (5.05, -0.9, 0.55), [(0, 0.34), (0.1, 0.42), (0.9, 0.42), (1, 0.34)], 16)
    link = [(math.cos(math.pi / 9 * i) * 0.32, math.sin(math.pi / 9 * i) * 0.5) for i in range(18)]
    spots = [(5.15, -0.85), (5.3, -1.5), (5.45, -2.15), (5.55, -2.8)]
    for i, (x, z) in enumerate(spots):
        way = (1, 0, 0) if i % 2 else (0, 1, 0)
        out = (0, -0.09, 0) if i % 2 else (0.09, 0, 0)
        p.band("Detail", frame(Vector((x, -0.9, z)) - Vector(out), way, (0, 0, 1)), link, 0, 0.17, 0, 0.17)
    cuff = frame((5.45, -0.9, -4.1), (0, 1, 0), (0, 0, 1))
    circle = [(math.cos(math.pi / 14 * i) * 0.95, math.sin(math.pi / 14 * i) * 0.95) for i in range(28)]
    p.band("Detail", cuff, circle, 0, 0.26, 0, 0.36)
    p.slab("Detail", cuff @ move((0, 0.85, -0.08)), box(-0.45, -0.25, 0.45, 0.3, 0.1), 0.5, 0.06)
    return p


def _side(points, s):
    """A shape drawn for the crate's right side, on a front plane, or its mirror image on the left."""
    out = [(-s * x, z) for x, z in points]
    return out if s < 0 else list(reversed(out))


def lid():
    p = Part("ContrabandCrateLid", SIZE, seed=52)
    m = front(0)
    # Everything on the shell starts inside its thickness, so none of it shows from behind when it is open.
    on = m @ move((0, 0, 1.75))
    # The front half: an armored belly in two steps.
    shell(p, "Primary", m, [(0.75, 0.9), (0.75, 0.24), (0.0, 0.24), (0.0, 1.5), (0.3, 1.85), (0.75, 2.0)])
    p.band("Secondary", m, SHAPE, -0.12, 0.35, 0.35, 0.55)
    p.band("Secondary", m, SHAPE, 0.75, 1.1, 1.95, 0.2)
    low = [(-2.0, -4.0), (2.0, -4.0), (3.0, -3.3), (3.1, -2.2), (2.4, -1.4), (-2.4, -1.4), (-3.1, -2.2), (-3.0, -3.3)]
    p.slab("Primary", on, low, 0.75, 0.2)
    p.slab("Primary", on, [(-1.9, 1.15), (1.9, 1.15), (2.4, 1.6), (2.2, 2.2), (1.2, 2.7), (-1.2, 2.7), (-2.2, 2.2), (-2.4, 1.6)], 0.65, 0.18)
    # The neck: a ribbed spine up to the head.
    p.slab("Secondary", on, box(-0.42, 2.4, 0.42, 5.0, 0.14), 0.75, 0.14)
    for i in range(5):
        p.slab("Hardware", on, box(-0.6, 2.9 + i * 0.42, 0.6, 3.1 + i * 0.42, 0.05), 0.87, 0.05)
    # The f-holes, lit from inside.
    for s in (1, -1):
        hole = [(1.0, -1.0), (1.35, -1.25), (1.75, -1.0), (1.65, -0.55), (1.3, 0.05), (1.3, 0.55), (1.6, 0.9), (1.35, 1.15), (0.95, 0.95), (0.85, 0.45), (1.0, -0.15), (1.25, -0.7)]
        plate = [(0.55, -1.45), (1.5, -1.6), (2.15, -1.05), (2.0, -0.3), (1.8, 0.3), (2.05, 0.95), (1.5, 1.5), (0.6, 1.35), (0.4, 0.4), (0.55, -0.3)]
        p.slab("Hardware", on, _side(plate, s), 0.45, 0.08)
        p.slab("Glow", on, _side(hole, s), 0.57, 0.04)
    # The exposed core in the belly, behind bars.
    c = front(2.4, 0, -2.7)
    p.turned("Hardware", c @ Vector((0, 0, 0)), c @ Vector((0, 0, 0.6)), [(0, 1.15), (0.5, 1.15), (1, 0.95)], 32)
    p.turned("Glow", c @ Vector((0, 0, 0.5)), c @ Vector((0, 0, 0.75)), [(0, 0.75), (0.5, 0.72), (1, 0.4)], 28)
    for i in range(6):
        p.slab("Hardware", c @ Matrix.Rotation(math.pi / 3 * i, 4, "Z"), [(0.3, -0.07), (0.95, -0.1), (0.95, 0.1), (0.3, 0.07)], 0.86, 0.04)
    p.ring_of_bolts(c, 1.45, 6, 0.08, 0.16)
    # A customs seal across the middle, cut through.
    for s in (1, -1):
        torn = [(2.1, -0.4), (2.95, -0.4), (2.95, 0.4), (2.25, 0.4), (2.0, 0.2), (2.2, 0.0)]
        p.slab("Accent", on, _side(torn, s), 0.35, 0.05)
    p.slab("Accent", on, box(-0.35, -1.2, 0.35, 1.0, 0.12), 0.55, 0.08)
    # Shipped too often: a patch, a dent plate and rivets along the shoulders.
    p.patch("Detail", on, 2.45, -3.0, 0.9, 1.2, 0.2)
    p.rivets(on, [Vector(a) for a in inset(SHAPE, 0.92)], 0.42, 1.0)
    for z in (-2.7, 1.6):
        x = 4.35 if z < 0 else 3.6
        # Hinge knuckle and latch.
        p.turned("Hardware", (-4.75, 0.35, z - 0.26), (-4.75, 0.35, z + 0.26), [(0, 0.3), (0.15, 0.4), (0.85, 0.4), (1, 0.3)], 16)
        p.slab("Hardware", flat(0, 0, z - 0.24), [(-4.95, 0.4), (-4.5, 0.2), (-x + 0.3, 0.7), (-x + 0.3, 1.4), (-4.4, 1.2), (-4.95, 0.8)], 0.48, 0.08, both=True)
        p.slab("Accent", side(x - 0.05, 0.75, z), box(-0.5, -0.42, 0.65, 0.42, 0.12), 0.45, 0.1)
        p.bolt(side(x + 0.4, 0.95, z), 0, 0, 0, 0.17)
    return p
