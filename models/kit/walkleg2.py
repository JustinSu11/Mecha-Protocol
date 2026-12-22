"""The second and third design of the plain leg in every rarity. Justin asked for several designs per rarity on 2026-12-22.

They use the joints, the feet and the helpers of kit/walkleg.py, and a thigh and a shin of their own. No thigh and shin of one
rarity repeat, and no shin repeats at all."""

import math

from mathutils import Vector

from kit import walkleg as w
from kit.shell import GROOVE, KEEL, SECTION, SQUARE, plating, shell
from kit.walkleg import FRONT, SIDE, UP, bar, calf, flank, front, knee_beak, knee_blade, knee_block, knee_cap, knee_shields, rods, socket, strut, ties, v


def glow(grade):
    return "Glow" if grade >= 7 else "Hardware"


def at(x, y, z):
    return Vector((x, y, z))


def around(p, channel, angle, points, sizes, section=SECTION, start=0.0, end=1.0):
    """A shell on one side of the leg. The angle goes from the front (0) to the right. The points are (how far out, front, up)."""
    o = Vector((math.sin(angle), math.cos(angle), 0))
    return shell(p, channel, [Vector((0, y, z)) + o * r for r, y, z in points], sizes, o, start, end, o.cross(UP), section)


# Thighs.


def thigh_barrel(p, grade):
    """A round barrel with flanges, like a piece of a pipeline."""
    socket(p, 2.5, 4.6)
    a, b = at(0, 0.6, 21.6), at(0, 2.8, 5.6)
    p.turned("Primary", a, b, [(0, 3.9), (0.02, 4.3), (0.44, 4.3), (0.46, 3.9), (0.56, 3.9), (0.58, 4.3), (0.98, 4.1), (1, 3.7)], 32)
    for t in (0.0, 0.46, 0.93):
        q = a.lerp(b, t)
        p.turned("Secondary", q, q + (b - a) * 0.08, [(0, 4.6), (0.15, 4.95), (0.85, 4.95), (1, 4.6)], 32)


def thigh_odd(p, grade):
    """A big plate on the outside only. The other side is bare machinery."""
    socket(p, 3.0, 5.0)
    shell(p, "Primary", [at(3.4, 0.4, 23.0), at(4.0, 1.4, 16.5), at(3.9, 2.4, 10.0), at(3.4, 3.0, 4.6)], [(3.6, 1.2), (5.2, 1.9), (4.8, 1.8), (3.0, 1.2)], SIDE, side=FRONT)
    front(p, "Secondary", [q - SIDE * 1.6 for q in v((1.4, 20.6), (2.6, 15.4), (3.2, 9.0))], [(2.2, 1.6), (2.9, 2.4), (2.2, 1.7)], section=SQUARE)
    for z in (17.0, 9.6):
        bar(p, (3.9, 1.2, z - 0.8), (3.9, 1.2, z + 0.8), 1.2, 2.0)
        p.turned("Hardware", (0, 1.0, z), (4.4, 1.4, z), [(0, 0.9), (0.9, 0.9), (1, 0.8)], 14)
    p.piston((-3.0, -1.6, 18.4), (-2.6, 1.2, 4.0), 1.0)
    bar(p, (-1.5, -1.6, 18.0), (-1.5, -1.6, 19.2), 2.2, 1.0)
    bar(p, (-1.3, 1.6, 3.6), (-1.3, 1.6, 4.6), 2.0, 1.0)


def thigh_flutes(p, grade):
    """Tall, narrow staves all around, like a column."""
    socket(p, 2.5, 3.0)
    for i in range(6):
        a = i * math.tau / 6
        wide = 0.86 if i % 3 else 1.0
        around(p, "Secondary" if i in (3,) else "Primary", a, [(2.6, 0.0, 23.0), (2.9, 0.6, 16.0), (2.8, 1.8, 9.6), (2.4, 2.6, 4.8)], [(1.3 * wide, 0.9), (1.75 * wide, 1.5), (1.7 * wide, 1.5), (1.2 * wide, 0.8)], SQUARE)


def thigh_crest(p, grade):
    """One tall wave that rolls over at the front of the hip."""
    socket(p, 2.7, 5.0)
    front(p, "Primary", v((5.6, 23.8), (3.8, 20.6), (2.6, 13.6), (3.2, 4.8)), [(0.5, 0.4), (3.6, 2.4), (4.9, 3.6), (2.6, 1.9)])
    flank(p, "Secondary", [(3.4, -3.4, 21.0), (4.4, -1.6, 14.4), (4.3, 1.6, 7.0)], [(0.4, 0.4), (2.5, 1.1), (1.0, 0.6)])
    rods(p, 1.5, (-4.4, 16.6), (-1.6, 4.2), 0.7)


