"""What the pieces of every punching arm share. See kit/punch.py for how they fit together."""

import math

from mathutils import Vector

from kit.kit import box, frame
from kit.shell import FLAT, SECTION, plating, shell

SIDE, FRONT, UP = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
UPPER, FORE = 21.0, 27.0  # from joint to joint
half = math.pi / 2


def at(x, y, z):
    return Vector((x, y, z))


def bar(p, a, b, w, d, channel="Hardware"):
    a, b = Vector(a), Vector(b)
    p.loft(channel, FLAT, [[(q.x + x, q.y + y, q.z) for x, y in box(-w, -d, w, d, 0.35)] for q in (a, b)])


def hub(p, middle, half, r, cap="Accent"):
    """A round joint across the arm, with a bolted cap on both ends."""
    middle = Vector(middle)
    for s in (1, -1):
        p.turned("Hardware", middle, middle + SIDE * (s * half), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86), (1, r * 0.57), (0.92, r * 0.5)], 32)
        p.ring_of_bolts(frame(middle + SIDE * (s * (half - 0.18)), FRONT * s, UP), r * 0.72, 8, 0.05, 0.28)
        p.turned(cap, middle + SIDE * (s * half * 0.84), middle + SIDE * (s * (half + 0.02)), [(0, r * 0.46), (0.85, r * 0.46), (1, r * 0.38)], 24)


def around(p, channel, angle, points, sizes, section=SECTION, start=0.0, end=1.0):
    """A shell on one side of the arm. The angle goes from the front (0) to the right. The points are (how far out, up)."""
    o = Vector((math.sin(angle), math.cos(angle), 0))
    return shell(p, channel, [Vector((0, 0, z)) + o * r for r, z in points], sizes, o, start, end, o.cross(UP), section)


def armored(p, grade, angle, points, sizes, section=SECTION, lift=1.0):
    """The same, cut the way the grade is."""
    o = Vector((math.sin(angle), math.cos(angle), 0))
    return plating(p, grade, [Vector((0, 0, z)) + o * r for r, z in points], sizes, o, lift, o.cross(UP), section)
