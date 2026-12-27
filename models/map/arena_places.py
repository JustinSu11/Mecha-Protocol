"""Puts the wrecks of wrecks.py onto the land of arena_land.py, and checks that every mech still gets everywhere.

    python3 arena_places.py giant <giant.npy>                    where the fallen giant's solid boxes are, for arena_land.py
    python3 arena_places.py fixed <land.npz> <wrecks.json>       the giant, the scrap walls and the rocks
    python3 arena_places.py faces <land.npz> <wrecks.json>       which way the mech on each lift looks, written into the land
    python3 arena_places.py trails <land.npz> <wrecks.json>      only the ways to the places again, after `fixed`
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
import arena_export  # noqa: E402
import arena_sight  # noqa: E402
import low_gaps  # noqa: E402
import stadium  # noqa: E402
import tracks  # noqa: E402
import wrecks  # noqa: E402
from rocks import FACE_BAND, FACE_TALL, FACES, TOWERS  # noqa: E402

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


def corners(solid, frame=Matrix()):
    """The eight corners of each of these solid boxes, moved to `frame`."""
    found = []
    for box in solid:
        at, half = frame @ box["frame"], [side / 2 for side in box["size"]]
        found.append([at @ Vector((i * half[0], j * half[1], k * half[2])) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
    return np.array(found).reshape(-1, 8, 3)


def boxes(wreck, frame):
    """The eight corners of each solid box of a wreck that stands at `frame`."""
    return corners(wrecks.shapes(wreck), frame)


class Land:
    # How much a lift likes to look toward the middle of the arena.
    inward = 0.25
    # A lift near the stands turns no further from the middle than this, in degrees.
    aside = 180

    def __init__(self, path):
        with np.load(path) as land:
            self.height, self.slope, self.road = land["h"], land["slope"], land["road"]
            self.pads, self.sites, self.earth = land["pads"], land["sites"], land["earth"]
            self.roads = land["roads"]
            self.faces = land["faces"] if "faces" in land else None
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
        row, column = (min(max(round((v + RADIUS) / CELL), 0), len(AXIS) - 1) for v in (y, x))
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
            # What stands beyond the edge has a row under 0, which would count from the other end.
            closed[max(row - 1, 0) : max(row + 2, 0), max(column - 1, 0) : max(column + 2, 0)] = True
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
        rows, columns = (slice(max(int((v - 60 + RADIUS) / STEP), 0), int((v + 60 + RADIUS) / STEP) + 1) for v in (y, x))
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
    lifts = [int(np.argmin(((cells - np.array([(y + RADIUS) / STEP, (x + RADIUS) / STEP])) ** 2).sum(1))) for x, y in land.pads]
    return dijkstra(graph, directed=False, indices=[lifts[start] for start in land.ways_from])[:, lifts]


def site_circles(land, site, wreck, turns):
    x, y, _ = land.sites[site]
    return land.circles(boxes(wreck, Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(turns * math.pi / 2, 4, "Z")))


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
        return tuple(slice(max(int((v - radius + RADIUS) / CELL), 0), int((v + radius + RADIUS) / CELL) + 2) for v in (y, x))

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
            spots = [a + ahead * gap * share + aside * off for share in np.linspace(0.2, 0.8, 13) for off in (0, 25, -25, 50, -50)]
            spots = [
                spot
                for spot in spots
                if self.value(self.room, *spot) > 12 and all(np.hypot(spot[0] - x, spot[1] - y) > 120 for x, y, _ in self.spots)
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


# How far apart two scrap walls stand at least, in the order in which it is tried.
CLUMP = (200, 180, 165)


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

    def apart(x0, y0):
        """Moves for a wall that nearly touches another one: from the air the two look like one clump. The nearest places that keep 500
        studs of the game between them, or a little less where the lifts leave no more room."""
        for gap in CLUMP:
            for far in range(40, 241, 20):
                for way in np.arange(0, 2 * math.pi, math.pi / 12):
                    x, y = x0 + far * math.cos(way), y0 + far * math.sin(way)
                    row, column = int((y + RADIUS) / CELL), int((x + RADIUS) / CELL)
                    if (
                        np.abs(land.pads - (x, y)).max(1).min() >= 200
                        and np.maximum(np.abs(land.sites[:, 0] - x), np.abs(land.sites[:, 1] - y)).min() >= 330
                        and land.road[row, column] >= 158
                        and land.slope[row, column] <= 22
                        and all(math.hypot(x - a, y - b) >= gap for a, b in walls)
                    ):
                        yield from ((x - x0, y - y0, turn) for turn in (0, math.pi / 2))

    for index, (x0, y0, turn0) in enumerate(spots):
        wall = made[index % len(made)]
        # On a peak where nobody gets, it hides nobody.
        row, column = int((y0 + RADIUS) / STEP), int((x0 + RADIUS) / STEP)
        if not walk[max(row - 8, 0) : row + 9, max(column - 8, 0) : column + 9].any():
            print("no way to the wall at", round(x0), round(y0))
            continue
        clump = any(math.hypot(x0 - a, y0 - b) < CLUMP[0] for a, b in walls)
        aside = [move for _, move in zip(range(12), apart(x0, y0))] if clump else []
        for step, (dx, dy, more) in enumerate(aside + moves):
            x, y, turn = x0 + dx, y0 + dy, turn0 + more
            if step >= len(aside) and (dx or dy or more) and not is_free(x, y):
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


# How far the middle of a lost mech stays from that of a scrap heap: half of each, and room to drive between them.
HEAP_GAP = 150


def put_robots(places, goals=None):
    """A lost mech for each lift that has nothing to go to in view, or whose view of it is taken, beside the road. Gives the lines
    from those lifts to their mechs, which have to stay free. `goals` are those of goals_of, unless the map has others."""
    land, lines, found = places.land, [], []
    goals = goals or goals_of(land)
    made = [wrecks.lost_mech(kind) for kind in range(1, 6)]
    listed = [game(place) for place in places.fixed]
    height = with_pieces(land, listed)

    def even(room, most, road):
        """Where a mech can lie: how many cells are level around it, how much they may differ, and how far the road is."""
        low, high = ndimage.minimum_filter(land.height, room), ndimage.maximum_filter(land.height, room)
        return (high - low < most) & (land.road > road)

    # Where a lift has no good place in view, a tighter one has to do.
    tries = ((even(27, 7, 112), 190, 350, 300, (300, 660)), (even(19, 11, 90), 165, 330, 200, (230, 800)))
    # A mech that lay in a scrap heap poked its beams out of the stacks of cars.
    heaps = [(place["at"][0], -place["at"][2]) for place in places.fixed if place["piece"] == "ScrapHeap"]
    views = [View(land, height, x, y) for x, y in land.pads]
    empty = [index for index, view in enumerate(views) if max(map(view.shows, goals)) < SEEN * 1.1]
    for index, (x, y) in enumerate(land.pads):
        view = views[index]
        goal = max(goals + found, key=view.shows)
        if view.shows(goal) >= SEEN * 1.1:
            near = 1 - goal[3] / math.hypot(goal[0] - x, goal[1] - y)
            lines.append((x, y, x + (goal[0] - x) * near, y + (goal[1] - y) * near))
            continue
        for level, lift_gap, site_gap, mech_gap, reach_ in tries:
            spots = []
            for far in range(*reach_, 24):
                for way in np.arange(0, 2 * math.pi, 14 / far):
                    a, b = x + far * math.cos(way), y + far * math.sin(way)
                    if math.hypot(a, b) > RADIUS - 220:
                        continue
                    row, column = int(round((b + RADIUS) / CELL)), int(round((a + RADIUS) / CELL))
                    if not level[row, column] or np.hypot(*(land.pads - (a, b)).T).min() < lift_gap:
                        continue
                    if np.hypot(*(land.sites[:, :2] - (a, b)).T).min() < site_gap:
                        continue
                    if any(math.hypot(a - c, b - d) < mech_gap for c, d, *_ in found):
                        continue
                    if any(math.hypot(a - c, b - d) < HEAP_GAP for c, d in heaps):
                        continue
                    goal = (a, b, land.at(a, b) + 72, 66, NEAR_ENOUGH)
                    if view.shows(goal) < SEEN * 1.1:
                        continue
                    others = sum(views[other].shows(goal) >= SEEN * 1.1 for other in empty if other > index)
                    worth = view.good[int(round(math.degrees(way) / 3)) % len(WAYS)] - abs(far - 430) / 500
                    worth += others * 0.7 - max(0, land.road[row, column] - 170) / 300
                    spots.append((worth, a, b, way))
            if spots:
                break
        spots.sort(reverse=True)
        piece = made[len(found) % len(made)]
        for _, a, b, way in spots[::3][:40]:
            turned = way + math.pi + (0.5 if len(found) % 2 else -0.5)  # it looks past the player
            frame = Matrix.Translation((a, b, land.at(a, b) - 0.8)) @ Matrix.Rotation(turned, 4, "Z")
            circles = land.circles(boxes(piece, frame))
            if places.fits(circles, 1500):
                places.circles += circles
                places.add(piece.name, frame)
                found.append((a, b, land.at(a, b) + 72, 66, NEAR_ENOUGH))
                lines.append((x, y, a, b))
                break
        else:
            print("no room for a mech in view of lift", index, "with", len(spots), "spots")
    print(len(found), "lost mechs")
    return lines


# What a mech can hide behind on its first steps out of a lift: how far away it stands (400 to 800 studs in the game), how many
# degrees to the left and to the right of the way to the middle, how high it reaches over the ground (120 studs) and over the lift,
# and how many cells of it have to be there. Between the two sides the biggest mech gets through.
COVER_FAR, COVER_ASIDE, COVER_TALL, COVER_OVER, COVER_CELLS = (160, 320), (8, 60), 48, 30, 20
# The rocks for it, with how much each is stretched: along, up and across. They are 160 to 185 studs high in the game.
COVER_ROCKS = (
    ("Stack", (0.95, 0.95, 0.95)),
    ("StackSplit", (1.0, 1.0, 1.0)),
    ("Fin", (0.5, 0.5, 0.8)),
    ("StackFlat", (0.9, 0.9, 0.9)),
    ("Wall", (0.62, 1.1, 0.9)),
    ("StackLean", (1.0, 1.0, 1.0)),
)


def cover_of(land, height):
    """How many cells each lift has to hide behind, to the left and to the right of the way to the middle."""
    across, along = np.meshgrid(AXIS, AXIS)
    low = ndimage.minimum_filter(land.height, 15)
    tall = ndimage.binary_opening(height - low >= COVER_TALL, np.ones((3, 3)))
    found = []
    for x, y in land.pads:
        far = np.hypot(across - x, along - y)
        near = tall & (height > land.at(x, y) + COVER_OVER) & (far > COVER_FAR[0]) & (far < COVER_FAR[1])
        aside = np.degrees((np.arctan2(along - y, across - x) - math.atan2(-y, -x) + math.pi) % (2 * math.pi) - math.pi)
        found.append([int((near & (aside * side > COVER_ASIDE[0]) & (aside * side < COVER_ASIDE[1])).sum()) for side in (1, -1)])
    return np.array(found)


def put_cover(places, lines):
    """A tall rock on each side of the way out of every lift that has nothing to hide behind there, with what broke off it at its foot.
    One that does for two lifts comes first. `lines` are the views that stay free."""
    land, random = places.land, np.random.default_rng(31)
    height = with_pieces(land, [game(place) for place in places.fixed])
    before = cover_of(land, height)
    lacking = [(lift, side) for lift in range(len(land.pads)) for side in (0, 1) if before[lift][side] < COVER_CELLS]
    across, along = np.meshgrid(AXIS, AXIS)
    # Beside the roads and away from everything else, on level ground first. A rock can also stand on a bank, a third of it in the slope,
    # and at the edge of a road, where nothing else is free. The roads are 310 studs wide in the game.
    rise = ndimage.maximum_filter(land.height, 15) - ndimage.minimum_filter(land.height, 15)
    free = (rise < 34) & (land.road > 12) & (np.hypot(across, along) < RADIUS - 260) & ~land.earth
    for x, y in land.pads:
        free &= np.hypot(across - x, along - y) > 158
    for x, y, *_ in land.sites:
        free &= np.hypot(across - x, along - y) > 325
    stands = np.zeros_like(free)
    for x, y, *_ in places.circles:
        stands[int(np.clip((y + RADIUS) / CELL, 0, len(AXIS) - 1)), int(np.clip((x + RADIUS) / CELL, 0, len(AXIS) - 1))] = True
    free &= ndimage.distance_transform_edt(~stands) * CELL > 66
    spots = np.argwhere(free)[::3, ::-1] * CELL - RADIUS
    for line in lines:
        spots = spots[[off(line, x, y) > 60 for x, y in spots]]
    cells = tuple(((spots[:, ::-1] + RADIUS) / CELL).astype(int).T)
    ground, uneven = ndimage.minimum_filter(land.height, 11)[cells], rise[cells] / 60 + np.clip(62 - land.road[cells], 0, 50) / 60
    helps = np.zeros((len(spots), len(lacking)))
    for column, (lift, side) in enumerate(lacking):
        x, y = land.pads[lift]
        far = np.hypot(*(spots - (x, y)).T)
        aside = (np.arctan2(spots[:, 1] - y, spots[:, 0] - x) - math.atan2(-y, -x) + math.pi) % (2 * math.pi) - math.pi
        aside *= 1 if side == 0 else -1
        # Half of the biggest mech and half of the rock fit between it and the middle of the way.
        good = (far > COVER_FAR[0] + 12) & (far < COVER_FAR[1] - 10) & (np.sin(aside) * far > BIGGEST + 26) & (np.degrees(aside) < 53)
        good &= ground + 60 > land.at(x, y) + COVER_OVER + 6
        helps[:, column] = good * (2.4 - np.abs(far - 235) / 160 - np.degrees(aside) / 90 - uneven / 2)
    left, made = set(range(len(lacking))), []
    while left:
        worth = helps[:, sorted(left)].sum(1)
        worth[[any(math.dist(spot, at) < 105 for at in made) for spot in spots]] = 0
        tried = np.argsort(-worth)[::9][:10]
        for index in tried:
            if worth[index] <= 0:
                continue
            (x, y), (name, size) = spots[index], COVER_ROCKS[len(made) % len(COVER_ROCKS)]
            wide, deep = wrecks.ROCKS[name][0] * size[0], wrecks.ROCKS[name][1] * size[2]
            window = np.hypot(across - x, along - y) < max(wide, deep) * 0.42
            low = float(land.height[window].min())
            turned = random.uniform(0, 2 * math.pi)
            if wide > 1.6 * deep:  # its broad side faces the lift
                x0, y0 = land.pads[lacking[max(left, key=lambda column: helps[index, column])][0]]
                turned = math.atan2(y - y0, x - x0) + math.pi / 2 + random.uniform(-0.4, 0.4)
            scale = [round(float(size[0] * random.uniform(0.95, 1.1)), 3), *size[1:]]
            frame = Matrix.Translation((x, y, low - 2)) @ Matrix.Rotation(turned, 4, "Z")
            circles = land.circles(corners(wrecks.solids(name, frame, (scale[0], scale[2], scale[1]))))
            if places.fits(circles, 1500):
                break
        else:  # nothing fits where it would help most, so that side of that lift stays open
            left.discard(max(left, key=lambda column: helps[tried[0], column]))
            continue
        places.circles += circles
        places.add(name, frame, scale=scale, set=True, cover=True)
        made.append((x, y))
        for column in [column for column in left if helps[index, column] > 0]:
            left.discard(column)
        # What broke off it: two boulders and loose stones, more on one side.
        first = random.uniform(0, 2 * math.pi)
        for step, radius in enumerate((13, 8, 5.5)):
            way = first + (0, 0.7, 2.6)[step]
            px, py = x + math.cos(way) * (wide * 0.46 + radius), y + math.sin(way) * (wide * 0.46 + radius)
            lies = Matrix.Rotation(random.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(random.uniform(-0.4, 0.4), 4, "X")
            size_ = [round(radius / 50 * v, 3) for v in (1, 0.85, 0.9)]
            places.add(f"Boulder{random.integers(1, 7)}", Matrix.Translation((px, py, land.at(px, py) + radius * 0.3)) @ lies, scale=size_)
        for way in (first + 0.35, first + 1.2, first + 3.4):
            px, py = x + math.cos(way) * (wide * 0.5 + 12), y + math.sin(way) * (wide * 0.5 + 12)
            size_ = [round(float(random.uniform(0.7, 1.2)), 3)] * 3
            lies = Matrix.Translation((px, py, land.at(px, py) - 0.4)) @ Matrix.Rotation(way, 4, "Z")
            places.add(f"Rubble{random.integers(1, 4)}", lies, scale=size_)
    after = cover_of(land, with_pieces(land, [game(place) for place in places.fixed]))
    full = lambda cells: int((cells >= COVER_CELLS).all(1).sum())
    print(f"{len(made)} rocks for cover: {full(before)} lifts had some on both sides of the way, now {full(after)}")
    print("still without:", [(lift, "left" if side == 0 else "right") for lift, side in lacking if after[lift][side] < COVER_CELLS])
    return made


def off(line, x, y):
    """How far a place is from a line between two others."""
    a, b, c, d = line
    share = np.clip(((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1)
    return math.hypot(a + (c - a) * share - x, b + (d - b) * share - y)


def on_top(height, x, y, radius):
    """The nearest place where a rock of that radius lies on the ground and hangs over no edge. The cliffs of the game break
    a little further back than the map says, so it keeps away from an edge by more than its size. A big one doesn't lie near
    a cliff's edge at all: round as it is, it seems to slide off."""
    share = height.shape[0] - 1
    reach = int(math.ceil((radius + 6) / CELL))
    a, b = np.mgrid[-reach : reach + 1, -reach : reach + 1]
    under, around = np.hypot(a, b) * CELL <= max(radius * 0.65, CELL), np.hypot(a, b) * CELL <= radius + 6
    row, column = int((y + RADIUS) / CELL), int((x + RADIUS) / CELL)
    wide = int((radius + 70) / CELL)
    near = height[max(row - wide, 0) : row + wide + 1, max(column - wide, 0) : column + wide + 1]
    if radius > 25 and near.min() < height[row, column] - 60:
        return None
    for far in range(0, int(radius) + 40, 4):
        for way in np.arange(0, 6.2, math.pi / 8) if far else (0,):
            px, py = x + math.cos(way) * far, y + math.sin(way) * far
            i, j = (int(np.clip((v + RADIUS) / CELL, reach, share - reach)) for v in (py, px))
            ground = height[i - reach : i + reach + 1, j - reach : j + reach + 1]
            low = ground[under].min()
            if np.ptp(ground[under]) < max(9, radius * 0.6) and ground[around].min() > low - max(4, radius * 0.15):
                return px, py, float(low)
    return None