def thigh_shards(p, grade):
    """Long splinters that all point up, each one a size bigger than the last."""
    socket(p, 2.5, 4.4)
    front(p, "Primary", v((3.4, 22.6), (3.6, 16.0), (3.4, 9.4), (3.2, 4.6)), [(0.3, 0.3), (3.2, 3.2), (3.4, 3.0), (2.0, 1.4)], section=KEEL)
    for s in (1, -1):
        shell(p, "Primary", [at(s * 4.4, 0.8, 23.6), at(s * 4.0, 0.6, 16.4), at(s * 3.3, 1.2, 9.0)], [(0.3, 0.3), (2.5, 1.7), (1.5, 1.1)], SIDE * s, side=FRONT, section=KEEL)
    front(p, "Secondary", v((-2.8, 20.4), (-3.4, 14.2), (-1.8, 7.6)), [(0.4, 0.4), (3.0, 2.4), (1.6, 1.2)], section=KEEL, out=-FRONT)
    bar(p, (0, -2.6, 13.0), (0, -1.0, 14.0), 1.4, 1.4)


def thigh_cape(p, grade):
    """Four layers of cloth-like plates that fall to the back."""
    socket(p, 2.6, 4.6)
    front(p, "Primary", v((1.2, 23.0), (2.9, 17.0), (3.4, 10.6), (3.5, 5.0)), [(2.6, 1.7), (3.7, 2.7), (3.3, 2.4), (2.0, 1.4)])
    for i in range(3):
        z = 22.6 - i * 4.8
        flank(p, "Secondary" if i % 2 else "Primary", [(3.5 + i * 0.12, 1.2 + i * 0.5, z), (4.3, -1.6 + i * 0.4, z - 3.6), (4.4, -5.6 + i * 0.9, z - 8.0)], [(2.2, 0.9), (2.4, 1.0), (0.3, 0.3)])
    rods(p, 1.4, (-4.2, 15.6), (-1.6, 4.2), 0.6)


def thigh_cups(p, grade):
    """Two halves of a ball that leave a gap for the light in the middle."""
    socket(p, 2.4, 3.4)
    a, b = at(0, 0.6, 22.4), at(0, 2.8, 5.0)
    p.turned(glow(grade), a.lerp(b, 0.2), a.lerp(b, 0.8), [(0, 2.4), (0.3, 3.4), (0.7, 3.4), (1, 2.4)], 28)
    for line, sizes in ((((0, 0.8, 23.2), (0, 2.0, 19.0), (0, 2.6, 14.6)), [(2.6, 1.8), (4.9, 3.9), (5.4, 4.4)]), (((0, 3.0, 12.4), (0, 3.3, 9.0), (0, 3.2, 4.6)), [(5.2, 4.2), (4.4, 3.6), (2.2, 1.6)])):
        shell(p, "Primary", line, sizes, FRONT, side=SIDE)
    for line, sizes in ((((0, -1.0, 22.6), (0, -1.4, 18.8), (0, -1.0, 14.8)), [(2.4, 1.6), (4.6, 3.2), (5.0, 3.6)]), (((0, -0.6, 12.4), (0, 0.0, 9.0), (0, 0.8, 5.6)), [(4.8, 3.4), (4.0, 2.8), (2.0, 1.2)])):
        shell(p, "Secondary", line, sizes, -FRONT, side=SIDE)


def thigh_truss(p, grade):
    """A light frame of tubes around two short blocks."""
    socket(p, 2.6, 4.6)
    for x in (3.4, -3.4):
        for y in (3.0, -1.6):
            p.turned("Hardware", (x, y - 0.4, 21.6), (x * 0.9, y + 1.8, 5.2), [(0, 0.6), (0.02, 0.8), (0.98, 0.8), (1, 0.6)], 14)
    front(p, "Primary", v((0.6, 22.6), (1.2, 19.8), (1.5, 17.2)), [(4.6, 3.8), (4.9, 4.2), (4.6, 3.9)], section=SQUARE)
    front(p, "Primary", v((2.2, 9.8), (2.6, 7.4), (2.8, 4.8)), [(4.4, 3.4), (4.7, 3.8), (4.2, 3.2)], section=SQUARE)
    front(p, "Accent", v((1.8, 14.4), (2.0, 13.2), (2.2, 12.0)), [(4.4, 3.6), (4.5, 3.7), (4.4, 3.6)], section=SQUARE)


# Shins.


def shin_pipes(p, grade):
    """Three short pipes with flanges, each one a little out of line."""
    strut(p, 2.9, 4.7)
    knee_cap(p, 1.1, 0.8)
    a, b = at(0, 1.6, -2.4), at(0, -1.6, -17.0)
    for i, (x, t, u, r) in enumerate(((0.3, 0, 0.3, 4.4), (-0.3, 0.35, 0.65, 4.0), (0.2, 0.7, 1, 3.6))):
        q, e = a.lerp(b, t) + SIDE * x, a.lerp(b, u) + SIDE * x
        p.turned("Secondary" if i == 1 else "Primary", q, e, [(0, r - 0.3), (0.05, r), (0.95, r), (1, r - 0.3)], 32)
        for s in (0, 0.84):
            f = q.lerp(e, s)
            p.turned("Accent" if i == 1 else "Secondary", f, f + (e - q) * 0.16, [(0, r + 0.2), (0.2, r + 0.6), (0.8, r + 0.6), (1, r + 0.2)], 32)


