"""The second and third design of the quadruped leg in every rarity. Justin asked for several designs per rarity on 2026-12-22.

They have the joints and the pointed feet of kit/quadleg.py. Every leg has a shin of its own, because that is by far the biggest piece.
The thigh may come from the first twelve."""

import math

from mathutils import Vector

from kit import quadleg as q
from kit import spiderleg
from kit.kit import along, box
from kit.quadleg import ANKLE, KNEE, RISE, SIDE, bone, core, cuff, knee, on_thigh, part, pin, stay
from kit.shell import KEEL, SECTION, SQUARE, plating, shell

WAY = (ANKLE - KNEE).normalized()
FRONT = Vector((-WAY.z, 0, WAY.x))


def on(*points, y=0.0):
    """Points along the shin: how far below the knee, and how far in front of the bone. The ankle is 36 from the knee."""
    return [KNEE + WAY * t + FRONT * h + SIDE * y for t, h in points]


def light(p, grade, w=3.0, h=3.0, start=-4.0, end=33.0):
    """The bright core, or the bare machinery, that shows between the shells."""
    line = on((start, 2.4), ((start + end) / 2, 2.8), (end, 2.2))
    part(p, core(grade), line, [(w * 0.8, h * 0.8), (w, h), (w * 0.8, h * 0.8)], SQUARE, FRONT)


def bar(p, channel, a, b, w, h=None):
    """A square beam from a to b."""
    a, b = Vector(a), Vector(b)
    p.loft(channel, along(a, b, SIDE), [[(x * k, y * k, z) for x, y in box(-(h or w), -w, h or w, w, 0.3)] for z, k in ((0, 0.86), (0.4, 1), ((b - a).length - 0.4, 1), ((b - a).length, 0.86))])


def tube(p, channel, a, b, r, sides=26):
    p.turned(channel, a, b, [(0, r * 0.86), (0.03, r), (0.97, r), (1, r * 0.86)], sides)


# Thighs.


def capsule(p, grade):
    """One smooth pod with a band around it."""
    bone(p)
    a, b = on_thigh((1.6, 2.2), (21.0, 1.8))
    p.turned("Primary", a, b, [(0, 1.4), (0.05, 2.8), (0.16, 4.2), (0.4, 4.9), (0.7, 4.6), (0.9, 3.4), (0.98, 2.2), (1, 1.6)], 32)
    p.turned("Secondary", a.lerp(b, 0.3), a.lerp(b, 0.42), [(0, 4.6), (0.15, 5.3), (0.85, 5.3), (1, 4.8)], 32)


def truss(p, grade):
    """Two open side frames with a crossed brace in each."""
    bone(p)
    for s in (1, -1):
        y = SIDE * (s * 4.0)
        a, b, c, d = (x + y for x in on_thigh((2.4, 4.4), (21.0, 3.2), (2.4, -1.6), (21.0, -1.4)))
        bar(p, "Primary", a, b, 0.8, 1.1)
        bar(p, "Primary", c, d, 0.8, 1.0)
        for t in (0.02, 0.5, 0.98):
            bar(p, "Primary", a.lerp(b, t), c.lerp(d, t), 0.7, 0.9)
        bar(p, "Secondary", a.lerp(b, 0.05), c.lerp(d, 0.48), 0.45, 0.6)
        bar(p, "Secondary", a.lerp(b, 0.95), c.lerp(d, 0.52), 0.45, 0.6)
    for t, h in ((3.0, 4.4), (11.6, 3.8), (20.4, 3.2), (3.6, -1.4), (20.0, -1.2)):
        x = on_thigh((t, h))[0]
        pin(p, x - SIDE * 4.4, x + SIDE * 4.4, 0.7)


def wedge(p, grade):
    """One thick wedge, thin at the hip and high at the knee."""
    bone(p)
    part(p, "Primary", on_thigh((0.8, 0.4), (10, 1.6), (19.6, 2.4)), [(3.0, 1.6), (4.4, 4.0), (5.2, 6.4)], SQUARE, RISE)
    part(p, "Accent", on_thigh((13.0, 2.0), (15.0, 2.2)), [(5.0, 5.8), (5.4, 6.2)], SQUARE, RISE)


def finned(p, grade):
    """A slim shell with three fins that lean back toward the hip."""
    bone(p)
    part(p, "Primary", on_thigh((1.2, 1.0), (10, 1.8), (20.6, 1.0)), [(3.4, 2.4), (4.4, 3.4), (3.2, 2.6)], out=RISE)
    for i in range(3):
        a, b, c = on_thigh((7.6 + i * 5.4, 2.0), (5.0 + i * 5.4, 6.0), (1.6 + i * 5.4, 8.6))
        shell(p, "Secondary", [a, b, c], [(1.3, 2.0), (1.0, 1.5), (0.15, 0.25)], (KNEE - q.HIP).normalized() + RISE, section=KEEL)


