"""Fills the open ground of a map between its wrecks, so nobody crosses an empty stretch: low dunes, groups of stones, footprints
and drive marks, plants, and scrap along the roads. The first arena's scripts make all of that. In front of the lifts stand the
stops of the show (camps.py), and plants grow along the edges of the ground. pack.py calls this.

It also turns each lift, so the mech on it looks at the landmark, a wreck or a dead mech when it comes up.
"""

import copy
import json
import math
from itertools import combinations

import folders
import bpy  # noqa: F401  before the first arena's scripts, which take mathutils from it
import numpy as np
from mathutils import Matrix, Vector
from scipy import ndimage
from scipy.spatial import cKDTree

import arena_export
import lavender
import litter
import arena_land
import arena_places
import camps
import footing
import lava
import scars
import sight
import standing as S
import tracks
import wrecks
from looks import DRY, GROWN, LEVEL, LOOKS
from rocks import BOULDERS, STACKS

CELL, RADIUS = arena_places.CELL, arena_places.RADIUS
# The landmark reaches into the sky, so a player on a lift looks at it from this far away.
LANDMARK_SEEN = 2600
# How many groups of plants a map gets. On the black lava grow only lichens, and three maps have hundreds of trees already.
PLANTS = {"glacier": 130, "fairground": 900, "watch_hill": 420, "caldera": 80, "slag_works": 260, "crevasse": 640}
# How many patches of dense plants a map has at the feet of rocks, along the roads and where two grounds meet. Hardly anything grows
# on ice and lava.
PATCHES = {
    "glacier": 0,
    "caldera": 70,
    "slag_works": 340,
    "crevasse": 760,
    "dry_dock": 260,
    "watch_hill": 320,
    "fairground": 420,
}
# A dead mech makes no way longer than this, as a share of the straight one. mixes.py allows 1.4.
LONGER = 1.3
# How far from its lift somebody walked before their footprints end.
PATH = 540
# How many times two steps a mech went before and behind the middle of a town.
WALK = 6
# How far from the middle of its lift a stop of the show stands, how far beside the way that the lift looks (in degrees), how much
# higher one end of its ground may be than the other, and how far apart two stops are.
STOP_AT, STOP_ASIDE, STOP_LEVEL, STOP_APART = (125, 360), 40, 20, 210
# What `road` of the land is where most of what drives there already passes by. The road itself reaches to 100.
ROAD_EDGE = 70
# How many plants and stones lie along the edges between two grounds in front of each lift, and how far away they still count.
EDGES, EDGE_SEEN = 20, 330
# What the fights left on the ground in front of the lifts (wear): how many pieces a trail of footprints is long, each two feet,
# at least and at most, and how many groups of shell craters and of stones for each lift there are.
TRAIL, CRATERS, CLUMPS = (4, 11), 16, 2
# The radius of the dark ground in each print of the trail in front of a lift, so it reads from there: a foot of 40 studs.
TREAD = 8
# How much larger than drawn the grass and bushes are, and how many more clumps each lift gets in its view (verges).
GROWTH, VERGES = 1.35, 14
# Half of the steel frame around a lift, and how far the widest bush reaches from its place at size 1.
FRAME, BUSH = 80, 30
# The same for the strips of light plants (SCRUB in plants.py).
STRIP = 4
# So many trees, crystals or corals of the map's own a player sees from each lift. If there are fewer, up to two groups grow this far
# in front of it, at most this far beside its view (in degrees).
GROVE, GROVE_AT, GROVE_ASIDE = 9, (150, 400), 34
# These have trees, crystals or coral of their own.
NO_DEAD_TREES = ("glacier", "fairground", "watch_hill", "crevasse", "dry_dock")


def around(fixed, solids):
    """What dress.py put on the map, as x, y and a radius: what is solid, boulders and trees, and what people left around the
    landmark."""
    found = [solids[:, :3], np.c_[S.TOWN.data, np.full(len(S.TOWN.data), 9.0)]]
    for thing in fixed:
        if thing["kind"] in ("boulder", "tree"):
            found.append([(*thing["at"][:2], 48 * thing["scale"][0] if thing["kind"] == "boulder" else 9)])
    return np.concatenate(found)


def disks(places, grown=0.0):
    """Which cells of the map lie in these circles."""
    axis, inside = arena_places.AXIS, np.zeros((len(arena_places.AXIS),) * 2, bool)
    for x, y, far in places:
        far += grown
        rows, columns = (
            slice(max(int((v - far + RADIUS) / CELL), 0), int((v + far + RADIUS) / CELL) + 2) for v in (y, x)
        )
        inside[rows, columns] |= np.hypot(axis[columns][None] - x, axis[rows][:, None] - y) < far
    return inside


def bank(pool):
    """The cells around a lake of water, acid or lava where no plant grows: gravel in a strip of 30 to 90 studs of the game."""
    cells = arena_export.middles(pool.astype(float)) >= 0.5
    noise = lambda size, seed: arena_export.noise(cells.shape, size, seed)
    away = ndimage.distance_transform_edt(~cells) * arena_export.CELL
    return (away < 24 + noise(130, 35) * 14 + noise(24, 36) * 6) & ~cells


def dunes(land, taken, wet):
    """Low dunes where nothing stands, so everything keeps its height."""
    added = arena_land.drifts(land["h"], land["road"], land["pads"], land["sites"][:, :3]) - land["h"]
    far = ndimage.distance_transform_edt(~(taken | wet)) * CELL
    added *= np.clip((far - 10) / 30, 0, 1)
    return raise_to(land, land["h"] + added)


def ruts(land, taken):
    """What drives on the roads left ruts in them, but not where something stands. Whoever walked away from a lift in the way it
    looks trod a flat path into them, so their footprints lie level."""
    added = arena_export.rutted(land["h"], land["roads"], land["pads"], land["sites"]) - land["h"]
    added *= np.clip((ndimage.distance_transform_edt(~taken) * CELL - 10) / 30, 0, 1)
    axis = np.arange(len(added)) * CELL - RADIUS
    across, along = np.meshgrid(axis, axis)
    for (x, y), turned in zip(land["pads"], np.radians(land["faces"])):
        ahead = (across - x) * math.cos(turned) + (along - y) * math.sin(turned)
        aside = np.abs((along - y) * math.cos(turned) - (across - x) * math.sin(turned))
        added *= np.where((ahead > 0) & (ahead < PATH), np.clip((aside - 42) / 12, 0, 1), 1)
    return raise_to(land, land["h"] + added)


# Half of the level ground under a lift. The game feels 190 of its studs far from the middle.
LIFT = 82
# LiftSites.luau takes no place where the ground rises and falls by more than 4 studs of the game.
UNEVEN = 4


def under_lifts(land):
    """For each lift the ground around it, and how far each spot is from the middle of the lift, the way the lift is turned."""
    axis = np.arange(len(land["h"])) * CELL - RADIUS
    for (x, y), turned in zip(land["pads"], np.radians(land["faces"])):
        rows, columns = (slice(*np.searchsorted(axis, (at - 200, at + 200))) for at in (y, x))
        across, along = np.meshgrid(axis[columns] - x, axis[rows] - y)
        ahead = np.abs(across * math.cos(turned) + along * math.sin(turned))
        aside = np.abs(along * math.cos(turned) - across * math.sin(turned))
        yield (rows, columns), np.maximum(ahead, aside)


def level(land):
    """Level ground under every lift. land.py leveled it for lifts that look straight north, east, south or west."""
    height = land["h"].copy()
    for place, away in under_lifts(land):
        share = np.clip((away - LIFT) / 40, 0, 1)
        share = share * share * (3 - 2 * share)
        height[place] = height[place] * share + np.median(height[place][away < 50]) * (1 - share)
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(height, CELL))))
    return height, np.where(height != land["h"], slope, land["slope"])


def raise_to(land, height):
    """The new ground, and how steep it is where it changed."""
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(height, CELL))))
    return height, np.where(height > land["h"], slope, land["slope"])


class Places:
    """Takes what the first arena's scripts put down."""

    def __init__(self, land, grid=None):
        """`grid` is where the biggest mech can't go before that, as mixes.py sees it."""
        self.land, self.fixed, self.circles, self.grid = land, [], [], grid
        self.closed = land.closed  # what put_cliffs() may only make a little smaller

    add = arena_places.Places.add

    def detour(self, circles):
        """How much longer a way between two lifts gets at the most when wrecks fill all sites, with these circles on the map."""
        grid, full = S.raster(circles, self.grid), [(x, y, 240, 0) for x, y in S.sites[:, :2]]
        straight, longer = (S.ways(S.reach(m)[1])[0] for m in (grid, S.raster(full, grid)))
        return np.nanmax(longer / np.maximum(straight, 1))

    def fits(self, circles, _):
        """Whether the biggest mech still gets everywhere, whichever wrecks a match has. If so, they count from now on."""
        if self.detour(circles) > max(self.detour([]), LONGER):
            return False
        circles = np.array(circles)
        ways = np.linspace(0, 2 * np.pi, 9)[:, None]
        around = circles[:, 2] * np.r_[0, np.ones(8)][:, None]
        under = footing.over_sea(S.H, circles[:, 0] + around * np.cos(ways), circles[:, 1] + around * np.sin(ways))
        if np.median(under) - under.min() > footing.HIGHEST:
            return False  # it would reach out over an edge
        if not S.clear_of(circles) or S.gaps(circles) or not S.check(circles):
            return False
        S.keep(circles)
        S.hard.append(circles)
        self.grid = S.raster(circles, self.grid)
        return True


