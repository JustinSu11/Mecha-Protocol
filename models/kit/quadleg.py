"""The twelve quadruped legs, each with its own design. The God leg is the one of the row Justin approved on 2026-12-22, see
docs/references/mech-look/rarity-row.jpg. The others share its joints and its finish: heavy, one knee, a broad foot.

Everything here is built at the size of that row, with the hip at the origin, the foot at x 43 and the ground at z -30. `fit`
then scales it evenly into the block. Never squeeze it into another block, or the long slanted blade turns into a column."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, along, box, frame
from kit.shell import GROOVE, KEEL, SECTION, SQUARE, chips, plating, shell

SIZE = (40, 18, 43)
SCALE = 43 / 60  # from the hip to the ground is half the block
FIT = Matrix.Translation((-17.19, 0, 0)) @ Matrix.Scale(SCALE, 4)
HIP, KNEE, ANKLE = Vector((0, 0, 0)), Vector((21, 0, 11)), Vector((41, 0, -19))
OUT = Vector((1, 0, 0.6))
BLADE = [Vector(q) for q in ((12.5, 0, 25.5), (22.5, 0, 18.0), (31.8, 0, 4.0), (41.0, 0, -14.5))]
WIDTHS = [(0.7, 0.9), (3.4, 3.2), (5.3, 5.0), (5.7, 5.2), (4.9, 4.7), (4.3, 4.4)]
CUFF, DOWN = Vector((41.0, 0, -13.5)), Vector((0.36, 0, -1)).normalized()
# Chips of bare metal on the thigh, the shin and the foot, for each grade.
WEAR = [150, 120, 95, 75, 60, 50, 22, 20, 18, 0, 0, 0]


def new(name, seed=7):
    p = Part(name, SIZE, seed)
    p.bevel = 0.22 * SCALE
    return p


def thigh(p, grade):
    """Call it inside `p.piece("Thigh")`."""
    p.joint((0, -3.6, 0), (0, 3.6, 0), 3.7)
    p.joint((0, 3.6, 0), (0, -4.2, 0), 2.6)
    way = (KNEE - HIP).normalized()
    p.loft("Hardware", along(HIP, KNEE, (0, 1, 0)), [[(a, b, z) for a, b in box(-1.7, -1.5, 1.7, 1.5, 0.5)] for z in (0, (KNEE - HIP).length)])
    line = [HIP + way * 2.6 + Vector((-0.2, 0, 0.8)), HIP + way * 12 + Vector((0, 0, 1.8)), KNEE - way * 3.6 + Vector((0, 0, 0.8))]
    shell(p, "Primary", line, [(4.2, 3.8), (5.2, 4.8), (4.6, 4.4), (3.4, 3.2)], (-0.4, 0, 1))
    for y in (-1.7, 1.7):
        p.piston(HIP + Vector((3.2, y, -3.2)), KNEE + Vector((-1.5, y, -3.4)), 0.85)
    # The bracket under the hip that both pistons hang from.
    p.loft("Hardware", Matrix.Identity(4), [[(3.2 + a, b, z) for a, b in box(-0.8, -0.8, 0.8, 0.8, 0.25)] for z in (-3.6, 1.0)])
    p.turned("Hardware", (3.2, -2.3, -3.2), (3.2, 2.3, -3.2), [(0, 0.5), (0.1, 0.6), (0.9, 0.6), (1, 0.5)], 14)
    chips(p, round(WEAR[grade - 1] * 0.25), 5)


def shin(p, grade):
    """The knee, the frame, the blade and the cuff. Call it inside `p.piece("Shin")`. Returns where to build on the blade."""
    for s in (1, -1):
        p.turned("Hardware", KNEE, KNEE + Vector((0, s * 4.7, 0)), [(0, 3.7), (0.55, 3.7), (0.6, 3.2), (0.72, 3.2), (0.76, 3.6), (0.95, 3.6), (1, 3.2), (1, 2.1), (0.9, 2.0), (0.9, 0.8), (1, 0.7)], 28)
        p.ring_of_bolts(frame(KNEE + Vector((0, s * 4.45, 0)), (-s, 0, 0), (0, 0, 1)), 2.6, 6, 0.1, 0.3)
        p.turned("Accent", KNEE + Vector((0, s * 4.2, 0)), KNEE + Vector((0, s * 4.6, 0)), [(0, 1.7), (0.7, 1.7), (1, 1.4)], 20)
    p.loft("Hardware", along(KNEE, ANKLE, (0, 1, 0)), [[(a * k, b * k, z) for a, b in box(-1.8, -1.6, 1.8, 1.6, 0.5)] for z, k in ((-3, 1), (20, 1), ((ANKLE - KNEE).length, 1.1))])
    for y in (-2.2, 2.2):
        p.piston(KNEE + Vector((-0.5, y, -3.6)), KNEE.lerp(ANKLE, 0.62) + Vector((-3.0, y, -1.8)), 0.75)
    p.hose([KNEE + Vector((-2.5, 3.1, 2.5)), KNEE + Vector((1, 3.5, -5)), KNEE.lerp(ANKLE, 0.4) + Vector((-2.4, 2.6, -2)), KNEE.lerp(ANKLE, 0.7) + Vector((-1.6, 1.8, -1))], 0.36)
    place = plating(p, grade, BLADE, WIDTHS, OUT, 2.0)
    # A second plate on the calm front.
    shell(p, "Primary" if grade == 1 else "Secondary", [q + OUT * 0.62 for q in BLADE], [(a * 0.5, b * 0.95) for a, b in WIDTHS], OUT, 0.47, 0.70)
    if grade >= 7:
        for s in (1, -1):
            shell(p, "Accent", [(17, s * 3.0, 24), (27, s * 5.2, 15), (35, s * 5.0, 1)], [(0.35, 1.6), (0.6, 2.6), (0.3, 0.8)], OUT)
    p.turned("Accent", CUFF, CUFF + DOWN * 3.2, [(0, 4.1), (0.1, 4.45), (0.85, 4.45), (1, 4.0)], 8)
    chips(p, round(WEAR[grade - 1] * 0.6), 3)
    if grade == 1:
        chips(p, round(WEAR[0] * 0.25), 4, "Secondary")
    return place


def foot(p, grade):
    """The collar and the three claws. Call it inside `p.piece("Foot")`."""
    top = CUFF + DOWN * 3.0
    p.turned("Hardware", top, top + DOWN * 6.5, [(0, 3.6), (0.12, 4.1), (0.3, 4.1), (0.36, 3.5), (0.46, 3.5), (0.52, 4.0), (0.8, 3.7), (1, 2.4)], 20)
    root = top + DOWN * 5
    for a in (0, 2.25, -2.25):
        o = Vector((math.cos(a), math.sin(a), 0))
        end = root + o * 5.2
        p.horn("Hardware", [root + o, root + o * 4.2 + Vector((0, 0, -2.2)), Vector((end.x, end.y, -29.86))], [2.4, 2.3, 1.1], 6, 0.85)
        p.horn("Primary", [root + o * 2.4 + Vector((0, 0, 1.8)), root + o * 5.4 + Vector((0, 0, -0.8)), root + o * 6.4 + Vector((0, 0, -4.6))], [1.5, 2.0, 1.2], 6, 0.7)
    chips(p, round(WEAR[grade - 1] * 0.15), 9)


# What the other eleven share: the black joints, and helpers for their shells.

SIDE = Vector((0, 1, 0))
WAY = (KNEE - HIP).normalized()
RISE = Vector((-WAY.z, 0, WAY.x))


def v(*points, y=0.0):
    """Points of the leg's side view, out and up."""
    return [Vector((x, y, z)) for x, z in points]