def put_rocks(places, taken, lines=()):
    """Groups of three to six rocks at the foot of cliffs. `taken` is where other pieces stand, and nothing may hide what a player
    sees along the `lines`."""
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
        if any(off(line, x, y) < 110 for line in lines):
            continue
        if any(math.hypot(x - a, y - b) < 260 for a, b in groups) or min(math.hypot(x - a, y - b) for a, b in taken) < 150:
            continue
        if not places.fits([(x + dx, y + dy) for dx in (-30, 0, 30) for dy in (-30, 0, 30)], 450):
            continue
        groups.append((x, y))
        first = x, y, 40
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
                    spot = on_top(land.height, px, py, radius)
                    if spot is None:
                        break
                    px, py, low = spot
                    frame = Matrix.Translation((px, py, low + radius * 0.3)) @ turn
                    places.add(f"Boulder{kind}", frame, scale=scale)
                    if index < 2:
                        places.circles.append((px, py, radius * 0.8, land.at(px, py) + radius))
                    if index == 0:
                        first = px, py, radius
                    break
        # Stones of 2 to 6 studs that rolled away from the largest one.
        px, py, radius = first
        for step in range(3):
            way, size = step * 2.1 + random.uniform(0, 1), round(float(random.uniform(0.5, 0.8)), 3)
            a, b = px + math.cos(way) * (radius + 12), py + math.sin(way) * (radius + 12)
            i, j = int((b + RADIUS) / CELL), int((a + RADIUS) / CELL)
            if np.ptp(land.height[i - 3 : i + 4, j - 3 : j + 4]) < 6:
                frame = Matrix.Translation((a, b, land.at(a, b) - 0.4)) @ Matrix.Rotation(way, 4, "Z")
                places.add(f"Rubble{random.integers(1, 4)}", frame, scale=[size] * 3)


