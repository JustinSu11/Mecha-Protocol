"""The ground as Roblox can show it: a few materials, each with one soft brushed picture that tiles and has no stones or cracks of its own. What fits the
land is which material lies where: worn and pale on crests and ways, dark in hollows and at the foot of rock. ground.py <out folder>"""
import sys, math, numpy as np
from scipy import ndimage
from PIL import Image
OUT = sys.argv[1]; pick = np.random.default_rng(3); PX, WIDE, DEEP = 1024 / 160, 2000, 1500  # pixels in a stud, studs
SHADE = np.array([0.62, 0.78]);  # the way shadows fall, seen from above
WIND = -0.36  # the way the wind blows, as an angle
TILE = 160; M = int(TILE * PX)
def height(x, y): return 10 * np.sin(x / 210 + 1) * np.cos(y / 260) + 5 * np.sin(x / 90 + y / 130) + np.clip((y - 60) / 200, 0, 1) ** 2 * 46
hexed = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
def wrapped(size, seed):
    a = np.random.default_rng(seed).normal(size=(M, M)); a = ndimage.gaussian_filter(a, size * PX, mode="wrap"); return a / a.std()
def tile(seed, contrast, calm, stones):
    """Brush dabs that lie in the same loose sweep everywhere, light and dark only a little apart."""
    field = 0.6 * wrapped(26, seed) + 0.4 * wrapped(9, seed + 1); sweep = -WIND + (0.07 if calm else 0.25) * wrapped(60, seed + 2); out = np.ones((M, M, 3)) * 0.0 + field[..., None] * 0.4; r = np.random.default_rng(seed)
    for long, wide, count in (((90, 22, 420), (60, 6, 160)) if calm else ((50, 11, 900), (26, 5, 1500), (12, 2.0, 1300))):
        L, W = long * PX / 2, wide * PX / 2; m = int(L) + 2; gy, gx = np.mgrid[-m:m + 1, -m:m + 1]; hair = ndimage.gaussian_filter1d(r.normal(size=(32, 2 * m + 1)), 1.2, axis=1)
        for k in range(count):
            y, x = r.integers(0, M, 2); a = sweep[y, x] + r.normal(0, .05 if calm else .3); u = (gx * math.cos(a) + gy * math.sin(a)) / L; v = (gy * math.cos(a) - gx * math.sin(a)) / W + .25 * u * u; h = hair[k % 32][np.clip((v * m * .55 + m).astype(int), 0, 2 * m)]
            mask = np.clip((1 - np.maximum(np.abs(u) ** 2.5, np.abs(v) ** 3)) * 4 + h * .6, 0, 1)[..., None] * .8; q = np.ix_((np.arange(-m, m + 1) + y) % M, (np.arange(-m, m + 1) + x) % M)
            c = field[y, x] + r.normal(0, .2 if calm else .5) + r.normal(0, .05, 3); out[q] += (c + h[..., None] * .12 - out[q]) * mask
    grit = np.zeros((M, M)); spots = r.normal(M / 2, M / 5, (9, 2)) + r.uniform(-M / 2, M / 2, (9, 2))
    for _ in range(stones):  # grit: specks with light on top and shade below, in loose groups
        y, x = (spots[r.integers(9)] + r.normal(0, 60, 2)) if r.random() < .75 else r.uniform(0, M, 2); q = r.uniform(.35, 1.3) * PX; n = int(q * 2) + 2; gy, gx = np.mgrid[-n:n + 1, -n:n + 1]; w = gx / (q * r.uniform(1, 1.7)); at = np.ix_((np.arange(-n, n + 1) + int(y)) % M, (np.arange(-n, n + 1) + int(x)) % M)
        grit[at] += np.clip(1.5 - np.hypot(w, gy / q), 0, 1) * 1.0 * (gy < q * .25) - np.clip(1.5 - np.hypot(w, (gy - q * .8) / (q * .6)), 0, 1) * 1.3
    out = out / out.std() + grit[..., None] * 1.9; warm = np.array([1.15, 1.0, .8]); return np.clip(1 + out * contrast * warm, .3, 1.8)
