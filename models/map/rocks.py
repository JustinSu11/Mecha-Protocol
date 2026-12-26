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
MOST = 4200
# What faces up by more than this is the top of a rock, which the sun bleached. It has a mesh of its own, for its color.
UP = 0.72
# The layers of a large rock, as on the cliffs, all as shares of its height above the ground: how thick its darker foot, its
# thick orange band and its thin one are, the least rock between two of them, and where the highest band ends at most. There
# is rock between any two bands, and more of it than of orange.
LOW, BANDS, BETWEEN, HIGHEST = (0.1, 0.17), ((0.13, 0.17), (0.05, 0.065)), 0.14, 0.9
# How far the border of a layer waves up and down (a share of the height), and tilts at most (up for each stud along).
WAVE, TILT = 0.022, 0.12
# No strip of a paint is narrower than this, and the pale top is only on what is at least this deep.
STRIP, LEDGE = 2.4, 4.8
# How far a band wore back, or stands out, as a share of the rock's width. Most are soft layers that wore back.
STEP = (0.012, 0.022)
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

    def tower(self, x, y, long, wide, turn, high, lean=0.12, round_=5.0, bend=(0.0, 0.0)):
        """A block of stone that gets narrower toward its top, with rounded corners. `bend` is how far it leans over for each
        stud of its height."""
        a = math.radians(turn)
        dx, dy = self.x - x - bend[0] * self.z, self.y - y - bend[1] * self.z
        u, v = dx * math.cos(a) + dy * math.sin(a), dy * math.cos(a) - dx * math.sin(a)
        thin = lean * self.z
        out = np.stack([np.abs(u) - long / 2 + thin + round_, np.abs(v) - wide / 2 + thin + round_, self.z - high + round_])
        return np.linalg.norm(np.maximum(out, 0), axis=0) + np.minimum(out.max(0), 0) - round_

    def stone(self, x, y, z, size):
        """A broken piece: what is left between a few straight cuts."""
        far = np.sqrt((self.x - x) ** 2 + (self.y - y) ** 2 + (self.z - z) ** 2) - size * 1.25
        for _ in range(9):
            way = self.pick.standard_normal(3)
            way /= np.linalg.norm(way)
            far = np.maximum(far, (self.x - x) * way[0] + (self.y - y) * way[1] + (self.z - z) * way[2] - size * self.pick.uniform(0.6, 1))
        return far


def layers(field, high):
    """How far the stone stands out at each point: thick hard layers and thin soft ones, which left a notch. They wave a little,
    and no two are alike."""
    thick = field.pick.permutation(np.r_[3.0, 0.5, 2.0, 1.0, 3.4, 0.45, 1.5, 0.6])
    ends = np.cumsum(thick) / thick.sum() * high
    level = field.z + field.noise(high * 0.6, 3) * high * 0.012
    index = np.clip(np.searchsorted(ends, level), 0, len(ends) - 1)
    out = np.where(thick < 0.7, field.pick.uniform(-0.8, -0.35, 8), field.pick.uniform(0.0, 0.9, 8))[index]
    return ndimage.gaussian_filter1d(out.astype(np.float32), 0.6, axis=2)


def heap(size):
    """How high the loose stone at the foot of a rock lies."""
    return min(size[2], size[1] * 1.7) * 0.17


def weathered(field, shape, high, deep, foot):
    """What wind and frost made of a shape: layers, broken faces, and loose stone that covers its foot up to `foot`. `deep` is
    how far a layer stands out. All in studs."""
    shape = shape - layers(field, high) * deep - field.noise(high * 0.35) * deep * 0.9
    # Blocks that broke off, large ones and small ones.
    shape = shape - field.blocks(high * 0.24, 1.3) * deep * 0.95 - field.blocks(high * 0.11, 0.8) * deep * 0.4
    return fallen(field, shape, high, foot)


