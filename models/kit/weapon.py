"""What all side-mounted weapons share: planes to draw on, the pivot between its two cheeks, and open barrels."""

import math

from mathutils import Matrix

from kit.kit import box, frame


def right(x, y=0, z=0):
    return frame((x, y, z), (0, 1, 0), (0, 0, 1))


def left(x, y=0, z=0):
    """Counts backwards: a point 3 studs in front is at -3."""
    return frame((x, y, z), (0, -1, 0), (0, 0, 1))


def top(z, y=0, x=0):
    return frame((x, y, z), (1, 0, 0), (0, 1, 0))


def bottom(z, y=0, x=0):
    return frame((x, y, z), (-1, 0, 0), (0, 1, 0))


def cross(y, x=0, z=0):
    """A cross-section, seen from behind. The piece grows towards the back."""
    return frame((x, y, z), (1, 0, 0), (0, 0, 1))


def front(y, x=0, z=0):
    """The same from the front. The piece grows towards the muzzle."""
    return frame((x, y, z), (-1, 0, 0), (0, 0, 1))


def around(a, r, y):
    """A plane on the outside of a round barrel, at an angle from its right side."""
    x, z = math.cos(a), math.sin(a)
    return frame((x * r, y, z * r), (0, 1, 0), (-z, 0, x))


def flip(points, s):
    """The same outline for the upper rail (1) or the lower one (-1)."""
    return points if s > 0 else [(a, -b) for a, b in reversed(points)]


def out(s):
    return top if s > 0 else bottom


SIDES = ((right, 1), (left, -1))


def cheeks(p, left_plate, right_plate, chips=(2, 1), side=5.0, inner=2.35, ring=4.2):
    """The bearing on the left, the clutch on the right, and the plate around each. `side` is half the width of the block,
    and `inner` is where the plates start."""
    p.mount(-side, -inner - 0.35)
    p.ring_of_bolts(left(-inner - 0.67), ring, 10, 0, 0.26, turn=0.31)
    p.slab("Primary", left(-inner), p.chipped(left_plate, chips[0]), 0.67, 0.27)
    p.slab("Primary", right(inner), p.chipped(right_plate, chips[1]), 0.67, 0.27)
    p.clutch(inner + 0.6, side - 0.25)


def breech_cap(p, y, r, bolts, count=8, back=-24.0, z=0.0):
    """The stepped plug at the back end, inside a ring of bolts."""
    steps = [(0, r), (0.2, r * 1.05), (0.5, r * 1.05), (0.6, r * 0.8), (0.9, r * 0.8), (1, r * 0.65)]
    p.turned("Hardware", (0, y, z), (0, back, z), steps, 24)
    p.ring_of_bolts(cross(y, 0, z), bolts, count, 0, 0.28)


def flank(p, x, outline, depth, channel="Primary", **kw):
    """The same armor on both sides. The outline counts forwards on both."""
    p.armor(channel, right(x), outline, depth, **kw)
    p.armor(channel, left(-x), [(-a, b) for a, b in reversed(outline)], depth, **kw)


def flank_slab(p, channel, x, outline, depth, chamfer=0.16):
    p.slab(channel, right(x), outline, depth, chamfer)
    p.slab(channel, left(-x), [(-a, b) for a, b in reversed(outline)], depth, chamfer)


def _ring(station, z, sides):
    y, w, h = station[:3]
    if sides:
        return [(math.cos(2 * math.pi * i / sides) * w, y, math.sin(2 * math.pi * i / sides) * h + z) for i in range(sides)]
    cut = station[3] if len(station) > 3 else 0.9
    return [(a, y, b + z) for a, b in box(-w, -h, w, h, cut)]


def tube(p, channel, stations, z=0.0, sides=0, caps=True):
    """An open barrel. Each station is (y, half width, half height, cut corner). Go forward on the outside and back on the
    inside. With `sides` it is round. Without `caps` it is a sleeve that you can look through."""
    p.loft(channel, Matrix.Identity(4), [_ring(s, z, sides) for s in stations], caps)


def collar(p, channel, y0, y1, w, h, thick, cut=0.9, z=0.0, sides=0, chamfer=0.12):
    """A ring around a barrel of that size."""
    c, t = chamfer, thick
    steps = [(y0, 0), (y0, t - c), (y0 + c, t), (y1 - c, t), (y1, t - c), (y1, 0)]
    grow = 0.0 if sides else 0.4
    rings = [_ring((y, w + d, h + d, cut + d * grow), z, sides) for y, d in steps]
    p.loft(channel, Matrix.Identity(4), rings, caps=False)
