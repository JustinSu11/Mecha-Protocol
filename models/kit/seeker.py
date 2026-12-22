"""What the seekers share: 8 wide, 8 high and 20 deep, a barrel on the middle line, and a sensor that looks for a target.

The mount fills the sides in the middle. So the theme goes behind 4.3 studs, in front of them, and on the narrow top."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT, core, scars, shells, slots
from kit.kit import box, frame
from kit.small import INNER, PLATE, pivot
from kit.weapon import collar, cross, left, right, tube

EYE = (2.55, 2.45)  # the sensor beside the barrel: right and up
CELL = 0.82  # the size of one cell of the honeycomb


def base(p, channel="Primary", strip="Glow", scratch="Secondary", high=3.45, cuts=(-3.2, -2.3), back=-8.8):
    """The black core with its light strip, the two plain shells and the mount."""
    with p.group("Black core with the light strip"):
        core(p, back, 5.0, 1.5, strip)
    with p.group("Upper and lower shell"):
        shells(p, [(-4.5, 1.66, high - 0.7), (-3.9, 1.66, high), (3.5, 1.66, high), (4.4, 1.6, high - 0.8)], channel, 0.45)
        slots(p, high - 0.02, cuts, 0.75)
    with p.group("Shared small mount"):
        pivot(p, PLATE, box(-3.3, -3.8, 2.7, 3.8, 1.3), (2, 2))
        for place in (right(INNER - 1.0), left(1.0 - INNER)):
            p.slab("Hardware", place, box(-2, -2, 2, 2), 1.2, 0.1)
        face = INNER + 0.67
        for points, wide in (([(-3.1, 1.4), (-3.1, 2.3), (-2.0, 3.4), (-0.9, 3.4)], (0, -0.7, 0.7)), ([(2.4, -1.4), (2.4, -2.5), (1.4, -3.5), (0.3, -3.5)], (0, 0.7, -0.7))):
            p.bent("Accent", [right(face + 0.02) @ Vector((a, b, 0)) for a, b in points], [0.42] * 4, 0.24, wide, 0.08)
        scars(p, frame((face, -2.7, -0.9), (0, 0, 1), (0, -1, 0)), 1.0, 0.12, 4, scratch)


def barrel(p, channel, outside, bore, deep=5.0, sides=24):
    """An open barrel. `outside` lists (y, radius) from the back to the muzzle at 10."""
    tube(p, channel, [(y, r, r) for y, r in outside + [(10, bore + 0.05), (deep, bore)]], sides=sides)


def eye(p, rim="Hardware", hood="Accent"):
    """The eye of a plain seeker: a hooded tube on an arm, with a lens."""
    x, z = EYE
    with p.placed(Matrix.Translation((x, 0, z))):
        tube(p, rim, [(y, w, w) for y, w in ((3.5, 0.85), (3.8, 1.1), (6.4, 1.1), (6.7, 1.28), (8.3, 1.28), (8.5, 1.2), (8.5, 1.0), (7.0, 0.95))], sides=26)
        collar(p, hood, 7.1, 7.7, 1.26, 1.26, 0.18, sides=26, chamfer=0.05)
        p.turned("Glow", (0, 6.9, 0), (0, 8.2, 0), [(0, 1.0), (0.45, 0.98), (0.7, 0.8), (0.88, 0.5), (1, 0.12)], 24)
    arm(p, rim)


def arm(p, channel="Hardware", y=4.9, deep=1.1):
    """What holds the eye beside the barrel."""
    x, z = EYE
    p.slab(channel, cross(y), [(0.9, 0.6), (1.5, 0.4), (x + 0.5, z - 0.6), (x - 0.5, z + 0.5), (0.9, 2.3)], deep, 0.12, both=True)


def bowl(p, channel, outside=((3.9, 2.0), (4.4, 2.8), (5.6, 3.2), (7.5, 3.35), (7.7, 3.25)), wall=0.35):
    """The dark bowl behind a wide eye."""
    y, r = outside[-1]
    inside = [(y, r - wall), (5.6, 2.8), (4.9, 2.2)]
    tube(p, channel, [(a, b, b) for a, b in [*outside, *inside]], sides=40)


def spots():
    """The middles of the 19 small muzzles, the middle one first."""
    step = CELL * math.sqrt(3)
    found = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i + j) <= 2:
                found.append((step * math.cos(math.pi / 6) * (i + j), step * (0.5 * i - 0.5 * j)))
    return sorted(found, key=lambda s: round(math.hypot(*s), 3))


def cell(p, channel, x, z, end=10.0, start=6.9, lit=False, bore=0.5):
    """One muzzle of a honeycomb. A lit one has its light deep inside."""
    with p.placed(Matrix.Translation((x, 0, z))):
        steps = [(start, CELL - 0.06), (end - 0.3, CELL - 0.06), (end, CELL - 0.2), (end, bore), (start + 0.4, bore - 0.04)]
        tube(p, channel, [(y, w, w) for y, w in steps], sides=6)
        if lit:
            p.turned("Glow", (0, start + 0.35, 0), (0, start + 1.3, 0), [(0, bore - 0.02), (1, bore - 0.04)], 6)


def antenna(p, boom="Hardware", rods="Hardware", tip=9.4):
    """The antenna of a long leash: a boom over the barrel, with four rods across it that get shorter to the front."""
    p.turned(boom, (0, -2.6, 3.62), (0, tip, 3.62), [(0, 0.2), (0.02, 0.28), (0.98, 0.28), (1, 0.18)], 10)
    for i in range(4):
        y, long = 4.6 + i * 1.45, 3.5 - i * 0.55
        p.turned(rods, (-long, y, 3.62), (long, y, 3.62), [(0, 0.12), (0.02, 0.24), (0.08, 0.24), (0.09, 0.15), (0.45, 0.15), (0.46, 0.36), (0.54, 0.36), (0.55, 0.15), (0.91, 0.15), (0.92, 0.24), (0.98, 0.24), (1, 0.12)], 10)
    p.slab(boom, right(-0.25), [(4.3, 0.7), (5.3, 0.7), (5.05, 3.6), (4.55, 3.6)], 0.5, 0.08, both=True)


def block(p, channel, y0, y1, w, z0, z1, cut=0.6, chamfer=0.25, x=0.0):
    """A block across the gun with cut corners and flat chamfers at both ends."""
    c = chamfer
    rings = [(y0, c), (y0 + c, 0), (y1 - c, 0), (y1, c)]
    p.loft(channel, FLAT, [[(a + x, y, b) for a, b in box(-w + d, z0 + d, w - d, z1 - d, cut)] for y, d in rings])
