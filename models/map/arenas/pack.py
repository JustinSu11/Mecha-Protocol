"""Hands a map's ground to arena_export.py: python3 pack.py <map>

Reads what land.py and dress.py wrote. Fills the open ground (open_ground.py), and writes <map>/land.npz and <map>/looks.json, then
the modules for Studio into <map>/studio/.
"""

import json
import sys
from importlib import import_module

import folders
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

import arena_export
import lava
import open_ground
from looks import (
    CAPPED,
    CRATER,
    CRUST,
    LEDGES,
    LEVEL,
    LOOKS,
    MEADOW,
    MEASURED,
    mixed,
    own_kinds,
    rgb,
    shaded,
    shown_as,
    usual,
)

# What the ground of each map is made of in Roblox: its main ground, and its second one.
MAIN = {"glacier": "Snow", "fairground": "LeafyGrass", "watch_hill": "LeafyGrass"}
# Under a pool lies only its floor. Salt lies on slopes, too, where Roblox draws Pavement as hard cubes.
SECOND = {"salt": "Snow", "ice": "Glacier"} | dict.fromkeys(("water", "lava", "acid"), "Pavement")
# How bright the ground in the shade of large things is, and that in ruts and footprints, compared to the same ground beside it.
SHADE, PRESSED = (0.8, 0.66), 0.74
# Ash is nearly black already, so its shade and its footprints are only a little darker.
ASH_SHADE, ASH_PRESSED = (0.92, 0.84), 0.85


def cracked(ice, pads):
    """The ice without its cracks and snowdrifts, where the snow of the ground shows. Plain ice looks like plastic from far away.
    Around each lift lies snow, or half of the first view is one flat blue."""
    axis = np.linspace(-3200, 3200, len(ice))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(ice.shape, size, seed)
    spots = np.c_[(x + noise(90, 31) * 22).ravel(), (y + noise(90, 32) * 22).ravel()]
    lines = np.zeros(ice.shape, bool)
    # Between the plates of ice: long cracks that are wide, and short ones that come and go.
    for plate, wide, some in ((270, 7.5, -9), (110, 6, 0.55)):
        steps = np.arange(-3300, 3300, plate)
        middles = np.stack(np.meshgrid(steps, steps), -1).reshape(-1, 2)
        middles = middles + np.random.default_rng(plate).uniform(-0.45, 0.45, middles.shape) * plate
        near = cKDTree(middles).query(spots, k=2, workers=-1)[0].reshape(*ice.shape, 2)
        lines |= (near[..., 1] - near[..., 0] < wide) & (noise(240, plate) > some)
    # The snow lies ragged over the shore, and the wind drew it out across the lake in long streaks. A sheet of one color with a
    # smooth edge looks like a swimming pool.
    inside = ndimage.distance_transform_edt(ice) * (axis[1] - axis[0])
    # Few and soft shapes: small ragged ones came out of Roblox as saw teeth.
    ragged = inside > 16 + noise(130, 37) * 26 + noise(40, 38) * 6
    across = x * 0.42 + y * 0.91 + noise(460, 39) * 100 + noise(120, 40) * 26
    streaks = (np.sin(across / 26) + noise(70, 48) * 0.3 > 0.9) & (noise(260, 49) + noise(90, 50) * 0.4 > -0.05)
    drifts = noise(330, 33) + noise(80, 34) * 0.6 > 0.65
    near = np.zeros(ice.shape, bool)
    for px, py in pads:
        near |= np.hypot(x - px, y - py) < 230 + noise(90, 36) * 35
    return ice & ragged & ~lines & ~streaks & ~drifts & ~near


def drifted(salt):
    """The salt as a crust of plates, as on a dried lake: whole in the middle with thin ridges of sand between them, and toward
    its rim the gaps open and more and more plates are missing, so it thins out into the sand. A white sheet with one edge looks
    like paint (https://en.wikipedia.org/wiki/Salt_pan_(geology))."""
    axis = np.linspace(-3200, 3200, len(salt))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(salt.shape, size, seed)
    inside = ndimage.distance_transform_edt(salt) * (axis[1] - axis[0])
    share = np.clip((inside + noise(150, 41) * 40 + noise(45, 42) * 12 - 12) / 150, 0, 1)
    spots = np.c_[(x + noise(70, 43) * 12).ravel(), (y + noise(70, 44) * 12).ravel()]
    steps = np.arange(-3300, 3300, 58)
    middles = np.stack(np.meshgrid(steps, steps), -1).reshape(-1, 2)
    middles = middles + np.random.default_rng(45).uniform(-24, 24, middles.shape)
    near, which = cKDTree(middles).query(spots, k=2, workers=-1)
    near = near.reshape(*salt.shape, 2)
    there = np.random.default_rng(46).random(len(middles))[which[:, 0]].reshape(salt.shape) < share**0.8
    gap = near[..., 1] - near[..., 0]
    ridges = (gap < 3 + 15 * (1 - share)) & ((noise(240, 47) > -0.4) | (share < 0.8))
    return salt & there & ~ridges


