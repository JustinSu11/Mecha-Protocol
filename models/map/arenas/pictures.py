"""Draws the rock and the open ground of maps 2 to 8: a cliff, earth, snow and rough grass.

    python3 pictures.py <out folder>

writes a color and a normal picture for each, gray, so that a map tints them. Each repeats without a seam.

Ten critics called the ground of these maps a carpet and their cliffs a blur. The pictures of the first arena (ground_textures.py)
have details of 1 to 4 studs. From the head of a mech, 100 to 600 studs away, those are single pixels: noise. These have shapes of 5
to 60 studs and are laid over 240 studs instead of 80. And a normal map does nothing in the shade, where the light comes from
everywhere, so the light that a ledge or a stone takes away is painted into the color.

Looked at before drawing: the red cliffs of Crossout (thick beds, black gaps under them), the limestone of World of Tanks (blocks of
unlike size with pale edges) and its stony ground, the dirt of Wreckfest, and snow that wind cut into ridges (sastrugi). The links are
in critic/SOURCES.txt.
"""

import os
import sys

import ground_textures as first
import numpy as np
from ground_textures import SIDE, rough, shade, smooth, soft, stones
from PIL import Image
from scipy import ndimage

import folders  # noqa: F401  puts the first arena's scripts on the path


def blur(field, size):
    return ndimage.gaussian_filter(field, size * SIDE, mode="wrap")


def bender(much, seed):
    """Gives a function that bends a field the way water and wind do, always the same way."""
    y, x = np.mgrid[0:SIDE, 0:SIDE].astype(float)
    way = [
        (soft(0.09, seed + k) * 0.022 + soft(0.03, seed + k + 5) * 0.007 + soft(0.01, seed + k + 9) * 0.0016)
        * much
        * SIDE
        for k in (1, 2)
    ]
    return lambda field: ndimage.map_coordinates(field, [y + way[0], x + way[1]], order=1, mode="grid-wrap")


def chisel(height, count, big, small, seed, bite, steep, flat=2.2, where=None, tall=0.45):
    """Knocks `count` chips off a height, from `big` to `small`. Each is a plane that leans its own way, up to `flat` times as wide as
    it is high, and takes away what stands above it. `where` is how likely a chip is at a place."""
    pick = np.random.default_rng(seed)
    for size in np.geomspace(big, small, count):
        i, j = pick.integers(0, SIDE, 2)
        size = size * pick.uniform(0.7, 1.4)
        across = max(int(size * SIDE * flat ** pick.uniform(-tall, 1)), 3)
        up = max(int(size * SIDE / flat ** pick.uniform(-tall, 1)), 3)
        lean, turn = (pick.normal(0, 0.8), pick.normal(0, 0.55)), pick.uniform(-0.3, 0.3)
        if where is not None and where[i, j] < pick.random():
            continue
        here = np.ix_(np.arange(i - up, i + up + 1) % SIDE, np.arange(j - across, j + across + 1) % SIDE)
        v, u = np.meshgrid(np.linspace(-1, 1, 2 * up + 1), np.linspace(-1, 1, 2 * across + 1), indexing="ij")
        u, v = u * np.cos(turn) - v * np.sin(turn), v * np.cos(turn) + u * np.sin(turn)
        part = height[here]
        plane = np.percentile(part[::4, ::4], 86) - bite * size + steep * size * (lean[0] * v + lean[1] * u)
        edge = np.maximum(np.abs(u), np.abs(v)) + 0.18 * u * v
        height[here] = np.minimum(part, plane + np.clip(edge - 0.72, 0, None) ** 1.5 * size * 6)
    return height


def sky_light(height):
    """How much light of the sky, more of it from above, reaches each point of a wall past what stands out around it."""
    down = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * SIDE / 2
    right = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * SIDE / 2
    out = np.dstack([-right, down, np.ones_like(height)])
    out /= np.linalg.norm(out, axis=2, keepdims=True)
    total, most = np.zeros_like(height), 0
    steps = sorted({round(v) for v in np.geomspace(1.5, 0.075 * SIDE, 14)})
    for angle in np.radians(np.arange(0, 360, 30)):
        x, y = np.cos(angle), np.sin(angle)
        rise = np.zeros_like(height)
        for far in steps:
            there = np.roll(height, (round(y * far), -round(x * far)), (0, 1))
            rise = np.maximum(rise, (there - height) * SIDE / far)
        free = 1 - np.sin(np.arctan(rise))
        weight = 0.35 + 1.1 * max(y, 0) + 0.15 * max(-x, 0)
        for high in (0.35, 0.9):
            to = (x * np.cos(high), y * np.cos(high), np.sin(high))
            total += weight * free * np.clip(out @ np.array(to), 0, None)
            most += weight
    return total / most, out


