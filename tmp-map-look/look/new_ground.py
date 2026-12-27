"""Where each picture of ground_tiles.py lies on Dry Dock, and how that looks: python3 new_ground.py <views> <out.jpg> [studs of a tile]
draws today's picture, the look without tiles and the look with tiles below each other. Nothing here needs Studio."""

import json
import sys

import ground_tiles
from ground_tiles import NAMES, SIZE
from stage import *

SAND, DRY, SALT, RIM, GRAVEL, ROAD, CLIFF, YARD = range(8)
# The kinds of arena_export.py that keep their ground: roads, ruts, prints, rock and painted shade.
OLD = dict(road=(2, 3, 13), rock=(4,), shade=(11, 12))
CELL = 10
# The ground of each place, in the order of the sites: antennas, car stacks, town, tank farm, building site, power plant, containers, trains, quarry
# and robot wreck.
PLACES = (RIM, YARD, RIM, ROAD, YARD, YARD, ROAD, GRAVEL, GRAVEL, YARD)


def spots(shape):
    axis = (np.arange(shape[0]) + 0.5) * CELL - shape[0] * CELL / 2
    x, y = np.meshgrid(axis, axis)
    return np.c_[x.ravel(), y.ravel(), np.zeros(x.size)].astype("f4")


# The dried sea of specs/dry_dock.py: its middle line from west to east and half its width, in studs of the game.
PAN = np.array([(-1900, 420), (-700, 480), (500, 60), (1700, -520)]) * 2.5, np.array([560, 900, 960, 560]) * 1.25


def off_the_pan(x, y):
    """How far each place lies outside the dried sea, in studs. Less than 0 is inside."""
    t = np.linspace(0, 1, 400)
    line = np.stack([np.interp(t * 3, range(4), PAN[0][:, i]) for i in (0, 1)], 1)
    line = nd.gaussian_filter1d(line, 30, axis=0, mode="nearest")
    half = np.interp(t * 3, range(4), PAN[1])
    from scipy.spatial import cKDTree

    far, at = cKDTree(line).query(np.stack([x, y], -1), workers=-1)
    return far - half[at]


def calm_edges(kinds, keep, size=5, times=2):
    """Each cell takes the kind that most cells around it have. Single cells of another kind look like broken pixels from far away."""
    for _ in range(times):
        share = np.stack([nd.uniform_filter((kinds == k).astype("f4"), size) for k in range(5)])
        kinds = np.where(keep, kinds, share.argmax(0).astype("u1"))
    return kinds


def camps(x, y, roads):
    """The trodden ground around the small places between the big ones, and a path from each to the nearest road. Without it, houses and cranes looked
    as if somebody had put them down on empty sand."""
    from scipy.spatial import cKDTree

    with open(os.environ.get("ARENAS_OUT", "/home/user/w/build") + "/dry_dock/pieces.json") as file:
        pieces = json.load(file)
    small = {model["name"]: model.get("small") or [] for model in pieces["models"]}
    things, ways = [], []
    for place in pieces["fixed"]:
        if not place["piece"].startswith(("Stop", "NeedlesEyeCamp")) or not small.get(place["piece"]):
            continue
        spot = np.array([thing["at"][:3] for thing in small[place["piece"]]]) @ np.array(place["at"][3:]).reshape(3, 3).T + place["at"][:3]
        things.append(spot[:, [0, 2]] * [1, -1])
        middle = things[-1].mean(0)
        end = roads[np.linalg.norm(roads - middle, axis=1).argmin()]
        ways.append(np.linspace(middle, end, max(int(np.linalg.norm(end - middle) / 10), 2)))
    at = np.stack([x, y], -1)
    return cKDTree(np.concatenate(things)).query(at, workers=-1)[0], cKDTree(np.concatenate(ways)).query(at, workers=-1)[0]