def halves(p, grade):
    """A shell on each flank and a deep slot between them."""
    bone(p)
    for s in (1, -1):
        line = [x + SIDE * (s * 3.4) for x in on_thigh((0.4, 0.8), (7, 2.8), (14, 2.6), (21.0, 1.0))]
        part(p, "Primary" if s > 0 or grade > 2 else "Secondary", line, [(1.4, 2.4), (2.2, 4.6), (2.1, 4.2), (1.4, 2.4)], out=RISE)
    for t in (5.0, 16.0):
        x = on_thigh((t, 2.0))[0]
        pin(p, x - SIDE * 4.2, x + SIDE * 4.2, 1.0)


# Shins.


def radiator(p, grade):
    """Seven thick ribs on two pipes, like a cast radiator."""
    knee(p, 4.4)
    for y in (-4.6, 4.6):
        a, b = on((-9.6, 4.6), (30.4, 3.6), y=y)
        tube(p, "Secondary", a, b, 1.5)
    stay(p, KNEE, on((-3.0, 6.4))[0], 1.8)
    light(p, 1, 2.4, 2.2)
    for i in range(7):
        t = -8.0 + i * 5.7
        part(p, "Accent" if i == 5 else "Primary", on((t - 1.6, 5.0 - i * 0.2), (t, 5.4 - i * 0.2), (t + 1.6, 5.0 - i * 0.2)), [(6.6, 3.0), (7.4, 3.9), (6.6, 3.0)], out=FRONT)


def boiler(p, grade):
    """A fat tank over the knee. Below it the leg is bare, down to a plate from another machine."""
    knee(p, 4.6)
    a, b = on((-13.0, 6.6), (12.0, 6.0))
    p.turned("Primary", a, b, [(0, 1.8), (0.04, 4.0), (0.12, 5.8), (0.2, 6.4), (0.82, 6.4), (0.9, 5.6), (0.97, 3.6), (1, 1.6)], 34)
    for t in (0.26, 0.7):
        p.turned("Accent", a.lerp(b, t), a.lerp(b, t + 0.06), [(0, 6.4), (0.2, 6.9), (0.8, 6.9), (1, 6.4)], 34)
    stay(p, KNEE, on((0.0, 6.0))[0], 2.2)
    part(p, "Secondary", [x + SIDE * 0.8 for x in on((16.0, 3.6), (24.0, 4.2), (33.0, 3.4))], [(4.2, 2.6), (5.4, 3.4), (4.8, 3.0)], SQUARE, FRONT)
    p.hose([on((8.0, 6.0), y=-5.4)[0], on((15.0, 6.4), y=-5.6)[0], on((22.0, 3.4), y=-3.6)[0], on((28.0, 1.8), y=-1.8)[0]], 0.8)
    cuff(p, 0.95)


def shock(p, grade):
    """One huge coil spring between two cups."""
    knee(p, 4.4)
    a, b = on((-12.0, 6.6), (32.0, 3.6))
    d, side = (b - a).normalized(), SIDE
    up = d.cross(side)
    tube(p, "Hardware", a.lerp(b, 0.04), a.lerp(b, 0.96), 2.5)
    turns, n = 6.5, 78
    line = [a.lerp(b, 0.2 + 0.56 * i / n) + (side * math.cos(i / n * turns * math.tau) + up * math.sin(i / n * turns * math.tau)) * 4.9 for i in range(n + 1)]
    p.horn("Primary", line, [1.15] * (n + 1), 8)
    p.turned("Secondary", a, a.lerp(b, 0.2), [(0, 2.4), (0.08, 3.8), (0.4, 4.4), (0.5, 6.4), (0.92, 6.4), (1, 5.8)], 34)
    p.turned("Secondary", a.lerp(b, 0.75), b, [(0, 5.8), (0.08, 6.4), (0.4, 6.4), (0.52, 4.9), (0.96, 4.5), (1, 3.8)], 34)
    stay(p, KNEE, on((-4.0, 5.6))[0], 1.8)
    cuff(p)


