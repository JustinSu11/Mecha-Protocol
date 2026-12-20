"""Draws the shared textures of the map: one trim sheet for metal and one ground that tiles both ways. python textures.py <out folder>

The trim sheet tiles sideways. Its rows, in pixels from the top, are ROWS in scrap.py. Alpha is the tint mask of Roblox's
Overlay mode: 0 shows the color of the part, 1 shows the rust, dirt and bare steel drawn here.
"""

import os
import sys

import numpy as np
from PIL import Image

N = 1024
ROWS = {"plate": (0, 320), "bolts": (320, 448), "ribs": (448, 608), "steel": (608, 768), "rubber": (768, 864), "torn": (864, 1024)}


def noise(seed, low, high, shape=(N, N), stretch=1.0):
    """Noise that tiles both ways, with features between `low` and `high` waves per picture, from 0 to 1."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal(shape))
    y, x = np.meshgrid(np.fft.fftfreq(shape[0]) * shape[0], np.fft.fftfreq(shape[1]) * shape[1], indexing="ij")
    d = np.hypot(y, x * stretch)
    f *= np.where((d >= low) & (d <= high), 1 / np.maximum(d, 1) ** 1.1, 0)
    v = np.fft.ifft2(f).real
    v = (v - v.mean()) / v.std()
    return np.clip(v * 0.22 + 0.5, 0, 1)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def color(code):
    return np.array([int(code[i : i + 2], 16) / 255 for i in (0, 2, 4)])


def normals(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(height)])
    return n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5


def save(folder, name, picture):
    Image.fromarray((np.clip(picture, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(folder, name + ".png"), optimize=True)


def trim(folder):
    y, x = np.mgrid[0:N, 0:N].astype(float)
    big, mid, fine = noise(1, 2, 9), noise(2, 8, 40), noise(3, 60, 400)
    drip = noise(4, 3, 60, stretch=0.25)
    height = mid * 1.2 + fine * 0.5
    edge = np.zeros((N, N))  # 1 at the lips where paint wears off first
    dark = np.zeros((N, N))  # 1 in the gaps where dirt sits

    def line(at, width, depth, rows):
        """A groove across (at = y) or down (at = x of every repeat)."""
        mask = np.zeros((N, N), bool)
        mask[rows[0] : rows[1]] = True
        d = np.abs(at)
        height[:] = np.where(mask, height - depth * (1 - step(width * 0.5, width, d)), height)
        edge[:] = np.maximum(edge, mask * step(width, width + 2, d) * (1 - step(width + 2, width + 9, d)))
        dark[:] = np.maximum(dark, mask * (1 - step(width * 0.6, width + 3, d)))

    def bolts(row_y, gap, radius, rows):
        d = np.hypot((x + gap / 2) % gap - gap / 2, y - row_y)
        height[:] = np.where(d < radius + 4, height + 7 * (1 - step(radius - 4, radius, d)) - 2 * step(radius, radius + 1, d), height)
        edge[:] = np.maximum(edge, 0.7 * (1 - step(radius - 2, radius + 1, d)))
        dark[:] = np.maximum(dark, step(radius, radius + 1, d) * (1 - step(radius + 1, radius + 7, d)))

    a, b = ROWS["plate"]
    for seam in (a + 4, b - 4):
        line(y - seam, 5, 7, (a, b))
    line((x + 128) % 512 - 256, 4, 6, (a, b))
    line(y - 190 - 8 * np.sign((x % 512) - 256), 3, 4, (a, b))
    a, b = ROWS["bolts"]
    line(y - a - 16, 4, 6, (a, b))
    line(y - b + 16, 4, 6, (a, b))
    bolts((a + b) / 2, 64, 15, (a, b))
    a, b = ROWS["ribs"]
    wave = (x % 64) / 64
    height[a:b] += (9 * step(0.1, 0.25, wave) * (1 - step(0.65, 0.8, wave)))[a:b]
    dark[a:b] = np.maximum(dark, 0.75 * (1 - step(0.0, 0.14, np.abs((wave + 0.05) % 1 - 0.0))))[a:b]
    edge[a:b] = np.maximum(edge, step(0.2, 0.26, wave) * (1 - step(0.28, 0.36, wave)))[a:b]
    a, b = ROWS["rubber"]
    height[a:b] += (4 * np.abs(((x + (y - a) * 0.6) % 24) / 24 - 0.5) * 2)[a:b]
    a, b = ROWS["torn"]
    height[a:b] += (10 * noise(6, 10, 90))[a:b]

    paint = np.ones((N, N, 3)) * 0.62
    rust = mix(mix(np.ones((N, N, 3)) * color("8a4a28"), np.ones((N, N, 3)) * color("4c2a1d"), step(0.35, 0.7, mid)), np.ones((N, N, 3)) * color("b06a35"), step(0.62, 0.85, fine) * 0.7)
    steel = np.ones((N, N, 3)) * color("6d6f70") * (0.75 + 0.5 * fine[..., None])
    worn = step(0.6, 0.72, big * 0.62 + mid * 0.5 + edge * 0.3 - 0.02)
    streak = step(0.58, 0.8, drip) * 0.55
    kind = np.zeros((N, N))  # how much of the row is never paint
    for row in ("steel", "rubber", "torn"):
        kind[ROWS[row][0] : ROWS[row][1]] = 1
    alpha = np.maximum.reduce([worn, streak, dark * 0.85, edge * step(0.4, 0.6, mid) * 0.9])
    base = mix(rust, steel, np.clip(edge * 1.1 + step(0.72, 0.8, worn * mid + 0.1), 0, 1) * 0.8)
    base = mix(base, np.ones((N, N, 3)) * color("1d1714"), dark * 0.8)
    a, b = ROWS["steel"]
    base[a:b] = mix(steel * 0.75, rust, step(0.5, 0.75, big * 0.5 + mid * 0.5) * 0.85)[a:b]
    a, b = ROWS["rubber"]
    base[a:b] = (color("26231f") * (0.7 + 0.6 * mid[..., None]))[a:b]
    a, b = ROWS["torn"]
    base[a:b] = mix(rust * 0.85, steel, step(0.6, 0.8, fine * 0.6 + mid * 0.5))[a:b]
    alpha = np.maximum(alpha, kind)
    height -= worn * 2.2
    save(folder, "trim_color", np.dstack([mix(paint, base, alpha), alpha]))
    save(folder, "trim_normal", normals(height, 0.16))
    bare = np.clip(edge * 0.8 + kind * 0.5, 0, 1)
    rough = 0.52 + 0.4 * alpha - 0.35 * bare * (1 - worn) + 0.12 * (fine - 0.5)
    rough[ROWS["rubber"][0] : ROWS["rubber"][1]] = 0.9
    metal = np.clip(0.35 + 0.5 * bare - 0.45 * worn - dark * 0.4, 0, 1)
    metal[ROWS["rubber"][0] : ROWS["rubber"][1]] = 0
    save(folder, "trim_rough", rough)
    save(folder, "trim_metal", metal)


def ground(folder):
    """Packed, rusty dirt with gravel and slivers of scrap. Kept even, so that the repeat doesn't show. Vertex colors tint it."""
    big, mid, fine = noise(11, 3, 10), noise(12, 10, 50), noise(13, 50, 420)
    r = np.random.default_rng(14)
    height = big * 10 + mid * 9 + fine * 4
    tone = 0.8 + 0.22 * (mid - 0.5) + 0.4 * (fine - 0.5) + 0.12 * (big - 0.5)
    base = np.ones((N, N, 3)) * tone[..., None]
    y, x = np.mgrid[0:N, 0:N].astype(float)
    rough = np.full((N, N), 0.93)
    kinds = [(1500, 2, 6, 0), (260, 5, 11, 0), (70, 3, 17, 1)]
    for count, small, large, sliver in kinds:
        for _ in range(count):
            cx, cy, s, t = r.uniform(0, N), r.uniform(0, N), r.uniform(small, large), r.uniform(0, np.pi)
            k = int(s * 1.5) + 3
            ys, xs = (np.arange(int(cy) - k, int(cy) + k + 1) % N)[:, None], (np.arange(int(cx) - k, int(cx) + k + 1) % N)[None, :]
            dy, dx = np.mgrid[-k : k + 1, -k : k + 1].astype(float)
            u, v = dx * np.cos(t) + dy * np.sin(t), dy * np.cos(t) - dx * np.sin(t)
            if sliver:
                d = np.maximum(np.abs(u) / s, np.abs(v + u * 0.15) / (s * r.uniform(0.16, 0.45)))
            else:
                a = np.arctan2(v, u)
                d = np.hypot(u, v * r.uniform(1, 1.5)) / (s * (0.82 + 0.14 * np.cos(3 * a + r.uniform(0, 6)) + 0.08 * np.cos(5 * a)))
            m = 1 - step(0.82, 1.0, d)
            lift = s * 0.55 * (1 - 0.35 * np.clip(d, 0, 1) ** 2) if not sliver else 4 + u * 0.15
            height[ys, xs] = np.maximum(height[ys, xs], (height[ys, xs] * 0.65 + lift + 3) * m)
            c = np.array([1.0, 0.97, 0.93]) * r.uniform(0.62, 0.95) if not sliver else color(r.choice(["b5aca2", "8d837a", "a88068", "8a6a58"]))
            shade = 1 - 0.2 * step(0.9, 1.05, d) * (1 - step(1.1, 1.45, d))
            base[ys, xs] = mix(base[ys, xs], np.ones_like(base[ys, xs]) * c, m) * shade[..., None]
            if sliver:
                rough[ys, xs] = rough[ys, xs] * (1 - m) + 0.55 * m
    save(folder, "ground_color", base)
    save(folder, "ground_normal", normals(height, 0.11))
    save(folder, "ground_rough", rough)


if __name__ == "__main__":
    trim(sys.argv[1])
    ground(sys.argv[1])