def on_thigh(*points):
    """Points along the thigh: how far from the hip, and how far above the bone."""
    return [HIP + WAY * t + RISE * h for t, h in points]


def part(p, channel, points, sizes, section=SECTION, out=OUT, start=0.0, end=1.0):
    return shell(p, channel, points, sizes, out, start, end, section=section)


def flanks(p, channel, points, sizes, section=SECTION):
    """A shell on both flanks. The points are (out, how far from the middle, up)."""
    for s in (1, -1):
        shell(p, channel, [Vector((x, s * y, z)) for x, y, z in points], sizes, SIDE * s, side=Vector((0.4, 0, 1)).cross(SIDE), section=section)


def core(grade):
    return "Glow" if grade >= 7 else "Hardware"


def pin(p, a, b, r):
    a, b = Vector(a), Vector(b)
    p.turned("Hardware", a, b, [(0, r * 0.8), (0.1, r), (0.85, r), (1, r * 0.8)], 18)


def stay(p, a, b, w=1.4):
    """A flat black bracket between a joint and what sits over it."""
    a, b = Vector(a), Vector(b)
    p.loft("Hardware", along(a, b, SIDE), [[(x, y, h) for x, y in box(-w, -w * 1.3, w, w * 1.3, 0.35)] for h in (0, (b - a).length)])


