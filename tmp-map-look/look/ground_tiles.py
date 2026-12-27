"""The new ground as pictures that repeat without a seam: python3 ground_tiles.py <look.json> <folder> writes color, bumps and height of each.

Each tile is WIDE studs wide. The look's numbers are those of looks.py (round2.look2), so a tile shows what the quick pictures showed. What is
larger than a tile, such as where the salt lies, comes from the map of the ground (new_ground.py)."""

import json
import math
import pathlib
import sys

from defer import _h
from looks import *
from PIL import Image
from scipy import ndimage as nd

WIDE, SIZE = 240, 1024
# What only the tiles have: how dark the earth between the stones is, how deep the cracks in the salt, how large the stones at the rocks.
NEW = dict(earth=0.66, crack=1.0, stones=1.0)
NAMES = ("sand", "dry", "salt", "rim", "gravel", "road", "cliff")


@njit(parallel=True, fastmath=True, cache=True)
def _soft(x, y, sx, sy, nx, ny, seed):
    o = np.empty(x.size, np.float32)
    for i in prange(x.size):
        a, b = x[i] / sx, y[i] / sy
        X, Y = math.floor(a), math.floor(b)
        a, b = a - X, b - Y
        a, b = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10)
        v = 0.0
        for j in range(2):
            for q in range(2):
                v += _h((int(X) + q) % nx, (int(Y) + j) % ny, 0, seed) * (a if q else 1 - a) * (b if j else 1 - b)
        o[i] = (v - 0.5) * 2.6
    return o


@njit(parallel=True, fastmath=True, cache=True)
def _stones(x, y, sx, sy, nx, ny, seed, jit):
    """as cells() in defer.py, but it repeats: gap to the next stone, a number for each, and the way to its middle, in stones"""
    o = np.empty((x.size, 4), np.float32)
    for i in prange(x.size):
        a, b = x[i] / sx, y[i] / sy
        X, Y = int(math.floor(a)), int(math.floor(b))
        d1, d2, who, mx, my = 9.0, 9.0, 0.0, 0.0, 0.0
        for j in range(-1, 2):
            for q in range(-1, 2):
                cx, cy = X + q, Y + j
                ux = cx + 0.5 + jit * (_h(cx % nx, cy % ny, 1, seed) - 0.5) - a
                uy = cy + 0.5 + jit * (_h(cx % nx, cy % ny, 1, seed + 1) - 0.5) - b
                d = math.sqrt(ux * ux + uy * uy)
                if d < d1:
                    d2, d1, who, mx, my = d1, d, _h(cx % nx, cy % ny, 1, seed + 3), ux, uy
                elif d < d2:
                    d2 = d
        o[i] = (d2 - d1, who, mx, my)
    return o


axis = (np.arange(SIZE) + 0.5) * WIDE / SIZE
X, Y = (a.ravel().astype("f4") for a in np.meshgrid(axis, axis))


def fits(size):
    """the size next to this one that goes into the tile a whole number of times"""
    return WIDE / max(1, round(WIDE / size))


def soft(size, seed, tall=None, x=X, y=Y):
    a, b = fits(size), fits(tall or size)
    return _soft(x, y, a, b, round(WIDE / a), round(WIDE / b), seed)


def stones(size, seed, jit=0.9, tall=None, warp=0.0):
    a, b = fits(size), fits(tall or size)
    x, y = X, Y
    if warp:
        x, y = X + soft(size * 0.5, seed + 60) * warp * size, Y + soft(size * 0.5, seed + 61) * warp * size
    return _stones(x, y, a, b, round(WIDE / a), round(WIDE / b), seed, jit)


col = lambda h: hx(h) if isinstance(h, str) else np.asarray(h, "f4")
lay = lambda under, over, much: under + (over - under) * np.clip(much, 0, 1)[:, None]


