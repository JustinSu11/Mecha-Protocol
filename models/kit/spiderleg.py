"""The two spider legs in the approved look. Justin saw both on 2026-12-22 and wants both in the game.

`hooked` is closest to the legs of Mech Revolution's mechs: a short thigh to one knee, and one long curved blade that rises above
the knee and drops far outside. `high` is a tall, thin arch: a long thigh blade that overhangs a high knee, and one scythe below it.
Both stand on a black ankle and a single point, in a block 30 studs out, 12 deep and 40 high, with the hip halfway up.

Justin also said that the legs of one type must not look copied and pasted. So all twelve of a shape have the same joints, and
each has its own blade, thigh and point, picked in `HOOKED` and `HIGH`."""

from mathutils import Matrix, Vector

from kit.kit import Part, along, box, frame
from kit.shell import GROOVE, KEEL, SECTION, SQUARE, chips, plating, shell

SIZE = (30, 12, 40)
HIP = Vector((-12.8, 0, 0))
HOOKED_KNEE, HOOKED_ANKLE = Vector((-1.0, 0, 6.6)), Vector((12.0, 0, -13.2))
HIGH_KNEE, HIGH_ANKLE = Vector((1.5, 0, 13.6)), Vector((11.2, 0, -6.5))
OUT, SIDE, UP = Vector((1, 0, 0.5)), Vector((0, 1, 0)), Vector((0, 0, 1))
WEAR = [150, 120, 95, 75, 60, 50, 22, 20, 18, 0, 0, 0]


def strut(p, a, b, w, k=1.0):
    p.loft("Hardware", along(a, b, (0, 1, 0)), [[(x * s, y * s, z) for x, y in box(-w, -w, w, w, 0.3)] for z, s in ((0, 1), ((b - a).length, k))])


def hub(p, at, half, r):
    """A round joint across the leg, with a bolted cap on both ends."""
    for s in (1, -1):
        p.turned("Hardware", at, at + Vector((0, s * half, 0)), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86), (1, r * 0.57), (0.92, r * 0.5)], 28)
        p.ring_of_bolts(frame(at + Vector((0, s * (half - 0.16), 0)), (-s, 0, 0), (0, 0, 1)), r * 0.72, 6, 0.05, 0.2)
        p.turned("Accent", at + Vector((0, s * half * 0.84, 0)), at + Vector((0, s * (half + 0.02), 0)), [(0, r * 0.45), (0.7, r * 0.45), (1, r * 0.37)], 20)


def bracket(p, x, z):
    """Holds both pistons under the hip. `x` and `z` are where they start, seen from the hip."""
    p.loft("Hardware", Matrix.Translation(HIP), [[(x + a, b, h) for a, b in box(-0.6, -0.6, 0.6, 0.6, 0.2)] for h in (z - 0.3, 0.8)])
    p.turned("Hardware", HIP + Vector((x, -1.6, z)), HIP + Vector((x, 1.6, z)), [(0, 0.35), (0.1, 0.42), (0.9, 0.42), (1, 0.35)], 14)


def v(*points, y=0.0):
    """Points of the leg's side view, out and up."""
    return [Vector((x, y, z)) for x, z in points]


def main(p, grade, points, sizes, section=SECTION, out=OUT, lift=1.1):
    """The blade that carries the cuts of the grade."""
    return plating(p, grade, points, sizes, out, lift, section=section)


def part(p, channel, points, sizes, section=SECTION, out=OUT, start=0.0, end=1.0):
    return shell(p, channel, points, sizes, out, start, end, section=section)


def second(grade):
    return "Primary" if grade == 1 else "Secondary"


def sides(p, channel, points, sizes, y, section=SECTION):
    """A thin shell on both flanks. `y` is how far it is from the middle at each point."""
    for s in (1, -1):
        shell(p, channel, [Vector((x, s * w, z)) for (x, z), w in zip(points, y)], sizes, SIDE * s, side=UP.cross(SIDE), section=section)


def stay(p, a, b, w=0.9):
    """A flat black bracket between a joint and what sits over it."""
    a, b = Vector(a), Vector(b)
    p.loft("Hardware", along(a, b, SIDE), [[(x, y, h) for x, y in box(-w, -w * 1.3, w, w * 1.3, 0.25)] for h in (0, (b - a).length)])


def pin(p, a, b, r):
    a, b = Vector(a), Vector(b)
    p.turned("Hardware", a, b, [(0, r * 0.8), (0.1, r), (0.85, r), (1, r * 0.8)], 16)


# Thighs of the hooked legs: short, from the hip to the knee.


def hip(p):
    p.joint(HIP - SIDE * 2.6, HIP + SIDE * 2.6, 2.0)


def hooked_bone(p):
    hip(p)
    strut(p, HIP, HOOKED_KNEE, 1.05)
    for y in (-1.1, 1.1):
        p.piston(HIP + Vector((1.6, y, -1.7)), HOOKED_KNEE + Vector((-0.6, y, -2.0)), 0.5)
    bracket(p, 1.6, -1.7)


WAY = (HOOKED_KNEE - HIP).normalized()
RISE = Vector((-WAY.z, 0, WAY.x))


def on_thigh(*points):
    """Points along the thigh: how far from the hip, and how far above the bone."""
    return [HIP + WAY * t + RISE * h for t, h in points]


def arched(p, grade):
    hooked_bone(p)
    part(p, "Primary", on_thigh((1.4, 0.6), (7, 1.9), (11.3, 0.7)), [(2.2, 1.9), (3.4, 3.4), (3.0, 2.9), (1.8, 1.4)], out=RISE)


