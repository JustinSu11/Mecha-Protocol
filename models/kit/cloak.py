"""The outline that all cloaking parts of grades 1 to 6 share: two cupped shells of upright, overlapping slats that half close around a round
dark lens. Players know the part by the tall slit with the lens in it and by the notch between the shells.
The block is 14 x 14 x 14 and the mech is at -z. The lens looks to the front (+y) and to the back (-y)."""

import math

from mathutils import Vector

# Each slat: which shell (1 = right, -1 = left), its first and last angle in degrees from the shell's middle, how far it lies outside the
# next one, and its lower and upper end. The slats lie over each other like feathers, from the front to the back.
SLATS = [
    (side, first, first + 37, 0.42 * lift, low, high)
    for side in (1, -1)
    for first, lift, low, high in ((-62, 0, -4.6, 5.0), (-32, 1, -5.0, 6.6), (-3, 1, -5.0, 6.6), (27, 0, -4.6, 5.0))
]
# The lens and its ring: middle, how far the glass and the ring reach, and how thick it is.
LENS = Vector((0, 0, 1.0))
GLASS, RING, DEEP = 3.1, 4.1, 3.0
# Half the width of the dark foot plate, and its lower and upper side.
FOOT = 5.2, -7.0, -5.3
# The two rails that the slats slide on, just inside of them.
RAILS = -3.6, 3.8


def radius(z):
    """How far the shells are from the middle at the height z: narrow at the foot, widest above the lens, a little closed at the end."""
    k = (z + 5) / 12
    return 4.75 + 1.65 * math.sin(math.pi * min(1, max(0, k)) ** 0.8 * 0.72)


def shell(side, deg, z, lift=0.0):
    """The point of a shell at an angle from its middle, in degrees, and a height."""
    a = math.radians(deg)
    r = radius(z) + lift
    return Vector((side * math.cos(a) * r, math.sin(a) * r, z))


def slat(k, lift=0.0):
    """The outside of slat k as a surface P(u, v): u runs along the shell, v from the foot to the end. Works with `torn` of the grade 1 kit
    and with everything else that takes a surface. The upper end is rounded towards the slit."""
    side, a, b, out, low, high = SLATS[k]

    def point(u, v):
        deg = a + (b - a) * (u if side > 0 else 1 - u)
        top = high - 1.7 * max(0.0, (abs(deg) - 25) / 37) ** 1.5
        return shell(side, deg, low + (top - low) * v, out + 0.5 * (u if side > 0 else 1 - u) + lift)

    return point