class Tile:
    def __init__(self, color, light=None):
        self.c = np.tile(col(color), (SIZE * SIZE, 1)) * (1 if light is None else light[:, None])
        self.h = np.zeros(SIZE * SIZE, "f4")

    def scatter(self, size, seed, share, color, low=0.16, high=0.42, tall=0.30, shade=0.45, group=None):
        """Stones of this size at the most: angular, each with its own tone, a dark foot around it and a worn, paler top."""
        q = stones(size, seed, warp=0.10)
        here = share if group is None else share * ease(0.5 + 0.9 * soft(group, seed + 7))
        keep = q[:, 1] < here
        own = q[:, 1] * 977.3
        big = low + (high - low) * ((own * 3.1) % 1) ** 1.6
        # Six flat sides at angles of its own: a broken stone, not a round one.
        far, second, side = np.full(X.size, -9.0, "f4"), np.full(X.size, -9.0, "f4"), np.zeros(X.size, "f4")
        for n in range(6):
            angle = own + (n + 0.55 * ((own * (3.7 + n)) % 1)) * np.pi / 3
            reach = (q[:, 2] * np.cos(angle) + q[:, 3] * np.sin(angle)) / (0.72 + 0.42 * ((own * (5.3 + 2 * n)) % 1))
            first = reach > far
            second = np.where(first, far, np.maximum(second, reach))
            far, side = np.where(first, reach, far), np.where(first, n, side)
        px = 1.2 * WIDE / SIZE / size
        on = np.clip((big - far) / px + 0.5, 0, 1) * keep
        foot = np.clip(1 - (far - big) / (0.08 + 0.30 * big), 0, 1) ** 1.5 * keep * (1 - on)
        self.c *= (1 - shade * foot)[:, None]
        slope = 0.45 + 0.9 * ((own * (2.3 + side)) % 1)
        lean = (q[:, 2] * np.cos(own * 5) + q[:, 3] * np.sin(own * 5)) * 0.35
        rise = np.minimum((big - far) * slope, big * (0.30 + 0.25 * ((own * 1.7) % 1)) + lean).clip(0)
        edge = np.clip(1 - (far - second) / (px * 2.5), 0, 1) * (far > big * 0.35)
        tone = 0.70 + 0.45 * ((own * 7.7) % 1) + 0.10 * ((own * (4.1 + side)) % 1) + 0.12 * edge
        self.c = lay(self.c, col(color) * tone[:, None], on)
        self.h = self.h * (1 - on) + on * (self.h * 0.3 + size * rise * tall * 4)

    def tint(self, much):
        self.c *= (1 + much)[:, None]


def grain(size, seed):
    """Noise with lumps of about this size and no grid in it, so fine sand doesn't look woven."""
    f = np.fft.fftfreq(SIZE, WIDE / SIZE)
    q = np.hypot(*np.meshgrid(f, f)) * size
    a = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(SIZE, SIZE))) * q * np.exp(-((q / 0.55) ** 2))).real
    return (a / a.std() * 0.5).ravel().astype("f4")


def grit():
    return grain(9, 4) * 0.6 + grain(3.1, 5) * 0.5 + grain(1.3, 6) * 0.4


def sand(k, ripples=1.0, pebbles=1.0, mix=0.5):
    small, fine = soft(34, 3), grit()
    share = ease(mix + 0.45 * soft(80, 2) + 0.25 * small)
    t = Tile("#000000")
    t.c = col(k["sand"]) * (1 - share[:, None]) + col(k["sand2"]) * share[:, None]
    t.tint(k["mottle"] * small + k["grit"] * fine)
    t.h += fine * 0.35 + 0.4 * soft(11, 8)
    # Ripples: a whole number of waves each way, or the tile has a seam.
    wave = 2 * np.pi * (15 * X + 10 * Y) / WIDE + 2.6 * soft(60, 7) + 0.8 * soft(24, 9)
    crest = 1 - np.abs(np.sin(wave / 1.0 * 0.5 * 2)) ** 0.8
    here = ease(0.45 + 0.9 * soft(80, 8)) * ripples
    t.h += (crest - 0.4) * 2.6 * k["ripples"] * here
    t.tint(0.14 * (crest - 0.4) * here)
    if pebbles:
        rock = np.mean([col(h) for h in k["rock"]], 0) * 0.62
        for size, seed, share in ((15, 31, 0.10), (6, 35, 0.16), (2.7, 37, 0.24)):
            t.scatter(size, seed, share * pebbles, rock * 0.5 + col(k["sand"]) * 0.45, tall=0.22, shade=0.32, group=80)
    return t


