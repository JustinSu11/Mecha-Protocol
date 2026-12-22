"""Ice Age: a sheet of pale ice, broken into shards that drift on cold blue light."""

import random

from kit.hull import block, panel, sides, worn

GRADE = "Extinction"
COLORS = ("#c3d6dd", "#7f9fae", "#7d5a34", "#17191c", "#4b5056")
GLOW = "#8cd7ff"


def build():
    p = block("ExtinctionFrame2", 10, 8.1)
    dice = random.Random(4)
    for side in sides():
        seeds = [(x + dice.uniform(-1.9, 1.9), y + dice.uniform(-1.9, 1.9)) for x, y in ((-6, -5), (1, -7), (7, -3), (0, 0), (-7, 4), (0, 7), (7, 6))]
        for i, (x, y) in enumerate(seeds):
            # The shard is everything that is closer to its seed than to any other.
            shard = [(-12.0, -12.0), (12.0, -12.0), (12.0, 12.0), (-12.0, 12.0)]
            for u, v in seeds:
                if (u, v) == (x, y):
                    continue
                nx, ny, far = u - x, v - y, (u * u + v * v - x * x - y * y) / 2
                kept = []
                for (x0, y0), (x1, y1) in zip(shard, shard[1:] + shard[:1]):
                    d0, d1 = nx * x0 + ny * y0 - far, nx * x1 + ny * y1 - far
                    if d0 <= 0:
                        kept.append((x0, y0))
                    if d0 * d1 < 0:
                        t = d0 / (d0 - d1)
                        kept.append((x0 + t * (x1 - x0), y0 + t * (y1 - y0)))
                shard = kept
            panel(p, "Secondary" if i == 3 else "Primary", side, shard, 9.7, 8.5, seam=0.9, edge=0.7, cut=3.2, tilt=(dice.uniform(-0.05, 0.05), dice.uniform(-0.05, 0.05)))
    return worn(p, 10)