def sea_floor(salt, pads, sites, height, slope):
    """What the sea left on the ground of Dry Dock, as kinds of ground for each cell: channels of damp sand that wind toward the
    arch, with bars of coral gravel on their banks, a pale rim around the salt, and old shorelines in ripples around that. Large
    soft shapes, so the sand isn't one flat pink."""
    cells = arena_export.middles(salt.astype(float)) >= 0.5
    axis = (np.arange(len(cells)) + 0.5) * arena_export.CELL - arena_export.RADIUS
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(cells.shape, size, seed)
    random = np.random.default_rng(71)
    points, widths = [], []

    def channel(start, end, narrow, wide):
        share = np.linspace(0, 1, 500)[:, None]
        way = start + (end - start) * share
        aside = np.array((start[1] - end[1], end[0] - start[0])) / np.hypot(*(end - start))
        wave = np.sin(share * random.uniform(9, 15) + random.uniform(0, 6)) * np.hypot(*(end - start)) * 0.055
        points.extend(way + aside * wave * np.sin(share * np.pi) ** 0.5)
        widths.extend(narrow + (wide - narrow) * share[:, 0])
        return way + aside * wave * np.sin(share * np.pi) ** 0.5

    for turn in (15, 80, 138, 205, 262, 322):
        a = np.radians(turn + random.uniform(-12, 12))
        start = np.array((np.cos(a), np.sin(a))) * 2650
        end = np.array((np.cos(a + 0.7), np.sin(a + 0.7))) * random.uniform(120, 320)
        line = channel(start, end, 16, 68)
        for share in (0.3, 0.62):  # creeks that join it
            joint = line[int(share * 499)]
            b = a + random.choice((-1, 1)) * random.uniform(0.3, 0.55)
            channel(np.array((np.cos(b), np.sin(b))) * np.hypot(*joint) * 1.35, joint, 8, 30)
    spots = np.c_[(x + noise(130, 72) * 26).ravel(), (y + noise(130, 73) * 26).ravel()]
    far, which = cKDTree(np.array(points)).query(spots, workers=-1)
    far = far.reshape(cells.shape)
    wide = np.array(widths)[which].reshape(cells.shape)
    grain = noise(34, 74) * 8 + noise(14, 75) * 5
    kind = np.zeros(cells.shape, np.uint8)
    off = ndimage.distance_transform_edt(~cells) * arena_export.CELL
    # Old shorelines follow the salt, thin and broken, in a few broad fields.
    lines = np.sin((off + noise(260, 76) * 45 + noise(70, 77) * 10) * 2 * np.pi / 120) > 0.72
    kind[lines & (off > 60) & (off < 700) & (noise(420, 78) > 0.1) & (noise(40, 79) > -1)] = arena_export.CRUST
    kind[off + grain * 2 < 44] = arena_export.CRUST
    kind[far + grain < wide] = arena_export.PATCH
    kind[(far + grain > wide) & (far + grain < wide + 30) & (noise(150, 80) > 0.8)] = arena_export.GRAVEL
    # Each place has a yard of the roads' earth under it, with a ragged rim, so it shows from the air and from far.
    for place in sites:
        kind[np.hypot(x - place[0], y - place[1]) + noise(90, 81) * 34 + noise(30, 82) * 12 < 200] = arena_export.RUT
    # Coarse red scree fans out below the cliffs, further in some places than in others, only where it is flat enough for
    # Roblox's cobbles.
    high, steep = arena_export.middles(height), arena_export.middles(slope)
    cliff = (steep > 36) & (ndimage.maximum_filter(high, 25) - ndimage.minimum_filter(high, 25) > 44)
    below = ndimage.distance_transform_edt(~cliff) * arena_export.CELL
    scree = (below < 26 + noise(90, 83) * 16 + noise(24, 84) * 9) & (steep < 22)
    kind[scree & (high < ndimage.maximum_filter(high, 41) - 20)] = arena_export.GRAVEL
    for place in pads:
        kind[np.hypot(x - place[0], y - place[1]) < arena_export.LIFT + 60] = 0
    kind[cells] = 0
    return kind


def lying(name, look, height, slope):
    """Where the second ground of a map lies: only as high as it reaches, so no hill is made of water."""
    kind = (LOOKS[name]["second"] or [None])[0]
    if not kind:
        return look
    if kind in ("water", "acid"):
        return ndimage.binary_dilation(look, iterations=8) & (height < LEVEL[name] + 1)
    if kind == "lava":
        axis = np.linspace(-3200, 3200, len(height))
        crater = np.hypot(axis[None, :], axis[:, None]) < CRATER
        return look & crater & (height < LEVEL[name] + 4)
    return look & (height < LEVEL[name] + 3) & (slope < 28)


def brimming(height, pool):
    """Acid either fills its bed or isn't there. A hollow that the surface hardly covers lay like a lime sticker on the ground,
    with a pale rim around it, so it is filled in. The others are dug out to one depth, or the glass over them has many colors."""
    level = LEVEL["slag_works"]
    wet = height < level - 0.3
    spots, count = ndimage.label(wet)
    shallow = np.zeros(count + 1, bool)
    shallow[1:] = ndimage.minimum(height, spots, range(1, count + 1)) > level - 2
    filled = ndimage.binary_dilation(shallow[spots], iterations=6) & (height < level + 1.2)
    height = np.where(filled, level + 1.2, height)
    wet = pool & (height < level - 0.3)
    return np.where(wet, np.minimum(height, level - 3), height), wet