def boom(p, grade):
    """An open square tower: four posts with braces between them."""
    knee(p, 3.6, 3.7, False)
    tops = {}
    for y in (-1, 1):
        for h in (0, 1):
            a, b = on((-13.0, 3.6 + h * 5.0), (32.4, 0.8 + h * 5.4), y=0)
            a, b = a + SIDE * y * 4.8, b + SIDE * y * 4.4
            bar(p, "Primary", a, b, 0.95)
            tops[y, h] = (a, b)
    marks = [0.02, 0.21, 0.40, 0.59, 0.78, 0.97]
    for i, t in enumerate(marks):
        for u, w in (((-1, 1), (1, 1)), ((-1, 0), (-1, 1)), ((1, 0), (1, 1)), ((-1, 0), (1, 0))):
            bar(p, "Primary", tops[u][0].lerp(tops[u][1], t), tops[w][0].lerp(tops[w][1], t), 0.75)
        if i < 5:
            t2 = marks[i + 1]
            for u, w in (((-1, 1), (1, 1)), ((-1, 0), (-1, 1)), ((1, 0), (1, 1))):
                u, w = (u, w) if i % 2 else (w, u)
                bar(p, "Primary", tops[u][0].lerp(tops[u][1], t), tops[w][0].lerp(tops[w][1], t2), 0.5)
    part(p, "Secondary", on((-14.4, 6.2), (-9.0, 6.0)), [(5.9, 4.0), (5.9, 4.0)], SQUARE, FRONT)
    part(p, "Secondary", on((25.4, 3.4), (33.6, 3.0)), [(5.7, 4.4), (5.7, 4.4)], SQUARE, FRONT)
    cuff(p, 1.05)


def dumpster(p, grade):
    """A tub: wide at the top under a thick lip, narrow at the ankle, with ribs down the front."""
    knee(p, 4.2)
    stay(p, KNEE, on((-3.0, 7.0))[0], 2.0)
    line = on((-9.6, 6.4), (2.0, 6.2), (16.0, 5.0), (33.0, 3.2))
    plating(p, grade, line, [(8.8, 6.0), (8.2, 5.6), (6.6, 4.8), (4.8, 3.8)], FRONT, 2.0, section=SQUARE)
    part(p, "Accent", on((-13.4, 6.4), (-9.0, 6.4)), [(9.8, 6.8), (9.8, 6.8)], SQUARE, FRONT)
    for y, y2 in ((4.8, 2.6), (-4.8, -2.6)):
        a, b = on((-7.0, 10.6), y=y)[0], on((30.0, 6.2), y=y2)[0]
        bar(p, "Secondary", a, b, 0.8, 1.2)
    cuff(p)


def stairs(p, grade):
    """Five square steps that climb out from the knee to the ankle, each with a lip on its edge."""
    knee(p, 4.0)
    stay(p, KNEE, on((-4.0, 4.6))[0], 2.0)
    for i in range(5):
        t, w, h = -13.6 + i * 9.4, 5.4 + i * 0.42, 2.9 + i * 0.95
        line = on((t, 4.6 - i * 0.45), (t + 9.2, 4.4 - i * 0.45))
        part(p, "Secondary" if i in (1, 3) else "Primary", line, [(w, h), (w, h)], SQUARE, FRONT)
        part(p, "Accent", on((t - 0.3, 4.9 - i * 0.4), (t + 1.9, 4.9 - i * 0.4)), [(w + 0.6, h + 0.5), (w + 0.6, h + 0.5)], SQUARE, FRONT)
    cuff(p)


def breaker(p, grade):
    """A ram for doors: a long round bar with a heavy flat head that sticks out high over the knee."""
    knee(p, 4.4)
    a, b = on((-13.6, 7.4), (17.0, 6.4))
    p.turned("Primary", a.lerp(b, 0.22), b, [(0, 4.0), (0.03, 4.6), (0.95, 4.6), (1, 3.8)], 34)
    p.turned("Secondary", a, a.lerp(b, 0.26), [(0, 5.6), (0.08, 6.6), (0.6, 6.6), (0.8, 5.4), (1, 5.0)], 34)
    for t in (0.42, 0.84):
        c, d = a.lerp(b, t), a.lerp(b, t + 0.07)
        p.turned("Accent", c, d, [(0, 4.7), (0.2, 5.2), (0.8, 5.2), (1, 4.7)], 34)
        m = c.lerp(d, 0.5)
        pin(p, m - SIDE * 7.6, m + SIDE * 7.6, 1.0)
        stay(p, KNEE + WAY * max((m - KNEE).dot(WAY), 0), m, 1.8)
    part(p, "Primary", on((15.0, 3.0), (24.0, 3.8), (33.0, 3.2)), [(3.6, 2.4), (4.6, 3.4), (4.4, 3.2)], SQUARE, FRONT)
    cuff(p)