def worn(old, x, y, rock):
    """The roads and the yards of the places, from the lines that the map was made with. The drawing also calls whole fields far from any road by
    that name, and from the air those hid where the ways go."""
    from scipy.spatial import cKDTree

    land = np.load(os.environ.get("ARENAS_OUT", "/home/user/w/build") + "/dry_dock/land.npz")
    one = lambda s, seed: vnoise(np.stack([x.ravel(), y.ravel(), 0 * x.ravel()], 1).astype("f4"), s, s, s, seed).reshape(old.shape)
    at = np.stack([x + 14 * one(90, 401), y + 14 * one(90, 402)], -1)
    roads = land["roads"][:, :2] * 2.5
    # The six roads that lead to the arch or past it are wide, so that the ways are plain from the air. The others are half as wide.
    ends = np.r_[0, np.nonzero(np.linalg.norm(np.diff(roads, axis=0), axis=1) > 100)[0] + 1, len(roads)]
    wide = np.concatenate([np.full(b - a, np.hypot(*roads[a:b].T).min() < 3500) for a, b in zip(ends[:-1], ends[1:])])
    far = np.minimum(cKDTree(roads[wide]).query(at, workers=-1)[0] - 118, cKDTree(roads[~wide]).query(at, workers=-1)[0] - 60)
    # Four roads ended in the salt around the arch. One now runs through it, and the other two join that.
    through = [((-100, 1100), (50, -1000)), ((-1250, 450), (-80, 950)), ((1400, -500), (40, -800))]
    through = np.concatenate([np.linspace(a, b, 200) for a, b in through])
    far = np.minimum(far, cKDTree(through).query(at, workers=-1)[0] - 95)
    way = far < 14 * one(60, 403)
    thing, path = camps(x, y, roads)
    way |= (thing < 62 + 24 * one(70, 404)) | (path < 34 + 10 * one(60, 405))
    # Each lift has a way to the next road, or its worn ground ends in the sand like a spot.
    pads = land["pads"][:, :2] * 2.5
    ends = roads[cKDTree(roads).query(pads)[1]]
    leads = np.concatenate([np.linspace(a, b, max(int(np.linalg.norm(b - a) / 10), 2)) for a, b in zip(pads, ends)])
    way |= cKDTree(leads).query(at, workers=-1)[0] < 62 + 14 * one(60, 406)
    yard = cKDTree(land["sites"][:, :2] * 2.5).query(at, workers=-1)[0] + 90 * one(260, 81) + 35 * one(80, 82) < 520
    pad = cKDTree(land["pads"][:, :2] * 2.5).query(at, workers=-1)[0] < 235 + 40 * one(110, 407)
    drawn = np.isin(old, OLD["road"])
    return (way | yard | pad | (drawn & (far < 75))) & ~rock, yard & ~rock


def lay_out(old, height, foot, look):
    """The new kinds of ground for each cell of the map (rows from the south). One large pan of salt lies in the bed of the dried sea around the
    arch, as in the design doc, with a few small ones around it. Large shapes that a pilot can name, instead of patches everywhere."""
    p = spots(old.shape)
    one = lambda s, seed: vnoise(p, s, s, s, seed).reshape(old.shape)
    h = nd.zoom(height, old.shape[0] / height.shape[0], order=1)
    gy, gx = np.gradient(nd.gaussian_filter(h, 1), CELL)
    flat = 1 / np.sqrt(1 + gx * gx + gy * gy)
    near = nd.zoom(foot, old.shape[0] / foot.shape[0], order=1)
    x, y = p[:, 0].reshape(old.shape), p[:, 1].reshape(old.shape)
    rock = np.isin(old, OLD["rock"])
    road, yard = worn(old, x, y, rock)
    near = np.minimum(near, nd.distance_transform_edt(~nd.binary_opening(rock, iterations=2)) * CELL)
    out = np.full(old.shape, SAND, "u1")
    out[one(620, 14) * 0.8 + one(170, 15) * 0.4 > 0.34] = DRY
    # Under 0 is salt. Bays and tongues at two sizes; the feet of rocks push the salt back, so they stand on islands of sand.
    shore = off_the_pan(x, y) + 210 * one(620, 1) + 70 * one(190, 11) + np.clip(150 - near, 0, 150) * 1.6
    ponds = 260 - 900 * (one(900, 3) * 0.75 + one(340, 12) * 0.35 - 0.12) + np.clip(170 - near, 0, 170) * 2
    shore = np.minimum(shore, np.where(off_the_pan(x, y) > 700, ponds, 1e4))
    shore += np.clip(0.985 - flat, 0, 1) * 9000
    out[shore < 90 + 30 * one(120, 13)] = RIM
    out[shore < 0] = SALT
    # Stones lie at the feet of rocks and cliffs, further out in tongues.
    out[near < (44 + 44 * one(120, 234) + 12 * one(40, 235)) * look.get("reach", 1)] = GRAVEL
    out = calm_edges(out, rock)
    out[road] = ROAD
    if look.get("yards"):  # a number of its own, which the pictures of the quick tool do not know
        # From the air the places looked alike. Now a machine hall stands on brown earth, a town on pale dust and a quarry on broken stone.
        sites = np.load(os.environ.get("ARENAS_OUT", "/home/user/w/build") + "/dry_dock/land.npz")["sites"][:, :2] * 2.5
        which = np.hypot(x[..., None] - sites[:, 0], y[..., None] - sites[:, 1]).argmin(-1)
        out[yard] = np.array(PLACES, "u1")[which][yard]
    out[rock] = CLIFF
    return out