def bone(p, pistons=True):
    p.joint((0, -3.6, 0), (0, 3.6, 0), 3.7)
    p.joint((0, 3.6, 0), (0, -4.2, 0), 2.6)
    p.loft("Hardware", along(HIP, KNEE, (0, 1, 0)), [[(a, b, z) for a, b in box(-1.7, -1.5, 1.7, 1.5, 0.5)] for z in (0, (KNEE - HIP).length)])
    if pistons:
        for y in (-1.7, 1.7):
            p.piston(HIP + Vector((3.2, y, -3.2)), KNEE + Vector((-1.5, y, -3.4)), 0.85)
        p.loft("Hardware", Matrix.Identity(4), [[(3.2 + a, b, z) for a, b in box(-0.8, -0.8, 0.8, 0.8, 0.25)] for z in (-3.6, 1.0)])
        p.turned("Hardware", (3.2, -2.3, -3.2), (3.2, 2.3, -3.2), [(0, 0.5), (0.1, 0.6), (0.9, 0.6), (1, 0.5)], 14)


def knee(p, half=4.7, r=3.7, pistons=True):
    for s in (1, -1):
        p.turned("Hardware", KNEE, KNEE + SIDE * (s * half), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86), (1, r * 0.57), (0.92, r * 0.52)], 28)
        p.ring_of_bolts(frame(KNEE + SIDE * (s * (half - 0.25)), (-s, 0, 0), (0, 0, 1)), r * 0.7, 6, 0.1, 0.3)
        p.turned("Accent", KNEE + SIDE * (s * half * 0.86), KNEE + SIDE * (s * (half - 0.02)), [(0, r * 0.46), (0.7, r * 0.46), (1, r * 0.38)], 20)
    p.loft("Hardware", along(KNEE, ANKLE, (0, 1, 0)), [[(a, b, z) for a, b in box(-1.9, -1.7, 1.9, 1.7, 0.5)] for z in (-3, (ANKLE - KNEE).length)])
    if pistons:
        for y in (-2.2, 2.2):
            p.piston(KNEE + Vector((-0.5, y, -3.6)), KNEE.lerp(ANKLE, 0.62) + Vector((-3.0, y, -1.8)), 0.75)


# Thighs.


def planks(p, grade):
    """Two boards on edge with the bone bare between them."""
    bone(p)
    for s in (1, -1):
        line = [q + SIDE * (s * 4.0) for q in on_thigh((1.6, 0.6), (11, 1.6), (21.5, 0.9))]
        part(p, "Secondary" if s > 0 and grade == 1 else "Primary", line, [(1.0, 3.4), (1.1, 4.4), (1.0, 3.2)], SQUARE, RISE)
    for t in (5.5, 16.5):
        q = on_thigh((t, 1.8))[0]
        pin(p, q - SIDE * 5.4, q + SIDE * 5.4, 1.0)


def sleeves(p, grade):
    """Two round tubes through three square sleeves."""
    bone(p, False)
    for y in (-2.4, 2.4):
        a, b = (q + SIDE * y for q in on_thigh((2.0, 2.4), (21.0, 2.4)))
        p.turned("Hardware", a, b, [(0, 1.0), (0.02, 1.2), (0.98, 1.2), (1, 1.0)], 18)
    line = on_thigh((2.2, 0.6), (11, 0.8), (20.6, 0.6))
    for i, (a, b) in enumerate(((0, 0.2), (0.32, 0.68), (0.8, 1))):
        part(p, "Secondary" if i == 1 else "Primary", line, [(4.6, 4.2)] * 3 if i != 1 else [(4.2, 3.8)] * 3, SQUARE, RISE, a, b)


def barrel(p, grade):
    """One round barrel with a collar on both ends."""
    bone(p)
    a, b = on_thigh((3.2, 1.6), (20.4, 1.2))
    p.turned("Primary", a, b, [(0, 3.4), (0.03, 4.1), (0.12, 4.1), (0.15, 3.5), (0.3, 4.3), (0.6, 4.4), (0.82, 3.6), (0.85, 4.1), (0.96, 4.1), (1, 3.4)], 32)
    p.turned("Secondary", a.lerp(b, 0.42), a.lerp(b, 0.54), [(0, 4.3), (0.15, 4.75), (0.85, 4.75), (1, 4.3)], 32)


def slab(p, grade):
    """A flat, wide roof plate."""
    bone(p)
    part(p, "Primary", on_thigh((1.4, 1.6), (11, 3.0), (20.6, 2.2)), [(5.2, 1.6), (6.6, 1.9), (6.2, 1.8)], GROOVE, RISE)
    part(p, "Secondary", on_thigh((2.4, 0.2), (11, 0.6), (18.6, 0.2)), [(3.6, 2.6), (4.2, 3.0), (3.8, 2.6)], SQUARE, RISE)


