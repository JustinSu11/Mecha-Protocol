"""The fields of Old Fairground. Flat violet on the ground looked like paint, and its rows like a fault of the texture. So a
field is one broad patch of bare soil with a touch of lilac and a torn outline, and the violet stands on it: clumps of
lavender in flower (carpets in litter.py, placed by beds())."""

import numpy as np
from scipy import ndimage

CELL, RADIUS = 4, 3200
# Steeper ground than this has no lavender, or it looks like stains on the cliffs.
STEEP = 24
# Which share of the gentle meadow becomes fields, and how many cells the smallest field has, about 300 by 300 studs.
SHARE, SMALLEST = 0.34, 5600
# The kinds of ground of arena_export.py that it doesn't get as arguments: the trodden road and the two shades.
TRODDEN, SHADES = 3, (11, 12)


def disc(cells):
    return np.hypot(*np.mgrid[-cells : cells + 1, -cells : cells + 1]) <= cells + 0.3


def sow(kind, slope, yards, noise, main, deep, earth, rock):
    """The ground with its fields. `main` is the soil of a field, `deep` what else was lavender, `earth` the bare one around."""
    shape = kind.shape
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    meadow = (kind == main) | (kind == deep)
    gentle = ndimage.gaussian_filter(slope.astype(float), 4) < STEEP
    can = (
        (meadow | (kind == earth) | np.isin(kind, SHADES)) & gentle & (np.hypot(east, north) < 2650)
    )  # inside the stadium
    broad = noise(shape, 620, 78) + noise(shape, 200, 79) * 0.3
    ground = can & (broad > np.quantile(broad[can], 1 - SHARE))
    ground = ndimage.binary_closing(ndimage.binary_opening(ground, disc(6)), disc(5)) & (slope < STEEP + 8)
    spots, count = ndimage.label(ground)
    sizes = np.bincount(spots.ravel(), minlength=count + 1)
    sizes[0] = 0
    ground = sizes[spots] >= SMALLEST
    # A torn outline: tongues of soil reach into the earth and small islands lie off the field.
    away = ndimage.distance_transform_edt(~ground) - ndimage.distance_transform_edt(ground)
    ground = can & (away * CELL + noise(shape, 90, 71) * 55 + noise(shape, 32, 72) * 24 < 0)
    spots, count = ndimage.label(ground)
    sizes = np.bincount(spots.ravel(), minlength=count + 1)
    sizes[0] = 0
    ground = sizes[spots] >= SMALLEST // 4  # no small islands: from a lift they were violet puddles
    out = kind.copy()
    out[meadow] = earth
    out[ground & (meadow | (kind == earth))] = main
    # The showmen trod the ground of a fair bare, a square as dark as a road in the middle of the lavender.
    rough = noise(shape, 30, 82) * 13 + noise(shape, 12, 83) * 6
    for x, y, angle, left, front, right, back in yards:
        a = (east - x) * np.cos(angle) + (north - y) * np.sin(angle)
        b = (north - y) * np.cos(angle) - (east - x) * np.sin(angle)
        inside = np.maximum(
            np.abs(a - (left + right) / 2) - (right - left) / 2, np.abs(b - (front + back) / 2) - (back - front) / 2
        )
        out[(inside + rough < -4) & (out != rock) & ~np.isin(out, SHADES)] = TRODDEN
    print("lavender on", round(float((out == main).mean()) * 100, 1), "% of the map")
    return out


def beds(kind, main, lifts, sites=(), landmark=(0.0, -20.0), most=1500):
    """Where the patches of flowering lavender stand: end to end in long planted rows, as on the plateau of Valensole, with
    smaller ones toward the edge of a field. Near a lift or the landmark (600 studs of the drawn map) every patch of a row
    stands, further off every other one and larger. None stands in the places (`sites`), so their things stand free. `lifts`
    are (x, y, degrees it looks to). Gives (x, y, turn, size, which of three patches)."""
    field = kind == main
    inside = ndimage.distance_transform_edt(field) * CELL
    random = np.random.default_rng(33)
    along, across, turned = 38.0, 34.0, 0.45
    reach = int(RADIUS * 1.42 / across)
    i, j = (
        v.ravel()
        for v in np.meshgrid(
            np.arange(-int(RADIUS * 1.42 / along), int(RADIUS * 1.42 / along) + 1), np.arange(-reach, reach + 1)
        )
    )
    x = i * along * np.cos(turned) - j * across * np.sin(turned)
    y = i * along * np.sin(turned) + j * across * np.cos(turned)
    on = (np.abs(x) < RADIUS - CELL) & (np.abs(y) < RADIUS - CELL)
    i, x, y = i[on], x[on], y[on]
    deepness = inside[((y + RADIUS) // CELL).astype(int), ((x + RADIUS) // CELL).astype(int)]
    near = np.hypot(x - landmark[0], y - landmark[1])
    for a, b, way in lifts:
        off = np.abs((np.degrees(np.arctan2(y - b, x - a)) - way + 180) % 360 - 180)
        near = np.minimum(near, np.where(off < 50, np.hypot(x - a, y - b), 1e9))
    free = (deepness > 12) & ((near < 600) | (i % 2 == 0))
    for a, b, *_ in sites:
        free &= np.hypot(x - a, y - b) > 320
    for a, b, _ in lifts:
        free &= np.maximum(np.abs(x - a), np.abs(y - b)) >= 125
    out = []
    for n in np.flatnonzero(free)[np.argsort(near[free] // 150, kind="stable")][:most]:
        deep = min(1.0, deepness[n] / 60)
        size = (1.0 if near[n] < 600 else 1.3) * (0.7 + 0.3 * deep) * float(random.uniform(0.9, 1.08))
        out.append(
            (float(x[n]), float(y[n]), turned + float(random.uniform(-0.04, 0.04)), size, int(random.integers(3)))
        )
    return out
