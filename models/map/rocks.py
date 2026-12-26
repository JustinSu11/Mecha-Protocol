"""The rocks that a mech hides behind: weathered towers and walls of layered stone, as in Monument Valley and Bryce Canyon.
Their thin layers and the ledges between them show how large they are. Only nature is bigger than a mech in the arena, and
the dead giants (docs/maps/arena-scale.md).

Sizes are studs of the drawn map, where a mech of normal size is 40 high and the biggest 132. They have no picture of their
own: they take the rock of the cliffs.
"""

import itertools
import math
import random

from draw import move, turn  # it loads Blender
import bmesh
import bpy
import mathutils.geometry
import numpy as np
from mathutils import Vector, noise
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage import measure

# Along, across and up. A butte and a fin hide the biggest mech, a wall and a stack one of normal size. A mech of normal
# size walks through the arch.
ROCKS = {
    "Butte": (150, 120, 150),
    "Fin": (190, 52, 142),
    "Wall": (150, 44, 58),
    "Stack": (58, 50, 74),
    "StackFlat": (58, 50, 74),
    "StackSplit": (58, 50, 74),
    "StackLean": (58, 50, 74),
    "Arch": (170, 46, 112),
    "FaceWide": (210, 46, 120),
    "FaceTall": (130, 48, 180),
    "FaceSteps": (170, 60, 140),
    "FaceSplit": (120, 44, 110),
    "FaceLow": (160, 44, 62),
    "FaceLedge": (150, 40, 34),
    "FaceBank": (120, 40, 17),
}
# Pieces of a cliff: they stand half in the terrain with their back to it (`put_cliffs` in arena_places.py), so that part is left out.
# The last two are for the low edges of canyons. None may have more triangles than this, with all its layers.
FACES, FACE_MOST = ("FaceWide", "FaceTall", "FaceSteps", "FaceSplit", "FaceLow", "FaceLedge", "FaceBank"), 4000
# The ground has its orange layers at the same heights everywhere, and the pieces of cliff wall continue them. So each is stretched
# by the same share in height, and `put_cliffs` sets it down so that its layers meet those of the ground. These are the layers of
# the ground that they show, in studs of the game over the lowest of them (LAYERS in arena_ground.luau).
FACE_TALL = 1.45
GROUND_BANDS = ((0, 40), (198, 260), (394, 422))
# Where the lowest layer of each begins, in studs of the drawn piece before it is stretched.
FACE_BAND = {"FaceWide": 24.0, "FaceTall": 36.0, "FaceSteps": 28.0, "FaceSplit": 18.0, "FaceLow": 22.0}
# How far the layers of a piece of wall wander up and down along it, in studs of the drawn piece (1.6 studs of the game).
# Two pieces overlap, so with more of it a band jumped where one ends and the next begins.
WANDER = 0.45
# How far a soft orange layer lies behind the red ones over and under it, and how thick the pale plate on top of a wall is, in studs
# of the drawn piece.
SOFT, PLATE = 2.6, 3.4
# A stack stands in almost every place, so there are four of them.
STACKS = ("Stack", "StackFlat", "StackSplit", "StackLean")
# How many triangles one may have.
TOWER_MOST, BOULDER_MOST, BLOCK_MOST = 15000, 2500, 1000
# How many cells of its grid the light of a rock is smoothed over, on a piece of cliff wall more: there, an edge that the sun hits is a
# pale line on a wall in the shade. And how far inside of each triangle it is taken, as a share of the rock's size.
CALM, CALM_FACE, INSET = 0.7, 1.3, 0.017
# The shape that each rock had before it lost most of its triangles: the points of its surface, and the way out of the stone there.
LIGHT = {}
# What faces up by more than this is the top of a rock, which the sun bleached. It has a mesh of its own, for its color.
UP = 0.72
# The layers of a large rock, as on the cliffs, all as shares of its height above the ground: how thick its darker foot, its
# thick orange band and its thin one are, the least rock between two of them, and where the highest band ends at most. There
# is rock between any two bands, and more of it than of orange.
LOW, BANDS, BETWEEN, HIGHEST = (0.1, 0.17), ((0.13, 0.17), (0.05, 0.065)), 0.14, 0.9
# How far the border of a layer waves up and down (a share of the height), and tilts at most (up for each stud along).
WAVE, TILT = 0.022, 0.12
# No strip of a paint is narrower than this, and the pale top is only on what is at least this deep, twice that on a cliff wall and on a
# boulder.
STRIP, LEDGE = 2.4, 6.0
# How far a band wore back, as a share of the rock's width.
WORN = 0.032
# A corner this close to a border moves onto it (a share of the height), or the cut would leave a sliver.
SNAP = 0.011
# The layers may cost a rock this many times the triangles it had. It loses some of its own first, more until that holds.
GROWTH, THINNER = 1.24, (0.86, 0.8, 0.74, 0.68, 0.62, 0.56, 0.5)
# A patch of a layer smaller than this, as a share of the rock's height squared, is only noise.
CRUMB = 0.004


class Field:
    """How far each point of a box is from the surface of a shape, below 0 inside."""

    def __init__(self, low, high, step, seed):
        self.step, self.low, self.pick = step, np.array(low, float), np.random.default_rng(seed)
        self.x, self.y, self.z = np.meshgrid(*(np.arange(a, b + step, step) for a, b in zip(low, high)), indexing="ij")

    def noise(self, size, flat=1.0):
        """Soft noise with blobs of `size` studs, and `flat` times that in height. Its spread is 1."""
        count = [max(4, int(n * self.step / s) + 4) for n, s in zip(self.x.shape, (size, size, size * flat))]
        coarse = self.pick.standard_normal(count)
        at = [(np.arange(n) * self.step / s + 1) for n, s in zip(self.x.shape, (size, size, size * flat))]
        return ndimage.map_coordinates(coarse, np.meshgrid(*at, indexing="ij"), order=3, mode="nearest", output=np.float32)

    def blocks(self, size, flat=1.0):
        """Blocks with straight borders, about `size` studs wide and `flat` times that high, each with a number from -1 to 1 for
        how far it stands out. This is how stone breaks. Noise in steps would draw rings into it, like the lines of a map."""
        ends = [(axis.min() - size, axis.max() + size) for axis in (self.x, self.y, self.z)]
        steps = (size, size, size * flat)
        grid = np.meshgrid(*(np.arange(a, b, step) for (a, b), step in zip(ends, steps)), indexing="ij")
        middles = np.stack([g.ravel() for g in grid], 1) + self.pick.uniform(-0.42, 0.42, (grid[0].size, 3)) * steps
        places = np.stack([self.x.ravel(), self.y.ravel(), self.z.ravel() / flat], 1)
        which = cKDTree(middles / (1, 1, flat)).query(places, workers=-1)[1]
        out = self.pick.uniform(-1, 1, len(middles))[which].reshape(self.x.shape)
        return ndimage.gaussian_filter(out.astype(np.float32), 0.55)

    def joints(self, size, flat, near):
        """Blocks as in `blocks`, but with the joints between them: a number from -1 to 1 for each block, and how many studs it is from
        each point to the nearest joint. Only for the points that are `near`."""
        ends = [(axis.min() - size, axis.max() + size) for axis in (self.x, self.y, self.z)]
        steps = (size, size, size * flat)
        x, y, z = np.meshgrid(*(np.arange(a, b, step) for (a, b), step in zip(ends, steps)), indexing="ij")
        # Every other row is shifted, as in a wall, or a joint would run straight through the whole rock.
        x = x + np.arange(x.shape[2]) % 2 * size / 2
        middles = np.stack([x.ravel(), y.ravel(), z.ravel()], 1) + self.pick.uniform(-0.3, 0.3, (x.size, 3)) * steps
        middles /= (1, 1, flat)
        far, which = cKDTree(middles).query(np.stack([self.x[near], self.y[near], self.z[near] / flat], 1), k=2, workers=-1)
        between = np.linalg.norm(middles[which[:, 0]] - middles[which[:, 1]], axis=1)
        out, joint = np.zeros(self.x.shape, np.float32), np.full(self.x.shape, size, np.float32)
        out[near] = self.pick.uniform(-1, 1, len(middles))[which[:, 0]]
        joint[near] = (far[:, 1] ** 2 - far[:, 0] ** 2) / (2 * between)
        return out, joint

    def stone(self, shape, x, y, z, size):
        """A shape with a broken piece beside it: what is left between a few straight cuts, with its corners worn round."""
        # Only the points around it are worked out, or a rock would take a minute.
        reach, middle = size * 1.3 + self.step * 3, np.array((x, y, z)) - self.low
        box = tuple(slice(max(0, int((m - reach) / self.step)), max(1, int((m + reach) / self.step) + 1)) for m in middle)
        dx, dy, dz = self.x[box] - x, self.y[box] - y, self.z[box] - z
        round_ = size * 0.07
        far = (np.sqrt(dx**2 + dy**2 + dz**2) - size * 1.2) / round_
        for _ in range(11):
            way = self.pick.standard_normal(3)
            way /= np.linalg.norm(way)
            far = np.logaddexp(far, (dx * way[0] + dy * way[1] + dz * way[2] - size * self.pick.uniform(0.62, 1)) / round_)
        shape = shape.copy()
        shape[box] = np.minimum(shape[box], far * round_)
        return shape

    def block(self, shape, x, y, z, size):
        """A shape with a block beside it that broke off not long ago: six sides that are nearly square to each other, four corners
        that are gone, and sharp edges between all of them."""
        reach, middle = size * 1.3 + self.step * 3, np.array((x, y, z)) - self.low
        box = tuple(slice(max(0, int((m - reach) / self.step)), max(1, int((m + reach) / self.step) + 1)) for m in middle)
        near = [axis[box] - at for axis, at in zip((self.x, self.y, self.z), (x, y, z))]
        turned = self.pick.uniform(0, math.pi)
        long = np.array((math.cos(turned), math.sin(turned), self.pick.uniform(-0.45, 0.45)))
        wide = np.cross((self.pick.uniform(-0.45, 0.45), 0, 1), long)
        cuts = [
            (way * side + self.pick.uniform(-0.16, 0.16, 3), share * self.pick.uniform(0.85, 1.1))
            for way, share in ((long, 1.05), (wide, 0.8), (np.cross(long, wide), 0.62))
            for side in (-1, 1)
        ]
        cuts += [(self.pick.standard_normal(3), self.pick.uniform(0.72, 0.95)) for _ in range(4)]
        far = np.max([sum(a * w for a, w in zip(near, way / np.linalg.norm(way))) - size * share for way, share in cuts], axis=0)
        shape = shape.copy()
        shape[box] = np.minimum(shape[box], far)
        return shape