def picket(p, grade):
    """Four broad boards across two rails, with open gaps between them."""
    knee(p, 4.2)
    for y in (-3.4, 3.4):
        a, b = on((-11.0, 4.4), (33.0, 2.6), y=y)
        bar(p, "Hardware", a, b, 1.1, 1.3)
    stay(p, KNEE, on((-8.4, 5.4))[0], 1.6)
    for t in (0.0, 12.0, 26.0):
        x = on((t, 3.8))[0]
        stay(p, KNEE + WAY * t, x, 1.6)
        pin(p, x - SIDE * 3.4, x + SIDE * 3.4, 1.1)
    for i in range(4):
        t, w = -12.6 + i * 11.6, (8.2, 9.6, 9.0, 7.2)[i]
        part(p, "Secondary" if i == 1 else "Primary", on((t, 6.6 - i * 0.6), (t + 4.0, 7.0 - i * 0.6), (t + 8.4, 6.6 - i * 0.6)), [(w * 0.94, 2.0), (w, 2.4), (w * 0.94, 2.0)], SQUARE, FRONT)
    cuff(p)


def bricks(p, grade):
    """Two columns of thick square bricks on a sloped plate, like the add-on armor of a tank."""
    knee(p, 4.2)
    stay(p, KNEE, on((-3.0, 5.0))[0], 2.0)
    part(p, "Hardware", on((-12.0, 4.4), (10.0, 4.2), (33.0, 3.0)), [(6.0, 2.6), (6.8, 3.0), (5.0, 2.8)], SQUARE, FRONT)
    for i in range(5):
        t, k = -12.8 + i * 9.2, (0.92, 1.0, 1.0, 0.92, 0.8)[i]
        for s in (1, -1):
            up = 1.6 if s > 0 else -0.6
            line = [x + SIDE * s * 3.9 * k for x in on((t + up, 7.4 - i * 0.5), (t + up + 7.6, 7.2 - i * 0.5))]
            c = "Secondary" if (i, s) in ((1, 1), (3, -1)) else "Primary"
            part(p, c, line, [(3.5 * k, 3.2), (3.5 * k, 3.2)], SQUARE, (FRONT + SIDE * s * 0.12).normalized())
    cuff(p)


def hull(p, grade):
    """The bow of a boat: a deep sharp keel, with a rail along each side."""
    knee(p, 4.4)
    stay(p, KNEE, on((-2.0, 6.6))[0], 2.0)
    plating(p, grade, on((-14.0, 9.4), (-3.0, 5.6), (13.0, 4.4), (33.4, 3.0)), [(2.2, 1.2), (7.6, 7.4), (7.8, 8.0), (4.4, 4.0)], FRONT, 2.0, section=KEEL)
    for s in (1, -1):
        line = [x + SIDE * s * y for x, y in zip(on((-9.6, 6.6), (-1.0, 4.8), (13.0, 3.8), (28.0, 2.6)), (4.8, 7.6, 7.8, 5.4))]
        shell(p, "Secondary", line, [(1.2, 0.8), (1.6, 1.2), (1.6, 1.2), (1.0, 0.7)], SIDE * s, side=FRONT, section=SQUARE)
    cuff(p)


def portcullis(p, grade):
    """Five long bars with sharp ends behind three heavy crossbeams."""
    knee(p, 3.4, 3.7, False)
    for y in (-7.0, -3.5, 0, 3.5, 7.0):
        a, b = on((-10.0, 4.4), (29.0 - abs(y) * 0.6, 3.4), y=y)
        p.turned("Hardware", a, b, [(0, 1.1), (0.02, 1.4), (0.86, 1.4), (0.88, 1.8), (0.91, 1.8), (1, 0.15)], 16)
    part(p, "Primary", on((-13.6, 4.8), (-6.4, 4.6)), [(9.2, 4.0), (9.2, 4.0)], SQUARE, FRONT)
    for t, c in ((3.0, "Primary"), (13.4, "Secondary")):
        part(p, c, on((t, 4.4), (t + 3.8, 4.3)), [(8.8, 2.8), (8.8, 2.8)], SQUARE, FRONT)
    part(p, "Primary", on((24.0, 3.2), (33.4, 2.8)), [(5.2, 4.4), (4.6, 4.0)], SQUARE, FRONT)
    for t in (0.0, 5.0, 15.2):
        stay(p, KNEE + WAY * t, on((t, 4.6))[0], 1.8)
    stay(p, KNEE, on((-8.4, 4.6))[0], 1.8)
    cuff(p, 1.1)


