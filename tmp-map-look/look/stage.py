"""Loads a view with its light cleaned of noise, fits how Roblox turns light into pixels, and puts a new look into the Roblox picture."""

import pickle
from looks import *
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import least_squares

SH = WORK + "/shots/"
GG = WORK + "/look/g720"


def shot(m, n, shape):
    return np.asarray(Image.open(f"{SH}{m}-{n}.jpg").convert("RGB").resize(shape[::-1], Image.LANCZOS)).astype("f4") / 255


def calm(a, v, s):
    """takes the grain out of a light without crossing the edge of a thing: three passes of a small filter weighted by place and direction"""
    a = np.clip(a, 0, 8).astype("f4")
    for step in s:
        t = np.zeros_like(a)
        w = np.zeros(a.shape[:2], "f4")
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                q = lambda x: np.roll(x, (dy * step, dx * step), (0, 1))
                k = (
                    np.maximum((v.N * q(v.N)).sum(2), 0) ** 24
                    * np.exp(-np.abs(((q(v.P) - v.P) * v.N).sum(2)) / (v.foot * step * 1.0 + 0.4))
                    * (1.0 if dx == 0 or dy == 0 else 0.7)
                )
                t += q(a) * k[..., None]
                w += k
        a = np.where(w[..., None] > 1e-4, t / np.maximum(w, 1e-4)[..., None], a)
    return a


def blobs(o, v):
    """what lies over the world in both pictures, such as signs and mechs: large pieces only, or ground that happens to match gets holes"""
    o = nd.binary_opening(o, iterations=3)
    lab, n = nd.label(o)
    size = np.bincount(lab.ravel())
    keep = size > 900
    keep[0] = False
    inside = nd.sum(v.mask("ground", "landmark", "loose", "bed", "rock", "top"), lab, np.arange(n + 1)) / np.maximum(size, 1)
    return nd.binary_dilation(keep[lab] & ~((inside > 0.985)[lab] & (size < 9000)[lab]), iterations=3)


def load(m, n, roblox=None):
    c = f"{GG}/{m}-{n}.pkl"
    if os.path.exists(c):
        return pickle.load(open(c, "rb"))
    v = View(m, n, GG)
    z = np.load(f"{GG}/{m}-kinds.npz")
    K, H = z["paint"], z["high"]
    R = 3200 * 2.5
    x, y = (np.clip((v.P[..., i] + R) / (2 * R), 0, 0.99999) for i in (0, 1))
    v.kind = K[(y * K.shape[0]).astype(int), (x * K.shape[1]).astype(int)]
    low = nd.minimum_filter(H[::4, ::4], 9)
    v.low = nd.map_coordinates(low, [y * (low.shape[0] - 1), x * (low.shape[1] - 1)], order=1).astype("f4")
    f = np.load(f"{GG}/{m}-foot.npz")["far"]
    v.fd = nd.map_coordinates(f, [y * (f.shape[0] - 1), x * (f.shape[1] - 1)], order=1).astype("f4")
    v.S = calm(v.sun / np.maximum(v.D, 2e-3), v, (1, 2))
    v.A = calm(v.sky / np.maximum(v.D, 2e-3), v, (1, 2, 4, 8))
    v.name = n
    now = shot(m, roblox or n, v.shape)
    v.now = now
    v.over = None
    try:
        p = shot(m, "paint-" + (roblox or n), v.shape)
        d = nd.uniform_filter(np.abs(now - p).max(2), 5)
        v.over = blobs(d < 0.022, v)
        v.painted = p
    except FileNotFoundError:
        v.over = np.zeros(v.shape, bool)
    del v.sun, v.sky
    pickle.dump(v, open(c, "wb"))
    return v


def curve(q, D, S, A, far, where=...):
    ks, ka, g, c, b, ar, ab, hz = q
    x = D * (S * ks + A * ka * np.array([ar, 1, ab]))
    y = x**g / (x**g + c)
    h = 1 - np.exp(-far * b * 1e-5)[..., None]
    return y * (1 - h) + np.array([0.55, 0.72, 0.80]) * hz * h


Q = np.array([1.0, 1.0, 1.0, 0.8, 3.0, 1.0, 1.0, 1.0])


def fit(views):
    X = []
    for v in views:
        g = (v.mask("ground", "landmark", "loose", "bed", "rock", "top")) & ~v.over
        B = 12
        h, w = v.shape[0] // B * B, v.shape[1] // B * B
        f = lambda a: a[:h, :w].reshape(h // B, B, w // B, B, -1).mean((1, 3))
        ok = f(g[..., None].astype("f4"))[..., 0] > 0.98
        X.append([f(a)[ok] for a in (v.D, v.S, v.A, v.far[..., None], lin(v.now))])
    D, S, A, F, Y = (np.concatenate([x[i] for x in X]) for i in range(5))
    F = F[:, 0]
    r = lambda q: ((curve(q, D, S, A, F) + 1e-4) ** 0.45 - Y**0.45).ravel()
    s = least_squares(r, Q, loss="soft_l1", f_scale=0.04, bounds=([0.05, 0.05, 0.5, 0.05, 0, 0.6, 0.6, 0.3], [9, 9, 2.0, 9, 12, 1.6, 1.6, 1.3]))
    print("fit", s.x.round(3), "typical miss of 255:", (np.median(np.abs(r(s.x))) * 255 / 0.99).round(1), "blocks", len(F))
    return s.x


def show(v, look, q):
    D, h, u = paint(v, look)
    n = bumped(v, h, u)
    L = v.SD
    nl = v.N @ L
    nb = n @ L
    turn = np.where(nl > 0.03, np.clip(nb / np.maximum(nl, 0.03), 0, 2.2), 1.0)
    S = v.S * np.where(u, turn, 1.0)[..., None]
    A = v.A * np.where(u, np.clip(0.55 + 0.45 * (n[..., 2] + 1) / np.maximum(v.N[..., 2] + 1, 0.2), 0.4, 1.3), 1.0)[..., None]
    y = enc(np.clip(curve(q, D, S, A, v.far), 0, 1))
    m = (u & ~v.over)[..., None].astype("f4")
    b = lambda a: nd.zoom(nd.gaussian_filter(a[::8, ::8], (5, 5, 0)), (8, 8, 1), order=1)[: a.shape[0], : a.shape[1]]
    w = b(m * (v.P[..., 2:] < v.low[..., None] + 12)) + 1e-3
    ratio = np.clip(
        b(y * m * (v.P[..., 2:] < v.low[..., None] + 12)) / w / np.maximum(b(v.now * m * (v.P[..., 2:] < v.low[..., None] + 12)) / w, 0.05), 0.4, 1.4
    )
    r_, g_, b_ = v.now[..., 0], v.now[..., 1], v.now[..., 2]
    rest = ((r_ > g_ * 1.18) & (np.abs(g_ - b_) < 0.13) & (w[..., 0] > 0.02) & ~u & ~v.over)[
        ..., None
    ]  # earth of Roblox where the drawing has steel, such as around the lift
    out = v.now * (1 - m) + y * m
    out = np.where(rest, v.now * ratio, out)
    return np.uint8(np.clip(out, 0, 1) * 255 + 0.5)
