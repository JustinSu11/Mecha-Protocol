"""A white 4x4 sheet of one tongue of flame over its life, for the game to tint. python flame.py <out.png>"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
N, S = 16, 512                    # frames, working size
rng = np.random.default_rng(4)
def noise(shape, sigma):
    n = gaussian_filter(rng.standard_normal(shape), sigma, mode="wrap"); return n / n.std()
big = noise((S * 3, S), (34, 20)); fine = noise((S * 3, S), (15, 7)); bend = noise((S * 3, S), (70, 200))
y, x = np.mgrid[0:S, 0:S].astype(float); u = (x / S - .5) * 2; v = 1 - y / S   # v: 0 at the root, 1 at the top
def at(n, up, sx=1.0, dx=0.0): return map_coordinates(n, [(y * 1.0 + up) % n.shape[0], (S / 2 + (x - S / 2) * sx + dx) % S], order=1, mode="wrap")
def frame(t):
    up = t * S * 1.5
    sway = at(bend, up) * .13 * v ** 1.2 + at(big, up * 1.15) * .05 * v
    tall = .5 + .44 * (1 - (1 - min(t / .35, 1)) ** 2)        # grows fast
    f = np.clip((v - .05) / tall, 0, 1.4)
    wide = .40 * np.sin(np.pi * np.clip(f, 0, 1) ** .55) ** .9 * (1 - .35 * f) + 1e-3
    d = 1 - np.abs(u + sway) / wide                             # 1 on the spine, 0 on the edge
    d = np.where((f >= 1) | (v < .05), -1, d)
    die = np.clip((t - .5) / .5, 0, 1)
    d = d + at(big, up * 1.2, 1.2) * (.16 + .2 * f) + at(fine, up * 1.5) * (.10 + .16 * f) - die * 1.35 - f * .22
    body = np.clip(d / .30, 0, 1); body = body * body * (3 - 2 * body)
    core = np.clip((d - .32) / .4, 0, 1)
    a = body * (.5 + .5 * core) * np.clip(t / .06 + .35, 0, 1)
    edge = np.clip((1 - np.abs(u)) / .12, 0, 1) * np.clip(v / .06, 0, 1) * np.clip((1 - v) / .06, 0, 1)
    a = np.maximum(a, .30 * gaussian_filter(a, 16)) * edge
    return a, .74 + .26 * core
c = 256; sheet = np.zeros((4 * c, 4 * c, 4), np.uint8)
for i in range(N):
    a, l = frame(i / (N - 1) * .97)
    im = (np.dstack([l, l, l, a]) * 255).clip(0, 255).astype(np.uint8)
    im = np.asarray(Image.fromarray(im, "RGBA").resize((c, c), Image.LANCZOS))
    r, k = divmod(i, 4); sheet[r * c:(r + 1) * c, k * c:(k + 1) * c] = im
Image.fromarray(sheet, "RGBA").save(sys.argv[1])