def ochre(land):
    """Where ochre grass and lichen lie on the floors of The Crevasse's valleys: large soft drifts with ragged rims. Cells
    with 0 keep their ground, and the roads stay what they are (paint() in arena_export.py)."""
    height, slope = (arena_export.middles(land[key]) for key in ("h", "slope"))
    noise = lambda size, seed: arena_export.noise(height.shape, size, seed)
    value = noise(290, 91) + noise(90, 92) * 0.45 + noise(24, 93) * 0.22 + noise(9, 94) * 0.2
    floor = (height < 45) & (slope < 22)
    stains = np.where(floor & (value > 0.72), arena_export.PATCH, 0).astype(np.uint8)
    stains[floor & (value > 1.02)] = arena_export.CRUST
    return stains


def canals(height, wet, pads):
    """The acid of Slag Works as canals and lakes with a bank: round ends, a broken rim, a round bay around each lift, and no
    needle or sliver anywhere. What it no longer covers is filled to just over its level."""
    level, axis = LEVEL["slag_works"], np.linspace(-3200, 3200, len(height))
    disk = lambda r: np.hypot(*np.mgrid[-r : r + 1, -r : r + 1]) <= r
    noise = lambda size, seed: arena_export.noise(height.shape, size, seed)
    mask = ndimage.binary_opening(ndimage.binary_closing(wet, disk(3)), disk(13))
    ragged = np.clip(2.5 + noise(170, 91) * 3 + noise(50, 92) * 1.3, 0, 10)
    mask &= ndimage.distance_transform_edt(mask) > ragged
    wobble = noise(60, 93) * 9
    for x, y in pads:
        rows, columns = (np.flatnonzero(np.abs(axis - v) < 190) for v in (y, x))
        cut = np.ix_(rows, columns)
        mask[cut] &= np.hypot(axis[columns][None] - x, axis[rows][:, None] - y) > 152 + wobble[cut]
    mask = ndimage.binary_opening(mask, disk(7)) & (height < level + 1.5)
    spots, count = ndimage.label(mask)
    small = np.bincount(spots.ravel(), minlength=count + 1) < 700
    mask &= ~small[spots]
    bank = ndimage.binary_dilation(wet, iterations=6) & ~mask & (height < level + 1.2)
    height = np.where(bank, level + 1.2 + np.clip(noise(90, 94), 0, 2) * 0.6, height)
    return np.where(mask, np.minimum(height, level - 3), height), mask


# The acid glows through the gaps of its crust (pool_crust.py) and in a bright line along the shore, as on the approved picture. Both
# are Neon, which Roblox shows brighter than it's written.
ACID, RIM = [84, 110, 16], [96, 137, 27]
ACID_CRUST = {"color": [47, 92, 28], "clear": 0.06, "wide": 160}


def acid_tiles(land):
    """The acid as flat tiles: x, y, how wide and deep, the height, 1 for the bright line, and how far it is turned, in studs of
    the plan and degrees. The body is rectangles under the ground, as lava.tiles() makes them. The line is short turned pieces that
    lie half under the bank."""
    from skimage.measure import find_contours

    level = LEVEL["slag_works"]
    height = arena_export.middles(land["h"])
    second = arena_export.middles(land["second"].astype(float)) > 0.2
    wet = second & (height < level - 0.3)
    cell, radius = arena_export.CELL, arena_export.RADIUS
    side = (np.arange(len(height)) + 0.5) * cell - radius
    index = lambda v: int(np.clip((v + radius) / cell, 0, len(side) - 1))
    found = []
    for r0, r1, c0, c1 in lava.covered(wet, wet | (height >= level + 0.2)):
        x, y = (side[c0] + side[c1 - 1]) / 2, (side[r0] + side[r1 - 1]) / 2
        found.append([float(x), float(y), float((c1 - c0) * cell), float((r1 - r0) * cell), level, 0, 0.0])
    near, step = ndimage.binary_dilation(second, iterations=5), 22
    for line in find_contours(land["h"], level + 0.2):
        points = ndimage.uniform_filter1d(line[:, ::-1] * cell - radius, 7, axis=0, mode="nearest")
        along = np.r_[0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
        at = lambda s: np.array([np.interp(s, along, points[:, 0]), np.interp(s, along, points[:, 1])])
        for start in np.arange(0, along[-1], step) if along[-1] >= 40 else ():
            first, last = at(start), at(min(start + step, along[-1]))
            (x, y), (east, north) = (first + last) / 2, last - first
            if near[index(y), index(x)] and np.hypot(east, north) > 3:
                # It swells and shrinks, so the line isn't ruled. Tiles that overlap lie a hair apart, or they fight for one plane.
                # Mostly crust, with broken fringes of exposed acid. A continuous 10–45 stud
                # rim made square green teeth at the bends in the town view.
                exposure = np.sin(start / 47 + x / 90) + 0.75 * np.sin(start / 19 + y / 60)
                if exposure < -0.55:
                    continue
                wide = 1.2 + 2 * (exposure + 0.55) / 2.3
                high = level + 0.06 + len(found) % 4 * 0.008
                turned = round(float(np.degrees(np.arctan2(north, east))), 1)
                found.append([float(x), float(y), float(np.hypot(east, north)) + 0.6, float(wide), high, 1, turned])
    print(len(found), "tiles of acid,", sum(tile[5] for tile in found), "of them along the shore")
    return found


def cliffs_of(height):
    """Where the land is a cliff, as arena_export.paint() finds it."""
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(height, open_ground.CELL))))
    relief = ndimage.maximum_filter(height, 25) - ndimage.minimum_filter(height, 25)
    return (ndimage.maximum_filter(slope, 3) > 36) & (relief > 44)


