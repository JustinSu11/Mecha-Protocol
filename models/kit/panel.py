"""What the plates and the beams share: the pad where the next part goes, the bracket behind a plate and the spine in a beam."""

import math

from mathutils import Matrix, Vector

from kit.block import BACK, BOTTOM, LEFT, RIGHT, TOP, on
from kit.kit import box


def pad(p, place, r=3.3, deep=1.4):
    """A collar that ends at the edge of the block, with a recess, six keys and a flat boss that ends
    at the edge too, so a narrow mount doesn't float. Its height goes out of the block."""
    steps = [(-deep, r * 0.8), (-deep * 0.6, r * 0.8), (-deep * 0.5, r), (-0.55, r), (-0.45, r * 0.94), (-0.3, r * 0.94), (-0.2, r)]
    steps += [(0, r * 0.96), (0, r * 0.72), (-0.45, r * 0.68), (-0.45, 1.85), (-0.1, 1.85), (0, 1.75)]
    p.turned("Hardware", place @ Vector((0, 0, -deep)), place @ Vector((0, 0, 0)), [((z + deep) / deep, w) for z, w in steps], 16)
    a = r * 0.15
    for i in range(6):
        key = place @ Matrix.Rotation(math.pi * i / 3, 4, "Z") @ Matrix.Translation((r * 0.34 + 0.92, 0, -0.5))
        p.slab("Hardware", key, [(-a, -0.3), (a, -0.3), (a, 0.3), (-a, 0.3)], 0.34, 0.08)


def bracket(p):
    """Behind a plate of 20 x 20 x 4: a frame, a cross and the pad in the middle of the back. It ends 0.5 studs behind the middle.
    It is the same on every plate, so add nothing else to Secondary and Hardware."""
    p.shared = {"Secondary", "Hardware"}
    pad(p, on(BACK, 2.0), 3.5, 1.3)
    p.band("Secondary", BACK, box(-9.0, -9.0, 9.0, 9.0, 1.5), 0, 1.7, 0.5, 1.0)
    for turn in range(4):
        arm = on(BACK, 0.5, turn) @ Matrix.Rotation(math.pi / 4, 4, "Z")
        p.slab("Secondary", arm, [(2.4, -1.3), (10.6, -0.8), (10.6, 0.8), (2.4, 1.3)], 0.95, 0.18, both=True)
        # A clamp in the middle of each edge holds the armor. It shows from the front.
        p.slab("Hardware", on(BACK, -0.7, turn), box(8.3, -1.2, 9.85, 1.2, 0.3), 2.3, 0.2, both=True)


def spine(p):
    """Inside a beam of 40 x 12 x 8: a round spine with a collar at every pad. The pads are on the top, on both ends and 14 studs
    from the middle on the bottom. It is the same on every beam, so add nothing else to Secondary and Hardware."""
    p.shared = {"Secondary", "Hardware"}
    pad(p, on(TOP, 4.0), 3.3)
    for x in (-14, 14):
        pad(p, on(BOTTOM, 4.0, 0, x), 3.3)
    pad(p, on(RIGHT, 20.0), 3.1)
    pad(p, on(LEFT, 20.0), 3.1)
    steps = [(0, 2.0), (0.02, 2.6), (0.05, 2.6), (0.06, 1.7)]
    for x in (0.17, 0.33, 0.5, 0.67, 0.83):
        steps += [(x - 0.035, 1.7), (x - 0.025, 2.3), (x + 0.025, 2.3), (x + 0.035, 1.7)]
    steps += [(0.94, 1.7), (0.95, 2.6), (0.98, 2.6), (1, 2.0)]
    p.turned("Secondary", (-18.8, 0, 0), (18.8, 0, 0), steps, 16)
    for x, z in ((0, 1), (-14, -1), (14, -1)):
        p.turned("Secondary", (x, 0, z * 1.2), (x, 0, z * 2.8), [(0, 2.4), (0.5, 2.4), (1, 2.9)], 16)

