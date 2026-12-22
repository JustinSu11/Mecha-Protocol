"""The pictures on the lightning dragon and its boulders: python models/kit/dragon_skin.py <folder> writes them as PNG files.

A showpiece may have textures (SHOWPIECES in .lune/meshBudget.luau), and no other part. Players still paint it: each picture
only covers the paint where it has to, so shadows, light edges and cracks stay when the color below them changes. How much it
covers is its alpha, which Roblox calls the Overlay mode. DragonSkin_glow says where the cracks glow, and the game gives the
glow its color.
"""

import os
import sys

import numpy as np

# Of the picture for Primary, the left part is the scales, once around the body. Right of it are the shades of the head, then
# dark metal, the black of the core, and an eye.
SKIN = 0.72
HEAD = 0.74, 0.88
METAL, BLACK, EYE = (0.905, 0.5), (0.94, 0.5), np.array((0.98, 0.5))
# The picture for Accent and Secondary: one column for each kind, dark to light to the right, and in the shade at the top.
KINDS = ("mane", "mouth", "cream", "horn", "claw")

# The colors of the film Justin approved, from dark to light, and the paint each picture is made for.
PAINT = {"Primary": "#2b3a72", "Secondary": "#b4bcda", "Accent": "#c4552c", "Hardware": "#a39c98"}
SCALE, SCALE_EDGE = ("#080a18", "#2b3a72"), "#8fa6f0"
BELLY = "#2a2c48", "#9aa6d6"
HEAD_SKIN = "#0c0e20", "#4a5fa6"
SHADES = {
    "mane": ("#2a0c10", "#8c2c1c", "#ff9a4a"),
    "mouth": ("#1a1030", "#7a68e0"),
    "cream": ("#4a4c68", "#ccd4f4"),
    "horn": ("#6a6a7c", "#e8ecff"),
    "claw": ("#cfc6a4", "#fffdf0"),
}


def shade_at(kind, light, open_):
    """The place of a shade: light goes from 0 to 1, and open_ is 1 out in the light and 0 in the deepest shade."""
    u = (KINDS.index(kind) + 0.08 + 0.84 * np.clip(light, 0, 1)) / len(KINDS)
    return np.stack([u, 0.04 + 0.92 * np.clip(open_, 0, 1)], 1)


def skin_at(light, open_):
    u = HEAD[0] + (HEAD[1] - HEAD[0]) * np.clip(light, 0, 1)
    return np.stack([u, 0.04 + 0.92 * np.clip(open_, 0, 1)], 1)


