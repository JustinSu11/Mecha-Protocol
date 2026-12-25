"""The ground as arena_ground.luau builds it, for the pictures of scene.py: rock in blocks and steps, ledges that hang over the foot of
a cliff, the layers of color in it, and the feet of the mechs pressed into the ground. Everything here is in studs of the game, on a
grid of 5 studs with the corner of the map at 0. Its noise isn't Roblox's own, so no single ledge is where the game has it.
"""

import numpy as np
from scipy import ndimage as nd
from skimage import measure

CELL, SIDE = 5, 3201
# The colors of the rock.
ROCK, DARK, LIGHT, WARM, GRAVEL = range(5)
# How many cells one piece of a cliff is wide.
PIECE = 40
# The numbers of arena_ground.luau: how thick a turn of the layers is, and where each part of the wall starts in it and how far that
# stands out. The two caps break at the same cracks as the part under them.
THICK, BLOCK, CHIP = 684, 84, 42
WALL = ((0, 6), (136, -15), (162, 13), (272, 16), (296, -5), (456, -17), (490, 9), (616, 12), (650, -6))
CAPS = (3, 7)
BLOCK_OUT, CHIP_OUT, SHIFT, FLUSH = 13, 7, 16, 4
BED, BED_OUT, PALE = 38, 11, 34
GAP, FELL, BACK, OUT = 26, 20, -44, 40
# The foot of a cliff: how high it reaches, its steps, and the blocks that fell off.
FREE, STEP, PILE, RUBBLE, CLIMB, STEPS, TREAD = 80, 13, 26, 24, 0.8, 1.1, 24

_random = np.random.default_rng(1)
_order = np.tile(_random.permutation(256), 3)
_ways = _random.normal(size=(256, 3))
_ways /= np.linalg.norm(_ways, axis=1)[:, None]


def noise(x, y, z):
    """Perlin noise, as math.noise in Roblox."""
    x, y, z = np.broadcast_arrays(*(np.asarray(v, np.float64) for v in (x, y, z)))
    cells = [np.floor(v).astype(int) for v in (x, y, z)]
    parts = [v - cell for v, cell in zip((x, y, z), cells)]
    smooth = [t * t * t * (t * (t * 6 - 15) + 10) for t in parts]
    total = 0
    for corner in np.ndindex(2, 2, 2):
        i, j, k = ((cell + c) & 255 for cell, c in zip(cells, corner))
        way = _ways[_order[_order[_order[i] + j] + k]]
        share = np.prod([s if c else 1 - s for s, c in zip(smooth, corner)], axis=0)
        total = total + share * sum(way[..., n] * (parts[n] - corner[n]) for n in range(3))
    return total