def fallen(field, shape, high, foot):
    """A shape with the loose stone that covers its foot up to `foot`."""
    around = np.clip(ndimage.gaussian_filter(np.maximum(shape[:, :, 2:3], 0), 2 / field.step), 0, None)
    slope = field.z - (foot - around * 0.62 + field.noise(high * 0.12)[:, :, :1] * foot * 0.16)
    shape = np.minimum(shape, slope * 0.8)
    spots = np.argwhere((around[:, :, 0] > foot * 0.35) & (around[:, :, 0] < foot * 1.6))
    for i, j in spots[field.pick.integers(0, len(spots), 26)]:
        size = (2 + high * 0.02) * 2.8 ** field.pick.random()
        ground = foot - around[i, j, 0] * 0.62
        shape = np.minimum(shape, field.stone(field.x[i, 0, 0], field.y[0, j, 0], max(ground, 0) + size * 0.25, size))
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


def breaks(field, shape, high, seed):
    """Tall upright breaks through two or three layers: narrow cracks, and places where a slab came off."""
    pick = random.Random(seed)
    for k in range(8):
        wide, deep = (1.4, 6.0) if k % 2 else (pick.uniform(3, 5.5), 2.6)
        low = pick.uniform(0.12, 0.6) * high
        up = low + pick.uniform(0.28, 0.45) * high
        # A place on a steep face half way up it, and the way out of the rock there.
        level = int(np.clip(((low + up) / 2 - field.low[2]) / field.step, 0, shape.shape[2] - 1))
        out = np.stack(np.gradient(ndimage.gaussian_filter(shape[:, :, level], 2)), -1)
        spots = np.argwhere((np.abs(shape[:, :, level]) < field.step) & (np.linalg.norm(out, axis=-1) > 0.5 * field.step))
        if len(spots) == 0:
            continue
        i, j = spots[pick.randrange(len(spots))]
        nx, ny = out[i, j] / np.linalg.norm(out[i, j])
        dx, dy = field.x - field.x[i, 0, 0], field.y - field.y[0, j, 0]
        along, ahead = dy * nx - dx * ny + (field.z - low) * pick.uniform(-0.12, 0.12), dx * nx + dy * ny
        gone = np.minimum(np.minimum(wide - np.abs(along), deep - np.abs(ahead)), np.minimum(field.z - low, up - field.z))
        shape = np.maximum(shape, gone)
    return shape


def skin(name, field, shape, most=MOST):
    """The surface of a shape as a mesh with few triangles."""
    shape = np.pad(shape, 1, constant_values=field.step * 3)
    # It goes on under the ground, but nobody sees that.
    places, faces, *_ = measure.marching_cubes(shape, 0, spacing=(field.step,) * 3)
    places += field.low - field.step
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
    bmesh.ops.delete(ball, geom=[v for part in parts if len(part) < 40 for v in part], context="VERTS")
    bmesh.ops.delete(
        ball,
        geom=[f for f in ball.faces if f.normal.z < -0.9 and f.calc_center_median().z < field.low[2] + field.step * 2],
        context="FACES",
    )
    if name in FACES:
        wide = ROCKS[name][1]
        # A clean cut, or the back edge of a top ends in pointed triangles.
        parts = [*ball.verts, *ball.edges, *ball.faces]
        bmesh.ops.bisect_plane(ball, geom=parts, plane_co=(0, wide * 0.4, 0), plane_no=(0, 1, 0), clear_outer=True)
    bmesh.ops.triangulate(ball, faces=ball.faces)
    return finished(name, ball)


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
    shape = weathered(field, shape, high, high * 0.017 + 0.6, foot)
    return skin(name, field, breaks(field, shape, high, name))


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
    return skin("Arch", field, breaks(field, weathered(field, shape, high, 2.0, foot), high, "Arch"))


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


