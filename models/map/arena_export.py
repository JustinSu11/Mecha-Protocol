"""Packs the land of an arena into Luau modules that arena_ground.luau writes into Studio's terrain.

    python3 arena_export.py <land.npz> <out folder> [<looks.json> or -] [<wrecks.json>]

The land is designed on a map of 6,400 studs and stands in the game GROW times as large, so a cell of the map is
CELL * GROW studs wide there. Heights in the modules are in studs of the game. arena_land.py writes the land:

    h       the height at each corner of a cell, 1,601 by 1,601, row by row from the south
    slope   how steep the ground is there, in degrees
    roads   points along the middle of all roads: x, y, the number of the road, and 1 if it is a narrow side road
    pads    x and y of the middle of each lift place
    sites   x, y and height of each wreck site, and optionally how far it is turned, in degrees to the left
    faces   which way the mech on each lift looks, in degrees to the left from the east (optional, arena_places.py)
    blown   optional: what the wind left against the lifts, DUST or ROAD
    yards   optional: trodden ground: x, y, turn in radians to the left, and how far it reaches left, front, right and back of there
    second  optional: 1 where the map has a second ground of its own, such as ice, salt or a bed of lava

looks.json gives a map its own colors, and the height and color of its pools. arenas/pack.py writes it. Without it the ground
looks like the first arena's. From wrecks.json come the footprints, which arena_places.py puts down: they are part of the ground.
"""

import base64
import json
import pathlib
import re
import sys

import numpy as np
import zstandard
from scipy import ndimage, sparse
from scipy.sparse import csgraph
from scipy.spatial import ConvexHull, cKDTree

import lavender

CELL, RADIUS = 4, 3200
GROW = 2.5
# Heights are stored in whole eighths of a stud.
UNIT = 8
# arena_ground.luau writes no ground above its SKY, and this stays a little under it.
HIGHEST = 1780
# The ground stays this low at the edge and may rise this much for each stud further in.
EDGE_TOP, EDGE_RISE = 380, 1.5
# What the ground is made of, in the order that arena_ground.luau lists it.
DUST, PATCH, ROAD, RUT, ROCK = range(5)
# A second ground such as ice. 5 and 6 are the darker and the lighter layer of the rock, which arena_ground.luau adds.
SECOND = 7
# The loosest sand, and gravel at the feet of the cliffs.
CRUST, GRAVEL = 8, 9
# Two steps darker than a road, for the shade at the foot of large things.
SHADE, DARKEST = 11, 12
# What a road is made of in the shade, on the maps with their own colors, and in footprints on all of them.
PRINT = 13
# Rock among the pieces of cliff wall (`put_cliffs` in arena_places.py): one dark kind without layers. A CALM_TOP is pale where it's flat.
DARK, CALM, CALM_TOP = 5, 14, 15
# How far from the middle of a piece that is, how wide a ledge has to be to stay sand, so that a mech of 100 studs can stand on it, and
# how far it lies over the ground below it at least. In studs of the map.
AMONG, LEDGE, OVER = 96, 40, 10
# How much darker than open sand each kind of ground is.
# The painted shade is lighter than Roblox's own, because near the camera that one lies on top of it.
DARKNESS = {CRUST: 0.12, DUST: 0, PATCH: 0.07, RUT: 0.14, ROAD: 0.22, GRAVEL: 0.06, SHADE: 0.2, DARKEST: 0.36}
# A map without colors of its own has four other grounds in wide areas between its sand, or from the air it is one even orange: cracked
# red earth, dark gravel, a pale salt pan and dry grass. They take the places of kinds that such a map doesn't need: the band along
# the roads is of the same gravel, and what drives there leaves no paler tracks.
EARTH, STONY, PAN, STEPPE = CRUST, PATCH, RUT, SECOND
# The material and the color of three of them. All others are as arena_ground.luau lists them. Next to the open sand they have to
# differ in hue more than in brightness: the salt is only 12% brighter, because Roblox shows it at three quarters of white.
WIDE_LOOKS = {STONY: ("Ground", (106, 91, 72)), PAN: ("Salt", (139, 122, 98)), STEPPE: ("Grass", (125, 101, 63))}
# About how wide an area is, in studs of the map: 1,500 to 2,500 studs of the game. Between any two of them lies sand, this wide as a
# share of that. Smaller patches of other colors look like camouflage.
AREA, BETWEEN = 720, 0.2
# A place has a ground of its own this far around its middle, 1.3 times as far as its things stand, in studs of the map.
TRODDEN = 377
# How much of the open ground is overgrown at the feet of rocks, along the roads and around the lifts. put_plants (arena_places.py)
# puts its plants there. From afar a plant is too thin to see, and only the ground below it shows.
OVERGROWN = 0.055
# Where the painted shadows point to the sun, as east, north and up: the sun at 9.6 o'clock and latitude 0. All skies have theirs
# on this side and about as high (Skies.luau), so one painted shadow fits them all. Far away Roblox casts none.
SUN = (0.539, 0.399, 0.742)
# How far a shadow is followed, in studs of the game: as far as that of a rock as high as HIGHEST reaches. It ended at 420 before, so
# from the air the largest rocks, 900 studs over the ground, had the shadows of small ones.
SHADOW = 1610
# How soft the edge of a shadow is, in cells of the map, and how wide the dark line along the foot of a large thing is.
SOFT_EDGE, CONTACT = 1.4, 1.0
# How much of the sun is gone where the edge of a shadow begins, and where its core does. The edge is a little over one cell wide. With
# the core at 0.88 it was two, and a shadow less than 44 studs of the game wide, such as a steel wall's, was all pale edge.
EDGE, CORE = 0.35, 0.7
# Roblox draws its own shadows this far around the camera, measured in Studio on 2026-12-26. At the start of a match the camera is
# this far behind the middle of a lift. In studs of the map.
OWN_SHADOWS, BEHIND = 490 / GROW, 200 / GROW
# Rock that rises more than this for each stud, 56 degrees, throws a dark line along its foot.
STRAIGHT = 1.5
# From loose sand to the middle of a road: how much each kind of ground was driven on at least, from 0 to 1.
WORN = ((CRUST, 0), (DUST, 0.2), (PATCH, 0.43), (RUT, 0.6), (ROAD, 0.78))
# Half of a road's painted width, and how far a lane is from its middle. What drives left two ruts in each lane, this far from the
# middle of the lane. A side road has one lane.
MAIN, SIDE = (92, 46), (44, 0)
# Half of a main route, in studs of the map: 120 studs of the game wide. Only these few are dark, so the eye has lines to follow from
# the air: the longest road, and from the middle of the arena one way to each side of it. TRACK is half of the way to a wreck.
# A route that ends in the open gets thinner over the last ENDS studs of the map, 170 in the game.
ROUTE, TRACK, ENDS = 24, 12, 68
RUT_AT, RUT_WIDE = 10, 3.4
# How deep the ruts are, and how high the earth beside them and beside the road is at most.
DEEP, LIP, BANK = 2.2, 0.8, 3.2
# A road fades into the sand over this many studs on both sides, so it doesn't end in a hard line.
SHOULDER = 70
# Half of a lift, how wide the worn ground around it is, and half of the way from it to the road.
LIFT, RING, SPUR = 72, 12, 10
# Around that lies the sand that the wind left against the lift, at least this far out and in tongues much further. The drifts of
# LiftFrame (wrecks.py) lie on it: on the brown earth of a road they look cut out.
DRIFT = 40
# How round the corners of a yard are.
CORNER = 16
# How a border between two grounds is torn up: noise of three sizes in studs of the map, and how many cells each pushes it.
TORN = ((44, 2.4), (18, 1.8), (8, 1.3))
# A script holds at most 200,000 characters.
CHUNK = 190_000