def shin_leaves(p, grade):
    """A truck's leaf spring behind a plain front: five thin bows, each one shorter."""
    strut(p, 3.0, 5.0, 1.7)
    knee_block(p)
    front(p, "Primary", v((3.4, -2.6), (2.8, -7.0), (1.2, -12.6), (-0.4, -16.8)), [(4.6, 2.2), (5.0, 2.8), (4.8, 2.7), (4.4, 2.2)], section=SQUARE)
    for i in range(4):
        k = 1 - i * 0.2
        mid = -9.0
        front(p, "Secondary" if i % 2 else "Primary", v((-1.8 - i * 0.2, mid + 8.2 * k), (-4.2 - i * 1.0, mid), (-2.6 - i * 0.5, mid - 8.0 * k)), [(2.8, 0.35), (3.2, 0.5), (2.8, 0.35)], section=SQUARE, out=-FRONT)
    for z in (-10.4, -7.6):
        bar(p, (0, -4.0, z - 0.7), (0, -4.0, z + 0.7), 3.6, 3.4)


def shin_spring(p, grade):
    """One big coil between two cups."""
    strut(p, 3.0, 4.8, 1.3)
    knee_cap(p, 1.15, 0.7)
    a, b = at(0, 1.4, -1.8), at(0, -2.0, -17.2)
    p.turned("Primary", a, a.lerp(b, 0.3), [(0, 2.6), (0.15, 4.0), (0.8, 5.2), (0.95, 5.2), (1, 4.8)], 34)
    p.turned("Primary", a.lerp(b, 0.76), b, [(0, 4.6), (0.08, 5.0), (0.4, 5.0), (1, 3.0)], 34)
    turns, line = 4.5, []
    for i in range(55):
        t = i / 54
        angle = t * turns * math.tau
        line.append(a.lerp(b, 0.24 + t * 0.58) + Vector((math.cos(angle) * 3.7, math.sin(angle) * 3.7, 0)))
    p.hose(line, 0.72)
    p.turned("Secondary", a.lerp(b, 0.2), a.lerp(b, 0.85), [(0, 1.9), (0.5, 1.9), (0.52, 2.4), (1, 2.4)], 24)


def shin_runner(p, grade):
    """A runner's blade: it goes back from the knee and swings forward to the ankle in one long bow."""
    strut(p, 2.3, 3.9, 0.9)
    knee_blade(p, 7.6)
    plating(p, grade, v((3.4, -1.6), (-1.6, -4.6), (-5.0, -10.4), (-3.4, -17.0)), [(1.7, 1.5), (3.3, 2.4), (3.0, 2.2), (1.8, 1.4)], -FRONT + UP * 0.2, 0.3, SIDE)
    front(p, "Secondary", v((3.4, -2.6), (2.0, -7.4), (-0.4, -13.6)), [(1.9, 1.4), (1.8, 1.7), (0.3, 0.3)], section=KEEL)
    ties(p, (-7.0, -12.0), -3.2)


def shin_wraps(p, grade):
    """Five short bands wrapped around the leg, each one over the next."""
    strut(p, 2.8, 4.7)
    knee_cap(p, 1.0, 1.1)
    for i in range(5):
        z, y = -2.6 - i * 2.9, 2.6 - i * 0.62
        k = (0.86, 1.0, 0.98, 0.9, 0.84)[i]
        channel = "Secondary" if i % 2 else "Primary"
        front(p, channel, v((y, z), (y - 0.2, z - 1.7), (y - 0.5, z - 3.4)), [(4.4 * k, 2.6 * k), (5.0 * k, 3.3 * k), (5.2 * k, 3.7 * k)])
        calf(p, grade, v((y - 3.0, z), (y - 3.3, z - 1.7), (y - 3.6, z - 3.4)), [(4.2 * k, 1.8 * k), (4.8 * k, 2.4 * k), (5.0 * k, 2.8 * k)], channel)


