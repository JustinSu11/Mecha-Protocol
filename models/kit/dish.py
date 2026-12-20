"""What the shields share: the base that every emitter stands on, and dishes made of separate leaves."""

import math

from mathutils import Matrix, Vector

from kit.block import BOTTOM, TOP, on
from kit.kit import frame
from kit.panel import pad


def base(p):
    """Under a shield of 14 x 14 x 14: the pad, a round foot with four braces and a collar. An emitter has to reach down to
    z = -2.6, inside 3 studs from the middle. It is the same on every shield, so add nothing else to Secondary and Hardware."""
    p.shared = {"Secondary", "Hardware"}
    pad(p, on(BOTTOM, 7.0), 3.6, 1.4)
    foot = [(0, 4.2), (0.12, 4.7), (0.4, 4.7), (0.5, 4.2), (0.55, 3.3), (1, 2.9)]
    p.turned("Secondary", (0, 0, -6.0), (0, 0, -3.1), foot, 20)
    p.turned("Hardware", (0, 0, -3.5), (0, 0, -2.4), [(0, 3.3), (0.15, 3.5), (0.6, 3.5), (0.75, 3.1), (1, 3.0)], 20)
    for turn in range(4):
        spin = Matrix.Rotation(math.pi * (turn + 0.5) / 2, 4, "Z")
        brace = spin @ frame((0, 0.45, 0), (1, 0, 0), (0, 0, 1))
        p.slab("Secondary", brace, [(2.5, -5.9), (6.2, -5.9), (6.2, -5.0), (3.4, -3.4), (2.5, -3.4)], 0.9, 0.15, both=True)
        p.slab("Hardware", on(TOP, -5.2) @ spin, [(5.0, -0.8), (6.5, -0.8), (6.5, 0.8), (5.0, 0.8)], 0.45, 0.12, both=True)


def aim(origin, up=0.0):
    """The plane of an emitter that looks to the front, and `up` radians above it. Its height goes to where it looks."""
    return frame(origin, (-1, 0, 0), (0, -math.sin(up), math.cos(up)))


def spot(r, a, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def leaf(p, channel, place, r0, r1, a0, a1, bowl, thick=0.4, steps=6, columns=5):
    """One leaf of a dish, between two radii and two angles. `bowl(r)` is how high the dish is at a radius."""
    angles = [a0 + (a1 - a0) * k / columns for k in range(columns + 1)]
    rings = []
    for i in range(steps + 1):
        r = r0 + (r1 - r0) * i / steps
        front = [tuple(spot(r, a, bowl(r))) for a in angles]
        rings.append(front + [tuple(spot(r, a, bowl(r) - thick)) for a in reversed(angles)])
    p.loft(channel, place, rings)


def rib(p, channel, place, a, r0, r1, bowl, wide=0.4, high=0.3, low=0.5):
    """A straight rib across a dish at the angle a. It stands `high` over the front and `low` behind it."""
    at = place @ Matrix.Rotation(a, 4, "Z") @ frame((0, wide / 2, 0), (1, 0, 0), (0, 0, 1))
    points = [r0 + (r1 - r0) * i / 5 for i in range(6)]
    p.slab(channel, at, [(r, bowl(r) - low) for r in points] + [(r, bowl(r) + high) for r in reversed(points)], wide, 0.08, both=True)


def strut(p, a, b, r):
    """A cylinder and its rod in colors of their own. `piston` would change the shared Hardware."""
    a, b = Vector(a), Vector(b)
    middle = a.lerp(b, 0.55)
    p.turned("Accent", a, middle, [(0, r * 0.7), (0.05, r), (0.8, r), (0.84, r * 1.2), (0.96, r * 1.2), (1, r * 0.8)], 14)
    p.turned("Primary", middle, b, [(0, r * 0.5), (0.8, r * 0.5), (0.84, r * 0.9), (0.96, r * 0.9), (1, r * 0.6)], 12)