def forge(p, grade):
    """An enormous block on top, a narrow waist, and a broad base."""
    knee(p, 4.4)
    stay(p, KNEE, on((-2.0, 6.0))[0], 2.2)
    part(p, "Primary", on((-13.6, 6.6), (-6.0, 6.6), (5.0, 6.0)), [(8.0, 5.8), (8.8, 6.4), (7.6, 5.4)], SQUARE, FRONT)
    part(p, "Secondary", on((4.0, 5.0), (12.0, 4.0), (21.0, 4.0)), [(5.2, 4.0), (3.8, 3.0), (5.2, 4.0)], SQUARE, FRONT)
    part(p, "Primary", on((19.4, 4.2), (26.0, 4.0), (33.6, 3.6)), [(6.0, 4.4), (7.6, 5.4), (7.8, 5.6)], SQUARE, FRONT)
    part(p, "Accent", on((-4.4, 6.5), (-1.6, 6.3)), [(9.2, 6.8), (9.0, 6.6)], SQUARE, FRONT)


def stalker(p, grade):
    """Three long knives on each side that sweep up and back past the knee."""
    knee(p, 3.8, 3.4)
    plating(p, grade, on((-4.0, 6.6), (8.0, 6.2), (20.0, 4.6), (34.0, 3.0)), [(1.4, 1.4), (3.4, 3.6), (3.4, 3.6), (2.4, 2.4)], FRONT, 1.8, section=KEEL)
    for i, (t, h, long) in enumerate(((24.0, 3.4, 1.0), (14.0, 4.0, 0.92), (5.0, 4.6, 0.72))):
        for s in (1, -1):
            a = on((t, h), y=s * 2.6)[0]
            b = on((t - 15.0 * long, h + 3.2), y=s * (5.0 + i * 0.6))[0]
            c = on((t - 31.0 * long, h - 1.4), y=s * (7.6 + i * 0.8))[0]
            part(p, "Secondary" if i == 1 else "Primary", [a, b, c], [(0.9, 2.4), (1.0, 3.2), (0.15, 0.25)], KEEL, FRONT)
    cuff(p, 0.92)


def ridge(p, grade):
    """A broad back with six spines along its ridge, the longest over the knee."""
    knee(p, 4.4)
    stay(p, KNEE, on((-3.0, 6.0))[0], 2.0)
    plating(p, grade, on((-11.0, 4.0), (0.0, 5.6), (14.0, 4.6), (33.0, 3.0)), [(3.0, 2.0), (6.8, 4.8), (6.8, 4.8), (4.6, 3.6)], FRONT, 2.0)
    for i in range(6):
        t, k = -5.0 + i * 6.6, (1.02, 1.1, 1.0, 0.9, 0.76, 0.62)[i]
        a, b, c = on((t + 2.6, 7.2 - i * 0.55), (t - 1.0, 7.8 - i * 0.55 + 3.2 * k), (t - 6.4 * k, 7.6 - i * 0.5 + 6.4 * k))
        part(p, "Secondary", [a, b, c], [(1.9 * k, 2.4 * k), (1.4 * k, 1.8 * k), (0.15, 0.25)], KEEL, FRONT + WAY)
    cuff(p)


def basalt(p, grade):
    """Seven six-sided columns of different lengths, pressed around the light."""
    knee(p, 4.0)
    light(p, grade, 3.2, 3.2, -8.0)
    stay(p, KNEE, on((-2.0, 5.0))[0], 2.0)
    for i, (y, h, top, low, r) in enumerate(((0, 6.4, -14.6, 25.0, 3.0), (5.0, 5.4, -8.0, 30.0, 2.8), (-5.0, 5.4, -11.4, 21.0, 2.8), (2.6, 8.8, 2.0, 33.0, 2.6), (-2.6, 8.8, -4.0, 29.0, 2.6), (7.4, 2.4, 1.0, 24.0, 2.3), (-7.4, 2.4, 5.0, 31.0, 2.3))):
        a, b = on((top, h), (low, h * 0.72 + 0.2), y=0)
        a, b = a + SIDE * y, b + SIDE * y * 0.72
        p.turned("Secondary" if i in (1, 4) else "Primary", a, b, [(0, r * 0.7), (0.025, r), (0.975, r), (1, r * 0.7)], 6)
    for t in (4.0, 22.0):
        x = on((t, 2.4))[0]
        pin(p, x - SIDE * 6.4, x + SIDE * 6.4, 1.1)
    cuff(p, 1.05)