def built(height, rock, prints):
    """The height map in 5 studs instead of 10, with the rock broken into blocks and steps, and the feet pressed in."""
    axis = np.arange(SIDE) * CELL
    smooth = nd.zoom(height, (SIDE / len(height),) * 2, order=1, grid_mode=False).astype(np.float32)
    # The rock at the edge of a patch counts half, and what lies one and two cells of the map further in counts more.
    inside = nd.binary_erosion(rock, np.ones((3, 3)))
    much = 0.5 * rock + 0.25 * inside + 0.25 * nd.binary_erosion(inside, np.ones((3, 3)))
    much = nd.zoom(much, (SIDE / len(much),) * 2, order=1, grid_mode=False).astype(np.float32)
    rock = much > 0.02
    row, column = np.nonzero(rock)
    x, z = axis[column].astype(float), axis[row].astype(float)
    at = lambda a, b: nd.map_coordinates(smooth, [b / CELL, a / CELL], order=1, mode="nearest")
    east, north, lift, ax, az = np.zeros_like(x), np.zeros_like(x), np.zeros_like(x), x, z
    for kind, (wide, push) in ((2, (68, 18)), (1, (170, 48))):
        a = np.floor(ax / wide + noise(ax / wide * 0.55, az / wide * 0.55, kind * 3.3) * 0.6)
        b = np.floor(az / wide + noise(ax / wide * 0.55, az / wide * 0.55, kind * 5.7) * 0.6)
        ax, az = (a + 0.5) * wide, (b + 0.5) * wide
        if kind == 2:
            east_, north_, steep = _flat(at, x, z, ax, az)
        east += np.clip(noise(a * 0.83, b * 0.83, kind * 7.1) * 2.4, -1, 1) * push
        north += np.clip(noise(a * 0.83, b * 0.83, kind * 9.7) * 2.4, -1, 1) * push
        lift += noise(a * 0.83, b * 0.83, kind * 12.3) * 0.9 / kind**2
    high = at(east + east_, north + north_)
    level = high / 110 + lift
    step = (np.floor(level) + np.clip((level % 1 - 0.42) / 0.16, 0, 1) - lift) * 110
    out = smooth.copy()
    # A block never goes deeper than the ground 36 studs away.
    least = np.min([at(x + a, z + b) for a, b in ((36, 0), (-36, 0), (0, 36), (0, -36))], 0)
    stair = np.maximum(high + (step - high) * 0.85, least) + noise(x / 60, z / 60, 11.5) * 7
    # A cliff starts at once. Where the land is gentle, the rock gets more broken cell by cell.
    much = much[row, column]
    gentle = np.clip((much - 0.2) / 0.7, 0, 1)
    out[row, column] += (stair - out[row, column]) * (gentle + (np.minimum(much * 3, 1) - gentle) * steep)
    # The game takes off thin rock, and its terrain is a smooth surface.
    out = np.where(rock, np.minimum(out, nd.grey_opening(out, size=(9, 9)) + 4), out)
    out = np.where(nd.binary_dilation(rock, iterations=2), nd.gaussian_filter(out, 0.8), out).astype(np.float32)
    for x, z, turn in prints:
        c, r = int((x + 8000) / CELL), int((8000 - z) / CELL)
        if not (8 <= r < SIDE - 9 and 8 <= c < SIDE - 9):
            continue
        rows, columns = np.mgrid[r - 8 : r + 9, c - 8 : c + 9]
        away = from_foot(columns * CELL - 8000 - x, 8000 - rows * CELL - z, turn)
        rim = 1.8 * np.exp(-(((away - 4) / 2.6) ** 2))
        out[rows, columns] += np.where(away < 9, rim - 5 * np.clip(0.5 - away / 4, 0, 1), 0)
    return out


def _flat(at, x, z, ax, az):
    """Where to take the height of a place from, so the side of its small block is flat: along it, the ground is that of its middle.
    And how much of a cliff that block is, from 0 to 1."""
    best, east, north = (np.zeros_like(x) for _ in range(3))
    for a, b in ((0, 0), (22, 0), (-22, 0), (0, 22), (0, -22)):
        dx = at(ax + a + 12, az + b) - at(ax + a - 12, az + b)
        dz = at(ax + a, az + b + 12) - at(ax + a, az + b - 12)
        steep = np.hypot(dx, dz)
        more, best = steep > best, np.maximum(steep, best)
        east, north = np.where(more, dx, east), np.where(more, dz, north)
    turn = np.arctan2(north, east) + noise(ax / 68 * 0.83, az / 68 * 0.83, 33.3) * 0.9
    far = (x - ax) * np.cos(turn) + (z - az) * np.sin(turn)
    is_cliff = best > 24 * 0.5
    steep = np.clip((best / 24 - 0.7) / 0.5, 0, 1) * is_cliff
    return np.where(is_cliff, ax + np.cos(turn) * far, x), np.where(is_cliff, az + np.sin(turn) * far, z), steep


def marks(height, prints):
    """A picture of what wheels and feet left, in points of 2.5 studs: in red how much of a rut there is, a place that lies lower than
    the ground around it, and in green the feet, whose earth is darker."""
    size = 6400
    smooth = nd.zoom(height, (size / (len(height) - 1),) * 2, order=1, grid_mode=False).astype(np.float32)
    smooth = nd.gaussian_filter(smooth[:size, :size], 1.6)
    deep = -smooth
    for way in np.arange(8) * np.pi / 4:
        deep += np.roll(smooth, (round(8 * np.sin(way)), round(8 * np.cos(way))), (0, 1)) / 8
    row, column = np.nonzero(deep > 0.2)
    out = np.zeros((size, size, 3), np.uint8)
    rough = noise(column * 2.5 / 14, row * 2.5 / 14, 90.1) * 1.4
    out[row, column, 0] = np.clip((deep[row, column] - 1.7 - rough) / 0.8 + 0.5, 0, 1) * 255
    for x, z, turn in prints:
        c, r = int((x + 8000) / 2.5), int((8000 - z) / 2.5)
        if 10 <= r < size - 10 and 10 <= c < size - 10:
            rows, columns = np.mgrid[r - 10 : r + 11, c - 10 : c + 11]
            away = from_foot((columns + 0.5) * 2.5 - 8000 - x, 8000 - (rows + 0.5) * 2.5 - z, turn)
            foot = np.clip(0.5 - away / 2.5, 0, 1) * 255
            out[rows, columns, 1] = np.maximum(out[rows, columns, 1], foot)
    return out