def dry(k):
    """Pale earth that cracked as it dried, with coarser grain."""
    small, fine = soft(22, 16), grain(6, 17) * 0.6 + grain(2.2, 18) * 0.6
    t = Tile(col(k["dry"]) * 0.80 + col(k["sand"]) * 0.20)
    t.tint(0.10 * small + 0.12 * fine + 0.06 * soft(60, 15))
    t.h += fine * 0.8
    for size, seed, wide, deep in ((40, 141, 1.5, 1.0), (13.3, 145, 0.8, 0.55)):
        q = stones(size, seed, warp=0.12)
        line = np.clip(1.3 - q[:, 0] * size / wide, 0, 1) * ease(0.35 + 0.9 * soft(48, seed + 9))
        t.c *= (1 - 0.45 * deep * line)[:, None]
        t.h -= line * 1.8 * deep
        t.h += np.clip(q[:, 0] * size / 6, 0, 1) * 0.5 * deep
        t.tint(0.07 * (q[:, 1] - 0.5))
    for size, seed, share in ((8, 151, 0.08), (3.4, 155, 0.16)):
        t.scatter(size, seed, share, np.mean([col(h) for h in k["rock"]], 0) * 0.55, tall=0.24, shade=0.35, group=60)
    return t


def salt(k, whole=1.0):
    """Plates of salt that pushed each other up along their edges, with a dark crack between them. Where it isn't `whole` the sand
    shows between the last plates."""
    small, fine = soft(34, 3), grit()
    wx, wy = 5 * soft(30, 19), 5 * soft(30, 20)
    a, b, c = fits(60), fits(20), fits(7)
    big = _stones(X + wx, Y + wy, a, a, round(WIDE / a), round(WIDE / a), 121, 0.9)
    mid = _stones(X + wx, Y + wy, b, b, round(WIDE / b), round(WIDE / b), 127, 0.9)
    low = _stones(X + wx * 0.6, Y + wy * 0.6, c, c, round(WIDE / c), round(WIDE / c), 131, 0.9)
    edge = lambda q, size, wide: np.clip(1 - q[:, 0] * size / wide, 0, 1)
    broken = ease(0.35 + 0.8 * soft(48, 23))
    ridge = edge(big, a, 9) ** 1.5 + 0.55 * edge(mid, b, 4.5) ** 1.5 * (0.4 + 0.8 * broken)
    crack = np.maximum(edge(big, a, 2.0 * k["crack"]), 0.75 * edge(mid, b, 1.1 * k["crack"]) * broken)
    white = col(k["salt"])
    t = Tile(white * np.array([0.80, 0.72, 0.72], "f4"))
    t.tint(0.16 * (big[:, 1] - 0.5) + 0.10 * (mid[:, 1] - 0.5) + 0.08 * small + 0.07 * fine)
    t.c = lay(t.c, white * 1.08, ridge * 0.8)
    t.c = lay(t.c, col(k["sand2"]) * 0.55 / k["crack"], crack * 0.85 * k["crack"])
    t.h += np.clip(ridge, 0, 1.3) * 1.9 * k["crust"] + 0.35 * np.clip(1 - edge(low, c, 1.6), 0, 1) * broken + fine * 0.2 - crack * 3.0 * k["crack"]
    if whole < 1:
        under = sand(k, 0.4, 0.8)
        # the plates break away one by one, the thin rims last
        left = ease((0.55 * mid[:, 1] + 0.45 * big[:, 1] + 0.30 * soft(48, 77) + 0.35 * np.clip(ridge, 0, 1) - (1.04 - whole)) / 0.10)
        side = np.clip(left * (1 - left) * 4, 0, 1)
        t.c = lay(under.c * (1 - 0.30 * side)[:, None], t.c, left)
        t.h = under.h * (1 - left) + (t.h + 1.6) * left
    return t


