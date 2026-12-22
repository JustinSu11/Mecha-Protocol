"""The second and third design of both spider legs in every rarity. Justin asked for several designs per rarity on 2026-12-22.

They have the joints and the points of kit/spiderleg.py. Every hooked leg has a blade of its own, and every arched leg has a thigh of
its own, because that is the biggest piece of each. The other piece may come from the first twelve."""

import math

from mathutils import Vector

from kit import spiderleg as s
from kit.kit import along, box
from kit.shell import KEEL, SECTION, SQUARE, shell
from kit.spiderleg import CROWN, HIP, HOOKED_ANKLE, HOOKED_KNEE, OUT, RISE, SIDE, UP, hooked_bone, hooked_shin, main, on_thigh, part, pin, sides, stay, v

WAY = (HOOKED_ANKLE - HOOKED_KNEE).normalized()
FRONT = Vector((-WAY.z, 0, WAY.x))


def glow(grade):
    return "Glow" if grade >= 7 else "Hardware"


def on_shin(*points, y=0.0):
    """Points along the shin: how far from the knee, and how far in front of the bone. The ankle is 23.7 from the knee."""
    return [HOOKED_KNEE + WAY * t + FRONT * h + SIDE * y for t, h in points]


def core(p, grade, r=1.6, start=1.0, end=22.5):
    """The light or the bare machinery that shows between the shells."""
    a, m, b = on_shin((start, 0.4), ((start + end) / 2, 0.8), (end, 0.3))
    p.horn(glow(grade), [a, m, b], [r * 0.8, r, r * 0.7], 10)


# Thighs.


def drum(p, grade):
    """A round barrel with a flange on both ends."""
    hooked_bone(p)
    a, b = on_thigh((1.8, 0.5), (11.2, 0.5))
    p.turned("Primary", a, b, [(0, 2.3), (0.05, 2.7), (0.45, 2.9), (0.9, 2.6), (1, 2.2)], 28)
    for t in (0.0, 0.42, 0.86):
        q = a.lerp(b, t)
        p.turned("Secondary", q, q + (b - a) * 0.13, [(0, 2.8), (0.2, 3.15), (0.8, 3.15), (1, 2.8)], 28)


def shoulder(p, grade):
    """A big round guard over the hip, and a small one behind it."""
    hooked_bone(p)
    part(p, "Primary", on_thigh((-0.3, 1.2), (2.6, 3.2), (6.4, 2.6), (8.6, 0.8)), [(2.4, 1.4), (4.3, 3.2), (3.9, 2.9), (2.4, 1.5)], out=RISE)
    part(p, "Secondary", on_thigh((7.4, 0.4), (9.6, 1.4), (12.2, 0.8)), [(2.2, 1.6), (2.6, 2.2), (1.6, 1.4)], out=RISE)


def swept(p, grade):
    """Two thin blades on the flanks that end in points behind the hip."""
    hooked_bone(p)
    part(p, "Primary", on_thigh((1.0, 0.6), (6, 1.4), (11.4, 0.8)), [(1.4, 1.2), (2.2, 2.4), (1.4, 1.4)], KEEL, RISE)
    for k in (1, -1):
        line = [q + SIDE * (k * y) for q, y in zip(on_thigh((11.0, -0.4), (6, 1.0), (1.4, 4.8)), (1.5, 2.3, 3.5))]
        part(p, "Secondary", line, [(0.5, 0.9), (0.7, 1.7), (0.15, 0.2)], out=RISE)


# Blades.


def pipes(p, grade):
    """Three bent pipes with collars, held by two clamps."""
    hooked_shin(p, 3.4, 2.4)
    for y, top, c in ((-2.7, 14.6, "Primary"), (0.0, 18.0, "Secondary"), (2.7, 12.4, "Primary")):
        line = [Vector((x, y * k, z)) for x, z, k in ((-3.6, top, 1), (1.8, top * 0.55 + 2.6, 1), (7.4, 1.4, 1), (11.2, -9.6, 0.6))]
        p.horn(c, line, [1.55, 1.6, 1.6, 1.3], 16)
        d = (line[1] - line[0]).normalized()
        p.turned("Hardware", line[0] - d * 0.4, line[0] + d * 1.5, [(0, 1.6), (0.15, 2.0), (0.85, 2.0), (1, 1.6)], 20)
    for t, h in ((4.0, 3.6), (14.0, 2.6)):
        a, b = on_shin((t, h - 0.8), (t + 1.6, h - 0.8))
        p.loft("Accent", along(a, b, SIDE), [[(x, y, z) for x, y in box(-2.3, -4.5 + t * 0.09, 2.3, 4.5 - t * 0.09, 0.5)] for z in (0, 1.6)])


def patched(p, grade):
    """One wide plate on the upper half. Below it the bone is bare, with a smaller plate from another machine."""
    hooked_shin(p, 3.4, 2.5)
    stay(p, HOOKED_KNEE, (0.2, 0, 12.6), 1.2)
    pin(p, *on_shin((3.0, 0), (3.0, 5.0)), 1.1)
    main(p, grade, v((-6.6, 13.2), (-0.8, 13.6), (4.6, 8.4), (7.6, 1.4)), [(3.0, 1.4), (4.6, 2.4), (4.8, 2.6), (4.0, 1.8)])
    part(p, "Secondary", [q + SIDE * 1.2 for q in v((8.2, -1.6), (10.4, -5.8), (12.0, -11.6))], [(2.2, 1.6), (2.8, 2.2), (2.0, 1.6)], SQUARE)
    p.hose([Vector((0.6, -2.6, 5.0)), Vector((6.0, -3.6, 1.6)), Vector((8.8, -3.0, -6.0)), Vector((11.2, -1.8, -11.0))], 0.55)


def mast(p, grade):
    """A forklift's mast: a square post that stands straight up at the knee, and a straight leg from it down."""
    hooked_shin(p, 3.3, 2.5)
    for k in (1, -1):
        part(p, "Primary", [Vector((x, k * 2.7, z)) for x, z in ((0.2, 19.0), (0.8, 10.0), (1.6, 1.6))], [(1.0, 1.5), (1.1, 1.7), (1.1, 1.7)], SQUARE, Vector((1, 0, 0)))
    for z in (8.4, 13.0, 17.4):
        p.loft("Accent", along(Vector((0.6, -3.2, z)), Vector((0.6, 3.2, z)), UP), [[(x, y, h) for x, y in box(-0.7, -0.8, 0.7, 0.8, 0.25)] for h in (0, 6.4)])
    main(p, grade, v((2.6, 5.6), (6.6, -0.2), (9.6, -5.6), (12.0, -11.4)), [(3.2, 2.2), (3.4, 2.5), (3.2, 2.4), (2.8, 2.2)], SQUARE)


def bucket(p, grade):
    """An excavator's bucket: a wide lower end with three teeth."""
    hooked_shin(p, 3.2, 2.4)
    part(p, "Secondary", v((-2.6, 12.6), (2.2, 9.6), (5.8, 3.4)), [(2.0, 1.4), (2.6, 2.3), (2.4, 2.0)], SQUARE)
    main(p, grade, v((5.4, 5.2), (9.6, 1.0), (12.2, -4.6), (12.4, -10.4)), [(3.4, 2.0), (5.0, 2.8), (5.5, 2.8), (5.5, 1.8)])
    for y in (-4.0, 0, 4.0):
        part(p, "Accent", [Vector((12.2, y, -8.8)), Vector((13.2, y, -12.0)), Vector((12.8, y, -15.4))], [(1.1, 1.2), (1.1, 1.1), (0.5, 0.3)], SQUARE)


