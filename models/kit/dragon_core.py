"""The two pictures of the black hole in the lightning dragon's part: python models/kit/dragon_core.py <folder>

CoreDisk is the disk of glowing gas from above, and CoreLens is the light of its far side, which the hole bends over its top and
under its bottom, as in the film Interstellar (docs/references/lightning-dragon). Both are white, so that
src/client/LightningDragon.luau gives them their color. 256 pixels are enough: they are soft, and they move."""

import os
import sys

import numpy as np
from PIL import Image

SIZE = 256


def smooth(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def noise(u, v, wide, seed):
    """Soft noise that repeats after `wide` steps along u."""
    grid = np.random.default_rng(seed).random((64, wide))
    x, y = np.floor(u).astype(int), np.floor(v).astype(int)
    s, t = smooth(0, 1, u - x), smooth(0, 1, v - y)
    at = lambda i, j: grid[(y + j) % 64, (x + i) % wide]
    return (at(0, 0) * (1 - s) + at(1, 0) * s) * (1 - t) + (at(0, 1) * (1 - s) + at(1, 1) * s) * t


def save(folder, name, light):
    light = np.clip(light, 0, 1)
    picture = np.dstack([np.ones((*light.shape, 3)), light])
    Image.fromarray((picture * 255 + 0.5).astype(np.uint8)).save(os.path.join(folder, f"{name}.png"))


def main():
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    y, x = (np.mgrid[0:SIZE, 0:SIZE] + 0.5) / SIZE * 2 - 1
    r, angle = np.hypot(x, y), np.arctan2(y, x) / (2 * np.pi) % 1
    # Streaks that wind inward: the angle runs on as they come closer.
    wind = (angle + 0.42 * np.log(r + 0.05)) % 1
    streaks = sum(noise(wind * n, r * m, n, n) * w for n, m, w in ((5, 5, 0.45), (9, 14, 0.35), (14, 26, 0.2)))
    arms = 0.5 + 0.5 * np.cos(2 * np.pi * 3 * wind)
    light = smooth(0.42, 0.72, streaks * 0.75 + arms * 0.25) * 0.9 + 0.12
    save(folder, "CoreDisk", light * smooth(0.12, 0.24, r) * (1 - smooth(0.3, 0.98, r)) ** 1.1 * 1.25)
    # The hole's edge is at half of the picture. A hair-thin ring sits on it, then a dark gap, then the bent disk.
    ring = np.exp(-(((r - 0.525) / 0.016) ** 2))
    top = np.where(y < 0, 1, 0.55) * smooth(0.05, 0.75, np.abs(y) / (r + 1e-6)) ** 0.8
    out = r - 0.6
    bent = np.where(out > 0, np.exp(-((out / 0.13) ** 2)), np.exp(-((out / 0.03) ** 2)))
    fine = 0.72 + 0.28 * np.sin(r * 95 + noise(angle * 8, r * 3, 8, 3) * 5)
    side = 1 - 0.35 * x / (r + 1e-6)  # the side that turns toward us is brighter
    save(folder, "CoreLens", (ring * 0.95 + bent * top * fine * 0.9) * side * (1 - smooth(0.85, 0.99, r)))


if __name__ == "__main__":
    main()
