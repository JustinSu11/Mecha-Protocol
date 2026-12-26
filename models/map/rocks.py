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
# How far the layers of a piece of wall wander up and down along it, in studs of the drawn piece (9 studs of the game). They end where
# the ground has them.
WANDER = 2.5
# How far a soft orange layer lies behind the red ones over and under it, and how thick the pale plate on top of a wall is, in studs
# of the drawn piece.
SOFT, PLATE = 2.6, 3.4
# A stack stands in almost every place, so there are four of them.
STACKS = ("Stack", "StackFlat", "StackSplit", "StackLean")
# How far apart the points are at which the shape of a rock is worked out, as a share of its longest side.
FINE = 1 / 110
# How many triangles one may have.
MOST, BOULDER_MOST, BLOCK_MOST = 5600, 2500, 1000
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

    def tower(self, x, y, long, wide, turn, high, lean=0.12, round_=5.0, bend=(0.0, 0.0)):
        """A block of stone that gets narrower toward its top, with rounded corners. `bend` is how far it leans over for each
        stud of its height."""
        a = math.radians(turn)
        dx, dy = self.x - x - bend[0] * self.z, self.y - y - bend[1] * self.z
        u, v = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
        thin = lean * self.z
        out = np.stack([np.abs(u) - long / 2 + thin + round_, np.abs(v) - wide / 2 + thin + round_, self.z - high + round_])
        return np.linalg.norm(np.maximum(out, 0), axis=0) + np.minimum(out.max(0), 0) - round_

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


def weary(field, shape, chip, much=1.0):
    """Wear: the edges of a shape are round, and chips of about `chip` studs came off where it is sharpest."""
    # A flake that is thinner than three cells would stand up as a spike.
    solid = shape < 0
    ball = ndimage.generate_binary_structure(3, 2)
    parts, _ = ndimage.label(ndimage.binary_erosion(solid, ball))
    # What only hangs on by a flake falls off, too.
    flakes = solid & ~ndimage.binary_dilation(parts == np.bincount(parts[parts > 0]).argmax(), ball)
    shape = blunt(field, np.where(flakes, np.maximum(shape, field.step * 0.4), shape), 0.5)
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


def weathered(field, shape, name, deep, foot):
    """What wind and frost made of a shape: layers, blocks of two sizes with cracks between them, bands that wore back, and loose
    stone that covers its foot up to `foot`. `deep` is how far a layer stands out. All in studs."""
    high = ROCKS[name][2]
    # Wind takes no more than this, or a thin rock falls apart into lumps.
    core = shape + deep * 2.2
    shape = shape - layers(field, high) * deep - layers(field, high, 2) * deep * 0.4 - field.noise(high * 0.35) * deep * 0.4
    # Blocks that broke off, large ones and small ones.
    shape = shape - field.blocks(high * 0.24, 1.3) * deep - field.blocks(high * 0.11, 0.8) * deep * 0.45
    shape = broken(field, shape, min(high * 0.25, 30), 1.2, 0.0, deep * 2, field.step * 1.2)
    shape = grooves(field, shape, name)
    shape = broken(field, shape, min(high * 0.12, 13), 0.7, 0.0, deep, field.step)
    return weary(field, fallen(field, np.minimum(shape, core), high, foot), min(high * 0.07, 7))


def fallen(field, shape, high, foot):
    """A shape with the loose stone that covers its foot up to `foot`."""
    around = np.clip(ndimage.gaussian_filter(np.maximum(shape[:, :, 2:3], 0), 2 / field.step), 0, None)
    slope = field.z - (foot - around * 0.62 + field.noise(high * 0.12)[:, :, :1] * foot * 0.16)
    shape = np.minimum(shape, slope * 0.8)
    spots = np.argwhere((around[:, :, 0] > foot * 0.35) & (around[:, :, 0] < foot * 1.6))
    for i, j in spots[field.pick.integers(0, len(spots), 26)]:
        size = (2 + high * 0.02) * 2.8 ** field.pick.random()
        ground = foot - around[i, j, 0] * 0.62
        shape = field.stone(shape, field.x[i, 0, 0], field.y[0, j, 0], max(ground, 0) + size * 0.25, size)
    return shape


def wander(name, x):
    """How far the layers of a piece of cliff wall lie over their own height at `x`, in studs of the drawn piece."""
    pick, long = random.Random(f"{name} wander"), ROCKS[name][0]
    up = 0.0
    for size, share in ((pick.uniform(0.5, 0.7), 0.7), (pick.uniform(0.22, 0.3), 0.3)):
        up = up + np.sin(x * 2 * math.pi / (size * long) + pick.uniform(0, 6.28)) * share
    return up * WANDER * (1 - np.clip(np.abs(x) * 2 / long, 0, 1) ** 4)