def boxed(p, grade):
    hooked_bone(p)
    part(p, "Primary", on_thigh((1.6, 0.4), (6, 0.7), (10.6, 0.6)), [(3.0, 2.4), (3.6, 3.2), (3.4, 2.8)], SQUARE, RISE, 0, 0.62)
    part(p, "Secondary", on_thigh((1.6, 0.4), (6, 0.7), (10.6, 0.6)), [(2.8, 2.2), (3.4, 2.9), (3.2, 2.5)], SQUARE, RISE, 0.66, 1)


def slabs(p, grade):
    """Two slabs with the bone bare between them."""
    hooked_bone(p)
    for s in (1, -1):
        line = [q + SIDE * (s * 2.6) for q in on_thigh((0.6, 1.2), (6, 2.0), (12.0, 1.0))]
        part(p, "Primary", line, [(0.8, 2.0), (1.2, 3.6), (0.7, 1.6)], out=RISE)
    pin(p, on_thigh((5.5, 1.4))[0] - SIDE * 3, on_thigh((5.5, 1.4))[0] + SIDE * 3, 0.8)


def scaled(p, grade):
    """Three short shells, each over the next one."""
    hooked_bone(p)
    for i, k in enumerate((1.0, 0.92, 0.8)):
        part(p, "Secondary" if i == 1 else "Primary", on_thigh((1.0 + i * 3.7, 0.4), (3.0 + i * 3.7, 1.0), (5.0 + i * 3.4, 1.0)), [(2.6 * k, 1.8), (3.5 * k, 3.0), (3.6 * k, 3.4)], out=RISE)


def slim(p, grade):
    hooked_bone(p)
    part(p, "Primary", on_thigh((0.8, 0.8), (6, 1.6), (11.6, 1.0)), [(1.2, 1.0), (2.0, 3.2), (1.2, 1.6)], KEEL, RISE)


def ram(p, grade):
    """A big cylinder on top drives the knee."""
    hooked_bone(p)
    a, b = on_thigh((0.8, 2.9), (11.4, 2.6))
    p.turned("Primary", a, a.lerp(b, 0.62), [(0, 1.6), (0.06, 2.1), (0.84, 2.1), (0.88, 2.35), (0.97, 2.35), (1, 1.9)], 26)
    p.turned("Hardware", a.lerp(b, 0.58), b, [(0, 1.1), (0.75, 1.1), (0.8, 1.6), (1, 1.4)], 22)
    for q in on_thigh((1.6, 0), (10.6, 0)):
        p.loft("Hardware", along(q, q + RISE * 3.0, (0, 1, 0)), [[(x, y, h) for x, y in box(-0.8, -1.5, 0.8, 1.5, 0.25)] for h in (0, 2.6)])
    sides(p, "Secondary", [(-11.0, 1.4), (-6.4, 3.9), (-2.6, 5.9)], [(1.2, 0.5), (1.9, 0.9), (1.2, 0.5)], (1.5, 2.0, 1.7), SQUARE)


# Blades of the hooked legs, in the piece `Shin`. Each one starts above the knee and ends at the ankle.


def hooked_shin(p, half=3.3, r=2.35, pistons=True):
    hub(p, HOOKED_KNEE, half, r)
    strut(p, HOOKED_KNEE, HOOKED_ANKLE, 1.1, 0.95)
    if pistons:
        for y in (-1.4, 1.4):
            pin(p, HOOKED_KNEE + Vector((-0.4, 0, -2.0)), HOOKED_KNEE + Vector((-0.4, y * 1.3, -2.0)), 0.55)
            p.piston(HOOKED_KNEE + Vector((-0.4, y, -2.3)), HOOKED_KNEE.lerp(HOOKED_ANKLE, 0.66) + Vector((-1.7, y, -1.1)), 0.45)


BLADE = ((-6.6, 18.6), (0.4, 13.0), (6.6, 2.8), (12.0, -11.0))


def hook(p, grade):
    """The approved blade."""
    hooked_shin(p)
    sizes = [(0.25, 0.35), (2.1, 2.0), (3.7, 3.5), (3.9, 3.6), (3.2, 3.0), (2.4, 2.4)]
    main(p, grade, v(*BLADE), sizes)
    part(p, second(grade), [q + OUT * 0.35 for q in v(*BLADE)], [(a * 0.42, b * 0.96) for a, b in sizes], start=0.5, end=0.78)


def shovel(p, grade):
    """Short and square, with a flat top and a wide lower end."""
    hooked_shin(p, 3.6, 2.6)
    main(p, grade, v((-0.6, 11.4), (4.4, 6.0), (8.4, -1.6), (11.6, -10.6)), [(3.4, 2.4), (4.2, 3.2), (4.8, 3.6), (5.2, 3.2)], SQUARE)
    part(p, "Accent", v((-3.8, 9.8), (-1.2, 12.0), (2.2, 11.8)), [(2.4, 1.0), (3.0, 1.6), (2.6, 1.2)], SQUARE, (0.3, 0, 1))


