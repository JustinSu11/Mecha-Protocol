"""The crust that floats on acid and lava: python3 pool_crust.py <picture.png>

White plates with gaps between them, so the light under them shows as lines, as on the lava lake of Kilauea:
https://www.usgs.gov/media/images/incandescent-lines-mark-boundaries-between-migrating-crustal-pl-0
The picture repeats without a seam. arena_ground.luau gives it the color of each map's crust and lays it over the glowing tiles.
"""

import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

SIDE, PLATES = 1024, 74


def main(out):
    random = np.random.default_rng(7)

    def noise(soft, seed):
        found = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal((SIDE, SIDE)), soft, mode="wrap")
        return found / found.std()

    # Plates of unlike sizes: about half of them as far from the others as they can be, and the rest anywhere.
    middles = random.random((1, 2))
    while len(middles) < PLATES:
        spots = random.random((400, 2))
        apart = np.abs(spots[:, None] - middles[None])
        near = np.hypot(*np.moveaxis(np.minimum(apart, 1 - apart), -1, 0)).min(1)
        pick = near.argmax() if random.random() < 0.45 else np.argmax((near > 0.045) * random.random(len(spots)))
        middles = np.r_[middles, spots[pick][None]]
    y, x = np.mgrid[:SIDE, :SIDE] / SIDE
    x, y = (axis + noise(26, seed) * 0.012 + noise(9, seed + 1) * 0.0035 for axis, seed in ((x, 1), (y, 3)))
    far, which = cKDTree(middles, boxsize=1).query(np.stack([x % 1, y % 1], -1).reshape(-1, 2), k=2)
    gap, which = (far[:, 1] - far[:, 0]).reshape(SIDE, SIDE), which[:, 0].reshape(SIDE, SIDE)
    # How wide a gap is changes along it. In a few places the crust is thin, and the light comes through.
    wide = 0.010 + 0.010 * np.clip(noise(60, 5) * 0.5 + 0.5, 0, 1)
    plate = np.clip((gap - wide * 0.55) / (wide * 1.5), 0, 1)
    solid = plate * plate * (3 - 2 * plate) * np.clip(noise(70, 6) * 0.42 + 0.78, 0.12, 1)
    # Each plate has a brightness of its own and is darker toward its rim.
    bright = random.uniform(0.72, 1, PLATES)[which] * (1 + noise(5, 8) * 0.05 + noise(24, 9) * 0.05)
    bright = np.clip(bright * (0.86 + 0.14 * np.clip(gap / 0.09, 0, 1)), 0, 1)
    # 32 steps are enough, and the test file for Studio stays small.
    picture = np.round(np.dstack([bright, bright, bright, solid]) * 31) / 31 * 255
    Image.fromarray(picture.astype(np.uint8), "RGBA").save(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