def layers(field, high, times=1):
    """How far the stone stands out at each point: thick hard layers and thin soft ones, which left a notch. They wave a little,
    and no two are alike. There are eight of them, or `times` as many."""
    thick = np.concatenate([field.pick.permutation(np.r_[3.0, 0.5, 2.0, 1.0, 3.4, 0.45, 1.5, 0.6]) for _ in range(times)])
    ends = np.cumsum(thick) / thick.sum() * high
    level = field.z + field.noise(high * 0.6, 3) * high * 0.012
    index = np.clip(np.searchsorted(ends, level), 0, len(ends) - 1)
    out = np.where(thick < 0.7, field.pick.uniform(-0.8, -0.35, 8 * times), field.pick.uniform(0.0, 0.9, 8 * times))[index]
    return ndimage.gaussian_filter1d(out.astype(np.float32), 0.6, axis=2)


def heap(size):
    """How high the loose stone at the foot of a rock lies."""
    return min(size[2], size[1] * 1.7) * 0.17


def broken(field, shape, size, flat, out, gap, wide):
    """Breaks the face of a shape into blocks of about `size` studs. Each stands out or back by up to `out`, its edges are worn round, and
    some of the joints between them are open cracks, `wide` studs wide and `gap` deep."""
    stands, joint = field.joints(size, flat, np.abs(shape) < (out + gap) * 1.5 + 4 * field.step)
    edge, open_ = max(size * 0.1, field.step * 1.6), np.clip(0.35 + field.noise(size * 1.6) * 0.8, 0, 1)
    return (
        shape
        - ndimage.gaussian_filter(stands, 0.5) * out
        + np.clip(1 - joint / edge, 0, 1) ** 2 * out * 0.6
        + np.clip(1.5 - joint / wide, 0, 1) * gap * open_
    )


def blunt(field, shape, cells):
    """Rounds a shape, over so many cells of its grid. It only works on what is near the surface, or a high step would melt."""
    near = np.clip(shape, -6 * field.step, 6 * field.step)
    return shape - near + ndimage.gaussian_filter(near, cells)


def unflaked(field, shape):
    """A shape without its flakes: what is thinner than three cells would stick out as a spike or a blade."""
    solid = shape < 0
    ball = ndimage.generate_binary_structure(3, 2)
    parts, _ = ndimage.label(ndimage.binary_erosion(solid, ball))
    # What only hangs on by a flake falls off, too.
    flakes = solid & ~ndimage.binary_dilation(parts == np.bincount(parts[parts > 0]).argmax(), ball)
    return np.where(flakes, np.maximum(shape, field.step * 0.4), shape)


def weary(field, shape, chip, much=1.0):
    """Wear: the edges of a shape are round, and chips of about `chip` studs came off where it is sharpest."""
    shape = blunt(field, unflaked(field, shape), 0.5)
    sharp = np.clip((shape - ndimage.gaussian_filter(shape, 2.4)) * -0.9 / field.step + 0.05, 0, 1)
    return shape + np.clip(field.blocks(chip) - 0.1, 0, 1) * chip * 0.5 * sharp * much


def grooves(field, shape, name, to=None):
    """Where the orange bands of a rock lie, wind wore it back, so they end at ledges and not at a line of paint. `to` is where its
    points end up, if it is moved into another box."""
    x, y, z = to or (field.x, field.y, field.z)
    high, width = extent(name)
    for kind, bottom, upper in borders(name, high, width):
        if kind != "band":
            continue
        at = [Vector((a, b, 0)) for a, b in zip(x[:, :, 0].ravel(), y[:, :, 0].ravel())]
        low, up = (np.array([edge(p) for p in at]).reshape(x.shape[:2])[:, :, None] for edge in (bottom, upper))
        # A soft slope at its foot and an overhang on top of it.
        inside = np.clip((z - low) / (field.step * 2), 0, 1) * np.clip((up - z) / field.step + 0.5, 0, 1)
        lip = np.exp(-(((z - up) / (field.step * 2) - 1) ** 2)) + 0.6 * np.exp(-(((low - z) / (field.step * 2) - 1) ** 2))
        shape = shape + (inside * 1.25 - lip * 0.5) * max(width * WORN, field.step * 1.2)
    return shape


def fallen(field, shape, high, foot, count=26, back=False):
    """A shape with the loose stone that covers its foot up to `foot`, and `count` large stones on it."""
    around = np.clip(ndimage.gaussian_filter(np.maximum(shape[:, :, 2:3], 0), 2 / field.step), 0, None)
    slope = field.z - (foot - around * 0.62 + field.noise(high * 0.12)[:, :, :1] * foot * 0.16)
    if not back:
        # Round stones on a smooth slope looked like lumps of dough up close, so around a free-standing rock both are broken stone.
        size = 3 + high * 0.05
        slope = slope + field.blocks(size, 0.7) * size * 0.2 + field.blocks(size / 2, 0.7) * size * 0.1
    # It runs out before the box around it ends, or it would stop at a straight upright cut. A piece of cliff wall has its back, at +y,
    # in the ground.
    x, y = field.x[:, :, :1], field.y[:, :, :1]
    rim = np.minimum(np.minimum(x - x.min(), x.max() - x), y - y.min() if back else np.minimum(y - y.min(), y.max() - y))
    shape = np.minimum(shape, np.maximum(slope * 0.8, (field.z - (rim - 2 * field.step) * 1.1) * 0.7))
    spots = np.argwhere((around[:, :, 0] > foot * 0.35) & (around[:, :, 0] < foot * 1.6))
    for i, j in spots[field.pick.integers(0, len(spots), count)]:
        size = (2 + high * 0.02) * 2.8 ** field.pick.random()
        if rim[i, j, 0] < size * 1.25 + 2 * field.step:
            continue
        ground = foot - around[i, j, 0] * 0.62
        lay = field.stone if back else field.block
        shape = lay(shape, field.x[i, 0, 0], field.y[0, j, 0], max(ground, 0) + size * 0.25, size)
    return unflaked(field, shape)


def wander(name, x):
    """How far the layers of a piece of cliff wall lie over their own height at `x`, in studs of the drawn piece."""
    pick, long = random.Random(f"{name} wander"), ROCKS[name][0]
    up = 0.0
    for size, share in ((pick.uniform(0.5, 0.7), 0.7), (pick.uniform(0.22, 0.3), 0.3)):
        up = up + np.sin(x * 2 * math.pi / (size * long) + pick.uniform(0, 6.28)) * share
    return up * WANDER * (1 - np.clip(np.abs(x) * 2 / long, 0, 1) ** 4)


def rise(name, x, y):
    """How far the beds of a free-standing rock lie over their own height at a place: they tilt a little and wave."""
    pick, (long, wide, high) = random.Random(f"{name} lean"), ROCKS[name]
    up = x * pick.uniform(-TILT, TILT) * 0.4 + y * pick.uniform(-TILT, TILT) * 0.4
    for size, share in ((0.9, 0.7), (0.45, 0.3)):
        way = pick.uniform(0, 2 * math.pi)
        up = (
            up
            + np.sin((x * math.cos(way) + y * math.sin(way)) * 2 * math.pi / (size * max(long, wide)) + pick.uniform(0, 6.28))
            * share
            * WAVE
            * high
        )
    return up


def courses(name, high, pick, usual=17):
    """The beds of a rock from the ground up, about `usual` studs thick: where each begins and ends, and whether it is a soft orange
    one."""
    found_layers = face_layers(name, high) if name in FACES else layer_ends(name, high)
    soft = [(low, up) for kind, low, up, *_ in found_layers if kind == "band"]
    tower, found, at = name not in FACES, [], 0.0
    for low, up in [*soft, (high * 1.15, None)]:
        # Hard beds are thick, and no two that lie on each other are alike.
        shares = [pick.choice((0.45, 0.8, 1.2, 1.5)) if tower else pick.uniform(0.5, 1.7) for _ in range(max(1, round((low - at) / usual)))]
        for share in shares:
            thick = share / sum(shares) * (low - at)
            start = found[-1][1] if found else 0.0
            found.append((start, start + thick, False))
        if up is not None:
            # On a tower a thick band is two beds, or it would be one smooth belt.
            middle = low + (up - low) * pick.uniform(0.35, 0.65)
            found += [(low, middle, True), (middle, up, True)] if tower and up - low > usual else [(low, up, True)]
            at = up
    return found