def steps(p, grade):
    """Four flat square plates, each one hung over the next."""
    hooked_shin(p, 3.2, 2.4)
    stay(p, HOOKED_KNEE, (0.6, 0, 11.6), 1.1)
    for i in range(4):
        x, z = -2.4 + i * 3.6, 14.2 - i * 6.0
        k = (0.9, 1.0, 0.92, 0.8)[i]
        part(p, "Secondary" if i % 2 else "Primary", v((x, z + 1.4), (x + 2.0, z - 2.0), (x + 4.4, z - 5.4)), [(4.4 * k, 0.9), (5.0 * k, 1.1), (5.2 * k, 0.8)], SQUARE)
        q = Vector((x + 1.6, 0, z - 2.0))
        t = (q - HOOKED_KNEE).dot(WAY)
        pin(p, HOOKED_KNEE + WAY * max(min(t, 22), 0), q, 0.9)


def wheel(p, grade):
    """Two big flat discs on the knee, and one thin straight blade between them."""
    hooked_shin(p, 2.4, 2.2, False)
    main(p, grade, v((3.0, 9.0), (6.4, 2.8), (9.6, -4.4), (12.2, -12.0)), [(1.3, 1.6), (1.8, 2.6), (1.7, 2.4), (1.3, 1.5)], SQUARE)
    for k in (1, -1):
        a = HOOKED_KNEE + UP * 2.0 + SIDE * k * 2.2
        p.turned("Primary", a, a + SIDE * k * 1.7, [(0, 6.3), (0.25, 6.9), (0.7, 6.9), (1, 6.3), (1, 4.6), (0.6, 4.3), (0.6, 2.4), (0.9, 2.1)], 40)
        p.turned("Accent", a + SIDE * k * 1.0, a + SIDE * k * 2.5, [(0, 2.0), (0.7, 2.0), (1, 1.6)], 22)


def baton(p, grade):
    """One long round club, thicker toward the ground, with three rings on the grip."""
    hooked_shin(p, 2.6, 2.1)
    a, b = Vector((-5.0, 0, 18.4)), Vector((11.8, 0, -11.6))
    stay(p, HOOKED_KNEE, (0.4, 0, 9.4), 0.9)
    p.turned("Primary", a, b, [(0, 0.8), (0.03, 1.3), (0.3, 1.5), (0.42, 2.0), (0.75, 2.9), (0.95, 2.8), (1, 2.2)], 28)
    for t in (0.05, 0.14, 0.23):
        p.turned("Accent" if t < 0.1 else "Secondary", a.lerp(b, t), a.lerp(b, t + 0.05), [(0, 1.5), (0.2, 1.85), (0.8, 1.85), (1, 1.5)], 24)
    p.turned("Secondary", a.lerp(b, 0.6), a.lerp(b, 0.7), [(0, 2.6), (0.15, 3.1), (0.85, 3.3), (1, 2.9)], 28)


def visor(p, grade):
    """A wide, thin shield that stands clear of the leg."""
    hooked_shin(p, 2.6, 2.1)
    main(p, grade, v((-1.6, 17.0), (4.8, 12.0), (9.6, 4.0), (12.2, -5.6)), [(3.6, 0.8), (5.4, 1.2), (5.6, 1.2), (4.0, 0.9)])
    for t, h in ((2.0, 6.0), (12.0, 5.6)):
        for y in (1.8, -1.8):
            pin(p, on_shin((t, 0), y=y * 0.4)[0], on_shin((t, h), y=y)[0], 0.65)
    part(p, "Secondary", v((3.6, 1.6), (7.4, -4.0), (11.2, -11.4)), [(1.6, 1.2), (2.2, 1.7), (1.4, 1.3)])


def links(p, grade):
    """Eight short links in a row, like a piece of tank track."""
    hooked_shin(p, 3.0, 2.3)
    path = v((-6.0, 13.0), (-2.4, 14.4), (1.6, 13.0), (4.6, 9.4), (6.8, 5.0), (8.8, 0.4), (10.6, -4.2), (12.0, -9.0), (12.8, -12.4))
    stay(p, HOOKED_KNEE, (0.4, 0, 12.6), 1.0)
    part(p, "Hardware", [path[i] for i in (0, 2, 4, 6, 8)], [(1.6, 0.8)] * 5, SQUARE)
    for i in range(8):
        a, b = path[i], path[i + 1]
        d = b - a
        out = Vector((-d.z, 0, d.x)).normalized()
        out = out if out.x + out.z > 0 else -out
        part(p, "Secondary" if i % 3 == 2 else "Primary", [a.lerp(b, 0.05) + out * 0.3, a.lerp(b, 0.5) + out * 0.6, a.lerp(b, 0.92) + out * 0.3], [(4.0, 1.3), (4.2, 1.6), (4.0, 1.3)], SQUARE, out)


def bayonet(p, grade):
    """A stock over the knee, and a flat knife fixed under it that runs down past the ankle."""
    hooked_shin(p, 2.8, 2.2)
    part(p, "Primary", v((-9.6, 11.0), (-3.6, 13.2), (2.4, 10.6), (6.6, 3.6)), [(2.2, 2.4), (2.4, 2.2), (2.7, 2.6), (2.4, 2.2)], SQUARE, (0.5, 0, 1))
    stay(p, HOOKED_KNEE, (-0.8, 0, 11.6), 1.0)
    main(p, grade, v((6.2, 6.6), (9.4, 0.6), (12.0, -6.4), (13.2, -14.6)), [(1.0, 1.9), (1.3, 2.4), (1.2, 2.2), (0.3, 0.4)], KEEL)
    p.turned("Accent", (6.4, -2.9, 3.8), (6.4, 2.9, 3.8), [(0, 1.3), (0.08, 1.7), (0.92, 1.7), (1, 1.3)], 22)


def barrels(p, grade):
    """Two mortar tubes side by side, with flanges at the top."""
    hooked_shin(p, 3.6, 2.4, False)
    for k in (1, -1):
        a, b = Vector((-1.6, k * 2.9, 14.4)), Vector((11.0, k * 2.4, -10.6))
        p.turned("Primary", a, b, [(0, 2.0), (0.02, 2.5), (0.5, 2.4), (0.52, 2.0), (1, 1.8)], 28)
        p.turned("Secondary", a.lerp(b, 0.02), a.lerp(b, 0.12), [(0, 2.6), (0.15, 3.0), (0.85, 3.0), (1, 2.6)], 28)
        p.turned("Accent", a.lerp(b, 0.44), a.lerp(b, 0.52), [(0, 2.4), (0.2, 2.75), (0.8, 2.75), (1, 2.4)], 28)
    for t in (0.3, 0.86):
        a, b = Vector((-1.6, 0, 14.4)).lerp(Vector((11.0, 0, -10.6)), t), Vector((-1.6, 0, 14.4)).lerp(Vector((11.0, 0, -10.6)), t + 0.07)
        p.loft("Hardware", along(a, b, SIDE), [[(x, y, z) for x, y in box(-1.7, -5.0, 1.7, 5.0, 0.6)] for z in (0, (b - a).length)])


