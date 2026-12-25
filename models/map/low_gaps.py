"""Finds and fills the low gaps under what mechs run into: a solid box that hangs a little over the ground. A flying mech slid
into one under the giant and was stuck there for 50 seconds (2026-12-25). A gap is fine if a small mech gets out of it, and
where there is less room, invisible blocks go from the ground up into the box above.
"""

import draw  # noqa: F401  It loads Blender.
import numpy as np
from mathutils import Matrix, Vector
from scipy import ndimage

# A mech slides over a step of 5 studs in the game, and has room under a roof of 80. Here in studs of the drawn map.
STEP, ROOM = 2, 32
CELL = 3
# A gap over a smaller piece of ground than this many cells is a notch that no mech fits into.
NOTCH = 6
DOWN = Vector((0, 0, -1))


def columns(box, x, y):
    """Where the vertical line through each place enters a solid box and where it leaves it, NaN where it misses."""
    turned = np.array(box["frame"].to_3x3())
    scale = np.linalg.norm(turned, axis=0)
    turned, half = turned / scale, np.array(box["size"]) * scale / 2
    if box["shape"] == "Cylinder":
        half = half * (0.89, 0.89, 1)  # a square as large as the circle
    middle = np.array(box["frame"].translation)
    start = np.stack([x - middle[0], y - middle[1], np.zeros(x.shape)], -1) @ turned
    way = turned[2]
    low, high = np.full(x.shape, -np.inf), np.full(x.shape, np.inf)
    for k in range(3):
        if abs(way[k]) < 1e-6:
            low[np.abs(start[..., k]) > half[k]] = np.inf
            continue
        a, b = (-half[k] - start[..., k]) / way[k], (half[k] - start[..., k]) / way[k]
        low, high = np.maximum(low, np.minimum(a, b)), np.minimum(high, np.maximum(a, b))
    gone = low > high
    return np.where(gone, np.nan, low + middle[2]), np.where(gone, np.nan, high + middle[2])


def level(x, _):
    """The ground around the middle of a wreck."""
    return np.zeros(x.shape)


def gaps(solid, ground):
    """The low gaps under solid boxes. `ground` gives the height of the ground at places. Returns the places of a grid, the
    height of the ground at each, of the box over it, NaN where there is no such gap, and how high a block may reach there
    without coming out on top of what is there already."""
    corners = np.array(
        [box["frame"] @ Vector([s * (i - 0.5) for s, i in zip(box["size"], signs)]) for box in solid for signs in np.ndindex(2, 2, 2)]
    ).reshape(-1, 8, 3)
    low, high = corners.min((0, 1)) - CELL, corners.max((0, 1)) + CELL
    x, y = np.meshgrid(np.arange(low[0], high[0], CELL), np.arange(low[1], high[1], CELL))
    earth = ground(x, y)
    spans = []
    for box, eight in zip(solid, corners):
        (a, b, bottom), (c, d, _) = eight.min(0), eight.max(0)
        columns_ = slice(max(int((a - low[0]) / CELL), 0), int((c - low[0]) / CELL) + 2)
        rows = slice(max(int((b - low[1]) / CELL), 0), int((d - low[1]) / CELL) + 2)
        if bottom > earth[rows, columns_].max() + ROOM:
            continue
        spans.append((rows, columns_, *columns(box, x[rows, columns_], y[rows, columns_])))
    # What stands on the ground raises it, until nothing does that any more. What is over that is the roof.
    floor = earth.copy()
    for _ in range(12):
        before = floor.copy()
        for rows, columns_, bottom, top in spans:
            here = floor[rows, columns_]
            on = (bottom <= here + STEP) & (top > here)
            here[on] = top[on]
        if (floor == before).all():
            break
    roof, limit = np.full(x.shape, np.inf), np.where(floor > earth + STEP, floor, -np.inf)
    for rows, columns_, bottom, top in spans:
        nearer = (bottom > floor[rows, columns_] + STEP) & (bottom < roof[rows, columns_])
        roof[rows, columns_][nearer] = bottom[nearer]
        nearer &= floor[rows, columns_] < earth[rows, columns_] + STEP
        limit[rows, columns_][nearer] = top[nearer]
    # Over the ground itself, not over what stands on it.
    open_ = (roof - floor < ROOM) & (floor < earth + STEP)
    named, _ = ndimage.label(open_, np.ones((3, 3)))
    open_ &= np.bincount(named.ravel())[named] >= NOTCH
    return x, y, earth, np.where(open_, roof, np.nan), limit


def fillers(solid, ground=level):
    """Blocks that close the low gaps under solid boxes, as few as it takes: each goes from under the ground into the box above."""
    x, y, earth, roof, limit = gaps(solid, ground)
    left, blocks = ~np.isnan(roof), []

    def top(part):
        """How high a block has to be there, or nothing if it would show."""
        high = np.nanmax(roof[part]) + 0.6
        return high if high <= limit[part].min() else None

    while left.any():
        # From the cell with the most of them around it, to all four sides.
        around = ndimage.uniform_filter(left.astype(float), 9, mode="constant") * left
        row, column = np.unravel_index(around.argmax(), left.shape)
        a, b, c, d = row, row + 1, column, column + 1
        sides = {(-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)}
        while sides:
            for side in sorted(sides):
                e, f, g, h = (i + j for i, j in zip((a, b, c, d), side))
                part = np.s_[e:f, g:h]
                new = np.s_[e : e + 1 if side[0] else f, g : g + 1 if side[2] else h]
                new = np.s_[f - 1 : f, g:h] if side[1] else np.s_[e:f, h - 1 : h] if side[3] else new
                if min(e, g) < 0 or f > left.shape[0] or h > left.shape[1] or not left[new].any() or top(part) is None:
                    sides.discard(side)
                else:
                    a, b, c, d = e, f, g, h
        part = np.s_[a:b, c:d]
        left[part] = False
        low, high = earth[part].min() - 4, top(part) or roof[row, column] + 0.6
        middle = (x[part].mean(), y[part].mean(), (low + high) / 2)
        size = [(d - c) * CELL + 0.6, (b - a) * CELL + 0.6, high - low]
        blocks.append({"shape": "Block", "size": [round(float(v), 2) for v in size], "frame": Matrix.Translation(middle)})
    return blocks


def left(solid, ground=level):
    """How many cells of ground lie under a low gap that a mech three blocks wide fits into."""
    if not solid:
        return 0
    open_ = ~np.isnan(gaps(solid, ground)[3])
    return int(ndimage.binary_opening(open_, np.ones((3, 3))).sum())