def boulders():
    """Six rocks that broke off a cliff, about 100 studs wide: hard breaks at the sides with worn edges and chips out of them,
    soft on top, and flat below, where they lie in the ground."""
    made = []
    for k in range(6):
        field = Field((-70, -70, -48), (70, 70, 70), 1.9, 46 + k)
        shape = field.stone(0, 0, 0, 56)
        shape = shape - layers(field, 100) * 2.6 - field.noise(34) * 2.2 - field.blocks(40, 0.7) * 8.5 - field.blocks(19, 0.8) * 3.2
        worn = np.clip((field.z - 14) / 30, 0, 1) * 0.6
        shape = shape * (1 - worn) + (ndimage.gaussian_filter(shape, 2.6) + 1.0) * worn
        # Pieces of 3 to 8 studs broke out where it is sharp, and what is left of the edges is round.
        sharp = np.clip((shape - ndimage.gaussian_filter(shape, 2.2)) * -0.9 + 0.2, 0, 1)
        shape = shape + np.clip(field.noise(9) - 0.75, 0, 1.2) * 3.4 * (0.25 + sharp)
        shape = np.maximum(ndimage.gaussian_filter(shape, 0.5), -36 - field.z)
        made.append(skin(f"Boulder{k + 1}", field, shape, 2000))
    return made


def cliff_blocks():
    """Four blocks that broke off a cliff not long ago, about 100 studs wide: flat breaks that meet in clear edges, chips out of
    the edges, and the layers of the cliff on their sides. They lie at its foot, and wind hasn't made them round yet."""
    made = []
    for k, (long, wide, high) in enumerate(((50, 34, 30), (46, 42, 26), (40, 34, 38), (52, 30, 24))):
        field = Field((-62, -56, -44), (62, 56, 50), 1.9, 70 + k)
        pick, shape = field.pick, np.full(field.x.shape, -99.0)
        # Six sides that are nearly square to each other, and corners that broke off.
        sides = [(axis, way, far) for axis, far in enumerate((long, wide, high)) for way in (-1, 1)]
        cuts = [(np.eye(3)[axis] * way + pick.uniform(-0.2, 0.2, 3), far) for axis, way, far in sides]
        for turned in pick.permutation(4)[:3]:
            way = np.array([math.cos(turned * math.pi / 2 + 0.8), math.sin(turned * math.pi / 2 + 0.8), pick.uniform(0.2, 0.9)])
            cuts.append((way, math.hypot(long, wide) * pick.uniform(0.62, 0.78)))
        for way, far in cuts:
            way = way / np.linalg.norm(way)
            shape = np.maximum(shape, field.x * way[0] + field.y * way[1] + field.z * way[2] - far)
        shape = shape - layers(field, 70) * 1.3 - field.blocks(30, 0.8) * 2.2 - field.noise(40) * 0.9
        # What sticks out furthest broke off in chips.
        sharp = np.clip((shape - ndimage.gaussian_filter(shape, 3)) * -0.6, 0, 1)
        shape = shape + np.clip(field.blocks(13) - 0.1, 0, 1) * 5 * sharp
        made.append(skin(f"CliffBlock{k + 1}", field, ndimage.gaussian_filter(shape, 0.4), 700))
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
    floor = heap(ROCKS[thing.name]) * 1.8 if face else -math.inf

    def facing():
        """How far each corner faces up, more or less than UP."""
        ball.normal_update()
        ups = {v: v.normal.z for v in ball.verts}
        for _ in range(2):
            ups = {v: ups[v] * 0.5 + 0.5 * sum(ups[e.other_vert(v)] for e in v.link_edges) / max(1, len(v.link_edges)) for v in ball.verts}
        on = {v: up - UP + 0.09 * noise.noise(v.co * 14 / size) + 0.06 * noise.noise(v.co * 34 / size) for v, up in ups.items()}
        # A narrow lip is no ledge: it keeps the paint of the rock.
        points, which, share = spread([[v.co for v in f.verts] for f in ball.faces])
        up = (np.array([[on[v] for v in f.verts] for f in ball.faces])[which] * share).sum(1) > 0
        # On the loose stone at the foot of a cliff it would look like spilled paint.
        up &= points[:, 2] > floor
        deep = points[broad(points, up, LEDGE / 2)]
        if len(deep) == 0:
            return dict.fromkeys(on, -0.05)
        tree = cKDTree(deep)
        on = {v: u if u <= 0 or tree.query(v.co)[0] < STRIP / 2 else -0.05 for v, u in on.items()}
        if face:
            # On a wall it is a plate with a front of its own, not a skin on the top, and that front is broken.
            flat = cKDTree(deep[:, :2])
            for v in on:
                at = flat.query_ball_point(v.co[:2], 4)
                over = max((deep[k][2] for k in at), default=math.inf) - v.co.z
                if on[v] <= 0 and -1 < over < PLATE * 3:
                    on[v] = max(on[v], 0.25 - 0.25 * over / (PLATE * (1 + 0.8 * noise.noise(v.co * 0.11))))
        return on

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
    return finished(f"{thing.name}Top", cut)