def twin(p, grade):
    """Two thin plates side by side, with a blunt top at the knee and their weight down at the ankle."""
    hooked_shin(p, 2.2, 2.2, False)
    p.piston(HOOKED_KNEE + Vector((2.2, 0, 1.0)), HOOKED_ANKLE + Vector((0.8, 0, 2.6)), 1.1)
    for s in (1, -1):
        line = v((1.6, 11.0), (4.6, 6.4), (8.0, -1.6), (11.0, -11.2), y=s * 3.2)
        main(p, grade, line, [(0.9, 1.0), (1.1, 1.7), (1.2, 2.7), (1.3, 3.9), (1.2, 3.2)], SQUARE)
    for t in (0.2, 0.62):
        q = HOOKED_KNEE.lerp(HOOKED_ANKLE, t)
        pin(p, q - SIDE * 3.4 + OUT * 1.4, q + SIDE * 3.4 + OUT * 1.4, 0.8)


def lance(p, grade):
    """One dead straight, narrow keel that stands high above the knee."""
    hooked_shin(p, 2.7, 2.1)
    main(p, grade, v((-3.4, 19.2), (1.8, 8.4), (7.0, -2.4), (12.0, -12.6)), [(0.2, 0.25), (1.2, 1.5), (1.9, 2.7), (1.7, 2.3), (0.9, 1.0)], KEEL)
    sides(p, "Secondary", [(3.4, 9.4), (6.8, 1.2), (9.6, -5.6)], [(0.6, 0.4), (1.5, 0.8), (0.3, 0.3)], (1.2, 1.5, 1.2))


def guard(p, grade):
    """A square knee guard, and a separate straight plate below it."""
    hooked_shin(p, 3.0, 2.3)
    stay(p, HOOKED_KNEE, (0.6, 0, 11.6), 1.2)
    part(p, "Accent", v((-4.4, 12.6), (0.2, 11.8), (3.6, 7.8), (4.6, 3.4)), [(2.6, 1.2), (4.0, 2.2), (4.2, 2.4), (3.4, 1.8)], SQUARE)
    main(p, grade, v((5.0, 2.2), (7.6, -2.8), (10.2, -7.6), (12.2, -12.0)), [(3.2, 2.6), (3.7, 3.2), (3.4, 3.0), (2.5, 2.2)], GROOVE)


def spring(p, grade):
    """Two shells over a bare shock absorber."""
    hooked_shin(p, 3.3, 2.5, False)
    stay(p, HOOKED_KNEE, (0.8, 0, 11.6), 1.2)
    line = v((-4.6, 14.6), (1.2, 11.4), (6.6, 2.4), (12.0, -11.0))
    sizes = [(1.6, 1.4), (3.6, 2.8), (4.0, 3.4), (3.7, 3.2), (3.0, 2.8), (2.6, 2.4)]
    part(p, "Primary", line, sizes, SQUARE, end=0.5)
    part(p, "Secondary", line, sizes, SQUARE, start=0.72)
    a, b = Vector((5.6, 0, 3.4)), Vector((10.4, 0, -6.8))
    coil = [(0, 1.9)]
    for i in range(8):
        coil += [(0.06 + i * 0.115, 1.8), (0.09 + i * 0.115, 2.4), (0.13 + i * 0.115, 2.4), (0.16 + i * 0.115, 1.8)]
    p.turned("Hardware", a, b, [*coil, (1, 1.9)], 24)


def crest(p, grade):
    """The approved hook, but swept back over the thigh, with a pair of long fins."""
    hooked_shin(p, 2.8, 2.2)
    main(p, grade, v((-11.6, 16.4), (-3.6, 15.4), (5.0, 7.0), (9.0, -2.4), (12.0, -11.4)), [(0.2, 0.3), (1.4, 1.5), (2.7, 2.9), (3.0, 3.0), (2.4, 2.6), (1.6, 1.8)], KEEL)
    for s in (1, -1):
        part(p, "Accent", [Vector(q) for q in ((-8.6, s * 5.2, 12.4), (-0.4, s * 4.4, 9.4), (5.4, s * 3.2, 1.6), (8.6, s * 2.4, -6.0))], [(0.2, 0.3), (0.4, 1.3), (0.5, 1.8), (0.25, 0.5)])


def dome(p, grade):
    """A huge round guard over the knee, and a pillar under it."""
    hooked_shin(p, 3.6, 2.6)
    stay(p, HOOKED_KNEE, (-0.4, 0, 12.4), 1.3)
    part(p, "Primary", v((-6.6, 9.6), (-3.0, 13.4), (2.8, 12.4), (5.4, 6.4)), [(2.6, 1.4), (5.0, 3.2), (5.4, 3.6), (4.0, 2.2)], out=(0.5, 0, 1))
    main(p, grade, v((4.6, 5.0), (7.6, -0.8), (10.0, -6.4), (11.6, -11.8)), [(3.6, 2.8), (4.5, 3.6), (4.7, 3.7), (4.9, 3.4)])


def wedges(p, grade):
    """A hammer: a huge block over the knee, a thin neck, and a second block that drops on the ankle."""
    hooked_shin(p, 3.0, 2.4)
    path = v((-5.4, 12.6), (1.2, 12.0), (6.8, 2.4), (11.4, -10.6))
    part(p, "Glow" if grade >= 7 else "Hardware", path, [(1.6, 1.4), (2.0, 1.8), (2.0, 1.8), (2.4, 2.0)], SQUARE, start=0.05, end=0.97)
    part(p, "Primary", path, [(3.6, 2.8), (4.8, 4.0), (4.4, 3.6), (4.4, 3.6)], SQUARE, start=0, end=0.36)
    part(p, "Secondary", path, [(3.0, 2.6)] * 4, SQUARE, start=0.42, end=0.5)
    part(p, "Secondary", path, [(3.0, 2.6)] * 4, SQUARE, start=0.55, end=0.63)
    part(p, "Primary", path, [(4.0, 3.0), (4.0, 3.0), (4.4, 3.2), (5.2, 3.6)], SQUARE, start=0.69, end=1)