def clear_of(land, points, shape, noise, pads, sites, yards):
    """The cells that are further than these from every lift, wreck's place and stop of the show."""
    clear = np.ones(shape, bool)
    for places, far in ((land["pads"], pads), (land["sites"][:, :2], sites), (land["yards"][:, :2], yards)):
        if len(places):
            near = cKDTree(places).query(points, workers=-1)[0].reshape(shape)
            clear &= near > far + noise(50, 86) * 22
    return clear


def meadows(land):
    """Where the grass of the chalk hills grows long and dark with clover: in the hollows and on the slopes that face away from the
    sun, never on the crowns, a road, a cliff's foot, a lift, a wreck's place or the trodden ground of a stop."""
    height = land["h"]
    axis = np.linspace(-3200, 3200, len(height))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(height.shape, size, seed)
    hollow = np.clip((ndimage.gaussian_filter(height, 40) - height) / 10, -1, 1)
    north, east = np.gradient(ndimage.gaussian_filter(height, 10), open_ground.CELL)
    shady = np.clip((east * arena_export.SUN[0] + north * arena_export.SUN[1]) / 0.1, -1, 1)
    dark = noise(230, 81) * 0.55 + noise(80, 82) * 0.3 + noise(24, 83) * 0.15 + hollow * 1.1 + shady * 0.9 > 0.6
    points = np.c_[x.ravel(), y.ravel()]
    off = cKDTree(land["roads"][:, :2]).query(points, workers=-1)[0].reshape(height.shape)
    dark &= off > 60 + noise(60, 84) * 15 + noise(20, 85) * 8
    dark &= ndimage.distance_transform_edt(~cliffs_of(height)) * open_ground.CELL > 40 + noise(30, 87) * 12
    return dark & clear_of(land, points, height.shape, noise, 160, 300, 110)


def drifts(land, worn):
    """The other grounds of the chalk hills, as kinds of ground for each cell: grass dried to straw around rocks and beside the
    ways, bare earth and gravel at the foot of the cliffs and along the edges of the ways, and a torn ring around the fallen giant.
    Every rim is frayed, since Roblox draws a hard border between two kinds of ground."""
    height = land["h"]
    axis = np.linspace(-3200, 3200, len(height))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(height.shape, size, seed)
    frayed = noise(22, 93) * 7 + noise(9, 94) * 5
    foot = ndimage.distance_transform_edt(~cliffs_of(height)) * open_ground.CELL + frayed
    edge = ndimage.distance_transform_edt(~worn) * open_ground.CELL + frayed
    out = np.zeros(height.shape, np.uint8)
    out[(foot < 58 + noise(120, 91) * 30) | ((edge < 36 + noise(90, 92) * 26) & (noise(170, 89) > -0.3))] = (
        arena_export.CRUST
    )
    out[(foot < 24 + noise(70, 95) * 12) | (edge < 10 + noise(60, 96) * 9)] = arena_export.PATCH
    # Where the giant came down (its middle, on the map), the turf is torn open.
    far = np.hypot(x + 10, y - 5) + noise(70, 97) * 22 + noise(16, 98) * 8
    out[(far > 185) & (far < 245)] = arena_export.CRUST
    out[(far > 198) & (far < 228) & (noise(60, 99) > -0.5)] = arena_export.ROAD
    points = np.c_[x.ravel(), y.ravel()]
    out[~clear_of(land, points, height.shape, noise, 120, 0, 0)] = 0
    return out[:-1, :-1]