def courses(name, high, pick):
    """The beds of a piece of cliff wall from the ground up: where each begins and ends, and whether it is a soft orange one."""
    soft = [(low, up) for kind, low, up, *_ in face_layers(name, high) if kind == "band"]
    found, at = [], 0.0
    for low, up in [*soft, (high * 1.15, None)]:
        # Hard beds are thick, and no two that lie on each other are alike.
        shares = [pick.uniform(0.5, 1.7) for _ in range(max(1, round((low - at) / 17)))]
        for share in shares:
            thick = share / sum(shares) * (low - at)
            start = found[-1][1] if found else 0.0
            found.append((start, start + thick, False))
        if up is not None:
            found.append((low, up, True))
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
        for k, (low, _, soft) in enumerate(beds):
            if low >= top - 1:
                break
            # A crack often goes on through the next bed, and now and then a block is as high as two beds.
            cracks = [c + pick.uniform(-0.8, 0.8) for c in cracks if pick.random() < 0.72]
            for _ in range(12):
                c = pick.uniform(left + 9, right - 9) if right - left > 24 else None
                if len(cracks) >= (right - left) / pick.uniform(30, 60):
                    break
                if c is not None and all(abs(c - other) > 15 for other in cracks):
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
                joint = 3.6 * np.clip(1.5 - np.abs(z - low) / step, 0, 1) * (k > 0) * (0.35 if soft or beds[k - 1][2] else 1)
                split = 5.0 * np.clip(1.7 - np.abs(x - p) / step, 0, 1) * (i > 0)
                corner = 1.5 * np.clip(1 - np.minimum(np.abs(x - p), np.abs(x - q)) / 3, 0, 1)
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
    return skin(name, field, fallen(field, shape, high, foot), FACE_MOST * 0.85)


def skin(name, field, shape, most=MOST, box=None):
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
    # On the high rocks half of it is the light of the triangle itself, or their ledges look like wax.
    if name in ROCKS and name not in FACES:
        normals = normals + flat
        normals /= np.maximum(np.linalg.norm(normals, axis=2, keepdims=True), 1e-9)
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


def rock(name, seed):
    """Two to four blocks of stone, side by side with cracks between them or on top of each other, as in Sand Land's canyons,
    Monument Valley and Goblin Valley."""
    if name in FACES:
        return wall(name, seed)
    long, wide, high = ROCKS[name]
    foot = heap(ROCKS[name])
    x, y = long / 2 + foot * 1.9, wide / 2 + foot * 1.9
    field = Field((-x, -y, -4), (x, y, high * 1.08), max(ROCKS[name]) * FINE, seed)
    shape, apart = None, min(long, wide, high) * 0.03
    bend, behind = BEND.get(name, (0.0, 0.0)), []
    for x, y, a, b, turn, up, *more in TOWERS[name]:
        low, lean = more or (0, 0.07)
        lift = field.noise(high * 0.5) * high * 0.02  # no top is level
        grow = 2 * lean * low * high  # `tower` narrows from the ground up
        tower = field.tower(x * long, y * wide, a * long + grow, b * wide + grow, turn, up * high, lean, 3.5, bend) + lift
        if low:
            tower = np.maximum(tower, low * high - field.z)
            shape = np.minimum(shape, tower)
            continue
        behind.append(field.tower(x * long, y * wide, a * long, b * wide, turn, up * high * 0.93, lean, 3.5, bend))
        # A crack stays between two towers, and gets narrower toward the ground.
        gap = apart * np.clip(0.4 + field.z / high, 0.4, 1.2)
        shape = (
            tower
            if shape is None
            else np.maximum(np.minimum(shape, tower), gap - np.abs(shape - tower) * 0.7 - 4 * (field.z < high * 0.12))
        )
    # Behind the cracks is stone again.
    if name != "StackSplit":
        shape = np.minimum(shape, ndimage.gaussian_filter(np.min(behind, 0), 1.5) + high * 0.035)
    shape = weathered(field, shape, name, min(high * 0.017 + 0.6, wide * 0.044), foot)
    # No crack goes all the way through: a slit of bright sky in the middle of a rock looks like a hole in the model.
    if name in CLOSED:
        gap, top = CLOSED[name]
        cells = int(high * gap / field.step) * 2 + 1
        closed = ndimage.maximum_filter(ndimage.minimum_filter(np.min(behind, 0), cells, mode="nearest"), cells, mode="nearest")
        shape = np.minimum(shape, np.maximum(closed, field.z - high * top) + high * 0.06)
    return skin(name, field, shape)


def arch(seed=29):
    """A bridge of stone that the wind left standing, as in Arches National Park. A mech of normal size walks through it."""
    long, wide, high = ROCKS["Arch"]
    foot = heap(ROCKS["Arch"])
    field = Field(
        (-long / 2 - foot * 2, -wide / 2 - foot * 2, -4), (long / 2 + foot * 2, wide / 2 + foot * 2, high * 1.05), long * FINE, seed
    )
    body = np.minimum(
        field.tower(-long * 0.27, 0, long * 0.44, wide * 0.95, 4, high * 0.94, 0.1),
        field.tower(long * 0.28, 0, long * 0.4, wide * 0.86, -5, high * 0.86, 0.1),
    )
    body = np.minimum(body, field.tower(0, 0, long * 0.62, wide * 0.72, 0, high * 0.98, 0.0))
    # The way through is wider at the ground than under its roof.
    room = (np.hypot(field.x / (long * 0.245), np.maximum(field.z, 0) / (high * 0.66)) - 1) * high * 0.4
    shape = np.maximum(body, -room + field.noise(high * 0.3) * 1.5)
    return skin("Arch", field, weathered(field, shape, "Arch", 2.0, foot))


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
            turned = move(x, y, size * pick.uniform(0.05, 0.3)) @ turn(pick.uniform(0, 360))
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