def thorns(p, grade):
    """A beast's leg: a round shin with three thorns on its ridge."""
    hooked_shin(p, 3.4, 2.5)
    main(p, grade, v((-3.4, 12.2), (2.6, 10.0), (7.0, 1.6), (12.0, -11.4)), [(1.8, 1.4), (3.5, 2.6), (3.8, 3.0), (3.0, 2.5), (1.8, 1.7)])
    for (x, z), (tx, tz), k in (((0.6, 12.0), (-1.4, 19.2), 1.0), ((6.8, 6.4), (7.6, 13.4), 0.85), ((10.2, -0.4), (12.8, 5.4), 0.7)):
        part(p, "Accent", v((x - 0.6, z - 2.4), ((x + tx) / 2 + 0.9 * k, (z + tz) / 2), (tx, tz)), [(1.7 * k, 1.5 * k), (1.1 * k, 1.1 * k), (0.15, 0.2)], KEEL)


def leaves(p, grade):
    """Three long smooth leaves: the middle one high, the outer ones low."""
    hooked_shin(p, 2.8, 2.1)
    main(p, grade, v((-3.0, 19.2), (2.6, 13.0), (7.0, 3.0), (11.8, -10.6)), [(0.2, 0.3), (1.7, 1.8), (2.7, 2.7), (2.4, 2.4), (1.4, 1.5)])
    pin(p, (3.0, -4.4, 3.4), (3.0, 4.4, 3.4), 0.9)
    for s in (1, -1):
        line = [Vector(q) for q in ((-3.6, s * 4.6, 11.4), (1.6, s * 4.4, 7.4), (6.6, s * 3.6, -1.0), (10.4, s * 2.2, -9.6))]
        part(p, "Secondary", line, [(0.2, 0.3), (1.0, 1.7), (1.1, 2.0), (0.3, 0.5)])


def parted(p, grade):
    """Two blades: one goes up from the knee, one goes back up from the ankle."""
    hooked_shin(p, 2.5, 2.0, False)
    stay(p, HOOKED_KNEE, (1.6, 0, 12.6), 1.0)
    stay(p, HOOKED_KNEE, (6.4, 0, 6.0), 0.9)
    main(p, grade, v((-9.0, 18.8), (-1.0, 14.8), (5.0, 6.4), (8.0, -3.6)), [(0.2, 0.3), (1.6, 1.8), (2.5, 2.8), (2.0, 2.2), (0.3, 0.4)], KEEL)
    part(p, "Secondary", v((14.0, 9.6), (12.6, 2.6), (12.2, -5.0), (12.4, -12.0)), [(0.2, 0.25), (1.2, 1.3), (1.7, 1.7), (1.3, 1.2)], KEEL)
    pin(p, HOOKED_KNEE.lerp(HOOKED_ANKLE, 0.72), (12.6, 0, -5.4), 0.9)


# Points, in the piece `Foot`. They end where the leg touches the ground, 2 to 3 studs outside the ankle.


def ankle(p, at, k):
    hub(p, at, 2.2 * k, 1.9 * k)


def needle(p, grade, at, tip, k):
    """The approved one: a black point between two colored plates."""
    ankle(p, at, k)
    for s in (1, -1):
        shell(p, "Accent", [at + Vector((-0.4, s * 2.3 * k, 2.2 * k)), at + Vector((0.4, s * 2.6 * k, -0.6)), at + Vector((1.2, s * 1.7 * k, -3.6))], [(0.9 * k, 0.35), (1.6 * k, 0.55), (0.5, 0.25)], (0, s, 0), side=(1, 0, 0))
    p.horn("Hardware", [at + Vector((0.2, 0, -0.6)), at.lerp(tip, 0.55), tip], [1.9 * k, 1.5 * k, 0.3], 6, 0.85)
    part(p, "Primary", [at + Vector((1.5, 0, 0.6)), at.lerp(tip, 0.4) + Vector((1.3, 0, 0)), at.lerp(tip, 0.85) + Vector((0.5, 0, 0))], [(1.1 * k, 0.5), (1.6 * k, 0.9), (0.3, 0.3)])


def stake(p, grade, at, tip, k):
    """A ribbed stake, as of a pile driver."""
    ankle(p, at, k)
    rings = [(0, 1.5 * k)]
    for i in range(3):
        rings += [(0.1 + i * 0.17, 1.5 * k), (0.13 + i * 0.17, 1.95 * k), (0.2 + i * 0.17, 1.95 * k), (0.23 + i * 0.17, 1.5 * k)]
    p.turned("Hardware", at - UP * 0.4, tip, [*rings, (0.62, 1.7 * k), (0.97, 0.35), (1, 0.15)], 20)
    part(p, "Primary", [at + Vector((1.0, 0, 1.6)), at + Vector((1.25, 0, -0.6)), at + Vector((1.25, 0, -3.0))], [(2.0 * k, 0.8), (2.4 * k, 1.1), (1.8 * k, 0.7)], SQUARE)


def claw(p, grade, at, tip, k):
    """It bends inward and hooks into the ground."""
    ankle(p, at, k)
    mid = at.lerp(tip, 0.5) + Vector((0.4, 0, 0.2))
    p.horn("Hardware", [at + Vector((0.4, 0, -0.4)), mid, tip], [2.0 * k, 1.7 * k, 0.3], 6, 0.8)
    part(p, "Accent", [at + Vector((0.8, 0, 2.0)), mid + Vector((0.15, 0, 0.8)), at.lerp(tip, 0.86) + Vector((0.2, 0, 0))], [(1.5 * k, 0.7), (1.7 * k, 1.0), (0.25, 0.3)], KEEL)