def steps(p, grade):
    """Three shells that lie over each other like roof tiles."""
    bone(p)
    for i, k in enumerate((1.0, 0.94, 0.84)):
        part(p, "Secondary" if i == 1 else "Primary", on_thigh((1.4 + i * 6.4, 0.4), (5.2 + i * 6.2, 1.4), (8.8 + i * 6.0, 1.6)), [(4.0 * k, 2.6), (5.2 * k, 4.2), (5.6 * k, 5.0)], out=RISE)


def ram(p, grade):
    """Two big cylinders on top drive the knee."""
    bone(p)
    for s in (1, -1):
        a, b = (q + SIDE * (s * 2.9) for q in on_thigh((1.8, 4.4), (20.2, 3.8)))
        p.turned("Primary", a, a.lerp(b, 0.6), [(0, 1.9), (0.05, 2.5), (0.84, 2.5), (0.88, 2.8), (0.97, 2.8), (1, 2.2)], 26)
        p.turned("Hardware", a.lerp(b, 0.56), b, [(0, 1.4), (0.8, 1.4), (0.84, 2.0), (1, 1.7)], 22)
    for t in (3.2, 19.0):
        q = on_thigh((t, 0))[0]
        p.loft("Secondary", along(q, q + RISE * 3, SIDE), [[(x * k, y * k, h) for x, y in box(-1.9, -5.8, 1.9, 5.8, 0.6)] for h, k in ((-1.8, 0.88), (-1.2, 1), (4.8, 1), (6.2, 0.8))])


def haunch(p, grade):
    """A huge round hip that runs out in a short neck."""
    bone(p)
    part(p, "Primary", on_thigh((-0.6, 1.6), (6.5, 4.2), (13, 3.0), (20.6, 1.4)), [(4.4, 3.2), (7.4, 6.2), (6.6, 5.6), (4.0, 3.4), (3.2, 2.8)], out=RISE)


def slim(p, grade):
    """A thin keel. The weight is all in the shin."""
    bone(p)
    part(p, "Primary", on_thigh((1.4, 1.0), (10, 2.0), (20.4, 1.0)), [(2.0, 1.8), (3.0, 4.0), (2.2, 2.2)], KEEL, RISE)


def strata(p, grade):
    """Three blocks that slid past each other."""
    bone(p)
    for i, (y, k) in enumerate(((0.9, 1.0), (-1.1, 1.06), (0.8, 0.92))):
        line = [q + SIDE * y for q in on_thigh((1.6 + i * 6.5, 1.0), (4.6 + i * 6.5, 1.4), (7.4 + i * 6.5, 1.2))]
        part(p, "Secondary" if i == 1 else "Primary", line, [(4.6 * k, 4.0 * k), (4.8 * k, 4.6 * k), (4.6 * k, 4.2 * k)], SQUARE, RISE)


def pelt_thigh(p, grade):
    """Long layers that hang over the flanks."""
    bone(p)
    part(p, "Primary", on_thigh((0.8, 2.4), (10, 4.4), (20.8, 2.6)), [(3.2, 2.2), (4.6, 3.4), (3.2, 2.2)], out=RISE)
    for i in range(3):
        t = 4.2 + i * 6.0
        for s in (1, -1):
            top, low = on_thigh((t, 3.4))[0] + SIDE * (s * 3.6), on_thigh((t - 1.4, -3.6))[0] + SIDE * (s * 5.6)
            shell(p, "Secondary", [top, top.lerp(low, 0.5) + SIDE * (s * 1.1), low], [(2.6, 0.9), (2.9, 1.2), (0.8, 0.5)], SIDE * s, side=WAY)


def fork(p, grade):
    """Two thin blades that open toward the knee."""
    bone(p, False)
    for s in (1, -1):
        line = [q + SIDE * (s * y) for q, y in zip(on_thigh((0.6, 0.6), (11, 2.0), (22.0, 3.0), (28.0, 6.6)), (3.4, 4.2, 5.8, 6.4))]
        part(p, "Primary", line, [(0.7, 1.8), (1.1, 3.6), (1.0, 3.0), (0.2, 0.3)], KEEL, RISE)
    for t in (7.0, 16.5):
        q = on_thigh((t, 1.2))[0]
        pin(p, q - SIDE * 4.6, q + SIDE * 4.6, 0.9)


# Shins, in the piece `Shin`. Each one ends above the ankle at the place of the cuff.


def cuff(p, r=1.0):
    p.turned("Accent", CUFF, CUFF + DOWN * 3.2, [(0, 4.1 * r), (0.1, 4.45 * r), (0.85, 4.45 * r), (1, 4.0 * r)], 8)


