"""Draws the ground of the arenas: sand with wind ripples, gravel, cracked crust, a packed road, layered rock and sawn stone.

    python3 ground_textures.py <out folder>

writes a color, a normal and a height picture for each. They have hardly any color of their own: terrain:SetMaterialColor tints them
(KINDS in arena_ground.luau), so all maps share them. Each repeats without a seam. STUDS in arena_ground.luau says how many
studs one covers, and the sizes here are for those numbers: plates of dry mud 4 studs wide, stones of 1 to 2 and ripples of 4.
Everybody knows how large those are. Drawn larger, they turn a mech of 100 studs into a person.

Looked at before drawing: the red sand with stone clusters and wind streaks in MechWarrior 5, the desert of Mecha BREAK at mech
speed, and the cliffs of Crossout and Sand Land with layers of uneven thickness (docs/maps/arena-critique.md has the links).
"""

import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

SIDE = 2048
# How bright each is on average, as light and not as a number in the file. The tints count on it.
MEAN = 0.6
# A height of 1 / DEEP of its width is as much as a picture of heights can hold.
DEEP = 20


def soft(size, seed, stretch=(1, 1)):
    """Seamless noise around 0 with a spread of 1. `size` is how wide its blobs are, as a share of the picture."""
    white = np.fft.rfft2(np.random.default_rng(seed).standard_normal((SIDE, SIDE)))
    v, u = np.fft.fftfreq(SIDE)[:, None] * SIDE, np.fft.rfftfreq(SIDE)[None, :] * SIDE
    keep = np.exp(-(((u * stretch[0]) ** 2 + (v * stretch[1]) ** 2) * (size * 1.6) ** 2))
    field = np.fft.irfft2(white * keep, s=(SIDE, SIDE))
    field -= field.mean()
    return (field / field.std()).astype(np.float32)