def fork(p, grade, at, tip, k):
    """Two prongs side by side."""
    ankle(p, at, k)
    pin(p, at + Vector((0.4, -2.2 * k, -1.7 * k)), at + Vector((0.4, 2.2 * k, -1.7 * k)), 1.0 * k)
    for s in (1, -1):
        way = Vector((0, s * 1.6 * k, 0))
        p.horn("Hardware", [at + way + Vector((0.2, 0, -0.8)), at.lerp(tip, 0.5) + way * 1.1, tip + way * 0.8], [1.3 * k, 1.1 * k, 0.25], 6, 0.85)
        part(p, "Primary", [at + way + Vector((1.2, 0, 0.8)), at.lerp(tip, 0.4) + way * 1.1 + Vector((1.0, 0, 0)), at.lerp(tip, 0.8) + way * 0.9 + Vector((0.5, 0, 0))], [(0.8 * k, 0.5), (1.1 * k, 0.8), (0.25, 0.3)])


def chisel(p, grade, at, tip, k):
    """A broad edge across the leg."""
    ankle(p, at, k)
    part(p, "Hardware", [at + Vector((0.2, 0, -0.8)), at.lerp(tip, 0.6), tip + Vector((0, 0, 0.1))], [(1.8 * k, 1.5 * k), (2.6 * k, 1.5 * k), (3.0 * k, 0.25)], SQUARE)
    part(p, "Primary", [at + Vector((1.2, 0, 1.4)), at.lerp(tip, 0.3) + Vector((1.3, 0, 0)), at.lerp(tip, 0.7) + Vector((1.1, 0, 0))], [(1.8 * k, 0.8), (2.6 * k, 1.1), (2.3 * k, 0.6)], SQUARE)


# The arched legs: the long blade is on the thigh, in the piece `Thigh`.

CLIMB = (HIGH_KNEE - HIP).normalized()
CROWN = Vector((-CLIMB.z, 0, CLIMB.x))


def on_arch(*points):
    """Points along the high thigh: how far from the hip, and how far above the bone. The knee is 19.7 from the hip."""
    return [HIP + CLIMB * t + CROWN * h for t, h in points]


def high_bone(p, pistons=True):
    hip(p)
    strut(p, HIP, HIGH_KNEE, 1.0)
    if pistons:
        for y in (-1.1, 1.1):
            p.piston(HIP + Vector((2.0, y, -1.5)), HIGH_KNEE + Vector((-2.6, y, -4.6)), 0.5)
        bracket(p, 2.0, -1.5)


def high_shin(p, r=2.0, half=3.0, pistons=True):
    hub(p, HIGH_KNEE, half, r)
    strut(p, HIGH_KNEE, HIGH_ANKLE, 0.95, 0.85)
    if pistons:
        for y in (-1.2, 1.2):
            p.piston(HIGH_KNEE + Vector((-0.6, y, -1.7)), HIGH_KNEE.lerp(HIGH_ANKLE, 0.72) + Vector((-0.8, y * 0.8, -0.4)), 0.4)


ARCH = ((1.2, 1.0), (9, 2.6), (17, 2.7), (24.6, -0.6))
LOW = Vector((1, 0, 0.45))


def over_knee(p, grade):
    """The approved arch: one blade that ends beyond the knee."""
    high_bone(p)
    main(p, grade, on_arch(*ARCH), [(1.7, 1.4), (2.9, 2.5), (2.9, 2.4), (2.2, 1.8), (0.25, 0.3)], out=CROWN, lift=0.9)


def scythe(p, grade):
    """The approved lower blade."""
    high_shin(p)
    part(p, "Secondary" if grade == 1 else "Primary", v((4.1, 12.0), (8.4, 4.5), (11.6, -2.0), (12.9, -8.0)), [(1.0, 0.8), (2.3, 2.1), (2.4, 2.1), (1.7, 1.6)], out=LOW)


def girder(p, grade):
    """A square beam with a joint in it, like a ladder's."""
    high_bone(p)
    line = on_arch((1.4, 0.5), (9, 1.4), (17.6, 1.0))
    part(p, "Primary", line, [(2.7, 2.2), (2.8, 2.6), (2.6, 2.2)], SQUARE, CROWN, 0, 0.47)
    part(p, "Secondary", line, [(2.3, 1.8), (2.4, 2.1), (2.3, 1.8)], SQUARE, CROWN, 0.53, 1)
    stay(p, HIGH_KNEE, (2.0, 0, 17.0), 1.0)
    part(p, "Accent", v((-1.4, 16.2), (2.6, 17.0), (5.4, 14.4)), [(2.2, 0.9), (2.8, 1.4), (2.2, 0.9)], SQUARE, (0.3, 0, 1))


def stilt(p, grade):
    """A straight square post that gets thicker toward the ankle."""
    high_shin(p)
    main(p, grade, v((5.2, 10.4), (8.4, 4.0), (11.0, -1.4), (12.6, -6.6)), [(1.9, 1.5), (2.3, 1.9), (2.6, 2.1), (2.9, 2.2)], SQUARE, LOW, 0.8)