def trebuchet(p, grade):
    """A slim front, and a heavy square weight on an arm behind the knee."""
    hooked_shin(p, 3.4, 2.6)
    main(p, grade, v((3.0, 9.6), (6.6, 3.2), (9.6, -3.6), (12.0, -11.0)), [(2.0, 1.8), (2.6, 2.4), (2.7, 2.4), (2.6, 2.2)], SQUARE)
    for k in (1, -1):
        p.horn("Hardware", [Vector((3.6, k * 2.6, 7.4)), Vector((-1.6, k * 2.8, 12.0)), Vector((-7.6, k * 2.6, 14.0))], [1.0, 1.1, 1.0], 6, 0.8)
    part(p, "Secondary", v((-6.2, 10.4), (-7.6, 14.4), (-9.0, 18.4)), [(4.4, 2.8), (4.8, 3.2), (4.4, 2.8)], SQUARE, (1, 0, 0.35))
    part(p, "Accent", v((-6.9, 12.8), (-7.5, 14.6), (-8.1, 16.4)), [(5.1, 3.4)] * 3, SQUARE, (1, 0, 0.35))


def fang(p, grade):
    """One thick fang, widest above the knee, with three points around its top."""
    hooked_shin(p, 3.0, 2.3)
    stay(p, HOOKED_KNEE, (1.0, 0, 11.0), 1.1)
    main(p, grade, v((-1.4, 13.0), (3.6, 9.4), (8.6, 0.6), (12.6, -12.2)), [(3.0, 2.0), (4.5, 3.6), (3.5, 3.0), (1.0, 1.0)], KEEL)
    for y, x, z in ((0, -5.6, 19.4), (3.4, -4.4, 16.6), (-3.4, -4.4, 16.6)):
        part(p, "Secondary", [Vector((2.4, y * 0.8, 9.6)), Vector((-1.0, y * 1.1, 14.0)), Vector((x, y * 1.35, z))], [(1.7, 1.5), (1.3, 1.3), (0.15, 0.2)], KEEL)


def wing(p, grade):
    """One tall flat wing on edge, cut into three feathers that point back."""
    hooked_shin(p, 2.4, 2.0)
    main(p, grade, v((4.4, 9.4), (7.4, 3.4), (10.0, -3.4), (12.2, -11.6)), [(1.3, 1.3), (1.8, 2.1), (1.6, 1.9), (1.0, 1.0)], KEEL)
    for i, (tx, tz) in enumerate(((-10.6, 18.6), (-9.6, 13.2), (-4.4, 10.8))):
        x, z = 5.4 + i * 1.8, 7.4 - i * 4.4
        part(p, "Secondary" if i == 1 else "Primary", v((x, z), ((x + tx) / 2 + 1.4, (z + tz) / 2 + 2.0 - i), (tx, tz)), [(1.0, 1.7), (0.9, 2.1), (0.12, 0.2)], KEEL, (0.35, 0, 1))


def cloud(p, grade):
    """Three round guards over each other, like piled clouds."""
    hooked_shin(p, 3.0, 2.3)
    stay(p, HOOKED_KNEE, (0.2, 0, 12.0), 1.2)
    core(p, grade, 1.9, 0.0)
    pin(p, *on_shin((3.4, 0), (3.4, 6.4)), 1.1)
    pin(p, *on_shin((12.0, 0), (12.0, 4.4)), 1.1)
    for (x, z), r, c in (((-0.6, 12.8), 5.2, "Primary"), ((5.8, 5.4), 4.6, "Secondary"), ((9.8, -2.2), 3.9, "Primary"), ((11.6, -9.2), 3.2, "Secondary")):
        a = Vector((x, 0, z))
        part(p, c, [a - WAY * r * 0.95 - FRONT * 0.6, a - WAY * r * 0.4 + FRONT * 0.7, a + WAY * r * 0.4 + FRONT * 0.7, a + WAY * r * 0.9 - FRONT * 0.6], [(r * 0.55, r * 0.3), (r, r * 0.68), (r, r * 0.68), (r * 0.5, r * 0.3)], out=FRONT)


def wall(p, grade):
    """A slab of ice: straight, thick, with a sharp ridge and a slanted top."""
    hooked_shin(p, 3.6, 2.5)
    main(p, grade, v((-4.4, 15.6), (1.4, 10.4), (7.0, 0.4), (11.4, -11.6)), [(1.8, 0.8), (5.0, 3.8), (4.8, 3.8), (4.2, 3.0)], KEEL)
    sides(p, "Secondary", [(-3.0, 9.4), (3.0, 4.6), (7.6, -5.4)], [(0.8, 0.5), (2.6, 1.0), (1.0, 0.6)], (3.6, 4.4, 3.4), KEEL)


def crests(p, grade):
    """Four fins that rise from the ridge, each one curled over the one below."""
    hooked_shin(p, 2.7, 2.1)
    core(p, grade, 2.2, 0.0)
    for i in range(4):
        t = 21.0 - i * 5.6
        k = (0.72, 0.9, 1.0, 1.1)[i]
        a, b, c, d = on_shin((t, 1.0), (t - 3.6 * k, 4.0 * k), (t - 8.2 * k, 5.4 * k), (t - 12.6 * k, 3.6 * k))
        d = Vector((max(min(d.x, 14.4), -14), 0, min(d.z, 19.4)))
        part(p, "Secondary" if i % 2 else "Primary", [a, b, c, d], [(2.6 * k, 1.3), (3.4 * k, 1.5), (2.4 * k, 1.1), (0.15, 0.2)], out=FRONT)


def fault(p, grade):
    """One heavy blade that broke across, and the lower half slid out."""
    hooked_shin(p, 3.2, 2.4)
    core(p, grade, 2.3)
    part(p, "Primary", v((-5.4, 14.6), (0.6, 12.4), (4.6, 5.4)), [(2.2, 1.6), (4.6, 3.6), (4.8, 3.8)], SQUARE)
    part(p, "Primary", v((10.4, 3.6), (12.0, -2.6), (11.8, -10.4)), [(4.8, 2.6), (4.4, 2.5), (3.0, 2.2)], SQUARE)
    part(p, "Secondary", v((3.2, 2.0), (6.0, -2.6), (8.6, -8.8)), [(3.8, 1.9), (3.6, 2.1), (2.4, 1.7)], SQUARE)
    for t in (12.0, 17.0):
        pin(p, *on_shin((t, 0), (t, 4.0)), 1.0)


def icicles(p, grade):
    """Five crystals that grow up from the ankle, the longest far above the knee."""
    hooked_shin(p, 2.6, 2.1)
    core(p, grade, 1.7, 1.0)
    for y, (tx, tz), k, c in ((0, (-2.6, 19.4), 1.25, "Primary"), (2.6, (-0.4, 13.6), 1.0, "Primary"), (-2.6, (1.8, 10.0), 1.0, "Primary"), (3.6, (7.0, 6.4), 0.85, "Secondary"), (-3.6, (8.4, 2.6), 0.85, "Secondary")):
        foot = Vector((11.4, y * 0.35, -11.4))
        top = Vector((tx, y * 1.15, tz))
        mid = foot.lerp(top, 0.6) + OUT * (2.6 if y == 0 else 1.5) + SIDE * y * 0.25
        part(p, c, [foot, foot.lerp(mid, 0.55) + OUT * 0.5, mid, top], [(1.0, 1.0), (1.6 * k, 1.5 * k), (1.8 * k, 1.7 * k), (0.15, 0.2)], KEEL)


