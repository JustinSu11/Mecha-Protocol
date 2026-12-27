"""The ways that mechs and haulers wore into the ground of maps 2 to 8: python3 ways.py <map>

Every critic said that the ground has no tracks, and that a pilot can't tell where the lanes run. So a trodden way leads from each lift to
the middle of the arena and from each place to the nearest way. They look for the easiest ground and join, as paths that people tread
do, so the ones that many lifts share are the widest. Wheels left two dark ruts in them. pieces.py runs this after arena_export.py has
written the ground, and it only changes what the ground is made of, never its height, so nothing has to be built again.

References: the haul roads of an open-cast mine and desire paths in the snow, and the tracks in World of Tanks' desert maps."""

import base64
import json
import math
import re
import sys
from pathlib import Path

import folders

import arena_export  # isort: skip
import numpy as np
import zstandard
from scipy import ndimage, sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

GROW, CELL, RADIUS = arena_export.GROW, arena_export.CELL, arena_export.RADIUS
DUST, PATCH, ROAD, RUT, ROCK = (
    arena_export.DUST,
    arena_export.PATCH,
    arena_export.ROAD,
    arena_export.RUT,
    arena_export.ROCK,
)
# What a way goes over. On all else it ends: rock, water, and the painted shade, which stays on top.
LOOSE = (DUST, PATCH, ROAD, RUT, arena_export.CRUST, arena_export.GRAVEL)
# The ways are looked for on a grid this many cells wide, 40 studs of the game.
COARSE = 4
# Half the width of a way that one lift uses, how much each more adds to its square, and the most, in units of the plan (2.5 studs).
NARROW, MORE, WIDE = 15, 60, 30
# How far the ruts lie from the middle, as a share of half the width, and half of the width of one.
APART, TRACK = 0.4, 3
# How steep a way may climb, in degrees, and what a step costs on ground that is trodden already.
STEEP, TRODDEN = 24, 0.42
# How many basins of salt a dried-out sea has.
BASINS = 5
# How far from the middle of the arena the ways end.
MIDDLE = 330


def parts_of(run):
    """How many files the ground is packed in. An older and longer ground can have left more of them in the folder."""
    return int(re.search(r"\tparts = (\d+),", Path(run, "studio/Map.luau").read_text())[1])


def opened(run):
    """The heights and the kinds of ground, as arena_export.py packed them."""
    text = "".join(
        Path(run, "studio", f"Data{part}.luau").read_text().split('"')[1] for part in range(1, parts_of(run) + 1)
    )
    raw = np.frombuffer(zstandard.ZstdDecompressor().decompress(base64.b64decode(text)), np.uint8)
    side = math.isqrt(len(raw) // 3)
    count = side * side
    zigzag = raw[:count].astype(np.int32) | raw[count : 2 * count].astype(np.int32) << 8
    height = np.cumsum(zigzag >> 1 ^ -(zigzag & 1)).reshape(side, side) / arena_export.UNIT
    return height, raw[2 * count :].reshape(side, side).copy()


def saved(run, height, kind):
    folder = Path(run, "studio")
    text = arena_export.packed(height, kind)
    parts = [text[i : i + arena_export.CHUNK] for i in range(0, len(text), arena_export.CHUNK)]
    was = parts_of(run)
    for number, part in enumerate(parts, 1):
        (folder / f"Data{number}.luau").write_text(f'return "{part}"\n')
    for old in folder.glob("Data*.luau"):
        if int(old.stem[4:]) > len(parts):
            old.unlink()
    listed = (folder / "Map.luau").read_text()
    assert f"\tparts = {was}," in listed
    (folder / "Map.luau").write_text(listed.replace(f"\tparts = {was},", f"\tparts = {len(parts)},", 1))


def stands(run, side):
    """Where something stands that stops a mech, on the grid of the ground."""
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    boxes = {model["name"]: model.get("solid") or [] for model in pieces["models"]}
    points = []
    for place in pieces["fixed"]:
        x, y, z, *turn = place["at"]
        turn = np.array(turn).reshape(3, 3)
        for box in boxes.get(place["piece"], ()):
            across, _, deep = (np.arange(-size / 2, size / 2 + 1, 12) for size in box["size"])
            at = np.array(box["at"][:3]) + (
                np.array(np.meshgrid(across, 0, deep)).reshape(3, -1).T @ np.array(box["at"][3:]).reshape(3, 3).T
            )
            points.append((at @ turn.T + (x, y, z))[:, (0, 2)])
    held = np.zeros((side, side), bool)
    if points:
        x, z = np.concatenate(points).T
        column, row = (((v / GROW + RADIUS) / CELL).astype(int) for v in (x, -z))
        inside = (np.minimum(row, column) >= 0) & (np.maximum(row, column) < side)
        held[row[inside], column[inside]] = True
    return held


def shares(values, most=False):
    """One value for each block of COARSE cells."""
    side = len(values) // COARSE
    blocks = values[: side * COARSE, : side * COARSE].reshape(side, COARSE, side, COARSE)
    return blocks.max((1, 3)) if most else blocks.mean((1, 3))


def links(side):
    """The steps between neighboring blocks: from, to and how long each is."""
    number = np.arange(side * side).reshape(side, side)
    steps = []
    for down, right in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)):
        rows = slice(0, side - down), slice(down, side)
        columns = (
            (slice(0, side - right), slice(right, side))
            if right >= 0
            else (slice(-right, side), slice(0, side + right))
        )
        a, b = number[rows[0], columns[0]].ravel(), number[rows[1], columns[1]].ravel()
        steps.append(np.c_[a, b, np.full(len(a), math.hypot(down, right))])
    a, b, long = np.concatenate(steps).T
    return a.astype(int), b.astype(int), long


