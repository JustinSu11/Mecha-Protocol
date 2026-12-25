"""Puts the wrecks of wrecks.py onto the land of arena_land.py, and checks that every mech still gets everywhere.

    python3 arena_places.py giant <giant.npy>                    where the fallen giant's solid boxes are, for arena_land.py
    python3 arena_places.py fixed <land.npz> <wrecks.json>       the giant, the scrap walls and the rocks
    python3 arena_places.py faces <land.npz> <wrecks.json>       which way the mech on each lift looks, written into the land
    python3 arena_places.py check <land.npz> <wrecks.json> <0-3> every wreck at every site and turn, a quarter at a time

`fixed` adds the places to what wrecks.py wrote, under "fixed", for wrecks.luau. All places here are studs on the map of
6,400 studs, y to the north; the ones in wrecks.json are studs of the game. `check` prints each mix that keeps the biggest
mech from a lift or a site, or sends it far around. It takes about two minutes.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_sight  # noqa: E402
import stadium  # noqa: E402
import wrecks  # noqa: E402

RADIUS, CELL = 3200, 4
# Ways are searched on a grid with cells this wide.
STEP = 3 * CELL
# Steeper ground than this stops a mech, in degrees.
STEEPEST = 32
# Half of the room that the biggest mech and a small one need.
BIGGEST, SMALL = 66, 24
# What hangs higher over the ground than this (350 studs in the game) blocks neither a view nor a mech.
OVERHEAD = 140
GIANT = Matrix.Translation((0, -40, 0))
WALLS = (wrecks.plate_wall, wrecks.giant_hand, wrecks.scrap_heap, wrecks.giant_leg, wrecks.plate_wall_2)
# What the giant lost when its side was torn open, on a trail from the hole: where, turned how far, tilted how far (in degrees)
# and how deep it sticks in the ground.
LOST = (
    (wrecks.fallen_plate, -420, 420, 20, 34, 10),
    (wrecks.fallen_rib, -640, 260, 75, 0, 14),
    (wrecks.fallen_plate, -560, -330, 115, -52, 4),
    (wrecks.fallen_plate, -880, 330, 200, 24, 14),
    (wrecks.fallen_plate, 470, 330, 160, 41, 6),
    (wrecks.fallen_plate, 760, -230, 60, -30, 10),
)
SITE_ORDER = (
    "power_plant",
    "container_yard",
    "crushed_cars",
    "quarry",
    "refinery",
    "town",
    "tank_farm",
    "harbor",
    "building_site",
    "antennas",
)
AXIS = np.linspace(-RADIUS, RADIUS, 2 * RADIUS // CELL + 1)


def boxes(wreck, frame):
    """The eight corners of each solid box of a wreck that stands at `frame`."""
    found = []
    for box in wrecks.shapes(wreck):
        at, half = frame @ box["frame"], [side / 2 for side in box["size"]]
        found.append(
            [at @ Vector((i * half[0], j * half[1], k * half[2])) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        )
    return np.array(found).reshape(-1, 8, 3)


class Land:
    def __init__(self, path):
        with np.load(path) as land:
            self.height, self.slope, self.road = land["h"], land["slope"], land["road"]
            self.pads, self.sites, self.earth = land["pads"], land["sites"], land["earth"]
        across, along = np.meshgrid(AXIS, AXIS)
        rise = np.gradient(ndimage.gaussian_filter(self.height, 5), CELL)
        steep = np.degrees(np.arctan(np.hypot(*rise))) > STEEPEST
        closed = ndimage.maximum_filter(steep | (np.hypot(across, along) > RADIUS - 10), 3)
        self.closed = closed[::3, ::3]
        self.ways_from = [0]
        for _ in range(7):
            gaps = [np.hypot(*(self.pads - self.pads[index]).T) for index in self.ways_from]
            self.ways_from.append(int(np.argmax(np.min(gaps, 0))))

    def at(self, x, y):
        row, column = (int(np.clip(round((v + RADIUS) / CELL), 0, len(AXIS) - 1)) for v in (y, x))
        return float(self.height[row, column])

    def circles(self, corners):
        """Circles that cover solid boxes: x, y, radius and top. They say what blocks a view or a mech."""
        circles = []
        for box in corners:
            start = box[0]
            sides = box[4] - start, box[2] - start, box[1] - start
            counts = [max(1, int(np.linalg.norm(side) / 18)) for side in sides]
            tops = {}
            for index in np.ndindex(*counts):
                x, y, z = start + sum(side * (i + 0.5) / n for side, i, n in zip(sides, index, counts))
                if z - self.at(x, y) <= OVERHEAD:
                    cell = round(x / 14), round(y / 14)
                    tops[cell] = max(tops.get(cell, (-1e9,)), (z + 9, x, y))
            circles.extend((x, y, 11, top) for top, x, y in tops.values())
        return circles

    def with_circles(self, circles, closed):
        """The grid of closed ground with these circles closed as well."""
        closed = closed.copy()
        for x, y, *_ in circles:
            row, column = int(round((y + RADIUS) / STEP)), int(round((x + RADIUS) / STEP))
            closed[max(row - 1, 0) : row + 2, max(column - 1, 0) : column + 2] = True
        return closed


def open_ground(closed, half):
    """The largest piece of ground where a mech fits that needs `half` studs of room around its middle."""
    labels, _ = ndimage.label(ndimage.distance_transform_edt(~closed) * STEP > half)
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    return labels == sizes.argmax()


def reach(land, closed):
    """How many lifts the biggest mech gets to, how close it gets to each site, and how much ground it has."""
    ground = open_ground(closed, BIGGEST)
    lifts = 0
    for x, y in land.pads:
        rows, columns = (
            slice(max(int((v - 60 + RADIUS) / STEP), 0), int((v + 60 + RADIUS) / STEP) + 1) for v in (y, x)
        )
        lifts += bool(ground[rows, columns].any())
    axis = AXIS[::3]
    gaps = [float(np.where(ground, np.hypot(axis[None] - x, axis[:, None] - y), 9e9).min()) for x, y, _ in land.sites]
    return lifts, gaps, ground.sum()


def ways(land, closed, half=BIGGEST):
    """How far a mech drives from eight lifts to all 32, in studs."""
    ground = open_ground(closed, half)
    rows, columns = ground.shape
    index = np.full(ground.shape, -1)
    index[ground] = np.arange(ground.sum())
    starts, ends, studs = [], [], []
    for down, right in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = index[: rows - down, max(-right, 0) : columns - max(right, 0)]
        b = index[down:, max(right, 0) : columns + min(right, 0)]
        both = (a >= 0) & (b >= 0)
        starts.append(a[both])
        ends.append(b[both])
        studs.append(np.full(both.sum(), STEP * math.hypot(down, right)))
    count = int(ground.sum())
    graph = sparse.csr_matrix((np.concatenate(studs), (np.concatenate(starts), np.concatenate(ends))), (count, count))
    cells = np.argwhere(ground)
    lifts = [
        int(np.argmin(((cells - np.array([(y + RADIUS) / STEP, (x + RADIUS) / STEP])) ** 2).sum(1)))
        for x, y in land.pads
    ]
    return dijkstra(graph, directed=False, indices=[lifts[start] for start in land.ways_from])[:, lifts]


def site_circles(land, site, wreck, turns):
    x, y, _ = land.sites[site]
    return land.circles(
        boxes(wreck, Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(turns * math.pi / 2, 4, "Z"))
    )


class Covers:
    """Finds spots for a few large scrap walls: first between lifts that still see each other, then where the view is
    longest. `circles` is what already stands there."""

    def __init__(self, land, circles):
        self.land, self.spots = land, []
        self.across, self.along = np.meshgrid(AXIS, AXIS)
        self.ground = land.height.astype(np.float64)
        self.tops = self.ground.copy()
        self.random = np.random.default_rng(2)
        # Side roads and the edge stay free, and so do sites, lifts and the tunnel through the giant's chest.
        taken = (land.road < 158) | (np.hypot(self.across, self.along) > 2960)
        taken |= ndimage.gaussian_filter(land.slope, 2) > 24
        for places, half in ((land.sites, 345), (land.pads, 186)):
            for x, y, *_ in places:
                taken |= np.maximum(np.abs(self.across - x), np.abs(self.along - y)) < half
        for x, y, radius, top in circles:
            self.stamp(x, y, radius, top)
            taken[self.window(x, y, radius + 20)] |= self.disk(x, y, radius + 20)
        taken |= (np.abs(self.across) < 420) & (np.abs(self.along) < 470)
        self.room = ndimage.distance_transform_edt(~taken) * CELL

    def window(self, x, y, radius):
        return tuple(
            slice(max(int((v - radius + RADIUS) / CELL), 0), int((v + radius + RADIUS) / CELL) + 2) for v in (y, x)
        )

    def disk(self, x, y, radius):
        window = self.window(x, y, radius)
        return np.hypot(self.across[window] - x, self.along[window] - y) < radius

    def stamp(self, x, y, radius, top):
        window = self.window(x, y, radius)
        tops = self.tops[window]
        self.tops[window] = np.where(self.disk(x, y, radius), np.maximum(tops, top), tops)

    def value(self, field, x, y):
        row, column = (int(np.clip((v + RADIUS) / CELL, 0, len(AXIS) - 1)) for v in (y, x))
        return field[row, column]

    def is_free(self, x, y, turn, far):
        return min(self.value(self.room, x + s * far * np.cos(turn), y + s * far * np.sin(turn)) for s in (-1, 1)) > 6

    def put(self, x, y, turn, longest):
        """Puts a wall there, turned the way that leaves it the most room. Returns whether it fits."""
        half, best = 0, turn
        for off in np.linspace(-0.6, 0.6, 7):
            long = 0
            while long < longest and self.is_free(x, y, turn + off, long + 10):
                long += 10
            if long > half + (abs(off) > 0.3) * 10:
                half, best = long, turn + off
        if half < 36:
            return False
        top = self.value(self.ground, x, y) + self.random.uniform(125, 190) * 0.92
        for along in np.arange(-half + 14, half - 13, 26):
            self.stamp(x + along * np.cos(best), y + along * np.sin(best), 19, top)
        self.spots.append((x, y, best))
        return True

    def between_lifts(self):
        pads = self.land.pads
        gaps = np.hypot(*(pads[:, None] - pads[None]).transpose(2, 0, 1))
        pairs = ((gaps[i, j], i, j) for i in range(len(pads)) for j in range(i) if gaps[i, j] < 1500)
        for gap, i, j in sorted(pairs):
            a, b = pads[i], pads[j]
            if not arena_sight.sees(self.tops, *a, *b, 0.0) and not arena_sight.sees(self.ground, *a, *b, 50.0):
                continue
            ahead = (b - a) / gap
            aside = np.array([-ahead[1], ahead[0]])
            spots = [
                a + ahead * gap * share + aside * off
                for share in np.linspace(0.2, 0.8, 13)
                for off in (0, 25, -25, 50, -50)
            ]
            spots = [
                spot
                for spot in spots
                if self.value(self.room, *spot) > 12
                and all(np.hypot(spot[0] - x, spot[1] - y) > 120 for x, y, _ in self.spots)
            ]
            if spots:
                x, y = max(spots, key=lambda spot: min(self.value(self.room, *spot), 50))
                self.put(x, y, np.arctan2(aside[1], aside[0]), 95)

    def across_long_views(self):
        axis = np.arange(-2920, 2921, 60.0)
        spots = np.array([(x, y) for x in axis for y in axis if np.hypot(x, y) < 2920])
        around = cKDTree(spots).query_ball_point(spots, 170)
        room = np.array([self.value(self.room, x, y) for x, y in spots])
        dead = np.zeros(len(spots), bool)
        for _ in range(18):
            count, far = arena_sight.openness(self.ground, self.tops, spots, 50.0, 800.0, 16)
            score = np.array([count[near].mean() for near in around])
            score[dead | (room < 14)] = -1
            for x, y, _ in self.spots:
                score[np.hypot(spots[:, 0] - x, spots[:, 1] - y) < 170] = -1
            for _ in range(5):
                index = int(np.argmax(score))
                if score[index] < 2.5:
                    break
                view = np.minimum(far[index], 1500)
                longest = max(range(8), key=lambda k: view[k] + view[k + 8])
                fits = self.put(*spots[index], longest * np.pi / 8 + np.pi / 2, 110)
                dead[index] |= not fits
                score[np.hypot(*(spots - spots[index]).T) < (400 if fits else 50)] = -1

    def find(self):
        self.between_lifts()
        self.across_long_views()
        return self.spots


class Places:
    """Adds pieces to the arena one by one. A piece stays only if the biggest mech loses nothing but a little ground."""

    def __init__(self, land, circles):
        self.land, self.circles, self.fixed = land, circles, []
        self.closed = land.with_circles(circles, land.closed)
        self.now = reach(land, self.closed)
        self.first_ways = ways(land, self.closed)

    def fits(self, circles, loss):
        closed = self.land.with_circles(circles, self.closed)
        lifts, gaps, ground = found = reach(self.land, closed)
        if lifts < self.now[0] or ground < self.now[2] - loss:
            return False
        if any(gap > before + 90 for before, gap in zip(self.now[1], gaps)):
            return False
        if (ways(self.land, closed) > self.first_ways * 1.25 + 250).any():
            return False
        self.closed, self.now = closed, found
        return True

    def add(self, piece, frame, **more):
        self.fixed.append({"piece": piece, "at": wrecks.frame(frame), **more})


def put_walls(places, spots):
    """The scrap walls. One that would send the biggest mech far around moves a little or turns."""
    land, made = places.land, [make() for make in WALLS]
    walk = open_ground(land.closed, SMALL)
    moves = [(0, 0, 0)] + [
        (far * math.cos(way), far * math.sin(way), turn)
        for far in (0, 90, 170)
        for turn in (math.pi / 2, 0, math.pi / 4)
        for way in ([0] if far == 0 else np.arange(0, 6.2, math.pi / 4))
    ]
    walls = []

    def is_free(x, y):
        row, column = int((y + RADIUS) / CELL), int((x + RADIUS) / CELL)
        return (
            np.hypot(*(land.pads - (x, y)).T).min() >= 290
            and np.maximum(np.abs(land.sites[:, 0] - x), np.abs(land.sites[:, 1] - y)).min() >= 330
            and land.road[row, column] >= 200
            and land.slope[row, column] <= 20
            and all(math.hypot(x - a, y - b) >= 240 for a, b in walls)
        )

    for index, (x0, y0, turn0) in enumerate(spots):
        wall = made[index % len(made)]
        # On a peak where nobody gets, it hides nobody.
        row, column = int((y0 + RADIUS) / STEP), int((x0 + RADIUS) / STEP)
        if not walk[max(row - 8, 0) : row + 9, max(column - 8, 0) : column + 9].any():
            print("no way to the wall at", round(x0), round(y0))
            continue
        for dx, dy, more in moves:
            x, y, turn = x0 + dx, y0 + dy, turn0 + more
            if (dx or dy or more) and not is_free(x, y):
                continue
            low = min(land.at(x + far * math.cos(turn), y + far * math.sin(turn)) for far in (-60, 0, 60))
            frame = Matrix.Translation((x, y, low - 2)) @ Matrix.Rotation(turn, 4, "Z")
            circles = land.circles(boxes(wall, frame))
            if places.fits(circles, 1500):
                places.circles += circles
                places.add(wall.name, frame)
                walls.append((x, y))
                break
        else:
            print("no room for the wall at", round(x0), round(y0))
    return walls


def put_rocks(places, taken):
    """Groups of three to six rocks at the foot of cliffs. `taken` is where other pieces stand."""
    land, coarse = places.land, places.land.height[::4, ::4]
    cliff = ndimage.maximum_filter(coarse, 17) - coarse > 105
    level = (coarse - ndimage.minimum_filter(coarse, 5) < 30) & (land.slope[::4, ::4] < 24)
    foot = np.argwhere(cliff & level & (land.road[::4, ::4] > 232))
    random = np.random.default_rng(4)
    groups = []
    for row, column in foot[random.permutation(len(foot))]:
        x, y = -RADIUS + column * 16, -RADIUS + row * 16
        if np.hypot(x, y) > 2750 or np.hypot(*(land.pads - (x, y)).T).min() < 285:
            continue
        if np.maximum(np.abs(land.sites[:, 0] - x), np.abs(land.sites[:, 1] - y)).min() < 350:
            continue
        if (
            any(math.hypot(x - a, y - b) < 260 for a, b in groups)
            or min(math.hypot(x - a, y - b) for a, b in taken) < 150
        ):
            continue
        if not places.fits([(x + dx, y + dy) for dx in (-30, 0, 30) for dy in (-30, 0, 30)], 450):
            continue
        groups.append((x, y))
        for index in range(random.integers(3, 7)):
            radius = float((62, 40, 28, 18, 14, 10)[index] * random.uniform(0.75, 1.3))
            turn = Matrix.Rotation(random.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(random.uniform(-0.4, 0.4), 4, "X")
            scale = [round(radius / 50 * v, 3) for v in (1, random.uniform(0.7, 0.95), random.uniform(0.7, 1))]
            kind = random.integers(1, 7)
            for tried in range(20):
                way = random.uniform(0, 6.28)
                far = tried * 5 if index == 0 else 48 + index * 11 + tried * 2
                px, py = x + math.cos(way) * far, y + math.sin(way) * far
                # Level under the whole rock, so it neither hangs in the air nor hides in the cliff.
                i, j, k = int((py + RADIUS) / CELL), int((px + RADIUS) / CELL), max(2, int(radius * 0.65 / CELL))
                under = land.height[i - k : i + k + 1, j - k : j + k + 1]
                if np.ptp(under) < max(9, radius * 0.6):
                    frame = Matrix.Translation((px, py, float(under.min()) + radius * 0.3)) @ turn
                    places.add(f"Boulder{kind}", frame, scale=scale)
                    if index < 2:
                        places.circles.append((px, py, radius * 0.8, land.at(px, py) + radius))
                    break


def put_stones(land, taken, free=None, most=280):
    """Groups of stones for open ground, each where the emptiest place is, until nothing is emptier than a mech crosses in two
    seconds. `taken` is where other things stand, with how far around them it isn't empty. `free` is False on ground where no
    stone lies, such as water. They lie as steep as the ground does. Every fourth one has a small boulder beside it."""
    n = len(AXIS)
    across, along = np.meshgrid(AXIS, AXIS)
    # What gives the eye something already: cliffs and slopes, and whatever stands there.
    slope = ndimage.gaussian_filter(land.slope, 1.5)
    seen = (slope > 20) | (np.hypot(across, along) > RADIUS - 60)
    for x, y, far in taken:
        rows, columns = (
            slice(max(int((v - far + RADIUS) / CELL), 0), int((v + far + RADIUS) / CELL) + 2) for v in (y, x)
        )
        seen[rows, columns] |= np.hypot(across[rows, columns] - x, along[rows, columns] - y) < far
    empty = ndimage.distance_transform_edt(~seen) * CELL
    # Roads, lifts and sites stay clear.
    clear = (land.road > 84) & (slope < 14) & (np.hypot(across, along) < RADIUS - 130)
    for x, y in land.pads:
        clear &= np.maximum(np.abs(across - x), np.abs(along - y)) > 150
    for x, y, _ in land.sites:
        clear &= np.hypot(across - x, along - y) > 300
    if free is not None:
        clear &= free
    random, found = np.random.default_rng(6), []
    while len(found) < most:
        room = np.where(clear, empty, 0)
        widest = room.max()
        if widest < 95:
            break
        # Not in the very middle, or they stand in rows.
        spots = np.argwhere(room > widest * 0.82)
        row, column = spots[random.integers(len(spots))]
        x, y = AXIS[column], AXIS[row]
        reach_ = 7
        window = np.s_[max(row - reach_, 0) : row + reach_ + 1, max(column - reach_, 0) : column + reach_ + 1]
        flat = np.c_[across[window].ravel() - x, along[window].ravel() - y, np.ones(across[window].size)]
        (a, b, middle), *_ = np.linalg.lstsq(flat, land.height[window].ravel(), rcond=None)
        off = np.abs(flat @ (a, b, middle) - land.height[window].ravel()).max()
        far = np.hypot(across - x, along - y)
        if off > 3.5:
            clear &= far > 30
            continue
        empty = np.minimum(empty, np.maximum(far - 20, 0))
        up = Vector((-a, -b, 1)).normalized()
        turned = Vector((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4() @ Matrix.Rotation(
            random.uniform(0, 6.28), 4, "Z"
        )
        size = float(random.uniform(0.85, 1.3))
        found.append((x, y, float(middle) - off * 0.4, turned, size, int(random.integers(1, 4))))
    print(f"{len(found)} groups of stones, and {widest * 2 * wrecks.GROW:.0f} studs is the widest empty circle")
    return found


def put_lost(places, walls):
    """The pieces of the giant around it. Each may move up to 260 studs to a place where it bars no way."""
    land, count = places.land, 0
    for make, x0, y0, turned, tilt, deep in LOST:
        piece = make()
        for far, way in [(0, 0)] + [
            (far, way) for far in (50, 100, 150, 200, 260) for way in np.arange(0, 6.2, math.pi / 4)
        ]:
            x, y = x0 + far * math.cos(way), y0 + far * math.sin(way)
            row, column = int((y + RADIUS) / CELL), int((x + RADIUS) / CELL)
            free = (
                np.hypot(*(land.pads - (x, y)).T).min() >= 200
                and land.road[row, column] >= 130
                and land.slope[row, column] <= 26
            )
            if not free or any(math.hypot(x - a, y - b) < 170 for a, b in walls):
                continue
            frame = Matrix.Translation((x, y, land.at(x, y) - deep)) @ Matrix.Rotation(math.radians(turned), 4, "Z")
            frame = frame @ Matrix.Rotation(math.radians(tilt), 4, "X")
            circles = land.circles(boxes(piece, frame))
            if places.fits(circles, 1000):
                places.circles += circles
                places.add(piece.name, frame)
                walls.append((x, y))
                count += 1
                break
        else:
            print("no room for", piece.name, "at", x0, y0)
    print(count, "pieces of the giant around it")


def put_plants(places, most=320, scraps=40):
    """Dry grass, bushes and dead trees: six in ten groups along the foot of the cliffs, three beside the roads and one out in the
    open. And scrap that fell off along the roads."""
    land, random = places.land, np.random.default_rng(10)
    level = ndimage.maximum_filter(land.height, 5) - ndimage.minimum_filter(land.height, 5) < 2.2
    across, along = np.meshgrid(AXIS, AXIS)
    level &= (land.road > 88) & (np.hypot(across, along) < RADIUS - 100)
    for x, y in land.pads:
        level &= np.maximum(np.abs(across - x), np.abs(along - y)) > 104
    for x, y, _ in land.sites:
        level &= np.hypot(across - x, along - y) > 268
    cliff = ndimage.maximum_filter(land.height, 15) - land.height > 34
    beside = land.road < 122
    taken = []

    def spread(where, count, apart, make):
        spots, left = np.argwhere(where), count
        for row, column in spots[random.permutation(len(spots))]:
            x, y = AXIS[column] + random.uniform(-2, 2), AXIS[row] + random.uniform(-2, 2)
            if left == 0:
                return
            if all(math.hypot(x - a, y - b) > apart for a, b in taken):
                taken.append((x, y))
                left -= 1
                make(x, y)

    def grow(names):
        def make(x, y):
            frame = Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
            size = round(float(random.uniform(0.8, 1.35)), 3)
            places.add(str(random.choice(names)), frame, scale=[size] * 3)

        return make

    grass, brush, trees = ["Grass1", "Grass2"], ["Brush1", "Brush2"], ["DeadTree1", "DeadTree2"]
    spread(level & cliff & ~beside, most * 6 // 10, 44, grow(grass + brush * 2 + trees))
    spread(level & beside, most * 3 // 10, 60, grow(grass * 2 + brush))
    spread(level & ~cliff & ~beside, most // 10, 130, grow(grass + brush + trees))

    def drop(x, y):
        frame = Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        places.add(f"RoadScrap{random.integers(1, 4)}", frame)

    spread(level & beside & ~cliff, scraps, 120, drop)
    print(len(taken), "groups of plants and scrap")


def put_debris(places, count=80):
    """What stuck out of the ground when the giant fell, and what broke off it, at the foot of the earth around it."""
    land, random = places.land, np.random.default_rng(11)
    edge = land.earth & ~ndimage.binary_erosion(land.earth, iterations=9) & (land.road > 112)
    spots, found = np.argwhere(edge), []
    for row, column in spots[random.permutation(len(spots))]:
        x, y = AXIS[column], AXIS[row]
        if any(math.hypot(x - a, y - b) < 24 for a, b in found):
            continue
        found.append((x, y))
        turn = Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        kind = random.random()
        if kind < 0.45:
            radius = float(random.uniform(3, 8))
            frame = Matrix.Translation((x, y, land.at(x, y) + radius * 0.2)) @ turn
            scale = [round(radius / 50 * v, 3) for v in (1, random.uniform(0.6, 0.9), random.uniform(0.7, 1))]
            places.add(f"Boulder{random.integers(1, 7)}", frame, scale=scale)
        elif kind < 0.7:
            size = round(float(random.uniform(0.6, 0.9)), 3)
            places.add(
                f"Rubble{random.integers(1, 4)}",
                Matrix.Translation((x, y, land.at(x, y) - 0.4)) @ turn,
                scale=[size] * 3,
            )
        else:
            places.add(f"RoadScrap{random.integers(1, 4)}", Matrix.Translation((x, y, land.at(x, y))) @ turn)
        if len(found) == count:
            break
    print(len(found), "pieces in the earth around the giant")


def faces(land, path, file):
    """Which way the mech on each lift looks: where it can see far, with a landmark in view and no wall in its face. In degrees
    to the left, from the east."""
    with open(path) as listed:
        fixed = json.load(listed)["fixed"]
    height = land.height.copy()
    across, along = np.meshgrid(AXIS, AXIS)
    # What stands on the land hides the view as well.
    tall = {
        "PlateWall": (70, 100),
        "PlateWall2": (70, 100),
        "GiantHand": (45, 90),
        "ScrapHeap": (60, 50),
        "GiantLeg": (60, 60),
    }
    for place in fixed:
        x, y = place["at"][0] / wrecks.GROW, -place["at"][2] / wrecks.GROW
        far, high = tall.get(place["piece"], (0, 0))
        if place["piece"].startswith("Boulder"):
            far, high = 50 * place["scale"][0], 45 * place["scale"][1]
        if far > 12:
            near = np.hypot(across - x, along - y) < far
            height[near] = np.maximum(height[near], land.at(x, y) + high)
    for x, y, _ in land.sites:  # a wreck hides what is behind it, but it is something to look at
        near = np.hypot(across - x, along - y) < 150
        height[near] += 30
    marks = [(0, 0, 150, 2.0)] + [(x, y, z + 40, 1.0) for x, y, z in land.sites]
    far = np.arange(24, 2400, 8.0)
    ways = np.radians(np.arange(0, 360, 3))
    turns, worst = [], []
    for x, y in land.pads:
        eye = land.at(x, y) + 34
        columns = np.clip((x + np.cos(ways)[:, None] * far + RADIUS) / CELL, 0, len(AXIS) - 1).astype(int)
        rows = np.clip((y + np.sin(ways)[:, None] * far + RADIUS) / CELL, 0, len(AXIS) - 1).astype(int)
        up = (height[rows, columns] - eye) / far
        # How far one sees before something reaches 8 degrees over the horizon, and how high it is right in front.
        stops = up > 0.14
        seen = np.where(stops.any(1), far[stops.argmax(1)], far[-1])
        close = np.clip(up[:, far < 170].max(1), 0, 1)
        # Every way counts with the 30 degrees on both sides of it, the middle most.
        fan = np.array([1, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6, 6, 6, 5, 5, 4, 4, 3, 3, 2, 1], float)
        around = lambda v: ndimage.convolve1d(v, fan / fan.sum(), mode="wrap")
        good = around(np.minimum(seen, 1500) / 1500) * 2.2 - around(close) * 3
        road = around((land.road[rows, columns] < 60)[:, far < 420].any(1).astype(float))
        good += road * 0.5
        for a, b, top, worth in marks:
            way, gap = math.atan2(b - y, a - x), math.hypot(a - x, b - y)
            index = int(round(math.degrees(way) / 3)) % len(ways)
            line = far < gap - 160
            if gap < 2300 and (not line.any() or up[index][line].max() < (top - eye) / gap):
                off = np.abs((ways - way + math.pi) % (2 * math.pi) - math.pi)
                good += worth * np.clip(1.25 - gap / 2600, 0.2, 1) * np.clip(1 - np.degrees(off) / 34, 0, 1)
        # Toward the middle of the arena, if nothing else decides.
        good += 0.25 * np.cos(ways - math.atan2(-y, -x))
        best = int(good.argmax())
        turns.append(best * 3)
        worst.append(
            (round(float(np.min(seen[np.arange(best - 7, best + 8) % len(ways)]))), round(float(close[best]), 2))
        )
    with np.load(file) as old:
        kept = {name: old[name] for name in old}
    np.savez_compressed(file, **{**kept, "faces": np.array(turns, float)})
    print("the least one sees in the middle of each view, and how high the ground right in front is:", worst)


def game(place):
    """A place in studs of the game."""
    return {**place, "at": [round(v * wrecks.GROW, 3) for v in place["at"][:3]] + place["at"][3:]}


def fix(land, path):
    giant = boxes(wrecks.fallen_giant(), GIANT)
    circles = land.circles(giant)
    # One roll of the sites, so that the walls go where the wrecks don't hide anybody.
    random = np.random.default_rng(3)
    for site, name in enumerate(SITE_ORDER):
        circles += site_circles(land, site, wrecks.MODULES[name](), random.integers(4))
    places = Places(land, circles)
    places.add("FallenGiant", GIANT)
    walls = put_walls(places, Covers(land, list(circles)).find())
    put_lost(places, walls)
    put_rocks(places, [tuple(box[:, :2].mean(0)) for box in giant] + walls)
    # What keeps the ground from being empty, and how wide it is.
    seen = (
        [(*box[:, :2].mean(0), 30) for box in giant]
        + [(x, y, 60) for x, y in walls]
        + [(x, y, 290) for x, y, _ in land.sites]
    )
    seen += [(x, y, 80) for x, y in land.pads] + [(*place["at"][:1], -place["at"][2], 40) for place in places.fixed]
    for index, (x, y, z, turned, size, kind) in enumerate(put_stones(land, seen)):
        places.add(f"Rubble{kind}", Matrix.Translation((x, y, z)) @ turned, scale=[round(size, 3)] * 3)
        if index % 4 == 0:
            way, radius = index * 2.4, 8 + index % 7
            px, py = x + 26 * math.cos(way), y + 26 * math.sin(way)
            frame = Matrix.Translation((px, py, land.at(px, py) + radius * 0.3)) @ Matrix.Rotation(way, 4, "Z")
            places.add(
                f"Boulder{index // 4 % 6 + 1}",
                frame,
                scale=[round(radius / 50, 3), round(radius / 62, 3), round(radius / 54, 3)],
            )
    put_debris(places)
    put_plants(places)
    with open(path) as file:
        listed = json.load(file)
    listed["fixed"] = [game(place) for place in places.fixed] + list(stadium.places())
    with open(path, "w") as file:
        json.dump(listed, file, separators=(",", ":"))
    print(
        len(walls),
        "walls,",
        len(places.fixed) - len(walls) - 1,
        "other pieces, the biggest mech gets to",
        places.now[0],
        "lifts",
    )


def check(land, path, part):
    made = {name: make() for name, make in wrecks.MODULES.items()}
    pieces = {make().name: make for make in (wrecks.fallen_giant, *WALLS, wrecks.fallen_plate, wrecks.fallen_rib)}
    with open(path) as file:
        fixed = json.load(file)["fixed"]
    circles = []
    for place in fixed:
        x, height, z, *turn = place["at"]
        x, y, height = x / wrecks.GROW, -z / wrecks.GROW, height / wrecks.GROW
        if place["piece"] in pieces:
            # wrecks.frame turned y north into z south.
            rows = np.array(turn).reshape(3, 3)
            flip = np.array([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
            frame = Matrix.Translation((x, y, height)) @ Matrix((flip.T @ rows @ flip).tolist()).to_4x4()
            circles += land.circles(boxes(pieces[place["piece"]](), frame))
        elif place["piece"].startswith("Boulder") and place["scale"][0] > 0.55:
            circles.append((x, y))
    base = land.with_circles(circles, land.closed)
    shortest = np.maximum(ways(land, base), 300)
    print("without the sites:", reach(land, base)[0], "lifts")

    def longer(closed):
        return float((ways(land, closed) / shortest).max())

    bad = 0
    mixes = [(site, name, turns) for site in range(len(land.sites)) for name in made for turns in range(4)]
    for site, name, turns in mixes[part::4]:
        closed = land.with_circles(site_circles(land, site, made[name], turns), base)
        lifts, gaps, _ = reach(land, closed)
        if lifts < len(land.pads) or gaps[site] > 520 or longer(closed) > 1.6:
            bad += 1
            print(
                "site", site + 1, name, turns, "lifts", lifts, "gap", round(gaps[site]), "way", round(longer(closed), 2)
            )
    random = np.random.default_rng(part)
    fewest, farthest = len(land.pads), 0
    for _ in range(12):
        closed = base
        for site, name in enumerate(random.permutation(list(made))[: len(land.sites)]):
            closed = land.with_circles(site_circles(land, site, made[name], int(random.integers(4))), closed)
        fewest, farthest = min(fewest, reach(land, closed)[0]), max(farthest, longer(closed))
    print(
        "bad mixes:", bad, "- in 12 matches at least", fewest, "lifts and at most", round(farthest, 2), "times the way"
    )


def main(task, *paths):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if task == "giant":
        np.save(paths[0], boxes(wrecks.fallen_giant(), GIANT))
    elif task == "fixed":
        fix(Land(paths[0]), paths[1])
    elif task == "faces":
        faces(Land(paths[0]), paths[1], paths[0])
    elif task == "check":
        check(Land(paths[0]), paths[1], int(paths[2]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
