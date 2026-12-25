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
# The numbers of arena_ground.luau: where a ledge starts in a turn of the layers, how thick it is, and how far it stands out.
THICK, BLOCK = 684, 84
LEDGES = ((40, 22, 14), (136, 26, -16), (162, 32, 22), (270, 26, 24), (456, 34, -18), (490, 26, 16), (616, 38, 26))
GAP, FELL, FREE, BENCH, PILE = 26, 24, 80, 15, 24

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
    rock = np.pad(np.repeat(np.repeat(rock, 2, 0), 2, 1), ((0, 1), (0, 1)), mode="edge")
    row, column = np.nonzero(rock)
    x, z = axis[column].astype(float), axis[row].astype(float)
    east, north, lift, ax, az = x.copy(), z.copy(), np.zeros_like(x), x, z
    for kind, (wide, push) in ((2, (68, 18)), (1, (170, 48))):
        a = np.floor(ax / wide + noise(ax / wide * 0.55, az / wide * 0.55, kind * 3.3) * 0.6)
        b = np.floor(az / wide + noise(ax / wide * 0.55, az / wide * 0.55, kind * 5.7) * 0.6)
        ax, az = (a + 0.5) * wide, (b + 0.5) * wide
        east += np.clip(noise(a * 0.83, b * 0.83, kind * 7.1) * 2.4, -1, 1) * push
        north += np.clip(noise(a * 0.83, b * 0.83, kind * 9.7) * 2.4, -1, 1) * push
        lift += noise(a * 0.83, b * 0.83, kind * 12.3) * 0.9 / kind**2
    high = nd.map_coordinates(smooth, [north / CELL, east / CELL], order=1, mode="nearest")
    level = high / 110 + lift
    step = (np.floor(level) + np.clip((level % 1 - 0.3) / 0.4, 0, 1) - lift) * 110
    out = smooth.copy()
    # A block never goes deeper than the ground 36 studs away.
    sides = [(36, 0), (-36, 0), (0, 36), (0, -36)]
    near = [nd.map_coordinates(smooth, [(z + b) / CELL, (x + a) / CELL], order=1, mode="nearest") for a, b in sides]
    out[row, column] = np.maximum(high + (step - high) * 0.85, np.min(near, 0)) + noise(x / 60, z / 60, 11.5) * 7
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


def from_foot(east, south, turn):
    """How far a spot is outside of a foot, whose heel and sole are two boxes."""
    ahead = east * np.cos(turn) + south * np.sin(turn)
    aside = np.abs(south * np.cos(turn) - east * np.sin(turn))
    sole = np.maximum(np.abs(ahead - 3.8) - 11.5, aside - 11)
    return np.minimum(sole, np.maximum(np.abs(ahead + 11.5) - 4.5, aside - 8.5))


def _block(x, z):
    u, v = x / BLOCK, z / BLOCK
    a = np.floor(u + noise(u * 0.6, v * 0.6, 2.2) * 0.7)
    b = np.floor(v + noise(u * 0.6, v * 0.6, 8.4) * 0.7)
    return a * 0.73 + 0.31, b * 0.73 + 0.17


def _held(a, b, ledge):
    """How much of a ledge still stands on a block."""
    long = noise(a * 0.45, b * 0.45, ledge * 3.7 + 0.5) * 2.6
    return np.clip(0.3 + long + noise(a, b, (ledge + 1) * 5.3) * 0.9, 0, 1.15)


def _wave(x, z):
    return noise(x / 1000, z / 1000, 0.5) * 140


def _pile(x, z):
    return np.clip(noise(x / 230, z / 230, 60.7) * 4, 0, 1) * (0.75 + 0.5 * noise(x / 19, z / 19, 61.9))