def wall(name, seed):
    """A piece of cliff wall: thick beds of stone on each other, which broke along upright cracks into large blocks. The blocks stand
    out or back a little and lean a little, so each catches the light in its own way. The orange beds are soft and wore back. Nothing
    of it is thin: no gap goes through it, and it ends in whole blocks."""
    long, wide, high = ROCKS[name]
    foot, pick = heap(ROCKS[name]), random.Random(f"{name} {seed}")
    step = max(1.15, max(ROCKS[name]) / 135)
    field = Field((-long / 2 - 9, -wide / 2 - foot * 1.9, -4), (long / 2 + 9, wide / 2, high * 1.06), step, seed)
    x, z = field.x[:, 0, :], field.z[:, 0, :] - wander(name, field.x[:, 0, :])
    beds, far = courses(name, high, pick), np.full(field.x.shape, 99.0)
    level, uneven = field.z - wander(name, field.x), field.noise(20) * 0.7
    for middle, back, a, b, _, up in TOWERS[name]:
        if back == 0.3:  # the block behind the others only matters for `solids`: here the others leave no gap
            continue
        left, right, face = (middle - a / 2) * long, (middle + a / 2) * long, (back - b / 2) * wide
        # It ends with a whole bed, or with a thick rest of one.
        top = up * high
        top = min([end for _, end, _ in beds if abs(end - top) < 7] or [top], key=lambda end: abs(end - top))
        # How far forward (toward -y) the stone reaches at each place of this tower.
        front, cracks, before = np.full(x.shape, float(face)), [], []
        for k, (low, up_, soft) in enumerate(beds):
            if low >= top - 1:
                break
            # A crack often goes on through the next bed, and now and then a block is as high as two beds.
            cracks = [c + pick.uniform(-0.8, 0.8) for c in cracks if pick.random() < 0.72]
            for _ in range(12):
                c = pick.uniform(left + 9, right - 9) if right - left > 24 else None
                if len(cracks) >= (right - left) / pick.uniform(21, 40):
                    break
                if c is not None and all(abs(c - other) > 10 for other in cracks):
                    cracks.append(c)
            sides, blocks = [left - 9, *sorted(cracks), right + 9], []
            for i, (p, q) in enumerate(itertools.pairwise(sides)):
                one = next((old for old in before if abs(old[0] - p) < 3 and abs(old[1] - q) < 3), None)
                whole = one is not None and not soft and pick.random() < 0.55
                out = pick.uniform(-3.4, 3.6) - (SOFT if soft else 4 * (pick.random() < 0.1)) if not whole else one[2]
                lean, turned = (pick.uniform(-0.06, 0.12), pick.uniform(-0.09, 0.09)) if not whole else one[3:]
                blocks.append((p, q, out, lean, turned))
                # Going up, the wall steps back.
                flat = face - out + low * 0.07 + (z - low) * lean + (x - (p + q) / 2) * turned
                joint = 4.4 * np.clip(1.6 - np.abs(z - low) / step, 0, 1) * (k > 0) * (0.35 if soft or beds[k - 1][2] else 1)
                split = pick.choice((4.0, 5.0, 8.0)) * np.clip(1.8 - np.abs(x - p) / step, 0, 1) * (i > 0)
                # Round toward its edges over a good part of it, and a broad block broke once more: nothing of it is a flat board.
                sides_ = np.clip(1 - np.minimum(np.abs(x - p), np.abs(x - q)) / min(6, (q - p) * 0.35), 0, 1)
                ends_ = np.clip(1 - np.minimum(np.abs(z - low), np.abs(up_ - z)) / min(4.5, (up_ - low) * 0.35), 0, 1)
                corner = 1.8 * sides_**2 + 0.8 * ends_**2
                corner += (
                    pick.uniform(1.2, 2.2)
                    * (q - p > 19)
                    * (x > p + (q - p) * pick.uniform(0.35, 0.65) + (z - low) * pick.uniform(-0.3, 0.3))
                )
                here = (x >= p) & (x < q) & (z >= (low if k else -99))
                front = np.where(here, flat + np.maximum(np.maximum(joint * (not whole), split), corner), front)
            before = [] if soft else blocks
        # Toward its back the top dips, so where it ends level with the rim of a cliff it goes into the ground behind.
        lid = level - top - pick.uniform(-0.05, 0.05) * (field.x - middle * long) - uneven + np.clip(field.y, 0, None) * 0.15
        sides = np.maximum(left - field.x, field.x - right)
        far = np.minimum(far, np.maximum(np.maximum(front[:, None, :] - field.y, lid), sides))
    # Both ends get narrower toward the front, so they go into the rock around them.
    ends = np.abs(field.x) - long / 2 + np.clip(-field.y, 0, None) * 0.3 + field.noise(22) * 1.6
    far = np.maximum(far, ends)
    # Its edges are worn. The blur only works on what is near the surface, or a high step would melt.
    shape = np.where(np.abs(far) < 5, 0, far - np.clip(far, -5, 5)) + ndimage.gaussian_filter(np.clip(far, -5, 5), 0.62)
    # Chips came off, most of them where it is sharp.
    sharp = np.clip((shape - ndimage.gaussian_filter(shape, 2)) * -0.5 + 0.25, 0, 1)
    shape = shape + field.noise(34) * 0.6 + np.clip(field.blocks(9) - 0.35, 0, 1) * 5 * sharp
    return skin(name, field, plugged(field, fallen(field, shape, high, foot, back=True), wide * 0.4), FACE_MOST * 0.85)


def skin(name, field, shape, most, box=None):
    """The surface of a shape as a mesh with few triangles. If it has a `box` (its lowest and highest corner), it fills that."""
    # The light of narrow edges comes from what is around them, or on a wall in the shade each edge that the sun hits is a pale line.
    # It has to be taken before the shape loses most of its triangles.
    calm = ndimage.gaussian_filter(np.clip(shape, -5 * field.step, 5 * field.step), CALM_FACE if name in FACES else CALM)
    shape = np.pad(shape, 1, constant_values=field.step * 3)
    # It goes on under the ground, but nobody sees that.
    places, faces, *_ = measure.marching_cubes(shape, 0, spacing=(field.step,) * 3)
    at = (places / field.step - 1).T
    light = np.stack([ndimage.map_coordinates(side, at, order=1, mode="nearest") for side in np.gradient(calm)], 1)
    places += field.low - field.step
    if box:
        low, high = places.min(0), places.max(0)
        grow = (np.array(box[1]) - box[0]) / (high - low)
        places, light = (places - low) * grow + box[0], light / grow
    LIGHT[name] = cKDTree(places), light / np.maximum(np.linalg.norm(light, axis=1), 1e-9)[:, None], np.ptp(places, 0).max() * INSET
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(places.tolist(), [], faces.tolist())
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    less = thing.modifiers.new("", "DECIMATE")
    less.ratio = min(1, most / len(faces))
    ball = bmesh.new()
    ball.from_object(thing, bpy.context.evaluated_depsgraph_get())
    bpy.data.objects.remove(thing)
    bpy.data.meshes.remove(mesh)
    # Loose crumbs are only noise, and nobody sees the underside.
    parts = pieces(ball)
    bmesh.ops.delete(ball, geom=[v for part in parts if len(part) < len(ball.verts) / 20 for v in part], context="VERTS")
    bmesh.ops.delete(
        ball,
        geom=[f for f in ball.faces if f.normal.z < -0.9 and f.calc_center_median().z < places[:, 2].min() + field.step * 2],
        context="FACES",
    )
    # Fewer triangles leave a thorn here and there, where a chip was: it goes back to what is around it.
    for v in [v for v in ball.verts if not v.is_boundary and v.calc_shell_factor() > 1.6]:
        around = [edge.other_vert(v).co for edge in v.link_edges]
        v.co = v.co.lerp(sum(around, Vector()) / len(around), 0.7)
    if name in FACES:
        wide = ROCKS[name][1]
        # A clean cut, or the back edge of a top ends in pointed triangles.
        parts = [*ball.verts, *ball.edges, *ball.faces]
        bmesh.ops.bisect_plane(ball, geom=parts, plane_co=(0, wide * 0.4, 0), plane_no=(0, 1, 0), clear_outer=True)
    bmesh.ops.triangulate(ball, faces=ball.faces)
    thing = finished(name, ball)
    lit(name, thing.data)
    return thing


def lit(name, mesh):
    """Lights a mesh of a rock as the shape it was made from. Each corner of a triangle takes the light a little inside of it: so a
    broad face stays flat, and an edge is as round as the stone was."""
    tree, light, inset = LIGHT[name]
    corners = np.array([[mesh.vertices[i].co for i in face.vertices] for face in mesh.polygons])
    if len(corners) == 0:
        return
    into = corners.mean(1, keepdims=True) - corners
    far = np.linalg.norm(into, axis=2, keepdims=True)
    inside = corners + into * np.minimum(0.45, inset / np.maximum(far, 1e-9))
    normals = light[tree.query(inside.reshape(-1, 3))[1]].reshape(-1, 3, 3)
    flat = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    flat = (flat / np.maximum(np.linalg.norm(flat, axis=1, keepdims=True), 1e-9))[:, None]
    # In a narrow crack the nearest stone can be the other side of it.
    normals = np.where((normals * flat).sum(2, keepdims=True) < 0.1, flat, normals)
    mesh.normals_split_custom_set(normals.reshape(-1, 3).tolist())


def pieces(ball):
    """The corners of each loose bit."""
    left, found = set(ball.verts), []
    while left:
        part, next_ = set(), [left.pop()]
        while next_:
            v = next_.pop()
            part.add(v)
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if other in left:
                    left.remove(other)
                    next_.append(other)
        found.append(part)
    return found