def gravel(k):
    """What fell off the rocks: blocks, stones and chips of clearly different sizes on dark earth."""
    t = Tile(col(k["sand2"]) * k["earth"])
    fine = grit()
    t.tint(0.14 * soft(26, 3) + 0.16 * fine)
    t.h += fine * 0.6
    rock = np.mean([col(h) for h in k["rock"]], 0) * 0.80
    for size, seed, share in ((3.6, 243, 0.55), (8, 239, 0.42), (17, 235, 0.32), (40, 231, 0.30)):
        t.scatter(size * k["stones"], seed, share, rock, low=0.14, high=0.44, tall=0.34, shade=0.55, group=80 if size < 30 else None)
    return t


def road(k):
    """Earth that machines pressed flat: a little darker, with small stones pressed in and the marks of tracks."""
    small, fine = soft(34, 3), grit()
    t = Tile(col(k["track"]) * 0.55 + col(k["sand2"]) * 0.45)
    t.tint(0.12 * small + 0.14 * fine + 0.10 * soft(80, 91))
    t.h += fine * 0.45 + 0.5 * soft(14, 92)
    for size, seed, share in ((9, 161, 0.10), (3.2, 165, 0.26)):
        t.scatter(size, seed, share, np.mean([col(h) for h in k["rock"]], 0) * 0.5, tall=0.12, shade=0.3, group=60)
    # Sand that the wind left on it, two pairs of tracks each way with the bars of their treads, and the feet of mechs pressed into it.
    t.c = lay(t.c, col(k["sand"]) * 0.8, 0.6 * ease(1.1 * soft(70, 95) + 0.35 * fine - 0.1))
    for a, b, start, sway, seed in ((X, Y, 30, 9, 1), (X, Y, 141, 14, 2), (Y, X, 66, 12, 3), (Y, X, 183, 8, 4)):
        middle = start + sway * np.sin(2 * np.pi * a / WIDE + seed)
        kept = ease(0.75 + 0.9 * soft(60, 96 + seed))
        for side in (-11, 11):
            off = np.abs((b - middle - side + WIDE / 2) % WIDE - WIDE / 2)
            rut, rim = np.clip((4.6 - off) / 0.8, 0, 1) * kept, np.clip(1 - np.abs(off - 6.2) / 1.5, 0, 1) * kept
            bar = np.clip(np.abs(((a / 4 + off * 0.16) % 1) - 0.5) * 6 - 0.9, 0, 1)
            t.c *= (1 - rut * (0.34 - 0.2 * bar) + 0.2 * rim)[:, None]
            t.h += rim * 1.2 - rut * (1.9 - 1.0 * bar)
    dice = np.random.default_rng(97)
    for n in range(9):
        x, y, angle = (n % 3 + dice.uniform(0.2, 0.8)) * WIDE / 3, (n // 3 + dice.uniform(0.2, 0.8)) * WIDE / 3, dice.uniform(0, 6.28)
        u, v = ((X - x + WIDE / 2) % WIDE - WIDE / 2), ((Y - y + WIDE / 2) % WIDE - WIDE / 2)
        u, v = u * np.cos(angle) + v * np.sin(angle), v * np.cos(angle) - u * np.sin(angle)
        # A heel and three toes, as wide as the foot of a mech.
        far = np.hypot(u + 7, v) - 5.5
        for toe in (-0.7, 0, 0.7):
            p, q = u * np.cos(toe) + v * np.sin(toe), v * np.cos(toe) - u * np.sin(toe)
            far = np.minimum(far, np.maximum(np.abs(p - 8) - 7, np.abs(q) - 2.6 + 0.12 * p))
        foot, rim = np.clip(0.5 - far / 1.2, 0, 1), np.clip(1 - np.abs(far - 1.8) / 1.8, 0, 1)
        t.c *= (1 - 0.32 * foot + 0.18 * rim)[:, None]
        t.h += 1.6 * rim - 2.6 * foot
    return t


def cliff(k):
    """Rock in level layers of different height, broken into blocks. Its color is near white, because the four rocks of the ground tint it."""
    r = np.random.default_rng(4)
    tall = r.choice([7, 11, 16, 24, 34], 60, p=[0.2, 0.25, 0.25, 0.2, 0.1])
    ends = np.cumsum(tall)
    n = int(np.searchsorted(ends, WIDE * 0.96))
    ends = np.r_[0, ends[:n] * WIDE / ends[n - 1]]
    z = (Y + 2.6 * soft(48, 62) + 0.8 * soft(12, 63)) % WIDE
    j = np.clip(np.searchsorted(ends, z, side="right") - 1, 0, n - 1)
    out, tone = r.normal(0, 1, n).clip(-1.5, 1.5), 1 + r.normal(0, 0.10, n).clip(-0.18, 0.18)
    up = z - ends[j]
    down = ends[j + 1] - z
    w = ease(up / 1.6)
    t = Tile("#ffffff", (tone[j - 1] * (1 - w) + tone[j] * w).astype("f4") * 0.72)
    broken = ease(0.5 + 0.9 * soft(44, 64))
    seam = np.clip(1 - np.abs(up - 0.6) / 1.3, 0, 1)
    t.c *= (1 - k["seam"] * seam * broken)[:, None]
    t.h += (out[j - 1] * (1 - w) + out[j] * w) * 1.7 * k["ledge"] - 3.0 * k["ledge"] * (up / tall.max() * 1.2 - 0.3) ** 2 - seam * broken * 1.6
    t.c *= (1 - 0.22 * k["ledge"] * np.clip(1 - down / 3.5, 0, 1) * broken)[:, None]
    lines, blocks = np.zeros(X.size, "f4"), np.zeros(X.size, "f4")
    for wide, high, thick, much in ((60, 80, 3.2, 1.0), (24, 20, 1.5, 0.75), (8.6, 6.5, 0.7, 0.5)):
        q = stones(wide, int(wide) + 300, 0.85, high, 0.10)
        own = thick * np.clip(0.55 + 0.9 * soft(wide * 0.8, int(wide) + 5), 0.12, 1.6)
        line = np.clip(1.25 - q[:, 0] * min(wide, high) / own, 0, 1) * ease(0.12 + 1.25 * soft(wide * 1.7, int(wide) + 1))
        lines = np.maximum(lines, line * much)
        blocks += (q[:, 1] - 0.5) * 2 * much
    t.c *= ((1 + k["blocks"] * blocks) * (1 - k["cracks"] * lines))[:, None]
    rough = soft(26, 81) * 0.5 + grain(7, 82) * 0.55 + grain(2.4, 83) * 0.5
    t.tint(k["rock_grain"] * rough)
    t.h += -lines * 2.2 + blocks * 0.9 + rough * 0.55
    return t


def make(look):
    k = {**BASE, **NEW, **look}
    made = dict(
        sand=sand(k), dry=dry(k), salt=salt(k), rim=salt(k, 0.5), gravel=gravel(k), road=road(k), cliff=cliff(k)
    )
    return {
        name: (np.clip(t.c, 0, 1).reshape(SIZE, SIZE, 3), (t.h * (k["relief"] if name == "cliff" else k["relief_g"])).reshape(SIZE, SIZE))
        for name, t in made.items()
    }


def bumps(h, wide=WIDE, steepest=STEEP):
    """The normal map for Roblox: red to the right, green up, as in OpenGL."""
    px = wide / SIZE
    a = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px)
    b = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px)
    much = 1 / np.sqrt(1 + (a * a + b * b) / steepest**2)
    n = np.dstack([-a * much, b * much, np.ones_like(a)])
    return np.uint8((n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5) * 255 + 0.5)


if __name__ == "__main__":
    from round2 import look2

    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    f = json.load(open(sys.argv[1]))
    for name, (c, h) in make(look2(f) | {key: f[key] for key in NEW if key in f}).items():
        Image.fromarray(np.uint8(enc(c) * 255 + 0.5)).save(out / f"{name}.png")
        Image.fromarray(bumps(h)).save(out / f"{name}-normal.png")
        np.save(out / f"{name}-height.npy", h.astype("f4"))
