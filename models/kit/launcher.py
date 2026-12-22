"""What the splash launchers share: 14 wide, 14 high, 28 deep, with the pivot in the middle, a tube thicker and shorter than any
cannon's, and round shells."""

import math

from mathutils import Vector

from kit.blend import FLAT, core, shells, side_mount, slots, spot
from kit.kit import box
from kit.weapon import tube

SIDE, INNER = 7.0, 4.0


def base(p, channel="Primary", strip="Glow", scratch="Secondary", back=-11.0, high=5.7, cuts=(-3.4, -2.0), front=5.4):
    """The black core with its light strip, the two plain shells and the mount. The theme goes in front, behind and on top."""
    with p.group("Black core with the light strip"):
        core(p, back, front + 0.6, 3.4, strip)
    with p.group("Upper and lower shell"):
        shells(p, [(-6.2, 3.9, high - 0.6), (-5.6, 3.9, high), (front - 1.2, 3.9, high), (front, 3.8, high - 0.8)], channel)
        slots(p, high - 0.02, cuts, 1.7)
    with p.group("Shared weapon mount"):
        side_mount(p, scratch, SIDE, INNER)


def barrel(p, channel, outside, wall, deep, sides=40, z=0.0, inside=None, floor=True):
    """An open tube. `outside` lists (y, radius) from the back to the mouth, and the inside ends at `deep`, or follows `inside`
    from the mouth to the back. Without a floor it is a ring."""
    y, r = outside[-1]
    inside = inside or [(y, r - wall), (deep, r - wall - 0.15)]
    tube(p, channel, [(a, b, b) for a, b in outside + inside], z, sides, floor)


def shell(p, channel, center, r, way=(0, 1, 0), band="Hardware", sides=24):
    """A round shell: a ball with a belt around it and a fuse on its nose."""
    c, w = Vector(center), Vector(way)
    steps = [math.pi * (i + 0.5) / 10 for i in range(10)]
    p.turned(channel, c - w * r, c + w * r, [((1 - math.cos(x)) / 2, math.sin(x) * r) for x in steps], sides)
    p.turned(band, c - w * r * 0.2, c + w * r * 0.2, [(0, r * 0.97), (0.15, r * 1.07), (0.85, r * 1.07), (1, r * 0.97)], sides)
    p.turned(band, c + w * r * 0.9, c + w * r * 1.18, [(0, r * 0.42), (0.5, r * 0.42), (0.7, r * 0.3), (1, r * 0.24)], 14)


def wrap(p, channel, ys, angle, wide, radius, thick=0.25, steps=6):
    """A stripe painted on a round drum. `angle` and `radius` give its middle and the drum's radius at each y."""
    rings = []
    for y in ys:
        a = [angle(y) + wide * (k / steps - 0.5) for k in range(steps + 1)]
        rings.append([tuple(spot(b, radius(y) + thick, y)) for b in a] + [tuple(spot(b, radius(y) - 0.3, y)) for b in reversed(a)])
    p.loft(channel, FLAT, rings)


def plate(p, channel, y0, y1, w, h, cut, chamfer=0.3, x=0.0, z=0.0):
    """A block across the gun with cut corners and flat chamfers at both ends."""
    c = chamfer
    rings = [(y0, c), (y0 + c, 0), (y1 - c, 0), (y1, c)]
    p.loft(channel, FLAT, [[(a + x, y, b + z) for a, b in box(-w + d, -h + d, w - d, h - d, cut)] for y, d in rings])