def rocks(p, grade):
    """Big lumps of rock that crowd around a burning core."""
    hooked_shin(p, 2.8, 2.2)
    stay(p, HOOKED_KNEE, (0.4, 0, 11.6), 1.2)
    core(p, grade, 2.6, -2.0)
    for t, h, y, r, c, turn in ((-3.4, 3.6, 0.4, 5.0, "Primary", 0.1), (3.0, 3.0, 1.7, 3.8, "Secondary", 0.6), (6.0, 2.8, -1.4, 3.9, "Primary", -0.5), (11.4, 2.4, 1.5, 4.1, "Primary", 0.4), (16.6, 1.8, -1.0, 3.7, "Secondary", -0.3)):
        out = (FRONT + SIDE * turn).normalized()
        q = on_shin((t, h), y=y)[0]
        part(p, c, [q - WAY * r * 0.9 - out * 0.5, q - WAY * r * 0.2 + out * 0.5, q + WAY * r * 0.9 - out * 0.4], [(r * 0.5, r * 0.4), (r * 0.98, r * 0.74), (r * 0.45, r * 0.38)], KEEL, out)
        pin(p, on_shin((max(t, 0.6), 0))[0], q, 0.8)


def gate(p, grade):
    """Two tall wings on the flanks, with the light between them."""
    hooked_shin(p, 2.4, 2.1)
    core(p, grade, 1.5, 1.0)
    for k in (1, -1):
        line = [Vector((x, k * y, z)) for x, y, z in ((-4.6, 5.3, 19.2), (2.4, 4.5, 11.0), (7.8, 3.6, 0.6), (11.8, 2.2, -11.2))]
        main(p, grade, line, [(0.25, 0.4), (0.9, 2.6), (1.0, 3.0), (0.8, 1.6)], KEEL)
        line = [Vector((x, k * y, z)) for x, y, z in ((-8.4, 4.4, 11.6), (-0.6, 3.7, 7.0), (5.0, 2.8, -1.4))]
        part(p, "Accent", line, [(0.2, 0.3), (0.6, 1.4), (0.3, 0.4)], KEEL)
    for t in (4.0, 15.0):
        q = on_shin((t, 1.0))[0]
        pin(p, q - SIDE * 4.0, q + SIDE * 4.0, 0.8)


def rays(p, grade):
    """Three broad leaves that open like a fan from the knee, over one narrow blade."""
    hooked_shin(p, 2.6, 2.2)
    main(p, grade, v((3.4, 8.8), (7.0, 2.8), (9.8, -3.6), (12.2, -12.0)), [(1.5, 1.3), (2.3, 2.1), (2.0, 1.8), (1.2, 1.2)])
    for i, (angle, long) in enumerate(((2.5, 14.0), (1.95, 13.6), (1.4, 11.0))):
        way = Vector((math.cos(angle), 0, math.sin(angle)))
        out = Vector((way.z, 0, -way.x))
        a = HOOKED_KNEE + way * 0.8 + out * 0.8
        part(p, "Secondary" if i == 1 else "Primary", [a, a + way * long * 0.4 + out * 1.2, a + way * long * 0.75 + out * 0.4, a + way * long - out * 1.6], [(1.8, 1.2), (3.6 - i * 0.4, 2.2), (2.4 - i * 0.3, 1.5), (0.15, 0.2)], out=out)


def jaws(p, grade):
    """Two horns that close around the leg like a jaw, one from above and one from below."""
    hooked_shin(p, 2.8, 2.2)
    core(p, grade, 1.9, 0.5)
    stay(p, HOOKED_KNEE, (0.4, 0, 11.4), 1.2)
    main(p, grade, v((-9.6, 6.4), (-3.4, 12.0), (4.6, 11.0), (11.6, 0.6)), [(0.3, 0.4), (3.0, 2.7), (3.4, 3.0), (0.25, 0.3)], KEEL, (0.5, 0, 1))
    part(p, "Secondary", v((10.6, -13.4), (12.4, -8.0), (11.8, -1.6), (6.6, 4.6)), [(1.8, 1.2), (3.2, 2.2), (2.7, 2.0), (0.2, 0.25)], KEEL, (1, 0, 0.3))


def spiral(p, grade):
    """A shell that turns around the light one and a half times on its way down."""
    hooked_shin(p, 2.4, 2.0)
    core(p, grade, 1.5, 0.5)
    count, line, wide = 13, [], []
    for i in range(count):
        t = i / (count - 1)
        angle = 0.4 + t * math.tau * 1.45
        r = 5.1 - 2.2 * t
        line.append(on_shin((-3.4 + t * 25.0, 0.8 + math.cos(angle) * r), y=math.sin(angle) * r)[0])
        wide.append(0.3 + 3.0 * math.sin(math.pi * min(max(t * 0.94 + 0.03, 0), 1)) ** 0.6)
    for i in range(count - 1):
        q, u = line[i], line[i + 1]
        t = (i + 0.5) / (count - 1)
        middle = on_shin((-3.4 + t * 25.0, 0.8))[0]
        out = ((q + u) / 2 - middle).normalized()
        shell(p, "Primary", [q, (q + u) / 2 + out * 0.3, u], [(wide[i], 0.7), ((wide[i] + wide[i + 1]) / 2, 0.8), (wide[i + 1], 0.7)], out, side=WAY, section=SQUARE)
        if i % 4 == 2:
            pin(p, middle, (q + u) / 2, 0.55)


# The thighs of the arched legs. The knee is 19.7 from the hip, and a blade can go 5 further.


def over(*points, y=0.0):
    return [q + SIDE * y for q in s.on_arch(*points)]


def flanks(p, channel, points, sizes, y, section=SECTION, out=CROWN):
    """The same shell on both sides of the thigh. `y` is how far it is from the middle at each point."""
    for k in (1, -1):
        shell(p, channel, [q + SIDE * k * w for q, w in zip(over(*points), y)], sizes, out, section=section)


def saddle(p, t, h, half=2.4, w=1.0):
    """A black bracket that carries what sits over the bone."""
    a, b = over((t, 0), (t, h))
    p.loft("Hardware", along(a, b, SIDE), [[(x, y, z) for x, y in box(-w, -half, w, half, 0.4)] for z in (0, h)])


def pipework(p, grade):
    """Two pipes from different machines, side by side, one longer than the other."""
    s.high_bone(p)
    for y, end, r, c in ((-1.9, 24.4, 1.9, "Primary"), (2.1, 18.0, 1.6, "Secondary")):
        line = over((1.8, 1.2), (9, 3.2), (end - 5, 3.2), (end, 0.6), y=y)
        p.horn(c, line, [r * 0.9, r, r, r * 0.9], 18)
        for a, b in ((line[0], line[1]), (line[3], line[2])):
            d = (b - a).normalized()
            p.turned("Accent", a - d * 0.2, a + d * 1.4, [(0, r), (0.2, r + 0.5), (0.8, r + 0.5), (1, r)], 22)
    for t in (5.0, 14.0):
        saddle(p, t, 3.0, 4.0, 0.8)