def shin_counterweight(p, grade):
    """A wedge in front, and a heavy block that hangs low behind it on two arms."""
    strut(p, 2.9, 4.9, 1.6)
    knee_beak(p)
    front(p, "Primary", v((3.8, -2.2), (3.6, -7.0), (1.8, -12.4), (-0.4, -17.0)), [(3.0, 2.0), (3.9, 3.4), (3.4, 3.0), (2.4, 1.8)], section=KEEL)
    for s in (1, -1):
        p.horn("Hardware", [(s * 3.6, 1.6, 0.4), (s * 3.9, -3.4, -4.4), (s * 3.4, -4.8, -11.4)], [1.2, 1.1, 1.2], 6, 0.8)
    calf(p, grade, v((-2.6, -8.6), (-3.0, -12.2), (-3.2, -16.4)), [(4.2, 3.4), (4.8, 4.4), (4.6, 4.2)], "Secondary", SQUARE)
    calf(p, grade, v((-3.4, -10.4), (-3.7, -12.4), (-3.8, -14.4)), [(2.6, 4.0), (2.8, 4.2), (2.6, 4.1)], "Accent", SQUARE)


def shin_moon(p, grade):
    """A crescent that stands clear of the bone, from over the knee to the ankle."""
    strut(p, 2.4, 4.0, 1.2)
    plating(p, grade, v((3.6, 9.4), (5.9, 3.2), (5.8, -6.0), (0.6, -17.4)), [(0.25, 0.3), (2.2, 1.4), (3.0, 1.6), (0.5, 0.5)], FRONT, 0.2, SIDE, KEEL)
    for z, y in ((1.0, 5.6), (-8.0, 5.0)):
        bar(p, (0, 2.0 - max(-z, 0) * 0.28, z - 0.7), (0, y, z), 1.0, 1.1)
        p.turned("Hardware", (0, 0, z), (0, y + 0.4, z), [(0, 0.9), (1, 0.9)], 14)
    flank(p, "Secondary", [(1.7, 1.2, -2.6), (2.1, -0.4, -8.0), (1.5, -2.2, -15.4)], [(0.8, 0.6), (2.0, 1.3), (0.5, 0.5)], KEEL)
    calf(p, grade, v((-0.6, -3.0), (-2.6, -7.0), (-2.8, -12.6)), [(1.4, 0.8), (2.2, 1.8), (0.4, 0.4)], "Secondary", KEEL)
    ties(p, (-7.4,), -2.8)


def shin_pillar(p, grade):
    """A six-sided pillar with a thick belt at both ends and one in the middle."""
    strut(p, 3.2, 5.0, 1.8)
    knee_block(p)
    a, b = at(0, 0.8, -2.2), at(0, -1.0, -18.6)
    p.turned(glow(grade), a.lerp(b, 0.05), a.lerp(b, 0.96), [(0, 4.3), (1, 4.6)], 24)
    for t, u, c, r in ((0, 0.12, "Accent", 5.5), (0.16, 0.44, "Primary", 5.1), (0.48, 0.58, "Secondary", 5.6), (0.62, 0.86, "Primary", 5.3), (0.90, 1, "Accent", 5.8)):
        p.turned(c, a.lerp(b, t), a.lerp(b, u), [(0, r - 0.4), (0.12, r), (0.88, r), (1, r - 0.4)], 8)


def shin_waves(p, grade):
    """Three crests that roll back from the front edge, one behind the other."""
    strut(p, 2.7, 4.5)
    knee_beak(p)
    core = v((2.0, -2.6), (1.6, -8), (0.0, -13), (-1.4, -17.4))
    front(p, glow(grade), core, [(2.2, 1.8), (2.8, 2.4), (2.6, 2.2), (2.0, 1.6)])
    for i in range(3):
        z, k = -1.6 - i * 4.7, 1.0 - i * 0.1
        y = 4.6 - i * 1.5
        flank(p, "Secondary" if i == 1 else "Primary", [(1.4 * k, y, z - 4.4), (3.9 * k, y - 2.4, z - 3.6), (4.6 * k, y - 6.6, z - 1.0), (4.0 * k, y - 10.2 + i * 1.4, z + 2.4)], [(1.7, 1.0), (2.7, 1.2), (2.0, 0.9), (0.2, 0.2)])


def shin_crystals(p, grade):
    """A cluster of tall crystals that grow up from the ankle."""
    strut(p, 2.6, 4.4, 1.4)
    front(p, glow(grade), v((1.6, -3.4), (1.0, -9.0), (-1.6, -17.2)), [(1.8, 1.6), (2.8, 2.6), (2.4, 1.8)])
    for angle, top, reach, k, c in ((0.0, 5.4, 5.8, 1.15, "Primary"), (0.95, -0.6, 4.6, 1.0, "Primary"), (-0.95, 0.4, 4.6, 1.0, "Primary"), (2.0, -4.6, 4.6, 0.95, "Secondary"), (-2.0, -3.4, 4.6, 0.95, "Secondary"), (math.pi, -1.6, 5.0, 1.05, "Secondary")):
        around(p, c, angle, [(reach - 0.2, 0.4, top), (reach - 1.4, 0.2, top * 0.4 - 5.6), (2.1, -1.4, -16.8)], [(0.2, 0.25), (2.3 * k, 1.9 * k), (1.7 * k, 1.2 * k)], KEEL)
    front(p, "Accent", v((4.4, 1.0), (5.2, -2.4), (4.4, -6.2)), [(0.3, 0.3), (1.5, 2.4), (0.8, 1.8)], section=KEEL)


