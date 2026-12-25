"""The rocks that a mech hides behind: weathered towers and walls of layered stone, as in Monument Valley and Bryce Canyon.
Their thin layers and the ledges between them show how large they are. Only nature is bigger than a mech in the arena, and
the dead giants (docs/maps/arena-scale.md).

Sizes are studs of the drawn map, where a mech of normal size is 40 high and the biggest 132. They have no picture of their
own: they take the rock of the cliffs.
"""

import math
import random

from draw import move, turn  # it loads Blender
import bmesh
import bpy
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
}
# A stack stands in almost every place, so there are four of them.
STACKS = ("Stack", "StackFlat", "StackSplit", "StackLean")
# How far apart the points are at which the shape of a rock is worked out, as a share of its longest side.
FINE = 1 / 110
# How many triangles one may have.
MOST = 4200
# What faces up by more than this is the top of a rock, which the sun bleached. It has a mesh of its own, for its color.
UP = 0.72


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
    around = np.clip(ndimage.gaussian_filter(np.maximum(shape[:, :, 2:3], 0), 2 / field.step), 0, None)
    slope = field.z - (foot - around * 0.62 + field.noise(high * 0.12)[:, :, :1] * foot * 0.16)
    shape = np.minimum(shape, slope * 0.8)
    spots = np.argwhere((around[:, :, 0] > foot * 0.35) & (around[:, :, 0] < foot * 1.6))
    for i, j in spots[field.pick.integers(0, len(spots), 26)]:
        size = (2 + high * 0.02) * 2.8 ** field.pick.random()
        ground = foot - around[i, j, 0] * 0.62
        shape = np.minimum(shape, field.stone(field.x[i, 0, 0], field.y[0, j, 0], max(ground, 0) + size * 0.25, size))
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
TOWERS = {
    "Butte": ((-0.2, 0.06, 0.5, 0.72, 8, 1.0), (0.17, -0.12, 0.42, 0.6, -14, 0.9), (0.24, 0.24, 0.34, 0.36, 22, 0.66), (-0.12, -0.32, 0.4, 0.28, 4, 0.5)),
    "Fin": ((-0.3, 0.02, 0.27, 0.8, 5, 0.74), (-0.03, -0.03, 0.3, 0.92, -4, 1.0), (0.2, 0.04, 0.22, 0.78, 6, 0.86), (0.36, -0.02, 0.16, 0.62, -9, 0.52)),
    "Wall": ((-0.32, 0.0, 0.32, 0.82, 4, 0.86), (-0.02, 0.05, 0.32, 0.9, -5, 1.0), (0.28, -0.04, 0.32, 0.8, 7, 0.72)),
    "Stack": ((-0.12, 0.05, 0.6, 0.8, 12, 1.0), (0.22, -0.1, 0.46, 0.62, -16, 0.74), (-0.1, -0.3, 0.4, 0.34, 6, 0.42)),
    "StackFlat": ((0.02, 0.02, 0.62, 0.66, 5, 0.84), (0.0, 0.0, 0.86, 0.88, -8, 1.0), (-0.22, -0.24, 0.42, 0.4, 20, 0.36)),
    "StackSplit": ((-0.24, 0.04, 0.4, 0.8, 7, 1.0), (0.24, -0.04, 0.38, 0.74, -9, 0.88), (0.02, 0.3, 0.5, 0.3, 14, 0.3)),
    "StackLean": ((-0.1, 0.0, 0.56, 0.74, -6, 1.0), (0.24, 0.12, 0.4, 0.5, 18, 0.5), (-0.26, -0.22, 0.36, 0.4, -12, 0.34)),
}  # fmt: skip


