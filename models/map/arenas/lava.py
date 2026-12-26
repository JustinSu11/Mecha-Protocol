"""The lava of The Caldera: a lake around the needle and a small pond in view of every lift. The ground of a pool is its dark
crust, whose plates stand a little over the lava and whose cracks lie under it. The lava itself is flat Neon tiles at one height
that the ground hides wherever it is higher, so it glows from any distance. Roblox's CrackedLava shows only a dull beige from
far away. A lava lake looks like this: https://en.wikipedia.org/wiki/Lava_lake
"""

import json
import math

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

import arena_export
import folders
import footing
from looks import CRATER, LEVEL

CELL, RADIUS = arena_export.CELL, arena_export.RADIUS
LAKE = LEVEL["caldera"]
# How far the plates of the crust stand over the lava and how deep its cracks lie under it.
PLATE, CRACK = 2.4, 3.2
# How high the dark rim around a pond stands over its crust, and how wide it is.
RIM, RIM_WIDE = 3.0, 26
# The colors of the tiles. Neon ignores light and shows much lighter than its color, so these are deeper than the orange seen.
COLOR, HOT = (200, 76, 14), (240, 96, 12)
# The plates of its crust (pool_crust.py).
CRUST = {"color": [34, 24, 24], "clear": 0.05, "wide": 160}
# Around the foot of the needle the lava is hotter, this far from the middle, and the lake reaches so far.
HOT_TO, LAKE_REACH = 214, 368
# Lone lumps that are taken off (without_knobs), as x, y and how far from there.
KNOBS = ((-2360, 200, 100),)
# Where the lava breaks out on the tongues around the rim too.
OUTER = ((97, 2280), (-10, 2330), (250, 2330))
# Half the length and half the width of a pond in front of a lift, and of a smaller one where there's no room for that.
PONDS = ((58, 36), (42, 27), (30, 20), (20, 14))


def axis(count):
    return np.linspace(-RADIUS, RADIUS, count)


def plates(x, y, size, seed):
    """How far each place is from the edge between two plates of the crust, and which plate it is on."""
    steps = np.arange(-RADIUS - size, RADIUS + 2 * size, size)
    middles = np.stack(np.meshgrid(steps, steps), -1).reshape(-1, 2)
    middles = middles + np.random.default_rng(seed).uniform(-0.42, 0.42, middles.shape) * size
    near, which = cKDTree(middles).query(np.stack((x, y), -1), k=2, workers=-1)
    return near[..., 1] - near[..., 0], which[..., 0]


def lake(height, second):
    """The ground of the crater's lake: open lava around the foot of the needle, plates of dark crust that float on it, more of
    them toward the shore, and a low bank around it all. Makes `second` as wide as the lake."""
    side = axis(len(height))
    x, y = np.meshgrid(side, side)
    noise = lambda size, seed: arena_export.noise(height.shape, size, seed)
    rad = np.hypot(x, y)
    reach = LAKE_REACH + noise(130, 88) * 34 + noise(40, 89) * 12
    second |= rad < reach
    height = np.where(rad < reach + 60, np.minimum(height, LAKE + PLATE + np.clip(rad - reach, 0, None) * 0.3), height)
    inside = ndimage.distance_transform_edt(second) * CELL
    gap, _ = plates(x + noise(50, 81) * 14, y + noise(50, 82) * 14, 58, 83)
    hot = np.clip(1 - (rad - 185) / 150, 0, 1)
    melt = (gap < 7 + 20 * hot + noise(60, 84) * 4) | (rad < 196 + noise(45, 85) * 22)
    melt &= second & (inside > 15 + noise(40, 86) * 9)
    crust = LAKE + PLATE + noise(18, 87) * 0.5
    return without_knobs(np.where(second, np.where(melt, LAKE - CRACK, crust), height)), melt


def without_knobs(height):
    """The land without the lumps that stand alone on a slope, by their place and reach. The game cuts under such a lump, so its
    top hung in the air with its shadow apart below it."""
    side = axis(len(height))
    for x, y, reach in KNOBS:
        rows, columns = (np.flatnonzero(np.abs(side - v) < reach + 80) for v in (y, x))
        cut = np.ix_(rows, columns)
        smooth = ndimage.grey_opening(height[cut], size=int(reach * 1.6 / CELL) | 1)
        smooth = ndimage.gaussian_filter(smooth, 3)
        near = np.clip((reach - np.hypot(side[columns][None] - x, side[rows][:, None] - y)) / 20, 0, 1)
        height[cut] += (np.minimum(height[cut], smooth) - height[cut]) * near
    return height


def pools_of_the_lake(second):
    """The lake as a pool: its height and the rows and columns it lies in."""
    rows, columns = np.nonzero(second)
    return [(LAKE, rows.min(), rows.max() + 1, columns.min(), columns.max() + 1)]