def from_foot(east, south, turn):
    """How far a spot is outside of a foot, whose heel and sole are two boxes."""
    ahead = east * np.cos(turn) + south * np.sin(turn)
    aside = np.abs(south * np.cos(turn) - east * np.sin(turn))

    def part(middle, long, wide, round_=5):
        past, over = np.abs(ahead - middle) - long + round_, aside - wide + round_
        return np.hypot(np.maximum(past, 0), np.maximum(over, 0)) + np.minimum(np.maximum(past, over), 0) - round_

    return np.minimum(part(3.8, 11.5, 11), part(-11.5, 4.5, 8.5))


def _block(x, z):
    u, v = x / BLOCK, z / BLOCK
    a = np.floor(u + noise(u * 0.6, v * 0.6, 2.2) * 0.7)
    b = np.floor(v + noise(u * 0.6, v * 0.6, 8.4) * 0.7)
    return a * 0.73 + 0.31, b * 0.73 + 0.17


def _chip(x, z):
    u, v = x / CHIP, z / CHIP
    c = np.floor(u + noise(u * 0.5, v * 0.5, 14.2) * 0.8) * 0.73 + 0.31
    return c, np.floor(v + noise(u * 0.5, v * 0.5, 17.4) * 0.8) * 0.73 + 0.17


def _parts(a, b, c, d):
    """Where each part of the wall starts at a place, and how far it stands out."""
    for part, (start, out) in enumerate(WALL):
        own = part - (part in CAPS)
        out = np.where(noise(a, b, own * 2.3 + 80.6) > -0.06, out, FLUSH)
        block = np.clip(noise(a, b, own * 3.7 + 0.5) * 2.2, -1, 1) * BLOCK_OUT
        chip = np.clip(noise(c, d, own * 4.1 + 0.7) * 2.2, -1, 1) * CHIP_OUT
        yield start + noise(a, b, part * 2.9 + 41.3) * SHIFT, out + block + chip


def _wave(x, z):
    return noise(x / 1000, z / 1000, 0.5) * 140


def _pile(x, z):
    a, b = np.floor(x / RUBBLE) * 0.73 + 0.31, np.floor(z / RUBBLE) * 0.73 + 0.17
    return np.clip(noise(x / 230, z / 230, 60.7) * 4, 0, 1) * np.clip(30 + noise(a, b, 61.9) * 90, 0, 62)


def _trimmed(share, steep):
    """Without threads, thin plates and crumbs of rock: cells that at most two of their six neighbors touch, and those with air on two
    opposite sides."""
    # What the first round leaves of a thread goes in the second.
    for _ in range(2):
        solid = np.pad(share >= 0.4, 1, mode="edge")
        count, thin = 0, False
        for axis in range(3):
            before, after = np.roll(solid, 1, axis), np.roll(solid, -1, axis)
            count, thin = count + before.astype(np.int8) + after, thin | ~(before | after)
        loose = (solid & (thin | (count <= 2)))[1:-1, 1:-1, 1:-1] & (steep[..., None] > 0)
        share = np.where(loose, 0, share)
    # What hangs in the air goes too, except at a border, where the next piece may hold it.
    label, many = nd.label(share >= 0.4)
    held = np.zeros(many + 1, bool)
    for side in (label[..., 0], label[0], label[-1], label[:, 0], label[:, -1]):
        held[side] = True
    return np.where((label > 0) & ~held[label], 0, share)