def found(cost, starts, goals):
    """A way over the blocks from each start to its goals, one after the other. Each makes the ground that it takes cheaper for the next."""
    side = len(cost)
    a, b, long = links(side)
    cost = cost.ravel().copy()
    used, lines = np.zeros(side * side, int), []
    for start, goal in zip(starts, goals):
        graph = sparse.csr_matrix((long * (cost[a] + cost[b]) / 2, (a, b)), (side * side,) * 2)
        far, before = csgraph.dijkstra(graph, directed=False, indices=start, return_predecessors=True)
        goal = goal(used) if callable(goal) else goal
        end = goal[np.argmin(far[goal])]
        if far[end] > 1e5:
            continue
        line = [end]
        while before[line[-1]] >= 0:
            line.append(before[line[-1]])
        used[line] += 1
        cost[line] = np.minimum(cost[line], TRODDEN)
        lines.append(np.array(line))
    return lines, used


def gathered(height, kind):
    """The salt of a dried-out sea in a few broad basins. In dozens of small patches it looked like spilled paint."""
    second, noise = arena_export.SECOND, lambda size, seed: arena_export.noise(kind.shape, size, seed)
    axis = (np.arange(len(kind)) + 0.5) * CELL - RADIUS
    salt = (kind == second) & (np.hypot(axis[None], axis[:, None]) < RADIUS - 600)
    lumps, count = ndimage.label(ndimage.binary_closing(salt, iterations=6))
    size = ndimage.sum_labels(salt, lumps, range(1, count + 1))
    large = np.isin(lumps, np.argsort(size)[-BASINS:] + 1) & salt
    # It fills the low ground around it, up to its shore.
    share = ndimage.gaussian_filter(large.astype(float), 9)
    basin = share + noise(44, 311) * 0.05 + noise(12, 312) * 0.03 > 0.24
    done = kind.copy()
    done[kind == second] = np.where(noise(70, 313) > 0.2, arena_export.CRUST, DUST)[kind == second]
    open_ = np.isin(kind, (DUST, PATCH, arena_export.CRUST, arena_export.GRAVEL, second))
    # The crust breaks up along the shore, and wet earth shows in its cracks.
    rim = ndimage.binary_dilation(basin, iterations=5) & ~basin
    done[open_ & rim] = arena_export.CRUST
    done[open_ & basin] = second
    near = ndimage.distance_transform_edt(basin)
    # It dries into plates of 100 to 200 studs of the game with ridges between them.
    corners = np.random.default_rng(316).uniform(-RADIUS, RADIUS, (int((2 * RADIUS / 62) ** 2), 2))
    rows, columns = np.nonzero(open_ & basin & (near > 2))
    first, next_ = cKDTree(corners).query(np.c_[columns, rows] * CELL - RADIUS, k=2, workers=-1)[0].T
    ridge = next_ - first < 3.2 + noise(40, 314)[rows, columns] * 2
    done[rows[ridge], columns[ridge]] = arena_export.CRUST
    return done


def smoothed(fine, step, values, much):
    return ndimage.gaussian_filter1d(np.interp(fine, step, values), much, mode="nearest")