def ways(land):
    """Where the turf of the chalk hills is worn down to the pale earth: along every road, under each village, and on a track
    from each village to the nearest road. So a pilot reads from a lift where the ways go. The edges are ragged."""
    axis = np.linspace(-3200, 3200, len(land["h"]))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(x.shape, size, seed)
    ragged = noise(60, 101) * 4 + noise(18, 102) * 2.5
    points = np.c_[x.ravel(), y.ravel()]
    roads = land["roads"]
    off, which = cKDTree(roads[:, :2]).query(points, workers=-1)
    off, which = off.reshape(x.shape), which.reshape(x.shape)
    worn = off + ragged < np.where(roads[which, 3] > 0, 13, 19)
    tracks = []
    for at_x, at_y, turned, left, front, right, back in land["yards"]:
        c, s = np.cos(turned), np.sin(turned)
        u, v = (x - at_x) * c + (y - at_y) * s, (y - at_y) * c - (x - at_x) * s
        u, v = (u - (left + right) / 2) / ((right - left) * 0.44), (v - (front + back) / 2) / ((back - front) * 0.44)
        worn |= u**4 + v**4 + noise(30, 103) * 0.22 + noise(10, 104) * 0.12 < 1
        goal = roads[np.hypot(roads[:, 0] - at_x, roads[:, 1] - at_y).argmin(), :2]
        if np.hypot(*(goal - (at_x, at_y))) < 600:
            share = np.linspace(0, 1, 90)[:, None]
            bend = np.array((at_y - goal[1], goal[0] - at_x)) * 0.12
            tracks.append((at_x, at_y) + share * (goal - (at_x, at_y)) + np.sin(share * np.pi) * bend)
    if tracks:
        worn |= cKDTree(np.concatenate(tracks)).query(points, workers=-1)[0].reshape(x.shape) + ragged < 10
    if len(land["pads"]):
        worn &= cKDTree(land["pads"]).query(points, workers=-1)[0].reshape(x.shape) > 125
    return worn


def hedgerows(land, put, trees):
    """Dense hedgerows and copses as in the bocage of Normandy (https://en.wikipedia.org/wiki/Bocage): rows of small round trees of
    unlike heights along the feet of cliffs and beside the ways, with bushes and long grass under them and here and there a dead
    tree. Trees are not solid."""
    random = np.random.default_rng(52)
    height = land["h"]
    axis = np.linspace(-3200, 3200, len(height))
    cell = lambda v: int(np.clip(round((v + 3200) / (axis[1] - axis[0])), 0, len(axis) - 1))
    foot = ndimage.distance_transform_edt(~cliffs_of(height)) * open_ground.CELL
    north, east = np.gradient(ndimage.gaussian_filter(foot, 4))
    roads = cKDTree(land["roads"][:, :2])
    keep = [(land["pads"], 210), (land["sites"][:, :2], 330), (land["yards"][:, :2], 130)]

    def fits(x, y):
        if np.hypot(x, y) > 2950 or land["slope"][cell(y), cell(x)] > 22 or roads.query((x, y))[0] < 34:
            return False
        return all(np.hypot(*(places - (x, y)).T).min() > far for places, far in keep if len(places))

    def row(at, way_at, long):
        way = None
        for step in range(long):
            turn_ = way_at(at, way)
            if turn_ is None:
                return
            way = turn_
            at = at + way * random.uniform(13, 18)
            if not fits(*at):
                return
            x, y = at + random.uniform(-4, 4, 2)
            which = 3 if random.random() < 0.05 else int(random.choice((0, 1, 2, 4, 5)))
            put(f"Tree:green:{which}", x, y, open_ground.GROWN["green"] * random.uniform(0.5, 1.15), "tree", 1.5)
            for _ in range(int(random.integers(0, 3))):
                u, v = (x, y) + random.uniform(-11, 11, 2)
                piece = ("Brush1", "Brush2", "Meadow1")[int(random.integers(3))]
                put(piece, u, v, random.uniform(2.4, 3.8), "open", 0.6)

    def along_foot(at, way):
        slope = np.array((east[cell(at[1]), cell(at[0])], north[cell(at[1]), cell(at[0])]))
        length = np.linalg.norm(slope)
        if length < 0.05:
            return None
        slope /= length
        level = np.array((-slope[1], slope[0]))
        if way is not None and level @ way < 0:
            level = -level
        # Back to its line, 26 studs out from the cliff.
        level = level + slope * np.clip((26 - foot[cell(at[1]), cell(at[0])]) / 20, -0.8, 0.8)
        return level / np.linalg.norm(level)

    def straight(at, way):
        if way is None:
            a = random.uniform(0, 6.28)
            way = np.array((np.cos(a), np.sin(a)))
        way = way + random.uniform(-0.12, 0.12, 2)
        return way / np.linalg.norm(way)

    starts = []
    rows_, columns = np.nonzero((foot > 20) & (foot < 34))
    for index in random.permutation(len(rows_)):
        spot = np.array((axis[columns[index]], axis[rows_[index]]))
        if len(starts) == 46:
            break
        if fits(*spot) and all(np.hypot(*(spot - other)) > 250 for other in starts):
            starts.append(spot)
            row(spot, along_foot, int(random.integers(7, 17)))
    # Field borders: short straight rows that leave the ways at a right angle, and copses where they end.
    count = 0
    points = land["roads"][:, :2]
    for index in random.permutation(len(points) - 1):
        along = points[index + 1] - points[index]
        if count == 24 or not 0 < np.linalg.norm(along) < 40:
            continue
        side = np.array((-along[1], along[0])) / np.linalg.norm(along) * random.choice((-1, 1))
        spot = points[index] + side * 48
        if fits(*spot) and all(np.hypot(*(spot - other)) > 260 for other in starts):
            starts.append(spot)
            row(
                spot, lambda at, way, side=side: side if way is None else straight(at, way), int(random.integers(8, 15))
            )
            count += 1


