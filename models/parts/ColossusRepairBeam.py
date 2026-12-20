"""Heart of the Mountain: the Colossus repair beam. Cliffs in steps around the breech, split open where a rough crystal grows out."""

import math

from mathutils import Vector

from kit.kit import Part, box
from kit.mender import base
from kit.small import PLATE
from kit.weapon import bottom, cross, flank_slab, left, right, top

GRADE = "Colossus"
GLOW = "#ff3d7f"


def shard(p, channel, a, b, r, sides=6):
    """A crystal: a rough prism with a slanted point."""
    a, b = Vector(a), Vector(b)
    p.turned(channel, a, b, [(0, r * 0.7), (0.15, r), (0.62, r * p.random.uniform(0.85, 1)), (1, r * 0.12)], sides)


def build():
    p = Part("ColossusRepairBeam", (8, 20, 8), seed=1108)
    base(p, "Repair beam", PLATE, box(-3.95, -3.95, 3.95, 3.95, 1.15))
    # The heart, held by the fork.
    shard(p, "Glow", (0, 6.9, 0), (0, 9.6, 0.1), 0.95)
    for i in range(5):
        a = math.tau * i / 5 + 0.4
        c, s = math.cos(a), math.sin(a)
        shard(p, "Glow", (c * 0.3, 7.0, s * 0.3), (c * 1.15, 8.3 + 0.35 * (i % 2), s * 1.15), 0.42)
    # Cliffs: cast blocks of different heights, with deep cracks between them.
    rows = ((-9.4, -8.1, 2.5, 2.4), (-7.95, -6.2, 3.1, 3.2), (-6.05, -4.15, 3.6, 3.9))
    for y0, y1, w, h in rows:
        for z0, z1 in ((-h, -0.9), (-0.75, 0.7), (0.85, h)):
            cut = 0.25 * p.random.random()
            flank_slab(p, "Primary", 1.45, box(y0, z0, y1, z1, 0.28), w - 1.45 - cut, 0.22)
        p.slab("Primary", top(1.9), box(-1.6, y0, 1.6, y1, 0.3), h - 1.9, 0.15)
        p.slab("Primary", bottom(-1.9), box(-1.6, y0, 1.6, y1, 0.3), h - 1.9, 0.15)
    # Crystals that break through the roof, and a peak beside them.
    for x, y, r, up in ((-0.5, -2.6, 0.55, 1.1), (0.45, -1.8, 0.45, 0.8), (0.2, -3.2, 0.4, 0.95), (-0.35, -1.2, 0.35, 0.65)):
        shard(p, "Glow", (x, y, 2.5), (x * 1.7, y + 0.2, 2.75 + up), r)
    for y, w in ((-3.6, 1.6), (0.9, 1.6)):
        p.slab("Primary", right(-w), [(y - 0.5, 2.6), (y + 1.4, 2.6), (y + 0.9, 3.5), (y + 0.2, 3.9), (y - 0.2, 3.4)], 2 * w, 0.2, both=True)
    # Blocks around the coil, one in each corner, tied with orange bands.
    for sx in (1, -1):
        for sz in (1, -1):
            ring = [(sx * 1.2, sz * 1.9), (sx * 2.0, sz * 1.1), (sx * 3.1, sz * 1.1), (sx * 3.1, sz * 2.2), (sx * 2.2, sz * 3.1), (sx * 1.2, sz * 3.1)]
            ring = ring if sx * sz > 0 else ring[::-1]
            area = sum(ring[i - 1][0] * q[1] - q[0] * ring[i - 1][1] for i, q in enumerate(ring))
            p.slab("Primary", cross(6.4), ring if area > 0 else ring[::-1], 3.0, 0.28, both=True)
    for s in (1, -1):
        p.slab("Accent", right(s * 2.95 - 0.35), [(4.4, -1.5), (5.3, -1.5), (5.3, 1.5), (4.4, 1.5)], 0.7, 0.1, both=True)
        p.slab("Accent", top(s * 2.95 - 0.35), [(-1.6, 4.4), (1.6, 4.4), (1.6, 5.3), (-1.6, 5.3)], 0.7, 0.1, both=True)
        for k in (-1, 1):
            p.bolt(right(3.3) if s > 0 else left(-3.3), 4.85 * s, k * 0.9, 0, 0.2)
    p.slab("Primary", bottom(-2.8), box(-1.7, -4.0, 1.7, 2.6, 0.4), 0.9, 0.25)
    for s in (1, -1):
        p.hose([(s * 1.3, -3.8, -3.3), (s * 2.2, -0.4, -3.7), (s * 2.1, 2.4, -3.2), (s * 2.2, 3.6, -2.6)], 0.2, "Detail", 10)
    return p