def rails(p, grade):
    """Two thin rails with the pistons between them."""
    high_bone(p, False)
    for s in (1, -1):
        part(p, "Primary", [q + SIDE * (s * 2.7) for q in on_arch((0.4, 0.8), (9, 2.2), (17.4, 1.6), (22.0, 0.4))], [(0.7, 1.2), (1.0, 2.5), (1.0, 2.4), (0.3, 0.5)], out=CROWN)
    p.piston(on_arch((3.0, 2.0))[0], on_arch((16.4, 2.0))[0], 0.95)
    for t in (3.0, 9.6, 16.4):
        q = on_arch((t, 1.2))[0]
        pin(p, q - SIDE * 3, q + SIDE * 3, 0.8)


def fins(p, grade):
    """Two thin blades on the flanks of a bare bone."""
    high_shin(p, 2.0, 2.0)
    for s in (1, -1):
        main(p, grade, v((2.8, 14.8), (7.4, 6.6), (11.0, -1.6), (12.6, -8.0), y=s * 2.5), [(0.3, 0.4), (0.8, 2.0), (0.9, 2.2), (0.5, 1.0)], out=LOW, lift=0.7)
    for t in (0.35, 0.75):
        q = HIGH_KNEE.lerp(HIGH_ANKLE, t) + LOW * 0.6
        pin(p, q - SIDE * 2.7, q + SIDE * 2.7, 0.65)


def spear(p, grade):
    """A thin, flat keel that ends at the knee."""
    high_bone(p)
    part(p, "Primary", on_arch((0.6, 0.6), (8, 1.5), (18.4, 1.0)), [(0.8, 0.8), (1.6, 2.2), (1.6, 2.1), (0.7, 0.9)], KEEL, CROWN)


def sting(p, grade):
    """The spear stands on the shin: one straight keel from far above the knee down to the ankle."""
    high_shin(p, 1.8, 2.6)
    stay(p, HIGH_KNEE, (6.0, 0, 12.4), 0.8)
    main(p, grade, v((3.4, 19.4), (6.6, 10.6), (9.8, 1.6), (12.6, -8.4)), [(0.2, 0.25), (1.2, 1.4), (1.7, 2.1), (1.5, 1.8), (0.6, 0.7)], KEEL, LOW, 0.6)


def sickle(p, grade):
    """It bows far out below the knee, with a second thin blade behind it."""
    high_shin(p, 1.9, 2.7)
    stay(p, HIGH_KNEE.lerp(HIGH_ANKLE, 0.4), (10.6, 0, 7.6), 0.8)
    part(p, "Secondary", v((2.8, 16.8), (9.2, 11.6), (12.8, 2.6), (12.2, -8.0)), [(0.2, 0.3), (1.5, 1.6), (2.2, 2.2), (1.7, 1.7), (0.6, 0.7)], KEEL, LOW)
    pin(p, (6.4, -2.6, 3.4), (6.4, 2.6, 3.4), 0.7)
    sides(p, "Accent", [(1.0, 10.0), (6.6, 4.6), (9.4, -4.0)], [(0.2, 0.2), (1.1, 0.45), (0.3, 0.25)], (2.2, 2.4, 1.6))


def barbs(p, grade):
    """A beast's shin with two barbs that point up."""
    high_shin(p, 2.1, 3.0)
    part(p, "Primary", v((4.0, 12.6), (8.2, 5.0), (11.0, -1.6), (12.4, -7.6)), [(1.4, 1.1), (3.0, 2.1), (2.6, 1.9), (1.5, 1.3)], out=LOW)
    for x, z, k in ((8.0, 7.6, 1.0), (11.4, 0.4, 0.8)):
        part(p, "Accent", v((x - 0.8, z - 2.6), (x + 2.0 * k, z + 0.6), (x + 2.4 * k, z + 6.0 * k)), [(1.5 * k, 1.4 * k), (1.0 * k, 1.0 * k), (0.15, 0.2)], KEEL)


def drop(p, grade):
    """A bare neck, and one huge block that hangs over the ankle."""
    high_shin(p, 2.3, 3.4)
    line = v((4.6, 11.4), (8.6, 4.0), (11.0, -2.0), (12.4, -7.6))
    part(p, "Glow" if grade >= 7 else "Hardware", line, [(1.3, 1.0), (1.4, 1.1), (1.6, 1.2)], SQUARE, LOW, 0.04, 0.6)
    part(p, "Secondary", line, [(2.4, 1.7)] * 3, SQUARE, LOW, 0.02, 0.14)
    part(p, "Secondary", line, [(2.4, 1.7)] * 3, SQUARE, LOW, 0.22, 0.34)
    part(p, "Primary", line, [(3.0, 2.0), (3.0, 2.0), (4.0, 2.7), (4.6, 2.5)], SQUARE, LOW, 0.44, 1)


def veil(p, grade):
    """A thin middle leaf, and two outer ones that open toward the ground."""
    high_shin(p, 1.9, 2.6)
    main(p, grade, v((3.8, 13.0), (8.0, 5.4), (11.0, -1.8), (12.8, -8.6)), [(0.5, 0.5), (1.6, 1.5), (1.7, 1.6), (0.5, 0.6)], out=LOW, lift=0.7)
    q = HIGH_KNEE.lerp(HIGH_ANKLE, 0.45)
    pin(p, q - SIDE * 3.2, q + SIDE * 3.2, 0.7)
    for s in (1, -1):
        line = [Vector(a) for a in ((4.2, s * 1.9, 9.8), (7.6, s * 3.0, 3.4), (10.2, s * 4.0, -4.0), (12.0, s * 5.2, -11.6))]
        part(p, "Secondary", line, [(0.4, 0.6), (0.9, 1.6), (0.9, 1.6), (0.15, 0.25)], out=LOW)


