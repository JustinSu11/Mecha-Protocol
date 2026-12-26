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


def beds(kind, main, lifts, landmark=(0.0, -20.0), most=1500):
    """Where the patches of flowering lavender stand: close together in the middle of a field and smaller and further apart
    toward its edge. Near a lift or the landmark (600 studs of the drawn map) they stand close, further off wider apart and
    larger. `lifts` are (x, y, degrees it looks to). Gives (x, y, turn, size, which of three patches)."""
    field = kind == main
    inside = ndimage.distance_transform_edt(field) * CELL
    cells = np.argwhere(inside > 8)
    random = np.random.default_rng(33)
    cells = cells[random.permutation(len(cells))]
    x, y = (cells[:, 1] + 0.5) * CELL - RADIUS, (cells[:, 0] + 0.5) * CELL - RADIUS
    near = np.hypot(x - landmark[0], y - landmark[1])
    for a, b, way in lifts:
        off = np.abs((np.degrees(np.arctan2(y - b, x - a)) - way + 180) % 360 - 180)
        near = np.minimum(near, np.where(off < 50, np.hypot(x - a, y - b), 1e9))
    order = np.argsort(near // 150, kind="stable")
    taken, out = {}, []
    for i in order:
        deep = min(1.0, inside[cells[i][0], cells[i][1]] / 60)  # 0 at the edge of a field, 1 in its middle
        close = near[i] < 600
        apart = (29.0 if close else 50.0) * (1.35 - 0.35 * deep)
        size = (1.0 if close else 1.35) * (0.65 + 0.35 * deep) * float(random.uniform(0.85, 1.12))
        key = (int(x[i] // 70), int(y[i] // 70))
        others = (p for dx in (-1, 0, 1) for dy in (-1, 0, 1) for p in taken.get((key[0] + dx, key[1] + dy), ()))
        if any((x[i] - a) ** 2 + (y[i] - b) ** 2 < apart**2 for a, b in others):
            continue
        if any(max(abs(x[i] - a), abs(y[i] - b)) < 125 for a, b, _ in lifts):
            continue
        taken.setdefault(key, []).append((x[i], y[i]))
        out.append((float(x[i]), float(y[i]), float(random.uniform(0, 6.28)), size, int(random.integers(3))))
        if len(out) == most:
            break
    return out