def planted(run, land):
    """What grows around the villages and groves, added to open.json: hedges of bushes behind and beside each stop of the show,
    and trees of many sizes with young ones strayed from the edge of each grove."""
    with open(run + "open.json") as file:
        things = json.load(file)
    with open(run + "fixed.json") as file:
        others = [thing for thing in json.load(file) if thing["kind"] == "tree"]
    random = np.random.default_rng(51)
    axis = np.linspace(-3200, 3200, len(land["h"]))
    cell = lambda v: int(np.clip(round((v + 3200) / (axis[1] - axis[0])), 0, len(axis) - 1))

    def put(piece, x, y, size, kind, sunk):
        if land["road"][cell(y), cell(x)] < 80 or land["slope"][cell(y), cell(x)] > 22:
            return
        if np.hypot(*(land["pads"] - (x, y)).T).min() < 130:
            return
        a = random.uniform(0, 6.28)
        c, s = float(np.cos(a)), float(np.sin(a))
        at = [x, y, float(land["h"][cell(y), cell(x)]) - sunk, c, -s, 0, s, c, 0, 0, 0, 1]
        added.append(
            {"piece": piece, "at": [round(float(v), 3) for v in at], "kind": kind, "scale": [round(float(size), 3)] * 3}
        )

    added = []
    for x, y, turned, left, front, right, back in land["yards"]:
        c, s = np.cos(turned), np.sin(turned)
        side = left - 7 if random.random() < 0.5 else right + 7
        for start, end in (((left, back + 8), (right, back + 8)), ((side, front + 14), (side, back))):
            count = int(np.hypot(end[0] - start[0], end[1] - start[1]) / 8)
            for i in range(count):
                if random.random() < 0.15:
                    continue
                u, v = (a + (b - a) * (i + 0.5) / count for a, b in zip(start, end))
                put("Brush1", x + u * c - v * s, y + u * s + v * c, random.uniform(2.0, 2.8), "open", 0.5)
    trees = [thing for thing in things if thing["kind"] == "tree"]
    for thing in trees + others:
        x, y, z = thing["at"][:3]
        size = thing["scale"][0]
        if thing in trees:
            thing["scale"] = [round(float(size * random.uniform(0.65, 1.4)), 3)] * 3
        if random.random() < 0.3:
            a, far = random.uniform(0, 6.28), random.uniform(22, 60)
            put(thing["piece"], x + far * np.cos(a), y + far * np.sin(a), size * random.uniform(0.4, 0.65), "tree", 1.5)
    hedgerows(land, put, [thing["at"][:2] for thing in trees + others])
    with open(run + "open.json", "w") as file:
        json.dump(things + added, file, separators=(",", ":"))
    print(len(added), "bushes of hedges and young trees")


def in_shade(out):
    """Adds the shade of large things to the kinds of ground: the open ground, two steps darker, and the road, one step darker, for
    ruts and footprints. With steps of 8 % nobody saw a shadow or a print in Roblox. Shade under a blue sky is a little cooler, too.
    It needs a material that no other kind here has and that Roblox draws smooth. There are only two, so a map that has one of them
    already gets one step."""
    ground, road, used = out["kinds"][0], out["kinds"][arena_export.ROAD], {material for material, _ in out["kinds"]}
    if (
        out["id"] == "Fairground"
    ):  # its shadows fall on lavender and on tan earth, and violet ones looked like paint on the earth
        road = out["kinds"][arena_export.PATCH]  # its earth: shade and footprints off a way that is much darker than it
        ground = road  # the shade lies on the earth, also where rocks stand beside a field
    free = [material for material in ("Snow", "LeafyGrass") if material not in used]
    # With a single step it's the lighter one: near a cliff Roblox's own shadow comes on top, and both together were nearly black.
    shade, pressed = (ASH_SHADE, ASH_PRESSED) if out["id"] == "Caldera" else (SHADE, PRESSED)
    steps = [(free[0], shade[0]), (free[1], shade[1])] if len(free) == 2 else [(free[0], shade[0])] * 2
    # Beside acid a cool shade looked violet.
    cools = (1.02, 1.06, 1) if out["id"] == "SlagWorks" else (1.1, 1.14, 1)
    if out["id"] == "Caldera":  # the blue in its shade showed as jagged violet blots on the ash
        cools = (0.95, 0.96, 1)
    for (material, color), (dark, much), cool in zip((ground, ground, road), (*steps, ("Asphalt", pressed)), cools):
        # The first arena's pictures lie on it.
        red, green, blue = shown_as(material, "Sand", color)
        out["kinds"].append((dark, [round(red * much), round(green * much), round(min(blue * much * cool, 255))]))