def trestle(p, grade):
    """Two boards that spread toward the ground, with crossbars, like the leg of a trestle."""
    knee(p, 4.0)
    tops = ((17.4, 28.4), (25.4, 14.2), (33.4, 0.0), (41.8, -14.6))
    for s in (1, -1):
        line = [Vector((x, s * y, z)) for (x, z), y in zip(tops, (2.6, 4.2, 6.0, 7.8))]
        sizes = [(1.6, 3.2), (1.7, 3.3), (1.7, 3.3), (1.7, 3.2)]
        if s > 0:
            plating(p, grade, line, sizes, OUT, 2.0, section=SQUARE)
        else:
            # The other board is shorter: its top is gone.
            part(p, "Primary", line, sizes, SQUARE, start=0.3)
    for t, y in ((0.06, 5.8), (0.36, 7.0), (0.72, 8.4)):
        q = KNEE.lerp(ANKLE, t) + OUT * 3.0
        pin(p, q - SIDE * y, q + SIDE * y, 1.5)
        stay(p, KNEE.lerp(ANKLE, t), q, 1.0)
    cuff(p, 0.95)


def mast(p, grade):
    """Four round tubes through square sleeves, biggest at the ankle."""
    knee(p, 4.7, 3.7, False)
    line = v((18.6, 21.0), (26.0, 11.6), (33.6, -0.6), (40.6, -14.0))
    a, b = Vector((19.6, 0, 20.0)), Vector((40.4, 0, -13.4))
    lift = Vector((0.86, 0, 0.5))
    for y in (-3.2, 3.2):
        for h in (0.2, 4.6):
            p.turned("Hardware", a + SIDE * y + lift * h, b + SIDE * y + lift * h, [(0, 0.9), (0.02, 1.15), (0.98, 1.15), (1, 0.9)], 16)
    part(p, "Accent", line, [(4.8, 4.6)] * 4, SQUARE, lift, 0.0, 0.09)
    part(p, "Primary", line, [(5.0, 4.8), (5.2, 5.0), (5.4, 5.2), (6.2, 5.6)], SQUARE, lift, 0.20, 0.42)
    part(p, "Secondary", line, [(4.8, 4.8), (4.9, 4.9), (5.0, 5.0), (5.2, 5.2)], SQUARE, lift, 0.53, 0.60)
    part(p, "Primary", line, [(5.0, 4.8), (5.2, 5.0), (5.6, 5.4), (6.8, 5.8)], SQUARE, lift, 0.70, 1)


def hydrant(p, grade):
    """A round barrel with a domed cap over the knee and wide collars."""
    knee(p, 4.7)
    a, b = Vector((17.6, 0, 23.6)), Vector((41.6, 0, -14.6))
    p.turned("Hardware", a.lerp(b, 0.05), a.lerp(b, 0.1), [(0, 2.2), (0.3, 2.5), (1, 2.5)], 30)
    p.turned("Secondary", a.lerp(b, 0.07), a.lerp(b, 0.2), [(0, 2.6), (0.08, 3.2), (0.3, 4.6), (0.6, 5.5), (0.9, 5.8), (1, 5.6)], 36)
    p.turned("Accent", a.lerp(b, 0.205), a.lerp(b, 0.265), [(0, 5.9), (0.12, 6.3), (0.88, 6.3), (1, 5.9)], 36)
    low = a.lerp(b, 0.27)
    p.turned("Primary", low, b, [(0, 5.0), (0.02, 5.4), (0.5, 5.4), (0.72, 5.0), (0.74, 5.6), (0.8, 5.6), (0.82, 5.0), (0.97, 5.3), (1, 4.8)], 36)
    cuff(p, 1.18)


def barrier(p, grade):
    """One flat shield, wider than anything else on the leg."""
    knee(p, 4.2)
    line = v((20.0, 24.6), (27.6, 14.0), (35.0, 0.6), (42.4, -14.6))
    plating(p, grade, line, [(8.6, 1.3), (11.0, 1.9), (11.2, 2.0), (9.0, 1.7)], OUT, 2.0, section=GROOVE)
    part(p, "Secondary", [q - OUT * 1.4 for q in line], [(3.4, 1.6), (4.4, 2.2), (4.6, 2.2), (4.0, 2.0)], SQUARE, start=0.12, end=0.96)
    stay(p, KNEE, KNEE + Vector((5.6, 0, 3.4)), 1.7)
    cuff(p)


def bunker(p, grade):
    """Three sloped skirts over each other, each one wider at its lower edge."""
    knee(p)
    line = v((14.4, 21.4), (23.6, 16.0), (32.4, 2.6), (41.4, -14.4))
    part(p, core(grade), line, [(3.0, 2.6), (3.6, 3.2), (3.8, 3.4), (3.6, 3.2)], SQUARE, start=0.06, end=0.98)
    for i, (a, b) in enumerate(((0, 0.38), (0.33, 0.70), (0.65, 1))):
        top, low = (3.6, 2.8), (6.8, 6.2)
        k = (1.0, 0.98, 0.94)[i]
        sizes = [tuple(k * (m + (n - m) * min(max((t - a) / (b - a), 0), 1)) for m, n in zip(top, low)) for t in [j / 20 for j in range(21)]]
        part(p, "Secondary" if i == 1 else "Primary", line, sizes, SECTION, start=a, end=b)