def linear(code):
    c = np.array([int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def ramp(colors, t):
    t = np.clip(t, 0, 1)[..., None]
    if len(colors) == 2:
        return linear(colors[0]) * (1 - t) + linear(colors[1]) * t
    # The mane turns orange only at its tips.
    c = ramp(colors[:2], t[..., 0] * 1.6)
    tip = np.clip((t - 0.55) / 0.45, 0, 1)
    tip = tip * tip * (3 - 2 * tip) * 0.85
    return c * (1 - tip) + linear(colors[2]) * tip


def over(target, paint):
    """The picture that turns this paint into the target while it covers as little of the paint as it can."""
    p, t = linear(paint), np.clip(target, 0, 1)
    a = np.where(t < p, 1 - t / p, (t - p) / (1 - p)).max(-1, keepdims=True)
    a = np.clip(a, 1 / 255, 1)
    c = np.clip((t - p * (1 - a)) / a, 0, 1)
    return np.concatenate([srgb(c), a], -1)


def save(folder, name, picture, size):
    """Drawn bigger than it is kept: the small pictures look the same on the part and need a quarter of the memory or less."""
    from PIL import Image

    whole = Image.fromarray((np.clip(picture, 0, 1) * 255 + 0.5).astype(np.uint8))
    whole.resize((size, size), Image.Resampling.BOX).save(os.path.join(folder, f"{name}.png"))


def bumps(height, strength):
    """A normal map, the way Roblox reads it: green is up."""
    x = np.roll(height, -1, 1) - np.roll(height, 1, 1)
    y = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    n = np.stack([-x * strength, y * strength, np.ones_like(x)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5


def cracks(u, v, cells=7, seed=4):
    """1 on the lines between uneven cells, like a dry lake, and 0 away from them. It starts over at every edge."""
    spots = np.random.default_rng(seed).uniform(size=(cells, cells, 2))
    x = u * cells + 0.25 * np.sin(v * 6 * np.pi)
    y = v * cells
    a, b = np.floor(x).astype(int), np.floor(y).astype(int)
    first, second = np.full(u.shape, 9.0), np.full(u.shape, 9.0)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            spot = spots[(a + i) % cells, (b + j) % cells]
            d = np.hypot(a + i + spot[..., 0] - x, b + j + spot[..., 1] - y)
            second = np.minimum(second, np.maximum(first, d))
            first = np.minimum(first, d)
    gap = second - first
    return np.exp(-((gap / 0.05) ** 2)) + 0.25 * np.exp(-((gap / 0.16) ** 2))


def scales(u, v, across=16, along=22):
    """Rows of round scales that lie over each other, and plates under the belly: how light, how much of an edge, and
    whether it is the belly."""
    pick = np.random.default_rng(7).uniform(0.82, 1.12, (along, across))
    light, edge = np.zeros_like(u), np.zeros_like(u)
    row = np.floor(v * along).astype(int)
    for back in range(3):  # rows further to the front lie on top of the ones behind them
        r = row - back
        shift = (r % 2) * 0.5
        k = np.floor(u * across - shift)
        x, y = (u * across - shift - k - 0.5) * 2, (v * along - r) / 2.05
        inside = np.sqrt(np.clip(1 - np.clip((y - 0.34) / 0.66, 0, 1) ** 2, 0, 1)) - np.abs(x) * 0.98
        on = (inside > 0) & (y <= 1)
        rim = np.clip(1 - np.minimum(inside, (1 - y) * 2.2) / 0.2, 0, 1)
        own = (0.42 + 0.58 * np.clip(y, 0, 1)) * pick[r % along, k.astype(int) % across] - 0.16 * np.exp(-((x / 0.13) ** 2)) * (y < 0.85)
        light = np.where(on, own, light)
        edge = np.where(on, rim**1.6, edge)
    angle = np.abs(u - 0.5) * 360
    border = 139 + 3 * np.sin(v * 24 * np.pi)
    belly, plate = angle > border, (v * 12) % 1
    light = np.where(belly, 0.55 + 0.5 * plate, light)
    edge = np.where(belly, np.clip((plate - 0.84) / 0.16, 0, 1), edge)
    return light * (1 - 0.6 * np.clip(1 - np.abs(angle - border) / 3.2, 0, 1)), edge, belly


def skin(folder, n=1024):
    x, y = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    u = np.clip(x / SKIN, 0, 1)
    light, edge, belly = scales(u, y)
    back = np.abs(u - 0.5)[..., None] * 2  # 0 on the back, 1 under the belly
    glow = np.clip(cracks(u, y), 0, 1)
    dark = ramp(SCALE, light * (0.62 + 0.75 * back[..., 0]))
    dark += (linear(SCALE_EDGE) - dark) * edge[..., None] * (0.3 + 0.45 * back)
    under = ramp(BELLY, light - 0.1)
    under += (linear(BELLY[1]) - under) * edge[..., None] * 0.5
    color = np.where(belly[..., None], under, dark)
    # The glow is multiplied by the color below it, so that has to be gray there. A white one would shine cream in the sun.
    color = color * (1 - glow[..., None]) + 0.25 * glow[..., None]
    glow = np.clip(glow + 0.06 * edge * ~belly, 0, 1)
    side = x > SKIN + 0.005
    head = ramp(HEAD_SKIN, (x - HEAD[0]) / (HEAD[1] - HEAD[0])) * np.clip((y - 0.04) / 0.92, 0, 1)[..., None]
    head = np.where((x > 0.89)[..., None], linear("#262430"), head)
    head = np.where((x > 0.922)[..., None], linear("#050408"), head)
    eye = x > 0.96
    pupil = (np.abs(x - EYE[0] - 0.001) < 0.0025) & (np.abs(y - EYE[1]) < 0.011)
    head = np.where(eye[..., None], np.where(pupil[..., None], 0.004, 0.25), head)
    color, glow = np.where(side[..., None], head, color), np.where(side, eye & ~pupil, glow)
    save(folder, "DragonSkin_color", over(color, PAINT["Primary"]), 512)
    save(folder, "DragonSkin_glow", glow, 512)


def shades(folder, n=256):
    x, y = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    open_ = np.clip((y - 0.04) / 0.92, 0, 1)[..., None]
    out = np.zeros((n, n, 4))
    for i, kind in enumerate(KINDS):
        mine = np.floor(x * len(KINDS)) == i
        color = ramp(SHADES[kind], (x * len(KINDS) - i - 0.08) / 0.84) * open_
        out[mine] = over(color, PAINT["Accent" if kind in ("mane", "mouth") else "Secondary"])[mine]
    save(folder, "DragonShades_color", out, 128)


def rock(folder, n=512):
    pick = np.random.default_rng(3)
    x, y = np.meshgrid(np.arange(n) / n, np.arange(n) / n)

    def noise(size):
        """Soft spots of about 1/size of the picture, that go on over its edges."""
        value = pick.uniform(size=(size, size))
        a, b = np.floor(x * size).astype(int), np.floor(y * size).astype(int)
        s, t = x * size - a, y * size - b
        s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t)
        at = lambda i, j: value[(b + j) % size, (a + i) % size]  # noqa: E731
        return (at(0, 0) * (1 - s) + at(1, 0) * s) * (1 - t) + (at(0, 1) * (1 - s) + at(1, 1) * s) * t

    f = sum(0.5 / 1.8**k * noise(4 << k) for k in range(6))
    where = noise(6) - 0.5 + 0.5 * (f - 0.5)
    crack = np.exp(-((where / 0.02) ** 2))
    lip = np.exp(-(((where - 0.05) / 0.025) ** 2))
    # Broken stone: uneven facets of two sizes, each leaning its own way, with light worn edges between the big ones.
    high, tone, edge = f * 0.5 - 0.6 * crack, 0, 0
    for cells, much in ((5, 1.0), (13, 0.4)):
        spots, lean = pick.uniform(size=(cells, cells, 2)), pick.uniform(-1, 1, size=(cells, cells, 3))
        u, v = x * cells + 0.5 * (noise(4) - 0.5), y * cells + 0.5 * (noise(4) - 0.5)
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        first, second = np.full(u.shape, 9.0), np.full(u.shape, 9.0)
        rise, shade = np.zeros_like(u), np.zeros_like(u)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                k = (i + di) % cells, (j + dj) % cells
                dx, dy = i + di + spots[k][..., 0] - u, j + dj + spots[k][..., 1] - v
                d = np.hypot(dx, dy)
                near = d < first
                second = np.where(near, first, np.minimum(second, d))
                first = np.where(near, d, first)
                rise = np.where(near, dx * lean[k][..., 0] + dy * lean[k][..., 1], rise)
                shade = np.where(near, lean[k][..., 2], shade)
        high = high + 0.6 * much * rise
        tone = tone + 0.09 * much * (shade + rise)
        edge = edge + much * np.exp(-(((second - first) / 0.07) ** 2)) * noise(9)
    gray = np.clip(0.2 + f * 0.6 + tone + 0.24 * edge + 0.1 * lip - 0.3 * crack, 0, 1)
    gray = np.where(gray <= 0.04045, gray / 12.92, ((gray + 0.055) / 1.055) ** 2.4)
    save(folder, "Boulder_color", over(gray[..., None] * linear("#e6dcd6"), PAINT["Hardware"]), 256)
    save(folder, "Boulder_normal", bumps(high, 7), 256)


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for draw in (skin, shades, rock):
        draw(sys.argv[1])
