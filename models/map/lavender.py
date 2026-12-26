"""The fields of Old Fairground. One flat purple with a hard edge looked like paint, and rows with bare earth between them
looked like spilled paint from a lift. So a field is rows of two violets that are close to each other, each field turned its
own way. At its rim the earth shows between the rows, and then the rows run out into the earth beside it."""

import numpy as np
from scipy import ndimage

CELL, RADIUS = 4, 3200
# How far apart the middles of two fields are, how far apart two rows are, how much of that a row takes, how wide the rim is
# where the earth shows between the rows, and how far the rows run out beyond it, all in studs of the drawn map.
FIELD, ROW, FULL, RIM, OUT = 430, 24, 0.62, 48, 76
# Steeper ground than this has no lavender, or it looks like stains on the cliffs.
STEEP = 27
# The kinds of ground of arena_export.py that it doesn't get as arguments: the trodden road and the two shades.
TRODDEN, SHADES = 3, (11, 12)


def disc(cells):
    return np.hypot(*np.mgrid[-cells : cells + 1, -cells : cells + 1]) <= cells + 0.3


def sow(kind, slope, yards, noise, main, deep, earth, rock):
    """The ground with its rows. `main` and `deep` are the two kinds of lavender, `earth` the bare one around them."""
    shape = kind.shape
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    meadow = (kind == main) | (kind == deep)
    random = np.random.default_rng(31)
    # Each field is the part of the map closest to its seed. Their edges wobble.
    steps = np.arange(-RADIUS, RADIUS + 1, FIELD)
    seeds = np.array([(x, y) for y in steps for x in steps]) + random.uniform(-120, 120, (len(steps) ** 2, 2))
    u, v = east + noise(shape, 90, 71) * 34, north + noise(shape, 90, 72) * 34
    far = np.full(shape, np.inf)
    field = np.zeros(shape, int)
    for number, (x, y) in enumerate(seeds):
        away = (u - x) ** 2 + (v - y) ** 2
        field[away < far] = number
        far = np.minimum(far, away)
    turned = random.uniform(0, np.pi, len(seeds))[field]
    across = (
        east * np.cos(turned) + north * np.sin(turned) + noise(shape, 120, 73) * 9 + noise(shape, 14, 74) * 2.2
    ) / ROW
    row = across % 1 < FULL
    dark = random.integers(0, 5, len(seeds))[field] >= 3  # two of five fields are the other way around, so darker
    # Where a field can be. Strips and specks of it went around every mound like rings, so only what is wide stays, and the
    # small holes in it close.
    gentle = ndimage.gaussian_filter(slope.astype(float), 2.5) < STEEP
    free = meadow | (kind == earth) | np.isin(kind, SHADES)
    ground = (meadow | np.isin(kind, SHADES)) & gentle
    ground = ndimage.binary_opening(ground, disc(4))
    ground = ndimage.binary_closing(ground, disc(4)) & free & (slope < STEEP + 8) & ~np.isin(kind, SHADES)
    wobble = noise(shape, 45, 78) * 12 + noise(shape, 11, 79) * 6
    inside = ndimage.distance_transform_edt(ground | np.isin(kind, SHADES)) * CELL
    # Tufts of bare earth inside a field, or it is one flat shape.
    core = ground & (inside + wobble > RIM) & (noise(shape, 13, 84) + noise(shape, 40, 85) * 0.4 < 0.95)
    away = ndimage.distance_transform_edt(~ground) * CELL
    spill = (kind == earth) & ~ground & gentle & row & (away < OUT * np.clip(0.6 + noise(shape, 45, 80), 0.2, 1.3))
    spill &= noise(shape, 9, 81) > -0.4 + away / OUT
    out = kind.copy()
    out[meadow] = earth
    tone = np.where(row ^ dark, main, deep)
    out[core] = tone[core]
    flowers = (ground & ~core & row) | spill
    out[flowers] = np.where(dark, deep, main)[flowers]
    # The showmen trod the ground of a fair bare, a square as dark as a road in the middle of the lavender.
    rough = noise(shape, 30, 82) * 13 + noise(shape, 12, 83) * 6
    for x, y, angle, left, front, right, back in yards:
        a = (east - x) * np.cos(angle) + (north - y) * np.sin(angle)
        b = (north - y) * np.cos(angle) - (east - x) * np.sin(angle)
        inside = np.maximum(
            np.abs(a - (left + right) / 2) - (right - left) / 2, np.abs(b - (front + back) / 2) - (back - front) / 2
        )
        out[(inside + rough < -4) & (out != rock) & ~np.isin(out, SHADES)] = TRODDEN
    return out