def hoplite(p, grade):
    """A great round shield over the knee, and a slim greave below it."""
    knee(p, 4.4)
    plating(p, grade, on((2.0, 4.4), (12.0, 5.6), (22.0, 4.4), (33.4, 3.0)), [(3.4, 2.8), (5.6, 4.6), (4.6, 3.8), (4.4, 3.4)], FRONT, 2.0)
    a = on((-3.0, 5.0))[0]
    tilt = (FRONT - WAY * 0.12).normalized()
    p.turned("Primary", a, a + tilt * 5.2, [(0, 8.6), (0.1, 10.2), (0.3, 10.4), (0.42, 9.6), (0.46, 8.4), (0.7, 6.6), (0.86, 4.4), (0.9, 3.4)], 48)
    p.turned("Glow", a + tilt * 1.9, a + tilt * 2.75, [(0, 9.0), (0.5, 9.3), (1, 8.6)], 48)
    p.turned("Accent", a + tilt * 3.8, a + tilt * 6.4, [(0, 3.6), (0.3, 3.6), (0.7, 2.6), (1, 1.2)], 36)
    p.turned("Hardware", KNEE, a + tilt * 0.6, [(0, 2.4), (0.6, 2.4), (0.7, 3.6), (1, 3.6)], 24)
    cuff(p)


def backdraft(p, grade):
    """Seven tongues that climb from the ankle, each one curled at its tip."""
    knee(p, 3.8, 3.4)
    light(p, grade, 2.8, 2.8, -5.0)
    for i, (y, t, h, k) in enumerate(((0, -14.6, 9.4, 1.3), (4.2, -7.4, 8.4, 1.1), (-4.2, -10.0, 8.4, 1.1), (6.4, 3.0, 6.4, 0.95), (-6.4, 0.0, 6.4, 0.95), (3.0, 10.0, 10.0, 0.9), (-3.0, 13.6, 10.0, 0.9))):
        low = 33.0
        a = on((low, 2.6), y=y * 0.3)[0]
        b = on((low - (low - t) * 0.35, h * 0.72), y=y * 0.8)[0]
        c = on((low - (low - t) * 0.72, h * 0.96), y=y * 1.1)[0]
        d = on((t, h * 0.8 - (2.0 if y == 0 else 0)), y=y * 1.35)[0]
        out = (FRONT + SIDE * y * 0.16).normalized()
        part(p, "Secondary" if i in (3, 4) else "Primary", [a, b, c, d], [(1.5, 1.1), (2.9 * k, 2.0 * k), (2.6 * k, 1.8 * k), (0.15, 0.25)], KEEL, out)
    cuff(p)


def cyclone(p, grade):
    """A band that winds around the light twice, wide over the knee and narrow at the ankle."""
    knee(p, 3.4, 3.2, False)
    light(p, grade, 2.6, 2.6, -10.0)
    count, line, wide = 20, [], []
    for i in range(count):
        t = i / (count - 1)
        angle, r = 0.2 + t * math.tau * 2.1, 9.2 - 5.0 * t
        line.append(on((-11.0 + t * 43.0, 3.4 - t * 0.6 + math.cos(angle) * r), y=math.sin(angle) * r)[0])
        wide.append(0.4 + 3.6 * math.sin(math.pi * min(max(t * 0.92 + 0.05, 0), 1)) ** 0.5)
    for i in range(count - 1):
        a, b = line[i], line[i + 1]
        t = (i + 0.5) / (count - 1)
        middle = on((-11.0 + t * 43.0, 3.4 - t * 0.6))[0]
        m = (a + b) / 2
        out = (m - middle).normalized()
        # Behind the bone the band would run through the thigh, so it is open there above the knee.
        if t < 0.42 and (m - middle).dot(FRONT) < -3.0:
            continue
        shell(p, "Secondary" if i % 9 == 4 else "Primary", [a, m + out * 0.4, b], [(wide[i], 1.0), ((wide[i] + wide[i + 1]) / 2, 1.15), (wide[i + 1], 1.0)], out, side=WAY, section=SQUARE)
        if i % 3 == 1:
            pin(p, middle, m, 0.8)
    cuff(p, 0.95)


def ribs(p, grade):
    """A spine down the front and six pairs of ribs that close around the light."""
    knee(p, 3.6, 3.4)
    light(p, grade, 3.0, 3.0, -9.0)
    plating(p, 6, on((-14.6, 6.2), (-4.0, 9.6), (12.0, 8.8), (33.0, 4.0)), [(0.8, 0.8), (2.0, 1.8), (2.1, 1.9), (1.7, 1.6)], FRONT, 1.2, section=KEEL)
    for i in range(6):
        t, k = -8.4 + i * 6.8, (0.86, 1.0, 1.0, 0.92, 0.8, 0.66)[i]
        for s in (1, -1):
            top = 9.0 - max(i - 2, 0) * 1.1
            a, b, c, d = (on((t + dt, h), y=s * y)[0] for dt, h, y in ((0, top, 0.6), (1.0, top - 1.0, 5.4 * k), (2.6, 3.0, 7.6 * k), (4.4, -1.6 * k, 5.4 * k)))
            p.horn("Secondary" if i % 2 else "Primary", [a, b, c, d], [1.35 * k, 1.5 * k, 1.25 * k, 0.3], 8, 0.8)
        if i % 2:
            x = on((t + 1.0, 2.6))[0]
            pin(p, x, on((t, top))[0], 0.8)
    stay(p, KNEE, on((-4.0, 3.4))[0], 1.8)
    cuff(p)


