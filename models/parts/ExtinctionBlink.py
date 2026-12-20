"""Vanishing Point: the Extinction blink. Square frames that shrink toward the ring, with silver lines that meet in its empty middle."""

import math

from mathutils import Vector

from kit.blink import RING, base
from kit.block import FRONT, on
from kit.kit import Part, box

GRADE = "Extinction"
GLOW = "#7f8c9a"


def build():
    p = Part("ExtinctionBlink", (14, 14, 14), seed=1210)
    base(p, "Blink")
    mid = Vector((0, 0, RING))
    frames = ((5.75, 5.6), (4.95, 4.1), (4.25, 2.6))
    for s in (1, -1):
        for k, (half, y) in enumerate(frames):
            place = on(FRONT, s * y, 0, 0, RING)
            outline = box(-half, -half, half, half, 0.9 - 0.2 * k)
            p.band("Primary", place, outline, 0, 0.85, -0.45, 0.9)
            p.band("Accent", place, outline, 0.25, 0.55, 0.45 if s > 0 else -0.75, 0.3)
        # The lines: from the corners and the middles of the outer frame through all frames, to the edge of the hole.
        for i in range(16):
            a = math.tau * i / 16
            reach = 5.2 / max(abs(math.cos(a)), abs(math.sin(a)))
            reach = min(reach, 7.0)
            c, u = math.cos(a), math.sin(a)
            start = mid + Vector((c * reach, s * 5.95, u * reach))
            end = mid + Vector((c * 2.5, s * 1.35, u * 2.5))
            w = 0.13 if i % 2 else 0.2
            p.turned("Glow", start, end, [(0, w), (1, w * 0.6)], 6)
        # Bones that hold the frames together in the corners.
        for x in (1, -1):
            for z in (1, -1):
                path = [mid + Vector((x * 5.3, s * 5.9, z * 5.2)), mid + Vector((x * 5.05, s * 4.2, z * 4.8)), mid + Vector((x * 4.2, s * 2.2, z * 4.0))]
                p.horn("Accent", path, [0.5, 0.36, 0.5], 8)
    # A spine on both sides ties the front to the back.
    for x in (1, -1):
        for k in range(5):
            z = RING - 3.6 + k * 1.8
            p.horn("Accent", [(x * 5.4, -5.4, z), (x * 6.4, -2.0, z + 0.2), (x * 6.4, 2.0, z + 0.2), (x * 5.4, 5.4, z)], [0.4, 0.42, 0.42, 0.4], 8, 0.8)
            p.slab("Primary", on(FRONT, -0.6), [(x * 6.0 - 0.45, z - 0.4), (x * 6.0 + 0.45, z - 0.4), (x * 6.0 + 0.45, z + 0.8), (x * 6.0 - 0.45, z + 0.8)], 1.2, 0.15, both=True)
    for s in (1, -1):
        p.slab("Primary", on(FRONT, s * 4.6 - 0.8), p.chipped([(-4.6, -6.0), (4.6, -6.0), (4.0, -4.2), (-4.0, -4.2)], 2, 0.5), 1.6, 0.2, both=True)
    return p
