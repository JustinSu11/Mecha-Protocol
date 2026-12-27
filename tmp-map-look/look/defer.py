"""Shades the pass pictures of gbuf.py anew with any look, in a second or two for each view."""

import numpy as np, json, os, math
from numba import njit, prange

WORK = os.environ.get("LOOK_WORK", "/home/user/work")  # holds look/g720 (the drawn views), shots (Roblox pictures) and crit
G = WORK + "/look/g720"
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)
enc = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
hx = lambda h: lin(np.array([int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)])).astype("f4")


@njit(inline="always")
def _h(x, y, z, s):
    n = (x * 374761393 + y * 668265263 + z * 1274126177 + s * 144269) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 16)) * 2246822519) & 0xFFFFFFFF
    return ((n ^ (n >> 15)) & 0xFFFFFF) / 16777215.0


@njit(parallel=True, fastmath=True, cache=True)
def vnoise(P, sx, sy, sz, seed):
    """soft noise around 0, about -1 to 1, with lumps of these sizes"""
    n = P.shape[0]
    o = np.empty(n, np.float32)
    for i in prange(n):
        x = P[i, 0] / sx
        y = P[i, 1] / sy
        z = P[i, 2] / sz
        X = math.floor(x)
        Y = math.floor(y)
        Z = math.floor(z)
        a = x - X
        b = y - Y
        c = z - Z
        a = a * a * a * (a * (a * 6 - 15) + 10)
        b = b * b * b * (b * (b * 6 - 15) + 10)
        c = c * c * c * (c * (c * 6 - 15) + 10)
        X = int(X)
        Y = int(Y)
        Z = int(Z)
        v = 0.0
        for k in range(2):
            for j in range(2):
                for q in range(2):
                    v += _h(X + q, Y + j, Z + k, seed) * (a if q else 1 - a) * (b if j else 1 - b) * (c if k else 1 - c)
        o[i] = (v - 0.5) * 3.2
    return o


@njit(parallel=True, fastmath=True, cache=True)
def cells(P, sx, sy, sz, seed, jit):
    """(distance to the edge between two stones, in stones; a number for each stone; its middle's offset x,y,z)"""
    n = P.shape[0]
    o = np.empty((n, 5), np.float32)
    for i in prange(n):
        x = P[i, 0] / sx
        y = P[i, 1] / sy
        z = P[i, 2] / sz
        X = int(math.floor(x))
        Y = int(math.floor(y))
        Z = int(math.floor(z))
        d1 = 9.0
        d2 = 9.0
        who = 0.0
        mx = 0.0
        my = 0.0
        mz = 0.0
        for k in range(-1, 2):
            for j in range(-1, 2):
                for q in range(-1, 2):
                    a, b, c = X + q, Y + j, Z + k
                    ux = a + 0.5 + jit * (_h(a, b, c, seed) - 0.5) - x
                    uy = b + 0.5 + jit * (_h(a, b, c, seed + 1) - 0.5) - y
                    uz = c + 0.5 + jit * (_h(a, b, c, seed + 2) - 0.5) - z
                    d = math.sqrt(ux * ux + uy * uy + uz * uz)
                    if d < d1:
                        d2 = d1
                        d1 = d
                        who = _h(a, b, c, seed + 3)
                        mx = ux
                        my = uy
                        mz = uz
                    elif d < d2:
                        d2 = d
        o[i, 0] = d2 - d1
        o[i, 1] = who
        o[i, 2] = mx
        o[i, 3] = my
        o[i, 4] = mz
    return o


ease = lambda t: (lambda x: x * x * (3 - 2 * x))(np.clip(t, 0, 1))


class View:
    def __init__(self, m, v, folder=G):
        import OpenEXR

        ch = {k: c for p in OpenEXR.File(f"{folder}/{m}-{v}.exr", separate_channels=True).parts for k, c in p.channels.items()}
        self.about = json.load(open(f"{folder}/{m}-{v}.json"))

        def get(end, cs):
            return np.dstack([next(ch[k].pixels for k in ch if k.endswith("." + end + "." + c)) for c in cs]).astype("f4")

        self.P = get("Position", "XYZ") * 2.5
        self.N = get("Normal", "XYZ")
        self.D = get("Diffuse Color", "RGB")
        self.sun = get("Combined_sun", "RGB")
        self.sky = get("Combined_sky", "RGB")
        self.id = get("Material Index", "X")[..., 0].round().astype(int)
        self.E = get("Emission", "RGB")
        self.names = {int(k): x for k, x in self.about["names"].items()}
        self.SD = np.array(self.about["sun"], "f4")
        self.C = np.array(self.about["cam"], "f4") * 2.5
        self.far = np.linalg.norm(self.P - self.C, axis=2)
        self.shape = self.id.shape
        a = self.about["angle"]
        self.foot = self.far * 2 * math.tan(a / 2) / self.shape[1]  # studs in a pixel

    def mask(self, *words):
        ids = [i for i, n in self.names.items() if any(n == w or (w.endswith("*") and n.startswith(w[:-1])) for w in words)]
        return np.isin(self.id, ids)