def embers(p, grade):
    """A burnt shell of big crooked slabs. The heat only shows in the cracks between them."""
    knee(p, 4.2)
    light(p, grade, 4.6, 4.0, -10.0)
    stay(p, KNEE, on((-4.0, 4.0))[0], 2.0)
    for i, (t, long, y, h, w, turn, lean) in enumerate(((-15.0, 13.6, 0.4, 6.4, 5.4, 0.0, 1.2), (-2.6, 12.8, 3.5, 6.0, 4.2, 0.42, -1.6), (-0.4, 9.8, -4.1, 6.2, 3.7, -0.5, 1.2), (9.4, 13.0, -3.0, 6.2, 4.8, -0.34, 1.8), (11.4, 10.4, 4.6, 5.2, 3.8, 0.62, -1.2), (22.4, 11.2, 1.6, 5.2, 5.6, 0.16, -1.4))):
        out = (FRONT + SIDE * turn).normalized()
        line = [on((t + long * u, h * f), y=y + lean * (u - 0.5) * 2)[0] for u, f in ((0, 0.94), (0.5, 1.0), (1, 0.9))]
        part(p, "Secondary" if i in (2, 4) else "Primary", line, [(w * 0.78, 2.6), (w, 3.4), (w * 0.86, 2.6)], SQUARE if i % 2 else SECTION, out)
        pin(p, on((t + long / 2, 2.0))[0], line[1], 0.8)
    cuff(p, 1.05)


def daybreak(p, grade):
    """Half a sun that rises over the knee: a bright arc under five thick plates, and one narrow blade below."""
    knee(p, 4.4)
    plating(p, grade, on((3.6, 5.0), (13.0, 5.8), (23.0, 4.4), (34.0, 3.0)), [(2.8, 2.2), (4.8, 4.0), (4.2, 3.4), (3.0, 2.6)], FRONT, 1.8, section=KEEL)

    def round_knee(angle, r):
        return KNEE + Vector((math.cos(angle), 0, math.sin(angle))) * r

    first, last = 0.02, 2.62
    p.horn("Glow", [round_knee(first + (last - first) * i / 12, 9.4) for i in range(13)], [1.9] * 13, 10)
    for i in range(5):
        a = first + (last - first) * i / 5
        b = a + (last - first) / 5 - 0.07
        w = (3.8, 4.6, 5.2, 4.8, 4.0)[i]
        out = round_knee((a + b) / 2, 1.0) - KNEE
        part(p, "Secondary" if i % 2 else "Primary", [round_knee(a, 11.9), round_knee((a + b) / 2, 12.3), round_knee(b, 11.9)], [(w, 3.4)] * 3, SQUARE, out)
    for angle in (0.55, 1.3, 2.1):
        stay(p, KNEE, round_knee(angle, 9.6), 1.3)
    cuff(p)


def tablets(p, grade):
    """Two tall flat slabs with round tops, and the light standing between them."""
    knee(p, 3.4, 3.2, False)
    light(p, grade, 1.6, 3.4, -9.0)
    for s in (1, -1):
        line = [x + SIDE * s * y for x, y in zip(on((-14.0, 4.6), (-10.8, 4.8), (10.0, 4.4), (33.6, 3.0)), (5.6, 5.6, 5.2, 4.0))]
        sizes = [(1.0, 3.0), (1.5, 6.0), (1.5, 6.4), (1.5, 6.4), (1.5, 6.0), (1.4, 5.4), (1.3, 4.6)]
        plating(p, grade, line, sizes, FRONT, 1.4, section=SQUARE)
        band = [x + SIDE * s * y for x, y in zip(on((-9.0, 5.0), (8.0, 4.4), (26.0, 3.4)), (7.2, 6.9, 5.9))]
        shell(p, "Accent", band, [(0.5, 0.5), (1.4, 0.7), (0.5, 0.5)], SIDE * s, side=FRONT, section=KEEL)
    for t in (2.0, 13.0, 25.0):
        x = on((t, 2.8))[0]
        pin(p, x - SIDE * 5.4, x + SIDE * 5.4, 1.0)
    cuff(p, 1.05)