def jib(p, grade):
    """A crane's jib: two beams with a zigzag of struts between them."""
    s.high_bone(p, False)
    for k in (1, -1):
        part(p, "Primary", over((3.0, 4.6), (9, 5.6), (18.6, 3.0), y=k * 2.0), [(0.8, 0.8), (0.9, 0.9), (0.8, 0.8)], SQUARE, CROWN)
        part(p, "Primary", over((0.4, 0.6), (9, 0.8), (18.6, 0.8), y=k * 2.4), [(0.8, 0.9), (0.9, 1.0), (0.8, 0.9)], SQUARE, CROWN)
        up = [(3.2, 4.6), (6.6, 5.7), (11.8, 5.1), (16.6, 3.6)]
        low = [(4.0, 0.8), (9.2, 0.8), (14.4, 0.8)]
        for i, q in enumerate(low):
            for u in (up[i], up[i + 1]):
                pin(p, over(q, y=k * 2.3)[0], over(u, y=k * 2.0)[0], 0.5)
    for t, h in ((3.2, 4.6), (16.6, 3.6)):
        pin(p, over((t, h), y=-2.4)[0], over((t, h), y=2.4)[0], 0.9)
    part(p, "Accent", over((17.6, 2.4), (20.4, 2.6), (23.0, 0.6)), [(3.0, 1.2), (3.2, 1.6), (2.4, 1.0)], SQUARE, CROWN)


def awning(p, grade):
    """Corrugated sheet: five ridges side by side that hang over the knee."""
    s.high_bone(p)
    for i in range(5):
        y = (i - 2) * 2.1
        end = (22.6, 24.4, 23.2, 25.0, 22.0)[i]
        part(p, "Secondary" if i % 2 else "Primary", over((1.0, 3.0), (9, 4.4), (17, 4.0), (end, 0.6), y=y), [(1.15, 0.6), (1.2, 0.8), (1.2, 0.8), (1.1, 0.5)], KEEL, CROWN)
    for t in (4.0, 15.0):
        saddle(p, t, 3.6, 4.6, 0.7)


def club(p, grade):
    """One smooth tapered pole that points past the knee."""
    s.high_bone(p)
    a, b = over((1.8, 2.0), (25.6, 2.2))
    p.turned("Primary", a, b, [(0, 1.9), (0.03, 2.4), (0.3, 2.5), (0.7, 1.9), (0.97, 1.1), (1, 0.7)], 28)
    for t, r in ((0.12, 2.5), (0.5, 2.3), (0.72, 1.9)):
        p.turned("Accent" if t == 0.5 else "Secondary", a.lerp(b, t), a.lerp(b, t + 0.07), [(0, r), (0.2, r + 0.35), (0.8, r + 0.35), (1, r - 0.05)], 26)
    for t in (4.0, 15.0):
        saddle(p, t, 2.2, 1.6, 0.8)


def chain(p, grade):
    """Eight short tiles along the arch and over the knee."""
    s.high_bone(p)
    path = over((0.4, 1.2), (3.6, 2.6), (7.0, 3.4), (10.4, 3.8), (13.8, 3.9), (17.2, 3.5), (20.4, 2.2), (22.8, 0.0), (24.2, -2.8))
    part(p, "Hardware", [path[i] for i in (0, 2, 4, 6, 8)], [(1.5, 0.7)] * 5, SQUARE, CROWN)
    for i in range(8):
        a, b = path[i], path[i + 1]
        d = b - a
        out = Vector((-d.z, 0, d.x)).normalized()
        part(p, "Secondary" if i % 4 == 3 else "Primary", [a.lerp(b, 0.06) + out * 0.3, a.lerp(b, 0.5) + out * 0.6, a.lerp(b, 0.92) + out * 0.3], [(3.0, 1.1), (3.4, 1.4), (3.0, 1.1)], SQUARE, out)
    for t in (5.0, 14.0):
        saddle(p, t, 3.4, 1.4, 0.8)


def rollers(p, grade):
    """Three heavy rollers across the thigh, each one bigger, in a square frame."""
    s.high_bone(p)
    for t, r in ((3.6, 2.6), (10.0, 3.1), (17.0, 3.6)):
        q = over((t, 2.6))[0]
        p.turned("Primary", q - SIDE * 3.6, q + SIDE * 3.6, [(0, r - 0.5), (0.06, r), (0.3, r), (0.34, r - 0.3), (0.66, r - 0.3), (0.7, r), (0.94, r), (1, r - 0.5)], 32)
        p.turned("Accent", q - SIDE * 4.6, q + SIDE * 4.6, [(0, r * 0.3), (0.04, r * 0.4), (0.96, r * 0.4), (1, r * 0.3)], 20)
    flanks(p, "Secondary", ((1.0, 1.6), (10, 2.6), (19.6, 2.4)), [(0.5, 0.9), (0.5, 1.1), (0.5, 0.9)], (4.2, 4.2, 4.2), SQUARE)


def mane(p, grade):
    """A ridge with four pairs of long tufts that lie back over the hip."""
    s.high_bone(p)
    main(p, grade, over((1.6, 0.8), (9, 1.6), (17, 1.8), (22.6, 0.0)), [(1.4, 1.1), (1.9, 1.7), (1.8, 1.6), (0.9, 0.8)], KEEL, CROWN, 0.6)
    for i in range(4):
        t = 8.0 + i * 4.2
        flanks(p, "Secondary" if i % 2 else "Accent", ((t, 1.0), (t - 2.6, 3.4), (t - 5.8 - i * 0.6, 5.4 + i * 0.5)), [(0.9, 1.4), (0.8, 1.2), (0.12, 0.2)], (1.4, 2.4, 3.4 - i * 0.2), KEEL)


def terraces(p, grade):
    """Four square blocks, each one higher than the last, up to the knee."""
    s.high_bone(p)
    a, m, b = over((1.0, 0.8), (10, 1.2), (21.0, 1.0))
    part(p, glow(grade), [a, m, b], [(1.7, 1.3), (2.2, 1.8), (2.4, 2.0)], SQUARE, CROWN)
    for i in range(4):
        t, k = 1.0 + i * 5.2, 2.5 + i * 0.6
        part(p, "Secondary" if i % 2 else "Primary", over((t, 0.6 + i * 0.35), (t + 2.3, 1.0 + i * 0.35), (t + 4.6, 0.6 + i * 0.35)), [(k, k * 0.8), (k + 0.4, k * 0.95), (k, k * 0.8)], SQUARE, CROWN)


def flames(p, grade):
    """Three tongues that lick along the thigh and curl up at the end."""
    s.high_bone(p)
    core_line = over((1.0, 0.8), (9, 1.4), (18, 0.8))
    part(p, glow(grade), core_line, [(1.2, 1.0), (1.8, 1.5), (1.2, 1.0)], SQUARE, CROWN)
    for t, long, y, c in ((0.6, 15.0, 0.0, "Primary"), (6.4, 14.0, 1.7, "Secondary"), (9.4, 13.0, -1.5, "Primary")):
        line = over((t, 0.8), (t + long * 0.34, 3.4), (t + long * 0.68, 2.8), (t + long, 4.8), y=y)
        part(p, c, line, [(1.0, 0.9), (2.6, 1.9), (1.8, 1.5), (0.12, 0.2)], KEEL, CROWN)


def ribs(p, grade):
    """Six bent ribs around the light, from a spine on top."""
    s.high_bone(p, False)
    p.horn(glow(grade), over((1.6, 0.6), (10, 0.9), (18.4, 0.6)), [1.2, 1.8, 1.2], 12)
    part(p, "Secondary", over((0.4, 2.8), (9, 4.6), (17, 4.4), (24.4, 1.4)), [(0.8, 0.7), (1.2, 1.1), (1.1, 1.0), (0.2, 0.25)], KEEL, CROWN)
    for i in range(6):
        t, k = 2.6 + i * 3.0, (0.8, 0.95, 1.0, 1.0, 0.9, 0.78)[i]
        for y in (1, -1):
            line = [over((t, 3.8 * min(k + 0.1, 1)), y=y * 0.6)[0], over((t + 0.4, 2.8), y=y * 3.5 * k)[0], over((t + 1.0, -0.6), y=y * 3.7 * k)[0], over((t + 1.8, -3.0 * k), y=y * 1.5)[0]]
            shell(p, "Primary", line, [(0.9, 0.7), (1.0, 0.8), (0.9, 0.7), (0.2, 0.25)], SIDE * y, side=s.CLIMB)