def opened(p, grade):
    """One blade hangs from the knee and one stands up from the ankle, and they never meet."""
    high_shin(p, 1.8, 2.5, False)
    stay(p, HIGH_KNEE, (5.4, 0, 11.4), 0.8)
    main(p, grade, v((3.6, 15.2), (7.8, 8.6), (9.6, 2.0), (9.8, -4.4)), [(1.0, 0.9), (1.9, 1.9), (1.5, 1.6), (0.2, 0.25)], KEEL, LOW, 0.6)
    pin(p, HIGH_KNEE.lerp(HIGH_ANKLE, 0.86), (12.4, 0, -4.2), 0.8)
    part(p, "Secondary", v((14.6, 9.4), (13.4, 2.6), (12.8, -3.6), (12.8, -9.0)), [(0.15, 0.2), (1.0, 1.0), (1.5, 1.4), (0.8, 0.9)], KEEL)


def tiles(p, grade):
    """Four short shells over the arch, like a shrimp's back."""
    high_bone(p)
    for i in range(4):
        t = 1.0 + i * 4.9
        k = (0.8, 1.0, 1.0, 0.86)[i]
        part(p, "Secondary" if i % 2 else "Primary", on_arch((t, 1.0), (t + 2.4, 1.9), (t + 4.6, 1.5)), [(2.2 * k, 1.6 * k), (3.1 * k, 2.6 * k), (3.3 * k, 3.0 * k)], out=CROWN)


def greave(p, grade):
    """A flat plate from above the knee to the ankle."""
    high_shin(p)
    main(p, grade, v((3.6, 17.6), (6.4, 10.4), (10.0, 1.6), (12.8, -7.0)), [(1.8, 0.8), (3.1, 1.4), (3.0, 1.5), (2.2, 1.2)], GROOVE, LOW, 0.8)


def crane(p, grade):
    """A big cylinder along the arch, and square brackets on both ends."""
    high_bone(p)
    a, b = on_arch((2.4, 2.8), (18.4, 2.8))
    p.turned("Primary", a, a.lerp(b, 0.6), [(0, 1.5), (0.04, 2.1), (0.88, 2.1), (0.91, 2.35), (0.98, 2.35), (1, 1.9)], 26)
    p.turned("Hardware", a.lerp(b, 0.56), b, [(0, 1.15), (0.85, 1.15), (0.88, 1.6), (1, 1.4)], 22)
    for t in (2.8, 18.0):
        q = on_arch((t, 0))[0]
        p.loft("Secondary", along(q, q + CROWN * 3, SIDE), [[(x * k, y * k, h) for x, y in box(-1.7, -2.6, 1.7, 2.6, 0.4)] for h, k in ((-1.6, 0.86), (-1.2, 1), (3.4, 1), (4.2, 0.8))])


def shock(p, grade):
    """Two square sleeves with a coil between them."""
    high_shin(p, 2.1, 3.0, False)
    line, sizes = v((4.4, 11.6), (8.2, 4.4), (10.8, -1.4), (12.4, -7.0)), [(2.0, 1.5), (2.6, 2.1), (2.7, 2.2), (2.3, 1.9)]
    part(p, "Primary", line, sizes, SQUARE, LOW, 0, 0.42)
    part(p, "Secondary", line, sizes, SQUARE, LOW, 0.68, 1)
    a, b = HIGH_KNEE.lerp(HIGH_ANKLE, 0.3) + LOW * 0.6, HIGH_KNEE.lerp(HIGH_ANKLE, 0.8) + LOW * 0.6
    coil = [(0, 1.5)]
    for i in range(7):
        coil += [(0.06 + i * 0.13, 1.4), (0.09 + i * 0.13, 1.95), (0.14 + i * 0.13, 1.95), (0.17 + i * 0.13, 1.4)]
    p.turned("Hardware", a, b, [*coil, (1, 1.5)], 22)


def pennant(p, grade):
    """Two blades from one root: a long one over the knee, and a short one that stands up behind it."""
    high_bone(p)
    main(p, grade, on_arch((1.0, 0.8), (8, 1.8), (16, 1.9), (25.0, -2.0)), [(1.4, 1.2), (2.3, 2.0), (2.4, 2.0), (1.8, 1.5), (0.2, 0.3)], KEEL, CROWN, 0.8)
    part(p, "Accent", on_arch((5.0, 2.6), (10.0, 4.8), (13.0, 9.0)), [(1.4, 1.2), (1.3, 1.3), (0.15, 0.2)], KEEL, CROWN)


def hump(p, grade):
    """Nearly all of it sits over the hip, as the back of an animal, and it runs out in a thin neck."""
    high_bone(p)
    main(p, grade, on_arch((0.6, 0.8), (6.0, 2.4), (13.0, 1.8), (19.0, 1.6)), [(2.2, 1.8), (4.6, 4.2), (4.0, 3.6), (2.2, 1.9), (1.4, 1.2)], out=CROWN, lift=0.9)


def column(p, grade):
    """As thick as an elephant's leg, all the way down."""
    high_shin(p, 2.6, 4.0)
    part(p, "Secondary", v((4.2, 13.2), (8.0, 6.4), (10.6, -0.4), (12.0, -8.2)), [(3.6, 2.0), (4.4, 2.8), (4.6, 2.9), (5.0, 2.6)], out=LOW)