def layer_ends(name, high):
    """The layers of a rock from the ground up: its darker foot, and a thick and a thin orange band, one of them on a boulder.
    Each as its paint, where it begins and ends, how far it steps out, and how much thinner it gets toward one side, 1 to
    nothing."""
    pick = random.Random(name)
    foot = pick.uniform(*LOW)
    thick = [pick.uniform(*size) for size in BANDS]
    pick.shuffle(thick)
    pinch = [pick.uniform(0.2, 0.45), pick.uniform(0.9, 1.3)]
    pick.shuffle(pinch)
    # What is left of the height is rock between the bands, more here and less there.
    room = max(0.0, HIGHEST - foot - sum(thick) - BETWEEN * 2)
    shares = [pick.uniform(0.1, 1) for _ in range(3)]
    layers_, at = [("low", -high, foot * high, 0.0, 0.0)], foot
    for k in range(2):
        at += BETWEEN + room * shares[k] / sum(shares)
        layers_.append(("band", at * high, (at + thick[k]) * high, -pick.uniform(*STEP), pinch[k]))
        at += thick[k]
    # A boulder is one piece of the cliff, too small for two.
    if name.startswith("Boulder"):
        del layers_[1 + pick.randrange(2)]
    return layers_


def face_layers(name, high):
    """The layers of a piece of cliff wall, as `layer_ends` gives them: its darker foot, and the orange layers of the ground."""
    # The low ones have none: whatever layer of the ground they stand in, a wrong one would show.
    first = FACE_BAND.get(name, high * 9)
    made = [("low", -high, high * 0.08, 0.0, 0.0)]
    for start, end in GROUND_BANDS:
        low, up = (first + at / (2.5 * FACE_TALL) for at in (start, end))
        if up < high * HIGHEST:
            made.append(("band", low, up, 0.0, 0.0))
    return made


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


def worn(places, faces, paint, steps, width):
    """Where each corner of a band goes: out of the rock or into it, level. What faces up stays, or the pale top would hang over
    it."""
    normals = [Vector() for _ in places]
    near = [set() for _ in places]
    for ring, _ in faces:
        a, b, c = (places[i] for i in ring)
        for i in ring:
            normals[i] += (b - a).cross(c - a)
            near[i].update(ring)
    normals = [n.normalized() for n in normals]
    for _ in range(2):
        normals = [sum((normals[j] for j in near[i]), Vector()) / max(1, len(near[i])) for i in range(len(places))]
    moved = {}
    for (ring, _), (kind, k) in zip(faces, paint_and_layer(paint)):
        if kind != "band":
            continue
        for i in ring:
            n = normals[i]
            far = steps[k] * width * min(1.0, max(0.0, (0.6 - n.z) / 0.3))
            if abs(far) * n.xy.length > 0.35:
                moved[i, k] = places[i] + Vector((n.x, n.y, 0)) * far
    return moved