def put_groves(name, land, faces, solids, free, trees):
    """More of what grows on this map, where the first view from a lift shows too little of it. `trees` are the places of the others,
    and `free` is where nothing else stands."""
    kind, random = LOOKS[name]["trees"], np.random.default_rng(22)
    axis, height, placed = arena_places.AXIS, footing.raised(land.height, solids), []
    across, along = np.meshgrid(axis, axis)
    # Right at an edge the ground in Roblox can lie much lower than here, and it would stand in the air.
    edge = ndimage.maximum_filter(land.height, 7) - ndimage.minimum_filter(land.height, 7) > 14
    free = free & ~edge & (land.road > ROAD_EDGE + 14)
    if kind == "crystal":  # never on a ledge, where a cluster seems to hang in the air
        free &= land.height - ndimage.minimum_filter(land.height, 41) < 20
    room = ndimage.uniform_filter(free.astype(np.float32), 25)
    cell = lambda v: np.clip(((np.asarray(v) + RADIUS) / CELL).astype(int), 0, len(axis) - 1)

    def in_view(x, y, a, b):
        """Which of these places nothing hides from a lift."""
        share = np.linspace(0.12, 0.93, 40)[:, None]
        eye, top = land.at(x, y) + arena_places.EYE, land.height[cell(b), cell(a)] + 8
        return (height[cell(y + (b - y) * share), cell(x + (a - x) * share)] <= eye + (top - eye) * share).all(0)

    def ahead(x, y, turned, a, b):
        far, way = np.hypot(a - x, b - y), np.degrees(np.arctan2(b - y, a - x)) - turned
        return (far > GROVE_AT[0]) & (far < GROVE_AT[1]) & (np.abs((way + 180) % 360 - 180) < GROVE_ASIDE)

    trees = list(trees)
    for (x, y), turned in zip(land.pads, faces):
        good = free & (room > 0.2) & ahead(x, y, turned, across, along)
        if kind == "crystal":  # they grow out of the feet of cliffs, not on the open floor
            foot = good & (ndimage.maximum_filter(land.height, 31) - land.height > 40)
            good = foot if foot.sum() > 40 else good
        for _ in range(2):
            a, b = np.array(trees).T
            near = ahead(x, y, turned, a, b)
            if in_view(x, y, a[near], b[near]).sum() >= GROVE:
                break
            spots = np.argwhere(good)
            spots = spots[random.permutation(len(spots))[:300]]
            spots = spots[in_view(x, y, axis[spots[:, 1]], axis[spots[:, 0]])]
            if not len(spots):
                break
            row, column = max(
                spots,
                key=lambda spot: room[tuple(spot)] - math.dist((x, y), axis[spot[::-1]]) / 500 + random.uniform(0, 0.3),
            )
            middle, grove, main = (axis[column], axis[row]), [], int(random.integers(3))
            for _ in range(60):
                way, far = random.uniform(0, 2 * math.pi), 46 * math.sqrt(random.uniform(0, 1)) if grove else 0
                a, b = middle[0] + far * math.cos(way), middle[1] + far * math.sin(way)
                if (
                    len(grove) < (5 if kind == "crystal" else 11)
                    and free[cell(b), cell(a)]
                    and all(math.dist((a, b), other) > 13 for other in grove)
                ):
                    grove.append((a, b))
            for a, b in grove:
                size = GROWN.get(kind, 0.2) * (1.3 - 0.45 * math.dist((a, b), middle) / 46 + random.normal(0, 0.1))
                if kind == "crystal":  # one large one and small ones around it, 1 to 3 in size
                    size *= 1.3 if (a, b) == grove[0] else float(random.uniform(0.45, 0.9))
                which = (main if random.random() < 0.7 else int(random.integers(3))) % (
                    2 if kind in ("snow", "burnt", "crusted") else 3
                )
                frame = Matrix.Translation((a, b, land.at(a, b) - 2)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
                placed.append(S.entry(f"Tree:{kind}:{which}", frame, "tree", (size,) * 3))
            trees += grove
            good &= np.hypot(across - middle[0], along - middle[1]) > 120
    print(name, len(placed), "more trees, crystals or corals in front of the lifts")
    return placed


def saltpans(land, taken, lifts):
    """The white-rose salt of Dry Dock as pans with a clear shape, as the sea left them: a few large basins with a dry crust
    cracked into plates, a broken raised rim around each and loose plates outside it, and salt in the beds of the old
    channels (https://en.wikipedia.org/wiki/Salt_pan_(geology)). It comes after everything is placed, so nothing moves for
    it. `taken` is where things stand (x, y, how far around). Changes the second ground, the stains and the heights."""
    random = np.random.default_rng(91)
    axis = arena_places.AXIS
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(x.shape, size, seed)
    floor = (land["h"] < LEVEL["dry_dock"] + 3) & (land["slope"] < 22) & (np.hypot(x, y) < RADIUS - 150)
    open_floor = floor & ~disks(taken)
    for px, py in lifts:
        open_floor &= np.maximum(np.abs(x - px), np.abs(y - py)) > 110
    room = ndimage.distance_transform_edt(open_floor) * CELL
    warp = noise(110, 92) * 34 + noise(38, 93) * 11
    # Where a pilot sees them: from a lift and toward the middle.
    near = cKDTree(lifts).query(np.c_[x.ravel(), y.ravel()], workers=-1)[0].reshape(x.shape)
    good = open_floor & (room > 36) & (near > 170)
    salt, rim, halo = np.zeros(x.shape, bool), np.zeros(x.shape), np.zeros(x.shape, bool)
    middles, goal = [], 0.17 * floor.sum()
    spots = np.argwhere(good)
    spots = spots[random.permutation(len(spots))[:6000]]
    score = [min(room[r, c], 150) - 0.12 * near[r, c] + random.uniform(0, 60) for r, c in spots]
    for index in np.argsort(score)[::-1]:
        if (salt & floor).sum() >= goal:
            break
        row, column = spots[index]
        big = float(min(max(room[row, column] * 1.5, 75), random.uniform(95, 180)))
        a, b = axis[column], axis[row]
        if any(math.hypot(a - u, b - v) < (big + other) * 0.95 + 45 for u, v, other in middles):
            continue
        middles.append((a, b, big))
        far = np.hypot(x - a, (y - b) * random.uniform(0.85, 1.25)) + warp - big
        salt |= (far < 0) & open_floor
        broken = noise(44, 94) > -0.35
        rim = np.maximum(rim, np.exp(-(((far - 5) / 7) ** 2)) * broken)
        halo |= (far >= -2) & (far < 16) & broken
    # Cracks cut the crust into plates of 40 to 60 studs of the game, wider and more open toward the rim.
    inside = ndimage.distance_transform_edt(salt) * CELL
    wob = np.c_[(x + noise(30, 95) * 6).ravel(), (y + noise(30, 96) * 6).ravel()]
    steps = np.arange(-3300, 3300, 34)
    seeds = np.stack(np.meshgrid(steps, steps), -1).reshape(-1, 2) + random.uniform(-13, 13, (len(steps) ** 2, 2))
    dist, which = cKDTree(seeds).query(wob, k=2, workers=-1)
    gap = (dist[:, 1] - dist[:, 0]).reshape(x.shape)
    edge = np.clip(1 - inside / 46, 0, 1)
    cracks = (gap < 2.6 + 9 * edge) & ((edge > 0) | (noise(150, 97) > -0.1))
    gone = (random.random(len(seeds))[which[:, 0]].reshape(x.shape) < edge**2 * 0.55) & (inside > 0)
    plates = salt & ~cracks & ~gone
    # Loose plates of crust just outside the rim.
    out = ndimage.distance_transform_edt(~salt) * CELL
    chosen = random.random(len(seeds))[which[:, 0]].reshape(x.shape) < 0.2
    plates |= open_floor & (out > 12) & (out < 46) & chosen & (gap > 7)
    # The old channels hold salt in their deepest line.
    stains = land["stains"]
    bed = np.pad(stains == arena_export.PATCH, ((0, 1), (0, 1)))
    plates |= open_floor & (ndimage.distance_transform_edt(bed) * CELL > 14) & (noise(130, 98) > -0.3) & (gap > 3.5)
    stains = np.where(halo[:-1, :-1] & floor[:-1, :-1], arena_export.CRUST, stains)
    stains[arena_export.middles(plates.astype(float)) >= 0.5] = 0
    land["stains"] = stains.astype(np.uint8)
    land["second"] = plates
    land["h"] = land["h"] + rim * 2.4 * (open_floor & ~plates) - plates * 0.5
    print(
        "dry_dock",
        len(middles),
        "salt basins, salt on",
        round(float((plates & floor).sum() / floor.sum()) * 100, 1),
        "% of the floor",
    )


def wreckage(land, faces, free):
    """Low groups on the bare floor of Dry Dock that each lift looks over: ribs of a ship or torn hull plates half in the sand,
    with coral beside them, 300 to 600 studs of the game apart. Nothing of them is solid. Gives them as trees of open.json,
    and where each group is."""
    random = np.random.default_rng(92)
    axis = arena_places.AXIS
    x, y = np.meshgrid(axis, axis)
    free = free & (land.road > ROAD_EDGE + 14) & (land.slope < 14)
    room = ndimage.distance_transform_edt(free) * CELL
    placed, groups = [], []

    def put(which, a, b, size, turned, sunk):
        frame = Matrix.Translation((a, b, land.at(a, b) - sunk)) @ Matrix.Rotation(turned, 4, "Z")
        placed.append(S.entry(f"Tree:coral:{which}", frame, "tree", (size,) * 3))

    for (px, py), turned in zip(land.pads, faces):
        for way, far in ((-22, 260), (17, 380), (-6, 540), (30, 210)):
            angle = math.radians(turned + way)
            tx, ty = px + far * math.cos(angle), py + far * math.sin(angle)
            if any(math.hypot(tx - a, ty - b) < 170 for a, b in groups):
                continue
            score = np.where(room > 34, np.hypot(x - tx, y - ty), 1e9)
            row, column = np.unravel_index(score.argmin(), score.shape)
            if score[row, column] > 90:
                continue
            a, b = axis[column], axis[row]
            if any(math.hypot(a - u, b - v) < 140 for u, v in groups):
                continue
            which = 3 + len(groups) % 2
            heading = math.radians(turned + 90) + random.uniform(-0.5, 0.5)
            put(which, a, b, float(random.uniform(0.85, 1.2)), heading, 0.6)
            for _ in range(int(random.integers(2, 5))):
                around, out = random.uniform(0, 6.28), random.uniform(30, 52)
                u, v = a + out * math.cos(around), b + out * math.sin(around)
                put(int(random.integers(3)), u, v, float(random.uniform(0.11, 0.24)), random.uniform(0, 6.28), 1.0)
            groups.append((a, b))
    print("dry_dock", len(groups), "groups of wreckage and coral on the open floor")
    return placed, groups


def reefs_at_shores(places, land, ground, taken):
    """Dead coral and dry bushes in groups on the old sea bed around the salt pans, as colonies stood along the banks of a
    lagoon (Shark Bay, Australia): a large one in the middle, smaller ones close around it, some broken and lying. Gives
    the corals as trees of open.json; the bushes go to `places`."""
    random = np.random.default_rng(94)
    axis = arena_places.AXIS
    off = ndimage.distance_transform_edt(~land["second"]) * CELL
    shore = (off > 24) & (off < 60) & (land["h"] < LEVEL["dry_dock"] + 6) & (land["slope"] < 16)
    shore &= (ground.road > ROAD_EDGE + 16) & ~disks(taken, 24)
    spots = np.argwhere(shore)
    spots = spots[random.permutation(len(spots))]
    hearts, placed = [], []
    for row, column in spots:
        if len(hearts) >= 24:
            break
        heart = (axis[column], axis[row])
        if any(math.dist(heart, other) < 230 for other in hearts):
            continue
        hearts.append(heart)
        main = int(random.integers(3))
        for number in range(int(random.integers(9, 14))):
            far = 0 if number == 0 else random.uniform(10, 38)
            way = random.uniform(0, 6.28)
            a, b = heart[0] + far * math.cos(way), heart[1] + far * math.sin(way)
            r, c = (int(np.clip((v + RADIUS) / CELL, 0, len(axis) - 1)) for v in (b, a))
            if land["second"][r, c] or land["slope"][r, c] > 22:
                continue
            turned = Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
            if number % 2:  # a dry bush between them
                frame = Matrix.Translation((a, b, ground.at(a, b) - 0.6)) @ turned
                places.add(f"Brush{1 + number % 4 // 2}", frame, scale=[round(float(random.uniform(1.4, 2.8)), 2)] * 3)
                continue
            size = 0.34 if number == 0 else float(random.uniform(0.1, 0.24))
            lies = number % 6 == 4
            if lies:  # broken off and fallen over
                turned = turned @ Matrix.Rotation(random.uniform(1.25, 1.55), 4, "X")
            frame = Matrix.Translation((a, b, ground.at(a, b) - (0.5 if lies else 2))) @ turned
            which = main if random.random() < 0.75 else int(random.integers(3))
            placed.append(S.entry(f"Tree:coral:{which}", frame, "tree", (size,) * 3))
    print("dry_dock", len(hearts), "colonies around the salt pans,", len(placed), "corals")
    return placed


def gathered(places, ground, anchors):
    """Loose stones of Dry Dock lie in groups, never sprinkled or in a row: seven of ten move to within 40 studs of the game of
    a rock, a wreck or a reef (`anchors`: x, y, how wide around), in three sizes, a third of each in the sand."""
    random = np.random.default_rng(93)
    loose = [p for p in places.fixed if p["piece"].startswith(("Rubble", "RoadScrap"))]
    at = np.array([(a, b) for a, b, _ in anchors])
    tree = cKDTree(at)
    moved = heaped = 0
    heart = None
    for number, place in enumerate(loose):
        a, b = place["at"][0], -place["at"][2]
        scrap = place["piece"].startswith("RoadScrap")
        far, which = tree.query((a, b))
        if random.random() < 0.7 and far < 190:
            u, v, wide = anchors[which]
            way = math.atan2(b - v, a - u) + random.uniform(-0.7, 0.7)
            out = wide + random.uniform(2, 16)
            a, b = u + out * math.cos(way), v + out * math.sin(way)
            moved += 1
        elif heart is not None and math.hypot(a - heart[0], b - heart[1]) < 170 and number % 5:
            a, b = heart[0] + random.normal(0, 8), heart[1] + random.normal(0, 8)
            heaped += 1
        else:
            heart = (a, b)
        size = 1.0 if scrap else float(random.choice((0.7, 1.4, 2.8), p=(0.6, 0.3, 0.1)))
        if not scrap:
            place["scale"] = [round(size, 3)] * 3
        row, column = (int(np.clip((v + RADIUS) / CELL, 0, len(arena_places.AXIS) - 1)) for v in (b, a))
        if ground.slope[row, column] < 30:  # never onto the face of a cliff
            sunk = 0.2 if scrap else 0.7 * size
            place["at"][:3] = [round(float(a), 3), round(float(ground.at(a, b)) - sunk, 3), round(float(-b), 3)]
    print("dry_dock", len(loose), "loose stones:", moved, "moved to rocks and reefs,", heaped, "into heaps")


def put_stops(name, land, faces, solids, free):
    """Up to two stops of the show in front of each lift (camps.py), beside the road and never behind a rock, the first with the next
    one right beside it if there is room: a town and an outpost. `free` is where nothing else stands. Mechs crush them, so they close
    no way, and through most of them one went: the third result is its trail, a place and a way for each two feet."""
    made = camps.stops(name)
    names, random = list(made), np.random.default_rng(21)
    axis = arena_places.AXIS
    across, along = np.meshgrid(axis, axis)
    wide = max(camps.reach(stop) for stop in made.values()) + 5
    if (
        name == "fairground"
    ):  # a fair's tents and masts reach far out, and they give way: with room for all, 6 of 19 found a place
        wide = min(wide, 72)
    round_ = np.hypot(*np.mgrid[-wide : wide + 1 : CELL, -wide : wide + 1 : CELL]) < wide
    uneven = ndimage.maximum_filter(land.height, footprint=round_) - ndimage.minimum_filter(
        land.height, footprint=round_
    )
    # The road stays free, but what stands right beside it is seen first.
    room = (
        (uneven < STOP_LEVEL)
        & (ndimage.distance_transform_edt(free) * CELL > wide)
        & (land.road > ROAD_EDGE + wide * 0.9)
    )
    beside = np.clip(1 - np.abs(land.road - ROAD_EDGE - wide) / 120, 0, 1) - uneven / STOP_LEVEL
    height, placed, yards = footing.raised(land.height, solids), [], []
    for (x, y), turned in zip(land.pads, faces):
        far = np.hypot(across - x, along - y)
        way = np.degrees(np.arctan2(along - y, across - x)) - turned
        aside = np.abs((way + 180) % 360 - 180)
        good = room & (far > STOP_AT[0]) & (far < STOP_AT[1]) & (aside < STOP_ASIDE)
        for alone in (False, True):
            spots = np.argwhere(good)
            spots = spots[random.permutation(len(spots))[:300]]
            best = None
            for row, column in spots:
                a, b = axis[column], axis[row]
                share = np.linspace(0.15, 0.9, 24)
                rows, columns = (((v0 + (v1 - v0) * share + RADIUS) / CELL).astype(int) for v0, v1 in ((y, b), (x, a)))
                eye, top = land.at(x, y) + arena_places.EYE, land.at(a, b) + 8
                if (height[rows, columns] > eye + (top - eye) * share).any():
                    continue
                score = beside[row, column] - far[row, column] / 400 + random.uniform(0, 0.2)
                if best is None or score > best[0]:
                    best = score, a, b
            if best is None:
                break
            _, a, b = best
            near = np.hypot(across - a, along - b)
            pair, neighbors = [(a, b)], np.argwhere(room & (near > wide * 1.5) & (near < wide * 1.9))
            if len(neighbors) and not alone:
                row, column = max(neighbors, key=lambda spot: beside[tuple(spot)] - far[tuple(spot)] / 400)
                pair.append((axis[column], axis[row]))
            for a, b in pair:
                # Its front, where the counters and doors are, looks at the lift.
                front = math.atan2(y - b, x - a) + math.pi / 2 + random.uniform(-0.35, 0.35)
                frame = Matrix.Translation((a, b, land.at(a, b))) @ Matrix.Rotation(front, 4, "Z")
                stop = names[len(placed) % len(names)]
                placed.append((stop, frame))
                yards.append((a, b, front, *camps.yard(made[stop])))
            room &= near > STOP_APART
            good &= near > STOP_APART
    trails = []
    for index, (stop, frame) in enumerate(placed):
        if not (trail := camps.walk(int(stop.removeprefix("Stop")))):
            continue
        others = [other.translation.xy for number, (_, other) in enumerate(placed) if number != index]
        x, y, way = trail
        way += frame.to_euler().z
        x, y = (frame @ Vector((x, y, 0))).xy
        for ends in (range(0, WALK), range(-1, -WALK, -1)):
            for step in ends:
                a, b = (at + step * 2 * tracks.STEP * turned for at, turned in ((x, math.cos(way)), (y, math.sin(way))))
                row, column = (int(np.clip((at + RADIUS) / CELL, 0, len(axis) - 1)) for at in (b, a))
                if math.dist((a, b), frame.translation.xy) > wide - 6 and (
                    not free[row, column] or any(math.dist((a, b), other) < wide for other in others)
                ):
                    break
                trails.append((a, b, way))
    print(name, len(placed), "stops of the show in front of the lifts,", len(trails), "steps through them")
    return placed, wide, np.array(yards).reshape(-1, 7), trails


def put_edges(name, places, faces, kind, free):
    """Bushes, grass and stones along the edges between two grounds where a lift looks. A bare edge looks painted."""
    land, random = places.land, np.random.default_rng(22)
    axis = arena_places.AXIS[:-1] + CELL / 2
    across, along = np.meshgrid(axis, axis)
    grounds = np.where(kind == arena_export.RUT, arena_export.ROAD, kind)
    edge = ndimage.maximum_filter(grounds, 3) != ndimage.minimum_filter(grounds, 3)
    edge &= free[:-1, :-1] & (land.slope[:-1, :-1] < 24) & (kind != arena_export.ROCK)
    for x, y in land.pads:
        edge &= np.maximum(np.abs(across - x), np.abs(along - y)) > 112
    # On snow and lava hardly anything grows, so stones lie there.
    share = {"glacier": 0.45, "caldera": 0.12}.get(name, 0.75)
    count = 0
    for (x, y), turned in zip(land.pads, faces):
        far = np.hypot(across - x, along - y)
        way = np.degrees(np.arctan2(along - y, across - x)) - turned
        spots = np.argwhere(edge & (far < EDGE_SEEN) & (np.abs((way + 180) % 360 - 180) < 40))
        taken = np.empty((0, 2))
        for row, column in spots[random.permutation(len(spots))]:
            if len(taken) == EDGES:
                break
            a, b = axis[column] + random.uniform(-4, 4), axis[row] + random.uniform(-4, 4)
            if len(taken) and np.hypot(*(taken - (a, b)).T).min() < 11:
                continue
            if random.random() < share:
                piece, size = (
                    random.choice(["Brush1", "Brush2", "Brush1", "Brush2", "Grass2"]),
                    random.uniform(1.2, 2.2),
                )
            else:
                piece, size = f"Rubble{random.integers(1, 4)}", random.uniform(0.3, 0.65)
            if over_lift(land.pads, faces, a, b, BUSH * size):
                continue
            taken = np.r_[taken, [(a, b)]]
            frame = Matrix.Translation((a, b, land.at(a, b))) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
            places.add(str(piece), frame, scale=[round(float(size), 3)] * 3)
        count += len(taken)
    print(count, "plants and stones along the edges of the ground")


def ice_rim(places, water, faces):
    """Broken ice plates along the lake of Glacier Steps, pushed up on its shore and a few adrift beside it. The water ended
    against the snow in a hard line."""
    land, random = places.land, np.random.default_rng(23)
    axis = arena_places.AXIS[:-1] + CELL / 2
    cells = arena_export.middles(water.astype(float)) >= 0.5
    away = ndimage.distance_transform_edt(~cells) * CELL
    near = np.min([np.hypot(*np.meshgrid(axis - x, axis - y)) for x, y in land.pads], axis=0) < 600
    spots = np.argwhere(~cells & (away < 14) & near)  # only where a pilot on a lift sees them
    taken = cKDTree(np.zeros((1, 2)) + 1e6)
    done = []
    for row, column in spots[random.permutation(len(spots))]:
        a, b = axis[column] + random.uniform(-4, 4), axis[row] + random.uniform(-4, 4)
        if len(done) == 320:
            break
        if done and taken.query((a, b))[0] < 26:
            continue
        size = random.uniform(0.7, 1.7)
        if over_lift(land.pads, faces, a, b, 12 * size):
            continue
        done.append((a, b))
        taken = cKDTree(done)
        frame = Matrix.Translation((a, b, land.at(a, b))) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        places.add(
            f"Rubble{random.integers(1, 4)}", frame, scale=[round(float(v), 3) for v in (size, size, size * 0.75)]
        )
    print(len(done), "broken ice plates around the lake")


def frozen_in(places, mechs, water):
    """A dead mech of Glacier Steps that lies on a frozen lake broke through it: a third of it is under the ice, with a ring of
    broken plates pushed up around it. On top of the flat ice it seemed to hover."""
    land, random = places.land, np.random.default_rng(29)
    cells = arena_export.middles(water.astype(float)) >= 0.5
    axis = arena_places.AXIS[:-1] + CELL / 2
    for mech in mechs:
        x, y = mech["at"][0], -mech["at"][2]
        if cells[np.hypot(*np.meshgrid(axis - x, axis - y)) < 70].mean() < 0.2:
            continue
        mech["at"][1] -= 14
        for index in range(11):
            way = (index + random.uniform(-0.3, 0.3)) * 2 * math.pi / 11
            far, size = random.uniform(40, 56), random.uniform(0.9, 1.6)
            a, b = x + far * math.cos(way), y + far * math.sin(way)
            # Each plate stands up on the side of the hole.
            tilt = Matrix.Rotation(way, 4, "Z") @ Matrix.Rotation(random.uniform(0.2, 0.55), 4, "Y")
            frame = Matrix.Translation((a, b, land.at(a, b) - 2)) @ tilt
            places.add(
                f"Rubble{random.integers(1, 4)}", frame, scale=[round(float(v), 3) for v in (size, size, size * 0.8)]
            )


def thicker(places):
    """Broken ice of Glacier Steps has thickness: with the shape of the loose stones of every map, its pieces lay on the snow
    as flat chips, like scraps of paper."""
    for place in places.fixed:
        if (
            place["piece"] in ("Rubble1", "Rubble2", "Rubble3")
            and "scale" in place
            and place["scale"][2] <= place["scale"][0]
        ):
            place["scale"] = [*place["scale"][:2], round(place["scale"][2] * 1.7, 3)]


def over_lift(pads, faces, x, y, reach):
    """Whether what goes this far out from a place reaches over the steel frame of a lift. A frame is turned with its lift."""
    for (a, b), turned in zip(pads, np.radians(faces)):
        ahead = (x - a) * math.cos(turned) + (y - b) * math.sin(turned)
        aside = (y - b) * math.cos(turned) - (x - a) * math.sin(turned)
        if math.hypot(max(abs(ahead) - FRAME, 0), max(abs(aside) - FRAME, 0)) < reach:
            return True
    return False


# What wrecks.py calls the pieces that every map shares, by the names they have in Roblox.
SHARED = {make().name: key for key, make in wrecks.FIXED.items()}


def boulder_feet(places, land, faces, boulders, free):
    """Broken stone around every boulder that is as high as a mech, or it looks set down on the grass: strips along its outline
    with gaps between them. `boulders` are entries as fixed.json has them, and nothing lies where `free` says no."""
    random, count = np.random.default_rng(97), 0
    for thing in boulders:
        if thing["scale"][0] < 0.36:
            continue
        low, high = np.array(BOULDERS[thing["piece"]])[:, :2] * thing["scale"][:2]
        middle, half = (low + high) / 2, (high - low) / 2
        turned = np.array(thing["at"][3:]).reshape(3, 3)[:2, :2]
        size = float(np.clip(thing["scale"][0] * 1.25, 0.45, 1.1))
        most = max(3, int(2 * math.pi * half.mean() * 0.72 / (48 * size)))
        begin = random.uniform(0, 2 * math.pi)
        for index in range(most):
            way = begin + (index + random.uniform(-0.18, 0.18)) * 2 * math.pi / most
            spot = np.array((math.cos(way), math.sin(way)))
            out = turned @ (spot / half)
            out /= np.linalg.norm(out)
            x, y = turned @ (middle + spot * half * 0.94) + thing["at"][:2] + out * 3 * size
            if math.hypot(x, y) > RADIUS - 40 or not free(x, y) or over_lift(land.pads, faces, x, y, 24 * size):
                continue
            # Its large stones lie at +y, against the rock.
            yaw = math.atan2(-out[1], -out[0]) - math.pi / 2 + random.uniform(-0.15, 0.15)
            frame = Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(yaw, 4, "Z")
            much = round(size * random.uniform(0.85, 1.15), 3)
            places.add(f"RubbleStrip{random.integers(1, 3)}", frame, scale=[much] * 3)
            count += 1
    print(count, "strips of broken stone at the feet of boulders")


def upright(place):
    """A place as fixed.json has it: z up, and stretched along x, y and z. What is as large as a wall counts as one."""
    x, high, z, *turn = place["at"]
    flip = np.array([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
    more = {key: place[key] for key in ("ground", "set", "bald") if key in place}
    if "scale" in place:
        wide, tall, deep = place["scale"]
        more["scale"] = [wide, deep, tall]
    turned = (flip.T @ np.array(turn).reshape(3, 3) @ flip).ravel()
    at = [round(float(v), 4) for v in (x, -z, high, *turned)]
    kind = "wall" if place["piece"].startswith("LostMech") else "open"
    return {"piece": SHARED.get(place["piece"], place["piece"]), "at": at, "kind": kind, **more}


def renewed(run):
    """Fits fixed.json and solids.npy to the landmark's shape of today. dress.py placed everything around the one it had then, and its
    solid circles come first in solids.npy. A wall or a piece of a giant that shuts in a lift or a place next to it now is taken away."""
    solids, middle = np.load(run + "solids.npy"), S.LM.translation
    away = np.hypot(solids[:, 0] - middle.x, solids[:, 1] - middle.y)
    others = solids[np.argmax(away > 600) :]  # no wreck, which come next, is as near to a landmark as this
    with open(run + "fixed.json") as file:
        fixed = json.load(file)

    def shut(rows):
        return not S.fine_open(S.fine_raster(rows, S.Now.worst)).all()

    if shut(others):
        walls = [thing for thing in fixed if thing["kind"] == "wall" or thing["piece"] in ("Fin", "Arch")]
        for wall in sorted(walls, key=lambda thing: math.dist(thing["at"][:2], middle[:2])):
            own = cKDTree(np.concatenate(list(S.solid_things([wall])))[:, :2])
            rest = others[own.query(others[:, :2])[0] > 3]
            if not shut(rest):
                print(
                    "  taken away, because it shut in a lift or a place:",
                    wall["piece"],
                    [round(v) for v in wall["at"][:2]],
                )
                others = rest
                fixed.remove(wall)
                break
        else:
            raise ValueError("a lift or a place is shut in, and no single wall is the reason")
        with open(run + "fixed.json", "w") as file:
            json.dump(fixed, file, separators=(",", ":"))
    np.save(run + "solids.npy", np.concatenate([S.LC, others]))


def varied(fixed, name):
    """Two hands of giants stay on a map, the two farthest apart, and stacks of its own rock stand where the others were. Otherwise
    the same wreck shows up twice in one view. Walls of plates are fins and arches of rock: alone in the open, critics took a wall
    of plates for an unfinished building."""
    kind = lambda name: [thing for thing in fixed if thing["piece"] == name]
    hands = kind("giant_hand")
    if len(hands) > 2:
        kept = max(combinations(hands, 2), key=lambda pair: math.dist(pair[0]["at"][:2], pair[1]["at"][:2]))
        for index, hand in enumerate(hand for hand in hands if hand not in kept):
            size = 0.9 - index % 3 * 0.09  # no wider than the hand, or it closes the way beside it
            hand |= {"piece": STACKS[index % len(STACKS)], "kind": "boulder", "scale": [size, size, size * 1.3]}
    # The flat stack is a stone mushroom: its cap seemed cut off from its stem. fixed.json may hold one from an earlier run.
    for stack in kind("StackFlat"):
        stack["piece"] = "StackLean"
    for index, plates in enumerate(kind("plate_wall") + kind("plate_wall_2")):
        # As long and as thick as the plates, so the ways beside them stay as wide.
        size = [0.98, 0.62, 1.25] if index % 3 == 1 else [0.88 - index % 2 * 0.1, 0.56, 1.05 - index % 4 * 0.08]
        plates |= {"piece": "Arch" if index % 3 == 1 else "Fin", "kind": "boulder", "scale": size}


def sized(things):
    """Gives the firs of Glacier Steps unlike sizes, from 0.6 to 1.4 of the usual one, and fells or snaps some: firs of one size
    in a tight clump looked like copies. It sets size and lean and never multiplies what is there: each run of pack.py writes
    fixed.json again, and firs grew to 12 times."""
    for thing in things:
        if thing.get("kind") == "tree":
            x, y = thing["at"][:2]
            much = (0.19, 0.24, 0.45, 0.29, 0.34, 0.21, 0.40)[int(abs(x * 7.3 + y * 3.1)) % 7]
            fate = int(abs(x * 3.7 + y * 11.9)) % 11
            way = Matrix.Rotation((x * 0.37 + y * 0.53) % 6.28, 3, "Z")
            thing["scale"] = [much] * 3
            # A few are dead, and more lost the branches of one side.
            if fate in (3, 4):
                thing["piece"] = f"Tree:snow:{3 if fate == 3 else 2}"
            if fate == 0:  # fallen
                way = way @ Matrix.Rotation(1.47, 3, "Y")
            elif fate == 1:  # snapped off: a thick stump of a tree
                thing["scale"] = [much, much, round(much * 0.4, 3)]
            elif fate == 2:  # leaning with the wind
                way = way @ Matrix.Rotation(0.3, 3, "Y")
            thing["at"][3:] = [round(v, 5) for row in way for v in row]


def drifts(land, water):
    """Low ridges of wind-packed snow (sastrugi) on the open snow of Glacier Steps, all drawn out the way the wind blows: their
    height and where the hollow beside each one lies. Flat snow showed neither slope nor size."""
    height = land["h"]
    axis = np.arange(height.shape[0]) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    u, v = east * 0.87 + north * 0.5, north * 0.87 - east * 0.5
    noise = lambda size, seed: arena_export.noise(height.shape, size, seed)
    bent = v + noise(260, 141) * 34 + noise(90, 142) * 9
    # A ridge every 130 and a second set every 83, each drawn out to many times its width.
    crest = lambda gap, phase: np.clip(np.cos((bent / gap + phase) * 2 * math.pi), 0, 1) ** 2
    broken = lambda long, seed: np.clip(
        np.sin(u / long + noise(150, seed) * 2.6 + np.floor(bent / 130) * 2.4) * 2 - 0.5, 0, 1
    )
    ridge = np.maximum(crest(130, 0) * broken(58, 143), 0.6 * crest(83, 0.3) * broken(41, 144))
    open_ = ~ndimage.binary_dilation(water, iterations=8) & (land["slope"] < 17) & (land["road"] > ROAD_EDGE + 10)
    open_ &= np.hypot(east, north) < 2600  # none under the stands
    for x, y in land["pads"]:
        open_ &= np.hypot(east - x, north - y) > 165
    open_ = ndimage.gaussian_filter(open_.astype(np.float32), 4) * ndimage.binary_erosion(open_, iterations=2)
    return ridge * open_


def snow_zones(land, ridge, water):
    """Three kinds of open snow on Glacier Steps, where wind and sun put them: bright fresh snow on the tops and in the lee,
    packed blue-gray wind crust in long rippled drifts on what faces the wind, and gray-blue ice with gravel moraine along the
    foot of the cliffs and beside the ways, as below the walls of Skaftafell. All are drawn out the way the wind blows."""
    height = arena_export.middles(land["h"])
    shape = height.shape
    axis = (np.arange(shape[0]) + 0.5) * CELL - RADIUS
    east, north = np.meshgrid(axis, axis)
    u, v = east * 0.87 + north * 0.5, north * 0.87 - east * 0.5

    def drawn(size, seed, long=5.0):
        field = arena_export.noise(shape, size, seed)
        at = [((w + RADIUS) / CELL) for w in (v, u / long)]
        return ndimage.map_coordinates(field, at, order=1, mode="wrap")

    soft = ndimage.gaussian_filter(height, 8)
    north_rise, east_rise = np.gradient(soft, CELL)
    rise = east_rise * 0.87 + north_rise * 0.5  # above 0: the ground climbs downwind, so it faces the wind
    slope = arena_export.middles(land["slope"])
    road = arena_export.middles(land["road"])
    streak = drawn(90, 151)
    windward = (rise + 0.08 * streak > 0.1) & (slope < 34)
    ripple = np.cos((v + 16 * drawn(60, 152, 3.0)) / 44 * 2 * math.pi) < 0.6
    crest = arena_export.middles(ridge) > 0.3
    zones = np.where(windward & (ripple | crest), arena_export.PATCH, 0).astype(np.uint8)
    cliff = ndimage.distance_transform_edt(~(slope > 36)) * CELL
    zones[(cliff < 30 + 16 * drawn(60, 153)) & (slope < 14)] = arena_export.GRAVEL
    beside = (road > ROAD_EDGE + 2) & (road < ROAD_EDGE + 24 + 14 * drawn(50, 154))
    zones[beside & (drawn(70, 155) > 0.3) & (slope < 14)] = arena_export.CRUST
    zones[arena_export.middles(water.astype(float)) >= 0.5] = 0
    return zones


def snow_groups(places, land, free):
    """Something to measure the snow by, a group every 250 to 400 studs of the game where a lift looks: blocks of ice, a dark
    rock, tufts of dry grass or a broken tree."""
    random = np.random.default_rng(57)
    axis = arena_places.AXIS
    across, along = np.meshgrid(axis, axis)
    near = np.min([np.hypot(across - x, along - y) for x, y in land.pads], axis=0)
    flat = ndimage.maximum_filter(land.height, 9) - ndimage.minimum_filter(land.height, 9) < 16
    good = (
        free
        & flat
        & (near > 150)
        & (near < 800)
        & (np.hypot(across, along) < RADIUS - 80)
        & (land.road > ROAD_EDGE + 20)
    )
    spots = np.argwhere(good)
    taken = np.empty((0, 2))
    for row, column in spots[random.permutation(len(spots))]:
        if len(taken) == 150:
            break
        x, y = axis[column], axis[row]
        if len(taken) and np.hypot(*(taken - (x, y)).T).min() < 135:
            continue
        taken = np.r_[taken, [(x, y)]]

        def put(piece, far, scale, lean=0.0, sink=0.0):
            way = random.uniform(0, 6.28)
            a, b = x + far * math.cos(way), y + far * math.sin(way)
            frame = Matrix.Translation((a, b, land.at(a, b) - sink)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
            places.add(piece, frame @ Matrix.Rotation(lean, 4, "Y"), scale=[round(float(v), 3) for v in scale])

        kind = len(taken) % 3
        if kind == 0:  # blocks of ice
            for k in range(4):
                size = random.uniform(1.6, 2.4) if k == 0 else random.uniform(0.5, 1.1)
                put(
                    f"Rubble{random.integers(1, 4)}",
                    4 if k == 0 else random.uniform(16, 34),
                    (size, size * 0.8, size * 1.6),
                    random.uniform(-0.4, 0.4),
                )
        elif kind == 1:  # a dark rock out of the snow, with dry grass at its foot
            size = random.uniform(0.17, 0.3)
            put(f"Boulder{random.integers(1, 7)}", 0, (size, size * 0.8, size * 0.75), random.uniform(-0.2, 0.2), 2)
            for _ in range(3):
                put("Grass2", random.uniform(14, 30), [random.uniform(1.4, 2.2)] * 3)
        else:  # a broken tree with its stones and grass
            put(f"DeadTree{random.integers(1, 3)}", 0, [random.uniform(0.11, 0.18)] * 3, random.choice((0.12, 1.45)), 1)
            put("Rubble2", random.uniform(18, 30), (0.8, 0.7, 1.2))
            for _ in range(2):
                put("Brush1", random.uniform(10, 26), [random.uniform(1.0, 1.6)] * 3)
    print(len(taken), "groups on the open snow")


def frame_of(thing):
    """Where a thing of fixed.json stands, as a matrix."""
    frame = Matrix(np.array(thing["at"][3:]).reshape(3, 3).tolist()).to_4x4()
    frame.translation = thing["at"][:3]
    return frame


def cells_near(x, y, far):
    """The cells around a place, and how far east and north of it each of them lies."""
    axis = arena_places.AXIS[:-1] + CELL / 2
    rows, columns = (slice(*np.searchsorted(axis, (at - far, at + far))) for at in (y, x))
    east, north = np.meshgrid(axis[columns] - x, axis[rows] - y)
    return (rows, columns), east, north


def spill(land, wet, yards, taken):
    """What the works spilled on the ground of Slag Works, in small steps from the gray of the ground to dark slag: streaks that
    run to the canals, a yellow crust along their banks, a floor of slag under every town, and heaps of slag in empty places.
    Gives the kinds of ground, 0 where nothing lies, and the heaps as places."""
    middles = arena_export.middles
    cells = middles(wet.astype(float)) >= 0.5
    noise = lambda size, seed: arena_export.noise(cells.shape, size, seed)
    stains = np.zeros(cells.shape, np.uint8)
    away = ndimage.distance_transform_edt(~cells) * CELL
    # Large soft fields, so the three grounds keep apart: dark oily earth in wide reaches along the canals, and crusts of slag
    # away from them. Sulfur shows only along the acid and in the cracks that run from it.
    wander = noise(60, 89) * 0.08
    # Thin crooked cracks with sulfur in them, here and there.
    stains[(np.abs(noise(130, 71) + noise(34, 72) * 0.22) < 0.035) & (noise(420, 92) > 0.45) & (away > 110)] = (
        arena_export.CRUST
    )
    oily = noise(560, 73) + noise(160, 74) * 0.2 + wander
    stains[oily > 1.15] = arena_export.PATCH
    # Small soft fields all over, so no wide stretch is bare. Dark gravel there looked like puddles.
    stains[(noise(90, 93) + noise(28, 94) * 0.35 > 0.78) & (stains == 0)] = arena_export.PATCH
    stains[(noise(75, 95) + noise(20, 96) * 0.4 > 0.85) & (stains == 0)] = arena_export.PATCH
    random = np.random.default_rng(83)
    downhill = np.gradient(ndimage.gaussian_filter(away, 6), CELL)
    core, fringe = np.zeros_like(cells), np.zeros_like(cells)
    ragged = noise(34, 85) * 0.35 + noise(11, 86) * 0.2
    axis = arena_places.AXIS[:-1] + CELL / 2
    slope = middles(land["slope"])
    spots = np.argwhere((away > 140) & (away < 1100) & (slope < 25))
    spots = spots[random.permutation(len(spots))]
    started = []
    for row, column in spots:
        x, y = axis[column], axis[row]
        if len(started) == 30:
            break
        if math.hypot(x, y) > 2500 or any(math.dist((x, y), other) < 200 for other in started):
            continue
        started.append((x, y))
        # Two or three side by side, of unlike length and width.
        for strand in range(int(random.integers(1, 4))):
            a, b = x + random.uniform(-50, 50), y + random.uniform(-50, 50)
            wide, phase = random.uniform(20, 40), random.uniform(0, 6.3)
            for step in range(65):
                i, j = (int(np.clip((v + RADIUS) / CELL, 0, len(axis) - 1)) for v in (b, a))
                if away[i, j] < 8:
                    break
                way = math.atan2(-downhill[0][i, j], -downhill[1][i, j]) + 0.55 * math.sin(step / 5 + phase)
                a, b = a + 9 * math.cos(way), b + 9 * math.sin(way)
                thick = wide * min(1.0, 0.25 + step / 26) * (1 - 0.3 * strand / 2)
                window, east, north = cells_near(a, b, thick * 2.6)
                far = np.hypot(east, north) / thick + ragged[window]
                core[window] |= far < 1
                fringe[window] |= far < 1.8
    stains[fringe] = arena_export.PATCH
    stains[core] = arena_export.PATCH

    def floor(window, out):
        """Slag trodden into the ground: dark in the middle, and one step lighter around that."""
        out = out + noise(30, 87)[window] * 16 + noise(11, 88)[window] * 7
        stains[window] = np.where(out < 0, arena_export.GRAVEL, np.where(out < 30, arena_export.PATCH, stains[window]))

    for x, y, turned, left, front, right, back in yards:
        window, east, north = cells_near(x, y, max(-left, -front, right, back) * 1.6 + 60)
        u = east * math.cos(turned) + north * math.sin(turned)
        v = north * math.cos(turned) - east * math.sin(turned)
        out = np.hypot(
            np.maximum(np.abs(u - (left + right) / 2) - (right - left) / 2 + 20, 0),
            np.maximum(np.abs(v - (front + back) / 2) - (back - front) / 2 + 20, 0),
        )
        floor(window, out - 26)
        # A town's ground is trodden far around it: about 400 studs of the game across.
        window, east, north = cells_near(x, y, 150)
        floor(window, np.hypot(east, north) - 74)
        # Its trucks wore a way to the nearest road.
        a, b, down = x, y, np.gradient(ndimage.gaussian_filter(land["road"].astype(float), 2), CELL)
        for step in range(90):
            i, j = (int(np.clip((v + RADIUS) / CELL, 0, len(axis) - 1)) for v in (b, a))
            if away[i, j] < 20 or middles(land["road"])[i, j] < ROAD_EDGE:
                break
            way = math.atan2(-down[0][i, j], -down[1][i, j]) + 0.3 * math.sin(step / 4 + x)
            a, b = a + 10 * math.cos(way), b + 10 * math.sin(way)
            window, east, north = cells_near(a, b, 40)
            # Worn center between two gravel shoulders, continuous with the main haul road.
            distance = np.hypot(east, north)
            lane = stains[window]
            lane[(distance < 17) & (lane != arena_export.ROAD)] = arena_export.GRAVEL
            lane[distance < 11] = arena_export.ROAD
    # Heaps stand on open ground, away from each other, and far from any edge, or their stones hang in the air.
    level = ndimage.maximum_filter(land["slope"], 27) < 20
    free = ~(taken | ndimage.binary_dilation(wet, iterations=12)) & (land["road"] > 130) & level
    spots = np.argwhere(free)
    spots = spots[random.permutation(len(spots))]
    heaps = []
    for row, column in spots:
        x, y = (float(arena_places.AXIS[v]) for v in (column, row))
        if len(heaps) == 90:
            break
        if math.hypot(x, y) > 2400 or any(math.dist((x, y), other) < 180 for other in heaps):
            continue
        heaps.append((x, y))
        window, east, north = cells_near(x, y, 110)
        floor(window, np.hypot(east, north) - 36)
    # A town or a stop doesn't stand alone: up to three heaps lie around it.
    cell = lambda v: int(np.clip((v + RADIUS) / CELL, 0, len(arena_places.AXIS) - 1))
    for x, y, _, left, front, right, back in yards:
        far, found = max(-left, -front, right, back) + 45, 0
        for k in range(12):
            way = k * 2.4 + x
            a, b = x + (far + 9 * (k % 3)) * math.cos(way), y + (far + 9 * (k % 3)) * math.sin(way)
            if found < 3 and free[cell(b), cell(a)] and all(math.dist((a, b), other) > 55 for other in heaps):
                heaps.append((a, b))
                found += 1
                window, east, north = cells_near(a, b, 80)
                floor(window, np.hypot(east, north) - 26)
    # Wet mud against the pool, then dry sulfur. Keep the wet margin narrow and off the cliffs.
    stains[away < 70] = 0
    stains[away < 23 + noise(70, 90) * 5] = arena_export.CRUST
    stains[(away <= 6 + 2 * np.tanh(noise(34, 91))) & (slope < 24)] = arena_export.ROAD
    return stains, heaps


# How far apart the leftovers of the works lie on the open ground of Slag Works, in studs of the map, and how many groups at most.
LEFTOVERS, GROUPS = 100, 190


def leftovers(land, wet, taken):
    """Groups of what the works and the fights left on the bare ground of Slag Works, in five kinds: a small heap of slag, the
    pieces of a broken pipe that end in a spill the acid dried in, drifts of ash, cracked crust and broken slabs. Gives the
    groups as kind, x, y and turn, the ones near the lifts first, and paints what lies flat into `land["stains"]`."""
    random = np.random.default_rng(87)
    stains = land["stains"]
    away = ndimage.distance_transform_edt(~(arena_export.middles(wet.astype(float)) >= 0.5)) * CELL
    noise = arena_export.noise(stains.shape, 24, 97)
    free = ~(taken | ndimage.binary_dilation(wet, iterations=12)) & (land["road"] > 120)
    free &= ndimage.maximum_filter(land["slope"], 15) < 22
    spots = np.argwhere(free[::4, ::4]) * 4
    spots = spots[random.permutation(len(spots))]
    axis = arena_places.AXIS
    lifts = np.array(land["pads"], float)
    near = np.array([np.hypot(lifts[:, 0] - axis[c], lifts[:, 1] - axis[r]).min() for r, c in spots])
    spots = spots[np.argsort(np.where(near < 700, 0, 1), kind="stable")]

    def blot(x, y, long, wide, turned, kind):
        window, east, north = cells_near(x, y, long + 12)
        u = east * math.cos(turned) + north * math.sin(turned)
        v = north * math.cos(turned) - east * math.sin(turned)
        inside = (np.hypot(u / long, v / wide) + noise[window] * 0.45 < 1) & (away[window] > 70)
        stains[window] = np.where(inside, kind, stains[window])

    found = []
    for row, column in spots:
        x, y = float(axis[column]), float(axis[row])
        if len(found) == GROUPS:
            break
        if math.hypot(x, y) > 2400 or any(math.dist((x, y), other[1:3]) < LEFTOVERS for other in found):
            continue
        kind, turned = len(found) % 5, random.uniform(0, 6.28)
        found.append((kind, x, y, turned))
        c, n = math.cos(turned), math.sin(turned)
        if kind == 1:
            blot(x + 26 * c, y + 26 * n, 22, 13, turned, arena_export.CRUST)
        elif kind == 2:  # ash drifts all lie the way the wind blew
            for k in range(3):
                blot(x + 16 * k - 12 * (k % 2), y + 15 * k - 15, 44 - 9 * k, 8, 0.6, arena_export.GRAVEL)
        elif kind == 3:
            window, east, north = cells_near(x, y, 50)
            cracks = np.abs(arena_export.noise(stains.shape, 30, 98)[window] + noise[window] * 0.2) < 0.06
            stains[window] = np.where(
                cracks & (np.hypot(east, north) < 40) & (away[window] > 70), arena_export.CRUST, stains[window]
            )
        elif kind == 4:
            blot(x, y, 24, 17, turned, arena_export.GRAVEL)
    return found


def leave(places, found):
    """The pieces of those groups. A mech walks through all of them."""
    random = np.random.default_rng(88)

    def put(piece, x, y, scale, way):
        frame = Matrix.Translation((x, y, places.land.at(x, y) - 0.3)) @ Matrix.Rotation(way, 4, "Z")
        places.add(piece, frame, scale=[round(float(v), 3) for v in scale])

    stone = lambda: f"Rubble{random.integers(1, 4)}"
    for kind, x, y, turned in found:
        c, n = math.cos(turned), math.sin(turned)
        if kind == 0:
            for k in range(8):
                far, way = (0 if k == 0 else random.uniform(7, 17)), k * 2.4
                size = 1.7 if k == 0 else random.uniform(0.4, 1.0)
                put(stone(), x + far * math.cos(way), y + far * math.sin(way), (size,) * 3, random.uniform(0, 6.28))
        elif kind == 1:
            for k in range(5):
                along, aside = -30 + k * 11 + random.uniform(-2, 2), random.uniform(-3, 3)
                size = random.uniform(1.5, 2.5)
                put(
                    f"RoadScrap{random.integers(1, 4)}",
                    x + along * c - aside * n,
                    y + along * n + aside * c,
                    (size,) * 3,
                    turned + random.uniform(-0.4, 0.4),
                )
        elif kind == 2:
            for k in range(4):
                size = random.uniform(0.3, 0.8)
                put(stone(), x - 30 + k * 6, y - 22 + random.uniform(-8, 8), (size,) * 3, random.uniform(0, 6.28))
        else:  # broken plates of crust, flat
            for k in range(6 if kind == 3 else 5):
                far, way = random.uniform(4, 24), k * 2.4 + turned
                size = random.uniform(0.7, 1.5) * (1 if kind == 3 else 1.4)
                put(stone(), x + far * math.cos(way), y + far * math.sin(way), (size, size * 0.75, size * 0.3), way)


def gathered_trees(fixed, land, wet):
    """The dead trees stand in groups of three to seven with uneven gaps, not in rows, and some of them broke off or fell."""
    random = np.random.default_rng(89)
    trees = [thing for thing in fixed if thing["kind"] == "tree"]
    left = list(range(len(trees)))
    where = np.array([thing["at"][:2] for thing in trees], float)
    bad = ndimage.binary_dilation(wet, iterations=4)
    cell = lambda v: int(np.clip((v + RADIUS) / CELL, 0, len(arena_places.AXIS) - 1))
    for first in random.permutation(len(trees)):
        if first not in left:
            continue
        left.remove(first)
        mine = sorted(left, key=lambda k: np.hypot(*(where[k] - where[first])))[: int(random.integers(2, 7))]
        x, y = where[first]
        for number, k in enumerate(mine):
            if np.hypot(*(where[k] - where[first])) > 160:
                continue
            left.remove(k)
            for _ in range(12):
                way, far = random.uniform(0, 6.28), random.uniform(7, 30)
                a, b = x + far * math.cos(way), y + far * math.sin(way)
                if not bad[cell(b), cell(a)]:
                    height = land.at(a, b) - land.at(*where[k])
                    at = trees[k]["at"]
                    at[0], at[1], at[2] = round(float(a), 2), round(float(b), 2), round(float(at[2] + height), 2)
                    break
    for number, tree in enumerate(trees):
        if number % 7 == 3:  # snapped off
            tree["scale"] = [tree["scale"][0], tree["scale"][1], tree["scale"][2] * 0.45]
        elif number % 9 == 5:  # fallen
            frame = Matrix.Rotation(random.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(1.45, 3, "X")
            tree["at"][3:12] = [round(float(v), 4) for row in frame for v in row]
            tree["at"][2] = round(float(tree["at"][2] + 1.5), 2)


def broken_banks(places, _, pool, taken, random):
    """Here and there the bank of a canal is a broken wall of slag stones, so no canal ends in a clean line."""
    axis = arena_places.AXIS
    rim = ndimage.binary_dilation(pool, iterations=4) & ~ndimage.binary_dilation(pool, iterations=1) & ~taken
    rim &= (
        arena_export.noise((len(axis) - 1,) * 2, 190, 77)[
            np.ix_(*[np.minimum(np.arange(len(axis)), len(axis) - 2)] * 2)
        ]
        > 0.5
    )
    spots = np.argwhere(rim)
    put = np.empty((0, 2))
    for row, column in spots[random.permutation(len(spots))]:
        if len(put) == 260:
            break
        x, y = float(axis[column]), float(axis[row])
        if math.hypot(x, y) > 2500 or (len(put) and np.hypot(*(put - (x, y)).T).min() < 17):
            continue
        put = np.r_[put, [(x, y)]]
        size = random.uniform(0.5, 1.1) if len(put) % 5 else random.uniform(1.4, 2.0)
        frame = Matrix.Translation((x, y, places.land.at(x, y))) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        places.add(f"Rubble{random.integers(1, 4)}", frame, scale=[round(float(size), 3)] * 3)
    # Flat plates of crust and small stones lie on the line where the crust of the shore ends.
    out = ndimage.distance_transform_edt(~pool) * CELL
    spots = np.argwhere((np.abs(out - 23) < CELL) & ~taken)
    plates = np.empty((0, 2))
    for row, column in spots[random.permutation(len(spots))]:
        if len(plates) == 520:
            break
        x, y = float(axis[column]), float(axis[row])
        if math.hypot(x, y) > 2500 or (len(plates) and np.hypot(*(plates - (x, y)).T).min() < 11):
            continue
        plates = np.r_[plates, [(x, y)]]
        size = random.uniform(0.3, 0.85)
        frame = Matrix.Translation((x, y, places.land.at(x, y) - 0.2)) @ Matrix.Rotation(
            random.uniform(0, 6.28), 4, "Z"
        )
        scale = [round(float(v), 3) for v in (size, size * 0.7, size * 0.3)]
        places.add(f"Rubble{random.integers(1, 4)}", frame, scale=scale)


def heap(places, x, y, random):
    """A heap of slag out of the shared stones: a high middle and what rolled off it. A mech walks through it."""
    main = random.uniform(0, 6.28)
    for index in range(17):
        far = 0 if index == 0 else 24 * math.sqrt(random.uniform(0, 1)) * (1.6 if index > 13 else 1)
        way = main + index * 2.4
        a, b = x + far * math.cos(way), y + far * math.sin(way)
        size = round(float(max(0.5, 3.4 - far / 9) * random.uniform(0.75, 1.2)), 3)
        lift = max(0.0, 1 - far / 22) * 7
        frame = Matrix.Translation((a, b, places.land.at(a, b) + lift)) @ Matrix.Rotation(
            random.uniform(0, 6.28), 4, "Z"
        )
        places.add(f"Rubble{random.integers(1, 4)}", frame, scale=[size] * 3)


def wear(places, land, faces, kind, grounds, free):
    """What the fights left between 100 and 1,200 studs of the game in front of the lifts, where the game grows no grass of its
    own: trails of a mech's footprints, shell craters with a rim of clods, and stones in groups at the foot of rocks and along the
    roads. `free` is where nothing stands and no water, lava or ice lies. Nothing of it stops a mech. Gives the craters, as x, y
    and radius, because arena_export.py paints them."""
    random = np.random.default_rng(91)
    axis = arena_places.AXIS[:-1] + CELL / 2
    across, along = np.meshgrid(axis, axis)
    free = free[:-1, :-1] & (land.slope[:-1, :-1] < 26) & (kind != arena_export.ROCK)
    free &= np.hypot(across, along) < RADIUS - 70
    for x, y in land.pads:
        free &= np.maximum(np.abs(across - x), np.abs(along - y)) > 104
    cell = lambda v: int(np.clip((v + RADIUS) / CELL, 0, len(axis) - 1))
    is_free = lambda x, y: free[cell(y), cell(x)]

    def ahead(index, least, most, aside):
        """A place that the lift `index` looks at."""
        way = math.radians(faces[index] + random.uniform(-aside, aside))
        far = random.uniform(least, most)
        return land.pads[index][0] + far * math.cos(way), land.pads[index][1] + far * math.sin(way)

    def trail(x, y, way):
        """Footprints from a place in a direction, in a slow bend. Gives its steps, if there was room for enough of them."""
        steps, gone, bend = [], 0, random.normal(0, 0.09)
        for _ in range(TRAIL[1]):
            spots = [(x + a * math.cos(way) - b * math.sin(way), y + a * math.sin(way) + b * math.cos(way))
                     for a in (-14, 0, 14) for b in (-13, 13)]  # fmt: skip
            if not all(is_free(*spot) for spot in spots):
                gone += 1
                if gone > 1:
                    break
            else:
                steps.append((x, y, way))
            way += bend
            x, y = x + 2 * tracks.STEP * math.cos(way), y + 2 * tracks.STEP * math.sin(way)
        if len(steps) < TRAIL[0]:
            return []
        for x, y, way in steps:
            places.add("Footprints", Matrix.Translation((x, y, land.at(x, y))) @ Matrix.Rotation(way, 4, "Z"))
        return steps

    trails, treads = 0, []

    def seen(index, points, least, most):
        off = points - land.pads[index]
        turned = (np.degrees(np.arctan2(off[:, 1], off[:, 0])) - faces[index] + 180) % 360 - 180
        return points[(np.abs(turned) < 55) & (np.hypot(*off.T) > least) & (np.hypot(*off.T) < most)]

    for index in range(len(land.pads)):
        # From beside the lift to a place that it sees, or else to a road, or else straight into its view.
        goals = seen(index, land.sites[:, :2], 400, 1600)
        if not len(goals):
            goals = seen(index, land.roads[:, :2], 220, 560)
        for tried in range(200):  # the later tries start further aside and further out, where rocks fill the view
            a, b = ahead(index, 125, 220 if tried < 100 else 320, 28 if tried < 100 else 50)
            goal = (
                goals[random.integers(len(goals))]
                if len(goals) and tried < 50
                else ahead(index, 300, 520, 45 if tried < 100 else 90)
            )
            if steps := trail(a, b, math.atan2(goal[1] - b, goal[0] - a)):
                trails += 1
                # arena_places.prints_of puts the two feet there.
                for u, v, way in steps:
                    for side in (1, -1):
                        along_, aside = side * tracks.STEP / 2, side * tracks.BESIDE
                        treads.append((u - along_ * math.cos(way) - aside * math.sin(way),
                                       v - along_ * math.sin(way) + aside * math.cos(way), TREAD))  # fmt: skip
                break
    crossing = 0
    for index in range(0, len(land.pads), 3):
        side = random.choice((-1, 1))
        for _ in range(30):
            a, b = ahead(index, 220, 400, 25)
            way = math.radians(faces[index] + side * random.uniform(65, 100))
            if trail(a - 130 * math.cos(way), b - 130 * math.sin(way), way):
                crossing += 1
                break

    def put(piece, x, y, size, turned, **more):
        frame = Matrix.Translation((x, y, land.at(x, y) - 0.4)) @ Matrix.Rotation(turned, 4, "Z")
        places.add(piece, frame, scale=[round(float(size), 3)] * 3, **more)

    # Craters lie on level ground, two or three from one salvo.
    level = free & (ndimage.maximum_filter(land.slope[:-1, :-1], 9) < 15)
    craters, groups = [], 0
    for index in random.permutation(len(land.pads)):
        if groups == CRATERS:
            break
        for _ in range(60):
            middle, salvo = ahead(index, 160, 430, 35), []
            for _ in range(30):
                radius = random.uniform(15, 26)
                a, b = (v + random.uniform(-55, 55) for v in middle)
                rim = [(a + radius * 1.2 * math.cos(w), b + radius * 1.2 * math.sin(w)) for w in np.arange(0, 6.2, 0.8)]
                if not all(level[cell(v), cell(u)] for u, v in [(a, b), *rim]):
                    continue
                if all(math.dist((a, b), other[:2]) > (radius + other[2]) * 1.4 for other in craters + salvo):
                    salvo.append((a, b, radius))
                if len(salvo) == 2 + groups % 2:
                    break
            if len(salvo) >= 2:
                break
        else:
            continue
        groups += 1
        craters += salvo
        for a, b, radius in salvo:
            ground = int(kind[cell(b), cell(a)])
            material, color = grounds.get(ground, grounds[0])
            start = random.uniform(0, 6.28)
            for part in range(3):  # ridges of thrown earth, with one side of the rim open
                way = start + part * 1.75
                u, v = a + radius * math.cos(way), b + radius * math.sin(way)
                put(f"Bank{random.integers(1, 3)}", u, v, radius / 27, way + math.pi / 2,
                    ground={"material": material, "color": color})  # fmt: skip
            for _ in range(3):
                way, far = random.uniform(0, 6.28), radius * random.uniform(1.1, 2.0)
                u, v = a + far * math.cos(way), b + far * math.sin(way)
                if is_free(u, v):
                    put(f"Rubble{random.integers(1, 4)}", u, v, random.uniform(0.12, 0.26), random.uniform(0, 6.28))

    # Stones gather where something stops them: at a rock, and where the wheels threw them off a road.
    driven = (kind == arena_export.ROAD) | (kind == arena_export.RUT)
    beside = ndimage.binary_dilation(kind == arena_export.ROCK, iterations=4)
    beside |= ndimage.binary_dilation(driven, iterations=3) & ~driven
    beside &= free & (ndimage.maximum_filter(land.slope[:-1, :-1], 5) < 18)
    stones = []
    for index, ((x, y), turned) in enumerate(zip(land.pads, faces)):
        far = np.hypot(across - x, along - y)
        way = np.degrees(np.arctan2(along - y, across - x)) - turned
        spots = np.argwhere(beside & (far > 115) & (far < 470) & (np.abs((way + 180) % 360 - 180) < 40))
        found = 0
        for row, column in spots[random.permutation(len(spots))]:
            a, b = axis[column], axis[row]
            if found == CLUMPS:
                break
            if any(math.dist((a, b), other) < 90 for other in stones):
                continue
            stones.append((a, b))
            found += 1
            put(f"Rubble{random.integers(1, 4)}", a, b, random.uniform(0.55, 0.9), random.uniform(0, 6.28))
            for _ in range(2):
                u, v = a + random.uniform(-32, 32), b + random.uniform(-32, 32)
                if beside[cell(v), cell(u)]:
                    put(f"Rubble{random.integers(1, 4)}", u, v, random.uniform(0.18, 0.4), random.uniform(0, 6.28))
    print(
        trails,
        "lifts with a trail of footprints,",
        crossing,
        "trails across,",
        len(craters),
        "craters,",
        len(stones),
        "groups of stones",
    )
    return np.array(treads + craters).reshape(-1, 3)


def verges(places, land, faces, kind, free, second):
    """More plants where each lift looks, 200 to 1,500 studs of the game away: at the feet of rocks, along the roads and on shores, a
    clump about every 150 studs."""
    random = np.random.default_rng(57)
    axis = arena_places.AXIS
    across, along = np.meshgrid(axis, axis)
    road = (kind == arena_export.ROAD) | (kind == arena_export.RUT)
    edge = ndimage.binary_dilation(kind == arena_export.ROCK, iterations=4)
    edge |= ndimage.binary_dilation(road, iterations=4)
    if second.any():
        edge |= ndimage.binary_dilation(second[:-1, :-1], iterations=9)
    edge &= ~ndimage.binary_dilation(road, iterations=1) & (kind != arena_export.ROCK)
    edge = np.pad(edge, ((0, 1), (0, 1))) & free & (land.slope < 20) & (np.hypot(across, along) < RADIUS - 90)
    for x, y in land.pads:
        edge &= np.maximum(np.abs(across - x), np.abs(along - y)) > 112
    taken, count = [], 0

    def put(piece, x, y, least, most):
        if over_lift(land.pads, faces, x, y, STRIP * most):
            return
        frame = Matrix.Translation((x, y, land.at(x, y) - 0.3)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        places.add(piece, frame, scale=[round(float(random.uniform(least, most)), 3)] * 3)

    for (x, y), turned in zip(land.pads, faces):
        way = np.abs((np.degrees(np.arctan2(along - y, across - x)) - turned + 180) % 360 - 180)
        far = np.hypot(across - x, along - y)
        spots, found = np.argwhere(edge & (way < 45) & (far > 115) & (far < 600)), 0
        for row, column in spots[random.permutation(len(spots))[:3000]]:
            a, b = axis[column], axis[row]
            if found == VERGES:
                break
            if taken and np.hypot(*(np.array(taken) - (a, b)).T).min() < 60:
                continue
            taken.append((a, b))
            found += 1
            put(f"Scrub{random.integers(1, 3)}", a, b, 3.2, 4.6)
            u, v = a + random.uniform(-22, 22), b + random.uniform(-22, 22)
            i, j = (int(round((c + RADIUS) / CELL)) for c in (v, u))
            if edge[i, j]:  # a bush of 12 to 18 studs beside its grass
                put(f"Brush{random.integers(1, 3)}", u, v, 3.6, 5.0)
        count += found
    print(count, "clumps of plants at rocks, roads and shores")


# Watch Hill: one track winds up the hill. It follows the ramps of the land (specs/watch_hill.py), as (angle, distance from the middle).
TRACK_UP = [
    (44, 1330),
    (24, 1300),
    (24, 1215),
    (32, 1030),
    (38, 880),
    (52, 855),
    (68, 860),
    (84, 870),
    (86, 800),
    (94, 650),
    (100, 535),
    (116, 545),
    (132, 565),
    (150, 590),
    (150, 520),
    (150, 390),
    (150, 270),
    (162, 160),
    (185, 70),
]


def one_track(roads):
    """The roads of Watch Hill without the rings around its hill and the many ways up it, which looked like a target from the
    air. One winding track goes up instead. `roads` has x, y, the number of the road and whether it is a side road."""
    rings_and_climbs = [1, *range(8, 18)]
    roads = roads[~np.isin(roads[:, 2], rings_and_climbs)]
    points = np.array([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a, r in TRACK_UP])
    gone = np.r_[0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
    along = np.arange(0, gone[-1], 8.0)
    line = np.c_[np.interp(along, gone, points[:, 0]), np.interp(along, gone, points[:, 1])]
    line = ndimage.gaussian_filter1d(line, 5, axis=0, mode="nearest")
    # It bends a little, as a way that feet and wheels made.
    line += (np.sin(along / 95)[:, None] * 16) * (line[:, ::-1] * (-1, 1)) / np.hypot(*line.T)[:, None].clip(1)
    track = np.c_[line, np.full(len(line), 99), np.zeros(len(line))]
    return np.concatenate([roads, track])


def hashed(x, y):
    """A number from 0 to 1 that belongs to a place, the same in every run."""
    return (math.sin(x * 12.9898 + y * 78.233) * 43758.5453) % 1


def chalk_trees(things):
    """Round broadleaf trees of five shapes and here and there a dead one (flora.py), from young to old. On the slopes of the hill
    in the middle, the wind has bent half of them."""
    for thing in things:
        if thing.get("kind") == "tree":
            x, y = thing["at"][:2]
            which = (0, 1, 2, 4, 5, 3)[int(np.searchsorted((0.22, 0.42, 0.62, 0.8, 0.96), hashed(x, y)))]
            if which != 3 and math.hypot(x, y) < 1500 and hashed(x + 1, y) < 0.5:
                which = 6
            thing["piece"] = f"Tree:green:{which}"
            much = (0.6, 0.8, 1.0, 1.2, 1.5)[int(hashed(y, x) * 5)]
            thing["scale"] = [round(GROWN["green"] * much, 3)] * 3
    groves([thing for thing in things if thing.get("kind") == "tree"])


def groves(trees):
    """Draws the trees of Watch Hill together: each one walks most of the way to the fullest place near it, so they stand in groves
    with crowns that touch, and open grass lies between the groves. Trees are not solid."""
    if not trees:
        return
    at = np.array([thing["at"][:2] for thing in trees], float)
    near = cKDTree(at)
    full = np.array([len(found) for found in near.query_ball_point(at, 110)])
    placed = []
    for index in np.argsort(-full):
        around_ = near.query_ball_point(at[index], 130)
        heart = at[max(around_, key=lambda other: (full[other], -other))]
        way = heart - at[index]
        for share in (0.8, 0.6, 0.4, 0.2, 0.0):
            spot = at[index] + way * share
            if share == 0 or not placed or np.hypot(*(np.array(placed) - spot).T).min() > 10:
                break
        placed.append(spot)
        trees[index]["at"][:2] = [round(float(v), 2) for v in spot]


# These three great rocks of Watch Hill go again: with the first two, wrecks shut in the lift at (-120, 1960) in 34 of 40 matches
# (mixes.py), and the third made a way more than 40 % longer in one. They go last, because everything after cover_rocks() is placed
# by chance and would lie somewhere else without them.
NARROW = ((-432.4, 1733), (-407.4, 1749.3), (-1373.9, 794))


def cover_rocks(land, robots, solids, fixed):
    """Two or three great rocks in the open fields in front of each lift, so a mech has something to hide behind. They stand beside
    the lift's view, never straight ahead, and only where the biggest mech still gets everywhere."""
    random = np.random.default_rng(61)
    taken = np.concatenate(
        [solids[:, :2], [frame.translation.xy for frame in map(frame_of, fixed)], land["sites"][:, :2], land["pads"]]
    )
    near = cKDTree(taken)
    rows = []
    for (x, y), turned in zip(land["pads"], land["faces"]):
        count = 0
        for _ in range(40):
            if count == 3:
                break
            way = math.radians(turned + random.choice((-1, 1)) * random.uniform(16, 58))
            far = random.uniform(170, 520)
            a, b = x + far * math.cos(way), y + far * math.sin(way)
            if math.hypot(a, b) > RADIUS - 200 or math.hypot(a, b) < 500 or near.query((a, b))[0] < 95:
                continue
            if any(math.dist((a, b), row[:2]) < 190 for row in rows) or cKDTree(land["pads"]).query((a, b))[0] < 165:
                continue
            if float(S.at(land["slope"], a, b)) > 16:
                continue
            size = float(random.uniform(0.42, 0.62))
            if not robots.fits([(a, b, 56 * size, 0)], None):
                continue
            count += 1
            rows.append((a, b))
            for u, v, much, tall in ((a, b, size, 1.7), (a + 46 * size, b + 30 * size, size * 0.55, 1.2)):
                frame = Matrix.Translation((u, v, float(S.at(land["h"], u, v)))) @ Matrix.Rotation(
                    random.uniform(0, 6.28), 4, "Z"
                )
                entry = S.entry(f"Boulder{int(random.integers(1, 7))}", frame, "boulder", (much, much, much * tall))
                fixed.append(entry | {"cover": True})
    print("watch_hill", len(rows), "great rocks for cover in front of the lifts")


def copses(trees, land, free):
    """Old Fairground's little trees, in groups with touching crowns and of unlike sizes, not one by one in rows. Each walks
    toward the fullest place near it, only over open ground, and stands on it again. Trees are not solid."""
    if not trees:
        return
    cell = lambda v: int(np.clip((v + RADIUS) / CELL, 0, len(arena_places.AXIS) - 1))
    at = np.array([thing["at"][:2] for thing in trees], float)
    near = cKDTree(at)
    full = np.array([len(found) for found in near.query_ball_point(at, 90)])
    placed = []
    for index in np.argsort(-full):
        around_ = near.query_ball_point(at[index], 100)
        heart = at[max(around_, key=lambda other: (full[other], -other))]
        way = heart - at[index]
        spot = at[index]
        for share in (0.85, 0.7, 0.55, 0.4, 0.25):
            a, b = at[index] + way * share
            if free[cell(b), cell(a)] and (not placed or np.hypot(*(np.array(placed) - (a, b)).T).min() > 8):
                spot = np.array((a, b))
                break
        placed.append(spot)
        x, y = (round(float(v), 2) for v in spot)
        # Set, never multiplied: each run of pack.py writes fixed.json again.
        much = 0.2 * (0.7, 1.0, 1.25, 0.85, 1.6, 0.75, 1.1)[int(abs(x * 7.3 + y * 3.1)) % 7]
        trees[index]["at"][:3] = [x, y, round(float(land.at(x, y)) - 2, 2)]
        trees[index]["scale"] = [round(much, 3)] * 3


def chalk_green(places, land, kind, free, things, trees):
    """Carpets of long grass in patches, in two greens, with bushes among them and around the trees, and small stones at the foot of
    every boulder. `things` are the boulders, `trees` the places of the trees."""
    random = np.random.default_rng(63)
    axis = arena_places.AXIS
    cell = lambda v: np.clip(np.rint((np.asarray(v) + RADIUS) / CELL).astype(int), 0, len(axis) - 1)
    roads = cKDTree(land.roads[:, :2])
    pads = cKDTree(land.pads)
    steep = ndimage.maximum_filter(land.slope, 5)
    edge = ndimage.maximum_filter(land.height, 9) - ndimage.minimum_filter(land.height, 9) > 16
    cells = np.minimum(cell(axis), kind.shape[0] - 1)
    open_ = free & ~edge & (steep < 20) & (kind[np.ix_(cells, cells)] != arena_export.ROCK)
    for x, y in land.pads:
        rows, columns = (np.abs(axis - v) < 112 for v in (y, x))
        open_[np.ix_(rows, columns)] = False
    for x, y, *_ in land.sites:
        open_[disks([(x, y, 270)])] = False
    noise = arena_export.noise(open_.shape, 90, 64) + arena_export.noise(open_.shape, 34, 65) * 0.5
    tone = arena_export.noise(open_.shape, 45, 66)

    def fits(x, y):
        return open_[cell(y), cell(x)] and roads.query((x, y))[0] > 34

    def put(piece, x, y, size, sunk=0.6):
        frame = Matrix.Translation((x, y, land.at(x, y) - sunk)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        places.add(piece, frame, scale=[round(float(size), 2)] * 3)

    grid = np.arange(-RADIUS + 100, RADIUS - 100, 15.0)
    spots = np.array([(x, y) for x in grid for y in grid]) + random.uniform(-6, 6, (len(grid) ** 2, 2))
    far = pads.query(spots)[0]
    seen = (far < 390) | (np.hypot(*spots.T) < 1000)
    spots = spots[seen]
    value = noise[cell(spots[:, 1]), cell(spots[:, 0])]
    spots = spots[value > np.quantile(value, 0.62)]
    spots = [spot for spot in spots if fits(*spot)]
    order = random.permutation(len(spots))[:4600]
    for index in order:
        x, y = spots[index]
        put("Meadow3" if tone[cell(y), cell(x)] > 0.15 else "Meadow1", x, y, random.uniform(3.4, 4.8))
        if random.random() < 0.1:
            put(
                f"Brush{random.integers(1, 3)}",
                x + random.uniform(-10, 10),
                y + random.uniform(-10, 10),
                random.uniform(3.6, 5.6),
            )
    flowers = chalk_flowers(places, land, fits, pads)
    hedges = chalk_hedges(places, land, fits, pads)
    print("watch_hill", flowers, "patches of flowers,", hedges, "bushes in hedges")
    for x, y in trees:  # bushes and long grass at the foot
        for piece, share, size in (("Meadow1", 0.6, 3.2), ("Brush1", 0.6, 3.4), ("Brush2", 0.35, 2.6)):
            a, b = x + random.uniform(-22, 22), y + random.uniform(-22, 22)
            if random.random() < share and fits(a, b):
                put(piece, a, b, size * random.uniform(0.8, 1.25))
    for x, y, size in things:
        start = random.uniform(0, 6.28)
        for k in range(3):
            way, out = start + k * 2.1 + random.uniform(-0.6, 0.6), 56 * size + random.uniform(-3, 7)
            a, b = x + out * math.cos(way), y + out * math.sin(way)
            if free[cell(b), cell(a)] and pads.query((a, b))[0] > 160:
                put(f"Rubble{random.integers(1, 4)}", a, b, max(0.16, size * random.uniform(0.5, 0.8)), 0.0)
    print("watch_hill", len(order), "carpets of grass, in patches")

    # Chalk stones that lie about in the turf: a few together, the large one in their middle, never in a line.
    spots = np.array([(x, y) for x in grid[::6] for y in grid[::6]])
    spots = spots + random.uniform(-40, 40, spots.shape)
    spots = [spot for spot in spots[seen_from(spots, pads)] if fits(*spot)]
    for index in random.permutation(len(spots))[:220]:
        x, y = spots[index]
        for k in range(int(random.integers(3, 7))):
            a, b = x + random.normal(0, 9) * (k > 0), y + random.normal(0, 9) * (k > 0)
            if fits(a, b) and pads.query((a, b))[0] > 160:
                size = random.uniform(0.45, 0.7) if k == 0 else random.uniform(0.14, 0.35)
                put(f"Rubble{random.integers(1, 4)}", a, b, size, 0.2)
    rock_lips(places, land, kind[np.ix_(cells, cells)] == arena_export.ROCK, free, fits_pads=pads, roads=roads)


def chalk_flowers(places, land, fits, pads):
    """Wildflowers in a few large drifts of one kind each, as in the superbloom of the Carrizo Plain
    (https://en.wikipedia.org/wiki/Carrizo_Plain) and the poppy fields of Provence: dense in the middle, thinning out into the
    grass at a soft edge, none between the drifts and none near the places of the wrecks."""
    random = np.random.default_rng(69)
    drifts_, placed = [], []

    def open_(x, y):
        return fits(x, y) and pads.query((x, y))[0] > 140 and np.hypot(*(land.sites[:, :2] - (x, y)).T).min() > 340

    for _ in range(6000):
        if len(drifts_) == 13:
            break
        spot = random.uniform(-RADIUS + 250, RADIUS - 250, 2)
        if not seen_from(spot[None], pads)[0] or not open_(*spot):
            continue
        if any(math.dist(spot, other) < 560 for other in drifts_):
            continue
        which = len(drifts_) % 3
        drifts_.append(spot)
        way = random.uniform(0, math.pi)
        for _ in range(300):
            along_, across = random.normal(0, 105), random.normal(0, 48)
            x = spot[0] + along_ * math.cos(way) - across * math.sin(way)
            y = spot[1] + along_ * math.sin(way) + across * math.cos(way)
            out = math.hypot(along_ / 105, across / 48)  # how far out in the drift, about 1 for most
            if not open_(x, y) or any(math.dist((x, y), other) < 18 + 8 * out for other in placed):
                continue
            placed.append((x, y))
            rise = [
                (land.at(x + 12, y) - land.at(x - 12, y)) / 24,
                (land.at(x, y + 12) - land.at(x, y - 12)) / 24,
            ]
            tilt = Vector((-rise[0], -rise[1], 1)).to_track_quat("Z", "Y").to_matrix().to_4x4()
            frame = Matrix.Translation((x, y, land.at(x, y) - 0.4)) @ tilt
            frame = frame @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
            size = float(np.clip(1.25 - 0.28 * out + random.uniform(-0.1, 0.1), 0.55, 1.25))
            places.add(f"Meadow{4 + which}", frame, scale=[round(size * litter.MEADOW_GROWN, 3)] * 3)
    return len(placed)


def chalk_hedges(places, land, fits, pads):
    """Hedges that follow the slope, as between the fields of chalk hills: each walks along the level of its hillside, with
    a gap here and there. Bushes are not solid."""
    random = np.random.default_rng(70)
    down, across = np.gradient(ndimage.gaussian_filter(land.height, 6), CELL)
    cell = lambda v: int(np.clip(round((v + RADIUS) / CELL), 0, len(land.height) - 1))
    lines, count = [], 0
    for _ in range(3000):
        if len(lines) == 34:
            break
        spot = random.uniform(-RADIUS + 250, RADIUS - 250, 2)
        if not seen_from(spot[None], pads)[0] or not fits(*spot):
            continue
        if any(math.dist(spot, other) < 260 for other in lines):
            continue
        lines.append(spot.copy())
        at, way = spot, None
        for step in range(int(random.integers(22, 48))):
            rise = np.array((across[cell(at[1]), cell(at[0])], down[cell(at[1]), cell(at[0])]))
            level_ = np.array((-rise[1], rise[0]))
            if np.linalg.norm(level_) < 0.03:
                level_ = way if way is not None else np.array((1.0, 0.0))
            level_ = level_ / np.linalg.norm(level_)
            if way is not None and level_ @ way < 0:
                level_ = -level_
            way = level_ if way is None else (way * 2 + level_) / np.linalg.norm(way * 2 + level_)
            at = at + way * 9
            if not fits(*at) or pads.query(at)[0] < 170:
                break
            if step % 13 in (11, 12):  # a gap, where sheep go through
                continue
            x, y = at + random.uniform(-2.5, 2.5, 2)
            frame = Matrix.Translation((x, y, land.at(x, y) - 0.8)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
            places.add(f"Brush{random.integers(1, 3)}", frame, scale=[round(float(random.uniform(2.4, 3.4)), 2)] * 3)
            count += 1
    return count


def seen_from(spots, pads):
    """Which places a pilot sees from near by: round the lifts and round the middle."""
    return (pads.query(spots)[0] < 520) | (np.hypot(*spots.T) < 1000)


def rock_lips(places, land, rock, free, fits_pads, roads):
    """Gives the flat patches of bare rock in the grass a body: a lip of rock that stands out along their upper edge, fallen blocks
    along half of their foot and gravel out into the grass. All of it is low enough that every mech steps over it."""
    random = np.random.default_rng(67)
    axis = arena_places.AXIS
    patch = ndimage.binary_opening(rock)
    rows, columns = np.nonzero(patch & ~ndimage.binary_erosion(patch) & free)
    high = ndimage.uniform_filter(land.height, 9)
    # Where cliffs are built already, nothing more goes.
    built = [(p["at"][0], -p["at"][2]) for p in places.fixed if p["piece"].startswith(("Face", "Cliff"))]
    built = cKDTree(built or [(1e6, 1e6)])
    down, across = np.gradient(land.height, CELL)
    lips, blocks, taken_lips, taken_blocks = 0, 0, [], []

    def clear(spot, taken, apart):
        return not taken or np.hypot(*(np.array(taken) - spot).T).min() > apart

    def put(piece, x, y, scale, way, sunk):
        frame = Matrix.Translation((x, y, land.at(x, y) - sunk)) @ Matrix.Rotation(way, 4, "Z")
        places.add(piece, frame, scale=[round(float(v), 3) for v in scale])

    for index in random.permutation(len(rows)):
        row, column = rows[index], columns[index]
        spot = np.array((axis[column], axis[row]))
        if fits_pads.query(spot)[0] < 170 or roads.query(spot)[0] < 45 or built.query(spot)[0] < 30:
            continue
        rise = np.array((across[row, column], down[row, column]))
        steep = np.linalg.norm(rise)
        if steep < 0.08:
            continue
        uphill = rise / steep
        way = math.atan2(uphill[1], uphill[0]) + math.pi / 2 + random.uniform(-0.2, 0.2)  # long side along the edge
        if land.height[row, column] > high[row, column] + 0.5:
            if lips < 420 and clear(spot, taken_lips, 17):
                size = random.uniform(0.17, 0.27)
                which = f"Boulder{int(random.integers(1, 7))}"
                put(which, *spot, (size, size * 0.6, size * random.uniform(0.45, 0.7)), way, 0)
                # Turf hangs over the edge of one scar, and on the next a tuft holds on to its face.
                for far, much in ((7, 2.6),) if lips % 2 else ((-5, 1.5),):
                    a, b = spot + uphill * far + random.uniform(-4, 4, 2)
                    put("Meadow1", a, b, (much * random.uniform(0.8, 1.2),) * 3, random.uniform(0, 6.28), 0.5)
                taken_lips.append(spot)
                lips += 1
        elif blocks < 300 and clear(spot, taken_blocks, 26) and random.random() < 0.6:
            size = random.uniform(0.1, 0.2)
            put(
                f"Boulder{int(random.integers(1, 7))}",
                *spot,
                (size, size * 0.8, size * 0.7),
                random.uniform(0, 6.28),
                0,
            )
            a, b = spot - uphill * random.uniform(4, 14) + random.uniform(-12, 12, 2)
            put("Meadow1", a, b, (random.uniform(1.6, 2.6),) * 3, random.uniform(0, 6.28), 0.5)
            for _ in range(3):
                a, b = spot - uphill * random.uniform(8, 30) + random.uniform(-12, 12, 2)
                put(
                    f"Rubble{random.integers(1, 4)}",
                    a,
                    b,
                    (random.uniform(0.25, 0.5),) * 3,
                    random.uniform(0, 6.28),
                    0.2,
                )
            taken_blocks.append(spot)
            blocks += 1
    print("watch_hill", lips, "rocks on the lips of rock patches,", blocks, "fallen at their feet")


def mine_ways(land):
    """Where the moss of The Crevasse is worn down to tan earth: along every road, under each town, and on a way from each town
    to the nearest road, so the places read as one network from the air. The edges are ragged."""
    axis = np.linspace(-RADIUS, RADIUS, len(land["h"]))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(x.shape, size, seed)
    ragged = noise(60, 101) * 5 + noise(18, 102) * 3
    points, roads = np.c_[x.ravel(), y.ravel()], land["roads"]
    worn = cKDTree(roads[:, :2]).query(points, workers=-1)[0].reshape(x.shape) + ragged < 26
    tracks_ = []
    for at_x, at_y, turned, left, front, right, back in land["yards"]:
        c, s = np.cos(turned), np.sin(turned)
        u, v = (x - at_x) * c + (y - at_y) * s, (y - at_y) * c - (x - at_x) * s
        apron = 18  # the trodden ground reaches 45 studs of the game past what stands on it
        u = (u - (left + right) / 2) / ((right - left) * 0.5 + apron)
        v = (v - (front + back) / 2) / ((back - front) * 0.5 + apron)
        worn |= u**4 + v**4 + noise(30, 103) * 0.22 + noise(10, 104) * 0.12 < 1
        goal = roads[np.hypot(roads[:, 0] - at_x, roads[:, 1] - at_y).argmin(), :2]
        if np.hypot(*(goal - (at_x, at_y))) < 800:
            share = np.linspace(0, 1, 120)[:, None]
            bend = np.array((at_y - goal[1], goal[0] - at_x)) * 0.12
            tracks_.append((at_x, at_y) + share * (goal - (at_x, at_y)) + np.sin(share * np.pi) * bend)
    if tracks_:
        near = cKDTree(np.concatenate(tracks_)).query(points, workers=-1)[0].reshape(x.shape)
        worn |= near + ragged < 18
    return worn


def mine_growth(places, land, faces, kind, free):
    """What grows and lies in The Crevasse where the ground changes: at the feet of its rocks, along the edges of its worn ways
    and most of all where a lift looks. Each group has tufts of grass, cushions of moss and broken stones in three sizes, and every
    fifth one at a rock has small crystals, so they hide the hard lines and don't lie evenly."""
    random = np.random.default_rng(64)
    axis = arena_places.AXIS
    across, along = np.meshgrid(axis, axis)
    way = np.pad((kind == arena_export.ROAD) | (kind == arena_export.RUT), ((0, 1), (0, 1)))
    rim = ndimage.binary_dilation(way, iterations=3) & ~way
    foot = (ndimage.maximum_filter(land.height, 15) - land.height > 34) & ~way
    open_ = free & (land.slope < 20) & (np.hypot(across, along) < RADIUS - 90)
    for x, y in land.pads:
        open_ &= np.maximum(np.abs(across - x), np.abs(along - y)) > 112
    for x, y, *_ in land.sites:
        open_ &= np.hypot(across - x, along - y) > 282
    seen = np.zeros(open_.shape, bool)
    for (x, y), turned in zip(land.pads, faces):
        off = np.abs((np.degrees(np.arctan2(along - y, across - x)) - turned + 180) % 360 - 180)
        seen |= (off < 45) & (np.hypot(across - x, along - y) < 520)

    def put(piece, x, y, scale, sunk=0.3):
        if over_lift(land.pads, faces, x, y, 14):
            return
        frame = Matrix.Translation((x, y, land.at(x, y) - sunk)) @ Matrix.Rotation(random.uniform(0, 6.28), 4, "Z")
        places.add(piece, frame, scale=[round(float(v), 3) for v in scale])

    def beside(x, y, far):
        way_, out = random.uniform(0, 6.28), random.uniform(0.35, 1) * far
        return x + out * math.cos(way_), y + out * math.sin(way_)

    taken, crystals = [], []
    for where, count in ((open_ & foot & seen, 170), (open_ & rim & seen, 110), (open_ & foot, 130), (open_ & rim, 60)):
        spots, found = np.argwhere(where), 0
        for row, column in spots[random.permutation(len(spots))]:
            x, y = axis[column], axis[row]
            if found == count:
                break
            if taken and np.hypot(*(np.array(taken) - (x, y)).T).min() < 34:
                continue
            taken.append((x, y))
            found += 1
            for name_ in ("Grass1", "Grass2"):  # yellow grass and teal bushes
                put(name_, *beside(x, y, 14), (random.uniform(3.4, 5.0),) * 3)
            wide = random.uniform(3.2, 5.6)
            put(f"Brush{random.integers(1, 3)}", *beside(x, y, 12), (wide, wide, wide * 0.45), 0.8)  # a cushion of moss
            for size in (random.uniform(1.5, 2.1), random.uniform(0.8, 1.2), random.uniform(0.4, 0.65)):
                put(f"Rubble{random.integers(1, 4)}", *beside(x, y, 18), (size,) * 3)
            if foot[row, column] and found % 5 == 0:
                for turn_ in range(3):
                    a, b = beside(x, y, 10)
                    size = random.uniform(0.13, 0.19) if turn_ == 0 else random.uniform(0.07, 0.11)
                    if not over_lift(land.pads, faces, a, b, 14):
                        frame = Matrix.Translation((a, b, land.at(a, b) - 1.5)) @ Matrix.Rotation(
                            random.uniform(0, 6.28), 4, "Z"
                        )
                        crystals.append(S.entry(f"Tree:crystal:{random.integers(5)}", frame, "tree", (size,) * 3))
    print("crevasse", len(taken), "groups at rocks and ways,", len(crystals), "small crystals")
    return crystals


def five_shapes(trees):
    """The Crevasse has five shapes of crystal clusters, and which one a place gets hangs on where it is."""
    for thing in trees:
        if thing["piece"].startswith("Tree:crystal:"):
            x, y = thing["at"][:2]
            thing["piece"] = f"Tree:crystal:{int(abs(x * 7.3 + y * 3.1)) % 5}"


def fill(name, land, kinds):
    """Takes what pack.py gives to arena_export.py, and gives it back with the dunes and the way each lift looks. `kinds` are the
    materials and colors of the ground. Everything else goes into <map>/open.json."""
    run = folders.run(name)
    with open(run + "fixed.json") as file:
        fixed = json.load(file)
    varied(fixed, name)
    five_shapes(fixed)
    if name == "watch_hill":
        land["roads"] = one_track(land["roads"])
        fixed = [thing for thing in fixed if not thing.get("cover")]
        chalk_trees(fixed)
    solids = np.load(run + "solids.npy")
    things = around(fixed, solids)
    rest, grid = solids[len(S.LC) :], S.Now.grid
    for circles in S.solid_things(fixed):
        grid = S.raster(circles, grid)
    S.add(rest)
    S.keep(rest)
    S.hard.append(rest)
    second = land.get("second", np.zeros(land["h"].shape, bool))
    liquid = (LOOKS[name]["second"] or [None])[0] in ("water", "lava", "acid")
    wet = ndimage.binary_dilation(second, iterations=5)
    lake = wet & liquid
    land["h"], land["slope"] = dunes(land, disks(things), wet)
    land["earth"] = np.zeros(land["h"].shape, bool)
    np.savez(run + "land.npz", **land)

    ground = arena_places.Land(run + "land.npz")
    seen = copy.copy(ground)
    # Many lifts of these maps stand behind rocks, and along the stands is where they see farthest.
    seen.inward, seen.aside = 2.0, 70
    seen.height = footing.raised(ground.height, solids)
    # What a dead mech blocks is measured as mixes.py does it.
    sides = lambda box: (box[4] - box[0], box[2] - box[0], box[1] - box[0])
    seen.circles = lambda boxes: S.covering((box[0], sides(box), False) for box in boxes).tolist()
    middle = arena_places.boxes(S.lm, S.LM).reshape(-1, 3)
    x, y = (middle[:, :2].min(0) + middle[:, :2].max(0)) / 2
    wide = max(330, np.percentile(np.hypot(middle[:, 0] - x, middle[:, 1] - y), 90))
    goals = [(x, y, middle[:, 2].max(), wide, LANDMARK_SEEN)]
    goals += [(x, y, z + 92, 170, arena_places.NEAR_ENOUGH) for x, y, z, *_ in ground.sites]
    # A lift that shows neither a wreck nor the landmark gets a dead mech to look at.
    robots = Places(seen, grid)
    arena_places.put_robots(robots, goals)
    for place in robots.fixed:
        place["at"][1] -= scars.SUNK
    things = np.concatenate(
        [things, *([(x, y, scars.CRATER)] for x, y in ((p["at"][0], -p["at"][2]) for p in robots.fixed))]
    )
    # The share of each way's first view that is rock or a scrap wall within 600 studs of the game.
    stands = arena_places.with_pieces(ground, [t for t in fixed if t["kind"] in ("wall", "boulder")]).astype(float)
    back, up = float(arena_places.CAMERA_BACK), float(arena_places.CAMERA_UP)
    walls = [sight.walls(stands, x, y, arena_places.WAYS, back, up, 240.0) for x, y in ground.pads]
    land["faces"] = np.array(
        arena_places.look(seen, [arena_places.game(place) for place in robots.fixed], goals, walls), float
    )
    if name == "caldera":
        lava.ponds(land, things, solids)
        second = land["second"]
        wet = ndimage.binary_dilation(second, iterations=5)
        lake = wet & liquid
        land["shore"] = bank(second)
    land["h"], land["slope"] = level(land)
    if name == "watch_hill":
        cover_rocks(land, robots, solids, fixed)
        things = np.concatenate([things, [(*t["at"][:2], 56 * t["scale"][0]) for t in fixed if t.get("cover")]])
    if name == "glacier":
        ridge = drifts(land, land["second"])
        land["h"], land["slope"] = land["h"] + 3.4 * ridge, land["slope"]
        zones = snow_zones(land, ridge, land["second"])
        land["stains"] = np.where(land["stains"] == 0, zones, land["stains"]).astype(np.uint8)
    for thing in fixed:
        if thing["kind"] == "tree":
            thing["at"][2] = round(float(S.at(land["h"], *thing["at"][:2])) - 2, 2)
    if name == "fairground":  # a giant's fist lies deep in the earth, and doesn't balance on its wrist
        for thing in fixed:
            if thing["piece"] == "giant_hand":
                thing["at"][2] = round(float(S.at(land["h"], *thing["at"][:2])) - 26, 2)
    if name == "glacier":
        sized(fixed)
    with open(run + "fixed.json", "w") as file:
        json.dump(fixed, file, separators=(",", ":"))
    land["h"], land["slope"] = ruts(land, disks(things) | lake)
    stand = [
        (thing["piece"], frame_of(thing))
        for thing in fixed + [upright(place) for place in robots.fixed]
        if thing["kind"] == "wall"
    ]
    land["h"], land["slope"] = raise_to(land, footing.earth(land["h"], stand))
    mechs = [frame_of(upright(place)) for place in robots.fixed]
    dug = scars.dig(land["h"], mechs, land["pads"], land["sites"], wet)
    if name in DRY:
        dug = np.maximum(dug, np.minimum(land["h"], DRY[name]))
    slope = np.degrees(np.arctan(np.hypot(*np.gradient(dug, CELL))))
    land["h"], land["slope"] = dug, np.where(dug != land["h"], slope, land["slope"])
    uneven = [np.ptp(land["h"][place][away < 76]) * arena_export.GROW for place, away in under_lifts(land)]
    assert max(uneven) < UNEVEN, f"no level ground under the lifts {np.flatnonzero(np.array(uneven) >= UNEVEN)}"
    if name in DRY:
        for what in ("pads", "sites"):
            rows, columns = (np.rint((land[what][:, axis] + RADIUS) / CELL).astype(int) for axis in (1, 0))
            under = np.flatnonzero(land["h"][rows, columns] < DRY[name] - 1)
            assert not len(under), f"the {what} {under} stand in water, lava or acid"
    np.savez(run + "land.npz", **land)
    ground = arena_places.Land(run + "land.npz")

    # What stands in a stop of the show gets no stones, plants or footprints under it.
    around_lifts = [(x, y, 74 * 1.42) for x, y in ground.pads] + [(x, y, 292) for x, y, *_ in ground.sites]
    placed, wide, land["yards"], trails = put_stops(
        name, ground, land["faces"], solids, ~(disks(things, 8) | disks(around_lifts) | wet)
    )
    np.savez(run + "land.npz", **land)
    if placed:
        things = np.concatenate([things, [(*frame.translation.xy, wide - 6) for _, frame in placed]])
    trees = [thing["at"][:2] for thing in fixed if thing["kind"] == "tree"]
    groves = put_groves(name, ground, land["faces"], solids, ~(disks(things, 12) | disks(around_lifts) | wet), trees)
    if name == "glacier":
        sized(groves)
    if name == "fairground":
        everywhere = [thing for thing in fixed if thing["kind"] == "tree"] + groves
        rest_ = disks(around([thing for thing in fixed if thing["kind"] != "tree"], solids), 8)
        stops_ = disks([(*frame.translation.xy, wide) for _, frame in placed])
        copses(
            everywhere,
            ground,
            (ground.road > ROAD_EDGE + 14) & (ground.slope < 25) & ~(wet | rest_ | stops_ | disks(around_lifts)),
        )
        with open(run + "fixed.json", "w") as file:
            json.dump(fixed, file, separators=(",", ":"))
    if groves:
        things = np.concatenate([things, [(*tree["at"][:2], 9) for tree in groves]])
    reefs = []
    if name == "dry_dock":
        low, reefs = wreckage(ground, land["faces"], ~(disks(things, 14) | disks(around_lifts) | wet))
        groves += low
        if reefs:
            things = np.concatenate([things, [(a, b, 56) for a, b in reefs]])
    heaps = []
    if name == "slag_works":
        around_all = disks(things, 50) | disks(around_lifts, 110)
        land["stains"], heaps = spill(land, second, land["yards"], around_all)
        groups = leftovers(land | {"pads": ground.pads}, second, around_all | disks([(x, y, 45) for x, y in heaps]))
        np.savez(run + "land.npz", **land)
        things = np.concatenate([things, [(x, y, 34) for x, y in heaps]])
    if name == "crevasse":  # tan ways along the roads, under each town and from it to the road, over the moss
        land["stains"] = np.where(mine_ways(land)[:-1, :-1], arena_export.ROAD, land["stains"]).astype(np.uint8)
        np.savez(run + "land.npz", **land)
    places, dry = Places(ground), ~disks(things, 14)
    middles = arena_export.middles
    kind = arena_export.paint(
        middles(ground.height),
        middles(ground.slope),
        ground.roads,
        middles(second.astype(float)) >= 0.5 if second.any() else None,
        lifts=np.c_[ground.pads, land["faces"]],
        shore=land.get("shore"),
        blown=land["blown"],
        yards=land["yards"],
        stains=land.get("stains"),
        meadow="meadow" in land,
        sites=ground.sites,
    )
    code = lambda color: "#" + "".join(f"{round(v):02x}" for v in color)
    grounds = {index: (kinds[index][0], code(kinds[index][1])) for index in (0, 1, 2, 3, 8)}
    if not liquid and name != "glacier":  # nobody leaves footprints in ice
        grounds[arena_export.SECOND] = (kinds[7][0], code(kinds[7][1]))
    arena_places.put_tracks(places, land["faces"], kind, grounds, dry & ~lake, pure=0.6, uneven=0.15)
    for x, y, way in trails:
        places.add("Footprints", Matrix.Translation((x, y, ground.at(x, y))) @ Matrix.Rotation(way, 4, "Z"))
    # The tongues of a burnt spot look like black shards of glass on these pale roads.
    places.fixed = [place for place in places.fixed if place["piece"] != "Scorch"]
    if name == "slag_works":
        leave(places, groups)
    random = np.random.default_rng(84)
    for x, y in heaps:
        heap(places, x, y, random)
    if name == "slag_works":
        broken_banks(places, wet & liquid, second, disks(around_lifts, 20) | (land["road"] > ROAD_EDGE), random)
        # The dead trees in unlike sizes and in four shapes.
        for thing in fixed:
            if thing["kind"] == "tree":
                x, y = thing["at"][:2]
                thing["scale"] = [(0.12, 0.16, 0.2, 0.24, 0.28)[int(abs(x * 7.3 + y * 3.1)) % 5]] * 3
                thing["piece"] = f"Tree:crusted:{(0, 0, 1, 1, 2, 3)[int(abs(x * 2.9 + y * 5.7)) % 6]}"
        gathered_trees(fixed, ground, wet & liquid)
        with open(run + "fixed.json", "w") as file:
            json.dump(fixed, file, separators=(",", ":"))

    def bare_at(x, y):
        row, column = (int(round((v + arena_places.RADIUS) / arena_places.CELL)) for v in (y, x))
        return dry[row, column] and not wet[row, column] and not over_lift(ground.pads, land["faces"], x, y, 30)

    if name == "fairground":  # lavender along the rows of its fields: the straw of a clump in the color of the fields
        lifts = np.c_[ground.pads, land["faces"]]
        fields = arena_export.paint(  # as it will be in the game
            middles(ground.height),
            middles(ground.slope),
            ground.roads,
            middles(second.astype(float)) >= 0.5,
            lifts=np.c_[ground.pads, land["faces"]],
            shore=land.get("shore"),
            blown=land["blown"],
            yards=land["yards"],
            meadow=True,
            sites=ground.sites,
            own=True,
        )
        for x, y, way, size, which in lavender.beds(fields, arena_export.DUST, lifts, ground.sites):
            # It lies as the ground does, or its far side hovers over a slope.
            rise = [
                (ground.at(x + 12, y) - ground.at(x - 12, y)) / 24,
                (ground.at(x, y + 12) - ground.at(x, y - 12)) / 24,
            ]
            tilt = Vector((-rise[0], -rise[1], 1)).to_track_quat("Z", "Y").to_matrix().to_4x4()
            frame = Matrix.Translation((x, y, ground.at(x, y) - 0.2)) @ tilt @ Matrix.Rotation(way, 4, "Z")
            places.add(f"Meadow{4 + which}", frame, scale=[round(size * litter.MEADOW_GROWN, 3)] * 3)
        # Two shapes of low bushes at the feet of the little trees.
        for thing in [thing for thing in fixed if thing["kind"] == "tree"] + groves:
            x, y = thing["at"][:2]
            for k in range(2):
                way = x * 0.7 + y * 1.3 + k * 2.6
                a, b = x + 9 * math.cos(way), y + 9 * math.sin(way)
                if bare_at(a, b):
                    frame = Matrix.Translation((a, b, ground.at(a, b) - 0.5)) @ Matrix.Rotation(way, 4, "Z")
                    places.add(f"Brush{k + 1}", frame, scale=[1.6 + 0.5 * k] * 3)
    arena_places.put_road_stones(places, land["faces"], kind)
    arena_places.put_fallen(places, blocks=(), free=dry & ~wet)
    # Close beside a lift, too: bare terrain there was a blurred wall over half of the first view.
    arena_places.put_cliffs(places, dry, 108)
    near = [(x, y, far + 34) for x, y, far in things] + [(x, y, 290) for x, y, *_ in ground.sites]
    near += [(x, y, 80) for x, y in ground.pads] + [(p["at"][0], -p["at"][2], 20) for p in places.fixed]
    stones = arena_places.put_stones(ground, near, dry & ~lake, most=420)
    for index, (x, y, z, turned, size, which) in enumerate(stones):
        places.add(f"Rubble{which}", Matrix.Translation((x, y, z)) @ turned, scale=[round(size, 3)] * 3)
        if index % 4 == 0:  # with a boulder that every mech steps over
            way, radius = index * 2.4, 7 + index % 6
            px, py = x + 26 * math.cos(way), y + 26 * math.sin(way)
            frame = Matrix.Translation((px, py, ground.at(px, py) + radius * 0.3)) @ Matrix.Rotation(way, 4, "Z")
            scale = [round(radius / 50, 3), round(radius / 62, 3), round(radius / 54, 3)]
            places.add(f"Boulder{index // 4 % 6 + 1}", frame, scale=scale)

    def bare(x, y):
        row, column = (int(round((v + arena_places.RADIUS) / arena_places.CELL)) for v in (y, x))
        return not wet[row, column] and not over_lift(ground.pads, land["faces"], x, y, 30)

    standing_ = [(thing["piece"], frame_of(thing)) for thing in fixed if thing["kind"] == "wall"]
    scars.litter(places, ground, mechs, standing_, stones, bare)
    boulders = fixed + [upright(place) for place in places.fixed]
    boulder_feet(places, ground, land["faces"], [b for b in boulders if b["piece"].startswith("Boulder")], bare)
    trees = () if name in NO_DEAD_TREES else ("DeadTree1", "DeadTree2")
    plantable = dry & ~wet
    # No tufts on the narrow ledges and rims of cliffs, where they seem to hang in the air. The Crevasse is all narrow valleys.
    most = 20 if name == "crevasse" else 30
    plantable &= ndimage.maximum_filter(ground.height, 13) - ndimage.minimum_filter(ground.height, 13) < most
    plants = {"trees": trees, "free": plantable, "patches": PATCHES[name], "agaves": name == "dry_dock"}
    arena_places.put_plants(places, land["faces"], kind, PLANTS.get(name, 420), **plants)
    for place in places.fixed:  # from a lift, plants of their drawn size were specks
        if place["piece"].startswith(("Grass", "Brush", "Scrub")):
            place["scale"] = [round(v * GROWTH, 3) for v in place["scale"]]
    if PATCHES[name] >= 200:
        verges(places, ground, land["faces"], kind, plantable, second)
    # The long strips of a patch reach further than the groups that put_plants keeps away from the lifts.
    places.fixed = [
        place
        for place in places.fixed
        if not place["piece"].startswith("Scrub")
        or not over_lift(ground.pads, land["faces"], place["at"][0], -place["at"][2], STRIP * place["scale"][0])
    ]
    put_edges(name, places, land["faces"], kind, plantable)
    if name == "crevasse":
        groves += mine_growth(places, ground, land["faces"], kind, plantable)
    if name == "glacier" and second.any():
        ice_rim(places, second, land["faces"])
    # Nobody leaves footprints in ice. Salt takes them.
    before = sum(place["piece"] != "Footprints" for place in places.fixed)
    craters = wear(places, ground, land["faces"], kind, grounds, dry & ~(wet if name == "glacier" else lake))
    if name == "glacier":
        thicker(places)
        snow_groups(places, ground, dry & ~wet & ~disks(things, 40))
        if second.any():
            frozen_in(places, robots.fixed, second)
    # The dead mechs' come last: pack.py paints over the stains of some maps, but not over craters.
    land["craters"] = np.concatenate([craters, scars.marks(mechs)])
    # Banks of thrown earth are parts, which Roblox draws paler than the ground around them: from a lift they were a dashed line of
    # beige bars, like paint on a road.
    places.fixed = [place for place in places.fixed if not place["piece"].startswith("Bank")]
    print(name, sum(place["piece"] != "Footprints" for place in places.fixed) - before, "parts of craters and stones")
    if name == "dry_dock":
        anchors = [(t["at"][0], t["at"][1], 48 * t["scale"][0]) for t in fixed if t["piece"].startswith("Boulder")]
        anchors += [(p["at"][0], -p["at"][2], 24) for p in robots.fixed]
        anchors += [(a, b, 30) for a, b in reefs] + [(*t["at"][:2], 8) for t in groves]
        gathered(places, ground, anchors)
        standing_ = [(x, y, far + 8) for x, y, far in things] + [(x, y, 250) for x, y, *_ in ground.sites]
        saltpans(land, standing_, ground.pads)
        groves += reefs_at_shores(places, land, ground, standing_)
        rows = lambda p: int(np.clip((p + RADIUS) / CELL, 0, len(arena_places.AXIS) - 1))
        places.fixed = [
            p
            for p in places.fixed
            if not p["piece"].startswith(("Grass", "Brush", "Scrub"))
            or not land["second"][rows(-p["at"][2]), rows(p["at"][0])]
        ]
    np.savez(run + "land.npz", **land)
    # The footprints are part of the ground, so they go where arena_export.py takes them from.
    with open(run + "prints.json", "w") as file:
        json.dump({"prints": arena_places.prints_of([arena_places.game(place) for place in places.fixed])[1]}, file)
    if name == "watch_hill":
        boulders = [(*t["at"][:2], t["scale"][0]) for t in fixed if t["piece"].startswith("Boulder")]
        trees = [t["at"][:2] for t in fixed + groves if t["kind"] == "tree"]
        chalk_green(places, ground, kind, dry & ~wet, boulders, trees)
        fixed = [t for t in fixed if min(math.dist(t["at"][:2], spot) for spot in NARROW) > 3]
        with open(run + "fixed.json", "w") as file:
            json.dump(fixed, file, separators=(",", ":"))
    if name == "crevasse":
        # Quarry at site 0, third quarter turn, squeezes the route from lift 5 to 8.
        # Leave room south of the quarry after dressing so the other groups stay put.
        fixed = [t for t in fixed if not (t["piece"] == "Boulder4" and math.dist(t["at"][:2], (-452, 988)) < 1)]
        with open(run + "fixed.json", "w") as file:
            json.dump(fixed, file, separators=(",", ":"))
    # Past the rim there is no ground in Roblox, and wrecks.luau stops at a stone with none under it.
    places.fixed = [thing for thing in places.fixed if math.hypot(thing["at"][0], thing["at"][2]) < RADIUS - 60]
    stands = [place for place in robots.fixed + places.fixed if place["piece"] != "Footprints"]
    listed = [upright(place) for place in stands] + [S.entry(piece, frame, "stop") for piece, frame in placed] + groves
    five_shapes(groves)
    with open(run + "open.json", "w") as file:
        json.dump(listed, file, separators=(",", ":"))
    print(name, len(robots.fixed), "dead mechs and", len(places.fixed), "things on the open ground")
    return land