def shin_column(p, grade):
    """A temple's column: narrow staves with light between them, a wide head and a wide base."""
    strut(p, 2.7, 4.5)
    knee_cap(p, 0.9, 1.4)
    a, b = at(0, 1.0, -2.0), at(0, -1.2, -18.6)
    p.turned(glow(grade), a, b, [(0, 3.2), (1, 3.5)], 24)
    for i in range(8):
        angle = i * math.tau / 8
        o = Vector((math.sin(angle), math.cos(angle), 0))
        shell(p, "Primary", [a.lerp(b, t) + o * r for t, r in ((0.13, 3.2), (0.5, 3.0), (0.86, 3.4))], [(1.0, 1.1), (1.05, 1.2), (1.2, 1.2)], o, side=o.cross(UP), section=SQUARE)
    p.turned("Secondary", a, a.lerp(b, 0.14), [(0, 4.0), (0.3, 4.9), (0.8, 4.9), (1, 4.3)], 32)
    p.turned("Secondary", a.lerp(b, 0.85), b, [(0, 4.5), (0.25, 5.2), (0.6, 5.2), (0.7, 5.7), (0.95, 5.7), (1, 5.3)], 32)


def shin_hourglass(p, grade):
    """Wide under the knee, almost nothing in the middle, and wide again at the ankle."""
    strut(p, 2.4, 4.0, 0.9)
    knee_blade(p, 9.0)
    p.horn(glow(grade), [(0, 2.0, -2.6), (0, 0.2, -9.6), (0, -2.0, -17.0)], [2.4, 1.2, 2.2], 10)
    for angle, k in ((0, 1.0), (math.tau / 3, 0.92), (-math.tau / 3, 0.92)):
        c = "Primary" if angle == 0 else "Secondary"
        around(p, c, angle, [(3.2, 1.8, -1.4), (2.8, 1.2, -5.0), (0.9, 0.4, -9.4)], [(2.2 * k, 1.0), (3.0 * k, 1.8), (0.4, 0.4)], KEEL)
        around(p, c, angle, [(0.9, -0.2, -10.4), (2.6, -1.0, -14.4), (3.4, -1.8, -18.0)], [(0.4, 0.4), (2.6 * k, 1.6), (2.4 * k, 1.1)], KEEL)


def shin_odd(p, grade):
    """One big patched plate on the outside, and nothing but the bone and a hose on the inside."""
    strut(p, 3.0, 4.8, 1.7)
    knee_shields(p)
    line = [at(3.2, 1.6, -2.8), at(4.0, 0.8, -7.6), at(3.7, -0.8, -12.8), at(3.0, -2.0, -17.0)]
    plating(p, grade, line, [(3.0, 1.2), (4.9, 1.9), (4.4, 1.8), (3.0, 1.3)], SIDE, 0.3, FRONT)
    front(p, "Primary", [q - SIDE * 1.4 for q in v((3.0, -4.6), (2.4, -8.4), (1.0, -12.4))], [(1.8, 1.6), (2.4, 2.2), (1.8, 1.4)], section=SQUARE)
    for z in (-6.0, -12.6):
        p.turned("Hardware", (0, 0, z), (4.4, 0, z), [(0, 1.1), (0.9, 1.1), (1, 0.9)], 16)
    p.hose([at(-2.4, 2.2, 0.6), at(-3.6, 0.6, -5.0), at(-3.4, -2.0, -11.0), at(-2.0, -2.6, -16.8)], 0.6)
    p.piston((-1.9, -1.4, -1.4), (-1.9, -3.4, -16.6), 0.8)
    bar(p, (-1.0, -0.6, -2.2), (-1.0, -0.6, -0.4), 2.2, 1.9)
    bar(p, (-1.0, -2.8, -16.8), (-1.0, -2.8, -15.4), 2.2, 1.9)


def shin_toolbox(p, grade):
    """A slim front, and a big square case on the calf."""
    strut(p, 3.1, 5.1, 1.7)
    knee_block(p)
    front(p, "Secondary", v((3.4, -2.6), (2.6, -7.8), (0.6, -13), (-0.6, -16.8)), [(3.0, 2.0), (3.4, 2.5), (3.2, 2.4), (3.4, 2.4)], section=SQUARE)
    for start, end in ((0, 0.34), (0.38, 1)):
        calf(p, grade, [a.lerp(b, t) for a, b in ((at(0, -1.2, -1.4), at(0, -3.4, -15.6)),) for t in (start, (start + end) / 2, end)], [(5.0, 4.6), (5.3, 4.8), (5.0, 4.6)], "Primary", SQUARE)
    for s in (1, -1):
        p.turned("Accent", (s * 3.4, -6.0, -6.6), (s * 3.4, -7.4, -6.9), [(0, 1.1), (0.7, 1.1), (1, 0.9)], 16)
    ties(p, (-4.0, -11.0), -2.4)