def cliff():
    """A wall of layered stone: great faces, long ledges and a few tall splits, and ever smaller chips where it broke not long ago."""
    height = soft(0.2, 30, (1, 0.6)) * 0.020 + soft(0.09, 31, (1, 0.5)) * 0.011 + soft(0.035, 32) * 0.003
    height = np.maximum(height, np.percentile(height, 30))  # or its deepest hollows stay soft dents
    raw = smooth(-0.6, 0.8, soft(0.085, 35, (1.3, 0.8)))
    height = chisel(height, 60, 0.26, 0.14, 41, 0.02, 0.15, 1.8)
    height = chisel(height, 14, 0.19, 0.12, 45, 0.03, 0.10, 5.0, tall=0)
    height = chisel(height, 9, 0.17, 0.10, 46, 0.03, 0.12, 0.22, tall=0)
    height = chisel(height, 260, 0.13, 0.05, 42, 0.02, 0.17, 1.9)
    height = chisel(height, 1500, 0.05, 0.016, 43, 0.018, 0.20, 2.0, 0.25 + 0.75 * raw)
    height = chisel(height, 6000, 0.016, 0.005, 44, 0.022, 0.17, 1.7, 0.08 + 0.8 * raw)
    height += rough(0.02, 61, (1.3, 0.9), 6) * 0.0006
    light, out = sky_light(height)
    edges = np.clip((blur(height, 0.0012) - blur(height, 0.006)) / 0.0012, -1.5, 1.5)
    tone = 1 + rough(0.08, 71, (2, 1), 5) * 0.035 + rough(0.004, 75, octaves=3) * 0.025
    tone += soft(0.2, 74, (1, 2)) * 0.05 + edges * 0.05
    # Water left dark streaks, and dust lies on what faces up.
    run = smooth(0.5, 1.7, soft(0.012, 76, (0.6, 0.03)) + soft(0.12, 77) * 0.6)
    dust = smooth(0.25, 0.7, out[..., 1]) * smooth(-0.8, 0.5, soft(0.03, 78, (1.5, 1)))
    light = (0.10 + 0.90 * (light / light.mean()) ** 1.9) * tone * (1 - run * 0.14) + dust * 0.12
    return light, height, (soft(0.14, 79, (0.5, 2)) * 0.5 + dust - run * 0.7) * 0.03


def earth():
    """Open ground: worn earth, with dust in its hollows, trodden hard and cracked elsewhere, and stones in groups."""
    bend = bender(1.0, 200)
    swell = bend(rough(0.11, 203, octaves=6))
    # Shallow, wide washes, deepest in their middle.
    wash = smooth(0.62, 0.0, np.abs(bend(rough(0.1, 204, octaves=4)))) * smooth(-0.6, 0.8, soft(0.14, 205))
    hard = smooth(-0.3, 0.75, bend(rough(0.085, 206, octaves=6)) - 0.5 * wash)
    lumps, _, _, _, far = first.broken(5200, 1.0, 209, 0.007)
    cracks = smooth(0.13, 0.0, far) * hard * smooth(-0.6, 0.8, soft(0.04, 216))
    grit = rough(0.006, 210, octaves=4)
    clumps = smooth(0.5, 1.7, soft(0.045, 211) + soft(0.012, 217) * 0.5)
    high, bright = stones(4200, 0.0018, 0.017, 212, np.clip(clumps + 0.55 * wash, 0, 1) ** 1.3 + 0.035)
    few, tone = stones(34, 0.016, 0.03, 218, clumps + 0.02)
    high, bright = np.maximum(high, few), np.where(few > high, tone, bright)
    height = swell * 0.0050 - wash * 0.0045 + lumps * hard * 0.0006 - cracks * 0.0009 + grit * 0.0004 + high * 0.8
    light = 0.84 - 0.13 * hard - 0.07 * wash + swell * 0.020 + grit * 0.030 + lumps * hard * 0.022 - cracks * 0.10
    light += soft(0.17, 213) * 0.035 + soft(0.05, 214) * 0.022 - clumps * 0.05
    light = np.where(high > 0, 0.60 + 0.42 * (bright - 0.62), light) * shade(height, 0.34)
    return (
        np.clip(light, 0.02, None) ** 1.6,
        height * 0.62,
        ((1 - hard) * 0.6 - wash * 0.5 + soft(0.1, 215) * 0.35) * 0.035,
    )