def mantle(p, grade):
    """One very broad leaf that falls down on both sides of the bone."""
    s.high_bone(p)
    main(p, grade, over((0.8, 1.6), (8, 3.2), (16, 3.4), (25.2, -0.6)), [(1.4, 1.0), (3.4, 1.8), (3.2, 1.7), (0.3, 0.3)], out=CROWN, lift=0.5)
    flanks(p, "Secondary", ((1.6, 0.6), (8.4, 0.9), (15.4, 0.4), (21.6, -3.4)), [(0.5, 0.8), (0.7, 2.5), (0.7, 2.3), (0.15, 0.25)], (2.0, 4.0, 4.1, 3.2))


def hourglass(p, grade):
    """Two long cones that nearly meet in the middle, where the light shows."""
    s.high_bone(p)
    p.horn(glow(grade), over((2.0, 1.6), (10.6, 1.8), (19.4, 1.6)), [1.6, 0.9, 1.6], 12)
    for turn in (0, 1, -1):
        out = (CROWN * math.cos(turn * 2.0) + SIDE * math.sin(turn * 2.0)).normalized()
        base = out * 0.9 + CROWN * 1.6
        for ends in ((2.2, 4.6, 10.2), (23.6, 17.0, 11.4)):
            line = [HIP + s.CLIMB * t + base + out * w for t, w in zip(ends, (1.6, 1.5, 0.0))]
            shell(p, "Primary" if turn == 0 else "Secondary", line, [(1.5, 0.7), (2.5, 1.4), (0.2, 0.25)], out, side=s.CLIMB.cross(out), section=KEEL)


def cage(p, grade):
    """Four bent bars held by three square clamps, and a loose hose."""
    s.high_bone(p, False)
    for y, h in ((2.4, 3.8), (-2.4, 3.8), (2.6, 0.2), (-2.6, 0.2)):
        p.horn("Primary" if h > 1 else "Secondary", over((0.8, h * 0.6), (9, h), (17.6, h * 0.9), (22.0 if h > 1 else 18.6, h * 0.2), y=y), [0.75, 0.85, 0.85, 0.7], 12)
    for t in (2.6, 9.6, 16.8):
        a, b = over((t, 1.7), (t + 1.5, 1.7))
        p.loft("Accent", along(a, b, SIDE), [[(x, y, z) for x, y in box(-3.0, -3.6, 3.0, 3.6, 0.7)] for z in (0, 1.5)])
    p.hose(over((1.0, -1.6), (7, 1.6), (12, 3.0), (18, -1.2)), 0.6)


def boom(p, grade):
    """An excavator's boom: a deep plate over the hip that bends and thins out toward the knee."""
    s.high_bone(p, False)
    main(p, grade, over((0.6, 1.4), (7.0, 4.6), (13.0, 3.2), (19.8, 0.6)), [(2.0, 1.8), (2.4, 3.4), (2.2, 2.4), (1.9, 1.6)], SQUARE, CROWN, 0.6)
    for k in (1, -1):
        p.piston(over((1.6, -1.6), y=k * 2.7)[0], over((11.4, 2.6), y=k * 2.7)[0], 0.75)
        pin(p, over((11.4, 2.6), y=0)[0], over((11.4, 2.6), y=k * 3.4)[0], 0.9)
        pin(p, over((1.6, -1.6), y=0)[0], over((1.6, -1.6), y=k * 3.4)[0], 0.8)
    part(p, "Accent", over((18.4, 1.6), (21.4, 1.6), (23.8, -0.6)), [(2.6, 1.1), (2.8, 1.4), (2.2, 0.9)], SQUARE, CROWN)


def lamp(p, grade):
    """A thin round pole that carries one wide, flat bowl over the knee."""
    s.high_bone(p)
    p.horn("Primary", over((0.6, 1.4), (8, 3.6), (17.6, 4.4)), [1.5, 1.5, 1.3], 18)
    a, b = over((18.2, 5.2), (19.6, 1.2))
    p.turned("Primary", a, b, [(0, 1.2), (0.05, 2.0), (0.3, 3.8), (0.6, 4.9), (0.85, 5.3), (0.92, 5.3), (1, 4.9), (1, 4.0), (0.8, 3.6)], 36)
    p.turned("Accent", a.lerp(b, 0.7), a.lerp(b, 0.82), [(0, 5.0), (0.2, 5.4), (0.8, 5.5), (1, 5.2)], 36)
    p.turned("Hardware", a.lerp(b, 0.6), a.lerp(b, 1.05), [(0, 3.0), (0.8, 3.0), (1, 2.4)], 24)
    for t in (3.6, 11.0):
        p.turned("Secondary", *over((t, 2.6 + t * 0.09), (t + 1.8, 2.9 + t * 0.09)), [(0, 1.6), (0.2, 2.0), (0.8, 2.0), (1, 1.6)], 22)
        saddle(p, t + 0.9, 2.6, 1.3, 0.6)


def phalanx(p, grade):
    """Two flat shields that lock together at a kink in the middle."""
    s.high_bone(p)
    part(p, "Primary", over((0.4, 1.2), (5.6, 4.0), (11.4, 6.0)), [(3.2, 0.8), (4.8, 1.1), (5.0, 0.8)], SQUARE, CROWN)
    part(p, "Primary", over((9.6, 4.0), (16.6, 3.4), (24.8, -1.6)), [(4.4, 0.8), (4.8, 1.1), (3.0, 0.7)], SQUARE, CROWN)
    part(p, "Accent", over((13.0, 4.8), (16.6, 4.5), (20.0, 2.8)), [(1.0, 0.4), (1.2, 0.5), (0.9, 0.4)], SQUARE, CROWN)
    for t, h in ((4.6, 3.4), (10.6, 4.4), (16.4, 3.2)):
        saddle(p, t, h, 2.0, 0.8)


def crate(p, grade):
    """A square ammunition box strapped on a bare thigh."""
    s.high_bone(p)
    for i, (a, b) in enumerate(((3.6, 9.0), (9.5, 14.9))):
        part(p, "Secondary" if i else "Primary", over((a, 2.6), ((a + b) / 2, 2.8), (b, 2.6)), [(3.8, 2.8), (4.0, 3.0), (3.8, 2.8)], SQUARE, CROWN)
    for t in (5.4, 12.0):
        saddle(p, t + 0.6, 2.2, 2.0, 1.2)
        part(p, "Accent", over((t, 2.6), (t + 0.6, 2.7), (t + 1.2, 2.6)), [(4.3, 3.3)] * 3, SQUARE, CROWN)
    part(p, "Primary", over((16.2, 1.2), (20.0, 2.2), (24.0, -0.8)), [(2.2, 1.2), (2.8, 1.7), (1.8, 0.9)], SQUARE, CROWN)