def shin_slats(p, grade):
    """Flat steps all the way down, like a shutter, with the pistons showing between them."""
    strut(p, 3.0, 4.9, 1.2)
    knee_cap(p, 1.1, 0.9)
    for s in (1, -1):
        p.piston((s * 2.4, 2.4, -1.2), (s * 2.4, -1.4, -17.2), 0.9, 0.4)
        bar(p, (s * 1.2, 2.4, -1.4), (s * 1.2, 2.4, -0.4), 1.6, 0.9)
        bar(p, (s * 1.2, -1.4, -17.4), (s * 1.2, -1.4, -16.4), 1.6, 0.9)
    for i in range(5):
        z, y = -3.0 - i * 2.9, 3.8 - i * 0.72
        front(p, "Secondary" if i % 2 else "Primary", v((y - 0.4, z + 0.2), (y + 0.6, z - 1.2), (y + 1.2, z - 2.6)), [(4.9, 0.9), (5.3, 1.1), (5.2, 0.9)], section=SQUARE, out=FRONT + UP * 0.5)
        bar(p, (0, y - 1.6, z - 1.8), (0, y - 1.6, z - 0.6), 3.4, 2.2)


def shin_shield(p, grade):
    """A tall curved shield that stands away from the leg on two brackets."""
    strut(p, 2.5, 4.2, 1.3)
    plating(p, grade, v((4.6, 8.0), (6.2, 1.0), (5.6, -7.0), (3.0, -16.0)), [(3.6, 0.8), (5.2, 1.3), (5.4, 1.3), (3.8, 0.9)], FRONT, 0.2, SIDE)
    front(p, "Accent", v((7.1, 3.0), (7.3, -0.6), (6.9, -4.2)), [(1.0, 0.45), (1.2, 0.5), (1.0, 0.45)], section=SQUARE)
    for z, y in ((1.0, 5.8), (-9.0, 5.0)):
        for x in (1.5, -1.5):
            p.turned("Hardware", (x, -0.6 if z < 0 else 2.0, z), (x, y, z), [(0, 0.7), (1, 0.7)], 14)
    calf(p, grade, v((-0.6, -2.0), (-2.4, -6.4), (-2.9, -13.0)), [(2.0, 1.2), (2.9, 2.4), (1.4, 1.0)])
    ties(p, (-5.4, -10.4), -2.8)


def shin_splints(p, grade):
    """Four straight splints around the bone, held by three rings."""
    strut(p, 2.7, 4.5)
    knee_cap(p, 1.0, 1.0)
    a, b = at(0, 1.6, -2.2), at(0, -1.6, -17.6)
    for i, k in ((0, 1.2), (1, 1.0), (2, 1.0), (3, 1.0)):
        angle = i * math.pi / 2
        o = Vector((math.sin(angle), math.cos(angle), 0))
        shell(p, "Secondary" if i == 2 else "Primary", [a.lerp(b, t) + o * 3.0 for t in (0, 0.5, 1)], [(1.7 * k, 1.5), (2.1 * k, 1.9), (1.7 * k, 1.5)], o, side=o.cross(UP), section=GROOVE)
    for t in (0.16, 0.5, 0.82):
        q = a.lerp(b, t)
        p.turned("Hardware", q, q + (b - a) * 0.05, [(0, 4.0), (0.2, 4.4), (0.8, 4.4), (1, 4.0)], 30)


def shin_drums(p, grade):
    """Two thick cylinders side by side in front, and a square brace behind them."""
    strut(p, 3.0, 4.9, 1.5)
    knee_block(p)
    for s in (1, -1):
        a, b = at(s * 2.8, 2.6, -2.8), at(s * 2.8, -0.6, -17.4)
        p.turned("Primary", a, a.lerp(b, 0.62), [(0, 2.2), (0.05, 2.7), (0.86, 2.7), (0.89, 3.0), (0.97, 3.0), (1, 2.6)], 28)
        p.turned("Accent", a.lerp(b, 0.16), a.lerp(b, 0.24), [(0, 2.75), (0.2, 2.95), (0.8, 2.95), (1, 2.75)], 28)
        p.turned("Hardware", a.lerp(b, 0.6), b, [(0, 1.7), (0.7, 1.7), (0.74, 2.3), (1, 2.1)], 24)
    calf(p, grade, v((-0.6, -2.4), (-1.6, -7.0), (-2.6, -12.0), (-3.2, -16.6)), [(3.8, 2.0), (4.4, 2.8), (4.2, 2.6), (3.8, 2.2)], "Secondary", SQUARE)
    ties(p, (-5.0, -12.0), -2.4)