def looks(name):
    look, found = LOOKS[name], usual(name)
    ground, road, rock = found["ground"], found["road"], found["rock"]
    main = MAIN.get(name, "Sand"), ground
    # From loose ground over trodden earth to the road in small, even steps, because Roblox draws a hard border between two kinds.
    # On the grass the earth begins at once.
    step = lambda share: mixed(ground, road, share)
    # In the order of arena_ground.luau.
    kinds = [
        main,
        ("Ground", step(0.6 if name in MEADOW else 0.35)),
        ("Mud", road),
        # What many mechs drove on is paler.
        ("Salt", step(0.8 if name in MEADOW else 0.7)),
        ("Rock", rock),
        ("Slate", shaded(rock, 0.86)),
        # What the wind leaves on a ledge makes it a little paler. It lies in layers in the wall, too, where a pale one looks like paint.
        ("Basalt", mixed(rock, LEDGES[name], 0.55) if name in LEDGES else mixed(shaded(rock, 1.22), ground, 0.15)),
        main,
        ("Grass" if name in MEADOW else "Sandstone", mixed(shaded(ground, 1.06), *CRUST[name])),
        ("Cobblestone", mixed(ground, rock, 0.55)),
    ]
    kinds.append(("Limestone", found["band"]))
    # The id in src/shared/Maps.luau, such as DryDock.
    out = {"id": name.title().replace("_", ""), "caps": name in CAPPED}
    if look["second"]:
        kind, color, _, glow = look["second"]
        # Along a flat shore the bed shows beside the water. In the color of the water it was a row of teal teeth, so it's wet earth.
        kinds[arena_export.SECOND] = SECOND[kind], shaded(road, 0.7) if kind in ("water", "acid") else color
        if kind == "water":
            # Glass is clear up close and a mirror from far, with a dead straight border between the two. SmoothPlastic turned pure
            # white where it mirrored the sun or the sky, and Rubber pale. Metal without any gloss (arena_ground.luau) keeps its
            # color from all sides. Measured on 2026-12-26: this one shows as about 45, 104, 122.
            out["pool"] = {"height": LEVEL[name], "color": [22, 45, 52], "material": "Metal"}
        if kind == "acid":  # its tiles are known when the shore is
            out["pool"] = {"height": LEVEL[name], "color": ACID, "hot": RIM, "material": "Neon", "crust": ACID_CRUST}
        if kind == "lava":  # its tiles are known when the ponds are dug
            out["pool"] = {
                "height": LEVEL[name],
                "color": lava.COLOR,
                "hot": lava.HOT,
                "material": "Neon",
                "crust": lava.CRUST,
            }
    for index, kind in own_kinds(name).items():
        kinds[index] = kind
    # Salt is Snow with a picture of the first arena on it.
    drawn = lambda material: "Sand" if (name, material) == ("dry_dock", "Snow") else material
    right = MEASURED.get(name, {})
    out["kinds"] = [
        (material, right.get(material) or [round(v) for v in rgb(code, drawn(material))]) for material, code in kinds
    ]
    in_shade(out)
    if name == "dry_dock":  # the shade under a blue sky turned the rose sand violet, so here it's warm
        for index in (arena_export.SHADE, arena_export.DARKEST):
            material, (red, green, blue) = out["kinds"][index]
            out["kinds"][index] = material, [red, green, round(blue * 0.86)]
    return out


def blunt(height, slope):
    """The land without rock that is thinner than 40 studs of the game, and how steep it is. Such rock stands up like a blade, as
    arena_land.py knows."""
    disc = np.hypot(*np.mgrid[-2:3, -2:3]) < 2.3
    lower = np.minimum(height, ndimage.grey_opening(height, footprint=disc) + 1.5)
    return lower, np.where(
        lower < height, np.degrees(np.arctan(np.hypot(*np.gradient(lower, open_ground.CELL)))), slope
    )