def rock(name, seed):
    """Two to four towers side by side with cracks between them, as in Sand Land's canyons and Monument Valley."""
    long, wide, high = ROCKS[name]
    foot = heap(ROCKS[name])
    x, y = long / 2 + foot * 1.9, wide / 2 + foot * 1.9
    field = Field((-x, -y, -4), (x, y, high * 1.08), max(ROCKS[name]) * FINE, seed)
    shape, apart = None, min(long, wide, high) * 0.03
    bend = (0.17, 0.05) if name == "StackLean" else (0.0, 0.0)
    for k, (x, y, a, b, turn, up) in enumerate(TOWERS[name]):
        lift = field.noise(high * 0.5) * high * 0.02  # no top is level
        lean = (0.13, -0.05)[k] if name == "StackFlat" and k < 2 else 0.07
        tower = field.tower(x * long, y * wide, a * long, b * wide, turn, up * high, lean, 3.5, bend) + lift
        if name == "StackFlat" and k == 1:  # its table is a hard layer, and what was softer under it is gone
            tower = np.maximum(tower, high * 0.8 - field.z)
        # A crack stays between two towers, and gets narrower toward the ground.
        gap = apart * np.clip(0.4 + field.z / high, 0.4, 1.2)
        shape = (
            tower
            if shape is None
            else np.maximum(np.minimum(shape, tower), gap - np.abs(shape - tower) * 0.7 - 4 * (field.z < high * 0.12))
        )
    # Behind the cracks is stone again.
    if name != "StackSplit":
        behind = [
            field.tower(x * long, y * wide, a * long, b * wide, turn, up * high * 0.93, 0.07, 3.5, bend)
            for k, (x, y, a, b, turn, up) in enumerate(TOWERS[name])
            if (name, k) != ("StackFlat", 1)
        ]
        shape = np.minimum(shape, ndimage.gaussian_filter(np.min(behind, 0), 1.5) + high * 0.035)
    return skin(name, field, weathered(field, shape, high, high * 0.017 + 0.6, foot))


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
    return skin("Arch", field, weathered(field, shape, high, 2.0, foot))


# The foot of a mech as a player builds it, 20 units long: a square sole and a narrower heel, each as how far its middle is ahead,
# half its length and half its width. Its sole has bars across, each this far ahead.
FOOT = ((2.4, 7.2, 6.9), (-7.2, 2.8, 5.3))
FOOT_BARS = (6.2, 2.4, -1.4, -7.4)


def outside_foot(x, y):
    """How far a place is outside of the foot, below 0 in it."""
    found = []
    for ahead, long, wide in FOOT:
        u, v = np.abs(x - ahead) - long + 1.2, np.abs(y) - wide + 1.2
        found.append(np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0) - 1.2)
    return np.minimum(*found)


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
            # Where the ground was soft it gave way without a rim.
            gone = min(1.0, max(0.0, 0.75 + 2.6 * noise.noise(Vector((x * 0.16 + 5, y * 0.16, 3)))))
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
    return made


def top(thing):
    """The parts of a rock that face up, a little above the rock itself: a mesh with a paler color, which mechs don't touch. Its
    edge is a soft line of its own, or it would run in a zigzag along the triangles."""
    ball = bmesh.new()
    ball.from_mesh(thing.data)
    bmesh.ops.remove_doubles(ball, verts=ball.verts, dist=1e-4)
    size = max(v.co.length for v in ball.verts)

    def facing():
        """How far each corner faces up, more or less than UP."""
        ball.normal_update()
        ups = {v: v.normal.z for v in ball.verts}
        for _ in range(2):
            ups = {v: ups[v] * 0.5 + 0.5 * sum(ups[e.other_vert(v)] for e in v.link_edges) / max(1, len(v.link_edges)) for v in ball.verts}
        return {v: up - UP + 0.09 * noise.noise(v.co * 14 / size) + 0.06 * noise.noise(v.co * 34 / size) for v, up in ups.items()}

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
    # A pale crumb here and there is only noise.
    small = [
        v for part in pieces(cut) if sum(f.calc_area() for f in {f for v in part for f in v.link_faces}) < (size * 0.12) ** 2 for v in part
    ]
    bmesh.ops.delete(cut, geom=small, context="VERTS")
    bmesh.ops.triangulate(cut, faces=cut.faces)
    return finished(f"{thing.name}Top", cut)


def rocks():
    return [rock(name, 3 + 4 * k) for k, name in enumerate(ROCKS) if name != "Arch"] + [arch(), track()]


def solids(name, frame, size):
    """The boxes of a rock, a little smaller than the rock, for the checks of the ways and the cover."""
    long, wide, high = (a * b for a, b in zip(ROCKS[name], size))
    box = lambda x, y, a, b, turned, low, up: {
        "shape": "Block",
        "size": [a * long * 0.9, b * wide * 0.9, (up - low) * high],
        "frame": frame @ move(x * long, y * wide, (low + up) / 2 * high) @ turn(turned),
    }
    if name != "Arch":
        return [box(x, y, a, b, turned, 0, up * 0.97) for x, y, a, b, turned, up in TOWERS[name]]
    return [box(-0.36, 0, 0.26, 0.9, 4, 0, 0.66), box(0.36, 0, 0.26, 0.86, -5, 0, 0.66), box(0, 0, 0.86, 0.8, 0, 0.66, 0.92)]