# The towers of each rock: where they stand and how long, wide and high they are, as shares of the rock, and their turn.
# A block of stone that doesn't stand on the ground also says how high it begins, and how much narrower it gets for each stud
# it goes up (below 0 wider).
TOWERS = {
    "Butte": ((-0.2, 0.06, 0.5, 0.72, 8, 1.0), (0.17, -0.12, 0.42, 0.6, -14, 0.9), (0.24, 0.24, 0.34, 0.36, 22, 0.66), (-0.12, -0.32, 0.4, 0.28, 4, 0.5)),
    "Fin": ((-0.3, 0.02, 0.27, 0.8, 5, 0.74), (-0.03, -0.03, 0.3, 0.92, -4, 1.0), (0.2, 0.04, 0.22, 0.78, 6, 0.86), (0.36, -0.02, 0.16, 0.62, -9, 0.52)),
    "Wall": ((-0.32, 0.0, 0.32, 0.82, 4, 0.86), (-0.02, 0.05, 0.32, 0.9, -5, 1.0), (0.28, -0.04, 0.32, 0.8, 7, 0.72)),
    # A goblin: a thick body, a thin neck and a heavy head, as in Goblin Valley.
    "Stack": ((-0.04, 0.02, 0.7, 0.76, 8, 0.52, 0, 0.11), (0.02, 0.0, 0.38, 0.44, -10, 0.72, 0.46, 0.0), (0.04, 0.02, 0.68, 0.7, 16, 1.022, 0.68, 0.1), (0.26, -0.22, 0.34, 0.4, -16, 0.3)),
    # A table on a stem.
    "StackFlat": ((0.02, 0.02, 0.58, 0.62, 5, 0.84, 0, 0.13), (0.0, 0.0, 0.96, 0.98, -8, 1.0, 0.8, -0.05), (-0.22, -0.24, 0.42, 0.4, 20, 0.36)),
    # A mitten, as in Monument Valley: a broad block, and a thin spire beside it that is much higher.
    "StackSplit": ((-0.17, 0.02, 0.56, 0.8, 7, 0.62, 0, 0.05), (0.27, -0.02, 0.3, 0.52, -9, 1.04, 0, 0.055), (0.02, 0.3, 0.5, 0.3, 14, 0.3)),
    # A tooth that leans over and ends in a point.
    "StackLean": ((-0.14, 0.0, 0.68, 0.78, -6, 1.02, 0, 0.2), (0.22, 0.1, 0.4, 0.5, 18, 0.46, 0, 0.13), (-0.26, -0.22, 0.36, 0.4, -12, 0.3)),
    # Walls that broke along upright cracks into pillars of different heights and depths, as in the canyons of Zion. The first block
    # stands behind the others, so no gap shows what is behind.
    "FaceWide": ((0.0, 0.3, 0.94, 0.5, 0, 0.86), (-0.38, 0.02, 0.27, 0.8, 4, 0.72), (-0.17, -0.06, 0.26, 0.86, -4, 0.97), (0.05, 0.06, 0.25, 0.8, 3, 0.85), (0.24, -0.08, 0.22, 0.84, -5, 1.0), (0.4, 0.04, 0.24, 0.8, 5, 0.66)),
    "FaceTall": ((0.0, 0.3, 0.92, 0.5, 0, 0.8), (-0.29, 0.04, 0.42, 0.86, 4, 0.7), (0.0, -0.04, 0.42, 0.92, -3, 1.0), (0.29, 0.06, 0.42, 0.84, 5, 0.88), (0.12, -0.3, 0.42, 0.4, -6, 0.34)),
    # Steps: a low bench in front of a high wall.
    "FaceSteps": ((-0.2, 0.2, 0.6, 0.6, 3, 1.0), (0.24, 0.22, 0.56, 0.56, -3, 0.84), (-0.34, -0.12, 0.34, 0.62, -4, 0.54), (-0.03, -0.18, 0.38, 0.6, 5, 0.38), (0.3, -0.1, 0.38, 0.62, 3, 0.6)),
    "FaceSplit": ((0.0, 0.3, 0.92, 0.5, 0, 0.66), (-0.22, 0.02, 0.52, 0.9, 5, 1.0), (0.24, 0.06, 0.5, 0.8, -5, 0.78), (0.34, -0.2, 0.34, 0.5, 5, 0.42)),
    "FaceLow": ((0.0, 0.3, 0.94, 0.5, 0, 0.8), (-0.32, 0.0, 0.36, 0.84, 4, 0.8), (0.02, 0.05, 0.38, 0.86, -4, 1.0), (0.34, -0.03, 0.34, 0.82, 5, 0.68)),
    "FaceLedge": ((0.0, 0.3, 0.94, 0.5, 0, 0.8), (-0.3, 0.02, 0.4, 0.84, 3, 1.0), (0.08, -0.04, 0.4, 0.88, -3, 0.78), (0.36, 0.03, 0.28, 0.8, 4, 0.94)),
    "FaceBank": ((0.0, 0.3, 0.94, 0.5, 0, 0.8), (-0.26, -0.03, 0.46, 0.84, -3, 0.96), (0.24, 0.03, 0.5, 0.88, 3, 1.0)),
}  # fmt: skip
# The rocks of several towers whose cracks would let the sky through.
# How wide a crack may be, and up to where it is closed, as shares of the height. The spire of the mitten stays apart at its top.
CLOSED = {"Butte": (0.11, 1.0), "Fin": (0.11, 1.0), "Wall": (0.11, 1.0), "StackSplit": (0.2, 0.62)}
# How far a leaning rock goes over, along and across, for each stud of its height.
BEND = {"StackLean": (0.23, 0.07)}


def around(field, x, y, long, wide, turned, lean, bend):
    """A tower as its skin: how far each point is from it (below 0 inside), how far along the way around it the point lies, and how
    long that way is. The corners are a quarter circle each, so a course of blocks can run around them."""
    a = math.radians(turned)
    dx, dy = field.x - x - bend[0] * field.z, field.y - y - bend[1] * field.z
    u, v = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
    round_ = min(long, wide) * 0.27
    # Half of its long and of its wide side without the corners, at the ground and at each height.
    p0, q0 = long / 2 - round_, wide / 2 - round_
    p, q = np.maximum(p0 - lean * field.z, 0.5), np.maximum(q0 - lean * field.z, 0.5)
    out_u, out_v = np.abs(u) - p, np.abs(v) - q
    far = np.hypot(np.maximum(out_u, 0), np.maximum(out_v, 0)) + np.minimum(np.maximum(out_u, out_v), 0) - round_
    quarter = round_ * math.pi / 2
    turned_ = np.arctan2(np.maximum(out_v, 1e-6), np.maximum(out_u, 1e-6)) / (math.pi / 2)  # 0 at the long end, 1 at the wide side
    corner = (out_u > 0) & (out_v > 0)
    end = ~corner & (out_u > out_v)
    # From the middle of the end at +u to the middle of the side at +v is one quarter of the way, and the others mirror it.
    way = np.where(
        corner, q0 + turned_ * quarter, np.where(end, np.abs(v) / q * q0, q0 + quarter + p0 * (1 - np.clip(np.abs(u) / p, 0, 1)))
    )
    one = q0 + quarter + p0
    way = np.where(u >= 0, np.where(v >= 0, way, 4 * one - way), np.where(v >= 0, 2 * one - way, 2 * one + way))
    return far, way, 4 * one


def masonry(pick, long, thin_, beds, step, unit):
    """How far back the stone of a tower lies, by the way around it (`long`) and the height: beds that stand out or back as ledges,
    each broken into blocks with round edges, and a few deep cracks that run through all of them. `thin_` is how thick the tower is: two
    cracks that face each other must not meet."""
    fine = step * 0.5
    # A thin spire or neck loses less, or it would break where a soft bed goes around it.
    much = unit * min(1.0, thin_ / 28)
    x, z = np.meshgrid(np.arange(0, long, fine), np.arange(-8, beds[-1][1] + 8, fine), indexing="ij")
    back, count = np.zeros(x.shape, np.float32), max(3, round(long / (62 * unit)))
    deep = {
        long * (i + pick.uniform(0.15, 0.85)) / count: min(pick.uniform(9.0, 14.0) * unit, thin_ * (0.24 if much == unit else 0.15))
        for i in range(count)
    }
    # Between two deep cracks the whole tower stands out or back, from its foot to its top.
    bays = {c: pick.uniform(-3.2, 3.2) * much for c in deep}
    small, shelf = {}, 0.0
    for k, (low, up, soft) in enumerate(beds):
        # A crack often goes on through the next bed.
        small = {c + pick.uniform(-0.6, 0.6): pick.uniform(2.0, 4.6) * unit for c in small if pick.random() < 0.35}
        goal = long / (pick.uniform(12, 23) * unit)
        for _ in range(200):
            if len(small) + count >= goal:
                break
            c = pick.uniform(0, long)
            if all(min(abs(c - o), long - abs(c - o)) > 8 * unit for o in (*deep, *small)):
                small[c] = pick.uniform(2.0, 4.6) * unit
        splits = {**deep, **small}
        sides = sorted(splits)
        # Every other bed stands out over the one below it, which is the ledge that throws a shadow.
        shelf = -SOFT * much if soft else (pick.uniform(1.4, 3.4) if shelf <= 0 else pick.uniform(-2.0, -0.4)) * much
        shelf = min(shelf, (up - low) * 0.2)  # a thin bed that stood out far would be a blade
        rows = (z[0] >= (low if k else -99)) & (z[0] < (up if k < len(beds) - 1 else 1e9))
        zs = z[:, rows]
        for p, q in itertools.pairwise([*sides, sides[0] + long]):
            along, wide = (x[:, rows] - p) % long, q - p
            here = along < wide
            bay = bays[max((c for c in deep if c <= p + 0.01), default=max(deep))]
            out = bay + shelf + pick.uniform(-1.5, 1.6) * much - 5 * much * (pick.random() < 0.1 and not soft)
            lean, turned = pick.uniform(-0.05, 0.11), pick.uniform(-0.1, 0.1)
            edge = np.minimum(along, wide - along)
            # Round over a third of its width, so no face of it is flat.
            pillow = 1.9 * unit * np.clip(1 - edge / min(5.5 * unit, wide * 0.4), 0, 1) ** 2
            pillow += 1.7 * unit * np.clip(1 - np.minimum(zs - low, up - zs) / min(4.5 * unit, (up - low) * 0.4), 0, 1) ** 2
            split = 0.0
            for c, near in ((p, along), (q if q in splits else sides[0], wide - along)):
                split = np.maximum(split, splits[c] * np.clip(1.5 - near / (step * (3 if c in deep else 1)), 0, 1))
            joint = 2.6 * unit * np.clip(1.4 - np.abs(zs - low) / step, 0, 1) * (k > 0)
            # A broad block broke once more, so a part of it lies a little further back.
            step_ = pick.uniform(1.2, 2.4) * unit * (wide > 13 * unit)
            pillow += step_ * (along > wide * pick.uniform(0.35, 0.65) + (zs - low) * pick.uniform(-0.3, 0.3))
            face = -out + (zs - low) * lean + (along - wide / 2) * turned + pillow + np.maximum(split, joint)
            back[:, rows] = np.where(here, face, back[:, rows])
    return back, fine