def ibeam(p, grade):
    """A steel beam: a wide top, a wide bottom, and a thin web with holes for the pins."""
    s.high_bone(p, False)
    part(p, "Primary", over((4.6, 5.4), (12, 5.6), (21.0, 5.4)), [(3.6, 0.7)] * 3, SQUARE, CROWN)
    part(p, "Primary", over((0.2, 0.4), (10, 0.4), (18.0, 0.4)), [(3.6, 0.9)] * 3, SQUARE, CROWN)
    part(p, "Secondary", over((2.6, 2.8), (10, 3.0), (20.0, 2.9)), [(1.1, 2.6)] * 3, SQUARE, CROWN)
    for t in (3.0, 9.0, 15.0):
        a = over((t, 3.0))[0]
        p.turned("Accent", a - SIDE * 2.2, a + SIDE * 2.2, [(0, 1.0), (0.06, 1.4), (0.94, 1.4), (1, 1.0)], 22)
    for k in (1, -1):
        for t in (6.0, 12.0, 18.0):
            pin(p, over((t, 0.6), y=k * 2.4)[0], over((t, 5.3), y=k * 2.4)[0], 0.6)


def tusks(p, grade):
    """Two long tusks that grow from the hip and pass the knee on both sides."""
    s.high_bone(p)
    part(p, "Secondary", over((0.8, 1.4), (4.6, 3.0), (11.0, 1.4)), [(2.6, 1.6), (3.6, 2.7), (1.6, 1.2)], out=CROWN)
    for k in (1, -1):
        line = [q + SIDE * k * y for q, y in zip(over((3.0, -0.4), (11.0, -2.0), (19.6, 0.0), (24.8, 3.8)), (2.8, 3.9, 3.9, 2.8))]
        main(p, grade, line, [(1.7, 1.7), (1.6, 1.6), (1.2, 1.2), (0.12, 0.2)], out=CROWN, lift=0.4)
    for t in (7.0, 15.0):
        a, b = over((t, -1.0), y=-4.2)[0], over((t, -1.0), y=4.2)[0]
        pin(p, a, b, 0.8)


def crater(p, grade):
    """A mountain over the knee, with light in its open top."""
    s.high_bone(p)
    part(p, "Secondary", over((0.6, 0.8), (6, 2.0), (12.4, 1.6)), [(2.4, 1.7), (3.4, 2.7), (3.0, 2.2)], KEEL, CROWN)
    a, b = over((17.0, -0.6), (17.4, 8.0))
    p.turned("Primary", a, b, [(0, 5.0), (0.06, 5.6), (0.3, 4.9), (0.62, 3.5), (0.9, 2.7), (1, 2.6), (1, 1.9), (0.8, 1.7)], 9)
    p.turned(glow(grade), a.lerp(b, 0.6), a.lerp(b, 0.93), [(0, 1.9), (1, 1.9)], 16)
    for i in range(4):
        angle = i * math.tau / 4 + 0.5
        o = s.CLIMB * math.cos(angle) + SIDE * math.sin(angle)
        line = [a.lerp(b, t) + o * w for t, w in ((0.1, 5.3), (0.45, 4.2), (0.82, 2.7))]
        shell(p, "Accent", line, [(1.0, 0.7), (0.9, 0.6), (0.3, 0.3)], o, side=CROWN.cross(o), section=KEEL)


def whirl(p, grade):
    """A shell that winds twice around the thigh, wide at the hip and thin at the knee."""
    s.high_bone(p, False)
    p.horn(glow(grade), over((1.0, 0.6), (9, 0.8), (18.4, 0.6)), [1.6, 1.7, 1.1], 12)
    count = 17
    line, wide = [], []
    for i in range(count):
        t = i / (count - 1)
        angle = -0.6 + t * math.tau * 2
        r = 3.9 - 1.5 * t
        line.append(over((2.4 + t * 19.7, 0.8 + math.cos(angle) * r), y=math.sin(angle) * r)[0])
        wide.append(0.3 + 2.0 * math.sin(math.pi * (t * 0.94 + 0.03)) ** 0.6)
    for i in range(count - 1):
        q, u = line[i], line[i + 1]
        middle = over((2.4 + (i + 0.5) / (count - 1) * 19.7, 0.8))[0]
        out = ((q + u) / 2 - middle).normalized()
        shell(p, "Secondary" if i > 10 else "Primary", [q, (q + u) / 2 + out * 0.3, u], [(wide[i], 0.6), ((wide[i] + wide[i + 1]) / 2, 0.7), (wide[i + 1], 0.6)], out, side=s.CLIMB, section=SQUARE)
        if i % 4 == 2:
            pin(p, middle, (q + u) / 2, 0.55)


def crystals(p, grade):
    """A row of tall crystals that lean toward the knee, the tallest in the middle."""
    s.high_bone(p)
    part(p, glow(grade), over((1.0, 0.8), (9, 1.2), (19.0, 0.8)), [(1.4, 1.0), (1.9, 1.5), (1.4, 1.0)], SQUARE, CROWN)
    for t, long, y, k, c in ((1.4, 8.0, 0.9, 0.9, "Secondary"), (4.6, 11.0, -1.3, 1.1, "Primary"), (7.6, 12.4, 1.1, 1.25, "Primary"), (11.6, 10.6, -1.1, 1.1, "Primary"), (14.6, 9.4, 1.0, 0.95, "Secondary")):
        way = (s.CLIMB * 0.82 + CROWN * 0.57 + SIDE * y * 0.12).normalized()
        a = over((t, 0.4), y=y)[0]
        long = min(long, (19.6 - a.z) / way.z)
        part(p, c, [a, a + way * long * 0.5 + CROWN * 0.6, a + way * long], [(1.5 * k, 1.3 * k), (1.8 * k, 1.6 * k), (0.12, 0.2)], KEEL, CROWN)


def angel(p, grade):
    """A slim ridge, and on both sides three feathers that open toward the knee."""
    s.high_bone(p)
    main(p, grade, over((0.8, 1.0), (9, 2.6), (17, 3.0), (25.6, 1.4)), [(1.0, 0.9), (1.7, 1.6), (1.6, 1.5), (0.15, 0.2)], KEEL, CROWN, 0.6)
    for i, (t, long, y, h) in enumerate(((1.6, 19.0, 5.6, 3.6), (3.6, 14.4, 5.5, 0.2), (5.0, 10.0, 4.8, -2.6))):
        flanks(p, "Secondary", ((t, 1.4 - i * 0.6), (t + long * 0.45, 2.0 - i * 1.0), (t + long, h)), [(0.6, 1.0), (0.7, 1.6), (0.12, 0.2)], (1.5, 1.5 + y * 0.42, y))
    q = over((7.0, 0.6))[0]
    pin(p, q - SIDE * 3.6, q + SIDE * 3.6, 0.8)


def shards(p, grade):
    """The arch has burst into five pieces that hang further apart toward the knee."""
    s.high_bone(p)
    p.horn(glow(grade), over((1.0, 0.8), (10, 1.4), (19.4, 0.6)), [1.2, 1.9, 1.2], 10)
    for t, h, y, turn, r, c in ((2.4, 1.6, 0.0, 0.0, 2.7, "Primary"), (7.4, 2.6, 1.0, 0.35, 2.9, "Secondary"), (12.2, 3.4, -1.2, -0.4, 3.0, "Primary"), (17.6, 4.0, 1.4, 0.5, 3.0, "Primary"), (22.6, 2.0, -0.6, -0.2, 2.6, "Secondary")):
        out = (CROWN + SIDE * turn).normalized()
        way = (s.CLIMB + SIDE * turn * 0.4).normalized()
        q = over((t, h), y=y)[0]
        part(p, c, [q - way * r + out * 0.2, q + out * 0.7, q + way * r * 1.1 - out * 0.8], [(r * 0.5, 0.6), (r * 0.95, 1.5), (0.3, 0.4)], KEEL, out)
        pin(p, over((min(t, 19.0), 0.4))[0], q, 0.7)


