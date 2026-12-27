"""Where each picture of ground_tiles.py lies on Dry Dock, and how that looks: python3 new_ground.py <views> <out.jpg> [studs of a tile]
draws today's picture, the look without tiles and the look with tiles below each other. Nothing here needs Studio."""

import json
import sys

import ground_tiles
from ground_tiles import NAMES, SIZE
from stage import *

SAND, DRY, SALT, RIM, GRAVEL, ROAD, CLIFF = range(7)
# The kinds of arena_export.py that keep their ground: roads, ruts, prints, rock and painted shade.
OLD = dict(road=(2, 3, 13), rock=(4,), shade=(11, 12))
CELL = 10


def spots(shape):
    axis = (np.arange(shape[0]) + 0.5) * CELL - shape[0] * CELL / 2
    x, y = np.meshgrid(axis, axis)
    return np.c_[x.ravel(), y.ravel(), np.zeros(x.size)].astype("f4")


def lay_out(old, height, foot, look):
    """The new kinds of ground for each cell of the map (rows from the south): what lies where is what looks.py painted, so the salt pans
    lie in the same places as in the quick pictures."""
    p = spots(old.shape)
    one = lambda s, seed: vnoise(p, s, s, s, seed).reshape(old.shape)
    h = nd.zoom(height, old.shape[0] / height.shape[0], order=1)
    gy, gx = np.gradient(nd.gaussian_filter(h, 1), CELL)
    flat = 1 / np.sqrt(1 + gx * gx + gy * gy)
    near = nd.zoom(foot, old.shape[0] / foot.shape[0], order=1)
    out = np.full(old.shape, SAND, "u1")
    q = one(330, 14) * 0.7 + one(90, 15) * 0.45 + one(40, 16) * 0.25
    out[q > 0.62] = DRY
    s = one(420, 1) * 0.55 + one(230, 11) * 0.75 + one(60, 12) * 0.28
    level = np.quantile(one_ref(11), 1 - look["salt_share"])
    out[(s > level - 0.10) & (flat > 0.93)] = RIM
    out[(s > level + 0.12) & (flat > 0.94)] = SALT
    # Stones lie at the feet of rocks and cliffs, further out in tongues.
    rock = np.isin(old, OLD["rock"])
    near = np.minimum(near, nd.distance_transform_edt(~nd.binary_opening(rock, iterations=2)) * CELL)
    out[near < (34 + 34 * one(120, 234) + 12 * one(40, 235)) * look.get("reach", 1)] = GRAVEL
    out[np.isin(old, OLD["road"])] = ROAD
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


def tiled(v, look, sheet, ground, shade, wide=240, pattern="regular", mix=24, wind=56):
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

    look = {**BASE, **look2(json.load(open("trial.json")))}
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