def stones(field, pick, name, towers, beds, unit):
    """The towers of a rock as blocks in beds. The beds go through all of them, as they once were one cliff."""
    long, wide, high = ROCKS[name]
    bend, shape, cores = BEND.get(name, (0.0, 0.0)), None, []
    level = field.z - rise(name, field.x, field.y)
    uneven = field.noise(46 * unit) * 1.6 * unit
    for x, y, a, b, turned, up, *more in towers:
        low, lean = more or (0, 0.045)
        grow = 2 * lean * low * high  # `around` narrows from the ground up
        far, way, length = around(field, x * long, y * wide, a * long + grow, b * wide + grow, turned, lean, bend)
        # One that gets much narrower counts as thick as it is at its top.
        thin_ = max(min(a * long, b * wide) - (2 * lean * (up - low) * high if more else 0), 15)
        back, fine = masonry(pick, length, thin_, beds, field.step, unit)
        face = ndimage.map_coordinates(back, [way / fine, (level + 8) / fine], order=1, mode="grid-wrap")
        # Its top is broken, too: every few steps it ends a part of a bed lower.
        top_ = up * high
        top_ = min([end for _, end, _ in beds if abs(end - top_) < 0.05 * high] or [top_], key=lambda end: abs(end - top_))
        size = 15 * unit
        spots = np.array([(i, j) for i in np.arange(-long, long, size) for j in np.arange(-wide, wide, size)])
        spots = spots + field.pick.uniform(-0.4, 0.4, spots.shape) * size
        gaps, which = cKDTree(spots).query(np.stack([field.x[:, :, 0].ravel(), field.y[:, :, 0].ravel()], 1), k=2)
        lower = field.pick.choice((0.0, 0.0, 1.2, 2.6, 5.5), len(spots))[which[:, 0]] * unit
        lower += 2.2 * unit * np.clip(1.4 - (gaps[:, 1] - gaps[:, 0]) / field.step / 2, 0, 1)
        lid = level - top_ + lower.reshape(field.x.shape[:2])[:, :, None]
        # The round edges and cracks took about this much, and it keeps the size that `solids` has.
        block = np.maximum(far + face + uneven - 1.4 * unit, lid)
        if low:
            block = np.maximum(block, low * high - field.z)
        else:
            cores.append(np.maximum(far + min(4.5 * unit, min(a * long, b * wide) * 0.1), field.z - top_ - 2 * unit))
        shape = block if shape is None else np.minimum(shape, block)
    # No crack goes all the way through: a slit of bright sky in the middle of a rock looks like a hole in the model.
    if name in CLOSED:
        gap, top_ = CLOSED[name]
        cells, core = int(high * gap / field.step) * 2 + 1, np.min(cores, 0)
        closed = ndimage.maximum_filter(ndimage.minimum_filter(core, cells, mode="nearest"), cells, mode="nearest")
        shape = np.minimum(shape, np.maximum(closed, field.z - high * top_) + (2 + field.blocks(12 * unit, 0.9) * 1.6) * unit)
    return shape


def plugged(field, shape, back=math.inf):
    """A rock with a stone stuck in each gap that still lets the sky through, seen from any side. What lies at +y over `back` gets
    cut off, so it closes no gap."""
    wide = field.step * 1.15
    for turned in np.radians(np.arange(0, 180, 7.5)):
        x, y, z = (axis[(shape < 0) & (field.y < back)] for axis in (field.x, field.y, field.z))
        along = x * math.cos(turned) + y * math.sin(turned)
        a, b = ((along - along.min()) / wide).astype(int) + 1, ((z - z.min()) / wide).astype(int) + 1
        seen = np.zeros((a.max() + 2, b.max() + 2), bool)
        seen[a, b] = True
        gaps, count = ndimage.label(~seen)
        for k in range(1, count + 1):
            places = np.argwhere(gaps == k)
            u, up = (places.mean(0) - 0.5) * wide + (along.min(), z.min())
            if k == gaps[0, 0] or up < 1:
                continue
            # Along the line of sight, where the stone around the gap is nearest.
            t = np.arange(y.min() - x.max(), y.max() - x.min(), field.step)
            line = np.stack(
                [u * math.cos(turned) - t * math.sin(turned), u * math.sin(turned) + t * math.cos(turned), np.full(t.shape, up)]
            )
            far = ndimage.map_coordinates(shape, (line - field.low[:, None]) / field.step, order=1, mode="constant", cval=99)
            far[line[1] > back] = 99
            shape = field.stone(shape, *line[:, far.argmin()], wide * (1.6 + math.sqrt(len(places)) * 0.8))
    return shape


def rock(name, seed):
    """Two to four towers of stone, side by side or on top of each other, as in Sand Land's canyons, Monument Valley and Goblin
    Valley. They are built like the cliffs behind them (`wall`): beds of blocks, ledges between them and deep upright cracks."""
    if name in FACES:
        return wall(name, seed)
    return tower_rock(name, seed, TOWERS[name])


def tower_rock(name, seed, towers, room=None):
    """A free-standing rock of these towers. `room` cuts a way through it."""
    long, wide, high = ROCKS[name]
    foot, pick = heap(ROCKS[name]), random.Random(f"{name} {seed}")
    unit = min(1.18, max(0.7, high / 125))  # how large its blocks are
    x, y = long / 2 + foot * 1.9, wide / 2 + foot * 1.9
    field = Field((-x, -y, -4), (x, y, high * 1.08), max(1.25 * min(unit, 1), long / 145), seed)
    shape = stones(field, pick, name, towers, courses(name, high, pick, 13.5 * unit), unit)
    if room:
        shape = np.maximum(shape, room(field))
    shape = blunt(field, shape, 0.6)
    # Chips came off, most of them where it is sharp.
    sharp = np.clip((shape - ndimage.gaussian_filter(shape, 2)) * -0.5 + 0.25, 0, 1)
    shape = shape + field.noise(17 * unit) * 0.35 * unit + np.clip(field.blocks(8 * unit) - 0.35, 0, 1) * 2.6 * unit * sharp
    shape = fallen(field, shape, high, foot, 60)
    if not room:
        shape = plugged(field, shape)
    around_ = 2 * (long + wide) * high
    return skin(name, field, shape, round(min(TOWER_MOST, 4400 + around_ * 0.19)))


def arch(seed=29):
    """A bridge of stone that the wind left standing, as in Arches National Park. A mech of normal size walks through it."""
    long, _, high = ROCKS["Arch"]

    def room(field):
        # The way through is wider at the ground than under its roof.
        hollow = (np.hypot(field.x / (long * 0.245), np.maximum(field.z, 0) / (high * 0.66)) - 1) * high * 0.4
        return -hollow + field.noise(high * 0.3) * 1.5 + field.blocks(13, 0.8) * 1.6

    towers = ((-0.27, 0, 0.44, 0.95, 4, 0.94), (0.28, 0, 0.4, 0.86, -5, 0.86), (0, 0, 0.62, 0.72, 0, 0.98))
    return tower_rock("Arch", seed, towers, room)


# The foot of a mech, about 20 units long: a heel and three toes that splay out from a short sole. Each part is a line with round
# ends: where it starts (ahead, aside), where it ends, and half its width.
FOOT = (
    (-8.6, 0.0, -7.6, 0.0, 3.9),
    (-2.6, -1.8, -2.6, 1.8, 2.7),
    (-2.4, 0.0, 6.6, 0.0, 2.6),
    (-2.4, 2.0, 3.6, 6.4, 2.3),
    (-2.4, -2.0, 3.6, -6.4, 2.3),
)


def outside_foot(x, y):
    """How far a place is outside of the foot, below 0 in it."""
    found = []
    for x0, y0, x1, y1, half in FOOT:
        along = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        found.append(np.hypot(x - x0 - along * (x1 - x0), y - y0 - along * (y1 - y0)) - half)
    return np.minimum.reduce(found)