def crown(p, grade):
    """Seven thin blades that rise from the ankle and open around the light like a broken crown."""
    knee(p, 3.4, 3.2, False)
    light(p, grade, 2.8, 2.8, -11.0)
    for i in range(7):
        angle = (i - 3) * 0.62
        out = (FRONT * math.cos(angle) + SIDE * math.sin(angle)).normalized()
        top = (-11.0, -7.0, -13.4, -11.6, -13.0, -4.0, -11.6)[i]
        ring = [(33.0, 3.4), (20.0, 6.0), (4.0, 7.6), (top * 0.55, 8.6), (top, 11.4 if i != 3 else 12.4)]
        line = [on((t, 2.6))[0] + out * r for t, r in ring]
        part(p, "Secondary" if i % 3 == 1 else "Primary", line, [(1.0, 0.8), (1.9, 1.3), (2.1, 1.4), (1.6, 1.1), (0.15, 0.25)], KEEL, out) if abs(angle) < 1.3 else shell(p, "Primary", line, [(1.0, 0.8), (1.9, 1.3), (2.1, 1.4), (1.6, 1.1), (0.15, 0.25)], out, side=WAY.cross(out), section=KEEL)
        for t, r in ((20.0, 6.0), (4.0, 7.6)):
            x = on((t, 2.6))[0]
            pin(p, x, x + out * r, 0.7)
    cuff(p)


def eye(p, grade):
    """One tall crescent in front and a pair of them behind. They meet at both ends, and the light hangs in the gap."""
    knee(p, 3.2, 3.2, False)
    part(p, "Glow", on((-6.0, 4.6), (2.0, 5.4), (14.0, 4.8), (28.0, 2.6)), [(0.3, 0.4), (1.7, 2.0), (1.7, 2.0), (1.2, 1.2)], KEEL, FRONT)
    part(p, "Primary", on((-15.6, 3.6), (-8.0, 11.2), (6.0, 14.2), (21.0, 11.0), (33.6, 3.2)), [(0.2, 0.3), (2.4, 2.0), (3.8, 2.7), (3.6, 2.5), (2.0, 1.7)], KEEL, FRONT)
    for s in (1, -1):
        line = [x + SIDE * s * y for x, y in zip(on((-14.2, 5.0), (-6.0, 1.0), (6.0, -1.6), (20.0, -0.6), (33.0, 2.0)), (1.6, 4.9, 5.8, 4.8, 2.6))]
        part(p, "Secondary", line, [(0.2, 0.3), (1.0, 2.0), (1.3, 2.8), (1.2, 2.5), (1.0, 1.7)], KEEL, -FRONT)
    for t, h in ((0.0, 12.4), (15.0, 12.0)):
        x = on((t, 0.0))[0]
        pin(p, x, on((t, h))[0], 0.9)
        pin(p, x - SIDE * 5.4, x + SIDE * 5.4, 0.9)
    cuff(p, 0.95)


needle, claw, fork, spike, spear = spiderleg.needle, spiderleg.claw, spiderleg.fork, q.spike, q.spear
# Thigh, shin and point of the second and the third design, from grade 1 to 12.
DESIGNS = {
    2: [
        (truss, radiator, spike),  # Junk
        (capsule, shock, needle),  # Salvage
        (wedge, dumpster, spike),  # Street
        (q.ram, breaker, needle),  # Riot
        (halves, bricks, claw),  # Military
        (q.slab, portcullis, fork),  # Siege
        (q.slim, stalker, needle),  # Warlord
        (q.strata, basalt, spear),  # Colossus
        (finned, backdraft, claw),  # Cataclysm
        (halves, ribs, fork),  # Extinction
        (q.slim, daybreak, spear),  # God
        (finned, crown, claw),  # Forbidden
    ],
    3: [
        (q.barrel, boiler, claw),  # Junk
        (truss, boom, spear),  # Salvage
        (capsule, stairs, fork),  # Street
        (q.planks, picket, spike),  # Riot
        (wedge, hull, spear),  # Military
        (wedge, forge, needle),  # Siege
        (finned, ridge, spike),  # Warlord
        (capsule, hoplite, needle),  # Colossus
        (q.haunch, cyclone, fork),  # Cataclysm
        (q.strata, embers, needle),  # Extinction
        (halves, tablets, claw),  # God
        (q.slim, eye, spike),  # Forbidden
    ],
}


def leg(name, grade, design):
    return q.assemble(name, grade, DESIGNS[design][grade - 1])