def cut(high, rock):
    """Where the game breaks the ground into ledges, from 0 to 1: every steep slope around the `rock` of the map. All of it is rock
    there, down to the flat ground."""
    wide = np.pad(high, 5, mode="edge")
    slope = np.hypot(wide[5:-5, 10:] - wide[5:-5, :-10], wide[10:, 5:-5] - wide[:-10, 5:-5]) / (10 * CELL)
    near = nd.binary_dilation(
        np.pad(np.repeat(np.repeat(rock[:-1, :-1], 2, 0), 2, 1), (0, 1), mode="edge"), iterations=14
    )
    return (np.clip((slope - 0.45) / 0.1, 0, 1) * near).astype(np.float32)


def piece(high, row, column):
    """The surface of one piece of a cliff: its corners (east, north, up) and triangles."""
    edge = 16
    rows, columns = (np.arange(max(first - edge, 0), min(first + PIECE + 1 + edge, SIDE)) for first in (row, column))
    around = high[rows[0] : rows[-1] + 1, columns[0] : columns[-1] + 1]
    wide = np.pad(around, 6, mode="edge")
    size, inner = wide.shape, slice(6, -6)
    moved = lambda far: (slice(6 + far, size[0] - 6 + far), slice(6 + far, size[1] - 6 + far))
    east = (wide[inner, moved(5)[1]] - wide[inner, moved(-5)[1]]) / (10 * CELL)
    north = (wide[moved(5)[0], inner] - wide[moved(-5)[0], inner]) / (10 * CELL)
    slope = np.hypot(east, north)
    # A low shelf is steep too, though the ground around it isn't: the steepest of three pieces of the way across.
    pieces = [(moved(far), moved(far + 4)) for far in (-6, -2, 2)]
    shelf = np.hypot(
        np.max([np.abs(wide[inner, b[1]] - wide[inner, a[1]]) for a, b in pieces], 0),
        np.max([np.abs(wide[b[0], inner] - wide[a[0], inner]) for a, b in pieces], 0),
    ) / (4 * CELL)
    east, north = east / np.maximum(slope, 1e-6), north / np.maximum(slope, 1e-6)
    # Two cells more on each side, so the last step gives the edges of two neighbors the same shape.
    more = [min(2, first - cells[0], cells[-1] - first - PIECE) for first, cells in ((row, rows), (column, columns))]
    r, c = (slice(first - side, first + PIECE + 1 + side) for first, side in zip((row, column), more))
    r, c = np.mgrid[r, c].astype(float)
    inner = r.astype(int) - rows[0], c.astype(int) - columns[0]
    foot, own, slope, shelf = nd.minimum_filter(around, 17)[inner], around[inner], slope[inner], shelf[inner]
    a, b = _block(c * CELL, r * CELL)
    wave, pile = _wave(c * CELL, r * CELL), _pile(c * CELL, r * CELL)
    low = np.floor(own.min() / CELL) * CELL - 2 * CELL
    levels = np.arange(low, max(own.max(), around.max()) + 3 * CELL, CELL) + CELL / 2
    u, v = _chip(c * CELL, r * CELL)
    parts, bed_lift = list(_parts(a, b, u, v)), noise(u, v, 20.9) * 1.6
    slot = noise(a, b, 50.7) > 0.24
    first = np.clip(18 + noise(u, v, 40.3) * 60, 0, 40)
    second = first + np.clip(20 + noise(u, v, 43.9) * 60, 0, 36)
    stone = np.floor(c * CELL / RUBBLE) * 0.73 + 0.31, np.floor(r * CELL / RUBBLE) * 0.73 + 0.17
    chip_out = np.clip(noise(u, v, 46.1) * 2.4, -1, 1) * 9 + np.clip(noise(*stone, 52.3) * 2.4, -1, 1) * 7
    steep = np.clip(np.maximum((slope - 0.5) / 0.7, np.minimum((shelf - 1) / 0.6, 0.5)), 0, 1) * (slope > 0.5)
    # Where the slope is only just too steep, a step is only filled up, or it stands in front of the slope as a thin wall.
    sharp = np.maximum(slope, shelf)
    soon, firm = (np.clip((sharp - start) / far, 0, 1) * (slope > 0.5) for start, far in ((CLIMB, 0.2), (STEPS, 0.6)))

    def there(push):
        moved = [r - rows[0] + north[inner] * push / CELL, c - columns[0] + east[inner] * push / CELL]
        return nd.map_coordinates(around, moved, order=1, mode="nearest")

    share = np.empty((*own.shape, len(levels)), np.float32)
    for index, y in enumerate(levels):
        turn, up = (y + wave) % THICK, y - foot
        turn = np.where(turn >= THICK + parts[0][0], turn - THICK, turn)
        push = parts[-1][1]
        for start, out in parts:
            push = np.where(turn >= start, out, push)
        bed = np.floor((y + wave) / BED + bed_lift)
        loose = noise(u, bed * 0.73 + 0.17, v + 0.06)
        step = np.where(loose > 0.2, BED_OUT, np.where(loose < -0.2, -BED_OUT, 0))
        push = push + step
        gone = noise(a, np.floor((y + wave) / 96 + noise(a, b, 30.1)) * 0.73 + 0.17, b + 0.06) > 0.34
        push = np.where(slot, -GAP, np.where(gone, push - FELL, push))
        free = np.clip((up - FREE) / 14, 0, 1)
        push = np.clip(push, BACK, OUT) * free
        near = np.maximum(push, chip_out + step * 0.7 + STEP * (up < first) + STEP * (up < second))
        near = np.maximum(near, np.where(up < pile / 2, PILE, np.where(up < pile, PILE / 2, BACK)))
        push = np.where(free < 1, near, push) * steep
        over = there(push) - y
        # The foot is a stair of whole beds. A step is filled up to its top only where the slope behind it reaches that high.
        top = (bed + 1 - bed_lift) * BED - wave
        middle = (np.maximum(top - BED, foot) + top) / 2
        flat = over + y - middle
        flat = np.where(y > middle, np.minimum(flat, there(push + TREAD) - y), flat)
        full = over + np.maximum(flat - over, 0) * soon
        over = np.where((up > 0) & (up < FREE), full + (flat - full) * firm, over)
        share[..., index] = np.clip(0.5 + over / (CELL * np.maximum(1, slope)), 0, 1)
    share = _trimmed(share, steep)
    share = nd.gaussian_filter(share, 0.5)[more[0] : more[0] + PIECE + 1, more[1] : more[1] + PIECE + 1]
    share = np.pad(share, ((0, 0), (0, 0), (1, 1)), constant_values=((0, 0), (0, 0), (1, 0)))
    corners, triangles, *_ = measure.marching_cubes(share, 0.5)
    corners = corners * CELL + (row * CELL, column * CELL, low - CELL / 2)
    # Roblox gives every face of its ground its own light and bends the corners a little, so rock looks broken and not like wax.
    y, x = (np.clip((corners[:, k] / CELL).astype(int), 4, SIDE - 5) for k in (0, 1))
    steep = np.hypot(high[y + 4, x] - high[y - 4, x], high[y, x + 4] - high[y, x - 4]) / (8 * CELL)
    spot = corners / 7.3
    bent = np.stack([noise(spot[:, 1], spot[:, 0], spot[:, 2] + way) for way in (90.5, 30.5, 60.5)], 1)
    corners += bent * 3.2 * np.clip((steep - 0.5) * 2, 0, 1)[:, None]
    return corners[:, [1, 0, 2]].astype(np.float32), triangles[:, ::-1].astype(np.int32)


def color(x, z, y, foot):
    """Which of the colors the rock has at a place. `foot` is how high the lowest ground around it is."""
    turn = (y + _wave(x, z)) % THICK
    out = np.full(len(x), ROCK)
    on = lambda first, last: (turn >= first) & (turn < last)
    out[on(96, 136) | on(294, 356) | on(490, 518)] = WARM
    out[on(136, 162) | on(456, 490)] = DARK
    # Pale rock runs along a third of a cliff and gets thinner toward its ends.
    under = (turn - PALE * (1 - np.clip(noise(x / 330, z / 330, 11.6) * 7, 0, 1))) % THICK
    for first, last in ((272, 294), (620, 654)):
        out[on(first, last) & (under >= first) & (under < last)] = LIGHT
    out[y - foot < 6 + 5 * noise(x / 47, z / 47, 70.3)] = GRAVEL
    return out
