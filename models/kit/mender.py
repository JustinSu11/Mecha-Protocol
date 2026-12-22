"""What the repair beams share. None of them has a barrel: the front is an emitter, so nobody takes it for a gun. The core, the
shells and the mount are the ones of the seekers."""

import math

from mathutils import Vector

from kit.blend import FLAT, spot
from kit.kit import box
from kit.weapon import tube

HOOPS = (5.3, 7.2, 8.8)  # where the long rod goes through its focusing rings


def coil(p, channel, y0, y1, r, count, core=1.2, sides=30):
    """Fat windings around a core, between two flanges."""
    p.turned("Hardware", (0, y0 - 0.3, 0), (0, y1 + 0.3, 0), [(0, core), (1, core)], 20)
    step = (y1 - y0) / count
    for i in range(count):
        a = y0 + step * i
        steps = [(0.06, core - 0.1), (0.06, r - 0.22), (0.2, r), (0.8, r), (0.94, r - 0.22), (0.94, core - 0.1)]
        p.turned(channel if isinstance(channel, str) else channel[i % len(channel)], (0, a, 0), (0, a + step, 0), steps, sides)


def fork(p, channel, base="Hardware", y=6.5, r=2.1, tip=0.75, thick=0.45, end=9.85, count=3):
    """Prongs that lean in around whatever glows between them. The front stays closed."""
    p.turned(base, (0, y - 0.3, 0), (0, y + 0.6, 0), [(0, r - 0.35), (0.2, r), (0.7, r), (1, r - 0.5)], 28)
    for i in range(count):
        a = math.tau * i / count + math.pi / 2
        points = [spot(a, d, t) for d, t in ((r - 0.5, y + 0.2), (r + 0.1, y + 1.3), (r - 0.3, end - 0.75), (tip, end))]
        p.horn(channel, points, [thick, thick * 0.95, thick * 0.8, thick * 0.35], 8, 0.75, (-math.sin(a), 0, math.cos(a)))


def rod(p, channel, r=0.42, tip=10.0):
    """The long rod of a long beam, closed at its end."""
    p.turned(channel, (0, 4.0, 0), (0, tip, 0), [(0, 1.3), (0.1, 1.3), (0.15, 0.85), (0.2, r), (0.88, r * 0.82), (0.9, r * 1.35), (0.96, r * 1.4), (1, r * 0.7)], 20)


def trumpet(p, channel, outside, wall=0.4, deep=7.6, floor=1.5, sides=36):
    """A wide mouth. `outside` lists (y, radius) from the back to the front."""
    y, r = outside[-1]
    tube(p, channel, [(a, b, b) for a, b in [*outside, (y, r - wall), (deep, floor)]], sides=sides)


def ingot(p, channel, rings, cut=0.5):
    """A block with cut corners that changes its size along the gun. `rings` lists (y, half width, low, high)."""
    p.loft(channel, FLAT, [[(a, y, b) for a, b in box(-w, lo, w, hi, min(cut, w * 0.6, (hi - lo) * 0.4))] for y, w, lo, hi in rings])


def lump(p, channel, rings, sides=11, rough=0.12):
    """Raw rock around the gun: rings of (y, radius) whose corners sit at uneven places."""
    turns = [p.random.uniform(-0.12, 0.12) for _ in range(sides)]
    out = []
    for y, r in rings:
        out.append([tuple(spot(math.tau * i / sides + turns[i], r * (1 - p.random.uniform(0, rough)), y)) for i in range(sides)])
    p.loft(channel, FLAT, out)


def crystal(p, channel, a, b, r, sides=6):
    """One crystal from its root to its point."""
    p.turned(channel, Vector(a), Vector(b), [(0, r * 0.85), (0.62, r), (1, 0.03)], sides)