def tower(p, grade):
    """Two bare rams hold up a square knee block, and stand in one enormous block over the ankle."""
    knee(p, 4.7, 3.7, False)
    line = v((14.6, 21.8), (23.8, 16.2), (32.8, 2.0), (41.8, -14.6))
    part(p, "Primary", line, [(4.4, 3.2), (5.8, 4.4), (5.8, 4.4), (5.8, 4.4)], SQUARE, start=0, end=0.33)
    part(p, "Accent", line, [(6.2, 4.8)] * 4, SQUARE, start=0.35, end=0.40)
    stay(p, KNEE, (20.6, 0, 20.4), 1.8)
    for y in (-3.4, 3.4):
        a, b = Vector((25.2, y, 14.6)), Vector((37.0, y, -5.6))
        p.turned("Hardware", a, b, [(0, 1.7), (0.46, 1.7), (0.48, 2.3), (0.56, 2.3), (0.58, 2.0), (1, 2.0)], 22)
    part(p, "Primary", line, [(7.2, 5.4), (7.2, 5.4), (7.2, 5.4), (8.4, 6.2)], SQUARE, start=0.64, end=1)
    part(p, "Secondary", [q + OUT * 1.5 for q in line], [(4.6, 5.2)] * 4, SQUARE, start=0.70, end=0.93)


def elephant(p, grade):
    """A thick round column, a brow over the knee and a wide ear on each side."""
    knee(p, 4.4)
    plating(p, grade, v((19.4, 19.6), (26.6, 10.6), (33.8, -1.4), (41.0, -14.6)), [(5.6, 4.6), (7.2, 6.0), (7.0, 5.8), (6.8, 5.4)], OUT, 2.0)
    part(p, "Secondary", v((11.6, 25.0), (18.6, 26.0), (26.0, 19.6), (30.2, 12.6)), [(2.8, 1.2), (5.6, 2.8), (5.8, 3.0), (3.4, 1.8)], out=(0.6, 0, 1))
    stay(p, KNEE, (20.4, 0, 23.6), 1.8)
    flanks(p, "Accent", [(18.6, 6.6, 21.6), (22.4, 8.6, 13.0), (29.0, 8.0, 2.6)], [(2.6, 0.7), (5.4, 1.3), (1.0, 0.5)])
    pin(p, (22.6, -9.0, 13.0), (22.6, 9.0, 13.0), 1.2)
    cuff(p, 1.3)


def peak(p, grade):
    """A mountain turned over: all of the weight hangs above the knee, and it ends in a point at the ankle."""
    knee(p, 4.7)
    plating(p, grade, v((9.6, 21.6), (21.6, 21.8), (32.6, 6.2), (41.4, -15.4)), [(3.4, 2.4), (8.6, 6.2), (9.0, 6.6), (6.0, 5.0), (3.4, 3.2), (1.6, 1.6)], OUT, 2.0, section=KEEL)
    flanks(p, "Secondary", [(15.8, 8.0, 23.0), (24.0, 8.6, 15.4), (30.6, 5.6, 4.0)], [(1.6, 0.7), (4.0, 1.5), (0.6, 0.4)], KEEL)
    cuff(p, 0.92)


def fault(p, grade):
    """Heavy blocks that slid to the left and to the right of each other, with the light of the core between them."""
    knee(p)
    line = v((13.6, 23.4), (23.4, 17.0), (32.4, 3.0), (41.4, -14.6))
    part(p, core(grade), line, [(3.4, 2.8), (4.6, 3.8), (4.6, 3.8), (4.4, 3.6)], SQUARE, start=0.05, end=0.97)
    for i, (a, b, y, k) in enumerate(((0, 0.25, 0.9, 0.92), (0.29, 0.50, -1.9, 1.04), (0.54, 0.74, 1.7, 1.0), (0.78, 1, -0.6, 1.12))):
        part(p, "Secondary" if i in (1,) else "Primary", [q + SIDE * y + OUT * (0.7 if i % 2 else 0) for q in line], [(5.6 * k, 4.8 * k)] * 4, SQUARE, start=a, end=b)