def shin_banners(p, grade):
    """Long plates that stream back from the knee, one above the other."""
    strut(p, 2.6, 4.4, 1.3)
    knee_beak(p)
    plating(p, grade, v((3.6, -1.8), (3.0, -6.4), (1.0, -12.0), (-1.4, -17.0)), [(2.3, 1.7), (3.1, 2.7), (2.5, 2.3), (1.5, 1.3)], FRONT, 0.3, SIDE)
    for i in range(3):
        z = -3.4 - i * 3.9
        flank(p, ("Accent", "Secondary", "Accent")[i], [(2.4 - i * 0.4, 1.6 - i * 0.9, z - 1.2), (3.6 - i * 0.4, -2.2 - i * 0.6, z - 0.4), (3.9, -5.4 - i * 0.3, z - 2.4), (4.4, -7.5, z - 5.0 + i * 0.9)], [(1.2, 0.5), (1.7, 0.7), (1.4, 0.5), (0.25, 0.25)])
    calf(p, grade, v((-0.6, -2.0), (-2.4, -7.0), (-3.2, -14.0)), [(1.6, 0.9), (2.4, 1.6), (1.0, 0.8)])
    ties(p, (-6.0,), -2.6)


def shin_boulder(p, grade):
    """A huge round guard over the knee and a round calf like a boulder, on a thin ankle."""
    strut(p, 2.9, 3.9, 1.6)
    front(p, "Primary", v((3.4, 7.2), (5.0, 3.6), (4.8, -1.4), (3.0, -4.8)), [(3.0, 1.4), (5.5, 2.8), (5.3, 2.8), (3.2, 1.4)])
    plating(p, grade, v((2.6, -4.6), (2.8, -8.4), (1.2, -13.0), (-1.0, -17.0)), [(3.4, 2.4), (5.4, 4.4), (4.0, 3.4), (2.2, 1.8)], FRONT, 0.3, SIDE)
    calf(p, grade, v((-0.8, -2.4), (-2.2, -7.0), (-2.6, -11.6), (-3.0, -15.6)), [(3.0, 1.8), (5.2, 4.6), (4.2, 3.6), (1.8, 1.2)])
    bar(p, (0, 3.4, -0.4), (0, 3.4, 3.2), 2.4, 1.8)
    ties(p, (-7.0,), -2.8)


def shin_twist(p, grade):
    """Long flames of metal that wind around the leg once."""
    strut(p, 2.6, 4.4, 1.3)
    knee_cap(p, 0.9, 1.3)
    a, b = at(0, 1.8, -2.2), at(0, -1.8, -17.6)
    p.turned(glow(grade), a, b, [(0, 1.8), (0.4, 2.6), (1, 1.9)], 22)
    for i in range(3):
        for j, (s, e, c) in enumerate(((0.0, 0.56, "Primary"), (0.44, 1.0, "Secondary"))):
            line, n = [], 5
            for k in range(n):
                t = s + (e - s) * k / (n - 1)
                angle = i * math.tau / 3 + t * 2.6 + j * 0.5
                o = Vector((math.sin(angle), math.cos(angle), 0))
                line.append(a.lerp(b, t) + o * (2.6 + 0.9 * math.sin(k / (n - 1) * math.pi)))
            mid = i * math.tau / 3 + (s + e) / 2 * 2.6 + j * 0.5
            o = Vector((math.sin(mid), math.cos(mid), 0))
            shell(p, c, line, [(0.3, 0.3), (1.7, 1.1), (2.0, 1.3), (1.6, 1.0), (0.2, 0.25)], o, side=o.cross(UP))


def shin_ribs(p, grade):
    """A spine at the back, and pairs of ribs that close around the light in front."""
    strut(p, 2.6, 4.2, 1.2)
    knee_shields(p)
    p.horn(glow(grade), [(0, 1.8, -2.4), (0, 1.0, -8.6), (0, -1.6, -17.0)], [1.7, 2.7, 1.5], 12)
    calf(p, grade, v((-1.8, 0.0), (-3.6, -6.4), (-4.2, -12.6), (-3.6, -17.0)), [(1.3, 1.0), (2.0, 1.9), (1.8, 1.7), (1.1, 1.0)], "Secondary", KEEL)
    for i in range(5):
        z = -2.4 - i * 2.8
        k, y = (0.82, 1.0, 1.0, 0.88, 0.72)[i], -0.5 * i
        for s in (1, -1):
            points = [at(s * 0.9, y - 3.2, z), at(s * 4.5 * k, y - 1.0, z - 0.2), at(s * 4.2 * k, y + 2.8 * k, z - 1.2), at(s * 0.7, y + 5.2 * k, z - 2.2)]
            shell(p, "Primary", points, [(0.8, 0.6), (1.0, 0.8), (1.0, 0.7), (0.35, 0.3)], SIDE * s, side=UP)
    ties(p, (-4.0, -10.0), -3.4)