def track():
    """The rim around the footprint of a mech, 20 studs long: earth that was pushed up, broken open in a few places. It takes the
    color of the ground around it, and the footprint in it is darker (stain in wrecks.py)."""
    size, count = 13.0, 46
    ground = bmesh.new()
    grid = []
    for i in range(count + 1):
        for j in range(count + 1):
            x, y = (i / count - 0.5) * 2 * size, (j / count - 0.5) * 2 * size
            d = float(outside_foot(x, y))
            rough = noise.noise(Vector((x * 0.7, y * 0.7, 0)))
            # Where the ground was soft it gave way without a rim, so it runs around about 6 of 10 parts of the foot.
            gone = min(1.0, max(0.0, 0.5 + 2.6 * noise.noise(Vector((x * 0.16 + 5, y * 0.16, 3)))))
            rim = 0.95 * math.exp(-(((d - 0.9) / 0.75) ** 2)) * (1 + rough * 0.8) * gone
            z = -0.6 if d < -0.25 else -0.1 + rim - max(0, d - 2) * 0.35
            grid.append(ground.verts.new((x, y, max(z, -0.6))))
    row = count + 1
    for i in range(count):
        for j in range(count):
            four = [grid[i * row + j], grid[(i + 1) * row + j], grid[(i + 1) * row + j + 1], grid[i * row + j + 1]]
            if max(v.co.z for v in four) > -0.5:
                ground.faces.new(four)
    for v in [v for v in ground.verts if not v.link_faces]:
        ground.verts.remove(v)
    bmesh.ops.triangulate(ground, faces=ground.faces)
    return finished("Track", ground)


def finished(name, shape):
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    mesh.uv_layers.new(name="UVMap")
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(30))
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    return thing


# The box that each boulder and each block fills, its lowest corner and its highest. What stands in the arena was placed by them.
BOULDERS = {
    "Boulder1": ((-71.0, -49.5, -36.0), (71.0, 52.4, 71.1)),
    "Boulder2": ((-70.6, -62.7, -36.2), (64.1, 70.9, 72.1)),
    "Boulder3": ((-49.9, -57.7, -36.0), (71.2, 40.1, 65.5)),
    "Boulder4": ((-70.8, -62.5, -36.0), (52.6, 64.8, 66.8)),
    "Boulder5": ((-70.6, -70.2, -36.2), (64.0, 71.0, 72.6)),
    "Boulder6": ((-70.4, -68.8, -36.0), (65.7, 62.8, 72.9)),
}
BLOCKS = (
    ((-52.3, -40.4, -40.0), (53.3, 42.5, 35.2)),
    ((-49.4, -45.4, -32.9), (51.3, 47.7, 30.5)),
    ((-45.2, -39.2, -44.2), (42.5, 38.9, 43.2)),
    ((-56.4, -38.6, -28.2), (57.2, 38.0, 35.4)),
)


def boulders():
    """Six rocks that broke off a cliff, about 100 studs wide, most of them a quarter of that in the arena: heavy blocks that wear
    made round, with joints of two sizes, chips out of the edges and an orange band that wore back. Flat below, where they lie in
    the ground."""
    made = []
    for k, (name, box) in enumerate(BOULDERS.items()):
        low, high = np.array(box)
        field = Field(low - 7, high + 7, 1.6, 46 + k)
        pick, middle, half = field.pick, (low + high) / 2, (high - low) / 2
        # An egg that a few breaks cut flat: nothing of it is as round as an egg, and no break goes all the way around.
        u, v, w = ((axis - m) / h for axis, m, h in zip((field.x, field.y, field.z), middle, half))
        shape = ((np.abs(u) ** 2.6 + np.abs(v) ** 2.6 + np.abs(w * 0.98) ** 2.6) ** (1 / 2.6) - 1) * half.min()
        for _ in range(7):
            way = pick.standard_normal(3) * (1, 1, 0.55)
            way /= np.linalg.norm(way)
            side = field.x * way[0] + field.y * way[1] + (field.z - middle[2]) * way[2] - half.min() * pick.uniform(0.72, 0.98)
            shape = np.logaddexp(shape / 4, side / 4) * 4
        shape = shape - layers(field, 100) * 2.2 - field.noise(38) * 2.4
        # Joints as wide as a pilot is tall: a few blocks of 20 to 25 studs of the game, and smaller ones on them.
        shape = broken(field, shape, 38, 0.78, 3.8, 10, 3.0)
        # Without this, thin flakes stand up beside a crack.
        shape = blunt(field, grooves(field, shape, name), 1.0)
        shape = broken(field, shape, 19, 0.7, 1.7, 3.4, 1.7)
        shape = np.maximum(weary(field, shape, 9), low[2] - field.z)
        made.append(skin(name, field, shape, BOULDER_MOST, box))
    return made


def cliff_blocks():
    """Four blocks that broke off a cliff not long ago, about 100 studs wide: flat breaks that meet in clear edges, chips out of
    the edges, and the layers of the cliff on their sides. They lie at its foot, and wind hasn't made them round yet."""
    made = []
    for k, (long, wide, high) in enumerate(((50, 34, 30), (46, 42, 26), (40, 34, 38), (52, 30, 24))):
        field = Field((-62, -56, -44), (62, 56, 50), 1.6, 70 + k)
        pick, shape = field.pick, np.full(field.x.shape, -99.0)
        # Six sides that are nearly square to each other, and corners that broke off.
        sides = [(axis, way, far) for axis, far in enumerate((long, wide, high)) for way in (-1, 1)]
        cuts = [(np.eye(3)[axis] * way + pick.uniform(-0.2, 0.2, 3), far) for axis, way, far in sides]
        for turned in pick.permutation(4)[:3]:
            way = np.array([math.cos(turned * math.pi / 2 + 0.8), math.sin(turned * math.pi / 2 + 0.8), pick.uniform(0.2, 0.9)])
            cuts.append((way, math.hypot(long, wide) * pick.uniform(0.62, 0.78)))
        for way, far in cuts:
            way = way / np.linalg.norm(way)
            shape = np.logaddexp(shape / 1.6, (field.x * way[0] + field.y * way[1] + field.z * way[2] - far) / 1.6) * 1.6
        shape = shape - layers(field, 70) * 1.6 - field.noise(40) * 0.9
        shape = broken(field, shape, 30, 0.75, 2.6, 4.5, 2.2)
        made.append(skin(f"CliffBlock{k + 1}", field, weary(field, shape, 11, 1.3), BLOCK_MOST, BLOCKS[k]))
    return made


def scatter():
    """Three groups of stones that lie on open ground, half sunk into it. A mech steps on them, so none is higher than its foot,
    and nothing touches them. They keep a sheet of ground from being empty, and show how large it is."""
    made = []
    for k in range(3):
        pick, ball = random.Random(90 + k), bmesh.new()
        middles = [(pick.uniform(-16, 16), pick.uniform(-10, 10)) for _ in range(3)]
        for i in range(24):
            size = 5.2 * 0.87**i * pick.uniform(0.85, 1.15) + 0.35
            x, y = middles[i % 3]
            far, way = (0 if i < 3 else pick.uniform(3, 7 + i * 0.75)), pick.uniform(0, 6.28)
            turned = move(x + far * math.cos(way) * 1.3, y + far * math.sin(way), size * pick.uniform(-0.05, 0.2)) @ turn(way * 57)
            corners = []
            for _ in range(13):
                p = Vector((pick.gauss(0, 1), pick.gauss(0, 1), pick.gauss(0, 1))).normalized()
                corners.append(ball.verts.new(turned @ Vector((p.x * size, p.y * size * 0.74, p.z * size * 0.62))))
            hull = bmesh.ops.convex_hull(ball, input=corners)
            bmesh.ops.delete(
                ball,
                geom=list({v for v in hull["geom_interior"] + hull["geom_unused"] if isinstance(v, bmesh.types.BMVert)}),
                context="VERTS",
            )
        bmesh.ops.delete(ball, geom=[f for f in ball.faces if max(v.co.z for v in f.verts) < -0.4], context="FACES")
        made.append(finished(f"Rubble{k + 1}", ball))
    return made + rubble_strips()


