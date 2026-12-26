"""The fields of Old Fairground. One flat purple with a hard edge looked like paint, so lavender stands in rows with bare earth
between them, each field turned its own way, broken into clumps, and its rows run out into the earth beside it."""

import numpy as np
from scipy import ndimage

CELL, RADIUS = 4, 3200
# How far apart the middles of two fields are, how far apart two rows are, how much of that the lavender takes, and how far the
# rows run out into the earth, all in studs of the drawn map.
FIELD, ROW, FULL, OUT = 380, 24, 0.66, 46
# Steeper ground than this has no lavender, or it looks like stains on the cliffs.
STEEP = 24


def sow(kind, slope, yards, noise, main, deep, earth, rock):
    """The ground with its rows. `main` and `deep` are the two kinds of lavender, `earth` the bare one between them."""
    shape = kind.shape
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    meadow = (kind == main) | (kind == deep)
    random = np.random.default_rng(31)
    # Each field is the part of the map closest to its seed. Their edges wobble.
    steps = np.arange(-RADIUS, RADIUS + 1, FIELD)
    seeds = np.array([(x, y) for y in steps for x in steps]) + random.uniform(-110, 110, (len(steps) ** 2, 2))
    u, v = east + noise(shape, 90, 71) * 34, north + noise(shape, 90, 72) * 34
    far = np.full(shape, np.inf)
    field = np.zeros(shape, int)
    for number, (x, y) in enumerate(seeds):
        away = (u - x) ** 2 + (v - y) ** 2
        field[away < far] = number
        far = np.minimum(far, away)
    turned = random.uniform(0, np.pi, len(seeds))[field]
    across = (east * np.cos(turned) + north * np.sin(turned) + noise(shape, 120, 73) * 9) / ROW
    row = (across % 1 < FULL) & (noise(shape, 13, 74) + noise(shape, 40, 75) * 0.5 > -0.55)
    sort = random.integers(0, 5, len(seeds))[field]  # two of five fields are darker, and one grew wild, in clumps
    row = np.where(sort == 4, noise(shape, 26, 76) + noise(shape, 11, 77) * 0.6 > 0.05, row)
    flat = slope < STEEP
    away = ndimage.distance_transform_edt(~(meadow & flat)) * CELL
    spill = (kind == earth) & flat & row & (away < OUT * np.clip(0.45 + noise(shape, 45, 78), 0.1, 1.2))
    spill &= noise(shape, 9, 79) > -0.2 + away / OUT
    out = kind.copy()
    out[meadow] = earth
    out[(meadow & flat & row) | spill] = main
    out[((meadow & flat & row) | spill) & (sort >= 3)] = deep
    # The showmen trod the ground of a fair bare.
    rough = noise(shape, 30, 80) * 6 + noise(shape, 12, 81) * 3
    for x, y, angle, left, front, right, back in yards:
        a = (east - x) * np.cos(angle) + (north - y) * np.sin(angle)
        b = (north - y) * np.cos(angle) - (east - x) * np.sin(angle)
        inside = np.maximum(
            np.abs(a - (left + right) / 2) - (right - left) / 2, np.abs(b - (front + back) / 2) - (back - front) / 2
        )
        out[(inside + rough < -4) & (out != rock)] = earth
    return out