def shin_gate(p, grade):
    """Two tall wings that rise from the ankle past the knee, like the halves of an open gate."""
    strut(p, 2.6, 3.4, 1.4)
    for s in (1, -1):
        line = [at(s * 3.9, 2.6, 11.6), at(s * 4.3, 1.6, 2.6), at(s * 4.0, 0.4, -7.0), at(s * 2.9, -1.4, -17.0)]
        shell(p, "Primary", line, [(0.3, 0.3), (2.6, 0.9), (3.9, 1.5), (2.6, 1.2)], SIDE * s, side=FRONT)
        line = [at(s * 4.4, -2.4, 6.8), at(s * 4.4, -3.4, -2.0), at(s * 3.5, -3.6, -13.4)]
        shell(p, "Accent", line, [(0.25, 0.25), (1.6, 0.8), (0.9, 0.6)], SIDE * s, side=FRONT)
    plating(p, grade, v((3.8, -2.0), (3.2, -7.0), (1.2, -12.6), (-0.8, -17.2)), [(1.7, 1.5), (2.4, 2.3), (2.4, 2.2), (1.9, 1.7)], FRONT, 0.3, SIDE)
    for z in (-3.4, -10.0):
        p.turned("Hardware", (-4.2, -0.4, z), (4.2, -0.4, z), [(0, 0.8), (0.05, 1.0), (0.95, 1.0), (1, 0.8)], 16)


def shin_orbit(p, grade):
    """A bright core between two broken shells that turn around it."""
    strut(p, 2.4, 4.0, 1.0)
    knee_blade(p, 8.2)
    p.horn(glow(grade), [(0, 1.8, -2.8), (0, 0.6, -9.4), (0, -2.0, -17.0)], [1.0, 2.9, 1.0], 14)
    # Three crescents, each one turned further around the core. A crescent is built from flat pieces that meet.
    for z, r, turn, c in ((-4.6, 4.2, 0.5, "Primary"), (-9.8, 4.7, 2.5, "Accent"), (-14.8, 4.2, 4.5, "Primary")):
        middle = at(0, 1.5 - (-z - 3) * 0.28, z)
        angles = [-2.1 + 0.6 * k for k in range(8)]
        line = [middle + Vector((math.sin(turn + a) * r, math.cos(turn + a) * r, a * 0.5)) for a in angles]
        wide = [2.7 * math.cos(a / 2.35 * math.pi / 2) ** 0.7 + 0.15 for a in angles]
        for q, u, m, n in zip(line, line[1:], wide, wide[1:]):
            out = ((q + u) / 2 - middle).normalized()
            shell(p, c, [q, (q + u) / 2 + out * 0.2, u], [(m, 0.7), ((m + n) / 2, 0.8), (n, 0.7)], out, side=UP, section=SQUARE)
        p.turned("Hardware", middle, line[3], [(0, 0.6), (1, 0.6)], 12)


# The second and the third design of each grade, from 1 to 12.
DESIGNS = {
    2: [
        (thigh_barrel, shin_pipes, w.foot_boot),
        (w.thigh_yoke, shin_leaves, w.foot_pad),
        (thigh_truss, shin_spring, w.foot_hoof),
        (w.thigh_fork, shin_runner, w.foot_runner),
        (w.thigh_stack, shin_wraps, w.foot_boot),
        (w.thigh_box, shin_counterweight, w.foot_two),
        (w.thigh_slim, shin_moon, w.foot_runner),
        (thigh_flutes, shin_pillar, w.foot_pad),
        (thigh_crest, shin_waves, w.foot_claws),
        (thigh_shards, shin_crystals, w.foot_hoof),
        (thigh_flutes, shin_column, w.foot_two),
        (w.thigh_guard, shin_hourglass, w.foot_claws),
    ],
    3: [
        (thigh_odd, shin_odd, w.foot_pad),
        (w.thigh_mass, shin_toolbox, w.foot_boot),
        (w.thigh_skirt, shin_slats, w.foot_two),
        (w.thigh_guard, shin_shield, w.foot_boot),
        (w.thigh_plate, shin_splints, w.foot_two),
        (thigh_truss, shin_drums, w.foot_pad),
        (thigh_cape, shin_banners, w.foot_two),
        (w.thigh_mass, shin_boulder, w.foot_hoof),
        (w.thigh_veil, shin_twist, w.foot_runner),
        (thigh_cape, shin_ribs, w.foot_hoof),
        (w.thigh_guard, shin_gate, w.foot_runner),
        (thigh_cups, shin_orbit, w.foot_claws),
    ],
}


def leg(name, grade, design):
    return w.build(name, grade, DESIGNS[design][grade - 1])