def put_stones(land, taken, free=None, most=280):
    """Groups of stones for open ground, each where the emptiest place is, until nothing is emptier than a mech crosses in two
    seconds. `taken` is where other things stand, with how far around them it isn't empty. `free` is False on ground where no
    stone lies, such as water. They lie as steep as the ground does. Every fourth one has a small boulder beside it."""
    across, along = np.meshgrid(AXIS, AXIS)
    # What gives the eye something already: cliffs and slopes, and whatever stands there.
    slope = ndimage.gaussian_filter(land.slope, 1.5)
    seen = (slope > 20) | (np.hypot(across, along) > RADIUS - 60)
    for x, y, far in taken:
        rows, columns = (slice(max(int((v - far + RADIUS) / CELL), 0), int((v + far + RADIUS) / CELL) + 2) for v in (y, x))
        seen[rows, columns] |= np.hypot(across[rows, columns] - x, along[rows, columns] - y) < far
    empty = ndimage.distance_transform_edt(~seen) * CELL
    # Roads, lifts and sites stay clear.
    clear = (land.road > 84) & (slope < 14) & (np.hypot(across, along) < RADIUS - 130)
    for x, y in land.pads:
        clear &= np.maximum(np.abs(across - x), np.abs(along - y)) > 150
    for x, y, *_ in land.sites:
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
        turned = Vector((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4() @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        size = float(random.uniform(1.1, 2.2))
        found.append((x, y, float(middle) - off * 0.4, turned, size, int(random.integers(1, 4))))
    print(f"{len(found)} groups of stones, and {widest * 2 * wrecks.GROW:.0f} studs is the widest empty circle")
    return found


def put_lost(places, walls):
    """The pieces of the giant around it. Each may move up to 400 studs to a place where it bars no way and no cliff hides half of
    it, or the rest seems to float."""
    land, count = places.land, 0
    for make, x0, y0, turned, tilt, deep in LOST:
        piece = make()
        for far, way in [(0, 0)] + [(far, way) for far in range(50, 401, 50) for way in np.arange(0, 6.2, math.pi / 8)]:
            x, y = x0 + far * math.cos(way), y0 + far * math.sin(way)
            row, column = int((y + RADIUS) / CELL), int((x + RADIUS) / CELL)
            free = (
                np.hypot(*(land.pads - (x, y)).T).min() >= 200
                and land.road[row, column] >= 130
                and land.slope[row, column] <= 26
                and np.ptp(land.height[row - 17 : row + 18, column - 17 : column + 18]) < 45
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


# The ground that marks lie on, by its kind in arena_export.py: its material and its color, as arena_ground.luau has them.
GROUNDS = {
    0: ("Sand", "#997B55"),
    1: ("Ground", "#81674A"),
    2: ("Mud", "#645040"),
    3: ("Salt", "#7E674F"),
    8: ("Sandstone", "#8B6749"),
}
ROADS = (arena_export.ROAD, arena_export.RUT)


def painted(land, turns):
    """What the ground is made of, as Roblox gets it."""
    middles = arena_export.middles
    return arena_export.paint(
        middles(land.height),
        middles(land.slope),
        land.roads,
        earth=land.earth[:-1, :-1],
        lifts=np.c_[land.pads, turns],
    )


def put_road_stones(places, turns, kind):
    """Groups of stones at the edges of the road that a player sees from their lift. It fills the lower half of the picture."""
    land, random = places.land, np.random.default_rng(15)
    count = 0
    for (x, y), turned in zip(land.pads, turns):
        off = land.roads[:, :2] - (x, y)
        way = np.arctan2(off[:, 1], off[:, 0]) - math.radians(turned)
        ahead = (np.abs((way + math.pi) % (2 * math.pi) - math.pi) < math.radians(30)) & (np.hypot(*off.T) < 440)
        for number in np.unique(land.roads[ahead, 2]):
            mine = land.roads[:, 2] == number
            line = land.roads[mine]
            half = arena_export.MAIN[0] if line[0, 3] == 0 else arena_export.SIDE[0]
            gone = np.r_[0, np.cumsum(np.hypot(*np.diff(line[:, :2], axis=0).T))]
            seen = gone[ahead[mine]]
            others = land.roads[~mine]
            middle = np.where(others[:, 3] == 0, arena_export.MAIN[0], arena_export.SIDE[0]) * 0.75
            for side in (-1, 1):
                # Two or three groups together and then none for a while, or they look like beads on a string.
                for at in np.arange(seen.min(), seen.max(), 64).repeat(random.integers(1, 5)):
                    at += random.uniform(-30, 30)
                    a, b = (np.interp([at - 9, at + 9], gone, line[:, k]) for k in (0, 1))
                    way = math.atan2(b[1] - b[0], a[1] - a[0])
                    far = side * half * random.uniform(0.74, 1.2)
                    a, b = a.mean() - math.sin(way) * far, b.mean() + math.cos(way) * far
                    row, column = int((b + RADIUS) / CELL), int((a + RADIUS) / CELL)
                    if math.hypot(a, b) > RADIUS - 100 or np.abs(land.pads - (a, b)).max(1).min() < 112:
                        continue
                    if land.slope[row, column] > 20 or kind[row, column] not in (*ROADS, arena_export.PATCH):
                        continue
                    if (np.hypot(others[:, 0] - a, others[:, 1] - b) < middle).any():  # another road crosses here
                        continue
                    frame = Matrix.Translation((a, b, land.at(a, b))) @ Matrix.Rotation(random.uniform(0, 6), 4, "Z")
                    size = round(float(0.16 + 0.5 * random.uniform(0, 1) ** 2), 3)
                    places.add(f"Rubble{random.integers(1, 4)}", frame, scale=[size] * 3)
                    count += 1
    print(count, "groups of stones on the roads ahead of the lifts")


def prints_of(fixed):
    """Takes the footprints out of a list of places, because a mesh on the ground looks like a lid on it. Gives the other places, and
    for each foot its x and z in studs of the game and the way it points. arena_ground.luau presses them into the ground."""
    feet = []
    for place in fixed:
        if place["piece"] == "Footprints":
            x, _, z = place["at"][:3]
            ahead, right = np.array((place["at"][3], place["at"][9])), np.array((place["at"][5], place["at"][11]))
            for side in (1, -1):
                spot = np.array((x, z)) - side * wrecks.GROW * (ahead * tracks.STEP / 2 + right * tracks.BESIDE)
                turned = math.atan2(ahead[1], ahead[0]) - math.radians(side * 5)
                feet.append((round(float(spot[0]), 1), round(float(spot[1]), 1), round(turned, 3)))
    return [place for place in fixed if place["piece"] != "Footprints"], feet


def put_tracks(places, turns, kind, grounds=GROUNDS, free=None, pure=0.8, uneven=0.5):
    """Rows of footprints along every road, whose ruts are part of the ground (arena_export.rutted), and across the open sand, the
    first ones where players see them from their lifts. Each piece lies in the slope of the ground, and one that the ground would
    stick through is left out. `grounds` is like GROUNDS, and nothing lies where `free` is False. `pure` is the share of a piece
    that has to lie on one kind of ground, whose color it gets, and `uneven` is how far the ground under oil and burnt spots may
    rise over their plane, or they hover over the rest of it."""
    land, random = places.land, np.random.default_rng(14)
    blocked = np.zeros(kind.shape, bool)
    axis = (np.arange(len(kind)) + 0.5) * CELL - RADIUS
    across, along = np.meshgrid(axis, axis)
    blocked |= np.hypot(across, along) > RADIUS - 60
    if free is not None:
        blocked |= ~free[:-1, :-1]
    for x, y in land.pads:
        blocked |= np.maximum(np.abs(across - x), np.abs(along - y)) < 112
    for x, y, *_ in land.sites:
        blocked |= np.hypot(across - x, along - y) < 285
    for place in places.fixed:
        x, y = place["at"][0], -place["at"][2]
        far = TALL.get(place["piece"], (12, 0))[0]
        blocked |= (np.abs(across - x) < far) & (np.abs(along - y) < far)
    laid = np.zeros(kind.shape, bool)
    counts = {}
    # The salt and the dry grass of a map without colors of its own (WIDE_LOOKS in arena_export.py).
    if grounds is GROUNDS:
        grounds = {**grounds, arena_export.RUT: ("Salt", "#8B7A62"), arena_export.SECOND: ("Grass", "#7D653F")}
    # A foot is pressed into the ground itself (prints_of), so it goes anywhere but on rock, also over a border and a small wave.
    soft = (*grounds, arena_export.GRAVEL, arena_export.SHADE, arena_export.DARKEST)

    def lay(piece, x, y, way, long, wide, rough=0.35, mixed=False):
        """Puts down a piece, if the ground is of one kind, or `mixed`, and no more than this `rough` there. Whether it did.
        The road and its paler ruts count as one kind."""
        ahead = np.array((math.cos(way), math.sin(way)))
        aside = np.array((-ahead[1], ahead[0]))
        u, v = (a.ravel() for a in np.meshgrid(np.linspace(-long / 2, long / 2, 9), np.linspace(-wide / 2, wide / 2, 5)))
        spots = np.array((x, y)) + u[:, None] * ahead + v[:, None] * aside
        cells = ((spots + RADIUS) / CELL).astype(int)
        if cells.min() < 0 or cells.max() >= len(kind) or blocked[cells[:, 1], cells[:, 0]].any():
            return False
        under = kind[cells[:, 1], cells[:, 0]]
        kinds, shares = np.unique(under, return_counts=True)
        ground = int(kinds[shares.argmax()])
        same = np.isin(under, ROADS if ground in ROADS else (ground,)).mean()
        if laid[cells[:, 1], cells[:, 0]].any():
            return False
        if piece == "Footprints":
            if not np.isin(under, soft).all():
                return False
            ground = ground if ground in grounds else arena_export.DUST
        elif ground not in grounds or same < (0.4 if mixed else pure):
            return False
        high = ndimage.map_coordinates(land.height, ((spots + RADIUS) / CELL)[:, ::-1].T, order=1)
        (rise, roll, up), *_ = np.linalg.lstsq(np.c_[u, v, np.ones(len(u))], high, rcond=None)
        rest = high - (rise * u + roll * v + up)
        if np.abs(rest).max() > rough or math.hypot(rise, roll) > 0.35:
            return False
        up += rest.max() * (0.4 if mixed else 1)  # nothing of the ground sticks through it
        out_x = Vector((*ahead, rise)).normalized()
        out_z = out_x.cross(Vector((*aside, roll))).normalized()
        frame = Matrix((out_x, out_z.cross(out_x), out_z)).transposed().to_4x4()
        material, color = grounds[ground]
        places.add(piece, Matrix.Translation((x, y, up)) @ frame, ground={"material": material, "color": color})
        counts[piece] = counts.get(piece, 0) + 1
        return cells

    def row(steps):
        """Lays footprints along a line of places with their directions. One or two steps may be missing, where the ground was hard.
        Any other gap ends the row, and one of fewer than eight prints is taken back."""
        start, taken, missed, least = len(places.fixed), [], 0, 4
        for x, y, way in steps:
            put = lay("Footprints", x, y, way, tracks.STEP * 1.6, tracks.BESIDE * 3, rough=2.4)
            if put is False:
                missed += 1
                if taken and missed <= 2:
                    continue
                if len(taken) >= least:
                    break
                del places.fixed[start:]
                taken = []
                start = len(places.fixed)
            else:
                taken.append(put)
        if len(taken) < least:
            del places.fixed[start:]
            return False
        for cells in taken:
            laid[cells[:, 1], cells[:, 0]] = True
        return True

    # Each lift is set into a frame, which turns with it.
    for index, ((x, y), turned) in enumerate(zip(land.pads, turns)):
        # Neighbors get another of the three frames, and every other one of a kind stands the other way around.
        places.add(
            f"LiftFrame{index % 3 + 1}",
            Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(math.radians(turned + index // 3 % 2 * 180), 4, "Z"),
        )
    # First what players see from their lifts: two mechs walked from there to what they look at, one on each side of the middle. The rows
    # start right behind the slabs, where a print is still large in the view, and drift apart.
    first = 0
    for (x, y), turned in zip(land.pads, turns):
        for side in (-1, 1):
            for tried in range(80):
                way = math.radians(turned) + side * random.uniform(0.02, 0.3 + tried * 0.006)
                far, aside = random.uniform(122, 134) + tried * 1.5, side * random.uniform(14, 60)
                bend = random.normal(0, 0.03)
                a = x + far * math.cos(math.radians(turned)) - aside * math.sin(math.radians(turned))
                b = y + far * math.sin(math.radians(turned)) + aside * math.cos(math.radians(turned))
                steps = []
                for index in range(int(random.integers(9, 13))):
                    steps.append((a, b, way + bend * index))
                    a += 2 * tracks.STEP * math.cos(way + bend * (index + 0.5))
                    b += 2 * tracks.STEP * math.sin(way + bend * (index + 0.5))
                if row(steps):
                    first += 1
                    break
    print(first, "rows of footprints ahead of", len(land.pads), "lifts")
    rows = 0
    for number in np.unique(land.roads[:, 2]):
        line = land.roads[land.roads[:, 2] == number, :2]
        gone = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
        half = arena_export.MAIN[0] if land.roads[land.roads[:, 2] == number][0, 3] == 0 else arena_export.SIDE[0]
        for part in range(max(1, round(gone[-1] / 2600))):
            for _ in range(12):
                count = int(random.integers(6, 9))
                start = gone[-1] / max(1, round(gone[-1] / 2600)) * (part + random.uniform(0, 0.8))
                side = random.uniform(-0.55, 0.55) * half
                at = start + np.arange(count) * 2 * tracks.STEP
                if at[-1] + 20 > gone[-1]:
                    continue
                here, there = (np.c_[np.interp(at + d, gone, line[:, 0]), np.interp(at + d, gone, line[:, 1])] for d in (-9, 9))
                ways_ = np.arctan2(*(there - here).T[::-1])
                sway = side + np.cumsum(random.normal(0, 0.8, count))
                spots = (here + there) / 2 + np.c_[-np.sin(ways_), np.cos(ways_)] * sway[:, None]
                if row([(*p, w) for p, w in zip(spots, ways_)]):
                    rows += 1
                    break
    # What is on and beside the roads: earth that was pushed to their sides with gaps in between, a few stones on it, and every 400
    # studs of the game a puddle of oil or a burnt spot. A road is 460 studs wide and would be an empty strip without them.
    for number in np.unique(land.roads[:, 2]):
        line = land.roads[land.roads[:, 2] == number]
        half = arena_export.MAIN[0] if line[0, 3] == 0 else arena_export.SIDE[0]
        gone = np.r_[0, np.cumsum(np.hypot(*np.diff(line[:, :2], axis=0).T))]

        def along_(at, line=line, gone=gone):
            x, y = (np.interp([at - 9, at, at + 9], gone, line[:, k]) for k in (0, 1))
            return x[1], y[1], math.atan2(y[2] - y[0], x[2] - x[0])

        for side in (-1, 1):
            at = random.uniform(20, 60)
            while at < gone[-1] - 30:
                x, y, way = along_(at)
                far = half * random.uniform(0.93, 1.03) + 4
                x, y = x - math.sin(way) * far * side, y + math.cos(way) * far * side
                at += tracks.BANK + random.uniform(-6, 34)
                row_, column = int((y + RADIUS) / CELL), int((x + RADIUS) / CELL)
                if random.random() < 0.2 or land.road[min(row_, 1600), min(column, 1600)] < half * 0.8:
                    continue  # another road crosses here
                turned = way + random.uniform(-0.06, 0.06) + (math.pi if side < 0 else 0)
                cells = lay(f"Bank{random.integers(1, 3)}", x, y, turned, tracks.BANK, 8, rough=0.9, mixed=True)
                if cells is not False:
                    laid[cells[:, 1], cells[:, 0]] = True
                    for _ in range(int(random.integers(0, 3))):
                        a, b = x + random.uniform(-24, 24), y + random.uniform(-24, 24)
                        stand = Matrix.Translation((a, b, land.at(a, b))) @ Matrix.Rotation(random.uniform(0, 6), 4, "Z")
                        if land.road[int((b + RADIUS) / CELL), int((a + RADIUS) / CELL)] > half * 0.7:
                            size = round(float(random.uniform(0.16, 0.34)), 3)
                            places.add(f"Rubble{random.integers(1, 4)}", stand, scale=[size] * 3)
                            counts["small stones"] = counts.get("small stones", 0) + 1
        at = random.uniform(40, 160)
        while at < gone[-1] - 40:
            x, y, way = along_(at)
            aside = random.uniform(-0.6, 0.6) * half
            piece, size = ("Spill", 24) if random.random() < 0.6 else ("Scorch", 20)
            x, y = x - math.sin(way) * aside, y + math.cos(way) * aside
            turned = way + (0 if random.random() < 0.5 else math.pi) if piece == "Spill" else random.uniform(0, 6.28)
            # Only where something could have leaked or burned: at a wreck site or a large piece.
            leaks = any(math.hypot(x - a, y - b) < 620 for a, b, *_ in land.sites) or any(
                math.hypot(x - p["at"][0], y + p["at"][2]) < 340 for p in places.fixed if p["piece"] in TALL
            )
            cells = lay(piece, x, y, turned, size, size, rough=uneven) if leaks else False
            if cells is not False:
                laid[cells[:, 1], cells[:, 0]] = True
            at += random.uniform(110, 210) if cells is not False else 30

    # Across the sand. The rows go where a player on a lift sees them, and then wherever there is room.
    starts = [
        (x + far * math.cos(way), y + far * math.sin(way))
        for x, y in land.pads
        for far, way in zip(random.uniform(120, 420, 14), random.uniform(0, 6.28, 14))
    ]
    more = np.argwhere((kind == 0) & ~blocked)
    starts += [(axis[c], axis[r]) for r, c in more[random.integers(0, len(more), 500)]]
    sand, near = 0, []
    for x, y in starts:
        if any(math.hypot(x - a, y - b) < 420 for a, b in near):
            continue
        way, bend, steps, gap = random.uniform(0, 6.28), random.normal(0, 0.05), [], 2 * tracks.STEP
        for _ in range(int(random.integers(6, 10))):
            steps.append((x, y, way))
            x, y, way = x + gap * math.cos(way + bend / 2), y + gap * math.sin(way + bend / 2), way + bend
        if row(steps):
            sand += 1
            near.append(steps[0][:2])
        if sand == 26:
            break
    print(rows, "rows of footprints on the roads and", sand, "on the sand:", counts)


# Groups in one patch of plants, and how far from its middle they stand, in studs of the map: 60 to 170 studs of the game wide.
PATCH_GROUPS, PATCH_WIDE = (3, 8), (12, 34)


def put_patches(places, level, cliff, beside, turns, taken, random, plant, tree, count, grass, border):
    """Patches of dense dry grass and bushes where water would stay or nobody drives: at the foot of rocks, along the ways, around the
    lifts and wrecks, and where one kind of ground ends (`border`). They stand on the ground that is painted as overgrown (`grass`) if
    there is any near, so grass and ground are one patch from afar."""
    land = places.land
    across, along = np.meshgrid(AXIS, AXIS)
    ring = np.zeros(level.shape, bool)
    for x, y, *_ in land.sites:
        ring |= np.abs(np.hypot(across - x, along - y) - 320) < 40
    cells = lambda v: int(np.clip(round((v + RADIUS) / CELL), 0, len(AXIS) - 1))

    def patch(x, y, where):
        wide = random.uniform(*PATCH_WIDE)
        groups, found, own = random.integers(*PATCH_GROUPS), 0, []
        for tried in range(90):
            far, way = wide * math.sqrt(random.random()), random.uniform(0, 6.28)
            a, b = x + far * math.cos(way), y + far * math.sin(way)
            row, column = cells(b), cells(a)
            # The first tries keep to the strip that the patch grows in, so it follows the foot of a rock or the edge of a road.
            if not level[row, column] or tried < 60 and not where[row, column]:
                continue
            if all(math.hypot(a - c, b - d) > 8 for c, d in own):
                own.append((a, b))
                taken.append((a, b))
                (tree if found == 0 and random.random() < 0.12 else plant)(a, b)
                found += 1
                if found == groups:
                    break

    middles, told = [], []

    def spread(where, most, apart=52):
        spots, left = np.argwhere(where & level), most
        for row, column in spots[random.permutation(len(spots))[:20000]]:
            x, y = AXIS[column], AXIS[row]
            if left == 0:
                break
            if not middles or np.hypot(*(np.array(middles) - (x, y)).T).min() > apart:
                middles.append((x, y))
                patch(x, y, where)
                left -= 1
        told.append(most - left)

    # What players see first: patches at both sides of the view, and some around the lift.
    for (x, y), turned in zip(land.pads, turns):
        way = (np.arctan2(along - y, across - x) - math.radians(turned) + math.pi) % (2 * math.pi) - math.pi
        far = np.hypot(across - x, along - y)
        for near, wide, most in ((190, 62, 3), (340, 90, 4)):
            seen = (np.abs(way) < math.radians(33)) & (np.abs(way) > math.radians(5)) & (np.abs(far - near) < wide)
            spread(seen & (grass | border | cliff | beside), most, 40)
        # The camera stands behind the mech, so it sees the ground beside the lift as well.
        aside = (far < 260) & (np.abs(way) > math.radians(33)) & (np.abs(way) < math.radians(115))
        spread(aside & (grass | border | cliff | beside), 4, 44)
    foot, side, edge = (where & grass for where in (cliff, beside, border))
    spread(foot, count * 6 // 20)
    spread(cliff, count * 3 // 20)
    spread(side, count * 3 // 20)
    spread(beside, count // 20)
    spread(edge | border, count * 3 // 20)
    spread(ring, count // 20)
    spread(grass, count * 3 // 20, 80)
    print(len(middles), "patches of plants", told)


def put_plants(places, turns, kind, most=620, scraps=40, trees=("DeadTree1", "DeadTree2"), free=None, patches=0, agaves=True):
    """Dry grass, sagebrush and dead trees, in groups 150 to 250 studs of the game apart: along the edges of the roads, at the
    foot of the cliffs and a few out in the open. At least two groups stand where each lift looks, `turns` in degrees. And
    scrap that fell off along the roads. Nothing stands where `free` is False. With `patches`, most groups stand close together
    in so many patches with bare ground between them, and in more around the lifts (put_patches)."""
    land, random = places.land, np.random.default_rng(10)
    rise = ndimage.maximum_filter(land.height, 5) - ndimage.minimum_filter(land.height, 5)
    level = rise < 2.6
    across, along = np.meshgrid(AXIS, AXIS)
    road = ndimage.binary_dilation((kind == arena_export.ROAD) | (kind == arena_export.RUT), iterations=2)
    level &= ~np.pad(road, ((0, 1), (0, 1))) & (np.hypot(across, along) < RADIUS - 100)
    if free is not None:
        level &= free
    for x, y in land.pads:
        level &= np.maximum(np.abs(across - x), np.abs(along - y)) > 112
    for x, y, *_ in land.sites:
        level &= np.hypot(across - x, along - y) > 282
    for place in places.fixed:
        if place["piece"] == "Footprints":
            level &= np.hypot(across - place["at"][0], along + place["at"][2]) > 34
    cliff = ndimage.maximum_filter(land.height, 15) - land.height > 34
    edge = land.road > 100
    beside = edge & (land.road < 150)
    # In a patch the plants lie in the slope of the ground (wrecks.luau), so it may be steeper there: 14 degrees.
    steady = ndimage.binary_dilation(level, iterations=3) & (rise < 5)
    for x, y in land.pads:
        steady &= np.maximum(np.abs(across - x), np.abs(along - y)) > 112
    for x, y, *_ in land.sites:
        steady &= np.hypot(across - x, along - y) > 282
    steady &= ~np.pad(road, ((0, 1), (0, 1))) & (np.hypot(across, along) < RADIUS - 100)
    if free is not None:
        steady &= free
    taken = []

    def spread(where, count, apart, make):
        spots, left = np.argwhere(where), count
        for row, column in spots[random.permutation(len(spots))]:
            x, y = AXIS[column] + random.uniform(-2, 2), AXIS[row] + random.uniform(-2, 2)
            if left == 0:
                return
            if not taken or np.hypot(*(np.array(taken) - (x, y)).T).min() > apart:
                taken.append((x, y))
                left -= 1
                make(x, y)

    def grow(names):
        def make(x, y):
            frame = Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
            name = str(random.choice(names))
            # plants.py draws them for about this size: a tuft is then 3 to 7 studs high, a bush 10 and a dead tree 35.
            places.add(name, frame, scale=[round(float(random.uniform(2.1, 3.2)), 3)] * 3)

        return make

    grass, brush, trees = ["Grass1", "Grass2"], ["Brush1", "Brush2"], list(trees)
    if patches:  # straw first: three of five groups are dry grass
        overgrown = kind == arena_export.STEPPE
        # Where one kind of ground ends and the next begins, but not at a shadow.
        ends = np.zeros(kind.shape, bool)
        hidden = np.isin(kind, (arena_export.SHADE, arena_export.DARKEST, arena_export.GRAVEL))
        plain = np.where(hidden, arena_export.DUST, kind)
        for step in ((0, 1), (1, 0)):
            ends |= plain != np.roll(plain, step, (0, 1))
        wide = ndimage.uniform_filter(ends.astype(float), 9) > 0.12
        # Most groups are the light ones that show from afar. The fine ones stand between them for whoever is close.
        put_patches(
            places,
            steady,
            cliff,
            beside,
            turns,
            taken,
            random,
            grow(["Scrub1"] * 24 + ["Scrub2"] * 16 + grass + brush + ["Agave1"] * agaves),
            grow(trees or ["Scrub2"]),
            patches,
            grass=np.pad(overgrown, ((0, 1), (0, 1))),
            border=np.pad(wide, ((0, 1), (0, 1))),
        )
        brush += ["Agave1"] * agaves
    short = 0
    for (x, y), turned in zip(land.pads, turns):  # what players see first
        way = np.abs((np.arctan2(along - y, across - x) - math.radians(turned) + math.pi) % (2 * math.pi) - math.pi)
        ahead = level & (way < math.radians(34)) & (np.hypot(across - x, along - y) < 300)
        before = len(taken)
        spread(ahead, 2 if patches else 7, 38, grow(brush * 2 + grass + trees))
        short += len(taken) - before < 2
    # At the foot of walls, heaps and giant hands.
    foot = np.zeros(level.shape, bool)
    for place in places.fixed:
        if place["piece"] in TALL:
            far = np.hypot(across - place["at"][0], along + place["at"][2])
            foot |= (far > TALL[place["piece"]][0] * 0.7) & (far < TALL[place["piece"]][0] + 26)
    # How many of 20 groups stand at the foot of those, along the roads, at the foot of cliffs and in the open. With patches these
    # are only the rest of the plants, and none of them stands alone in the open.
    at_foot, at_road, at_cliff, at_open = (8, 4, 8, 0) if patches else (2, 7, 8, 2)
    if patches:
        most = most * 3 // 10
    spread(level & foot, most * at_foot // 20, 16 if patches else 24, grow(grass + brush))
    spread(level & beside, most * at_road // 20, 66, grow(grass * 2 + brush * 2 + trees[:1]))
    spread(level & edge & cliff & ~beside, most * at_cliff // 20, 60, grow(grass + brush * 2 + trees))
    spread(level & edge & ~cliff & ~beside, most * at_open // 20, 110, grow(grass + brush + trees))
    print(short, "lifts see fewer than two groups of plants")

    def drop(x, y):
        frame = Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        places.add(f"RoadScrap{random.integers(1, 4)}", frame)

    spread(level & beside & ~cliff, scraps, 40, drop)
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


# Blocks of a cliff at places the critic named, each with its radius, its kind and how far it is turned: the soft low steps at
# the edge of the map, and a steep bank far from any cliff, red like rock.
BLOCKS = (
    (-424, 2192, 13, 1, 100),
    (-417, 2229, 10, 2, 40),
    (-408, 2180, 7, 4, 20),
    (-404, 2196, 8.5, 3, 130),
    (-401, 2214, 9.5, 1, 220),
    (-397, 2232, 10, 2, 300),
    (466, 1036, 17, 3, 60),
    (475, 1016, 11, 1, 10),
)


def put_fallen(places, most=170, apart=130, blocks=BLOCKS, free=None):
    """Blocks that broke off a cliff and lie at its foot, a third sunk: a large one, two smaller ones beside it and loose stone.
    Without them the lowest steps of a cliff look like soft lumps from up close (docs/maps/arena-critique.md, row 10). The feet of low
    steps come first, because those look softest. `free` is where nothing else stands, on a map whose places don't know everything."""
    land, random = places.land, np.random.default_rng(21)

    def around(cells, look):
        return look(land.height, footprint=np.hypot(*np.mgrid[-cells : cells + 1, -cells : cells + 1]) <= cells)

    # 24 studs of the map are 60 in the game: no mech climbs what rises that much within 20 studs, so nobody drives there. Right at
    # the cliff they would vanish in it, because its layers stand out.
    foot = (around(5, ndimage.maximum_filter) > land.height + 24) & (land.slope < 24)
    foot &= around(2, ndimage.maximum_filter) < land.height + 12
    # Not on the rim of the next cliff down either.
    foot &= around(8, ndimage.minimum_filter) > land.height - 14
    across, along = np.meshgrid(AXIS, AXIS)
    foot &= (land.road > 100) & (np.hypot(across, along) < RADIUS - 100) & ~land.earth
    for x, y in land.pads:
        foot &= np.maximum(np.abs(across - x), np.abs(along - y)) > 130
    for x, y, *_ in land.sites:
        foot &= np.hypot(across - x, along - y) > 290
    # The props of a steel wall and the feet of a dead mech have to be seen.
    for place in places.fixed:
        if place["piece"] in TALL:
            foot &= np.hypot(across - place["at"][0], along + place["at"][2]) > TALL[place["piece"]][0] + 45
    if free is not None:
        foot &= free

    def lay(x, y, radius, kind, turned, lean):
        """A block with that radius, set down on the lowest ground under it."""
        i, j = int((y + RADIUS) / CELL), int((x + RADIUS) / CELL)
        ground = float(land.height[i - 1 : i + 2, j - 1 : j + 2].min())
        turn = Matrix.Rotation(math.radians(turned), 4, "Z") @ Matrix.Rotation(lean, 4, "X")
        scale = [round(float(radius / 50 * v), 3) for v in (1, random.uniform(0.85, 1.1), random.uniform(0.85, 1))]
        places.add(f"CliffBlock{kind}", Matrix.Translation((x, y, ground + radius * 0.2)) @ turn, scale=scale)

    for x, y, radius, kind, turned in blocks:
        lay(x, y, radius, kind, turned, 0.1)
    spots, found = np.argwhere(foot), [(x, y) for x, y, *_ in blocks]
    rise = ndimage.maximum_filter(land.height, 15) - land.height
    for index in np.argsort(rise[foot] + random.uniform(0, 40, len(spots))):
        row, column = spots[index]
        x, y = float(AXIS[column]), float(AXIS[row])
        if any(math.hypot(x - a, y - b) < apart for a, b in found):
            continue
        found.append((x, y))
        near = spots[np.hypot(spots[:, 0] - row, spots[:, 1] - column) * CELL < 34]
        near = near[np.hypot(near[:, 0] - row, near[:, 1] - column) * CELL > 9]
        near = near[random.permutation(len(near))[:4]]
        sizes = ((10, 15), (6, 10), (4, 7))
        for (a, b), (low, high) in zip([(row, column), *near[:2]], sizes):
            kind, turned, lean = random.integers(1, 5), random.uniform(0, 360), random.uniform(-0.3, 0.3)
            lay(float(AXIS[b]), float(AXIS[a]), random.uniform(low, high), kind, turned, lean)
        for a, b in near[2:]:
            size = round(float(random.uniform(0.6, 1.1)), 3)
            turn = Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
            frame = Matrix.Translation((float(AXIS[b]), float(AXIS[a]), float(land.height[a, b]) - 0.4)) @ turn
            places.add(f"Rubble{random.integers(1, 4)}", frame, scale=[size] * 3)
        if len(found) == most + len(blocks):
            break
    print(len(found) - len(blocks), "groups of fallen blocks at the feet of cliffs,", len(spots), "cells of foot")


# The rocks that are set into the cliffs, how often each is tried, and how many of them stand at most. Roblox draws terrain that is
# far away with fewer triangles, so a cliff turns into large flat facets. A mesh keeps its sharp shape, and copies of one are cheap.
# They are pieces made for this (FACES in rocks.py), which cost a third of a whole rock.
CLIFF_SHARE = np.array((5, 4, 4, 3, 2, 3, 3)) / 24
CLIFF_MOST = 2200
# The rounds of `put_cliffs`: how large the pieces are, and how far apart two of the same kind stand. First come large ones, then
# smaller ones that close the gaps between them.
CLIFF_ROUNDS = ((1.1, 1.8, 230), (0.75, 1.15, 120), (0.75, 1.15, 90), (0.55, 0.9, 60), (0.4, 0.65, 40))
# On a slope a piece leans back with it, this far at most, in degrees, and this much less than the slope does. Upright ones stood out
# too far with their tops, so the upper parts of the high walls, which are 50 to 70 degrees steep, stayed bare.
CLIFF_LEAN, CLIFF_UPRIGHT = 18, 10
# How much of what a piece covers others may cover already. They overlap sideways, so that a course runs on and doesn't end in the open.
CLIFF_OVERLAP = 0.8
# A top is pale where the ground behind it isn't this much higher, so that it's the rim of a cliff or of a ledge.
CLIFF_TOP = 20
# A cliff gets pieces from this height on (60 studs of the game).
CLIFF_LEAST = 24
# How far a rock stands out of the terrain at most, and how far over the rim of its cliff it may rise.
OUT, ABOVE = 56, 14
# How many cells of the grid of closed ground (STEP) one may take from the biggest mech. Those that took more made a canyon too narrow
# for it, and its way twice as long.
CLIFF_TAKES = 12


def cliff_weights(land, spots, normals, random):
    """How much players see of each spot of a cliff: from the lifts, the sites and the roads. And the same with the lifts counted six
    times, because there everybody looks around first."""
    roads = land.roads[:, :2][random.permutation(len(land.roads))[:110]]
    eyes = np.vstack((land.pads, land.sites[:, :2], roads))
    ground = ground_of(land)
    high = ground(spots[:, 0], spots[:, 1])
    weights, first = np.zeros(len(spots)), np.zeros(len(spots))
    share = np.linspace(0, 1, 50)[1:-1]
    for number, eye in enumerate(eyes):
        way = eye - spots
        far = np.hypot(*way.T)
        near = np.flatnonzero((far < 1600) & ((way * -normals).sum(1) > 0.2 * far))
        if len(near) == 0:
            continue
        z = float(ground(eye[0:1], eye[1:2])[0]) + EYE
        along = spots[near, None] + way[near, None] * share[None, :, None]
        ray = high[near, None] + (z - high[near])[:, None] * share
        hidden = (ground(along[..., 0], along[..., 1]) > ray + 4) & (share * far[near, None] > 30)
        seen = ~hidden.any(1) * np.minimum(1, 500 / np.maximum(far[near], 1))
        weights[near] += seen
        first[near] += seen * (6 if number < len(land.pads) else 1)
    return weights, first


def rock_points(name):
    """Points on the sides of the solid shapes of a rock, and which of them are at the bottom."""
    found, low = [], []
    steps = (-1, 0, 1)
    for box in wrecks.solids(name, Matrix(), (1, 1, 1)):
        half = [side / 2 for side in box["size"]]
        for i in steps:
            for j in steps:
                for k in (-1, -0.5, 0, 0.5, 1):
                    if i or j or abs(k) == 1:
                        found.append(box["frame"] @ Vector((i * half[0], j * half[1], k * half[2])))
                        low.append(found[-1].z < 6)
    return np.array(found), np.array(low)


# Perlin's noise, as math.noise of Roblox gives it: arena_ground.luau lifts its layers by it.
PERLIN = """151 160 137 91 90 15 131 13 201 95 96 53 194 233 7 225 140 36 103 30 69 142 8 99 37 240 21 10 23 190 6 148 247 120 234 75 0 26
197 62 94 252 219 203 117 35 11 32 57 177 33 88 237 149 56 87 174 20 125 136 171 168 68 175 74 165 71 134 139 48 27 166 77 146 158 231
83 111 229 122 60 211 133 230 220 105 92 41 55 46 245 40 244 102 143 54 65 25 63 161 1 216 80 73 209 76 132 187 208 89 18 169 200 196
135 130 116 188 159 86 164 100 109 198 173 186 3 64 52 217 226 250 124 123 5 202 38 147 118 126 255 82 85 212 207 206 59 227 47 16 58
17 182 189 28 42 223 183 170 213 119 248 152 2 44 154 163 70 221 153 101 155 167 43 172 9 129 22 39 253 19 98 108 110 79 113 224 232
178 185 112 104 218 246 97 228 251 34 242 193 238 210 144 12 191 179 162 241 81 51 145 235 249 14 239 107 49 192 214 31 181 199 106
157 184 84 204 176 115 121 50 45 127 4 150 254 138 236 205 93 222 114 67 29 24 72 243 141 128 195 78 66 215 61 156 180"""


PERLIN = [int(v) for v in PERLIN.split()] * 2


def perlin(x, y, z):
    cell = [math.floor(v) & 255 for v in (x, y, z)]
    at = [v - math.floor(v) for v in (x, y, z)]
    fade = [v * v * v * (v * (v * 6 - 15) + 10) for v in at]
    total = 0.0
    for corner in range(8):
        i, j, k = corner & 1, corner >> 1 & 1, corner >> 2
        h = PERLIN[PERLIN[PERLIN[cell[0] + i] + cell[1] + j] + cell[2] + k] & 15
        a, b, c = at[0] - i, at[1] - j, at[2] - k
        u = a if h < 8 else b
        v = b if h < 4 else a if h in (12, 14) else c
        share = math.prod(f if side else 1 - f for f, side in zip(fade, (i, j, k)))
        total += share * ((-u if h & 1 else u) + (-v if h & 2 else v))
    return total


# The lowest of the orange layers that the pieces continue begins this high, and every TURN studs of the game higher again
# (LAYERS in arena_ground.luau).
FIRST_BAND, TURN = 96, 680


def layer_wave(x, y):
    """How far down the layers of the ground lie at (x, y), in studs of the game (`waveAt` in arena_ground.luau, without its small
    waves)."""
    corner = RADIUS * wrecks.GROW
    return perlin((x * wrecks.GROW + corner) / 1000, (-y * wrecks.GROW + corner) / 1000, 0.5) * 140


def band_tilt(x, y, yaw, long):
    """How much the layers of the ground rise along a piece of cliff wall, for each stud, 4 degrees at most."""
    dx, dy = math.cos(yaw) * long * 0.3, math.sin(yaw) * long * 0.3
    rise = (layer_wave(x - dx, y - dy) - layer_wave(x + dx, y + dy)) / wrecks.GROW / (long * 0.6)
    return float(np.clip(rise, -0.07, 0.07))


def band_base(name, x, y, most):
    """How high a piece of cliff wall at (x, y) stands, at most `most`, so that its orange layers meet those of the ground."""
    if name not in FACE_BAND:  # it has none
        return most
    wave = layer_wave(x, y)
    # The terrain's cells show a layer 2 studs under where it begins.
    start = (FIRST_BAND - 2 - wave) / wrecks.GROW - FACE_BAND[name] * FACE_TALL
    turn = TURN / wrecks.GROW
    return start + math.floor((most - start) / turn) * turn


# Strips of rubble along the feet that players see, at most this many, each 48 studs long (RubbleStrip in rocks.py).
STRIPS_MOST = 1400
# How far an end of a strip may stand over the ground, in studs of the map: its stones reach about this deep.
FLOATS = 3


def put_rubble(places, random, blocks):
    """Strips of stones along the foot of the cliffs that players see, which also hide where the sand ends and the rock begins.
    `blocks` are the feet of the rocks in the cliffs, as (place, way up the cliff). Nothing collides with them."""
    land = places.land
    ground = ground_of(land)
    smooth = ndimage.gaussian_filter(land.height.astype(np.float64), 3)
    rise_y, rise_x = np.gradient(smooth, CELL)
    # From here on the ground is rock (`paint` in arena_export.py). A slope of rock that runs out into the sand has its foot there too.
    steep = np.degrees(np.arctan(np.hypot(rise_x, rise_y))) > 38
    relief = ndimage.maximum_filter(land.height, 17) - ndimage.minimum_filter(land.height, 17)
    wall = steep & (relief > CLIFF_LEAST)
    foot = ~steep & ndimage.binary_dilation(wall, iterations=2) & (land.height < ndimage.uniform_filter(land.height, 9))
    across, along = np.meshgrid(AXIS, AXIS)
    foot &= np.hypot(across, along) < RADIUS - 40
    for x, y in land.pads:
        foot &= np.maximum(np.abs(across - x), np.abs(along - y)) > 130
    for x, y, *_ in land.sites:
        foot &= np.hypot(across - x, along - y) > 260
    rows, columns = np.nonzero(foot)
    spots = np.c_[AXIS[columns], AXIS[rows]]
    normals = np.c_[rise_x[rows, columns], rise_y[rows, columns]]
    normals /= np.maximum(np.linalg.norm(normals, axis=1), 1e-6)[:, None]
    # In front of a block the foot is its front.
    spots = np.vstack((spots, [at for at, _ in blocks]))
    normals = np.vstack((normals, [normal for _, normal in blocks]))
    weights, first = cliff_weights(land, spots, normals, random)
    seen = weights > 1
    tree = cKDTree(spots)
    covered = np.zeros(len(spots), bool)
    count = floating = 0
    for index in np.argsort(-(first * random.uniform(0.5, 1.0, len(spots)))):
        if count == STRIPS_MOST or not seen[index]:
            continue
        near = np.array(tree.query_ball_point(spots[index], 30), int)
        if covered[near].mean() > 0.35:
            continue
        # A little out from the cliff, or it hides its large stones.
        x, y = spots[index] - normals[index] * 3
        yaw = math.atan2(normals[index][1], normals[index][0]) - math.pi / 2 + random.uniform(-0.12, 0.12)
        size = round(float(random.uniform(1.18, 1.36)), 3)
        # It lies on the ground as that leans, along the cliff and toward it, or half of its stones would hang in the air.
        ahead, side = np.array((-math.sin(yaw), math.cos(yaw))), np.array((math.cos(yaw), math.sin(yaw)))
        ends = np.array([(x, y)] * 4) + (ahead * 4, ahead * -11, side * 22, side * -22)
        inner, outer, right, left = ground(ends[:, 0], ends[:, 1])
        up, along_ = (
            math.atan(np.clip((inner - outer) / 15, -0.2, 0.7)),
            math.atan(np.clip((right - left) / 44, -0.5, 0.5)),
        )
        # Where the ground breaks off beside it, its end would float in front of the wall.
        middle, lean = land.at(x, y), math.tan(along_) * 22
        if min(right - middle - lean, left - middle + lean, outer - middle) < -FLOATS:
            floating += 1
            continue
        covered[near] = True
        count += 1
        frame = Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(yaw, 4, "Z")
        frame = frame @ Matrix.Rotation(-along_, 4, "Y") @ Matrix.Rotation(up, 4, "X")
        places.add(f"RubbleStrip{random.integers(1, 3)}", frame, scale=[size] * 3)
    print(floating, "spots for rubble hang over an edge")
    print(count, "strips of rubble, along", round(100 * covered[seen].mean()), "% of the feet that players see")


def in_shade(land, x, y, z):
    """Whether the land stands between the sun and a rock that is set into a cliff, seen from just in front of the cliff."""
    east, north, up = arena_export.SUN
    level = math.hypot(east, north)
    slope = [land.at(x + a, y + b) - land.at(x - a, y - b) for a, b in ((24, 0), (0, 24))]
    steep = math.hypot(*slope) or 1
    x, y = x - slope[0] / steep * 32, y - slope[1] / steep * 32
    return any(land.at(x + east / level * way, y + north / level * way) > z + 24 + way * up / level for way in range(CELL, 600, CELL))


def put_cliffs(places, free=None, beside=160):
    """Rocks half sunk into the cliffs that players see, along their line and with level layers. Nothing of them comes out onto
    ground where a mech drives: what stands over the terrain is on or right beside ground that is too steep for one. `free` is where
    nothing else stands, and `beside` how far from the middle of a lift none stands."""
    land, random = places.land, np.random.default_rng(17)
    ground = ground_of(land)
    smooth = ndimage.gaussian_filter(land.height.astype(np.float64), 4)
    rise_y, rise_x = np.gradient(smooth, CELL)
    steep = np.degrees(np.arctan(np.hypot(rise_x, rise_y)))
    allowed = ndimage.maximum_filter(steep > STEEPEST, 7)
    across, along = np.meshgrid(AXIS, AXIS)
    allowed &= (land.road > 84) & (np.hypot(across, along) < RADIUS - 40) & (True if free is None else free)
    for x, y in land.pads:
        allowed &= np.maximum(np.abs(across - x), np.abs(along - y)) > beside
    for x, y, *_ in land.sites:
        allowed &= np.hypot(across - x, along - y) > 300
    relief = ndimage.maximum_filter(land.height, 17) - ndimage.minimum_filter(land.height, 17)
    rows, columns = np.nonzero(((steep > 40) & (relief > CLIFF_LEAST))[::5, ::5])
    rows, columns = rows * 5, columns * 5
    spots = np.c_[AXIS[columns], AXIS[rows]]
    normals = np.c_[rise_x[rows, columns], rise_y[rows, columns]]
    normals /= np.linalg.norm(normals, axis=1)[:, None]  # up the cliff
    weights, first = cliff_weights(land, spots, normals, random)
    face = np.c_[spots, ground(spots[:, 0], spots[:, 1])]
    tree = cKDTree(face)
    points = {name: rock_points(name) for name in FACES}
    taken = np.array([(p["at"][0], -p["at"][2], TALL[p["piece"]][0]) for p in places.fixed if p["piece"] in TALL] + [(0, -40, 420)])
    # Behind the rim of the arena stand its walls.
    bare = (weights > 0.15) & (np.hypot(*spots.T) < RADIUS - 40)
    covered = np.zeros(len(spots), bool)
    placed, feet, met, bald, closed = [], [], 0, 0, places.closed
    middles, names = np.empty((CLIFF_MOST, 3)), np.empty(CLIFF_MOST, object)
    # How high the cliff around each spot is. A piece may stand up to half in the ground, but what is higher than that needn't be tried.
    tallest = (ndimage.maximum_filter(land.height, 31) - ndimage.minimum_filter(land.height, 31))[rows, columns] + 12
    leans = np.radians(np.clip(90 - CLIFF_UPRIGHT - steep[rows, columns], 0, CLIFF_LEAN))
    tall = FACE_TALL  # cliffs are higher than the rocks, and level layers take a stretch
    highs = np.array([wrecks.ROCKS[name][2] * tall for name in FACES])
    pushes = np.arange(-50, 57, 6)
    # How high each piece is at seven places along it, as shares of its length and its height.
    along_ = np.linspace(-0.5, 0.5, 7)
    tops = {
        name: np.array([max(up for x, _, a, _, _, up in TOWERS[name][1:] if abs(x - at) <= a / 2 + 0.03) for at in along_])
        if name != "FaceSteps"
        else np.array([1, 1, 1, 1, 0.84, 0.84, 0.84])
        for name in FACES
    }
    # What players see most comes first, with some chance, so that the groups don't begin in a row.
    order = np.argsort(-(first * random.uniform(0.4, 1.0, len(spots))))
    halves = np.array_split(order[bare[order]], 2)
    # What stays bare after the first round gets smaller ones, closer to their like. The half that players see most goes through all
    # rounds before the other half begins.
    for index, (least, largest, apart) in [(index, kind) for half in halves for kind in CLIFF_ROUNDS for index in half]:
        if len(placed) == CLIFF_MOST:
            break
        if not bare[index] or covered[index]:
            continue
        x, y = spots[index]
        normal = normals[index]
        # Never two of the same next to each other.
        near = set(names[: len(placed)][((middles[: len(placed)] - face[index]) ** 2).sum(1) < apart**2])
        kinds = np.array([name not in near for name in FACES]) & (highs * 0.5 < tallest[index])
        share = CLIFF_SHARE * kinds
        if not share.sum():
            continue
        found = []
        for name in random.choice(FACES, 7, p=share / share.sum()):
            size = float(random.uniform(least, largest))
            long, wide, high = (side * grow for side, grow in zip(wrecks.ROCKS[name], (size, size, tall)))
            yaw = math.atan2(normal[1], normal[0]) - math.pi / 2 + random.uniform(-0.17, 0.17)
            turn = np.array(((math.cos(yaw), -math.sin(yaw)), (math.sin(yaw), math.cos(yaw))))
            tilt = band_tilt(x, y, yaw, long)
            local, low = points[name]
            # A low piece doesn't need to, and would lift its front off the ground.
            lean = float(leans[index]) * random.uniform(0.7, 1.0) * min(high / 90, 1) ** 2
            # How far it leans back at each height, and how high its points are then.
            back, up_ = math.sin(lean), local[:, 2] * tall * math.cos(lean) - local[:, 1] * size * math.sin(lean)
            flat = np.c_[local[:, 0] * size, local[:, 1] * size * math.cos(lean) + local[:, 2] * tall * back] @ turn.T
            deeper = random.uniform(2, 14) if high > 60 else random.uniform(1, 6)
            # From far out to deep in the cliff. Deep in, it stands higher up on the face, as the upper ones of a group do.
            all_ = flat + (x, y) + normal * pushes[:, None, None]
            under = ground(all_[..., 0], all_[..., 1])
            backs = np.array((x, y)) + normal * (pushes[:, None] + wide / 2 + 24 + high * back)
            rims = ground(backs[:, 0], backs[:, 1])
            # One that leans has its back nearer to the front further down.
            ends = tops[str(name)] * high * np.array((0.4, 0.7, 1))[:, None]
            behind_ = np.stack((np.broadcast_to(along_ * long, ends.shape), wide * 0.4 + 3 + ends * back), -1) @ turn.T
            behind_ = behind_ + (x, y) + normal * pushes[:, None, None, None]
            behind_ = ground(behind_[..., 0], behind_[..., 1])
            tries = []
            for push, p, floor, rim, rear in zip(pushes, all_, under, rims, behind_):
                most = float((floor[low] - up_[low]).min()) - deeper - 0.06 * high
                base = band_base(str(name), *(np.array((x, y)) + normal * push), most)
                if base < most and most - base <= 0.45 * high:
                    tries.append((push, p, floor, rim, rear, base, True))
                # Where its layers can't meet those of the ground without burying it, it stands as deep as it was drawn. And none
                # stands out over the rim of its cliff: it ends level with it.
                tries.append((push, p, floor, rim, rear, min(most, float(rim) + 2 - high), str(name) not in FACE_BAND))
            for push, p, floor, rim, rear, base, level in tries:
                # It covers this spot, or a high wall only got pieces near its foot: further in they stand higher up on it.
                if not -8 < face[index, 2] - base < high * 0.95:
                    continue
                z = base + up_ + local[:, 0] * size * tilt
                up = z > floor + 3
                if up.mean() < 0.12:
                    continue
                q = p[up]
                column, row = np.round((q.T + RADIUS) / CELL).astype(int).clip(0, len(AXIS) - 1)
                if not allowed[row, column].all():
                    continue
                inward = q[:, None] + normal * np.arange(0, OUT + 1, 6)[None, :, None]
                if not (ground(inward[..., 0], inward[..., 1]) >= z[up, None] - ABOVE).any(1).all():
                    continue
                middle = np.array((x, y)) + normal * push
                # The cliff behind it is higher, or from above it lies on a ledge like a smooth lump.
                if rim < base + high * 0.93:
                    continue
                # Nor does any part of it stand free: nobody may see its open back, beside a spire that is narrower than it.
                if (rear < base + ends + along_ * long * tilt - 5).any():
                    continue
                if (np.hypot(*(taken[:, :2] - middle).T) < taken[:, 2] + long / 2).any():
                    continue
                close = np.array(tree.query_ball_point((*middle, base + high / 2), max(long, high) * 0.8), int)
                if len(close) == 0:
                    continue
                d = (face[close, :2] - middle) @ turn
                h = face[close, 2] - base
                # A face is covered where the front of the rock stands before it.
                into = d[:, 1] * np.sign(normal @ turn[:, 1]) - np.clip(h, 0, high) * back
                behind = (into > -wide * 0.3) & (into < wide * 0.5 + 25)
                inside = close[(np.abs(d[:, 0]) < long * 0.55) & behind & (h > -8) & (h < high * 0.95)]
                gain = weights[inside[~covered[inside]]].sum()
                # Rocks don't run into each other more than by their ends.
                if covered[inside].sum() > CLIFF_OVERLAP * max(len(inside), 1):
                    continue
                score = gain * (1 if level else 0.55)
                if gain > 0:
                    found.append((score, str(name), np.array((*middle, base)), (yaw, tilt, lean), size, inside, high, level))
        # The best one that leaves the ways as wide as they are.
        for _, name, at, (yaw, tilt, lean), size, inside, high, level in sorted(found, key=lambda one: -one[0])[:6]:
            frame = (
                Matrix.Translation(at.tolist())
                @ Matrix.Rotation(yaw, 4, "Z")
                @ Matrix.Rotation(-math.atan(tilt), 4, "Y")
                @ Matrix.Rotation(-lean, 4, "X")
            )
            circles = land.circles(corners(wrecks.solids(name, frame, (size, size, tall))))
            after = land.with_circles(circles, closed)
            if (after & ~closed).sum() <= CLIFF_TAKES:
                break
        else:
            continue
        closed = after
        met += level
        covered[inside] = True
        middles[len(placed)], names[len(placed)] = at + (0, 0, high / 2), name
        placed.append((name, at + (0, 0, high / 2), high))
        # Where the cliff goes on over it, its top is as red as the rest, or it looks like a shelf in the middle of the wall.
        reach_ = wrecks.ROCKS[name][1] * size / 2 + high * math.sin(lean) + np.array((8, 20, 32))
        beside = np.array((-0.3, 0, 0.3))[:, None, None] * wrecks.ROCKS[name][0] * size * (math.cos(yaw), math.sin(yaw))
        behind = at[:2] + beside + normals[index] * reach_[:, None]
        rises = ground(behind[..., 0], behind[..., 1]) - at[2] - high > CLIFF_TOP
        more = {"bald": True} if rises.mean() > 0.5 else {}
        bald += len(more)
        more |= {"shaded": True} if in_shade(places.land, *at) else {}
        places.add(name, frame, scale=[round(size, 3), round(tall, 3), round(size, 3)], set=True, **more)
        front = at[:2] - normals[index] * (wrecks.ROCKS[name][1] * size / 2 + 4)
        # High up on a wall no stones lie in front of it: they would hang in the air.
        if steep[tuple(np.round((front[::-1] + RADIUS) / CELL).astype(int).clip(0, len(AXIS) - 1))] < 38:
            feet.append((front, normals[index]))
    seen = bare & (weights > 0.4)
    print(
        len(placed), "rocks in the cliffs, over", round(100 * covered[seen].mean()), "% of the faces that players see;",
        "the highest ends at", round(max(at[2] + high / 2 for _, at, high in placed)),
        "and the layers of", met, "meet those of the ground;", bald, "have no pale top",
    )  # fmt: skip
    put_rubble(places, random, feet)


WAYS = np.radians(np.arange(0, 360, 3))
FAR = np.arange(24, 2400, 8.0)
# A player looks from this high over a lift. What they go to is at most this far away, and stands this high over what is in
# front of it, as a share of how far away it is: about 85 of the 640 lines of our pictures, where the critic asked for 60
# (docs/maps/arena-critique.md).
EYE, NEAR_ENOUGH, SEEN = 34, 1200, 0.09
# How far from its middle a piece hides something, and how high it is.
TALL = {
    "PlateWall": (70, 100),
    "PlateWall2": (70, 100),
    "GiantHand": (45, 90),
    "ScrapHeap": (60, 50),
    "GiantLeg": (60, 60),
    "LostMech1": (50, 72),
    "LostMech2": (40, 88),
    "LostMech3": (50, 66),
    "LostMech4": (40, 84),
    "LostMech5": (42, 92),
}
# How high the light of a place goes (BEAM_HEIGHT in wrecks.luau), and how far from the middle of its place it stands at most.
BEAM, MAST = 1600, 171
# Where the game's camera is when a match starts, for a mech of 100 studs (src/shared/CameraFrame.luau): 200 studs behind it and
# 175 over its feet, tilted 12 degrees down. Roblox shows 70 degrees from top to bottom, so the upper edge of the picture rises by
# CAMERA_TOP for each stud, and the middle half of a 16:9 picture reaches MIDDLE to both sides.
CAMERA_BACK, CAMERA_UP, CAMERA_TOP, MIDDLE = 80, 70, math.tan(math.radians(35 - 12)), math.radians(31.7)
# The critic asked for 60 lines of light over the rocks, in a picture with 720.
SHOWN = 60 / 720 * 2 * math.tan(math.radians(35))
# A near wall in the first view: what all of the view full of it costs a way to look, and the share of it that does no harm, at
# least this much or this much over the freest way.
WALL_COST, WALL_FINE, WALL_MORE = 6, 0.08, 0.06


def with_pieces(land, fixed):
    """The heights of the ground with what stands on it, as it hides the view."""
    height = land.height.copy()
    across, along = np.meshgrid(AXIS, AXIS)
    for place in fixed:
        x, y = place["at"][0] / wrecks.GROW, -place["at"][2] / wrecks.GROW
        if "set" in place and "cover" not in place:  # a rock in a cliff: the cliff hides what it would
            continue
        far, high = TALL.get(place["piece"], (0, 0))
        if place["piece"].startswith(("Boulder", "CliffBlock")):
            far, high = 50 * place["scale"][0], 45 * place["scale"][1]
        elif place["piece"] in wrecks.STACKS or place["piece"] in wrecks.ROCKS:
            wide, deep, up = wrecks.ROCKS[place["piece"]]
            scale = place.get("scale", (1, 1, 1))
            far, high = max(wide * scale[0], deep * scale[2]) * 0.42, up * scale[1] * 0.8
        if far > 12:
            near = np.hypot(across - x, along - y) < far
            height[near] = np.maximum(height[near], land.at(x, y) + high)
    if any(place["piece"] == "FallenGiant" for place in fixed):
        for box in boxes(wrecks.fallen_giant(), GIANT):
            sides = [box[k] - box[0] for k in (4, 2, 1)]
            if min(map(np.linalg.norm, sides)) < 60:  # its ribs leave gaps to see through
                continue
            steps = [np.linspace(0, 1, 2 + int(np.linalg.norm(side) / 3)) for side in sides]
            u, v, w = (part.ravel()[:, None] for part in np.meshgrid(*steps))
            spots = box[0] + u * sides[0] + v * sides[1] + w * sides[2]
            column, row = np.round((spots[:, :2].T + RADIUS) / CELL).astype(int)
            np.maximum.at(height, (row, column), spots[:, 2])
    for x, y, *_ in land.sites:  # a wreck hides what is behind it, but it is something to look at
        near = np.hypot(across - x, along - y) < 150
        height[near] += 30
    return height


def goals_of(land):
    """What a player can go to: where it is, how high it reaches, how far it does from its middle, and from how far away it counts.
    The giant and the wrecks."""
    return [(0, -40, 230, 330, NEAR_ENOUGH)] + [(x, y, z + 92, 170, NEAR_ENOUGH) for x, y, z, *_ in land.sites]


class View:
    """What a player sees from a lift, in all directions."""

    def __init__(self, land, height, x, y):
        self.at, self.eye, self.height = (x, y), land.at(x, y) + EYE, height
        columns = np.clip((x + np.cos(WAYS)[:, None] * FAR + RADIUS) / CELL, 0, len(AXIS) - 1).astype(int)
        rows = np.clip((y + np.sin(WAYS)[:, None] * FAR + RADIUS) / CELL, 0, len(AXIS) - 1).astype(int)
        self.up = (height[rows, columns] - self.eye) / FAR
        # How far one sees before something reaches 8 degrees over the horizon, and how high it is right in front.
        stops = self.up > 0.14
        self.seen = np.where(stops.any(1), FAR[stops.argmax(1)], FAR[-1])
        self.close = np.clip(self.up[:, FAR < 170].max(1), 0, 1)
        # Every way counts with the 30 degrees on both sides of it, the middle most.
        fan = np.array([1, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6, 6, 6, 5, 5, 4, 4, 3, 3, 2, 1], float)
        around = lambda v: ndimage.convolve1d(v, fan / fan.sum(), mode="wrap")
        self.good = around(np.minimum(self.seen, 1500) / 1500) * 2.2 - around(self.close) * 3
        near_road = (land.road[rows, columns] < 60)[:, FAR < 420].any(1)
        self.good += around(near_road.astype(float)) * 0.5
        # Whether there is a road in the middle half of what one sees.
        self.road = ndimage.maximum_filter1d(near_road, 11, mode="wrap")
        middle = math.atan2(-y, -x)
        self.good += land.inward * np.cos(WAYS - middle)
        # Whoever looks along the stands has half of the view full of wall.
        self.wall = (math.hypot(x, y) > RADIUS - 900) & (np.cos(WAYS - middle) < math.cos(math.radians(land.aside)))
        self.good -= self.wall * 9 + around(self.wall.astype(float)) * 3

    def way(self, goal):
        return math.atan2(goal[1] - self.at[1], goal[0] - self.at[0])

    def shows(self, goal):
        """How high a goal stands over what is in front of it, as a share of how far away it is. 0 if it is too far."""
        a, b, top, wide, far = goal
        gap = math.hypot(a - self.at[0], b - self.at[1])
        if gap > far:
            return 0.0
        index = int(round(math.degrees(self.way(goal)) / 3)) % len(WAYS)
        if self.wall[index]:
            return 0.0
        line = FAR < gap - wide * 0.8
        hidden = np.median([self.up[(index + k) % len(WAYS)][line].max() if line.any() else -1 for k in (-1, 0, 1)])
        return max(0.0, (top - self.eye) / gap - max(hidden, (top - 92 - self.eye) / gap if wide < 330 else -0.1))

    def light(self, x, y, z):
        """For each way to look, how sure it is that the light of a place stands in the middle half of the view, high enough over the
        rocks. The light stands beside the middle of the place, on another side in each match, so this is the share of the sides."""
        seen, eye = np.zeros(len(WAYS)), self.eye - EYE + CAMERA_UP
        for index, face in enumerate(WAYS):
            # The game's camera stands behind the mech and over its head.
            a, b = self.at[0] - CAMERA_BACK * math.cos(face), self.at[1] - CAMERA_BACK * math.sin(face)
            for side in np.linspace(0, 2 * math.pi, 16, endpoint=False):
                across, along = x + MAST * math.cos(side) - a, y + MAST * math.sin(side) - b
                gap, way = math.hypot(across, along), math.atan2(along, across)
                if abs((face - way + math.pi) % (2 * math.pi) - math.pi) > MIDDLE:
                    continue
                far = np.arange(24, max(gap - 20, 32), 8.0)
                column = ((a + math.cos(way) * far + RADIUS) / CELL).astype(int)
                row = ((b + math.sin(way) * far + RADIUS) / CELL).astype(int)
                hidden = max(((self.height[row, column] - eye) / far).max(), -0.3)
                seen[index] += min((z + BEAM - eye) / gap, CAMERA_TOP) - hidden >= SHOWN
        return seen / 16


def look(land, fixed, goals=None, walls=None):
    """Which way the mech on each lift looks: at the light of a place, with a road and a free way ahead and no wall in its face. In
    degrees to the left, from the east. `goals` are those of goals_of, unless the map has others. `walls` has for each lift and way
    the share of the first view that is a near wall: a way with clearly more of it than the freest one counts only if all have."""
    height = with_pieces(land, fixed)
    lost = [
        (
            place["at"][0] / wrecks.GROW,
            -place["at"][2] / wrecks.GROW,
            place["at"][1] / wrecks.GROW + 72,
            66,
            NEAR_ENOUGH,
        )
        for place in fixed
        if place["piece"].startswith("LostMech")
    ]
    goals = (goals or goals_of(land)) + lost
    turns, told = [], []
    for index, (x, y) in enumerate(land.pads):
        view = View(land, height, x, y)
        good, shown = view.good.copy(), [(view.shows(goal), view.way(goal)) for goal in goals]
        near = np.zeros(len(WAYS), bool)
        for high, way in shown:
            aside = np.degrees(np.abs((WAYS - way + math.pi) % (2 * math.pi) - math.pi))
            # The giant right in front of a lift is a wall that hides where to go.
            good += 1.4 * min(high / 0.2, 1) * np.clip(1.6 - high / 0.4, 0.4, 1) * np.clip(1 - (aside - 8) / 16, 0, 1)
            near |= (high >= SEEN) & (aside <= 13)
        lights = np.max([view.light(*site[:3]) for site in land.sites], axis=0)
        good += 2 * lights
        clear = ~view.wall
        if walls is not None:
            good -= WALL_COST * walls[index]
            clear &= walls[index] <= max(walls[index][clear].min(initial=1) + WALL_MORE, WALL_FINE)
        lit, faint, near = (ways & clear for ways in (lights > 0.95, lights > 0.6, near))
        if land.faces is not None:  # it keeps looking where it did, unless another way is clearly better
            good[int(land.faces[index] // 3) % len(WAYS)] += 1.2
        # A light to go to with a road that leads there comes first, then a light alone, then anything else that stands out, and
        # last a light that most matches hide.
        order = (lit & view.road, lit, near & view.road, near, faint)
        wanted = next((ways for ways in order if ways.any()), np.ones(len(WAYS), bool) if walls is None else clear)
        best = int(np.where(wanted, good, -9).argmax())
        turns.append(best * 3)
        about = ("" if near.any() else " NOTHING") + ("" if view.road[best] else " NO ROAD")
        told.append(f"{index}: {max(shown)[0]:.2f}{about} light {lights[best]:.1f}")
    print("how high the best goal of each lift stands in its view, and how much of a place's light:", ", ".join(told))
    return turns


def faces(land, path, file):
    """Writes which way each lift looks to the land."""
    with open(path) as listed:
        turns = look(land, json.load(listed)["fixed"])
    with np.load(file) as old:
        kept = {name: old[name] for name in old}
    np.savez_compressed(file, **{**kept, "faces": np.array(turns, float)})


# --- the way to a place --------------------------------------------------------------------------------------------------
# From most lifts rock hides every place, so its own things lie along the way to it. Which wreck stands at a site is new in every
# match, so this file only finds the spots of each site, and every wreck has a kit of five groups for them. The game puts the kit
# of the wreck that it picked for a site on the spots of that site. The small things in them hold no mech up.
#
# Each thing: what it is, its paint, how many meters it is to the right and farther away as one comes from the lift, how far it is
# turned and how far it leans, in degrees.
# `gate` stands in view of a lift, `way` and `more` take turns along the way, `near` is the last one, and `mark` stands high up at
# the rim of the place. The highest thing of a gate has to be one that no other kit has there, or has in another company.
KITS = {
    "ContainerYard": {
        "gate": (("cans_high", "orange", -10, 2, 8), ("cans3", "red", 4, 3, -6), ("quay_crane", "ochre", 0, 17, 200, 5), ("cans_high2", "teal", 18, 0, 24), ("box", "orange", -20, -7, 62), ("box2", "bone", 9, -9, -34)),
        "way": (("cans_high2", "orange", -6, 3, 14), ("cans_low", "red", 9, 0, -20), ("box", "teal", 1, -9, 75)),
        "more": (("cans3", "teal", -7, 0, -12), ("cans2", "ochre", 7, 5, 6), ("truck_red", "orange", 3, -9, 30)),
        "near": (("cans_high", "red", -13, 4, 4), ("cans", "teal", 1, 6, -4), ("cans_high2", "bone", 15, 3, 10), ("cans_low2", "orange", -4, -8, 32), ("street_lamp", "orange", 22, -3, 90)),
        "mark": (("quay_crane", "ochre", 0, 0, 24, 4), ("cans_high", "orange", -13, -3, 80)),
    },
    "PowerPlant": {
        "gate": (("pylon", "red", 0, 9, 20), ("stack_pipe", "bone", -14, 6, 0), ("cooler", "bone", -15, -4, 6), ("transformer", "sage", 4, -3, 0), ("transformer", "sage", 16, -1, 0), ("pylon", "red", 24, 16, 20, 7)),
        "way": (("pylon", "red", 0, 4, 30), ("transformer", "sage", 9, -3, 12), ("transformer", "sage", -9, -4, -8)),
        "more": (("pylon", "red", 2, 4, 10, -9), ("cooler", "bone", -10, -2, 20)),
        "near": (("stack_pipe", "bone", -9, 7, 0), ("stack_pipe", "bone", -3, 9, 0), ("cooler", "teal", 9, 3, 0), ("transformer", "sage", -5, -5, 0), ("transformer", "sage", 6, -7, 0)),
        "mark": (("stack_pipe", "bone", -3, 0, 0), ("stack_pipe", "bone", 3, 2, 0), ("pylon", "red", 14, -2, 60)),
    },
    "TankFarm": {
        "gate": (("tall_tank", "ochre", -13, 4, 0), ("tall_tank", "red", -1, 8, 90), ("ball", "bone", 13, 5, 0), ("pipes", "ochre", 3, -7, 6), ("flood_mast", "slate", 23, 9, 200)),
        "way": (("tall_tank", "ochre", -5, 3, 30), ("tankcar", "bone", 7, -3, 24)),
        "more": (("ball", "bone", 0, 2, 0), ("pipes", "ochre", 6, -8, 12)),
        "near": (("tank", "red", -11, 4, 0), ("tall_tank", "ochre", 9, 7, 0), ("tall_tank", "red", 20, 3, 0), ("pipes", "ochre", 7, -7, 0)),
        "mark": (("tall_tank", "red", -6, 0, 0), ("tall_tank", "ochre", 6, 1, 50), ("flood_mast", "slate", 0, 9, 180)),
    },
    "CrushedCars": {
        "gate": (("car_pole", "ochre", 0, 6, 0), ("bus", "red", -12, -2, 28), ("van", "teal", 11, 2, -40), ("sedan", "ochre", 6, -7, 70), ("sedan", "red", -4, -8, 10), ("sedan", "slate", 17, -5, 160)),
        "way": (("bus", "ochre", -4, 3, 60, 0), ("sedan", "teal", 5, -2, 20), ("sedan", "red", -3, -6, 100), ("van", "bone", 10, 4, -15)),
        "more": (("car_pole", "red", 0, 3, 40, 8), ("sedan", "bone", 8, -3, 35), ("van", "ochre", -8, -3, 80)),
        "near": (("car_pole", "teal", -5, 7, 80), ("bus", "teal", 7, 3, 15), ("bus", "red", 9, -4, -8), ("sedan", "ochre", -6, -5, 50), ("van", "red", -13, 1, 0), ("dumper", "ochre", 21, 0, 110)),
        "mark": (("car_pole", "ochre", 0, 0, 20), ("bus", "red", 7, -5, 70)),
    },
    "Quarry": {
        "gate": (("stone_belt", "ochre", 0, 7, 0), ("dumper", "ochre", -12, -5, 20), ("digger", "ochre", 14, -4, 200), ("silo", "bone", -18, 7, 0)),
        "way": (("dumper", "ochre", -5, 0, 40), ("digger", "ochre", 7, 3, 150)),
        "more": (("silo", "bone", -4, 4, 0), ("silo", "bone", 3, 5, 0), ("dumper", "ochre", 3, -5, -25)),
        "near": (("stone_belt", "ochre", -4, 8, 20), ("digger", "ochre", -10, -5, 30), ("dumper", "ochre", 5, -6, -10), ("dumper", "ochre", 17, -2, 60)),
        "mark": (("stone_belt", "ochre", 0, 0, 0), ("silo", "bone", 10, 7, 0)),
    },
    "Town": {
        "gate": (("church", "teal", 0, 13, 0), ("house", "brick", -20, 1, 12), ("house3", "chalk", 16, -2, -10), ("cottage", "plaster", -4, -4, 4), ("street_lamp", "slate", 6, -9, 90), ("sedan", "red", -13, -10, 20), ("garden", "orange", 30, 2, 0)),
        "way": (("house2", "plaster", -8, 3, 8), ("cottage2", "brick", 9, 0, -14), ("street_lamp", "slate", 0, -7, 90)),
        "more": (("watertower", "mark_turquoise", -5, 5, 0), ("cottage3", "chalk", 7, 0, 10), ("pole", "bone", 17, -4, 0, 8)),
        "near": (("house3", "brick", -17, 4, 0), ("shop", "ochre", 0, 5, 4), ("house", "chalk", 18, 3, -8), ("street_lamp", "slate", -8, -6, 90), ("street_lamp", "slate", 9, -6, 90), ("van", "teal", 2, -9, 5)),
        "mark": (("church", "teal", 0, 0, 0), ("cottage", "brick", -17, -5, 20)),
    },
    "Harbor": {
        "gate": (("stern", "teal", -9, 5, 14, 9), ("quay_crane", "ochre", 13, 13, 190, 7), ("boat", "bone", 11, -4, 24, 14), ("cans", "red", -24, -5, 40)),
        "way": (("tug", "orange", 0, 3, 24, 10), ("boat", "ochre", 5, -8, -10, 12)),
        "more": (("bow", "teal", -3, 3, 40, 8), ("cans_low", "red", 12, -3, 10)),
        "near": (("tug", "slate", -13, 5, -12, 9), ("quay_crane", "ochre", 5, 11, 170), ("boat", "red", 4, -5, 30, 13), ("boat", "bone", 17, -2, 60, -12), ("cans3", "teal", 21, 9, 4)),
        "mark": (("quay_crane", "ochre", 0, 0, 180, 6), ("boat", "red", -10, -5, 40, 12)),
    },
    "BuildingSite": {
        "gate": (("mast_crane", "ochre", -4, 11, 15), ("frame_house", "teal", 9, 5, 6), ("frame_house2", "orange", -15, 3, -4), ("cabin", "mark_pink", 1, -8, 14), ("dumper", "ochre", 22, -6, 40)),
        "way": (("frame_house2", "slate", -3, 3, 20), ("cabin", "mark_pink", 9, -4, 70)),
        "more": (("frame_house_down", "teal", 0, 3, 10), ("dumper", "ochre", 10, -6, 130)),
        "near": (("mast_crane", "ochre", 0, 12, 200), ("frame_house_sag", "teal", -12, 3, 0), ("frame_house", "orange", 9, 4, 0), ("cabin", "mark_pink", -2, -8, 0), ("digger", "ochre", 13, -8, 25)),
        "mark": (("mast_crane", "ochre", 0, 0, 0), ("frame_house", "orange", -8, -7, 10)),
    },
    "Refinery": {
        "gate": (("oven", "red", -10, 6, 8), ("column", "bone", 5, 8, 0), ("column", "sage", 11, 6, 0), ("stack_pipe", "bone", 18, 9, 0), ("pipes", "teal", 6, -5, 4), ("pipes", "sage", -8, -7, -5)),
        "way": (("column", "bone", -3, 3, 0), ("column", "sage", 3, 5, 0), ("pipes", "teal", 1, -5, 14)),
        "more": (("pipes", "sage", -8, 0, 6), ("pipes", "teal", 6, 1, 2), ("column", "bone", 14, 5, 0, 12)),
        "near": (("oven", "red", 9, 6, 0), ("column", "sage", -6, 6, 0), ("column", "bone", -12, 5, 0), ("stack_pipe", "bone", -2, 10, 0), ("pipes", "sage", -8, -6, 0), ("pipes", "teal", 6, -7, 0)),
        "mark": (("oven", "red", 0, 0, 0), ("stack_pipe", "bone", -14, 0, 0), ("column", "sage", 14, 0, 0)),
    },
    "Antennas": {
        "gate": (("dish", "bone", -12, 3, 100), ("dish", "bone", 3, 8, 80), ("dish", "teal", 17, 3, 90), ("pylon", "bone", -3, 17, 0), ("cabin", "slate", 7, -6, 10)),
        "way": (("dish", "bone", 0, 3, 70), ("cabin", "slate", 9, -4, 30)),
        "more": (("dish", "teal", -6, 2, 120, 20), ("dish", "bone", 9, 5, 60)),
        "near": (("dish", "bone", -16, 5, 90), ("dish", "bone", -1, 6, 90), ("dish", "teal", 14, 5, 90), ("transformer", "sage", 6, -7, 5)),
        "mark": (("dish", "bone", -7, 0, 90), ("pylon", "bone", 6, 3, 30)),
    },
    "RobotWreck": {
        "gate": (("mech_hand", "ochre", -4, 6, 0), ("mast_crane", "ochre", 10, 14, 190, 8), ("digger", "ochre", 13, -3, 160), ("truck_blue", "teal", -14, -6, 24)),
        "way": (("mech_hand", "sage", 0, 3, 40, 14), ("digger", "ochre", 11, -3, 120)),
        "more": (("mech_hand", "red", -2, 3, 90, -18), ("truck_ochre", "red", 9, -5, 12)),
        "near": (("mech_hand", "ochre", -11, 6, 20, 6), ("mech_hand", "red", 9, 7, 200, -10), ("digger", "ochre", 0, -5, 40), ("cabin", "ochre", 16, -5, 0)),
        "mark": (("mech_hand", "ochre", 0, 0, 0), ("mast_crane", "ochre", 9, 5, 200, 6)),
    },
    "TrainWreck": {
        "gate": (("watertower", "mark_green", 11, 9, 0), ("engine", "red", -12, 1, 14), ("boxcar", "orange", 5, -3, -8), ("tankcar", "bone", 19, 0, 34), ("boxcar", "teal", -7, 8, 70), ("street_lamp", "red", -1, 4, 0)),
        "way": (("boxcar", "teal", -5, 2, 24), ("opencar", "orange", 8, -2, -16), ("tankcar", "ochre", 0, 8, 80)),
        "more": (("tankcar", "bone", -6, 0, 40), ("boxcar", "orange", 6, 3, 8), ("street_lamp", "red", 0, -6, 90)),
        "near": (("engine", "ochre", -13, 3, 4), ("boxcar", "orange", 4, 2, -5), ("opencar", "red", 20, 4, 18), ("boxcar", "teal", 5, 9, 12), ("watertower", "mark_green", -8, 13, 0)),
        "mark": (("watertower", "mark_green", 0, 0, 0), ("boxcar", "orange", -13, -4, 60)),
    },
}  # fmt: skip
# How much room a group needs around its middle, and how far one group is from the next and from one of another place.
GROUP, APART, OTHERS = 30, 95, 140
# The lowest highest thing of a gate, a tank of 37 studs, and the highest one of most marks, 72 studs: on the map.
LOW_TOP, HIGH_TOP = 14.8, 29
# 40 lines of a picture with 900.
CLEAR = 40 / 900 * 2 * math.tan(math.radians(35))
# The earth of the yard under a group: about 13% darker than sand, as a trodden place is. Darker, it was a spill of paint.
YARD = "#745D43"


def rises(height, eye, spots, high):
    """How much of a thing that is `high` shows at each of the spots, as a share of how far it is from the eye."""
    x, y, z = eye
    away = spots - (x, y)
    gap = np.hypot(*away.T)
    along = np.linspace(0.08, 0.96, 90)
    at = lambda px, py: height[
        np.clip(((py + RADIUS) / CELL + 0.5).astype(int), 0, len(AXIS) - 1),
        np.clip(((px + RADIUS) / CELL + 0.5).astype(int), 0, len(AXIS) - 1),
    ]
    line = at(x + away[:, :1] * along, y + away[:, 1:] * along)
    hidden = ((line - z) / (gap[:, None] * along)).max(1)
    foot = (at(*spots.T) - z) / gap
    return np.maximum(foot + high / gap - np.maximum(hidden, foot), 0)


def routes(land, closed):
    """The way from each lift to each site for a mech of normal size, as places on the map. It keeps to the roads where it can."""
    ground = open_ground(closed, SMALL)
    index = np.full(ground.shape, -1)
    index[ground] = np.arange(ground.sum())
    slow = np.where(land.road[::3, ::3] < 60, 1.0, 1.6)
    starts, ends, studs = [], [], []
    rows, columns = ground.shape
    for down, right in ((0, 1), (1, 0), (1, 1), (1, -1)):
        here = slice(0, rows - down), slice(max(-right, 0), columns - max(right, 0))
        there = slice(down, rows), slice(max(right, 0), columns + min(right, 0))
        both = (index[here] >= 0) & (index[there] >= 0)
        starts.append(index[here][both])
        ends.append(index[there][both])
        studs.append(STEP * math.hypot(down, right) * (slow[here] + slow[there])[both] / 2)
    count = int(ground.sum())
    graph = sparse.csr_matrix((np.concatenate(studs), (np.concatenate(starts), np.concatenate(ends))), (count, count))
    spots = np.argwhere(ground)[:, ::-1] * STEP - RADIUS
    nearest = lambda x, y: int(np.argmin(np.hypot(*(spots - (x, y)).T)))
    lifts = [nearest(x, y) for x, y in land.pads]
    sites = [nearest(x, y) for x, y, *_ in land.sites]
    far, before = dijkstra(graph, directed=False, indices=sites, return_predecessors=True)
    for lift, start in enumerate(lifts):
        for site in range(len(sites)):
            way = [start]
            while before[site, way[-1]] >= 0:
                way.append(before[site, way[-1]])
            yield lift, site, spots[way] if np.isfinite(far[site, start]) else None


def put_trails(land, fixed, faces):
    """The spots for the things of a place: 3 to 5 groups along the way from each lift, the first one in its view, and one mark high up
    at the rim. Every spot is level, off the roads and off the way, and free of what stands there. `faces` is which way each lift looks.
    In a narrow canyon the way fills the ground, so a lift behind one gets fewer groups."""
    height = with_pieces(land, fixed)
    across, along = np.meshgrid(AXIS, AXIS)
    stands = height - land.height > 2
    for x, y, *_ in land.sites:
        stands[np.hypot(across - x, along - y) < 150] = True
    rocky = np.zeros_like(stands)
    free = ~stands & (land.road > 50) & (np.hypot(across, along) < RADIUS - 150)
    for x, y, *_ in land.sites:
        free &= np.hypot(across - x, along - y) > 300
    for x, y in land.pads:
        free &= np.hypot(across - x, along - y) > 118
    for place in fixed:
        if place["piece"].startswith(("Rubble", "Bank", "Boulder", "RoadScrap", "DeadTree", "FallenPlate")):
            x, y = place["at"][0] / wrecks.GROW, -place["at"][2] / wrecks.GROW
            row, column = (int((v + RADIUS) / CELL) for v in (y, x))
            free[max(row, 0) : row + 2, max(column, 0) : column + 2] = False
        elif "set" in place:  # with_pieces leaves the rocks in the cliffs out, but nothing may stand in one
            x, height_, z, *turned = place["at"]
            flip = np.array([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
            rows = flip.T @ np.array(turned).reshape(3, 3) @ flip
            at = Matrix.Translation((x / wrecks.GROW, -z / wrecks.GROW, height_ / wrecks.GROW)) @ Matrix(rows.tolist()).to_4x4()
            wide, high, deep = place["scale"]
            for x, y, radius, top in land.circles(corners(wrecks.solids(place["piece"], at, (wide, deep, high)))):
                row, column = (int((v + RADIUS) / CELL) for v in (y, x))
                if top > land.at(x, y) + 4:
                    rocky[max(row - 4, 0) : row + 6, max(column - 4, 0) : column + 6] = True
    # The arms of a dead mech reach farther than what with_pieces takes it for.
    free &= ~rocky & (ndimage.distance_transform_edt(~stands) * CELL > 20)

    def places_for(steepest, least):
        """Spots on ground that is no steeper, with that much room around each, and how much it is."""
        room = ndimage.distance_transform_edt(free & (land.slope < steepest)) * CELL
        found = np.argwhere(room >= least)[::3]
        return found[:, ::-1] * CELL - RADIUS, room[tuple(found.T)]

    cells, space = places_for(11, GROUP * 0.7)
    small, beside = places_for(14, GROUP * 0.5)
    ways_to = {}
    for lift, site, way in routes(land, land.closed | stands[::3, ::3]):
        if way is not None:
            ways_to.setdefault(lift, {})[site] = way
    placed = []  # x, y, site, group, and from where one comes

    def fits(spots, site):
        """Whether each spot is far enough from the groups that are there."""
        good = np.ones(len(spots), bool)
        for x, y, own, *_ in placed:
            good &= np.hypot(*(spots - (x, y)).T) > (APART if own == site else OTHERS)
        return good

    def along_way(way):
        steps = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(way, axis=0).T))])
        return steps, steps[-1]

    told, chosen = [], {}
    for lift, (x, y) in enumerate(land.pads):
        face = math.radians(faces[lift])
        eye = (x - CAMERA_BACK * math.cos(face), y - CAMERA_BACK * math.sin(face), land.at(x, y) + CAMERA_UP)
        gap = np.hypot(*(cells - eye[:2]).T)
        aside = np.degrees((np.arctan2(*(cells - eye[:2]).T[::-1]) - face + math.pi) % (2 * math.pi) - math.pi)
        seen = (gap > 195) & (gap < 460) & (np.abs(aside) < 45) & (np.abs(aside) > 9)
        spots, wide = cells[seen], space[seen]
        low, high = (rises(height, eye, spots, top) / CLEAR for top in (LOW_TOP, HIGH_TOP))
        worth = np.minimum(low, 1.25) * 3 + np.minimum(high, 2.2) - np.abs(aside[seen]) / 90 + np.minimum(wide / GROUP, 1.3)
        # A tight spot, or one from which a low thing doesn't show enough, only where a lift has no better one.
        worth -= (wide < GROUP * 0.95) * 3.0 + (low < 1.08) * 3.0
        best = None
        for site, way in ways_to.get(lift, {}).items():
            steps, long = along_way(way)
            tree = cKDTree(way)
            off_way = tree.query(spots)[0]
            # Not every way leads to the same place.
            shared = sum(own == site and group == "gate" for _, _, own, group, _ in placed)
            value = worth - np.maximum(off_way - 60, 0) / 130 - long / 900 - shared * 0.22
            value -= (off_way < 34) * 9 + ~fits(spots, site) * 50.0
            if len(value) and (best is None or value.max() > best[0]):
                best = value.max(), site, int(value.argmax()), way
        # Another lift may have a group of the same place in view already.
        if best is None or best[0] < -9:
            told.append(f"{lift}: NO ROOM")
            continue
        _, site, index, way = best
        placed.append((*spots[index], site, "gate", eye[:2]))
        chosen[lift] = site, way, tuple(spots[index])
        told.append(f"{lift}: site {site + 1}, {low[index] * 40:.0f} to {high[index] * 40:.0f} lines")
    print("the first group of each lift:", "; ".join(told))
    # The shortest ways first: the longer ones run into them.
    for lift, (site, way, gate) in sorted(chosen.items(), key=lambda one: len(one[1][1])):
        steps, long = along_way(way)
        start = steps[int(np.argmin(np.hypot(*(way - gate).T)))]
        inside = np.hypot(*(way - land.sites[site][:2]).T) < 330
        end = steps[inside.argmax()] if inside.any() else long
        count = int(np.clip(round((end - start) / 170), 2, 4))
        for number in range(1, count + 1):
            # Each gap is a fifth shorter than the one before.
            share = (1 - 0.8**number) / (1 - 0.8**count)
            middle = start + (end - start) * share
            here = way[int(np.searchsorted(steps, middle).clip(0, len(way) - 1))]
            back = way[int(np.searchsorted(steps, max(middle - 170, 0)).clip(0, len(way) - 1))]
            if any(own == site and math.dist((a, b), here) < APART for a, b, own, *_ in placed):
                continue
            close = np.hypot(*(small - here).T) < 190
            close[close] &= fits(small[close], site) & (cKDTree(way).query(small[close])[0] > 34)
            if not close.any():
                continue
            eye = (*back, land.at(*back) + CAMERA_UP)
            shown = np.minimum(rises(height, eye, small[close], LOW_TOP) / CLEAR, 2)
            value = shown - np.hypot(*(small[close] - here).T) / 80 + np.minimum(beside[close] / GROUP, 1)
            group = "near" if number == count else ("way", "more")[number % 2]
            placed.append((*small[close][int(value.argmax())], site, group, tuple(back)))
    counts = []
    for site, way, _ in chosen.values():
        near = cKDTree(way)
        counts.append(sum(own == site and near.query((x, y))[0] < 170 for x, y, own, *_ in placed))
    print("groups along the way of each lift:", dict(zip(chosen, counts)))
    # A mark may stand on a ledge that no mech gets to: it only has to be seen.
    ledge = (land.slope < 9) & ~stands & ~rocky
    ledges = np.argwhere(ndimage.distance_transform_edt(ledge) * CELL > GROUP * 0.8)[::2]
    ledges = ledges[:, ::-1] * CELL - RADIUS
    eyes = [
        (x - CAMERA_BACK * math.cos(face), y - CAMERA_BACK * math.sin(face), land.at(x, y) + CAMERA_UP, face)
        for (x, y), face in zip(land.pads, np.radians(faces))
    ]
    for site, (x, y, *_) in enumerate(land.sites):
        gap = np.hypot(*(ledges - (x, y)).T)
        spots = ledges[(gap > 296) & (gap < 470)]
        spots = spots[
            fits(spots, site)
            & (land.road[tuple(((spots[:, ::-1] + RADIUS) / CELL).astype(int).T)] > 48)
            & (cKDTree(land.pads).query(spots)[0] > 130)
        ]
        value = np.array([land.at(*spot) for spot in spots]) / 400
        for a, b, z, face in eyes:
            aside = (np.arctan2(spots[:, 1] - b, spots[:, 0] - a) - face + math.pi) % (2 * math.pi) - math.pi
            value += np.minimum(rises(height, (a, b, z), spots, HIGH_TOP) / CLEAR, 1.2) * (np.abs(aside) < 0.85)
        if len(spots):
            spot = spots[int(value.argmax())]
            nearest = land.pads[int(np.argmin(np.hypot(*(land.pads - spot).T)))]
            placed.append((*spot, site, "mark", tuple(nearest)))
    found, kinds = [], {}
    for x, y, site, group, comes in placed:
        # The nearest groups of the same things are other arrangements, so no two lifts side by side see the same one.
        others = kinds.setdefault((site, group), [])
        kind = max(range(1, KINDS + 1), key=lambda k: min((math.dist((x, y), at) for at, own in others if own == k), default=9e9 - k))
        others.append(((x, y), kind))
        way = math.atan2(y - comes[1], x - comes[0]) - math.pi / 2
        at = wrecks.frame(Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(way, 4, "Z"))
        found.append(game({"at": at, "site": site + 1, "group": f"{group}{kind}"}))
    print(len(found), "groups of a place's own things:", [sum(one["site"] == n + 1 for one in found) for n in range(len(land.sites))])
    return {"spots": found, "kits": {wreck: kits_of(groups, seed) for seed, (wreck, groups) in enumerate(KITS.items())}}


# How deep a thing sank into the ground and how far it tips to its side and to its front, at least and at most, in meters and degrees.
# What isn't named here is freight, a car or a machine: the last line. The earth of its yard is another meter higher than the ground.
BOATS, HOUSES = ("boat", "tug"), ("cottage", "house", "shop", "church", "frame_house", "cabin", "oven")
WORN = (
    (BOATS, (0.0, 0.3), (8, 14), (2, 5)),
    (("stern", "bow", "hold"), (0.6, 1.0), (6, 10), (2, 4)),
    (("cans",), (0.1, 0.5), (2, 4), (1, 3)),
    (("quay_crane", "mast_crane", "stone_belt"), (0.3, 0.8), (3, 6), (1, 3)),
    (("pylon", "stack_pipe", "column", "flood_mast", "car_pole", "watertower", "silo"), (0.4, 1.0), (3, 8), (0, 3)),
    (("street_lamp", "pole"), (0.2, 0.5), (6, 14), (0, 5)),
    (("tall_tank", "tank", "ball", "dish", "mech_hand"), (0.4, 1.0), (3, 7), (1, 4)),
    (HOUSES, (0.2, 0.6), (2, 4), (0, 2)),
    (("",), (0.0, 0.3), (3, 8), (1, 4)),
)
# What a mech or a fight made of a thing, for one that lies in ruins in some groups. A thin tower falls over instead.
RUINS = {"frame_house": "frame_house_torn", "frame_house2": "frame_house_down", "boxcar": "boxcar_crushed", "house": "house_crushed"}
# How far apart the feet of two things stay in a group, in meters.
BESIDE = 1.2
# Each group comes in this many arrangements.
KINDS = 3
FEET = {}


def feet(piece):
    """What a small thing stands on: the middle and half the sides of the box around everything in its lowest 2.5 meters, and how high
    it is."""
    if piece not in FEET:
        meter = wrecks.METER[0][0]
        points = np.array([v[:] for verts, *_ in wrecks.made(piece).meshes.values() for v in verts]) / meter
        low = points[points[:, 2] < 2.5][:, :2]
        FEET[piece] = (low.min(0) + low.max(0)) / 2, np.ptp(low, 0) / 2, float(points[:, 2].max())
    return FEET[piece]


def turned_by(degrees):
    """The rows that turn a place on the ground to the left."""
    a = math.radians(degrees)
    return np.array([(math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))])


def overlap(a, b):
    """The shortest way to push one box of feet out of another, or None if there is room between them."""
    best = None
    for axes in (a[1], b[1]):
        for axis in axes.T:
            gap = (b[0] - a[0]) @ axis
            room = sum(np.abs(axis @ box[1]) @ box[2] for box in (a, b)) + BESIDE - abs(gap)
            if room <= 0:
                return None
            if best is None or room < best[0]:
                best = room, axis * (1 if gap >= 0 else -1)
    return best[0] * best[1]


def arranged(things, number, random):
    """One of the arrangements of a group: the first as KITS has it, the second seen from its other side, and the third with its
    things in other places. In the last two, one thing fell or lies in ruins. Every one is turned another way, and nothing stands in
    anything else. Gives each thing with its place, its turn and its lean, or None where it only wore."""
    placed = [[piece, paint, np.array((x, y), float), turned, lean[0] if lean else None] for piece, paint, x, y, turned, *lean in things]
    middle = np.mean([thing[2] for thing in placed], 0)
    if number == 3 and len(placed) > 2:  # what stood left stands right of the next one, and so on
        spots = [thing[2] for thing in placed]
        for index, thing in enumerate(placed):
            thing[2] = spots[(index + 1) % len(spots)] * (1, 0.8)
    if number == 2:
        for thing in placed:
            thing[2], thing[3] = thing[2] * (-1, 1), -thing[3]
    way = (0, 24, -31)[number - 1] + random.uniform(-6, 6)
    for thing in placed:
        thing[2] = middle + turned_by(way) @ (thing[2] - middle)
        thing[3] += way + (0 if number == 1 else random.uniform(-16, 16))
    fallen = None
    if number > 1:
        towers = [k for k, thing in enumerate(placed) if thing[0] in wrecks.FALLS and feet(thing[0])[2] > 9]
        ruined = [k for k, thing in enumerate(placed) if thing[0] in RUINS]
        # One tower stays up in all but the third one, because it says from afar what waits there.
        if ruined and (number == 3 or len(towers) < 2):
            placed[ruined[0]][0] = RUINS[placed[ruined[0]][0]]
        elif len(towers) > 1 or towers and number == 3:
            fallen = towers[-1 if number == 2 else 0]
        else:  # a car, a tank or a stack that was knocked over
            ships = (*BOATS, "stern", "bow")
            loose = [k for k, thing in enumerate(placed) if 1.4 < feet(thing[0])[1].min() < 3.4 and thing[0] not in ships]
            if loose:
                placed[loose[-1]][4] = float(random.uniform(84, 95))  # on its side
    if fallen is not None:  # it points away from the middle and a little to the front, where one sees it
        out = placed[fallen][2] - middle
        side = 1 if out[0] >= 0 else -1
        placed[fallen][2] = middle + (side * 13, -7)
        placed[fallen][3], placed[fallen][4] = (90 if side > 0 else -90) + random.uniform(-22, 22), 85.0

    def box(thing):
        at, half, high = feet(thing[0])
        axes = turned_by(thing[3])
        if thing[4] is not None and abs(thing[4]) > 80:  # it lies toward its -Y
            at, half = np.array((0, -high / 2)), np.array((max(half[0], 1), high / 2))
        return thing[2] + axes @ at, axes, half

    for _ in range(160):
        still = True
        for a in range(len(placed)):
            for b in range(a):
                push = overlap(box(placed[a]), box(placed[b]))
                if push is not None:
                    still = False
                    placed[a][2] = placed[a][2] - push * 0.5
                    placed[b][2] = placed[b][2] + push * 0.5
        if still:
            break
    middle = np.mean([thing[2] for thing in placed], 0) - (0, 2)
    for thing in placed:
        thing[2] = thing[2] - middle
    return placed, box


def kit(things, number, seed):
    """One arrangement of a group as the lists of small things in wrecks.json have it, as it stands there after a fight: everything
    sank in and tips to some side, and the wind drove sand against each large thing."""
    listed, meter, random = [], wrecks.METER[0][0], np.random.default_rng(1000 + seed * 10 + number)
    placed, box = arranged(things, number, random)

    def add(piece, paint, x, y, z, turned, more=Matrix(), size=(1, 1, 1)):
        frame = Matrix.Translation((x * meter, y * meter, z * meter)) @ Matrix.Rotation(math.radians(turned), 4, "Z") @ more
        # The two sizes of the ground come first in the game's own order: x, height, y.
        scale = {} if size == (1, 1, 1) else {"scale": [round(float(size[k]), 3) for k in (0, 2, 1)]}
        listed.append(game({"piece": piece, "at": wrecks.frame(frame), "paint": paint, **scale}))

    for thing in placed:
        piece, paint, (x, y), turned, lean = thing
        _, sank, side, front = next(line for line in WORN if piece.startswith(line[0]))
        _, half, high = feet(piece)
        tips = [float(random.uniform(*much) * random.choice((-1, 1))) for much in (side, front)]
        lies = lean is not None and abs(lean) > 30
        if lean is not None:
            tips = [lean if lies else math.copysign(max(abs(lean), side[0]), lean), 0 if lies else tips[1]]
        if "crushed" in piece or "torn" in piece or "down" in piece:
            tips = [tips[0] * 0.4, tips[1] * 0.4]
        # What tips lifts one edge out of the ground, so it goes that much deeper.
        deep = random.uniform(*sank) + (0 if lies else 0.55 * sum(math.sin(abs(math.radians(t))) * h for t, h in zip(tips, half[::-1])))
        if lies:
            deep = -half[1] * 0.55
        if high < 3.2:  # a car would vanish in the earth of the yard, so it stands on it
            deep -= 0.9 * (1 - min(1.0, math.hypot(x, y) / 30) ** 3)
        more = Matrix.Rotation(math.radians(tips[0]), 4, "X") @ Matrix.Rotation(math.radians(tips[1]), 4, "Y")
        add(piece, paint, x, y, -deep, turned, more)
        at, axes, reach_ = box(thing)
        if lies:  # its head and its middle sank into sand
            for share, long in ((0.92, 8), (0.35, 10)):
                spot = np.array((x, y)) - axes[:, 1] * high * share
                size = (long / 12, long / 9, random.uniform(1.7, 2.3) / 12)
                add("sand_tail", "ochre", *spot, -0.2, turned + random.uniform(-20, 20), size=size)
            continue
        if max(reach_) < 2.6 or high < 2.4:
            continue
        # The long side that one sees from the lift for two of three things, or the other one. Large things have some at an end, too.
        long_ = 0 if reach_[0] >= reach_[1] else 1
        sides = [(1 - long_, 1 if axes[1, 1 - long_] < 0 else -1)]
        if random.random() < 0.33:
            sides = [(sides[0][0], -sides[0][1])]
        if max(reach_) > 5:
            sides.append((long_, float(random.choice((-1, 1)))))
        for axis, way in sides:
            out = axes[:, axis] * way
            long = 2 * reach_[1 - axis] * random.uniform(0.95, 1.3) + 2.5
            # A tower has open feet, where the wind leaves less.
            tall = float(np.clip(high * random.uniform(0.24, 0.34), 2.1, 2.7 if piece in wrecks.FALLS else 4.8))
            tall = min(tall, long * 0.32)
            # It isn't in the middle of the side, but goes around one of its corners.
            spot = at + out * reach_[axis] * 0.96 + axes[:, 1 - axis] * reach_[1 - axis] * random.uniform(-0.4, 0.4)
            faces = math.degrees(math.atan2(out[1], out[0])) + 90 + random.uniform(-7, 7)
            size = (long / 12, tall * random.uniform(2.7, 3.4) / 8.4, tall / 12)
            add("sand_drift" if long > 7 else "sand_tail", "ochre", *spot, -0.15, faces, size=size)
    return listed


def yards(land, spots):
    """The trampled ground with broken slabs under each group of small things. It lies as steep as the ground does there, and its earth
    is a darker shade of what lies around it."""
    across, along = np.meshgrid(AXIS, AXIS)
    found, taken = [], []
    for index, spot in enumerate(spots):
        x, y = spot["at"][0] / wrecks.GROW, -spot["at"][2] / wrecks.GROW
        window = np.s_[
            max(int((y - 30 + RADIUS) / CELL), 0) : int((y + 30 + RADIUS) / CELL) + 2,
            max(int((x - 30 + RADIUS) / CELL), 0) : int((x + 30 + RADIUS) / CELL) + 2,
        ]
        near = np.hypot(across[window] - x, along[window] - y) < 27
        flat = np.c_[across[window][near] - x, along[window][near] - y, np.ones(near.sum())]
        (a, b, middle), *_ = np.linalg.lstsq(flat, land.height[window][near], rcond=None)
        up = Vector((0, 0, 1)).rotation_difference(Vector((-a, -b, 1)).normalized()).to_matrix().to_4x4()
        kind = max(range(1, KINDS + 1), key=lambda k: min((math.dist((x, y), at) for at, own in taken if own == k), default=9e9 - k))
        taken.append(((x, y), kind))
        turned = Matrix.Rotation(math.atan2(spot["at"][5], spot["at"][3]) + (index % 2) * math.pi, 4, "Z")
        found.append(
            game(
                {
                    "piece": f"GroupYard{kind}",
                    "at": wrecks.frame(Matrix.Translation((x, y, float(middle))) @ up @ turned),
                    "ground": {"material": "Ground", "color": YARD},
                }
            )
        )
    return found


def kits_of(groups, seed):
    """Every arrangement of each group of a wreck."""
    return {
        f"{group}{number}": kit(things, number, seed * 10 + index)
        for index, (group, things) in enumerate(groups.items())
        for number in range(1, KINDS + 1)
    }


def trails(land, path):
    """Adds the ways to the places to a wrecks.json that has its places already."""
    with open(path) as file:
        listed = json.load(file)
    fixed = [place for place in listed["fixed"] if not place["piece"].startswith("GroupYard")]
    listed["trails"] = put_trails(land, fixed, land.faces)
    listed["fixed"] = fixed + yards(land, listed["trails"]["spots"])
    with open(path, "w") as file:
        json.dump(listed, file, separators=(",", ":"))


def game(place):
    """A place in studs of the game."""
    return {**place, "at": [round(v * wrecks.GROW, 3) for v in place["at"][:3]] + place["at"][3:]}


def standing(land, fixed):
    """The solid boxes of each piece that always stands in the arena, where it is on the map, and the height of its ground."""
    made = {wreck.name: wreck.solid for wreck in (make() for make in wrecks.FIXED.values())}
    flip = np.array([(1, 0, 0), (0, 0, 1), (0, -1, 0)])  # wrecks.frame turned y north into z south
    for place in fixed:
        if made.get(place["piece"]):
            x, height, z, *turn = place["at"]
            rows = flip.T @ np.array(turn).reshape(3, 3) @ flip
            at = Matrix.Translation((x / wrecks.GROW, -z / wrecks.GROW, height / wrecks.GROW)) @ Matrix(rows.tolist()).to_4x4()
            yield [{**box, "frame": at @ box["frame"]} for box in made[place["piece"]]]


def ground_of(land):
    return lambda x, y: ndimage.map_coordinates(land.height, [(y + RADIUS) / CELL, (x + RADIUS) / CELL], order=1, mode="nearest")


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
    lines = put_robots(places)
    walls += put_cover(places, lines)
    put_rocks(places, [tuple(box[:, :2].mean(0)) for box in giant] + walls, lines)
    # What keeps the ground from being empty, and how wide it is.
    seen = [(*box[:, :2].mean(0), 30) for box in giant] + [(x, y, 60) for x, y in walls] + [(x, y, 290) for x, y, _ in land.sites]
    seen += [(x, y, 80) for x, y in land.pads] + [(*place["at"][:1], -place["at"][2], 40) for place in places.fixed]
    for index, (x, y, z, turned, size, kind) in enumerate(put_stones(land, seen)):
        places.add(f"Rubble{kind}", Matrix.Translation((x, y, z)) @ turned, scale=[round(size, 3)] * 3)
        if index % 4 == 0:
            # Small enough to walk over: the biggest mechs got stuck on one twice as large (Studio, 2026-12-26).
            way, radius = index * 2.4, 4 + index % 7 / 2
            px, py = x + 26 * math.cos(way), y + 26 * math.sin(way)
            frame = Matrix.Translation((px, py, land.at(px, py) + radius * 0.3)) @ Matrix.Rotation(way, 4, "Z")
            places.add(
                f"Boulder{index // 4 % 6 + 1}",
                frame,
                scale=[round(radius / 50, 3), round(radius / 62, 3), round(radius / 54, 3)],
            )
    put_debris(places)
    turns = look(land, [game(place) for place in places.fixed])
    kind = painted(land, turns)
    put_tracks(places, turns, kind)
    put_road_stones(places, turns, kind)
    put_plants(places, turns, kind, patches=420)
    put_fallen(places)
    put_cliffs(places)
    with open(path) as file:
        listed = json.load(file)
    fixed, listed["prints"] = prints_of([game(place) for place in places.fixed])
    listed["fixed"] = fixed + list(stadium.places())
    # Under each piece on its own: none of them stands under another.
    listed["fillers"] = [
        wrecks.filler(block) for solid in standing(land, listed["fixed"]) for block in low_gaps.fillers(solid, ground_of(land))
    ]
    listed["trails"] = put_trails(land, listed["fixed"], turns if land.faces is None else land.faces)
    listed["fixed"] += yards(land, listed["trails"]["spots"])
    print(len(listed["fillers"]), "blocks close the gaps that a small mech could get stuck in")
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
    if part == 0:
        with open(path) as file:
            listed = json.load(file)
        blocks = [
            {
                "shape": "Block",
                "size": [block["size"][i] / wrecks.GROW for i in (0, 2, 1)],
                "frame": Matrix.Translation([v / wrecks.GROW for v in (block["at"][0], -block["at"][2], block["at"][1])]),
            }
            for block in listed["fillers"]
        ]
        where = np.array([block["frame"].translation[:] for block in blocks])
        stuck = 0
        for solid in standing(land, listed["fixed"]):
            spots = np.array([box["frame"].translation[:] for box in solid])
            near = ((where > spots.min(0) - 250) & (where < spots.max(0) + 250)).all(1)
            stuck += low_gaps.left(solid + [blocks[i] for i in np.flatnonzero(near)], ground_of(land))
        if stuck:
            sys.exit(f"a small mech gets stuck under something in {stuck} places")
    pieces = {make().name: make for name, make in wrecks.FIXED.items() if name[:4] != "road"}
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
        elif "set" in place:
            rows = np.array(turn).reshape(3, 3)
            flip = np.array([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
            frame = Matrix.Translation((x, y, height)) @ Matrix((flip.T @ rows @ flip).tolist()).to_4x4()
            wide, high_, deep = place["scale"]
            solid = wrecks.solids(place["piece"], frame, (wide, deep, high_))
            circles += land.circles(corners(solid))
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
            print("site", site + 1, name, turns, "lifts", lifts, "gap", round(gaps[site]), "way", round(longer(closed), 2))
    random = np.random.default_rng(part)
    fewest, farthest = len(land.pads), 0
    for _ in range(12):
        closed = base
        for site, name in enumerate(random.permutation(list(made))[: len(land.sites)]):
            closed = land.with_circles(site_circles(land, site, made[name], int(random.integers(4))), closed)
        fewest, farthest = min(fewest, reach(land, closed)[0]), max(farthest, longer(closed))
    print("bad mixes:", bad, "- in 12 matches at least", fewest, "lifts and at most", round(farthest, 2), "times the way")


def main(task, *paths):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if task == "giant":
        np.save(paths[0], boxes(wrecks.fallen_giant(), GIANT))
    elif task == "fixed":
        fix(Land(paths[0]), paths[1])
    elif task == "faces":
        faces(Land(paths[0]), paths[1], paths[0])
    elif task == "trails":
        trails(Land(paths[0]), paths[1])
    elif task == "check":
        check(Land(paths[0]), paths[1], int(paths[2]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
