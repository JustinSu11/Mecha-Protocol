"""What the ram plates share: the carrier behind the blade, and curved or slanted blades to put on it."""

import math

from mathutils import Vector

from kit.block import BACK, on
from kit.kit import frame
from kit.panel import pad


def carrier(p):
    """Behind a ram plate of 24 x 16 x 8: the pad, a hub and two tubes with four lugs. It ends 0.8 studs behind the middle.
    It is the same on every ram plate, so add nothing else to Secondary and Hardware."""
    p.shared = {"Secondary", "Hardware"}
    pad(p, on(BACK, 4.0), 3.5, 1.4)
    p.turned("Secondary", (0, -2.9, 0), (0, -1.0, 0), [(0, 2.9), (0.3, 2.9), (0.45, 2.4), (1, 2.2)], 16)
    for z in (4.6, -4.6):
        steps = [(0, 0.7), (0.02, 0.95), (0.06, 0.95), (0.07, 0.75), (0.93, 0.75), (0.94, 0.95), (0.98, 0.95), (1, 0.7)]
        p.turned("Secondary", (-9.6, -2.1, z), (9.6, -2.1, z), steps, 12)
        for x in (7.0, -7.0):
            p.turned("Secondary", (x * 0.2, -2.1, z * 0.25), (x, -2.1, z), [(0, 0.6), (1, 0.6)], 8)
            lug = [(0, 1.15), (0.45, 1.15), (0.5, 0.85), (0.85, 0.85), (1, 0.6)]
            p.turned("Hardware", (x, -3.2, z), (x, -0.8, z), lug, 12)


def sheet(p, channel, x0, x1, surface, thick=0.5, low=0.0, high=1.0, rows=10, columns=1, back=None):
    """A bent plate from x0 to x1. `surface(x, t)` gives (y, z) of its front, and t goes from 0 at the bottom to 1 at the top.
    With `back` it is solid from that y on, and `thick` doesn't count."""
    rings = []
    for i in range(columns + 1):
        x = x0 + (x1 - x0) * i / columns
        front = [surface(x, low + (high - low) * k / rows) for k in range(rows + 1)]
        ring = [(x, y, z) for y, z in front]
        ring += [(x, y - thick if back is None else back, z) for y, z in reversed(front)]
        rings.append(ring)
    p.loft(channel, frame((0, 0, 0), (1, 0, 0), (0, 1, 0)), rings)


def skin(surface, x, t, lift=0.0):
    """A plane that lies on a bent plate. Its height goes out of the front."""
    point = lambda a, b: Vector((a, *surface(a, b)))
    u, v = point(x - 0.05, t) - point(x + 0.05, t), point(x, t + 0.01) - point(x, t - 0.01)
    m = frame(point(x, t), u, v - u * (v.dot(u) / u.dot(u)))
    m.translation += m.to_3x3() @ Vector((0, 0, lift))
    return m


def side(x):
    """The plane of a cut through the blade at x: y is right and z is up, and the piece grows to the right of the mech."""
    return frame((x, 0, 0), (0, 1, 0), (0, 0, 1))


def wing(s, inner, outer):
    """One slanted half of a wedge. s is 1 for the right and -1 for the left. `inner` and `outer` are (x, y) of its two ends.
    Draw on it with `half`, with x from the inner end outward."""
    a, b = Vector((s * inner[0], inner[1], 0)), Vector((s * outer[0], outer[1], 0))
    return frame(a, (a - b) * s, (0, 0, 1))


def half(outline, s):
    """An outline for `wing`, drawn with x from the inner end outward."""
    return [(-x, y) for x, y in reversed(outline)] if s > 0 else list(outline)


def spike(p, tip, length, r, channel="Accent"):
    """A forged spike on a collar that points to the front. It has eight flat sides from the hammer."""
    x, y, z = tip
    steps = [(0, r * 1.35), (0.14, r * 1.35), (0.2, r), (0.28, r), (0.31, r * 1.12), (0.36, r * 1.12), (0.4, r * 0.9), (1, 0.08)]
    p.turned(channel, (x, y - length, z), tip, steps, 8)