def rough(size, seed, stretch=(1, 1), octaves=5):
    """The same with ever finer noise in it."""
    return sum(soft(size / 2**k, seed * 31 + k, stretch) * 0.55**k for k in range(octaves))


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def cells(count, seed, bend=0.0, squash=1.0):
    """For each pixel, how far it is from the border of its cell and which cell it's in, for cells around random points."""
    points = np.random.default_rng(seed).random((count, 2))
    around = np.concatenate([points + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    number = np.tile(np.arange(count), 9)
    near = np.all((around > -0.25) & (around < 1.25), axis=1)
    y, x = np.mgrid[0:SIDE, 0:SIDE] / SIDE
    x, y = x + soft(0.05, seed + 1) * bend, y + soft(0.05, seed + 2) * bend
    far, which = cKDTree(around[near] * (1, squash)).query(np.c_[x.ravel(), y.ravel() * squash], k=2, workers=-1)
    return ((far[:, 1] - far[:, 0]) * np.sqrt(count)).reshape(SIDE, SIDE), number[near][which[:, 0]].reshape(SIDE, SIDE)


def stones(count, least, most, seed, where=None):
    """Stones that lie on the ground: their height (0 = none), and a brightness for each. Sizes are shares of the picture."""
    pick = np.random.default_rng(seed)
    high, bright = np.zeros((SIDE, SIDE), np.float32), np.ones((SIDE, SIDE), np.float32)
    placed = 0
    while placed < count:
        cx, cy = pick.random(2)
        if where is not None and pick.random() > where[int(cy * SIDE), int(cx * SIDE)]:
            continue
        placed += 1
        size = least * (most / least) ** (pick.random() ** 2.2)
        half = int(size * SIDE * 1.5) + 2
        ys, xs = np.arange(-half, half + 1), np.arange(-half, half + 1)
        row, column = (int(cy * SIDE) + ys) % SIDE, (int(cx * SIDE) + xs) % SIDE
        x, y = np.meshgrid(xs / (size * SIDE), ys / (size * SIDE))
        # A stone has flat sides: it's what is left between a few straight cuts.
        far = np.full(x.shape, -9.0)
        turn, long = pick.uniform(0, 6.28), pick.uniform(1.0, 1.7)
        for k in range(7):
            a = turn + k * 0.9 + pick.uniform(-0.25, 0.25)
            far = np.maximum(far, (x * np.cos(a) + y * np.sin(a) * long) / pick.uniform(0.72, 1.0))
        shape = np.clip((1 - far) * 2.4, 0, 1) ** 0.7 * size
        lit = shape > high[np.ix_(row, column)]
        high[np.ix_(row, column)] = np.where(lit, shape, high[np.ix_(row, column)])
        bright[np.ix_(row, column)] = np.where(lit, pick.uniform(0.62, 1.12), bright[np.ix_(row, column)])
    return high, bright


def shade(height, strength):
    """What light from everywhere leaves in the hollows of a height, given as a share of the picture."""
    deep = sum(np.clip(ndimage.gaussian_filter(height, SIDE * s, mode="wrap") - height, 0, None) / s for s in (0.002, 0.006, 0.02))
    return 1 / (1 + deep * strength)


def sand():
    """Drifted sand: ripples where the wind reached it, smooth where it didn't, and small stones that it left behind."""
    y, x = np.mgrid[0:SIDE, 0:SIDE] / SIDE
    bend = soft(0.16, 1) * 0.02 + soft(0.05, 2) * 0.004
    wave = (x + y * 3 + bend * 3) * 10  # whole numbers, so it repeats
    ripple = np.abs(((wave % 1) - 0.72) / np.where(wave % 1 < 0.72, 0.72, 0.28))
    ripple = 1 - ripple  # a long side to the wind and a short one behind
    ripples = smooth(-0.5, 0.9, soft(0.14, 3) + soft(0.03, 4) * 0.25)
    bare = smooth(0.5, 1.5, soft(0.1, 5) + soft(0.02, 6) * 0.3) * (1 - ripples)
    high, bright = stones(900, 0.0016, 0.011, 7, 0.04 + bare)
    height = ripple * ripples * 0.0025 + soft(0.1, 8) * 0.004 + rough(0.012, 9) * 0.00035 + high * 0.8
    light = 0.9 + 0.08 * (ripple - 0.5) * ripples - 0.07 * bare + soft(0.2, 10) * 0.035 + rough(0.02, 11, (1, 3)) * 0.03
    light = np.where(high > 0, light * (0.62 + 0.36 * bright), light)
    return light * shade(height, 0.42), height, 0.03


def gravel():
    """What fell off the cliffs: stones of all sizes, with sand between them."""
    high, bright = stones(17000, 0.003, 0.011, 21, smooth(-1.1, 0.7, soft(0.12, 22)) + 0.12)
    few, tone = stones(90, 0.011, 0.024, 26)
    high, bright = np.maximum(high, few), np.where(few > high, tone, bright)
    height = high * 0.75 + rough(0.05, 23) * 0.0022 + rough(0.008, 24) * 0.0003
    light = np.where(high > 0, 0.8 + (bright - 0.87) * 0.5, 0.76) + rough(0.03, 25) * 0.04 + soft(0.2, 27) * 0.03
    return light * shade(height, 0.55), height, 0.04


def crust():
    """Ground where water stood once: plates with cracks between them and curled edges, and sand that filled them again."""
    count = 4500  # plates of 2 to 3 studs: larger ones make a mech look small
    edge, which = cells(count, 31, 0.0025)
    tone = np.random.default_rng(33).uniform(0.93, 1.06, count)[which]
    worn = smooth(-0.35, 0.8, soft(0.1, 35) + soft(0.03, 38) * 0.4)
    # Now and then two plates still hang together.
    open_ = smooth(-1.5, -0.3, soft(0.008, 34))
    crack = np.maximum(1 - (1 - smooth(0.02, 0.17, edge)) * open_, worn * 0.9)
    curl = np.exp(-(((edge - 0.26) / 0.1) ** 2)) * (1 - worn)
    height = crack * 0.0012 + curl * 0.0003 + rough(0.03, 36) * 0.0006
    light = (0.74 + 0.2 * crack) * (1 + (tone - 1) * (1 - worn)) + curl * 0.02 + rough(0.05, 37) * 0.035 + soft(0.22, 39) * 0.035
    return light * shade(height, 0.8), height, 0.02


def broken(count, squash, seed, bend=0.006):
    """Pieces that stone broke into, `squash` times as wide as they are high. For each pixel: how far its piece stands out, how
    much it leans to a side and up, all from -1 to 1, and how far the pixel is from the border of its piece."""
    pick = np.random.default_rng(seed)
    points = pick.random((count, 2))
    y, x = np.mgrid[0:SIDE, 0:SIDE] / SIDE
    x = x + soft(0.05, seed + 1) * bend + rough(0.012, seed + 2) * bend * 0.18
    y = y + soft(0.05, seed + 3) * bend + rough(0.012, seed + 4) * bend * 0.18
    around = np.concatenate([points + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    far, which = cKDTree(around * (1, squash)).query(np.c_[x.ravel(), y.ravel() * squash], k=2, workers=-1)
    first = which[:, 0]
    u, v = ((x.ravel() - around[first, 0]).reshape(SIDE, SIDE), (y.ravel() - around[first, 1]).reshape(SIDE, SIDE))
    wide = np.sqrt(1 / (count * squash)) * squash
    piece = (first % count).reshape(SIDE, SIDE)
    side, up = pick.uniform(-1, 1, count)[piece], pick.uniform(-1, 1, count)[piece]
    return (
        pick.uniform(-1, 1, count)[piece],
        side * u / wide,
        up * v / wide * squash,
        side,
        ((far[:, 1] - far[:, 0]) / wide).reshape(SIDE, SIDE),
    )


def road():
    """Earth that heavy machines pressed flat: trodden clods, dust and small stones in it. It has no direction, because the same
    picture lies under roads that run every way. The tracks on it are pieces of their own (tracks.py)."""
    clods = np.abs(rough(0.03, 46, octaves=4))
    pressed = smooth(-0.8, 1.0, soft(0.07, 43) + soft(0.02, 44) * 0.35)
    height = rough(0.06, 47) * 0.0016 + clods * (0.0012 - 0.0007 * pressed) + rough(0.006, 50, octaves=3) * 0.0001
    light = 0.78 + 0.035 * pressed + clods * 0.03 + rough(0.007, 48, octaves=3) * 0.013 + soft(0.13, 49) * 0.015
    high, bright = stones(2600, 0.0014, 0.0075, 56, smooth(-0.4, 1.4, soft(0.09, 57)) + 0.08)
    height += high * 0.45
    light = np.where(high > 0, light * (0.72 + 0.3 * bright), light)
    return light * shade(height, 0.5), height, 0.03


def rock():
    """A cliff from the side: stone that split from top to bottom into tall pieces of uneven width, and each of them again into
    smaller ones, as in Sand Land's red canyon. Every piece has a flat face that leans its own way, so the light shows them, not
    drawn lines. The color bands come from LAYERS in arena_ground.luau."""
    big, big_side, big_up, turned, far = broken(34, 0.22, 61, 0.012)
    mid, mid_side, mid_up, leant, near = broken(210, 0.5, 71, 0.007)
    small, small_side, small_up, tilted, _ = broken(1500, 0.8, 81, 0.004)
    # The small pieces show where the face of a big one broke off, and the rest of it is worn smooth.
    raw = smooth(-0.5, 1.1, soft(0.1, 91, (1, 0.6)) + soft(0.03, 92) * 0.3)
    height = big * 0.0026 + (big_side + big_up * 0.4) * 0.006
    height += (mid * 0.002 + (mid_side + mid_up * 0.5) * 0.0028) * (0.35 + 0.65 * raw)
    # The edges of the pieces are worn. A sharp step turns so far from the light that it's a black line along the cliff.
    height = ndimage.gaussian_filter(height, 6, mode="wrap")
    height += (small * 0.0008 + (small_side + small_up) * 0.0011) * raw
    pits = rough(0.03, 68, (1.15, 0.85), 6)
    fine = rough(0.004, 70, octaves=3)
    height = ndimage.gaussian_filter(height, 1.5, mode="wrap") + pits * 0.0006 + fine * 0.00012
    # The layers that the sand was laid down in: thin beds that run across the pieces.
    beds = soft(0.006, 95, (9, 1)) * 0.6 + soft(0.016, 96, (7, 1))
    height += beds * 0.00022
    # What a pilot sees from right beside it: grains, thin beds that broke off in short lines, and small holes.
    # Without them the rock is a blur, because its other shapes are larger than a door.
    grain = rough(0.0016, 97, octaves=2)
    lines = smooth(0.8, 1.6, soft(0.002, 98, (13, 1))) * smooth(-0.4, 0.8, soft(0.03, 99, (2, 1)))
    holes = smooth(1.7, 2.3, soft(0.0024, 102, (1.4, 1)) + soft(0.02, 103) * 0.5)
    # In places, and never all over, thin sheets flaked off: from afar the same small thing everywhere looks like fur.
    peeled = smooth(0.35, 0.75, soft(0.045, 106, (1.7, 1)) + soft(0.012, 107) * 0.35)
    flakes = np.floor(rough(0.014, 104, (1.6, 1), 4) * 1.2) * peeled
    sheets = ndimage.gaussian_filter(np.clip(flakes, -2, 2), 0.7, mode="wrap")
    height += grain * 0.00014 - lines * 0.0006 - holes * 0.0008 + sheets * 0.0006
    # A few cracks between the big pieces, from a hair to half a stud wide, and closed over most of their length. A pilot stands right
    # beside this rock, and there a wider crack is a black brush stroke.
    open_ = smooth(1.1, 2.4, soft(0.06, 94, (1, 0.5)))
    crack = open_ * smooth(0.012 + 0.03 * open_, 0.0, far)
    height -= crack * 0.0012
    light = 0.8 * (1 + turned * 0.05 + (leant * 0.055 + mid * 0.03) * (0.35 + 0.65 * raw) + tilted * 0.03 * raw)
    light = light * (1 + pits * 0.022 + fine * 0.016 + beds * 0.018) - crack * 0.04
    light = light * (1 + grain * 0.08 + sheets * 0.05) - lines * 0.14 - holes * 0.18
    return light * shade(height, 0.13), height, 0.03


def stone():
    """The wall of a quarry: a line for each time the saw came down, scratches along it, and halves of the holes that were
    drilled to split the blocks off."""
    y, x = np.mgrid[0:SIDE, 0:SIDE] / SIDE
    pick, lines, holes = np.random.default_rng(81), 8, 5
    level = y * lines + soft(0.2, 82) * 0.02
    row, within = np.floor(level).astype(int) % lines, level % 1
    cut = np.minimum(within, 1 - within)
    tone = pick.uniform(0.9, 1.04, lines)[row]
    height = pick.uniform(-1, 1, lines)[row] * 0.0016 + smooth(0, 0.035, cut) * 0.0028
    scratch = soft(0.004, 83, (9, 0.35)) + soft(0.012, 84, (7, 0.4))
    light = tone * (0.8 + 0.1 * smooth(0, 0.04, cut)) + scratch * 0.006
    height += scratch * 0.00005
    offset = pick.uniform(0, 1, lines)[row]
    across = np.abs(((x * holes + offset) % 1) - 0.5) / holes
    which = np.floor(x * holes + offset).astype(int) % holes
    drilled = (pick.random((lines, holes)) < 0.62)[row, which] * smooth(0.05, 0.1, within) * smooth(0.98, 0.8, within)
    groove = np.sqrt(np.clip(1 - (across / 0.006) ** 2, 0, 1)) * drilled
    height -= groove * 0.004
    light -= groove * 0.16
    split = np.abs(soft(0.07, 86, (1.2, 0.6)))  # hair cracks, only here and there
    crack = smooth(0.02, 0.0, split) * smooth(0.6, 1.4, soft(0.12, 87))
    chips = smooth(1.0, 2.6, rough(0.016, 88) + 1.1 * smooth(0.12, 0.0, cut))
    height -= crack * 0.0016 + chips * 0.0016
    grain = rough(0.02, 89, octaves=6)
    height += grain * 0.0004
    light = light - crack * 0.2 - chips * 0.06 + grain * 0.02 + soft(0.06, 91) * 0.02 + soft(0.2, 90) * 0.03
    return light * shade(height, 0.6), height, 0.03


def normal(height):
    """Roblox counts green up, as OpenGL does. A height is a share of the picture's width."""
    down = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * SIDE / 2
    right = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * SIDE / 2
    out = np.dstack([-right, down, np.ones_like(height)])
    return out / np.linalg.norm(out, axis=2, keepdims=True)


def main(folder):
    os.makedirs(folder, exist_ok=True)
    for draw in (sand, gravel, crust, road, rock, stone):
        light, height, warm = draw()
        light = np.clip(light, 0.02, None) ** 2.2
        light = np.clip(light * (MEAN / light.mean()), 0, 1)
        # What is bright is a little warmer than what lies in the shade.
        lean = (light - light.mean()) * warm
        color = np.dstack([light + lean, light, light - lean])
        color = np.where(color <= 0.0031308, color * 12.92, 1.055 * np.clip(color, 0, 1) ** (1 / 2.4) - 0.055)
        name = "Ground" + draw.__name__.title()
        Image.fromarray(np.uint8(np.clip(color, 0, 1) * 255)).save(os.path.join(folder, f"{name}Color.png"))
        turned = normal(ndimage.gaussian_filter(height, 0.8, mode="wrap")) * 0.5 + 0.5
        small = Image.fromarray(np.uint8(turned * 255)).resize((SIDE // 2, SIDE // 2), Image.LANCZOS)
        small.save(os.path.join(folder, f"{name}Normal.png"))
        # For the drawings in Blender, which can't lay a Normal on a cliff from three sides.
        high = np.uint16(np.clip(0.5 + ndimage.gaussian_filter(height, 0.8, mode="wrap") * DEEP, 0, 1) * 65535)
        Image.fromarray(high).save(os.path.join(folder, f"{name}Height.png"))
        print(name, light.mean().round(3))


if __name__ == "__main__":
    main(sys.argv[1])