KINDS = [("#ad8762", .05, True, 0), ("#94694c", .14, False, 300), ("#c4a077", .05, True, 0), ("#64452f", .14, False, 200)]  # earth, darker earth, worn, the shade at the foot of rock
from multiprocessing import Pool
def paint(i):
    code, contrast, calm, stones = KINDS[i]; Image.fromarray(np.uint8(np.clip(enc(np.clip(lin(hexed(code)) * tile(10 * i + 1, contrast, calm, stones), 0, 1)), 0, 1) * 255 + .5)).save(f"{OUT}/tile{i}.png")

def places():
    P = 1.0; xs, ys = np.arange(0, WIDE * P) / P - WIDE / 2 + .5, np.arange(0, DEEP * P) / P - 900 + .5; cx, cy = np.meshgrid(xs, ys); z = height(cx, cy)
    def blur(a, s): return ndimage.zoom(ndimage.gaussian_filter(a[::8, ::8], s / 8), 8, order=1)[:len(ys), :len(xs)]
    bend = blur(z, 24) - blur(z, 90); bend /= bend.std()
    def blobs(size, seed): a = ndimage.gaussian_filter(np.random.default_rng(seed).normal(size=(len(ys) // 4 + 1, len(xs) // 4 + 1)), size / 4); return ndimage.zoom(a / a.std(), 4, order=1)[:len(ys), :len(xs)]
    # where things really touch the ground, from the models themselves
    stage = np.load(f"{OUT}/stand.npy", allow_pickle=True).item(); touch = np.ones(cx.shape, bool); little = np.ones(cx.shape, bool); models = {}
    for kind, x, y, turn, size, sunk in stage["things"]:
        if kind not in models:
            q = np.load(f"{OUT}/{kind}.npz"); t = q["v"][q["t"]]; r = np.random.default_rng(1); a = r.random((len(t), 40, 2)); a = np.where(a.sum(2, keepdims=True) > 1, 1 - a, a); models[kind] = (t[:, None, 0] + a[..., :1] * (t[:, None, 1] - t[:, None, 0]) + a[..., 1:] * (t[:, None, 2] - t[:, None, 0])).reshape(-1, 3)
        if kind.startswith('stone') and size < .16: continue  # a pebble's own shadow is enough
        p = models[kind] * size; c, s = math.cos(turn), math.sin(turn); u, v = p[:, 0] * c - p[:, 1] * s + x, p[:, 0] * s + p[:, 1] * c + y; over = p[:, 2] + height(x, y) - sunk - height(u, v)
        near = (np.abs(over - (.9 if kind.startswith('stone') else 0)) < (.9 if kind.startswith('stone') else 5)) & (over.max() > 2) & (np.abs(u) < WIDE / 2 - 1) & (v > -899) & (v < 599); (little if kind.startswith("stone") else touch)[(v[near] + 900).astype(int), (u[near] + WIDE / 2).astype(int)] = False
    large = ndimage.distance_transform_edt(touch); np.save(f'{OUT}/drift.npy', (np.exp(-large / 14) * 12 * (0.6 + 0.4 * np.clip(blobs(26, 8), -1, 1))).astype('f4')); foot = np.minimum(large, ndimage.distance_transform_edt(little) * 1.9 + 0.5)
    way = np.abs(cy + 235 + 45 * np.sin(cx / 260 + .6)); edge = lambda k: blobs(16, 50 + k) * .16 + blobs(6, 60 + k) * .13
    # shade: thin, uneven, on the side away from the sun; rubble earth: only where stones really lie or a wall drops them; worn sand: the way and the crests
    small = ndimage.distance_transform_edt(little); off = lambda m, dx, dy: ndimage.distance_transform_edt(ndimage.shift(m.astype("f4"), (dy, dx), order=0, cval=1) > .5)
    contact = np.minimum(np.minimum(large, off(touch, *(4 * SHADE)) + .5) / 4.5, np.minimum(small + .5, off(little, *(1.8 * SHADE)) + .1) / 1.2)
    gone = lambda m, far: ndimage.shift(m, (math.sin(WIND) * far, math.cos(WIND) * far), order=1)
    crowd = ndimage.gaussian_filter((~little).astype("f4"), 15); crowd = sum(k * gone(crowd, far) for far, k in ((0, 1), (18, .6), (40, .4), (70, .25))) / 1.7; crowd = crowd / np.percentile(crowd[~little], 45)
    wall = np.exp(-large / 24) * np.clip(.85 + .35 * blobs(70, 91), .5, 1.4); lee = sum(k * gone(np.exp(-large / 20), far) for far, k in ((45, .9), (80, .7), (120, .5)))
    apron = 1.5 * np.maximum(crowd, 1.25 * wall) - .95
    # pebbles: in and at the edge of the rubble earth, and a few loose groups in the open
    r = np.random.default_rng(21); chance = np.exp(-((apron - .1) / .55) ** 2) * (small > 3) * (large > 3); chance[:40] = 0; spot = r.choice(chance.size, 620, p=(chance / chance.sum()).ravel()); more = [(stone, xs[i % len(xs)], ys[i // len(xs)], r.uniform(0, 6.3), s, s * 7) for i, stone, s in zip(spot, r.choice(["stone1", "stone2", "stone3"], 620), .035 + .11 * r.random(620) ** 2.4)]
    for _ in range(16):
        u, v = r.uniform(-700, 700), r.uniform(-650, 100)
        for _ in range(r.integers(4, 11)): s = .03 + .1 * r.random() ** 2; more.append((r.choice(["stone1", "stone2", "stone3"]), u + r.normal(0, 13), v + r.normal(0, 9), r.uniform(0, 6.3), s, s * 7))
    stage["things"] = list(stage["things"]) + more; np.save(f"{OUT}/stand2.npy", stage, allow_pickle=True)
    w = np.stack([0 * cx, np.maximum(apron, -2.2 - 1.1 * bend), np.maximum(-1.75 + .8 * bend, 1.5 * lee - 1.0 - 1.4 * wall), 1.15 - contact + .25 * blobs(7, 90)]).astype("f4") + np.stack([edge(k) for k in range(4)]).astype("f4")
    # the pale sand is a real drift and the rubble a real heap, a few studs high, so each border of color lies on a slope
    rise = lambda k: ndimage.gaussian_filter(np.clip((w[k] - np.delete(w[:3], k, 0).max(0)) * 1.6 + .35, 0, 1), 5); d = np.load(f"{OUT}/drift.npy"); np.save(f"{OUT}/drift.npy", (d + 5.5 * rise(2) + 3.5 * rise(1)).astype("f4"))
    # the borders are crisp and crumble into bits, with a thin dark lip at the edge of the rubble earth
    w = np.stack([ndimage.zoom(k, 2, order=1) for k in w]); fine = np.random.default_rng(5); w[1] += .11 * np.clip((lambda a: a / a.std())(ndimage.gaussian_filter(fine.normal(size=w[1].shape).astype("f4"), 2.2)), -1, 2) + .1 * (lambda a: a / a.std())(ndimage.gaussian_filter(fine.normal(size=w[1].shape).astype("f4"), 5)); w[2] += .1 * (lambda a: a / a.std())(ndimage.gaussian_filter(fine.normal(size=w[1].shape).astype("f4"), (2, 8)))
    w = np.exp(np.clip(w - w.max(0), -2.5, 0) * 30); w /= w.sum(0)
    # each layer of soil has a thickness: a thin dark lip on the side away from the sun
    for k, wide in ((1, 1.5), (2, 1.0)):
        m = w[k]; lip = np.clip(ndimage.shift(m, (SHADE[1] * wide * 2, SHADE[0] * wide * 2), order=1) - m, 0, 1) * .4 * np.clip(w[0] + w[1] + w[2], 0, 1); w *= 1 - lip; w[3] += lip
    Image.fromarray(np.uint8(np.moveaxis(w[:3], 0, 2)[::-1] * 255 + .5)).save(f"{OUT}/where.png")
if __name__ == "__main__":
    with Pool(2) as pool: jobs = pool.map_async(paint, range(4)); places(); jobs.get()
    print("ground")