def anvils(p, grade):
    """Two heavy blocks, one over the hip and one over the knee, and a glowing neck between them."""
    high_bone(p)
    line = on_arch((0.8, 0.6), (8, 1.4), (15, 1.4), (22.2, 0.2))
    part(p, "Glow" if grade >= 7 else "Hardware", line, [(1.4, 1.2), (1.6, 1.4), (1.6, 1.4), (1.4, 1.2)], SQUARE, CROWN, 0.06, 0.94)
    part(p, "Primary", line, [(2.6, 2.2), (3.6, 3.2), (3.4, 3.0), (3.4, 3.0)], SQUARE, CROWN, 0, 0.36)
    part(p, "Secondary", line, [(3.0, 2.4)] * 3, SQUARE, CROWN, 0.41, 0.53)
    part(p, "Primary", line, [(3.4, 3.0), (3.4, 3.0), (4.0, 3.4), (3.4, 2.6)], SQUARE, CROWN, 0.58, 1)


def spined(p, grade):
    """An arch with a row of thorns, the longest over the knee."""
    high_bone(p)
    main(p, grade, on_arch((1.6, 0.6), (8, 1.8), (15, 1.8), (21.0, 0.8)), [(1.8, 1.3), (2.7, 2.2), (2.6, 2.1), (1.4, 1.2)], out=CROWN, lift=0.6)
    for t, h, k in ((6.4, 6.4, 0.8), (11.4, 7.6, 0.9), (16.8, 8.2, 1.0)):
        part(p, "Accent", on_arch((t, 1.6), (t + 0.2, 4.4), (t - 2.0, h)), [(1.4 * k, 1.5 * k), (0.9 * k, 1.1 * k), (0.15, 0.2)], KEEL, CLIMB)


def halo(p, grade):
    """Three smooth leaves that fan out over the knee."""
    high_bone(p)
    main(p, grade, on_arch((1.0, 1.0), (9, 2.4), (17, 2.8), (25.2, 1.2)), [(1.2, 1.0), (2.0, 1.9), (2.1, 1.9), (1.5, 1.4), (0.2, 0.25)], out=CROWN, lift=0.8)
    q = on_arch((11, 0.8))[0]
    pin(p, q - SIDE * 3.6, q + SIDE * 3.6, 0.8)
    for s in (1, -1):
        line = [q + SIDE * (s * y) for q, y in zip(on_arch((2.0, 0.2), (9, 0.6), (16, 0.4), (22.0, -1.8)), (1.8, 2.9, 3.9, 5.3))]
        part(p, "Secondary", line, [(0.5, 0.8), (0.9, 1.7), (0.9, 1.6), (0.15, 0.25)], out=CROWN)


def broken(p, grade):
    """The arch is split open: an upper blade that points out and a lower one that points back in."""
    high_bone(p)
    main(p, grade, on_arch((7.0, 2.4), (13, 3.2), (19, 3.4), (26.2, 1.6)), [(0.3, 0.4), (1.7, 1.9), (2.1, 2.3), (1.6, 1.7), (0.2, 0.25)], KEEL, CROWN, 0.7)
    part(p, "Secondary", on_arch((0.4, 0.4), (4.4, 2.0), (6.6, 5.0), (5.0, 9.4)), [(1.6, 1.3), (1.8, 1.6), (1.4, 1.4), (0.15, 0.2)], KEEL, CROWN)
    pin(p, on_arch((11.4, 0.0))[0], on_arch((11.4, 3.4))[0], 0.9)


# Which ones each grade has: thigh, shin, point.
HOOKED = [
    (arched, hook, needle),  # Junk
    (boxed, shovel, chisel),  # Salvage
    (slabs, twin, fork),  # Street
    (slim, lance, needle),  # Riot
    (scaled, guard, claw),  # Military
    (ram, spring, stake),  # Siege
    (slim, crest, claw),  # Warlord
    (arched, dome, stake),  # Colossus
    (boxed, wedges, chisel),  # Cataclysm
    (scaled, thorns, claw),  # Extinction
    (arched, leaves, needle),  # God
    (slabs, parted, fork),  # Forbidden
]
HIGH = [
    (over_knee, scythe, needle),  # Junk
    (girder, stilt, stake),  # Salvage
    (rails, fins, fork),  # Street
    (spear, sting, needle),  # Riot
    (tiles, greave, claw),  # Military
    (crane, shock, stake),  # Siege
    (pennant, sickle, claw),  # Warlord
    (hump, column, stake),  # Colossus
    (anvils, drop, chisel),  # Cataclysm
    (spined, barbs, claw),  # Extinction
    (halo, veil, needle),  # God
    (broken, opened, fork),  # Forbidden
]


def hooked(name, grade):
    return _leg(name, grade, 0.14, HOOKED[grade - 1], HOOKED_ANKLE, Vector((13.9, 0, -19.88)), 1.0)


def high(name, grade):
    return _leg(name, grade, 0.12, HIGH[grade - 1], HIGH_ANKLE, Vector((14.2, 0, -19.88)), 0.86)


def _leg(name, grade, bevel, design, at, tip, k):
    p = Part(name, SIZE, 7)
    p.bevel = bevel
    thigh, shin, foot = design
    wear = WEAR[grade - 1]
    with p.piece("Thigh"):
        thigh(p, grade)
        chips(p, round(wear * 0.28), 5)
    with p.piece("Shin"):
        shin(p, grade)
        chips(p, round(wear * 0.42), 3)
        if grade == 1:
            chips(p, round(wear * 0.2), 4, "Secondary")
    with p.piece("Foot"):
        foot(p, grade, at, tip, k)
        chips(p, round(wear * 0.1), 9)
    return p
