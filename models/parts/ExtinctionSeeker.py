"""Carrion Swarm: the Extinction seeker. A nest of red cells in the mouth of a carcass: a spine, bare ribs and the last scraps of its hide."""

import math

from kit.kit import Part, box
from kit.seeker import base, cells
from kit.small import PLATE
from kit.weapon import SIDES, bottom, flank, right

GRADE = "Extinction"
GLOW = "#d8402a"

# The cells without a light. The middle one has to stay open.
DARK = (0, 3, 6, 8, 11, 12, 15, 17)


def build():
    p = Part("ExtinctionSeeker", (8, 20, 8), seed=1010)
    base(p, "Swarm", PLATE, [(-3.95, -2.3), (-2.3, -3.95), (2.3, -3.95), (3.95, -2.3), (3.95, 2.3), (2.3, 3.95), (-2.3, 3.95), (-3.95, 2.3)], (2, 2))
    for i, (x, z) in enumerate(cells()):
        if i not in DARK:
            p.turned("Glow", (x, 7.1, z), (x, 9.65 - 0.2 * (i % 3), z), [(0, 0.47), (0.9, 0.47), (1, 0.3)], 6)
    # The spine on the roof, with a thorn on each bone.
    for k in range(9):
        y = -8.4 + k * 1.45
        p.slab("Accent", right(-0.6), [(y - 0.55, 2.6), (y + 0.55, 2.6), (y + 0.5, 3.2), (y + 0.1, 3.3), (y - 0.75, 3.95), (y - 0.4, 3.2)], 1.2, 0.16, both=True)
    # Ribs behind the bearing, from the spine around the frame.
    for side, sign in SIDES:
        for k in range(4):
            y = -8.9 + k * 1.45
            reach = 3.3 - 0.12 * abs(k - 1)
            rib = [(sign * 0.5, y, 3.0), (sign * reach * 0.85, y + 0.1, 2.6), (sign * reach, y + 0.35, 0.2), (sign * reach * 0.8, y + 0.7, -2.4), (sign * 0.9, y + 0.9, -3.3)]
            p.horn("Accent", rib, [0.42, 0.4, 0.36, 0.3, 0.1], 8, 0.75, (0, 1, 0))
        # Scraps of hide between them.
        hide = [(-8.8, 0.4), (-6.2, -0.8), (-4.6, 0.3), (-4.5, 2.7), (-8.6, 2.6)]
        p.slab("Primary", side(1.5 * sign), [(-a, b) for a, b in hide][::-1] if sign < 0 else hide, 1.0, 0.2)
        shred = [(-8.5, -2.6), (-7.4, -2.2), (-6.4, -2.8), (-5.2, -1.9), (-5.6, -0.9), (-8.2, -1.0)]
        p.slab("Primary", side(1.5 * sign), [(-a, b) for a, b in shred][::-1] if sign < 0 else shred, 0.8, 0.18)
        p.hose([(sign * 1.4, -4.4, -1.6), (sign * 2.4, -5.8, -2.3), (sign * 1.9, -7.6, -1.7), (sign * 1.3, -8.6, -2.2)], 0.14, "Detail", 8)
    # Six long fingers of bone hold the nest.
    for i in range(6):
        a = math.pi * (i + 0.5) / 3 + math.pi / 6
        c, s = math.cos(a), math.sin(a)
        reach = min(1.0, 3.65 / max(abs(c) * 3.75, abs(s) * 3.75))
        path = [(c * 2.0, 3.8, s * 2.0), (c * 3.5 * reach, 5.2, s * 3.5 * reach), (c * 3.68 * reach, 7.4, s * 3.68 * reach), (c * 3.5 * reach, 9.2, s * 3.5 * reach)]
        p.horn("Accent", path, [0.42, 0.36, 0.3, 0.06], 8, 0.7, (-s, 0, c))
        p.turned("Accent", (c * 3.2 * reach, 4.9, s * 3.2 * reach), (c * 3.5 * reach, 5.5, s * 3.5 * reach), [(0, 0.3), (0.3, 0.45), (0.7, 0.45), (1, 0.3)], 12)
    p.slab("Primary", bottom(-2.8), p.chipped(box(-1.6, -8.4, 1.6, 2.6, 0.5), 2, 0.5), 0.6, 0.18)
    flank(p, 1.5, [(3.4, -2.2), (4.9, -1.6), (4.9, 1.6), (3.4, 2.2)], 0.9, rivets=False, trim="Primary")
    # The skull of what it was, under the nest.
    p.slab("Accent", bottom(-3.1), [(-1.0, 2.2), (1.0, 2.2), (1.3, 3.8), (0.7, 5.0), (0.45, 6.9), (-0.45, 6.9), (-0.7, 5.0), (-1.3, 3.8)], 0.75, 0.22)
    for s in (1, -1):
        p.ball("Primary", (s * 0.62, 4.0, -3.7), 0.24, 10)
    return p