class Sheet:
    """The tiles with smaller copies for far away, as Roblox keeps them."""

    def __init__(self, made):
        self.levels = []
        a = np.stack([np.dstack([made[n][0], made[n][1]]) for n in NAMES]).astype("f4")
        while a.shape[1] >= 4:
            self.levels.append(a)
            a = (a[:, ::2, ::2] + a[:, 1::2, ::2] + a[:, ::2, 1::2] + a[:, 1::2, 1::2]) / 4

    def at(self, kind, x, y, foot, wide):
        level = np.clip(np.log2(np.maximum(foot * SIZE / wide, 1e-3)), 0, len(self.levels) - 1.001)
        low = level.astype(int)
        out = np.zeros((len(x), 4), "f4")
        for i in np.unique(low):
            m = np.nonzero(low == i)[0]
            for j, share in ((i, 1 - (level[m] - i)), (i + 1, level[m] - i)):
                a = self.levels[j]
                n = a.shape[1]
                u, v = x[m] / wide * n - 0.5, y[m] / wide * n - 0.5
                X, Y = np.floor(u).astype(int), np.floor(v).astype(int)
                fu, fv = (u - X)[:, None], (v - Y)[:, None]
                g = lambda dx, dy: a[kind[m], (Y + dy) % n, (X + dx) % n]
                b = (g(0, 0) * (1 - fu) + g(1, 0) * fu) * (1 - fv) + (g(0, 1) * (1 - fu) + g(1, 1) * fu) * fv
                out[m] += b * share[:, None].astype("f4")
        return out


def organic(sheet, kind, p, foot, wide):
    """Roblox's pattern Organic: the picture lies in patches that are moved against each other and fade into the next, so no copy stands
    beside its twin."""
    size = wide * 0.5
    w = p[:, :2] / size
    base = np.floor(w).astype(int)
    out, total = 0, 0
    for i in range(2):
        for j in range(2):
            c = base + [i, j]
            f = np.abs(w - c)
            share = (np.clip(1 - f[:, 0], 0, 1) * np.clip(1 - f[:, 1], 0, 1)) ** 4
            r = np.sin(c[:, 0] * 127.1 + c[:, 1] * 311.7) * 43758.5
            t = np.sin(c[:, 0] * 269.5 + c[:, 1] * 183.3) * 43758.5
            out = out + sheet.at(kind, p[:, 0] + (r % 1) * wide, p[:, 1] + (t % 1) * wide, foot, wide) * share[:, None]
            total = total + share
    return out / total[:, None]


def kinds_at(ground, p, mix, wind):
    """The kind of each cell of 4 studs as arena_ground.luau picks it, for the four cells around each place, with their weights: Roblox
    fades one material into the next over one cell."""
    n = ground.shape[0]
    a = p[:, :2] / 4 - 0.5
    lo = np.floor(a).astype(int)
    f = a - lo
    out = []
    for i in range(2):
        for j in range(2):
            c = (lo + [i, j]).astype("f4") * 4 + 2
            c3 = np.c_[c, np.zeros(len(c))].astype("f4")
            here = lambda s, seed: vnoise(c3, s, s, s, seed) * 0.5
            x = c[:, 0] + here(5.6, 301) * mix + here(60, 303) * wind
            y = c[:, 1] + here(5.6, 302) * mix + here(60, 304) * wind
            cell = lambda x, y: ground[
                np.clip((y / CELL + n / 2).astype(int), 0, n - 1), np.clip((x / CELL + n / 2).astype(int), 0, n - 1)
            ]
            own, near = cell(c[:, 0], c[:, 1]), cell(x, y)
            k = np.where((own < ROAD) & (near < ROAD), near, own)
            out.append((k, (f[:, 0] if i else 1 - f[:, 0]) * (f[:, 1] if j else 1 - f[:, 1])))
    return out