def middles(corners):
    """The map has a height at each corner of a cell. Terrain wants one for each cell, so take the middle."""
    return (corners[:-1, :-1] + corners[1:, :-1] + corners[:-1, 1:] + corners[1:, 1:]) / 4


def noise(shape, size, seed):
    """Soft noise around 0 with a spread of about 1, with blobs of `size` studs."""
    field = np.random.default_rng(seed).standard_normal(shape)
    field = ndimage.gaussian_filter(field, size / CELL / 2, mode="wrap")
    return field / field.std()


def without_specks(mask, smallest):
    """Takes out patches of fewer cells than `smallest`, and fills holes of that size."""
    for value in (True, False):
        labels, _ = ndimage.label(mask == value)
        small = np.bincount(labels.ravel()) < smallest
        small[0] = False
        mask = np.where(small[labels], not value, mask)
    return mask


def roads_on(east, north, shape, roads):
    """The main and then the side roads, as they lie on the points `east` and `north`: how far each point is from the middle of
    its road, half of the road's width there, how far it is from the middle of the nearest rut, and how clear that rut is from 0
    to 1. `shape` is that of the cells, for the noise."""

    def soft_noise(size, seed):
        return np.pad(noise(shape, size, seed), ((0, east.shape[0] - shape[0]), (0, east.shape[1] - shape[1])), "edge")

    def nearest(points):
        far, which = cKDTree(points).query(np.c_[east.ravel(), north.ravel()], workers=-1)
        return far.reshape(east.shape), which.reshape(east.shape)

    # The edge of a road wanders a little in long bends. Short ones look like torn paper from the height of a cockpit.
    bends = soft_noise(110, 1) * 5 + soft_noise(34, 2) * 1.2
    soft = soft_noise(110, 6) * 4
    # A rut is clear for 100 to 300 studs of the game, and then lost under dust.
    clear = np.clip(0.8 + soft_noise(80, 31) * 0.75, 0, 1)
    # A track gets thinner and stops before the road does, or it ends in a hook.
    numbers = roads[:, 2]
    ends = np.concatenate([roads[numbers == n][[0, -1], :2] for n in np.unique(numbers)])
    thin = np.clip((nearest(ends)[0] - 130) / 160, 0, 1)
    for is_side, (half, track) in ((0, MAIN), (1, SIDE)):
        mine = roads[roads[:, 3] == is_side]
        if not len(mine):
            continue
        away, which = nearest(mine[:, :2])
        # A road isn't as wide everywhere, and the sand took back the middle of every fourth narrow one.
        half = half * np.clip(0.94 + soft_noise(380, 15) * 0.13, 0.7, 1.12)
        # One that ends in the open gets thinner and is lost in the sand.
        left = np.ones(len(mine))
        for n in np.unique(mine[:, 2]):
            line = mine[:, 2] == n
            points = mine[line, :2]
            gone_by = np.r_[0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
            for end, far in ((points[0], gone_by), (points[-1], gone_by[-1] - gone_by)):
                if np.hypot(*(roads[numbers != n, :2] - end).T).min() > 90:
                    left[line] = np.minimum(left[line], np.clip(far / 240, 0, 1) ** 0.7)
        half = half * np.clip(left[which] + soft_noise(50, 17) * 0.12 * (left[which] < 1), 0, 1)
        if is_side:
            gone = np.zeros(len(mine))
            for n in np.unique(mine[:, 2])[1::4]:
                line = mine[:, 2] == n
                gone[line] = np.sin(np.linspace(0, np.pi, line.sum())) ** 0.5
            half = half * (1 - np.clip(gone[which] * 1.5 + soft_noise(90, 16) * 0.35, 0, 1) * (gone[which] > 0))
        rut = np.abs(np.abs(away - track + soft * (track > 0)) - RUT_AT)
        yield away + bends, half, rut, clear * thin


def rutted(height, roads, pads, sites):
    """The land with what drives on its roads: ruts up to 6 studs of the game deep with a lip of earth on both sides, and earth
    that was pushed to the sides of the road, with gaps in it. `height` is that of the corners. The ground under wrecks and under
    lifts with the slabs around them stays level, or there is a dark gap below a slab."""
    axis = np.arange(len(height)) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    shape = (len(height) - 1, len(height) - 1)
    broken = np.clip(0.45 + noise(shape, 64, 44) * 0.8 + noise(shape, 14, 45) * 0.25, 0, 1.4)
    broken = np.pad(broken, ((0, 1), (0, 1)), "edge")
    ruts, banks, inside = np.zeros_like(height), np.zeros_like(height), np.zeros(height.shape, bool)
    for away, half, rut, clear in roads_on(east, north, shape, roads):
        clear = clear * np.clip((half - away) / 8, 0, 1)
        lip = LIP * np.exp(-(((rut - 2.2 * RUT_WIDE) / RUT_WIDE) ** 2))
        cut = clear * (lip - DEEP * np.exp(-((rut / RUT_WIDE) ** 2)))
        ruts = np.where(np.abs(cut) > np.abs(ruts), cut, ruts)
        banks = np.maximum(banks, BANK * broken * np.exp(-(((away - half - 6) / 8) ** 2)) * np.clip((half - 14) / 12, 0, 1))
        inside |= away < half - 6
    added = ruts + np.where(inside, 0, banks)
    for x, y in pads:
        added *= np.clip((np.maximum(np.abs(east - x), np.abs(north - y)) - LIFT - 30) / 20, 0, 1)
    for x, y, *_ in sites:
        added *= np.clip((np.hypot(east - x, north - y) - 270) / 24, 0, 1)
    return height + added * (np.hypot(east, north) < RADIUS - 60)


def routes(roads, lifts=()):
    """Points every few studs along the main routes, and how wide the route is there, from 0 to 1. They run on the roads, joined where two
    roads meet, so none has a gap: the longest road, and four ways from the middle of the arena that together pass as many lifts as
    they can. Where one ends in the open, it gets thinner, or it is a blob in the middle of nowhere."""
    points = roads[:, :2]
    tree = cKDTree(points)
    same = roads[1:, 2] == roads[:-1, 2]
    links = [(i, i + 1) for i in np.flatnonzero(same)]
    links += [(i, j) for i, j in tree.query_pairs(30) if roads[i, 2] != roads[j, 2]]
    a, b = np.array(links).T
    long = np.hypot(*(points[a] - points[b]).T) + 0.01
    graph = sparse.csr_matrix((long, (a, b)), (len(points),) * 2)
    # On a map with a short way of its own around the landmark, the others start from the road that is closest to it.
    _, parts = csgraph.connected_components(graph, directed=False)
    joined = np.flatnonzero(parts == np.bincount(parts).argmax())
    middle = joined[np.hypot(*points[joined].T).argmin()]
    _, before = csgraph.dijkstra(graph, directed=False, indices=middle, return_predecessors=True)
    numbers, counts = np.unique(roads[:, 2], return_counts=True)
    ring = np.flatnonzero(roads[:, 2] == numbers[counts.argmax()])
    used = {(i, i + 1) for i in ring[:-1]}
    pads = np.array([lift[:2] for lift in lifts]).reshape(-1, 2)

    # Which points lie within 800 studs of the game of each lift.
    near = np.hypot(*(points[None] - pads[:, None]).T).T < 800 / GROW

    def passed(steps):
        """Which lifts have these ways near them."""
        return near[:, sorted({i for step in steps for i in step})].any(1)

    def way_to(here):
        steps = set()
        while before[here] >= 0:
            steps.add((here, before[here]))
            here = before[here]
        return steps

    ways = [way_to(end) for end in np.flatnonzero(before >= 0)[::8]]
    for _ in range(4):
        # Where no way passes another lift, the one that opens up the most new road counts.
        used |= max(ways, key=lambda way: (passed(used | way).sum(), len(way - used)))
    used = {(min(step), max(step)) for step in used}
    # The ends of the whole net, but not those at a lift, and how far each point is from the nearest one along the routes.
    count = np.bincount(np.array(list(used)).ravel(), minlength=len(points))
    ends = [i for i in np.flatnonzero(count == 1) if not len(pads) or np.hypot(*(pads - points[i]).T).min() > LIFT + ROUTE + RING]
    wide = np.ones(len(points))
    if ends:
        a, b = np.array(sorted(used)).T
        net = sparse.csr_matrix((np.hypot(*(points[a] - points[b]).T) + 0.01, (a, b)), (len(points),) * 2)
        wide = np.clip(csgraph.dijkstra(net, directed=False, indices=ends, min_only=True) / ENDS, 0, 1)
    share = np.linspace(0, 1, 12)[:, None]
    line = np.c_[points, wide]
    return np.concatenate([line[i] + share * (line[j] - line[i]) for i, j in sorted(used)])


def footprints(shape, listed, hung=None):
    """How high what stands on each cell reaches above the ground there, in studs of the game: the solid boxes of the fixed pieces
    and the large rocks. `listed` is wrecks.json. What hangs far over the ground has no foot: it goes into `hung`, two maps with
    the height of its underside and of its top, so it casts its shadow with the gap below it."""
    models = {model["name"]: model for model in listed["models"]}
    height = listed["ground"]
    tall = np.zeros(shape, np.float32)
    wide = CELL * GROW
    east = (np.arange(shape[0]) + 0.5) * wide - RADIUS * GROW
    for place in listed["fixed"]:
        model = models.get(place["piece"])
        if model is None:
            continue
        x, y, z = place["at"][:3]
        turn = np.array(place["at"][3:12]).reshape(3, 3)
        boxes = []
        for box in model["solid"]:
            half = np.array(box["size"]) / 2
            own = np.array(box["at"][3:12]).reshape(3, 3)
            corners = np.array([(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) * half
            boxes.append((corners @ own.T + box["at"][:3]) @ turn.T + (x, y, z))
        # A boulder has no solid box: its size says how far it reaches.
        if not boxes and model["group"] == "rock" and place.get("scale", [0])[0] >= 0.16:
            far = 50 * place["scale"][0] * GROW * 0.8
            ring = np.linspace(0, 2 * np.pi, 9)[:-1]
            boxes.append(np.c_[x + far * np.cos(ring), np.full(8, y + far), z + far * np.sin(ring)])
        for corners in boxes:
            # Roblox's Z runs south, and the rows of the map run north.
            spots = np.c_[corners[:, 0], -corners[:, 2]]
            middle = np.clip(((spots.mean(0) + RADIUS * GROW) / wide).astype(int), 0, shape[0] - 1)
            floor = height[middle[1], middle[0]]
            high = corners[:, 1].max() - floor
            hangs = corners[:, 1].min() - floor > 120
            if high < 14 or (hangs and hung is None):
                continue
            hull = spots[ConvexHull(spots).vertices]
            low, top = (np.clip(((v + RADIUS * GROW) / wide).astype(int), 0, shape[0] - 1) for v in (hull.min(0), hull.max(0)))
            columns, rows = np.meshgrid(east[low[0] : top[0] + 1], east[low[1] : top[1] + 1])
            equations = ConvexHull(hull).equations
            inside = (np.c_[columns.ravel(), rows.ravel()] @ equations[:, :2].T + equations[:, 2] <= wide / 2).all(1)
            cut = (slice(low[1], top[1] + 1), slice(low[0], top[0] + 1))
            inside = inside.reshape(tall[cut].shape)
            if hangs:
                under, over = hung
                under[cut] = np.where(inside, np.minimum(under[cut], corners[:, 1].min()), under[cut])
                over[cut] = np.where(inside, np.maximum(over[cut], corners[:, 1].max()), over[cut])
            else:
                tall[cut] = np.maximum(tall[cut], inside * high)
    return tall


def cast(ground, tall, hung=None):
    """Which cells the sun doesn't reach: each looks toward it for something higher than the ray. `ground` and `tall` are in
    studs of the game, and `hung` is what floats over the ground (footprints)."""
    wide = CELL * GROW
    east, north, up = SUN
    level = np.hypot(east, north)
    east, north, rise = east / level, north / level, up / level
    far = int(SHADOW / wide)
    rows, columns = ground.shape
    under, over = hung if hung is not None else (np.full(ground.shape, np.inf), np.full(ground.shape, -np.inf))
    top, under, over = (np.pad(v, far, mode="edge") for v in (ground + tall, under, over))
    dark = np.zeros(ground.shape, bool)
    for k in range(1, far + 1):
        # Rows run north, so the sun in the north is in a later row.
        row, column = far + round(k * north), far + round(k * east)
        ray = ground + k * wide * rise
        there = (slice(row, row + rows), slice(column, column + columns))
        dark |= (top[there] > ray + 5) | ((under[there] < ray + wide * rise) & (over[there] > ray))
    return dark


def shade(height, rock, tall=None, hung=None):
    """Which kind of shade each cell has, or 0: the shadows that cliffs and large things cast, with a soft edge, and a dark line
    along their foot on all sides. `height` is that of the map."""
    ground = grown(height)
    tall = np.zeros(height.shape) if tall is None else tall
    soft = ndimage.gaussian_filter(cast(ground, tall, hung).astype(float), SOFT_EDGE)
    soft += noise(height.shape, 30, 53) * 0.04
    kind = np.zeros(height.shape, np.uint8)
    kind[soft > EDGE] = SHADE
    kind[soft > CORE] = DARKEST
    kind[foot_line(height, rock, tall)] = DARKEST
    return kind


def foot_line(height, rock, tall):
    """The dark line along the foot of cliffs and large things."""
    # A cliff has its line only below it, not on its top, and only where it stands up straight. Along a slope of rock that runs out
    # into the sand it was a dark smudge that nothing explained.
    below = (ndimage.maximum_filter(height, 41) - height) * GROW > 30
    straight = np.hypot(*np.gradient(ndimage.gaussian_filter(height, 1), CELL)) > STRAIGHT
    line = np.zeros(height.shape, bool)
    for source, where in ((rock & ndimage.maximum_filter(straight, 3), below), (tall >= 40, True)):
        if source.any():
            line |= (ndimage.distance_transform_edt(~source) <= CONTACT) & ~source & where
    return line


def torn(kind, height, roads, keep):
    """Roblox draws a hard edge between two materials, and a smooth one looks cut out with scissors. So each cell takes the ground
    of a cell a little way off, pushed by noise of several sizes: the edge breaks into tongues and grains over 25 to 50 studs of
    the game. They are drawn out downhill, or along the road where the land is flat, as water and wheels leave them. Rock stays
    as it is, and nothing crosses into or out of `keep`."""
    shape = kind.shape
    rows, columns = np.indices(shape, np.float32)
    north, east = np.gradient(ndimage.gaussian_filter(height, 4))
    steep = np.hypot(east, north)
    along = np.concatenate([np.gradient(roads[roads[:, 2] == n, :2], axis=0) for n in np.unique(roads[:, 2])])
    along /= np.maximum(np.hypot(*along.T), 1e-6)[:, None]
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    cells = np.c_[np.tile(axis, shape[0]), np.repeat(axis, shape[1])]
    near = cKDTree(roads[:, :2]).query(cells, workers=-1)[1].reshape(shape)
    slopes = steep > 0.7
    flow_east = np.where(slopes, east / np.maximum(steep, 1e-6), along[near, 0]).astype(np.float32)
    flow_north = np.where(slopes, north / np.maximum(steep, 1e-6), along[near, 1]).astype(np.float32)
    # The finest grains come in clumps, or they look like static.
    clumps = np.clip(0.7 + noise(shape, 70, 91), 0, 1.7)
    push = []
    for seed in (92, 95):
        tongues, mid, fine = (noise(shape, size, seed + i).astype(np.float32) * far for i, (size, far) in enumerate(TORN))
        drawn = sum(
            ndimage.map_coordinates(tongues + mid, (rows + k * flow_north, columns + k * flow_east), order=1, mode="nearest")
            for k in (-2, 0, 2)
        )
        push.append(drawn / 3 + fine * clumps)
    from_row = np.clip(np.rint(rows + push[0]).astype(int), 0, shape[0] - 1)
    from_column = np.clip(np.rint(columns + push[1]).astype(int), 0, shape[1] - 1)
    taken = kind[from_row, from_column]
    moves = ~keep & ~keep[from_row, from_column] & (kind != ROCK) & (taken != ROCK)
    return np.where(moves, taken, kind)


def paint(
    height,
    slope,
    roads,
    second=None,
    earth=None,
    lifts=(),
    shore=None,
    blown=DUST,
    yards=(),
    stains=None,
    meadow=False,
    sites=(),
    listed=None,
    own=False,
    closed=False,
    craters=(),
):
    """What each cell of the ground is made of. `earth` is where something pushed loose earth together, and `lifts` are the
    places of the lifts with the way each of them looks, in degrees. `shore` is the bank of a lake, and `blown` what the wind left
    against the lifts: sand, or the earth of the roads. In `yards` people walked and drove all day.
    A `meadow` stands in rows (lavender.py). A map with its `own` colors has roads that aren't just darker ground, ruts on its side
    roads, ragged borders and the shell `craters` (x, y and radius). The border of a `closed` second ground, such as water, stays
    whole."""
    shape = height.shape
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    cells = np.c_[east.ravel(), north.ravel()]

    def nearest(points):
        """How far each cell is from the points, and which one is the nearest."""
        far, which = cKDTree(points).query(cells, workers=-1)
        return far.reshape(shape), which.reshape(shape)

    # Rock starts where a mech slows down. It reaches a cell further than the steep ground, so no sand hangs over an
    # edge. A low ledge stays sand: a thin line of rock in it looks like a crack.
    relief = ndimage.maximum_filter(height, 25) - ndimage.minimum_filter(height, 25)
    rough = noise(shape, 26, 1) * 5 + noise(shape, 11, 2) * 3
    steep = (ndimage.maximum_filter(slope, 3) + rough * 0.6 > 36) & (relief > 44)
    rock = without_specks(ndimage.binary_closing(steep, iterations=2), 110)
    # How much the ground was driven on, from 0 for loose sand to 1 for the middle of a road. It only changes slowly, and each step
    # of WORN has nearly the color of the next, so no border shows. Roblox draws a hard edge between two materials: patches of
    # other colors on open sand looked like camouflage in the first pictures from the game.
    fine = noise(shape, 26, 12) * 0.035 + noise(shape, 9, 19) * 0.03
    hollow = np.clip((ndimage.gaussian_filter(height, 40) - height) / 14, -1, 1)
    worn = 0.3 + noise(shape, 420, 3) * 0.05 + noise(shape, 110, 4) * 0.065 - hollow * 0.09
    coarse, wheels = np.zeros(shape, bool), np.zeros(shape, bool)
    for number, (away, half, rut, clear) in enumerate(roads_on(east, north, shape, roads)):
        if number == 1:  # the side roads
            wheels = (rut < 3.6) & (clear > 0.4) & (away < half) & (half > 20)
        # A narrow road is never as dark as a wide one, and one that ends in the open fades into the sand. Only the ruts are as
        # dark as it gets, so one sees where machines drove.
        middle = 0.09 * np.clip(half / MAIN[0], 0, 1) ** 0.4 + noise(shape, 130, 32) * 0.05
        middle = middle + 0.2 * clear * np.clip(1.6 - rut / RUT_WIDE, 0, 1)
        worn = np.maximum(worn, 0.3 + middle * np.clip(1 - (away - half) / SHOULDER, 0, 1) ** 1.5)
        # What the wheels threw out lies beside it in patches.
        coarse |= (away > half) & (away < half + 26) & (half > 20) & (noise(shape, 40, 33) > 1.1)
    # The wind left sand against a lift, or the earth of the roads. What drives onto it wore the ground around it down, and a way of
    # its own leads from one of its sides to the road.
    # Its edge is torn, or the lifts are a field of equal squares from the air.
    rough = noise(shape, 40, 41) * 6 + noise(shape, 14, 42) * 3.5
    tongue = np.maximum(noise(shape, 110, 43) * 34 + 6, 0) + noise(shape, 26, 44) * 3
    for x, y, turned in lifts:
        a = np.radians(turned)
        u, v = (east - x) * np.cos(a) + (north - y) * np.sin(a), (north - y) * np.cos(a) - (east - x) * np.sin(a)
        round_ = np.hypot(np.maximum(np.abs(u) - LIFT, 0), np.maximum(np.abs(v) - LIFT, 0))
        drift = np.clip(1 - (round_ - tongue - DRIFT) / SHOULDER, 0, 1)
        worn += ((0.3 if blown == DUST else 0.96) - worn) * drift
        beside = np.maximum(np.abs(u), np.abs(v)) - LIFT - RING + rough
        far = np.hypot(roads[:, 0] - x, roads[:, 1] - y)
        if far.min() > LIFT + 20:
            goal = roads[far.argmin(), :2] - (x, y)
            sides = [np.array((np.cos(a + k * np.pi / 2), np.sin(a + k * np.pi / 2))) for k in range(4)]
            side = max(sides, key=lambda s: s @ goal)
            bend = side * (LIFT + far.min()) * 0.55  # it leaves the lift straight and turns to the road
            share = np.linspace(0, 1, 80)[:, None]
            way = 2 * share * (1 - share) * bend + share**2 * goal
            beside = np.minimum(beside, nearest(way + (x, y))[0] + rough - SPUR)
        worn = np.maximum(worn, 0.3 + 0.57 * np.clip(1 - beside / (SHOULDER / 2), 0, 1) ** 1.5)
    # A track leads from each wreck site to the nearest road.
    for x, y, *_ in sites:
        goal = roads[np.hypot(roads[:, 0] - x, roads[:, 1] - y).argmin(), :2]
        share = np.linspace(0, 1, 120)[:, None]
        way = (x, y) + share * (goal - (x, y))
        far = nearest(way)[0] + noise(shape, 40, 41) * 3 - TRACK
        worn = np.maximum(worn, 0.3 + 0.57 * np.clip(1 - far / (SHOULDER / 3), 0, 1))
    rough = noise(shape, 30, 61) * 4 + noise(shape, 12, 62) * 1.6
    for x, y, turned, left, front, right, back in yards:
        u = (east - x) * np.cos(turned) + (north - y) * np.sin(turned)
        v = (north - y) * np.cos(turned) - (east - x) * np.sin(turned)
        # Its corners are round, and its rim runs out in patches.
        aside = np.abs(u - (left + right) / 2) - (right - left) / 2 + CORNER
        along = np.abs(v - (front + back) / 2) - (back - front) / 2 + CORNER
        out = np.hypot(np.maximum(aside, 0), np.maximum(along, 0)) + np.minimum(np.maximum(aside, along), 0) - CORNER
        worn = np.maximum(worn, 0.3 + 0.38 * np.clip(1 - (out + rough) / (SHOULDER / 2), 0, 1) ** 1.5)
    kind = np.zeros(shape, np.uint8)
    for ground, least in WORN:
        kind[worn + fine >= (least or -9)] = ground
    if not own:  # the first arena has no loosest sand: its kind is the red earth
        kind[kind == CRUST] = DUST
    # What a map spilled on its own ground. Roads stay as they are.
    if stains is not None:
        spilled = (stains > 0) & (kind != ROAD)
        kind[spilled] = stains[spilled]
    # What fell off a cliff lies at its foot, further out in some places than in others.
    below = height < ndimage.maximum_filter(height, 41) - 20
    # Only a narrow band, 10 to 15 studs of the game: a wide one looked like clouds of orange and yellow where the sand climbs to
    # the rock. The stones that lie there are meshes (put_rubble in arena_places.py).
    fell = ndimage.distance_transform_edt(~rock) * CELL < 5 + noise(shape, 22, 14) * 1.5
    kind[without_specks(fell & below, 30)] = GRAVEL
    kind[without_specks(coarse, 8) & (worn < 0.75)] = GRAVEL
    if shore is not None:
        kind[shore] = GRAVEL
    if second is not None:
        kind[second] = SECOND
    if earth is not None:
        rock &= ~(earth & (slope < 40))
        # Only the top of a bank is fresh earth. Below, the sand of the ground slid over it again.
        low = ndimage.minimum_filter(height, 27)
        share = (height - low) / np.maximum(ndimage.maximum_filter(height, 27) - low, 8)
        kind[earth & (share + noise(shape, 34, 15) * 0.16 + noise(shape, 12, 19) * 0.1 > 0.68)] = GRAVEL
    # Gravel ends in a strip of small patches, 15 to 30 studs of the game wide, or its border is a stepped line.
    gravel = kind == GRAVEL
    mixed = ndimage.gaussian_filter((gravel | rock).astype(float), 1.1) + noise(shape, 7, 55) * 0.22 > 0.5
    strip = ndimage.binary_dilation(gravel, iterations=2)
    kind[gravel & ~mixed] = DUST
    kind[mixed & strip & ~rock] = GRAVEL
    ways = routes(roads, lifts)
    away, which = nearest(ways[:, :2])
    away += noise(shape, 110, 1) * 4 + noise(shape, 26, 12) * 1.5
    half = ROUTE * ways[which, 2]
    if not own:
        kind[(kind == RUT) | (kind == SECOND)] = ROAD
        # The gravel beside a road lies in heaps with gaps: as one band it was a gray line around every road and lift.
        kind[(kind == PATCH) & (noise(shape, 18, 73) + noise(shape, 7, 74) * 0.6 < 0.25)] = DUST
        second_ground(kind, rock, hollow, roads, sites)
        overgrow(kind, rock, height, np.minimum(away - half, nearest(roads[:, :2])[0] - MAIN[1]), lifts)
        # Its edge is torn: tongues and islands of what lies beside it, 20 to 50 studs of the game wide.
        away += noise(shape, 14, 71) * 3.5 + noise(shape, 7, 72) * 2.5
    # A main route of a map without colors of its own is as dark as a road, or nobody sees it from the air.
    kind[away < half] = RUT if own else ROAD
    if second is not None:
        kind[second] = SECOND
    hung = np.full(shape, np.inf), np.full(shape, -np.inf)
    tall = footprints(shape, {**listed, "ground": grown(height)}, hung) if listed else np.zeros(shape)
    dark = shade(height, rock, tall, hung)
    # Around the camera on a lift the game's own shadows fall, and with dark painted ones below them a pilot saw a dark patch with a
    # hard edge where the game's end. With none at all, the giant's hand and the steel walls beside the lifts stood on bright sand for
    # everyone else. So there the painted ones are light, and only the line along the foot is as dark as anywhere.
    foot = foot_line(height, rock, tall)
    for x, y, turned in lifts:
        a = np.radians(turned)
        away = np.hypot(east - x + BEHIND * np.cos(a), north - y + BEHIND * np.sin(a))
        near = (away + noise(shape, 40, 41) * 6 < OWN_SHADOWS) & (dark > 0) & ~foot
        # On the ground of the other maps, some of it dark, even the light shade was nearly black under Roblox's own.
        dark[near & ((dark == DARKEST) | own)] = 0 if own else SHADE
    if second is not None:
        dark[second] = 0
    if own:
        # A road of another color than its ground stays that road in the shade.
        dark[(dark > 0) & ((kind == ROAD) | (kind == RUT))] = PRINT
    else:
        # The light shade is lighter than a road, so a road stays as it is in it.
        dark[(dark == SHADE) & (kind == ROAD)] = 0
    kind[dark > 0] = dark[dark > 0]
    kind[rock] = ROCK
    if own:
        # The ground of a town is trodden two steps darker, with a ragged edge. Only as worn earth, nobody saw it in Roblox.
        for x, y, turned, left, front, right, back in yards:
            u = (east - x) * np.cos(turned) + (north - y) * np.sin(turned)
            v = (north - y) * np.cos(turned) - (east - x) * np.sin(turned)
            u, v = (2 * u - left - right) / (right - left), (2 * v - front - back) / (back - front)
            trodden = u**4 + v**4 + rough / 14 < 1
            kind[trodden & (kind != ROCK) & (True if second is None else ~second)] = SHADE
    if own:
        # A lift stands level on one ground.
        keep = np.zeros(shape, bool) if second is None or not closed else second.copy()
        for x, y, turned in lifts:
            a = np.radians(turned)
            u, v = (east - x) * np.cos(a) + (north - y) * np.sin(a), (north - y) * np.cos(a) - (east - x) * np.sin(a)
            keep |= np.maximum(np.abs(u), np.abs(v)) < LIFT + 30
        kind = torn(kind, height, roads, keep)
        kind[wheels & ~keep & (kind != ROCK) & (True if second is None else ~second)] = PRINT
        if meadow:  # after the ragged borders, which would break up the rows
            kind = lavender.sow(kind, slope, yards, noise, DUST, CRUST, PATCH, ROCK)
        ragged = noise(shape, 14, 97) * 3.5 + noise(shape, 7, 98) * 1.5
        for x, y, radius in craters:  # burnt black in the middle, a dark bowl, and rays of what the shell threw out
            far = np.hypot(east - x, north - y) + ragged
            rays = np.sin(np.arctan2(north - y, east - x) * 9 + x) > 0.4
            thrown = (kind != ROCK) & ~keep
            kind[thrown & (far < radius * (1.25 + 0.6 * rays))] = PATCH
            kind[thrown & (far < radius)] = PRINT
            kind[thrown & (far < radius * 0.55)] = DARKEST
    return kind


def second_ground(kind, rock, hollow, roads, sites):
    """Puts four other grounds over the open sand, in areas so wide that one sees them from the air: red earth, dark gravel, a pale salt
    pan and dry grass, with sand between them. Each place has the one around it that is the rarest there, so one sees from afar where
    it is."""
    shape = kind.shape
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    open_ = ~rock & np.isin(kind, (DUST, PATCH)) & (np.hypot(east, north) < RADIUS)
    # Dunes are loose sand, and salt stays where water stood. The small waves make a strip of islands along each border, 60 to 120 studs
    # of the game wide: a clean line looks cut out.
    torn = lambda seed: noise(shape, 22, seed) * 0.05 + noise(shape, 9, seed + 1) * 0.045
    first = noise(shape, AREA, 131) + torn(103)
    second = noise(shape, AREA, 132) + hollow * 0.15 + torn(105)
    deep = np.minimum(np.abs(first), np.abs(second)) - BETWEEN
    areas = {(True, True): PAN, (True, False): STEPPE, (False, True): STONY, (False, False): EARTH}
    area = np.full(shape, DUST, np.uint8)
    for (right, up), ground in areas.items():
        area[(deep > 0) & ((first > 0) == right) & ((second > 0) == up)] = ground
    # Gravel is between sand and earth in color, so it lies on both sides of that border.
    area[(np.abs(deep + noise(shape, 12, 104) * 0.05) < 0.05) & (first < 0)] = GRAVEL
    for x, y, *_ in sites:
        far = np.hypot(east - x, north - y)
        around = area[(far > TRODDEN) & (far < TRODDEN * 1.6) & open_]
        rare = min((EARTH, STONY, PAN), key=lambda ground: (around == ground).sum())
        # Its edge runs in bays and tongues, or from the air every place lies on a coin.
        far += noise(shape, 170, 112) * 55 + noise(shape, 60, 107) * 26 + noise(shape, 24, 108) * 10 + noise(shape, 9, 109) * 5
        area[far < TRODDEN] = rare
    # Stones lie in it here and there, or a large area of one color looks like a spill of paint.
    stones = without_specks(noise(shape, 34, 110) + noise(shape, 10, 111) * 0.5 > 1.6, 6)
    area[stones & (area == EARTH)] = GRAVEL
    area[stones & (area == PAN)] = DUST
    # The band along a road is gravel in any area but the salt.
    laid = open_ & ((kind == DUST) | (area == PAN))
    kind[laid] = area[laid]


def overgrow(kind, rock, height, road, lifts):
    """Puts dry grass where water would stay or nobody drives: at the feet of rocks, along the roads and around the lifts, in strips
    and patches 50 to 200 studs of the game wide. `road` is how far each cell is from the edge of the nearest road."""
    shape = kind.shape
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    level = ndimage.maximum_filter(height, 5) - ndimage.minimum_filter(height, 5) < 6
    open_ = level & ~rock & np.isin(kind, (DUST, EARTH, STONY, GRAVEL)) & (np.hypot(east, north) < RADIUS - 100)
    # How good a spot is, best at the foot of a rock, then beside a road, then around a lift.
    foot = ndimage.distance_transform_edt(~rock) * CELL
    good = np.clip(1 - np.abs(foot - 14) / 26, 0, 1) * 1.5
    good = np.maximum(good, np.clip(1 - np.abs(road - 14) / 18, 0, 1) * 1.15)
    for x, y, *_ in lifts:
        far = np.maximum(np.abs(east - x), np.abs(north - y))
        good = np.maximum(good, np.clip(1 - np.abs(far - 136) / 26, 0, 1) * 1.35)
        open_ &= far > 104
    good = good + noise(shape, 44, 112) * 0.55 + noise(shape, 12, 113) * 0.28 + noise(shape, 7, 114) * 0.12
    least = np.quantile(good[open_], 1 - OVERGROWN)
    kind[without_specks(good > least, 8) & open_] = STEPPE


def calm(kind, height, rock, fixed):
    """The walls that hold pieces of cliff, without their orange and pale layers and without sand on ledges that are too narrow for a
    mech. Roblox blends those into the dark rock beside them, and between two sharp blocks they glowed like clouds."""
    walls = [place for place in fixed if place.get("set") and not place.get("cover")]
    if not walls:
        return kind
    far = np.ones(kind.shape, bool)
    spots = np.array([(-place["at"][2], place["at"][0]) for place in walls]) / GROW
    rows, columns = ((spots.T + RADIUS) / CELL).astype(int).clip(0, len(kind) - 1)
    far[rows, columns] = False
    # Its border wanders, or the layers of the wall beside it end in a straight line.
    among = ndimage.distance_transform_edt(far) * CELL < AMONG + noise(kind.shape, 60, 121) * 8
    # Where a circle as wide as a mech has room, and all that such circles cover.
    half = LEDGE / 2 / CELL
    room = ndimage.distance_transform_edt(~rock) > half
    wide = ndimage.distance_transform_edt(~room) <= half
    # A corner of the open ground is narrow too, but nothing lies below it.
    below = height - ndimage.minimum_filter(height, int(LEDGE * 1.5 / CELL)) > OVER
    kind = kind.copy()
    kind[among & rock] = CALM
    kind[among & rock & ndimage.binary_dilation(wide, iterations=3)] = CALM_TOP
    kind[among & ~rock & ~wide & below] = DARK
    return kind


def grown(z):
    """A height of the map in studs of the game. The floor at 1 stays where it is."""
    return 1 + (z - 1) * GROW


def packed(height, kind):
    """The heights as the difference to the cell before, and the materials, as text."""
    step = np.diff(np.round(height * UNIT).astype(np.int32).ravel(), prepend=0)
    assert np.abs(step).max() < 32768
    zigzag = ((step << 1) ^ (step >> 31)).astype(np.uint16)
    raw = np.concatenate([(zigzag & 255).astype(np.uint8), (zigzag >> 8).astype(np.uint8), kind.ravel()])
    return base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw.tobytes())).decode()


def vectors(places):
    """Places as Luau. Roblox's Z runs south."""
    return ",\n".join(f"\t\tVector3.new({x * GROW:.0f}, {y:.2f}, {-z * GROW:.0f})" for x, z, y in places)


def first_kinds():
    """The material and color of each kind of ground on a map without colors of its own: those of arena_ground.luau, and WIDE_LOOKS."""
    text = pathlib.Path(__file__).with_name("arena_ground.luau").read_text()
    found = re.findall(r"^\t\{ material = Enum\.Material\.(\w+), color = Color3\.fromRGB\((\d+), (\d+), (\d+)\) \},$", text, re.MULTILINE)
    assert len(found) == 11, f"arena_ground.luau lists {len(found)} kinds of ground"
    kinds = [(name, tuple(map(int, rgb))) for name, *rgb in found]
    return [WIDE_LOOKS.get(index, look) for index, look in enumerate(kinds)]


def colors(looks):
    """What makes the map its own, as Luau: its id, the material and color of each kind of ground, and its pools."""
    color = lambda rgb: f"Color3.fromRGB({rgb[0]}, {rgb[1]}, {rgb[2]})"
    listed = lambda kinds: "".join(f"\t\t{{ material = Enum.Material.{name}, color = {color(rgb)} }},\n" for name, rgb in kinds)
    if not looks or looks == "-":
        return f"\tkinds = {{\n{listed(first_kinds())}\t}},\n"
    looks = json.loads(pathlib.Path(looks).read_text())
    pool = looks.get("pool")
    return f'\tid = "{looks["id"]}",\n' + f"\tkinds = {{\n{listed(looks['kinds'])}\t}},\n" + (pools(pool, color) if pool else "")


def pools(pool, color):
    """The pools of a map as Luau: one height for all of them, or tiles of their own, each with x, y, z, how wide and deep
    it is and whether it has the second color. A map can list more tones than two: each a color, a material and whether its
    tiles are round, and then each tile names its tone and how far it is turned. Each of its `geysers` is x, y, z and how wide its mouth is.
    Roblox's Z runs south."""
    text = f"height = {grown(pool['height']):g}, color = {color(pool['color'])}, material = Enum.Material.{pool['material']}"
    if "tiles" in pool:
        tiles = [
            f"\t\t\t{{ {x * GROW:g}, {grown(level):.2f}, {-y * GROW:g}, {wide * GROW:g}, {deep * GROW:g}, "
            + ", ".join(f"{v:g}" for v in (tone, *turned))
            + " },\n"
            for x, y, wide, deep, level, tone, *turned in pool["tiles"]
        ]
        text += f", hot = {color(pool['hot'])},"
        if "tones" in pool:
            tones = [
                f"{{ color = {color(rgb)}, material = Enum.Material.{name}, round = {str(round_).lower()} }}"
                for rgb, name, round_ in pool["tones"]
            ]
            text += f"\n\t\ttones = {{ {', '.join(tones)} }},"
        text += f"\n\t\ttiles = {{\n{''.join(tiles)}\t\t}},"
    if "geysers" in pool:
        mouths = (f"{{ {x * GROW:g}, {grown(level):.2f}, {-y * GROW:g}, {wide * GROW:g} }}" for x, y, level, wide in pool["geysers"])
        text += f"\n\t\tgeysers = {{ {', '.join(mouths)} }},"
    return f"\tpool = {{ {text} }},\n"


def main(source, folder, looks=None, listed=None):
    land = np.load(source)
    height, slope = middles(land["h"]), middles(land["slope"])
    side = height.shape[0]
    axis = (np.arange(side) + 0.5) * CELL - RADIUS
    inward = np.maximum(RADIUS - np.hypot(axis[None, :], axis[:, None]), 0)
    second = middles(land["second"].astype(float)) >= 0.5 if "second" in land else None
    earth = land["earth"][:-1, :-1] if "earth" in land else None
    lifts = np.c_[land["pads"], land["faces"]] if "faces" in land else ()
    shore = land["shore"] if "shore" in land else None
    blown = land["blown"] if "blown" in land else DUST
    yards = land["yards"] if "yards" in land else ()
    stains = land["stains"] if "stains" in land else None
    listed = json.loads(pathlib.Path(listed).read_text()) if listed else None
    own = looks not in (None, "-")
    # Water, acid, lava and ice keep a whole edge. Salt and meadows don't.
    closed = own and json.loads(pathlib.Path(looks).read_text())["kinds"][SECOND][0] in ("Pavement", "Ice", "Glacier")
    kind = paint(
        height,
        slope,
        land["roads"],
        second,
        earth=earth,
        lifts=lifts,
        shore=shore,
        blown=blown,
        yards=yards,
        stains=stains,
        meadow="meadow" in land,
        sites=land["sites"],
        listed=listed,
        own=own,
        closed=closed,
        craters=land["craters"] if "craters" in land else (),
    )
    kind = calm(kind, height, kind == ROCK, listed["fixed"]) if listed else kind
    pool = json.loads(pathlib.Path(looks).read_text()).get("pool") if own else None
    if pool and "tiles" not in pool:  # the floor's color above the water showed as dark teeth along the far shore
        kind[(kind == SECOND) & (height > pool["height"] - 0.2)] = GRAVEL
    height = np.minimum(grown(height), EDGE_TOP + EDGE_RISE * inward * GROW)
    assert height.max() < HIGHEST, f"a rock is {height.max():.0f} studs high"

    out = pathlib.Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    text = packed(height, kind)
    parts = [text[i : i + CHUNK] for i in range(0, len(text), CHUNK)]
    for i, part in enumerate(parts, 1):
        (out / f"Data{i}.luau").write_text(f'return "{part}"\n')
    cell = lambda v: int((v + RADIUS) / CELL)
    lifts = [(x, y, height[cell(y), cell(x)]) for x, y in land["pads"]]
    sites = [(x, y, grown(z)) for x, y, z in land["sites"][:, :3]]
    turns = ", ".join(f"{v:g}" for v in land["sites"][:, 3:].ravel())
    faces = ", ".join(f"{v:g}" for v in land["faces"]) if "faces" in land else None
    prints = listed.get("prints", []) if listed else []
    prints = "".join(f"\t\t{{ {x:.0f}, {z:.0f}, {turned:.2f} }},\n" for x, z, turned in prints)
    (out / "Map.luau").write_text(
        f"return {{\n\tside = {side},\n\tstep = {CELL * GROW:g},\n\tparts = {len(parts)},\n\tunit = {UNIT},\n"
        f"\tlifts = {{\n{vectors(lifts)},\n\t}},\n\tsites = {{\n{vectors(sites)},\n\t}},\n"
        + (f"\tturns = {{ {turns} }},\n" if turns else "")
        + (f"\tfaces = {{ {faces} }},\n" if faces else "")
        + (f"\tprints = {{\n{prints}\t}},\n" if prints else "")
        + f"{colors(looks)}}}\n"
    )
    print(f"{len(parts)} modules, {len(text)} characters, heights {height.min():.0f} to {height.max():.0f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