def rubble_strips():
    """Two strips of stones for the foot of a cliff, 48 studs long (120 in the game) and about 13 wide: large stones against the
    rock, at +y, in two rows, and smaller and fewer ones toward the sand, from 5 to 25 studs of the game. Each is half sunk.
    Nothing touches them."""
    made = []
    for k in range(2):
        pick, ball = random.Random(140 + k), bmesh.new()
        for i in range(50):
            # How far out from the rock it lies, from 0 to 1.
            out = 0.0 if i < 9 else pick.uniform(0.12, 0.3) if i < 18 else pick.random() ** 1.6
            size = pick.uniform(2.9, 4.2) if i < 9 else pick.uniform(1.6, 2.8) if i < 18 else pick.uniform(0.8, 2.4) * (1.15 - out * 0.6)
            x = (i % 9 - 4) * 5.3 + pick.uniform(-2, 2) if i < 18 else pick.uniform(-24, 24)
            y = 4.5 - out * 13 + pick.uniform(-1.2, 1.2)
            # At least a third of it is in the ground, or it hovers where the ground falls away under the strip.
            turned = move(x, y, size * pick.uniform(-0.12, 0.12)) @ turn(pick.uniform(0, 360))
            corners = []
            for _ in range(10):
                p = Vector((pick.gauss(0, 1), pick.gauss(0, 1), pick.gauss(0, 1))).normalized()
                p *= size * pick.uniform(0.75, 1.15)
                corners.append(ball.verts.new(turned @ Vector((p.x, p.y * 0.75, p.z * 0.85))))
            hull = bmesh.ops.convex_hull(ball, input=corners)
            unused = {v for v in hull["geom_interior"] + hull["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
            bmesh.ops.delete(ball, geom=list(unused), context="VERTS")
        bmesh.ops.delete(ball, geom=[f for f in ball.faces if max(v.co.z for v in f.verts) < -0.4], context="FACES")
        made.append(finished(f"RubbleStrip{k + 1}", ball))
    return made


def spread(triangles):
    """Points all over triangles, about two studs of the game apart: the points, the triangle of each, and how much of each of
    its corners it is."""
    pick = np.random.default_rng(0)
    three = np.array(triangles, float)
    area = np.linalg.norm(np.cross(three[:, 1] - three[:, 0], three[:, 2] - three[:, 0]), axis=1) / 2
    which = np.repeat(np.arange(len(three)), np.ceil(area * 2).astype(int) + 1)
    a, b = np.sqrt(pick.random(len(which))), pick.random(len(which))
    share = np.stack([1 - a, a * (1 - b), a * b], 1)
    return (three[which] * share[:, :, None]).sum(1), which, share


def broad(points, kind, reach):
    """Which of the points that are `kind` lie in a part of it that is at least twice `reach` wide."""
    core = kind.copy()
    if not kind.all():
        core[kind] = cKDTree(points[~kind]).query(points[kind])[0] > reach
    out = np.zeros(len(kind), bool)
    if core.any():
        out[kind] = cKDTree(points[core]).query(points[kind])[0] < reach * 1.25
    return out


def top(thing):
    """The parts of a rock that face up, a little above the rock itself: a mesh with a paler color, which mechs don't touch. Its
    edge is a soft line of its own, or it would run in a zigzag along the triangles."""
    ball = bmesh.new()
    ball.from_mesh(thing.data)
    bmesh.ops.triangulate(ball, faces=ball.faces)
    bmesh.ops.remove_doubles(ball, verts=ball.verts, dist=1e-4)
    size = max(v.co.length for v in ball.verts)
    face = thing.name in FACES
    floor = heap(ROCKS[thing.name]) * (1.8 if face else 1.2) if thing.name in ROCKS else -math.inf
    tree, light, _ = LIGHT[thing.name]

    def facing():
        """How far each corner faces up, more or less than UP."""
        ball.normal_update()
        # The light of the whole shape knows better than a corner between large triangles where the rock is level.
        ups = {v: (light[k, 2] + v.normal.z) / 2 for v, k in zip(ball.verts, tree.query([v.co for v in ball.verts])[1])}
        on = {v: up - UP + 0.05 * noise.noise(v.co * 14 / size) for v, up in ups.items()}
        # A narrow lip is no ledge: it keeps the paint of the rock.
        points, which, share = spread([[v.co for v in f.verts] for f in ball.faces])
        up = (np.array([[on[v] for v in f.verts] for f in ball.faces])[which] * share).sum(1) > 0
        # On the loose stone at the foot of a rock it would look like spilled paint.
        up &= points[:, 2] > floor
        deep = points[broad(points, up, (LEDGE if thing.name in ROCKS and not face else LEDGE * 2) / 2)]
        if len(deep) == 0:
            return dict.fromkeys(on, -0.05)
        near = cKDTree(deep)
        # It ends at the edge, and nothing of it hangs down the front.
        return {v: u if u <= 0 or near.query(v.co)[0] < STRIP / 2 else -0.05 for v, u in on.items()}

    # Smaller triangles where the edge runs.
    on = facing()
    mixed = {e for f in ball.faces if len({on[v] > 0 for v in f.verts}) > 1 for e in f.edges if e.calc_length() > size * 0.075}
    bmesh.ops.subdivide_edges(ball, edges=list(mixed), cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(ball, faces=ball.faces)
    on = facing()
    cut = bmesh.new()
    made = {}

    def corner(a, b=None):
        """A corner of the pale part: one of the rock, or the place between two where the edge runs."""
        key = (a.index,) if b is None else tuple(sorted((a.index, b.index)))
        if key not in made:
            at, up = a.co, a.normal
            if b is not None:
                share = on[a] / (on[a] - on[b])
                at, up = a.co.lerp(b.co, share), a.normal.lerp(b.normal, share)
            made[key] = cut.verts.new(at + up * size * (0.0012 if b is not None else 0.0035))
        return made[key]

    ball.verts.index_update()
    for f in ball.faces:
        ring = []
        for a, b in zip(f.verts, [*f.verts[1:], f.verts[0]]):
            if on[a] > 0:
                ring.append(corner(a))
            if (on[a] > 0) != (on[b] > 0):
                ring.append(corner(a, b))
        if len(ring) > 2 and len(set(ring)) == len(ring):
            cut.faces.new(ring)
    ball.free()
    # A pale crumb here and there is only noise, and so is a splinter: a plate is at least a third as deep as it is wide.
    small = []
    for part in pieces(cut):
        area = sum(f.calc_area() for f in {f for v in part for f in v.link_faces})
        spread_ = (
            np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(np.array([v.co[:2] for v in part]).T)), 0)) if face and len(part) > 2 else (1, 1)
        )
        if area < (size * 0.12) ** 2 or spread_[0] < spread_[1] / 3:
            small += part
    bmesh.ops.delete(cut, geom=small, context="VERTS")
    bmesh.ops.triangulate(cut, faces=cut.faces)
    over = finished(f"{thing.name}Top", cut)
    lit(thing.name, over.data)
    return over


def layer_ends(name, high):
    """The layers of a rock from the ground up: its darker foot, and a thick and a thin orange band, one of them on a boulder.
    Each as its paint, where it begins and ends, and how much thinner it gets toward one side, 1 to nothing."""
    pick = random.Random(name)
    foot = pick.uniform(*LOW)
    thick = [pick.uniform(*size) for size in BANDS]
    pick.shuffle(thick)
    pinch = [pick.uniform(0.2, 0.45), pick.uniform(0.9, 1.3)]
    pick.shuffle(pinch)
    # What is left of the height is rock between the bands, more here and less there.
    room = max(0.0, HIGHEST - foot - sum(thick) - BETWEEN * 2)
    shares = [pick.uniform(0.1, 1) for _ in range(3)]
    layers_, at = [("low", -high, foot * high, 0.0)], foot
    for k in range(2):
        at += BETWEEN + room * shares[k] / sum(shares)
        layers_.append(("band", at * high, (at + thick[k]) * high, pinch[k]))
        at += thick[k]
    # The beds of a tower end at its bands, so these keep their thickness. Loose stone covers its foot, and a darker layer would
    # be a line of paint across it.
    if name in ROCKS:
        layers_ = [(kind, low, low + (up - low) * 0.75, 0.0) for kind, low, up, _ in layers_[1:]]
    # A boulder is one piece of the cliff, too small for two.
    if name.startswith("Boulder"):
        del layers_[1 + pick.randrange(2)]
    return layers_


def face_layers(name, high):
    """The layers of a piece of cliff wall, as `layer_ends` gives them: its darker foot, and the orange layers of the ground."""
    # The low ones have none: whatever layer of the ground they stand in, a wrong one would show.
    first = FACE_BAND.get(name, high * 9)
    made = [("low", -high, high * 0.08, 0.0)]
    for start, end in GROUND_BANDS:
        low, up = (first + at / (2.5 * FACE_TALL) for at in (start, end))
        if up < high * HIGHEST:
            made.append(("band", low, up, 0.0))
    return made


def extent(name):
    """How high a rock reaches over the ground and how wide it is, for its layers."""
    if name in ROCKS:
        return ROCKS[name][2], min(ROCKS[name][:2])
    (x0, y0, z0), (x1, y1, z1) = BOULDERS[name]
    return (z1 - z0) * 5 / 6, min(x1 - x0, y1 - y0)


def borders(name, high, width):
    """Where the layers of a rock begin and end at a place, each as its paint and two functions. The shape wears back between them
    (`grooves`) and the paint ends at them (`split`), so both agree. `high` is how far it reaches over the ground."""
    # A boulder is seated with a sixth of its height under its own middle (wrecks.luau). A tower stands on the ground at 0.
    ground = -high / 5 if name.startswith("Boulder") else 0.0
    # A piece of cliff wall continues the layers of the ground, so its own are level.
    face = name in FACES
    pick = random.Random(f"{name} lean")
    tilt = Vector((pick.uniform(-TILT, TILT), pick.uniform(-TILT, TILT), 0))
    spans = []
    for k, (kind, start, end, pinch) in enumerate(face_layers(name, high) if face else layer_ends(name, high)):
        turned = pick.uniform(0, 2 * math.pi)
        side = Vector((math.cos(turned), math.sin(turned), 0)) * 2 / width
        slant = tilt + Vector((pick.uniform(-TILT, TILT), pick.uniform(-TILT, TILT), 0)) * 0.5

        def level(p, k=k, slant=slant):
            if face:
                return float(wander(name, p.x))
            if name in ROCKS:
                return float(rise(name, p.x, p.y))
            wave = noise.noise(Vector((p.x * 3.2 / width + 9 * k, p.y * 3.2 / width, 0.3)))
            wave += 0.65 * noise.noise(Vector((p.x * 8 / width, p.y * 8 / width + 9 * k, 0.5)))
            return ground + slant.x * p.x + slant.y * p.y + wave * WAVE * 1.6 * high

        def bottom(p, start=start, level=level):
            return start + level(p)

        def upper(p, start=start, end=end, pinch=pinch, side=side, level=level):
            return start + (end - start) * min(1.3, max(0.0, 1 - pinch * (side.x * p.x + side.y * p.y))) + level(p)

        spans.append((kind, bottom, upper))
    return spans


