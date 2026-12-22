"""What the plates, ram plates and shields in the Robocraft blend share: a black backing, a light strip, solid blocks that are
drawn from above, and a few outlines.

Everything here is drawn as a player sees it from the front: x to the right, y up and z toward the player."""

import math

from mathutils import Vector

from kit.block import FRONT, on
from kit.kit import box
from kit.panel import bracket


def at(x, y, z):
    return FRONT @ Vector((x, y, z))


def disc(r, n=24, x=0.0, y=0.0, turn=0.0, high=1.0):
    """A round outline. `high` squeezes it."""
    return [(x + math.cos(turn + math.tau * i / n) * r, y + math.sin(turn + math.tau * i / n) * r * high) for i in range(n)]


def rod(p, channel, a, b, r, sides=12, collar=1.35):
    """A round bar with a collar at both ends."""
    a, b = at(*a), at(*b)
    e = min(0.45 / (b - a).length, 0.2)
    p.turned(channel, a, b, [(0, r * collar * 0.9), (e * 0.2, r * collar), (e, r * collar), (e, r), (1 - e, r), (1 - e, r * collar), (1 - e * 0.2, r * collar), (1, r * collar * 0.9)], sides)


def tube(p, channel, points, radii, sides=10, flat=1.0, wide=None):
    """`horn`, drawn from the front."""
    p.horn(channel, [at(*v) for v in points], radii, sides, flat, None if wide is None else FRONT.to_3x3() @ Vector(wide))


def lamp(p, x, y, z, r, rim="Accent", deep=0.8, channel="Glow"):
    """A round lamp that looks at the player: a rim, and a domed glass that sits a little back."""
    p.turned(rim, at(x, y, z), at(x, y, z + deep), [(0, r * 1.15), (0.75, r * 1.22), (1, r * 1.1), (1, r * 0.9), (0.6, r * 0.88)], 20)
    p.turned(channel, at(x, y, z), at(x, y, z + deep * 0.9), [(0, r * 0.9), (0.6, r * 0.88), (0.85, r * 0.55), (1, r * 0.1)], 20)


def strip(p, points, wide=0.4, z=0.0, channel="Glow", high=0.25):
    """A thin line of light along a path. Grades 1 to 3 have no light, so theirs is bare metal."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        d = Vector((x1 - x0, y1 - y0)).normalized() * wide / 2
        ring = [(x0 - d.x + d.y, y0 - d.y - d.x), (x1 + d.x + d.y, y1 + d.y - d.x), (x1 + d.x - d.y, y1 + d.y + d.x), (x0 - d.x - d.y, y0 - d.y + d.x)]
        p.slab(channel, on(FRONT, z), ring, high, 0.05)


def stack(p, channel, levels):
    """A solid block that is drawn from above. `levels` lists (y, outline), and an outline lists (x, z)."""
    p.loft(channel, FRONT, [[(x, y, z) for x, z in outline] for y, outline in levels])


def bow(half, side, nose, flat=1.0, back=-0.9):
    """The outline of a wedge from above: half as wide, `side` deep at its ends and `nose` deep in the middle."""
    return [(-half, back), (half, back), (half, side), (flat, nose), (-flat, nose), (-half, side)]


def backing(p, half=9.4, cut=2.0):
    """Behind a plate: the bracket, and the black core that shows in every gap of the armor."""
    bracket(p)
    p.shared = set()
    with p.group("Black backing"):
        p.slab("Hardware", on(FRONT, -0.6), box(-half, -half, half, half, cut), 0.95, 0.15, both=True)


def sphere(center, r, a, b, high=1.0, deep=1.0):
    """A point on a ball: `a` goes to the right and `b` up, both 0 in the middle of its front."""
    x, y, z = center
    return Vector((x + math.sin(a) * math.cos(b) * r, y + math.sin(b) * r * high, z + math.cos(a) * math.cos(b) * r * deep))


def crust(p, channel, surface, rows, thick, steps=6):
    """A curved plate that lies on a surface. `rows` lists (v, u from, u to), and `surface(u, v, out)` gives a point."""
    rings = []
    for v, u0, u1 in rows:
        us = [u0 + (u1 - u0) * i / steps for i in range(steps + 1)]
        rings.append([tuple(surface(u, v, thick)) for u in us] + [tuple(surface(u, v, -0.4)) for u in reversed(us)])
    p.loft(channel, FRONT, rings)