def pelt(p, grade):
    """Shaggy: long layers that hang down over each other and get wider toward the ground."""
    knee(p, 4.4)
    line = v((13.4, 25.0), (23.2, 17.8), (32.2, 3.8), (41.2, -14.2))
    part(p, core(grade), line, [(2.0, 1.8), (4.2, 3.6), (5.0, 4.2), (5.0, 4.0)], start=0.1, end=0.98)
    for i in range(4):
        a, b = 0.02 + i * 0.235, 0.27 + i * 0.235
        k = 0.8 + i * 0.12
        sizes = [(k * (4.0 + 3.0 * u * u), k * (3.4 + 2.8 * u * u)) for u in (min(max((j / 24 - a) / (b - a), 0), 1) for j in range(25))]
        part(p, "Secondary" if i % 2 else "Primary", line, sizes, start=a, end=b)
    for i in range(3):
        t = 0.28 + i * 0.2
        q = line[0].lerp(line[-1], t)
        flanks(p, "Accent", [(q.x + 1.6, 3.4 + i * 0.7, q.z + 4.4), (q.x + 2.8, 5.8 + i * 0.7, q.z + 0.4), (q.x + 3.6, 7.0 + i * 0.6, q.z - 6.4)], [(1.5, 0.7), (1.8, 0.9), (0.25, 0.3)], KEEL)


def horseman(p, grade):
    """A scythe that sweeps from the ankle over the knee and far back over the thigh, and one thin blade in front of it."""
    knee(p, 4.0, 3.4)
    plating(p, grade, v((0.6, 25.4), (13.0, 26.4), (25.6, 17.0), (34.4, 1.6), (40.4, -14.4)), [(0.3, 0.4), (1.9, 2.2), (3.8, 4.4), (4.0, 4.6), (2.9, 3.4), (2.0, 2.4)], OUT, 1.8, section=KEEL)
    part(p, "Secondary", v((43.8, 15.4), (43.4, 5.0), (43.8, -5.0), (43.6, -15.0)), [(0.2, 0.3), (1.6, 1.8), (2.4, 2.4), (2.0, 1.8)], KEEL)
    q = KNEE.lerp(ANKLE, 0.74)
    pin(p, q, q + Vector((8.8, 0, 1.0)), 1.2)
    stay(p, KNEE, (22.8, 0, 17.6), 1.5)


# Feet, in the piece `Foot`. All of them stand flat on the ground at z -30.


def collar(p, r=1.0):
    top = CUFF + DOWN * 3.0
    p.turned("Hardware", top, top + DOWN * 6.5, [(0, 3.6 * r), (0.12, 4.1 * r), (0.3, 4.1 * r), (0.36, 3.5 * r), (0.46, 3.5 * r), (0.52, 4.0 * r), (0.8, 3.7 * r), (1, 2.4 * r)], 20)
    root = top + DOWN * 5
    p.turned("Hardware", root, (root.x, 0, -28.6), [(0, 2.4 * r), (0.3, 2.9 * r), (1, 3.4 * r)], 20)
    return root


def pad(p, grade):
    """A square base plate."""
    root = collar(p)
    p.loft("Primary", Matrix.Identity(4), [[(root.x + x * k, y * k, z) for x, y in box(-6.4, -7.0, 6.4, 7.0, 1.6)] for z, k in ((-28.4, 0.98), (-26.8, 0.94), (-25.2, 0.62))])
    p.loft("Hardware", Matrix.Identity(4), [[(root.x + x * k, y * k, z) for x, y in box(-6.8, -7.4, 6.8, 7.4, 1.4)] for z, k in ((-29.86, 0.97), (-29.5, 1), (-28.3, 1), (-28.0, 0.97))])


def disc(p, grade):
    """A round flange with bolts."""
    root = collar(p, 1.05)
    base = Vector((root.x, 0, -29.86))
    p.turned("Hardware", base, base + Vector((0, 0, 2.2)), [(0, 6.8), (0.1, 7.2), (0.8, 7.2), (1, 6.8)], 36)
    p.turned("Primary", base + Vector((0, 0, 2.0)), base + Vector((0, 0, 5.6)), [(0, 5.5), (0.4, 5.5), (0.55, 4.9), (0.88, 4.2), (1, 3.8)], 36)
    p.ring_of_bolts(frame(base + Vector((0, 0, 2.0)), (1, 0, 0), (0, 1, 0)), 6.2, 10, 0.3, 0.45)


def toes(p, grade):
    """A round, heavy foot with four short, broad toes."""
    root = collar(p, 1.15)
    base = Vector((root.x, 0, -29.86))
    p.turned("Hardware", base, base + Vector((0, 0, 5.0)), [(0, 5.6), (0.08, 6.0), (0.5, 6.0), (0.8, 5.2), (1, 4.2)], 30)
    for a in (-1.25, -0.42, 0.42, 1.25):
        o = Vector((math.cos(a), math.sin(a), 0))
        shell(p, "Primary", [base + o * 3.4 + Vector((0, 0, 7.0)), base + o * 6.0 + Vector((0, 0, 4.0)), base + o * 6.9 + Vector((0, 0, 0.5))], [(1.7, 1.0), (2.2, 1.5), (2.1, 1.4)], o + Vector((0, 0, 0.5)), side=o.cross(Vector((0, 0, 1))))


