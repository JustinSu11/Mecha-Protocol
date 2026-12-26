"""The fields of Old Fairground. One flat purple with a hard edge looked like paint, and speckles of it everywhere like spilled
paint. So the lavender stands only in a few broad fields: rows of one of two violets with a narrow strip of earth between them,
as close in value to the earth as the rows themselves, each field turned its own way. Lavender plants grow along the rows
(beds())."""

import numpy as np
from scipy import ndimage

CELL, RADIUS = 4, 3200
# How far apart the middles of two fields are, how far apart two rows are and how much of that a row takes, in studs of the
# drawn map.
FIELD, ROW, FULL = 620, 28, 0.68
# Steeper ground than this has no lavender, or it looks like stains on the cliffs.
STEEP = 24
# Which share of the gentle meadow becomes fields, and how many cells the smallest field has, about 240 by 240 studs.
SHARE, SMALLEST = 0.55, 3500
# The kinds of ground of arena_export.py that it doesn't get as arguments: the trodden road and the two shades.
TRODDEN, SHADES = 3, (11, 12)


def disc(cells):
    return np.hypot(*np.mgrid[-cells : cells + 1, -cells : cells + 1]) <= cells + 0.3


def lay(shape, noise):
    """Where each cell is across the rows of its field, in rows, how far each row is turned and which fields are the darker
    ones. The same every time."""
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    random = np.random.default_rng(31)
    # Each field is the part of the map closest to its seed. Their edges wobble.
    steps = np.arange(-RADIUS, RADIUS + 1, FIELD)
    seeds = np.array([(x, y) for y in steps for x in steps]) + random.uniform(-160, 160, (len(steps) ** 2, 2))
    u, v = east + noise(shape, 90, 71) * 34, north + noise(shape, 90, 72) * 34
    far = np.full(shape, np.inf)
    field = np.zeros(shape, int)
    for number, (x, y) in enumerate(seeds):
        away = (u - x) ** 2 + (v - y) ** 2
        field[away < far] = number
        far = np.minimum(far, away)
    turned = random.uniform(0, np.pi, len(seeds))[field]
    across = (east * np.cos(turned) + north * np.sin(turned) + noise(shape, 120, 73) * 7) / ROW
    dark = random.integers(0, 5, len(seeds))[field] >= 3
    return across, turned, dark


def sow(kind, slope, yards, noise, main, deep, earth, rock):
    """The ground with its fields. `main` and `deep` are the two kinds of lavender, `earth` the bare one around them."""
    shape = kind.shape
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    meadow = (kind == main) | (kind == deep)
    across, _, dark = lay(shape, noise)
    gentle = ndimage.gaussian_filter(slope.astype(float), 4) < STEEP
    can = (meadow | (kind == earth) | np.isin(kind, SHADES)) & gentle & (np.hypot(east, north) < 2650)  # inside the stadium
    broad = noise(shape, 620, 78) + noise(shape, 200, 79) * 0.3
    ground = can & (broad > np.quantile(broad[can], 1 - SHARE))
    ground = ndimage.binary_closing(ndimage.binary_opening(ground, disc(6)), disc(5)) & (slope < STEEP + 8)
    spots, count = ndimage.label(ground)
    sizes = np.bincount(spots.ravel(), minlength=count + 1)
    sizes[0] = 0
    ground = sizes[spots] >= SMALLEST
    out = kind.copy()
    out[meadow] = earth
    tone = np.where(dark, deep, main)
    row = ground & (across % 1 < FULL) & ~np.isin(kind, SHADES) & (kind != rock)
    out[ground & (meadow | (kind == earth))] = earth
    out[row & (meadow | (kind == earth))] = tone[row & (meadow | (kind == earth))]
    # The showmen trod the ground of a fair bare, a square as dark as a road in the middle of the lavender.
    rough = noise(shape, 30, 82) * 13 + noise(shape, 12, 83) * 6
    for x, y, angle, left, front, right, back in yards:
        a = (east - x) * np.cos(angle) + (north - y) * np.sin(angle)
        b = (north - y) * np.cos(angle) - (east - x) * np.sin(angle)
        inside = np.maximum(
            np.abs(a - (left + right) / 2) - (right - left) / 2, np.abs(b - (front + back) / 2) - (back - front) / 2
        )
        out[(inside + rough < -4) & (out != rock) & ~np.isin(out, SHADES)] = TRODDEN
    print("lavender on", round(float(np.isin(out, (main, deep)).mean()) * 100, 1), "% of the map")
    return out


def beds(kind, noise, main, deep, lifts, most=750, apart=21.0):
    """Where lavender plants stand: in the middle of the rows, a step apart along them, first where a lift looks from near by.
    `lifts` are (x, y, degrees it looks to). Gives (x, y, the way of the row, whether the plant is a paler one)."""
    shape = kind.shape
    across, turned, dark = lay(shape, noise)
    lavender = ndimage.binary_erosion(np.isin(kind, (main, deep)) | (np.abs(across % 1 - FULL / 2) > 0.2), disc(1))
    lavender &= np.isin(kind, (main, deep)) & (np.abs(across % 1 - FULL / 2) < 0.13)
    cells = np.argwhere(lavender)
    random = np.random.default_rng(33)
    cells = cells[random.permutation(len(cells))]
    x, y = (cells[:, 1] + 0.5) * CELL - RADIUS, (cells[:, 0] + 0.5) * CELL - RADIUS
    near = np.full(len(cells), 1e9)
    for a, b, way in lifts:
        off = np.abs((np.degrees(np.arctan2(y - b, x - a)) - way + 180) % 360 - 180)
        near = np.minimum(near, np.where(off < 40, np.hypot(x - a, y - b), 1e9))
    order = np.argsort(near // 130, kind="stable")
    taken, out = {}, []
    for i in order:
        key = (int(x[i] // apart), int(y[i] // apart))
        close = (p for dx in (-1, 0, 1) for dy in (-1, 0, 1) for p in taken.get((key[0] + dx, key[1] + dy), ()))
        if any((x[i] - a) ** 2 + (y[i] - b) ** 2 < apart**2 for a, b in close):
            continue
        if any(max(abs(x[i] - a), abs(y[i] - b)) < 120 for a, b, _ in lifts):
            continue
        taken.setdefault(key, []).append((x[i], y[i]))
        row, column = cells[i]
        out.append((float(x[i]), float(y[i]), float(turned[row, column] + np.pi / 2), bool(random.random() < 0.3)))
        if len(out) == most:
            break
    return out
