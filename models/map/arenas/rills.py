"""The gullies that rain washed into the slopes of maps 2 to 8: python3 rills.py <map>

On a perfectly smooth hill Roblox shows the steps of its own ground from far away, as terraces, and critics called the ground plain paint. So
water runs down here once: from every cell to the lowest one beside it, and where much of it comes together it cuts a channel, with the
stones that it left in its bed. Nothing changes around what stands on the ground, on the ways, the lifts and the places. What stands lower
or higher than before goes along. pieces.py runs this after ways.py.
"""

import json
import math
import sys
from pathlib import Path

import folders

import arena_export  # isort: skip
import numba
import numpy as np
import ways
from scipy import ndimage

GROW, CELL, RADIUS = arena_export.GROW, arena_export.CELL, arena_export.RADIUS
# How deep a gully is at most, in studs of the game, and how many cells' rain (100 square studs each) it takes to start one and to reach
# that depth. A mech is 100 studs tall, so it walks through them.
DEEP, FIRST, FULL = 15, 26, 1100
# The slopes that rain cuts into, in degrees. On flat ground it only stands, and rock doesn't give.
GENTLE, STEEP = 4, 9
# The rain falls so many times, and each time some of its ways change by chance, or all gullies would follow the rows of the grid.
RAINS, CHANCE = 14, 0.6
# So far from what stands on the ground, from ways and from rock the full depth starts, in cells of 10 studs.
FAR = 7
# What a giant did to the ground when it fell: how long the furrow behind it is, how wide it starts and how deep, in studs of the game.
FURROW, BROAD, PLOWED = 380, 62, 13
# Low swells on all open ground, in studs of the game: how large and how high.
SWELL, HIGH = 130, 2.6


@numba.njit(cache=True)
def gathered(height, order, chance):
    """How much rain runs over each cell, if as much falls on every one and all of it runs to the neighbor that is lowest by its slope,
    times the chance of that neighbor."""
    side = height.shape[0]
    rain = np.ones(side * side)
    for spot in order:
        row, column = spot // side, spot % side
        best, to = 0.0, -1
        for down in (-1, 0, 1):
            for right in (-1, 0, 1):
                a, b = row + down, column + right
                if (down or right) and 0 <= a < side and 0 <= b < side:
                    fall = (height[row, column] - height[a, b]) / (1.0 if down == 0 or right == 0 else 1.41421356)
                    if fall > 0:
                        fall *= chance[a, b, (row * 3 + column) % 4]
                    if fall > best:
                        best, to = fall, a * side + b
        if to >= 0:
            rain[to] += rain[spot]
    return rain.reshape(side, side)


def near_pieces(run, side):
    """The cells with something on them that has to stay where it is: solid pieces, rocks, and all that has a floor of its own."""
    held = ways.stands(run, side)
    with open(run + "pieces.json") as file:
        places = json.load(file)["fixed"]
    for place in places:
        size = place.get("scale", [1, 1, 1])
        far = max(size[0], size[2])
        if place["piece"].startswith(("Boulder", "Cliff", "Stack", "Fin", "Arch", "Butte", "Mesa")):
            far *= 50
        elif place["piece"].startswith("Face"):
            far *= 70
        else:
            continue
        reach = max(1, round(far * GROW / (CELL * GROW)))
        column, row = (int((v / GROW + RADIUS) / CELL) for v in (place["at"][0], -place["at"][2]))
        if 0 <= row < side and 0 <= column < side:
            held[max(row - reach, 0) : row + reach + 1, max(column - reach, 0) : column + reach + 1] = True
    return held