def without_stubs(height, wide=100, high=10):
    """The land without the few lumps that stand alone on level ground, less than `wide` across: what was left of a ridge looked
    like a dark tooth in front of a lift."""
    level = ndimage.grey_opening(height, (wide // open_ground.CELL + 1,) * 2)
    over = height - level
    lumps, _ = ndimage.label(over > high / 2)
    height, gone = height.copy(), 0
    for number, (rows, columns) in enumerate(ndimage.find_objects(lumps), 1):
        around = tuple(slice(max(0, side.start - 4), side.stop + 4) for side in (rows, columns))
        lump = lumps[around] == number
        tall = over[around][lump].max()
        foot = ndimage.binary_dilation(lump, iterations=3)
        beside = height[around][foot & ~ndimage.binary_dilation(lump)]
        if max(rows.stop - rows.start, columns.stop - columns.start) * open_ground.CELL <= wide and tall >= high:
            if np.ptp(beside) < max(8, 0.35 * tall):
                height[around][foot] = np.minimum(height[around][foot], np.median(beside))
                gone += 1
    print(gone, "lone lumps taken off")
    return height


def rolling(name, height, slope, second, pads, sites):
    """The land with low waves on its open ground, up to about 25 studs of the game. Roblox draws a stripe wherever a slope reaches
    the next of its cells, so an even hill looked like a contour map. On uneven ground the stripes break up, and a low sun gives
    each wave a bright and a dark side. Whatever stands there already keeps its ground: lifts, places, walls, trees and shores."""
    run, cell = folders.run(name), open_ground.CELL
    with open(run + "fixed.json") as file:
        things = [(*thing["at"][:2], 10) for thing in json.load(file)]
    things += [(x, y, r) for x, y, r, _ in np.load(run + "solids.npy")]
    axis = np.linspace(-3200, 3200, len(height))
    kept = (slope > 25) | second
    for x, y, r in things:
        rows, columns = (np.abs(axis - v) <= r + cell for v in (y, x))
        kept[np.ix_(rows, columns)] = True
    free = np.clip((ndimage.distance_transform_edt(~kept) * cell - 8) / 40, 0, 1)
    for spots, half, soft in ((pads, 110, 90), (sites, 345, 120)):
        for x, y in np.asarray(spots)[:, :2]:
            away = np.hypot(axis[None] - x, axis[:, None] - y)
            free = np.minimum(free, np.clip((away - half) / soft, 0, 1))
    if name in LEVEL:
        free *= np.clip((height - LEVEL[name] - 6) / 12, 0, 1)
    waves = sum(
        arena_export.noise(height.shape, size, seed) * high
        # Nothing shorter than 8 cells of the map, or a slope looks like a quilt of small pyramids.
        for size, high, seed in ((34, 0.7, 61), (60, 1.3, 62), (160, 2.4, 63))
    )
    return height + waves * free


def main(name):
    run = folders.run(name)
    open_ground.renewed(run)
    ground = np.load(run + "ground.npz")
    height, second = ground["h"].astype(float), ground["look"] > 0
    second = lying(name, second, height, ground["slope"])
    if name == "slag_works":
        height, second = brimming(height, second)
        height, second = canals(height, second, np.load(run + "pads.npy"))
    if name == "caldera":
        height, melt = lava.lake(height, second)
    if name == "glacier":
        second = cracked(second, np.load(run + "pads.npy"))
    if name == "dry_dock":
        second = drifted(second)
    height, slope = blunt(without_stubs(height), ground["slope"])
    pads = np.load(run + "pads.npy")
    # Roblox draws ice with raised splinters, and those came up through the floor of a lift.
    axis = np.linspace(-3200, 3200, len(height))
    for x, y in pads:
        rows, columns = (np.abs(axis - v) < arena_export.LIFT + arena_export.RING + 6 for v in (y, x))
        second[np.ix_(rows, columns)] = False
    height = rolling(name, height, slope, second, pads, ground["sites"])
    from land import SIDE

    roads = []
    lines = np.load(run + "lines.npy", allow_pickle=True)
    for number, ((half, _), line) in enumerate(zip(import_module(f"specs.{name}").ROADS, lines)):
        roads.append(np.c_[line[:, :2], np.full(len(line), number), np.full(len(line), half <= SIDE)])
    look = looks(name)
    with open(run + "looks.json", "w") as file:
        json.dump(look, file, indent=1)
    land = dict(
        h=height,
        slope=slope,
        road=ground["road"],
        roads=np.concatenate(roads).astype(float),
        pads=pads,
        sites=ground["sites"],
        # What the wind left against the lifts has the color of the drifts there (usual() in looks.py).
        # On the chalk hills the grass grows up to the lifts: with a ring of bare track around each, every start was a brown yard.
        blown=arena_export.ROAD
        if usual(name)["dust"] == usual(name)["road"] and name != "watch_hill"
        else arena_export.DUST,
        # Old Fairground's meadow is lavender in rows (lavender.py).
        **({"meadow": True} if name == "fairground" else {}),
        **({"second": second} if second.any() else {}),
        **(
            {"shore": open_ground.bank(second)}
            if (LOOKS[name]["second"] or [None])[0] in ("water", "acid", "lava")
            else {}
        ),
    )
    if name == "caldera":
        land["melt"], land["pools"] = melt, np.array(lava.pools_of_the_lake(second), float)
    if name == "crevasse":
        land["stains"] = ochre(land)
        print(name, "drifts on", round(float((land["stains"] > 0).mean()) * 100, 1), "% of the map")
    if name == "slag_works":  # no dark rim: its bank is a crust of salt (spill() in open_ground.py)
        land["shore"] = np.zeros_like(land["shore"])
    if name == "dry_dock":  # before what is placed, so footprints take the color of the ground under them
        land["stains"] = sea_floor(second, pads, ground["sites"], height, slope)
    if name == "glacier":  # a rim of rime, so the ice doesn't end against the snow in a hard line
        land["stains"] = np.where(open_ground.bank(second), arena_export.CRUST, 0).astype(np.uint8)
    land = open_ground.fill(name, land, look["kinds"])
    if name == "slag_works":
        look["pool"].update(tiles=acid_tiles(land), geysers=import_module("slag_works").MOUTHS)
        with open(run + "looks.json", "w") as file:
            json.dump(look, file, indent=1)
    if name == "caldera":
        look["pool"]["tiles"] = lava.tiles(land)
        land["stains"] = lava.ash(land)
        np.savez(run + "land.npz", **land)
        lava.groves(land, run + "open.json")
        lava.rooted(land, run + "open.json")
        with open(run + "looks.json", "w") as file:
            json.dump(look, file, indent=1)
    if name == "watch_hill":  # after what lies and grows there, which would keep off a second ground
        worn = ways(land)
        land["second"] = meadows(land) & ~worn
        land["stains"] = np.where(worn[:-1, :-1], arena_export.ROAD, drifts(land, worn)).astype(np.uint8)
        planted(run, land)
        np.savez(run + "land.npz", **land)


if __name__ == "__main__":
    main(sys.argv[1])