# New blades for the arched legs, from the knee to the ankle. The ankle is 22.3 from the knee.


def below(*points, y=0.0):
    d = (s.HIGH_ANKLE - s.HIGH_KNEE).normalized()
    n = Vector((-d.z, 0, d.x))
    return [s.HIGH_KNEE + d * t + n * h + SIDE * y for t, h in points]


def half(p, grade):
    """A plate that covers only the lower half."""
    s.high_shin(p)
    main(p, grade, below((8.6, 1.2), (13, 2.4), (17.6, 2.4), (21.4, 1.4)), [(1.8, 1.0), (2.9, 1.9), (2.7, 1.9), (1.8, 1.4)], out=s.LOW, lift=0.8)
    part(p, "Secondary", below((-1.0, 2.4), (2.0, 2.9), (5.4, 1.6)), [(1.8, 0.8), (2.4, 1.2), (1.6, 0.8)], SQUARE, s.LOW)


def poles(p, grade):
    """Two round poles with a square clamp."""
    s.high_shin(p, 2.0, 3.0, False)
    for k in (1, -1):
        a, b = below((1.4, 1.2), (21.6, 1.2), y=k * 1.9)
        p.turned("Primary", a, b, [(0, 1.0), (0.04, 1.35), (0.6, 1.35), (0.62, 1.05), (1, 0.95)], 20)
    for t in (5.0, 14.6):
        a, b = below((t, 1.0), (t + 1.6, 1.0))
        p.loft("Accent", along(a, b, SIDE), [[(x, y, z) for x, y in box(-1.8, -3.5, 1.8, 3.5, 0.5)] for z in (0, 1.6)])


def scales(p, grade):
    """Four short plates down the front, each one over the next."""
    s.high_shin(p)
    for i in range(4):
        t, k = 2.0 + i * 4.8, (1.0, 0.96, 0.88, 0.78)[i]
        part(p, "Secondary" if i == 3 else "Primary", below((t, 1.4), (t + 2.6, 2.0), (t + 5.2, 2.5)), [(2.4 * k, 1.1), (2.8 * k, 1.4), (3.0 * k, 1.0)], SQUARE, s.LOW)


def talon(p, grade):
    """A thin shin with a spur that stands out behind it."""
    s.high_shin(p, 2.0, 2.8)
    main(p, grade, below((1.6, 2.2), (9, 2.6), (15, 1.8), (21.6, 0.8)), [(1.4, 1.2), (2.2, 1.9), (1.8, 1.6), (1.0, 1.0)], KEEL, s.LOW, 0.7)
    part(p, "Accent", below((13.0, -0.6), (10.0, -3.0), (5.0, -5.4)), [(1.4, 1.3), (1.1, 1.1), (0.12, 0.2)], KEEL, -s.LOW)


def pylon(p, grade):
    """A post in three square steps, wider toward the ground."""
    s.high_shin(p, 2.4, 3.4)
    part(p, glow(grade), below((1.4, 0.8), (11, 1.0), (21.4, 0.8)), [(1.5, 1.2), (1.8, 1.5), (2.2, 1.7)], SQUARE, s.LOW)
    for i, (a, b) in enumerate(((1.6, 7.6), (8.4, 14.4), (15.2, 21.6))):
        k = 2.5 + i * 0.65
        part(p, "Secondary" if i == 1 else "Primary", below((a, 0.8), ((a + b) / 2, 1.0), (b, 0.8)), [(k, k * 0.8), (k + 0.3, k * 0.9), (k + 0.2, k * 0.8)], SQUARE, s.LOW)


def stem(p, grade):
    """A long drop: a hair at the knee, full at the ankle."""
    s.high_shin(p, 1.8, 2.5)
    main(p, grade, below((-3.4, 4.4), (5, 2.4), (13.6, 2.4), (21.8, 1.0)), [(0.15, 0.2), (1.1, 1.1), (2.7, 2.3), (1.5, 1.5)], out=s.LOW, lift=0.6)


def jack(p, grade):
    """One huge hydraulic cylinder instead of a plate."""
    s.high_shin(p, 2.3, 3.2, False)
    a, b = below((1.0, 1.4), (21.8, 1.2))
    p.turned("Primary", a, a.lerp(b, 0.56), [(0, 2.0), (0.05, 2.7), (0.86, 2.7), (0.88, 3.1), (0.98, 3.1), (1, 2.5)], 28)
    p.turned("Hardware", a.lerp(b, 0.5), b, [(0, 1.6), (0.8, 1.6), (0.82, 2.2), (1, 2.0)], 24)
    p.turned("Accent", a.lerp(b, 0.12), a.lerp(b, 0.19), [(0, 2.7), (0.2, 3.0), (0.8, 3.0), (1, 2.7)], 28)


# Thigh, blade and point of the second and the third design, from Junk to Forbidden.
HIGH = {
    2: [
        (pipework, half, s.stake),
        (jib, s.stilt, s.chisel),
        (awning, poles, s.needle),
        (club, s.greave, s.claw),
        (chain, scales, s.fork),
        (rollers, jack, s.chisel),
        (mane, talon, s.needle),
        (terraces, pylon, s.chisel),
        (flames, s.sickle, s.needle),
        (ribs, s.scythe, s.fork),
        (mantle, stem, s.needle),
        (hourglass, talon, s.claw),
    ],
    3: [
        (cage, scales, s.fork),
        (boom, jack, s.claw),
        (lamp, s.stilt, s.stake),
        (phalanx, half, s.chisel),
        (crate, s.fins, s.stake),
        (ibeam, pylon, s.stake),
        (tusks, s.greave, s.stake),
        (crater, s.scythe, s.chisel),
        (whirl, stem, s.claw),
        (crystals, s.sting, s.needle),
        (angel, s.veil, s.fork),
        (shards, s.sickle, s.needle),
    ],
}


def high(name, grade, design):
    return s._leg(name, grade, 0.12, HIGH[design][grade - 1], s.HIGH_ANKLE, Vector((14.2, 0, -19.88)), 0.86)


# The same for the hooked legs.
HOOKED = {
    2: [
        (s.boxed, pipes, s.stake),
        (s.slabs, mast, s.chisel),
        (s.scaled, steps, s.fork),
        (drum, baton, s.needle),
        (s.boxed, links, s.claw),
        (drum, barrels, s.stake),
        (shoulder, fang, s.claw),
        (drum, cloud, s.stake),
        (swept, crests, s.claw),
        (s.slim, icicles, s.needle),
        (swept, gate, s.needle),
        (shoulder, jaws, s.fork),
    ],
    3: [
        (shoulder, patched, s.fork),
        (s.ram, bucket, s.stake),
        (s.slim, wheel, s.needle),
        (shoulder, visor, s.chisel),
        (s.slim, bayonet, s.needle),
        (s.slabs, trebuchet, s.chisel),
        (swept, wing, s.needle),
        (s.boxed, wall, s.chisel),
        (shoulder, fault, s.stake),
        (s.scaled, rocks, s.stake),
        (s.arched, rays, s.fork),
        (s.slim, spiral, s.claw),
    ],
}


def hooked(name, grade, design):
    return s._leg(name, grade, 0.14, HOOKED[design][grade - 1], HOOKED_ANKLE, Vector((13.9, 0, -19.88)), 1.0)
