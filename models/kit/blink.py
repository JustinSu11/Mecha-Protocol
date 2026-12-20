"""What the blinks share: a flat foot on the pad, and the coils of the four styles. The middle always stays open or empty, so
that a blink reads as a place to go through and not as a shield or a gun."""

import math

from mathutils import Matrix, Vector

from kit.block import BOTTOM, FRONT, TOP, on
from kit.kit import box, frame
from kit.panel import pad

RING = 1.2  # how high the middle of the big ring is
SMALL = 0.8  # how high the middle of the small ring is
EIGHT = box(-5.0, -5.0, 5.0, 5.0, 1.6)
ZERO = Vector((0, 0, 0))


def wall(a, r, z=0.0):
    """A plane that stands r studs from the middle and looks out at the angle a. Its y is up."""
    c, s = math.cos(a), math.sin(a)
    return frame((c * r, s * r, z), (-s, c, 0), (0, 0, 1))


def windings(p, place, r, wire, count, sides=14):
    """Coils on a ring that lies in a plane, with gaps between them that show the core."""
    path = [place @ Matrix.Rotation(math.tau * i / 36, 4, "Z") for i in range(37)]
    p.horn("Hardware", [(m @ Matrix.Translation((r, 0, 0))).translation for m in path], [wire * 0.55], 10)
    half = math.pi * r / count * 0.74
    w = wire
    steps = [(0, w * 0.6), (0, w * 0.94), (0.03, w), (0.1, w), (0.13, w * 0.8)]
    for k in range(3):
        z = 0.15 + k * 0.235
        steps += [(z, w * 0.8), (z + 0.04, w * 0.9), (z + 0.19, w * 0.9), (z + 0.23, w * 0.8)]
    steps += [(0.87, w * 0.8), (0.9, w), (0.97, w), (1, w * 0.94), (1, w * 0.6)]
    for i in range(count):
        spin = place @ Matrix.Rotation(math.tau * (i + 0.5) / count, 4, "Z")
        p.turned("Hardware", spin @ Matrix.Translation((r, -half, 0)) @ ZERO, spin @ Matrix.Translation((r, half, 0)) @ ZERO, steps, sides)


def base(p, style):
    """The foot and the coils. The blinks of one style share these two meshes, so add nothing else to Secondary and Hardware."""
    p.shared = {"Secondary", "Hardware"}
    pad(p, on(BOTTOM, 7.0), 3.6, 1.4)
    p.slab("Secondary", on(TOP, -6.0), EIGHT, 1.2, 0.25, both=True)
    for turn in range(4):
        p.slab("Hardware", on(TOP, -6.1, turn), box(4.4, -1.5, 5.8, 1.5, 0.35), 1.1, 0.2, both=True)
    if style == "Blink":
        windings(p, on(FRONT, 0, 0, 0, RING), 4.35, 1.25, 10)
        # Two cheeks hold the ring at its foot.
        for s in (1, -1):
            cheek = [(-3.4, -5.0), (3.4, -5.0), (2.6, -2.9), (1.2, -2.4), (-1.2, -2.4), (-2.6, -2.9)]
            p.slab("Secondary", on(FRONT, s * 1.45 - 0.3), cheek, 0.6, 0.12, both=True)
    elif style == "Long jump":
        p.turned("Hardware", (0, 0, -4.9), (0, 0, 5.4), [(0, 3.0), (1, 3.0)], 20)
        for k in range(5):
            z, r = -4.4 + k * 1.95, 4.55
            steps = [(0, 2.9), (0, r - 0.3), (0.12, r), (0.4, r), (0.45, r - 0.3), (0.55, r - 0.3), (0.6, r), (0.88, r), (1, r - 0.3), (1, 2.9)]
            p.turned("Hardware", (0, 0, z), (0, 0, z + 1.5), steps, 32)
        p.turned("Secondary", (0, 0, 5.1), (0, 0, 5.9), [(0, 4.6), (0.25, 5.0), (0.75, 5.0), (1, 4.6)], 24)
        for i in range(4):
            a = math.pi * (i + 0.5) / 2
            c, s = math.cos(a) * 4.75, math.sin(a) * 4.75
            p.turned("Secondary", (c, s, -5.0), (c, s, 5.4), [(0, 0.5), (1, 0.5)], 12)
    elif style == "Quick charge":
        windings(p, on(FRONT, 0, 0, 0, SMALL), 2.15, 0.95, 8, 12)
        p.slab("Secondary", on(FRONT, -0.9), [(-2.3, -5.0), (2.3, -5.0), (1.5, -1.9), (-1.5, -1.9)], 1.8, 0.2, both=True)
        fin = [(2.9, -4.9), (6.0, -4.9), (6.7, -4.0), (6.7, 4.4), (5.2, 6.2), (3.7, 6.2), (2.9, 5.0)]
        for s in (1, -1):
            for k in range(7):
                outline = [(-s * x, z) for x, z in (fin if s < 0 else fin[::-1])]
                p.slab("Hardware", on(FRONT, (k - 3) * 1.3 - 0.16), outline, 0.32, 0.08, both=True)
            for x, z in ((4.0, 4.2), (5.4, 3.2), (4.0, -0.6), (5.4, -1.8), (4.4, -3.6)):
                p.turned("Secondary", (s * x, -4.5, z), (s * x, 4.5, z), [(0, 0.3), (0.02, 0.5), (0.05, 0.5), (0.06, 0.36), (0.94, 0.36), (0.95, 0.5), (0.98, 0.5), (1, 0.3)], 10)
            p.turned("Secondary", (s * 2.4, 0, SMALL), (s * 3.6, 0, SMALL), [(0, 0.6), (0.4, 0.6), (0.5, 0.85), (1, 0.85)], 12)
    else:
        for z in (-2.7, 4.3):
            windings(p, on(TOP, z), 2.95, 0.95, 8, 12)
        for sx in (1, -1):
            for sy in (1, -1):
                post = on(TOP, -5.0, 0, sx * 5.0, sy * 5.0)
                p.slab("Secondary", post, box(-0.75, -0.75, 0.75, 0.75, 0.25), 11.2, 0.15, both=True)
                a = math.atan2(sy, sx)
                for z in (-3.1, 3.9):
                    arm = on(TOP, z) @ Matrix.Rotation(a, 4, "Z")
                    p.slab("Secondary", arm, [(3.4, -0.45), (7.0, -0.45), (7.0, 0.45), (3.4, 0.45)], 0.8, 0.12, both=True)
        p.band("Secondary", TOP, box(-5.9, -5.9, 5.9, 5.9, 1.2), 0, 1.5, 5.2, 1.0)