def cut(places, faces, height):
    """Splits the triangles where `height` of their corners changes its sign, so a border is a clean line across them and not a
    saw-tooth of whole triangles. `faces` are (corners, the triangle of the uncut rock) and `places` gets the new corners."""
    signs, made, out = {}, {}, []

    def sign(i):
        if i not in signs:
            signs[i] = float(height(places[i]))
        return signs[i]

    for ring, source in faces:
        up, down = [], []
        for a, b in zip(ring, [*ring[1:], ring[0]]):
            if sign(a) >= 0:
                up.append(a)
            if sign(a) <= 0:
                down.append(a)
            if sign(a) * sign(b) < 0:
                key = (min(a, b), max(a, b))
                if key not in made:
                    made[key] = len(places)
                    signs[len(places)] = 0.0
                    places.append(places[a].lerp(places[b], sign(a) / (sign(a) - sign(b))))
                up.append(made[key])
                down.append(made[key])
        if len(up) == 2 or len(down) == 2 or all(sign(i) == 0 for i in ring):
            out.append((ring, source))
            continue
        for part in (up, down):
            if len(part) == 4 and (places[part[1]] - places[part[3]]).length < (places[part[0]] - places[part[2]]).length:
                part = part[1:] + part[:1]
            out += [([part[0], part[k], part[k + 1]], source) for k in range(1, len(part) - 1)]
    return out


def crumbs(places, faces, paint, least):
    """Gives each patch of a layer that is smaller than `least` back to the bare rock."""
    edges = {}
    for n, (ring, _) in enumerate(faces):
        for a, b in zip(ring, [*ring[1:], ring[0]]):
            edges.setdefault((min(a, b), max(a, b)), []).append(n)
    near = [[] for _ in faces]
    for pair in edges.values():
        for a in pair:
            near[a] += [b for b in pair if b != a and paint[a] == paint[b]]
    left = set(range(len(faces)))
    while left:
        part, next_ = [], [left.pop()]
        while next_:
            n = next_.pop()
            part.append(n)
            found = [m for m in near[n] if m in left]
            left.difference_update(found)
            next_ += found
        area = sum(mathutils.geometry.area_tri(*(places[i] for i in faces[n][0])) for n in part)
        if area < least:
            for n in part:
                paint[n] = None


def narrow(places, faces, paint, over):
    """Gives what is narrower than STRIP of a layer back to the bare rock. `over` are the triangles of the pale top, which hide
    what lies under them."""
    for kind in ("band", "low"):
        points, which, _ = spread([[places[i] for i in ring] for ring, _ in faces] + over)
        mine = np.array([p is not None and p[0] == kind for p in paint] + [False] * len(over))[which]
        hidden = cKDTree(points[which >= len(faces)]).query(points)[0] < 0.9
        seen = mine & ~hidden
        thin_ = seen & ~broad(points, seen, STRIP / 2)
        all_ = np.bincount(which, seen, len(faces) + len(over))
        lost = np.bincount(which, thin_, len(faces) + len(over))
        for n in range(len(faces)):
            if lost[n] > all_[n] * 0.5:
                paint[n] = None


def piece(name, faces):
    """A mesh of the triangles (corners as places, their normals). It shades as the uncut rock did, also across borders."""
    index, places, rings, normals = {}, [], [], []
    for corners, shades_ in faces:
        ring = []
        for p in corners:
            key = tuple(p)
            if key not in index:
                index[key] = len(places)
                places.append(key)
            ring.append(index[key])
        if len(set(ring)) == 3:
            rings.append(ring)
            normals += shades_
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(places, [], rings)
    mesh.uv_layers.new(name="UVMap")
    mesh.shade_smooth()
    mesh.normals_split_custom_set(normals)
    return mesh


def thin(mesh, ratio):
    """A copy of a mesh with about `ratio` of its triangles."""
    thing = bpy.data.objects.new("thin", mesh)
    bpy.context.scene.collection.objects.link(thing)
    thing.modifiers.new("", "DECIMATE").ratio = ratio
    ball = bmesh.new()
    ball.from_object(thing, bpy.context.evaluated_depsgraph_get())
    bpy.data.objects.remove(thing)
    bmesh.ops.triangulate(ball, faces=ball.faces)
    less = finished("thin", ball)
    mesh = less.data
    bpy.data.objects.remove(less)
    return mesh


def split(name, mesh, over):
    """The triangles of a rock's mesh by their paint (None is bare rock), each as its corners' places and normals."""
    mesh.calc_loop_triangles()
    places = [v.co.copy() for v in mesh.vertices]
    shades_ = [c.vector.copy() for c in mesh.corner_normals]
    sources = [([places[i].copy() for i in t.vertices], [shades_[i] for i in t.loops]) for t in mesh.loop_triangles]
    faces = [(list(t.vertices), n) for n, t in enumerate(mesh.loop_triangles)]
    low = min(p.z for p in places)
    # These may move up or down onto a border: not the foot, and nothing that faces up, or it would poke through the pale top.
    free = [p.z > low + 1 and v.normal.z < 0.4 for p, v in zip(places, mesh.vertices)]
    high, width = (max(p.z for p in places), ROCKS[name][1]) if name in FACES else extent(name)
    spans = borders(name, high, width)
    for kind, bottom, upper in spans:
        for border in (bottom, upper) if kind == "band" else (upper,):
            for p, may in zip(places, free):
                if may and abs(p.z - border(p)) < SNAP * high:
                    p.z = border(p)
            faces = cut(places, faces, lambda p, border=border: 0.0 if abs(p.z - border(p)) < 1e-4 else p.z - border(p))

    paint = []
    for ring, _ in faces:
        middle = sum((places[i] for i in ring), Vector()) / 3
        k = next((k for k, (_, bottom, upper) in enumerate(spans) if bottom(middle) < middle.z < upper(middle)), None)
        paint.append((spans[k][0], k) if k is not None else None)
    narrow(places, faces, paint, over)
    crumbs(places, faces, paint, CRUMB * high * high)

    made = {None: [], "band": [], "low": []}
    for (ring, source), layer in zip(faces, paint):
        corners, around = sources[source]
        smooth = [mathutils.geometry.barycentric_transform(places[i], *corners, *around).normalized() for i in ring]
        made[layer and layer[0]].append(([places[i] for i in ring], smooth))
    return made


def strata(thing):
    """The meshes of a large rock or boulder as (object, paint): the rock itself, its orange bands, its darker foot and its pale
    top, so it has the same layers as the cliffs. The rock object keeps its name but loses the faces that go to the two layers.
    All but the top collide, and together they are the whole rock."""
    whole, name = thing.data, thing.name
    whole.calc_loop_triangles()
    most = FACE_MOST if name in FACES else len(whole.loop_triangles) * GROWTH
    for ratio in THINNER:
        less = thin(whole, ratio)
        lit(name, less)
        thing.data = less
        over = top(thing)  # from the whole rock, so it wins where it lies on a layer
        pale = [[over.data.vertices[i].co.copy() for i in p.vertices] for p in over.data.polygons]
        made = split(name, less, pale)
        if sum(map(len, made.values())) + (len(pale) if name in FACES else 0) <= most:
            break
        mesh = over.data
        bpy.data.objects.remove(over)
        bpy.data.meshes.remove(mesh)
        thing.data = whole
        bpy.data.meshes.remove(less)
    else:
        raise ValueError(f"the layers of {name} cost too many triangles")
    thing.data = piece(name, made[None])
    bpy.data.meshes.remove(whole)
    bpy.data.meshes.remove(less)
    meshes = [(thing, None)]
    for kind in ("band", "low"):
        if made[kind]:
            layer = bpy.data.objects.new(f"{name}{kind.title()}", piece(f"{name}{kind.title()}", made[kind]))
            bpy.context.scene.collection.objects.link(layer)
            meshes.append((layer, kind))
    return [*meshes, (over, "top")]


def rocks():
    return [rock(name, 3 + 4 * k) for k, name in enumerate(ROCKS) if name != "Arch"] + [arch(), track()]


def solids(name, frame, size):
    """The boxes of a rock, a little smaller than the rock, for the checks of the ways and the cover."""
    long, wide, high = (a * b for a, b in zip(ROCKS[name], size))
    box = lambda x, y, a, b, turned, low, up, keep=0.9: {
        "shape": "Block",
        "size": [a * long * keep, b * wide * keep, (up - low) * high],
        "frame": frame @ move(x * long, y * wide, (low + up) / 2 * high) @ turn(turned),
    }
    if name == "Arch":
        return [box(-0.36, 0, 0.26, 0.9, 4, 0, 0.66), box(0.36, 0, 0.26, 0.86, -5, 0, 0.66), box(0, 0, 0.86, 0.8, 0, 0.66, 0.92)]
    boxes, bend = [], BEND.get(name, (0.0, 0.0))
    for x, y, a, b, turned, up, *more in TOWERS[name]:
        if not more:
            boxes.append(box(x, y, a, b, turned, 0, up * 0.97))
            continue
        # One that gets much narrower or leans far needs several boxes, one above the other.
        low, lean = more
        long_, wide_, high_ = ROCKS[name]
        rise = (up * 0.97 - low) * high_
        count = max(1, math.ceil(rise * max(abs(lean) * 2, abs(bend[0])) / 5))
        for k in range(count):
            a0, a1 = low + (up * 0.97 - low) * k / count, low + (up * 0.97 - low) * (k + 1) / count
            middle = (a0 + a1) / 2 * high_
            less = 2 * lean * (middle - low * high_)
            at = (x + bend[0] * middle / long_, y + bend[1] * middle / wide_)
            boxes.append(box(*at, a - less / long_, b - less / wide_, turned, a0, a1, 1.0))
    return boxes