def tiled(v, look, sheet, ground, shade, wide=240, pattern="regular", mix=5, wind=36):
    k = {**BASE, **look}
    D, h, use = paint(v, look)
    i = np.nonzero(v.mask("ground").ravel())[0]
    p, n, foot = v.P.reshape(-1, 3)[i], v.N.reshape(-1, 3)[i], v.foot.ravel()[i]
    pick = organic if pattern == "organic" else lambda s, kind, p, f, w: s.at(kind, p[:, 0], p[:, 1], f, w)
    got = np.zeros((len(i), 4), "f4")
    steep = np.zeros(len(i), "f4")
    for kind, share in kinds_at(ground, p, mix, wind):
        rock = kind == CLIFF
        got += pick(sheet, np.where(rock, GRAVEL, kind), p, foot, wide) * (share * ~rock)[:, None]
        steep += share * rock
    # Rock of the ground: its layers have the look's colors, its picture stands upright.
    if (steep > 0).any():
        m = np.nonzero(steep > 0)[0]
        q = p[m]
        along = np.where(np.abs(n[m, 0]) > np.abs(n[m, 1]), q[:, 1], q[:, 0])
        up = n[m, 2] > 0.75
        side = sheet.at(np.full(len(m), CLIFF), np.where(up, q[:, 0], along), np.where(up, q[:, 1], q[:, 2]), foot[m], wide)
        z = q[:, 2] + 10 * vnoise(q, 260, 260, 260, 61)
        pal = np.array([hx(c) for c in k["rock"]])
        rng = np.random.default_rng(4)
        ends = np.cumsum(rng.choice([18, 26, 38, 52, 70], 200)) - 600.0
        tone = rng.integers(0, 3, 201)
        tint = pal[tone[np.searchsorted(ends, z)]] / 0.72
        side[:, :3] *= tint
        got[m] += side * steep[m][:, None]
    D.reshape(-1, 3)[i] = got[:, :3]
    x, y = (np.clip((p[:, a] / CELL + shade.shape[0] / 2).astype(int), 0, shade.shape[0] - 1) for a in (0, 1))
    D.reshape(-1, 3)[i] *= shade[y, x][:, None]
    h.reshape(-1)[i] = got[:, 3]
    return D, h, use


def look_at(v, D, h, u, q):
    """show() of stage.py with a given color and height"""
    import stage

    keep, stage.paint = stage.paint, lambda *_: (D, h, u)
    try:
        return show(v, {}, q)
    finally:
        stage.paint = keep


def whole(look):
    z = np.load(f"{GG}/dry_dock-kinds.npz")
    foot = np.load(f"{GG}/dry_dock-foot.npz")["far"]
    return lay_out(z["paint"], z["high"], foot, look), z["paint"]


if __name__ == "__main__":
    from round2 import look2

    look = {**BASE, **look2(json.load(open(os.environ.get("LOOK", "trial.json"))))}
    ground, old = whole(look)
    print({n: round(float((ground == i).mean()), 3) for i, n in enumerate(NAMES)})
    sheet = Sheet(ground_tiles.make(look))
    q = np.array(json.load(open("fit.json")))
    wide = float(sys.argv[3]) if len(sys.argv) > 3 else 240
    rows = []
    for name in sys.argv[1].split(","):
        v = load("dry_dock", name)
        plain = np.ones(ground.shape, "f4")
        pics = [np.uint8(v.now * 255 + 0.5), show(v, look, q)]
        pics += [look_at(v, *tiled(v, look, sheet, ground, plain, wide, pattern), q) for pattern in ("regular", "organic")]
        rows += [np.hstack(pics[:2]), np.hstack(pics[2:])]
    Image.fromarray(np.vstack(rows)).save(sys.argv[2], quality=90)