def lay(run, height, kind):
    """The kinds of ground `kind` with the ways on them."""
    land = np.load(run + "land.npz")
    side = len(kind)
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(ndimage.gaussian_filter(height, 1.5), CELL * GROW))))
    noise = lambda size, seed: arena_export.noise(kind.shape, size, seed)
    stop = (kind == ROCK) | (slope > STEEP) | stands(run, side)
    # A pool, a lake of ice or lava. On the other maps the second ground is only another color.
    kinds = json.loads(Path(run, "looks.json").read_text())["kinds"]
    pool = kinds[arena_export.SECOND][0] in ("Pavement", "Ice", "Glacier")
    if pool:
        stop |= kind == arena_export.SECOND
    near = ndimage.distance_transform_edt(~stop) * CELL
    cost = 1 + 2.5 * np.clip(1 - near / 40, 0, 1) + (slope / 14) ** 2 + 0.35 * noise(90, 301)
    cost = np.maximum(cost, 0.5)
    cost[(kind == ROAD) & ~stop] = 0.6
    cost = (
        shares(cost) + 1e6 * (shares(stop, True) & (shares(stop.astype(float)) > 0.4)) + 40 * shares(stop.astype(float))
    )
    small = len(cost)
    axis = (np.arange(small) + 0.5) * CELL * COARSE - RADIUS
    east, north = np.meshgrid(axis, axis)
    block = lambda x, y: int((y + RADIUS) / CELL / COARSE) * small + int((x + RADIUS) / CELL / COARSE)
    cost[np.hypot(east, north) > RADIUS - 60] = 1e6

    pads, sites = land["pads"], land["sites"]
    for x, y in pads:  # a lift's own floor is free
        cost[(np.abs(east - x) < 80) & (np.abs(north - y) < 80)] = 1
    away = np.hypot(east, north).ravel()
    free = cost.ravel() < 100
    middle = np.flatnonzero((np.abs(away - MIDDLE) < 40) & free)
    middle = middle if len(middle) else np.flatnonzero(free)[np.argsort(np.abs(away[free] - MIDDLE))[:20]]
    order = np.argsort(np.hypot(*pads.T))
    starts = [block(*pads[i]) for i in order] + [
        np.flatnonzero(free)[np.argmin(np.hypot(east.ravel()[free] - x, north.ravel()[free] - y))]
        for x, y in sites[:, :2]
    ]
    goals = [middle] * len(order) + [lambda used: np.flatnonzero(used)] * len(sites)
    lines, _ = found(cost, starts[: len(order)], goals[: len(order)])
    # Those that reach the middle are joined around the landmark, or each would end in the open.
    ends = np.unique([line[0] for line in lines])
    ends = ends[np.argsort(np.arctan2(north.ravel()[ends], east.ravel()[ends]))]
    starts += list(ends)
    goals += [np.array([end]) for end in np.roll(ends, -1)]
    lines, used = found(cost, starts, goals)

    points, halves = [], []
    for line in lines:
        at = np.c_[axis[line % small], axis[line // small]]
        wide = np.minimum(np.sqrt(NARROW**2 + MORE * (used[line] - 1)), WIDE)
        # Every 2 units a point, and the corners of the grid are smoothed off.
        step = np.r_[0, np.cumsum(np.hypot(*np.diff(at, axis=0).T))]
        if step[-1] < 40:
            continue
        fine = np.arange(0, step[-1], 2)
        points.append(np.stack([smoothed(fine, step, v, 14) for v in at.T], 1))
        halves.append(smoothed(fine, step, wide, 25))
    points, halves = np.concatenate(points), np.concatenate(halves)
    # Nobody walks along a ruler.
    row, column = (((points[:, k] + RADIUS) / CELL).astype(int).clip(0, side - 1) for k in (1, 0))
    points = points + np.stack([noise(60, seed)[row, column] * 7 for seed in (306, 307)], 1)
    axis = (np.arange(side) + 0.5) * CELL - RADIUS
    cells = np.c_[np.tile(axis, side), np.repeat(axis, side)]
    far, which = cKDTree(points).query(cells, distance_upper_bound=80, workers=-1)
    far, half = far.reshape(kind.shape), np.append(halves, 0)[which].reshape(kind.shape)

    # Its edge is torn, and dust lies over it in places.
    ragged = noise(26, 302) * 3.2 + noise(9, 303) * 2.2
    loose = np.isin(kind, LOOSE if pool else (*LOOSE, arena_export.SECOND)) & (slope < 34)
    done = kind.copy()
    done[loose & (far < half + 9 + ragged * 2.2) & np.isin(kind, (DUST, arena_export.CRUST, PATCH))] = PATCH
    done[loose & (far < half + ragged)] = RUT
    done[loose & (far < half * 0.72 + ragged)] = ROAD
    # A rut is lost under dust for a while, then clear again. Two lifts' ways may lie so close that the ruts of one cross the other.
    clear = noise(120, 304) + noise(34, 305) * 0.4 > -0.55
    done[loose & (np.abs(far - half * APART) < TRACK) & (half > 5) & clear] = arena_export.PRINT
    # A lift stands on one ground.
    here = np.min([np.maximum(np.abs(cells[:, 0] - x), np.abs(cells[:, 1] - y)) for x, y in pads], 0).reshape(
        kind.shape
    )
    done[here < arena_export.LIFT] = kind[here < arena_export.LIFT]
    return done, len(lines), points


def add(name):
    run = folders.run(name)
    height, kind = opened(run)
    kept = Path(run, "before-ways.npz")
    if kept.exists():
        before = np.load(kept)
        if (before["after"] == kind).all():
            kind = before["kind"]
    done, count, points = lay(run, height, gathered(height, kind) if name == "dry_dock" else kind)
    saved(run, height, done)
    again, now = opened(run)
    assert (now == done).all() and np.abs(again - height).max() < 1e-6
    np.savez_compressed(kept, kind=kind, after=done, points=points)
    changed = (done != kind).mean() * 100
    print(
        name, count, f"ways, {len(points) * 2 * GROW / 1000:.0f} thousand studs long, on {changed:.1f}% of the ground"
    )


if __name__ == "__main__":
    add(sys.argv[1])