def snow():
    """Snow that the wind packed and cut: long ridges with a steep side, soft drifts between them, and crumbs of crust."""
    bend = bender(0.8, 300)
    height = np.zeros((SIDE, SIDE))
    for k, (size, high) in enumerate(((0.05, 0.0050), (0.03, 0.0032), (0.018, 0.0018))):
        field = bend(soft(size, 310 + k, (3.6, 1)) + soft(size * 0.35, 320 + k, (2.2, 1)) * 0.32)
        there = smooth(-0.9, 0.7, soft(0.12, 330 + k))
        height += (smooth(0.12, 0.42, field) + 0.35 * np.clip(field, -1, 1)) * high * there
    height += soft(0.13, 340) * 0.005 + rough(0.02, 341, (2, 1), 4) * 0.0005
    crumbs, _ = stones(700, 0.002, 0.009, 342, smooth(0.6, 1.8, soft(0.05, 343)) + 0.02)
    height += crumbs * 0.5 + rough(0.005, 344, octaves=3) * 0.00012
    rise = (np.roll(height, 2, 1) - np.roll(height, -2, 1)) * SIDE / 4
    light = 0.90 + soft(0.16, 345) * 0.012 + rough(0.004, 346, octaves=2) * 0.006 + np.clip(rise, -0.2, 0.2) * 0.10
    light = light * shade(height, 0.30)
    return light**2.2, height * 0.8, (light - light.mean()) * 0.25


def meadow():
    """Rough grass: tussocks with dark ground between them, dry patches, and in a few places bare earth with small stones."""
    bend = bender(1.0, 400)
    thick = smooth(-1.5, 0.5, bend(rough(0.08, 401, octaves=5)))
    high, tone = np.zeros((SIDE, SIDE)), np.zeros((SIDE, SIDE))
    for k, (count, much) in enumerate(((9000, 1.0), (16000, 0.62))):
        near, which = first.cells(count, 410 + k, 0.004)
        pick = np.random.default_rng(420 + k)
        tuft = smooth(0, 0.8, near) * pick.uniform(0.35, 1, count)[which] * much
        tone = np.where(tuft > high, pick.uniform(-1, 1, count)[which], tone)
        high = np.maximum(high, tuft)
    high, tone = blur(high, 0.0022) * 1.15, blur(tone, 0.0026)
    # Blades: fine streaks, along or across, so every tuft has its own direction.
    along, across = (
        soft(0.0011, 431 + k, way) + 0.8 * soft(0.0024, 441 + k, way) for k, way in enumerate(((0.8, 5.0), (5.0, 0.8)))
    )
    way = smooth(-0.5, 0.5, bend(soft(0.010, 433)))
    bare = smooth(1.0, 1.7, bend(rough(0.06, 434, octaves=5)))
    blades = (along * way + across * (1 - way)) * (1 - bare)
    lumps, bright = stones(260, 0.002, 0.011, 435, bare + 0.004)
    grass = high * (0.45 + 0.55 * thick) * (1 - bare)
    dry = smooth(0.1, 1.3, bend(rough(0.07, 437, octaves=5)))
    height = grass * 0.0055 + blades * 0.0006 + rough(0.1, 436) * 0.004 + lumps * 0.7
    light = 0.66 + 0.24 * grass + blades * 0.050 + tone * 0.028 * (1 - bare) + dry * 0.07 + bare * 0.04
    light = np.where(lumps > 0, 0.72 + 0.4 * (bright - 0.62), light + soft(0.16, 438) * 0.025) * shade(height, 0.34)
    warm = (dry * 1.8 + bare * 2.4 + tone * 0.35 - 0.7) * 0.09
    return np.clip(light, 0.02, None) ** 1.9, height * 0.8, warm


# How bright each is on average, as light. The tints count on it (LEFT in looks.py).
PICTURES = {"Cliff": (cliff, 0.564), "Earth": (earth, 0.6), "Snow": (snow, 0.8), "Meadow": (meadow, 0.6)}


def save(folder, name):
    draw, mean = PICTURES[name]
    light, height, warm = draw()
    light = np.clip(light * (mean / light.mean()), 0.02, 1)
    lean = warm * light
    color = np.dstack([light + lean, light, light - lean]).clip(0, 1)
    color = np.where(color <= 0.0031308, color * 12.92, 1.055 * color ** (1 / 2.4) - 0.055)
    Image.fromarray(np.uint8(color * 255)).save(os.path.join(folder, f"Ground{name}Color.png"))
    turned = first.normal(blur(height, 0.0007)) * 0.5 + 0.5
    small = Image.fromarray(np.uint8(turned * 255)).resize((SIDE // 2, SIDE // 2), Image.LANCZOS)
    small.save(os.path.join(folder, f"Ground{name}Normal.png"))
    print(name, light.mean().round(3))


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for name in sys.argv[2:] or PICTURES:
        save(sys.argv[1], name)