def pond(land, x, y, turned, half, wide, level, seed):
    """Sinks a pond into the ground: a lip of dark crust, and lava between the plates that float on it."""
    height = land["h"]
    far = int(half * 1.3 + 40)
    row, column = (int(round((v + RADIUS) / CELL)) for v in (y, x))
    cut = tuple(slice(max(v - far // int(CELL), 0), min(v + far // int(CELL) + 1, len(height))) for v in (row, column))
    side = axis(len(height))
    east, north = np.meshgrid(side[cut[1]], side[cut[0]])
    noise = lambda size, more: arena_export.noise(height.shape, size, seed + more)[cut]
    u = (east - x) * math.cos(turned) + (north - y) * math.sin(turned)
    v = (north - y) * math.cos(turned) - (east - x) * math.sin(turned)
    round_ = np.hypot(u / half, v / wide) + noise(34, 1) * 0.2 + noise(12, 2) * 0.08
    inside = round_ < 1
    gap, which = plates(east + noise(20, 7) * 4, north + noise(20, 8) * 4, 34, seed + 3)
    # Few plates float on a pond: with more, little lava showed and it was a dark blot that read as a hole.
    floats = (gap > 9) & (np.random.default_rng(seed + 4).random(which.max() + 1)[which] < 0.42)
    melt = inside & (round_ < 0.84 + noise(9, 5) * 0.07) & ~floats
    out = ndimage.distance_transform_edt(~inside) * CELL
    ground = height[cut].copy()
    bank = np.minimum(ground, level + PLATE + out * 0.35)
    ground = np.where(~inside & (out < 36), np.maximum(bank, level + PLATE), ground)
    lip = RIM * np.clip(np.sin(np.pi * out / RIM_WIDE), 0, 1) * np.clip(0.8 + noise(20, 9) * 0.4, 0.3, 1.4)
    ground = np.where(~inside & (out < RIM_WIDE), np.maximum(ground, level + PLATE + lip), ground)
    ground = np.where(inside, level + PLATE + noise(16, 6) * 0.4, ground)
    ground = np.where(melt, level - CRACK, ground)
    land["h"][cut] = ground
    land["second"][cut] |= inside
    land["melt"][cut] |= melt
    rows, columns = np.nonzero(inside)
    return (
        level,
        cut[0].start + rows.min() - 2,
        cut[0].start + rows.max() + 3,
        cut[1].start + columns.min() - 2,
        cut[1].start + columns.max() + 3,
    )


def ponds(land, things, solids):
    """A pond in front of every lift that sees no lava yet, and one on each of the three tongues where it breaks out. `things`
    are what stands on the map, as x, y and a radius."""
    side = axis(len(land["h"]))
    across, along = np.meshgrid(side, side)
    free = (land["road"] > 108) & (land["slope"] < 16) & (np.hypot(across, along) > CRATER + 60)
    taken = [(x, y, r + 12) for x, y, r in things] + [(x, y, 112) for x, y in land["pads"]]
    taken += [(x, y, 235) for x, y, *_ in land["sites"]]
    for x, y, far in taken:
        rows, columns = (
            slice(max(int((v - far + RADIUS) / CELL), 0), int((v + far + RADIUS) / CELL) + 2) for v in (y, x)
        )
        free[rows, columns] &= np.hypot(across[rows, columns] - x, along[rows, columns] - y) >= far
    # No pond in the work yard under a giant's hand or leg: a digger stood in the lava.
    with open(folders.run("caldera") + "fixed.json") as file:
        for thing in json.load(file):
            if thing["piece"] in ("giant_hand", "giant_leg", "scrap_heap"):
                x, y = thing["at"][:2]
                free &= np.hypot(across - x, along - y) >= 165
    room = ndimage.distance_transform_edt(free) * CELL
    low = ndimage.minimum_filter(land["h"], 15)
    uneven = ndimage.maximum_filter(land["h"], 15) - low
    view = footing.raised(land["h"], solids)
    random = np.random.default_rng(91)
    made = [tuple(one) for one in land["pools"]]
    glows = [(x, y, LAKE) for x in range(-320, 321, 80) for y in range(-320, 321, 80) if 190 < math.hypot(x, y) < 350]

    def sees(eye, x, y, level):
        share = np.linspace(0.12, 0.93, 40)
        rows, columns = (((a + (b - a) * share + RADIUS) / CELL).astype(int) for a, b in ((eye[1], y), (eye[0], x)))
        return (view[rows, columns] < eye[2] + (level + 1 - eye[2]) * share).all()

    def put(x, y, turned, half, wide):
        rows, columns = (slice(int((v - wide + RADIUS) / CELL), int((v + wide + RADIUS) / CELL) + 1) for v in (y, x))
        level = max(float(np.percentile(land["h"][rows, columns], 10)) - 0.4, LAKE)
        made.append(pond(land, x, y, turned, half, wide, level, 100 + len(made) * 7))
        glows.append((x, y, level))
        near = np.hypot(across - x, along - y)
        room[...] = np.minimum(room, np.maximum(near - half - 20, 0))

    def best(far, aside, widest, uneven_most, wide, eye):
        spots = np.argwhere((room > wide + 4) & (uneven < uneven_most) & (far > 140) & (far < 520) & (aside < widest))
        found = None
        for row, column in spots[random.permutation(len(spots))[:400]]:
            x, y = side[column], side[row]
            if eye and not sees(eye, x, y, land["h"][row, column]):
                continue
            score = -abs(far[row, column] - 270) / 100 - uneven[row, column] / 4 - aside[row, column] / 40
            if found is None or score > found[0]:
                found = score, x, y
        return found

    missed = []
    for index, ((x, y), turned) in enumerate(zip(land["pads"], land["faces"])):
        ahead = math.radians(turned)
        z = float(land["h"][int((y + RADIUS) / CELL), int((x + RADIUS) / CELL)])
        eye = (x - 80 * math.cos(ahead), y - 80 * math.sin(ahead), z + 70)

        def seen(at):
            way = math.degrees(math.atan2(at[1] - y, at[0] - x)) - turned
            return abs((way + 180) % 360 - 180) < 34 and 120 < math.dist((x, y), at[:2]) < 900 and sees(eye, *at)

        if sum(map(seen, glows)) >= 2:
            continue
        far = np.hypot(across - x, along - y)
        aside = np.abs((np.degrees(np.arctan2(along - y, across - x)) - turned + 180) % 360 - 180)
        tries = ((0, 30, 5), (1, 30, 6), (2, 30, 7), (2, 40, 11), (3, 42, 15), (3, 60, 24))
        for size, widest, rough in tries:
            half, wide = PONDS[size]
            if found := best(far, aside, widest, rough, wide, eye):
                _, a, b = found
                # Its long side lies across the view.
                put(a, b, math.atan2(b - y, a - x) + math.pi / 2 + random.uniform(-0.45, 0.45), half, wide)
                break
        else:
            if not any(map(seen, glows)):
                missed.append(index)
    for a, r in OUTER:
        px, py = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        far = np.hypot(across - px, along - py)
        spots = np.argwhere((room > 40) & (uneven < 8) & (far < 420))
        if len(spots):
            row, column = min(spots, key=lambda s: far[tuple(s)] + uneven[tuple(s)] * 30)
            put(side[column], side[row], random.uniform(0, math.pi), *PONDS[0])
    land["pools"] = np.array(made, float)
    print(len(made) - 1, "ponds of lava, lifts that see no lava:", missed)
    y, x = np.gradient(land["h"], CELL)
    land["slope"] = np.degrees(np.arctan(np.hypot(x, y))).astype(land["slope"].dtype)


def covered(need, allowed):
    """Rectangles that lie on `allowed` only and cover `need`, as rows and columns: broad strips first, then thinner ones."""
    todo, found = need.copy(), []
    for tall in (32, 16, 8, 4, 2, 1):
        for row in range(0, len(need), tall):
            strip = slice(row, row + tall)
            if not todo[strip].any():
                continue
            open_ = np.r_[False, allowed[strip].all(0), False]
            ends = np.flatnonzero(open_[1:] != open_[:-1]).reshape(-1, 2)
            for first, last in ends:
                rows, columns = np.nonzero(todo[strip, first:last])
                if len(rows):
                    one = (row + rows.min(), row + rows.max() + 1, first + columns.min(), first + columns.max() + 1)
                    found.append(one)
                    todo[one[0] : one[1], one[2] : one[3]] = False
    return found


def tiles(land):
    """The tiles of lava for the game: x, y, how wide and how deep, the height and whether they are the hot ones, in studs of
    the map."""
    height, melt = arena_export.middles(land["h"]), arena_export.middles(land["melt"].astype(float)) > 0.2
    side = (np.arange(len(height)) + 0.5) * CELL - RADIUS
    found = []

    def add(rows, columns, need, allowed, level, hot):
        for r0, r1, c0, c1 in covered(need, allowed):
            x, y = (
                (side[columns.start + c0] + side[columns.start + c1 - 1]) / 2,
                (side[rows.start + r0] + side[rows.start + r1 - 1]) / 2,
            )
            found.append([float(x), float(y), float((c1 - c0) * CELL), float((r1 - r0) * CELL), float(level), hot])

    for level, r0, r1, c0, c1 in land["pools"]:
        rows, columns = slice(int(r0), int(min(r1, len(height)))), slice(int(c0), int(min(c1, len(height))))
        need = melt[rows, columns] & (height[rows, columns] < level - 0.3)
        # Where the ground stands over the lava, a tile under it isn't seen.
        allowed = ndimage.binary_dilation(need) | (height[rows, columns] >= level + 0.2)
        add(rows, columns, need, allowed, level, 0)
        # The hotter color: around the foot of the needle in the lake, and in the middle of a pond.
        x, y = np.meshgrid(side[columns], side[rows])
        if r1 - r0 > 80:
            near = np.hypot(x, y) < HOT_TO
            add(rows, columns, need & near, near, level + 0.3, 1)
        else:
            near = np.hypot(x - x.mean(), y - y.mean()) < min(r1 - r0, c1 - c0) * CELL * 0.14
            add(rows, columns, need & near, need & near, level + 0.3, 1)
    print(len(found), "tiles of lava")
    assert len(found) <= 600, f"{len(found)} tiles of lava"
    return found


# Plants that grow on the ground, by how their names in open.json begin.
GREEN = ("Brush", "Grass", "DeadTree", "Tree:")


def ash(land):
    """The tones of the ground, as kinds of ground, 0 where it stays as it is: the darkest around the needle, ash a small step
    paler further out, in large shapes with ragged rims, and a scorched ring around every pond."""
    cells = arena_export.middles(land["h"]).shape
    side = axis(cells[0] + 1)[:-1] + CELL / 2
    x, y = np.meshgrid(side, side)
    noise = lambda size, seed: arena_export.noise(cells, size, seed)
    far = np.hypot(x, y) + noise(620, 101) * 360 + noise(190, 102) * 150 + noise(34, 103) * 45 + noise(12, 104) * 22
    stains = np.zeros(cells, np.uint8)
    stains[far > 1250] = arena_export.PATCH
    stains[far > 2080] = arena_export.CRUST
    pool = arena_export.middles(land["second"].astype(float)) >= 0.5
    away = ndimage.distance_transform_edt(~pool) * CELL + noise(30, 105) * 9 + noise(11, 106) * 5
    # The ground around lava stays black, and right beside it it's burnt darker still.
    stains[away < 90] = 0
    stains[(away < 34) & ~pool] = arena_export.PATCH
    driven(stains, land, x, y, noise(26, 107) * 3 + noise(9, 108) * 2)
    return stains


def driven(stains, land, x, y, ragged):
    """The tones of the ash lay over what people drove and walked on, so no way showed in the red ground. Every yard is trodden
    earth, and every road and a track from each lift to the nearest road have the color of the roads."""
    for at_x, at_y, turned, left, front, right, back in land["yards"]:
        u = (x - at_x) * np.cos(turned) + (y - at_y) * np.sin(turned)
        v = (y - at_y) * np.cos(turned) - (x - at_x) * np.sin(turned)
        out = np.maximum(np.maximum(left - u, u - right), np.maximum(front - v, v - back))
        stains[out + ragged * 2 < 0] = arena_export.RUT
    roads = land["roads"]
    ways = [roads[roads[:, 2] == number, :2] for number in np.unique(roads[:, 2])]
    for pad in land["pads"][:, :2]:
        goal = roads[np.hypot(*(roads[:, :2] - pad).T).argmin(), :2]
        ways.append(np.array((pad, goal)))
    drawn = np.zeros(stains.shape, bool)
    for way in ways:
        for a, b in zip(way[:-1], way[1:]):
            steps = np.linspace(0, 1, int(np.hypot(*(b - a)) / CELL) + 2)[:, None]
            for px, py in a + steps * (b - a):
                column, row = (int((v + RADIUS) / CELL) for v in (px, py))
                if 0 <= row < len(drawn) and 0 <= column < len(drawn):
                    drawn[row, column] = True
    stains[ndimage.distance_transform_edt(~drawn) * CELL + ragged < 15] = arena_export.ROAD


def rooted(land, path):
    """Takes away the plants that stand at the edge of a cliff. The game breaks its rock into blocks that the map doesn't have,
    so a bush there hung in the air."""
    with open(path) as file:
        places = json.load(file)
    # How far each place stands over the lowest ground within 20 studs of the map. At the foot of a cliff that is nothing.
    drop = land["h"] - ndimage.minimum_filter(land["h"], 11)

    def stands(place):
        x, _, z = place["at"][:3]
        row, column = (int(np.clip(round((v + RADIUS) / CELL), 0, len(drop) - 1)) for v in (-z, x))
        return not place["piece"].startswith(GREEN) or drop[row, column] < 10

    kept = [place for place in places if stands(place)]
    print(len(places) - len(kept), "plants taken from the edges of cliffs")
    with open(path, "w") as file:
        json.dump(kept, file, separators=(",", ":"))