def paint_and_layer(paint):
    return [p or (None, None) for p in paint]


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
    size = [max(p[k] for p in places) - min(p[k] for p in places) for k in range(3)]
    # A boulder is seated with a sixth of its height under its own middle (wrecks.luau). A tower stands on the ground at 0.
    ground = -size[2] / 6 if name.startswith("Boulder") else 0.0
    high, width = max(p.z for p in places) - ground, min(size[0], size[1])
    # A piece of cliff wall continues the layers of the ground, so its own are level.
    face = name in FACES
    ends = face_layers(name, high) if face else layer_ends(name, high)
    pick = random.Random(f"{name} lean")
    tilt = Vector((pick.uniform(-TILT, TILT), pick.uniform(-TILT, TILT), 0))
    spans = []
    for k, (kind, start, end, _, pinch) in enumerate(ends):
        turned = pick.uniform(0, 2 * math.pi)
        side = Vector((math.cos(turned), math.sin(turned), 0)) * 2 / width
        slant = tilt + Vector((pick.uniform(-TILT, TILT), pick.uniform(-TILT, TILT), 0)) * 0.5

        def level(p, k=k, slant=slant):
            if face:
                return float(wander(name, p.x))
            wave = noise.noise(Vector((p.x * 3.2 / width + 9 * k, p.y * 3.2 / width, low / 7)))
            wave += 0.65 * noise.noise(Vector((p.x * 8 / width, p.y * 8 / width + 9 * k, 0.5)))
            return ground + slant.dot(p) + wave * WAVE * 1.6 * high

        def bottom(p, start=start, level=level):
            return start + level(p)

        def upper(p, start=start, end=end, pinch=pinch, side=side, level=level):
            return start + (end - start) * min(1.3, max(0.0, 1 - pinch * side.dot(p))) + level(p)

        spans.append((bottom, upper))
        for border in (bottom, upper) if kind == "band" else (upper,):
            for p, may in zip(places, free):
                if may and abs(p.z - border(p)) < SNAP * high:
                    p.z = border(p)
            faces = cut(places, faces, lambda p, border=border: 0.0 if abs(p.z - border(p)) < 1e-4 else p.z - border(p))

    paint = []
    for ring, _ in faces:
        middle = sum((places[i] for i in ring), Vector()) / 3
        k = next((k for k, (bottom, upper) in enumerate(spans) if bottom(middle) < middle.z < upper(middle)), None)
        paint.append((ends[k][0], k) if k is not None else None)
    narrow(places, faces, paint, over)
    crumbs(places, faces, paint, CRUMB * high * high)
    moved = worn(places, faces, paint, [layer[3] for layer in ends], width)

    made = {None: [], "band": [], "low": []}
    edges = {(a, b): p for (ring, _), p in zip(faces, paint) for a, b in zip(ring, [*ring[1:], ring[0]])}
    for (ring, source), layer in zip(faces, paint):
        kind, k = layer or (None, None)
        corners, around = sources[source]
        smooth = [mathutils.geometry.barycentric_transform(places[i], *corners, *around).normalized() for i in ring]
        made[kind].append(([moved.get((i, k), places[i]) for i in ring], smooth))
        if kind != "band":
            continue
        # The ledge between a band that moved and what lies next to it. It is only a lip, so it has the paint of that.
        for a, b in zip(ring, [*ring[1:], ring[0]]):
            other = edges.get((b, a), layer)
            if other == layer:
                continue
            at, to = moved.get((a, k), places[a]), moved.get((b, k), places[b])
            for three in ((places[a], places[b], to), (places[a], to, at)):
                flat = (three[1] - three[0]).cross(three[2] - three[0])
                if flat.length > 0.02:
                    made[other and other[0] != "band" and other[0] or None].append((list(three), [flat.normalized()] * 3))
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