def spades(p, grade):
    """Four flat spades that dig in on all sides."""
    root = collar(p)
    for a in (0.7, -0.7, 2.44, -2.44):
        o = Vector((math.cos(a), math.sin(a), 0))
        across = o.cross(Vector((0, 0, 1)))
        shell(p, "Hardware", [root + o, root + o * 5.0 + Vector((0, 0, -2.2)), Vector((root.x, 0, -29.3)) + o * 7.8], [(1.3, 1.2), (1.4, 1.4), (1.2, 0.6)], o + Vector((0, 0, 1)), side=across)
        shell(p, "Primary", [Vector((root.x, 0, -26.2)) + o * 4.0, Vector((root.x, 0, -27.6)) + o * 6.4, Vector((root.x, 0, -29.4)) + o * 8.0], [(1.5, 0.8), (2.6, 1.0), (2.9, 0.7)], o * 0.5 + Vector((0, 0, 1)), side=across, section=SQUARE)


def hoof(p, grade):
    """Two halves with a gap between them."""
    root = collar(p, 0.95)
    for s in (1, -1):
        shell(p, "Primary", [Vector((root.x + 1.2, s * 2.7, -22.8)), Vector((root.x + 3.6, s * 3.2, -25.8)), Vector((root.x + 5.2, s * 3.5, -29.4))], [(1.6, 1.8), (2.3, 2.6), (2.6, 2.6)], (1, 0, 0.6))
        p.loft("Hardware", Matrix.Identity(4), [[(root.x + x * k, s * 3.2 + y * k, z) for x, y in box(-4.8, -2.5, 6.0, 2.5, 1.2)] for z, k in ((-29.86, 0.96), (-29.5, 1), (-27.6, 0.92), (-23.4, 0.5))])


def bar(p, grade):
    """Two long runners that lie across, in front of the ankle and behind it."""
    root = collar(p)
    for x, k in ((5.0, 1.0), (-4.4, 0.86)):
        line = [Vector((root.x + x, y, -28.2)) for y in (-9.6 * k, 0, 9.6 * k)]
        shell(p, "Primary", line, [(1.8, 1.9), (2.3, 2.5), (1.8, 1.9)], (0, 0, 1), side=(1, 0, 0), section=SQUARE)
        p.loft("Hardware", Matrix.Identity(4), [[(root.x + x + a * j, b * j, z) for a, b in box(-2.4, -9.4 * k, 2.4, 9.4 * k, 0.5)] for z, j in ((-29.86, 0.97), (-29.6, 1), (-28.8, 1))])
        stay(p, root + Vector((0, 0, 0.4)), (root.x + x, 0, -27.6), 1.5)


# What each leg is made of, from grade 1 to 12.
DESIGNS = [
    (planks, trestle, pad),  # Junk, Sawhorse
    (sleeves, mast, disc),  # Salvage, Scaffold Leg
    (barrel, hydrant, disc),  # Street, Fire Hydrant
    (slab, barrier, bar),  # Riot, Roadblock
    (steps, bunker, spades),  # Military, Gun Emplacement
    (ram, tower, pad),  # Siege, Siege Tower
    (haunch, elephant, toes),  # Warlord, War Elephant
    (slim, peak, foot),  # Colossus, Hanging Mountain
    (strata, fault, hoof),  # Cataclysm, Tectonic Leg
    (pelt_thigh, pelt, toes),  # Extinction, Mammoth Leg
    (thigh, shin, foot),  # God, Floating Temple: the approved leg
    (fork, horseman, hoof),  # Forbidden, Fifth Horseman
]


def fit(p):
    """Scales the finished leg into its block. Call it last."""
    for bm in p.mesh.values():
        bm.transform(FIT)
    return p


def leg(name, grade):
    """The finished leg of a grade."""
    p = new(name)
    approved = (thigh, shin, foot)  # these chip their own paint
    for piece, share, seed, build in zip(("Thigh", "Shin", "Foot"), (0.25, 0.6, 0.15), (5, 3, 9), DESIGNS[grade - 1]):
        with p.piece(piece):
            build(p, grade)
            if build not in approved:
                chips(p, round(WEAR[grade - 1] * share), seed)
                if grade == 1 and piece == "Shin":
                    chips(p, round(WEAR[0] * 0.25), 4, "Secondary")
    return fit(p)
