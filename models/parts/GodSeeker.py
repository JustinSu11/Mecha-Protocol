"""All-Seeing: the God seeker. One wide-open eye at the foot of the antenna, under lids of marble, with a wing folded behind it."""

import math

from mathutils import Matrix

from kit.kit import Part, box
from kit.seeker import base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, collar, cross, flank, top

GRADE = "God"
GLOW = "#ffe08a"


def almond(w, h, steps=7):
    """The outline of an eye."""
    upper = [(w * math.cos(math.pi * i / steps), h * math.sin(math.pi * i / steps) ** 1.2) for i in range(steps + 1)]
    return upper + [(x, -y * 0.85) for x, y in reversed(upper[1:-1])]


def build():
    p = Part("GodSeeker", (8, 20, 8), seed=1011)
    base(p, "Long leash", PLATE, [(math.cos(math.tau * (i + 0.5) / 16) * 3.98, math.sin(math.tau * (i + 0.5) / 16) * 3.98) for i in range(16)], (0, 0))
    # The eye, on both sides of the breech: marble, a gold rim, the light, and a square pupil.
    for side, sign in SIDES:
        place = side(1.45 * sign) @ Matrix.Translation((-6.3 * sign, 0.35, 0))
        # It starts a little behind the lashes, because two faces in one plane turn black.
        p.slab("Primary", place @ Matrix.Translation((0, 0, -0.02)), almond(3.1, 2.9), 1.17, 0.25)
        p.band("Accent", place, almond(2.75, 2.1), 0, 0.42, 1.1, 0.5)
        p.slab("Glow", place, almond(2.35, 1.65), 1.3, 0.1)
        p.slab("Accent", place, box(-0.72, -0.72, 0.72, 0.72, 0.1), 1.6, 0.12)
        p.slab("Primary", place, box(-0.42, -0.42, 0.42, 0.42, 0.06), 1.72, 0.08)
        # Lashes, like the rays of a sun.
        for i in range(7):
            a = math.pi * (0.12 + 0.76 * i / 6)
            at = place @ Matrix.Rotation(a, 4, "Z")
            near = math.hypot(math.cos(a) * 2.5, math.sin(a) * 2.2)
            far = near + 0.75 + 0.25 * (i % 2)
            p.slab("Accent", at, [(near + 0.03, -0.2), (far, -0.04), (far, 0.04), (near + 0.03, 0.2)], 1.45, 0.03)
        # A wing folded under the eye, its feathers to the back.
        for k in range(4):
            z = -1.5 - k * 0.52
            path = [(sign * 2.6, -3.2 + k * 0.3, z), (sign * (3.1 - k * 0.2), -5.8, z - 0.25), (sign * (2.6 - k * 0.2), -9.4 + k * 0.6, z + 0.1)]
            p.horn("Primary", path, [0.5, 0.48, 0.07], 6, 0.5, (0, 0, 1))
    # The roof and the belly, as slim marble with gold edges.
    p.armor("Primary", top(2.5), [(-1.6, -3.4), (1.6, -3.4), (1.6, 0.4), (0.7, 1.7), (-0.7, 1.7), (-1.6, 0.4)], 0.45, rivets=False)
    p.armor("Primary", bottom(-2.5), [(-1.5, -8.2), (1.5, -8.2), (1.5, 0.2), (0.6, 1.6), (-0.6, 1.6), (-1.5, 0.2)], 0.7, rivets=False)
    # A column for a barrel jacket: flutes between two gold rings.
    p.turned("Primary", (0, 3.0, 0), (0, 4.2, 0), [(0, 1.5), (0.3, 1.85), (0.7, 1.85), (1, 1.5)], 28)
    for i in range(10):
        a = math.tau * i / 10
        p.turned("Primary", (math.cos(a) * 1.05, 4.0, math.sin(a) * 1.05), (math.cos(a) * 0.95, 7.2, math.sin(a) * 0.95), [(0, 0.26), (1, 0.22)], 10)
    for y in (4.05, 6.9):
        collar(p, "Accent", y, y + 0.5, 1.05, 1.05, 0.4, sides=28, chamfer=0.12)
    for s in (1, -1):
        p.horn("Accent", [(s * 1.4, 3.6, -0.9), (s * 2.5, 5.6, -1.5), (s * 2.1, 8.6, -0.7)], [0.42, 0.4, 0.05], 6, 0.5, (0, 0, 1))
    flank(p, 1.45, [(0.5, -0.8), (3.2, -0.6), (3.2, 0.6), (0.5, 0.8)], 0.3, rivets=False, trim="Primary")
    p.slab("Primary", cross(2.9), box(-1.9, -1.5, 1.9, 1.5, 0.6), 1.2, 0.25, both=True)
    return p