def scars(run, slope, held, noise):
    """Where the dead mechs fell: a furrow with a bank on both sides that ends at each of them, and churned earth all around. How much
    lower or higher the ground gets there, and which of it is torn open. Seven critics said the wrecks stand on the ground as if somebody
    had put them down.

    Reference: the torn, darker earth and the pressed tracks around the tanks in a picture of World of Tanks (wot-05 in critic/SOURCES.txt)."""
    side = len(held)
    axis = (np.arange(side) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    sizes = {
        model["name"]: max(
            math.hypot(box["at"][0], box["at"][2]) + min(box["size"][0], box["size"][2]) / 2 for box in model["solid"]
        )
        for model in pieces["models"]
        if model["name"].startswith("LostMech") and model.get("solid")
    }
    good = ~held & (slope < 16) & (np.hypot(east, north) < RADIUS - 60)
    change, torn = np.zeros(held.shape), np.zeros(held.shape, bool)
    wander, ragged = noise(34, 406), noise(9, 407)
    for place in pieces["fixed"]:
        if place["piece"] not in sizes:
            continue
        x, y, reach = place["at"][0] / GROW, -place["at"][2] / GROW, sizes[place["piece"]] * 0.8
        right, up = (east - x) * GROW, (north - y) * GROW
        far = np.hypot(right, up)
        torn |= (far < reach * (1.22 + ragged * 0.22)) & (far > reach * 0.2)
        best = 0, 0
        for turn in range(16):
            way = turn * math.pi / 8
            along, aside = right * math.cos(way) + up * math.sin(way), up * math.cos(way) - right * math.sin(way)
            strip = (along > reach) & (along < reach + FURROW) & (np.abs(aside) < BROAD * 1.6)
            best = max(best, (good[strip].mean() if strip.any() else 0, way))
        if best[0] < 0.86:  # no room to slide: it fell where it stood
            continue
        along = right * math.cos(best[1]) + up * math.sin(best[1])
        aside = up * math.cos(best[1]) - right * math.sin(best[1]) + wander * 16
        done = np.clip((along - reach * 0.5) / (FURROW + reach * 0.5), 0, 1)
        width = BROAD * (1 - 0.62 * done) * (1 + ragged * 0.12)
        across = np.abs(aside) / width
        fades = np.clip((1 - done) * 3, 0, 1) * np.clip((along - reach * 0.5) / 40, 0, 1)
        change -= fades * PLOWED * np.clip(1 - across**2, 0, 1)
        change += fades * PLOWED * 0.6 * np.exp(-(((across - 1.3) / 0.26) ** 2))
        torn |= (fades > 0.12) & (across < 1.5 + ragged * 0.2)
    return change * good, torn & good


def cut(run, height, kind):
    """How much lower or higher the ground gets, and its kinds with stones in the gullies."""
    land = np.load(run + "land.npz")
    side = len(kind)
    noise = lambda size, seed: arena_export.noise(kind.shape, size, seed)
    soft = ndimage.gaussian_filter(height, 2)
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(soft, CELL * GROW))))
    open_ = np.isin(kind, (ways.DUST, ways.PATCH, arena_export.CRUST, arena_export.GRAVEL, arena_export.SECOND))
    open_ |= np.isin(kind, (arena_export.SHADE, arena_export.DARKEST))
    axis = (np.arange(side) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    held = near_pieces(run, side) | ~open_
    for x, y in land["pads"]:
        held |= np.maximum(np.abs(east - x), np.abs(north - y)) < arena_export.LIFT + 24
    for x, y in land["sites"][:, :2]:
        held |= np.hypot(east - x, north - y) < 290
    kinds = json.loads(Path(run, "looks.json").read_text())["kinds"]
    if kinds[arena_export.SECOND][0] in ("Pavement", "Ice", "Glacier"):
        held |= ndimage.binary_dilation(kind == arena_export.SECOND, iterations=4)
    free = np.clip((ndimage.distance_transform_edt(~held) - 1) / FAR, 0, 1)
    free *= np.clip((RADIUS - 90 - np.hypot(east, north)) / 60, 0, 1)
    free = free * free * (3 - 2 * free)

    # Small bumps lead the water, and where it has run once, more of it runs the next time.
    fall = np.clip((slope - GENTLE) / (STEEP - GENTLE), 0, 1) * free
    ground, chance, total = soft + noise(26, 401) * 1.6 + noise(70, 402) * 3, np.random.default_rng(405), 0
    for turn in range(RAINS):
        by = 1 + CHANCE * (chance.random((side, side, 4), np.float32) * 2 - 1)
        rain = gathered(ground, np.argsort(ground, axis=None)[::-1], by)
        much = np.clip(np.log(rain / FIRST) / np.log(FULL / FIRST), 0, 1)
        total = total + much
        ground = ground - ndimage.gaussian_filter(much * fall, 0.8) * DEEP * 1.6 / RAINS
    much = total / RAINS
    channel = np.maximum(ndimage.gaussian_filter(much, 0.8) * 1.8, ndimage.gaussian_filter(much, 1.8) * 2.6)
    channel = np.clip(channel, 0, 1) * fall
    change = noise(SWELL / GROW, 403) * HIGH / 2 * free - ndimage.gaussian_filter(channel, 0.7) * DEEP
    done = kind.copy()
    torn = noise(16, 404) * 0.1
    bed = np.isin(kind, (ways.DUST, ways.PATCH, arena_export.CRUST, arena_export.SECOND))
    done[bed & (channel > 0.2 + torn)] = arena_export.CRUST
    done[bed & (channel > 0.4 + torn)] = arena_export.GRAVEL
    plowed, open_earth = scars(run, slope, held, noise)
    change += plowed * np.clip(free * 3, 0, 1)
    done[bed & open_earth] = np.where(noise(13, 408) > 0.42, arena_export.GRAVEL, arena_export.PRINT)[bed & open_earth]
    return np.round(change * arena_export.UNIT) / arena_export.UNIT, done, channel


def moved(run, change):
    """Everything in the open goes up or down with its ground."""
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    spots = np.array([(place["at"][0], -place["at"][2]) for place in pieces["fixed"]]) / GROW
    much = ndimage.map_coordinates(change, ((spots[:, ::-1] + RADIUS) / CELL - 0.5).T, order=1, mode="nearest")
    for place, up in zip(pieces["fixed"], much):
        if abs(up) > 0.05:
            place["at"][1] = round(place["at"][1] + float(up), 3)
    with open(run + "pieces.json", "w") as file:
        json.dump(pieces, file, separators=(",", ":"))


def add(name):
    run = folders.run(name)
    height, kind = ways.opened(run)
    kept = Path(run, "before-rills.npz")
    if kept.exists():
        before = np.load(kept)
        if before["after"].shape == height.shape and np.abs(before["after"] - height).max() < 1e-6:
            moved(run, before["height"] - height)
            height, kind = before["height"], before["kind"]
    change, done, channel = cut(run, height, kind)
    ways.saved(run, height + change, done)
    again, _ = ways.opened(run)
    moved(run, change)
    np.savez_compressed(kept, height=height, kind=kind, after=again, channel=channel.astype(np.float32))
    print(name, f"gullies on {(channel > 0.2).mean() * 100:.1f}% of the ground, {-change.min():.1f} studs deep at most")


if __name__ == "__main__":
    add(sys.argv[1])