def piece(high, row, column):
    """The surface of one piece of a cliff: its corners (east, north, up) and triangles."""
    edge = 16
    rows, columns = (np.arange(max(first - edge, 0), min(first + PIECE + 1 + edge, SIDE)) for first in (row, column))
    around = high[rows[0] : rows[-1] + 1, columns[0] : columns[-1] + 1]
    wide = np.pad(around, 5, mode="edge")
    east = (wide[5:-5, 10:] - wide[5:-5, :-10]) / (10 * CELL)
    north = (wide[10:, 5:-5] - wide[:-10, 5:-5]) / (10 * CELL)
    slope = np.hypot(east, north)
    east, north = east / np.maximum(slope, 1e-6), north / np.maximum(slope, 1e-6)
    # Two cells more on each side, so the last step gives the edges of two neighbors the same shape.
    more = [min(2, first - cells[0], cells[-1] - first - PIECE) for first, cells in ((row, rows), (column, columns))]
    r, c = (slice(first - side, first + PIECE + 1 + side) for first, side in zip((row, column), more))
    r, c = np.mgrid[r, c].astype(float)
    inner = r.astype(int) - rows[0], c.astype(int) - columns[0]
    foot, own, slope = nd.minimum_filter(around, 17)[inner], around[inner], slope[inner]
    a, b = _block(c * CELL, r * CELL)
    wave, fan = _wave(c * CELL, r * CELL), _pile(c * CELL, r * CELL)
    low = np.floor(own.min() / CELL) * CELL - 2 * CELL
    levels = np.arange(low, max(own.max(), around.max()) + 3 * CELL, CELL) + CELL / 2
    held = [_held(a, b, ledge) for ledge in range(len(LEDGES))]
    slot = noise(a, b, 50.7) > 0.24
    bench = np.clip(34 + noise(a, b, 40.3) * 90, 0, 70)
    steep = np.clip((slope - 0.5) / 0.7, 0, 1)
    share = np.empty((*own.shape, len(levels)), np.float32)
    for index, y in enumerate(levels):
        turn, up = (y + wave) % THICK, y - foot
        push = np.zeros_like(own)
        for (start, thick, out), stands in zip(LEDGES, held):
            on = np.minimum(np.clip((turn - start) / 3, 0, 1), np.clip((start + thick - turn) / 9, 0, 1))
            if out > 0:
                push = np.maximum(push, on * stands * out)
            else:
                push = np.where(on > 0, np.minimum(push, on * out * np.minimum(stands + 0.3, 1)), push)
        gone = noise(a, np.floor((y + wave) / 96 + noise(a, b, 30.1)) * 0.73 + 0.17, b) > 0.34
        push = np.where(slot, -GAP, np.where(gone, push - FELL, push)) * np.clip((up - FREE) / 14, 0, 1)
        push = np.maximum(push, BENCH * np.clip((bench - up) / 8, 0, 1))
        push = np.maximum(push, PILE * fan * np.clip(1 - up / (46 * fan + 1), 0, 1)) * steep
        moved = [r - rows[0] + north[inner] * push / CELL, c - columns[0] + east[inner] * push / CELL]
        there = nd.map_coordinates(around, moved, order=1, mode="nearest")
        share[..., index] = np.clip(0.5 + (there - y) / (CELL * np.maximum(1, slope)), 0, 1)
    share = nd.gaussian_filter(share, 0.5)[more[0] : more[0] + PIECE + 1, more[1] : more[1] + PIECE + 1]
    share = np.pad(share, ((0, 0), (0, 0), (1, 1)), constant_values=((0, 0), (0, 0), (1, 0)))
    corners, triangles, *_ = measure.marching_cubes(share, 0.5)
    corners = corners * CELL + (row * CELL, column * CELL, low - CELL / 2)
    return corners[:, [1, 0, 2]].astype(np.float32), triangles[:, ::-1].astype(np.int32)


def color(x, z, y, foot):
    """Which of the colors the rock has at a place. `foot` is how high the lowest ground around it is."""
    turn = (y + _wave(x, z)) % THICK
    a, b = _block(x, z)
    out = np.full(len(x), ROCK)
    on = lambda first, last: (turn >= first) & (turn < last)
    out[on(96, 136) | on(294, 356) | on(490, 518)] = WARM
    out[on(136, 162) | on(456, 490)] = DARK
    for layer, ledge in ((on(272, 294), 3), (on(620, 654), 6)):
        out[layer] = np.where(_held(a, b, ledge)[layer] < 0.35, WARM, LIGHT)
    fan = _pile(x, z)
    dust = 14 + 10 * noise(x / 47, z / 47, 70.3)
    out[(y - foot < dust) | ((fan > 0.2) & (y - foot < 46 * fan))] = GRAVEL
    return out
