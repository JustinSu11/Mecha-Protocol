"""The far backdrop of an arena: what a weak phone sees of it beyond the first 500 studs.

    python3 arena_far.py <land.npz> <wrecks.json> <folder of the pictures> <out folder>

At its lowest graphics levels Roblox draws nothing whose nearest point is farther away than 500 to 1,600 studs, neither ground nor
wrecks, and the arena is 16,000 wide. It measures to the box around a mesh. So each mesh here has a speck in two far corners: its
box holds the whole arena wherever the piece stands, the camera is always inside of it, and it is always drawn. wrecks.luau shows
them with a SpecialMesh, the only thing that gets this large.

There is one mesh for the ground, one for everything that always stands on it, two for the fallen giant (far_giant.py), one for the
wall around the arena and one for each wreck, so it moves with the wreck. They are the real things with few triangles, a little
below or inside of them, so nobody sees them where the real ones are drawn. The small things are missing here: a house that a mech
crushed would still stand in the backdrop. Their two pictures have no light in them: FarGroundColor is the ground from above in the
colors of arena_ground.luau, and FarWrecks holds photos of every piece from four sides and from above, and the color of the rocks.
The giant has a picture of its own.

land.npz is what arena_export.py takes, and wrecks.json has the arena's `fixed` pieces, as arena_places.py writes them. The list of
the meshes goes into it as `far`, and the meshes into far.npz in the out folder, where wreck_upload.py takes them from. The map is
drawn with x east, y north and z up, like the wrecks. The meshes come out in studs of the game, divided by their `scale`.

The other maps have colors, a landmark and trees of their own: arenas/far.py hands them over.
"""

import collections
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import arena_export as land
import far_giant
import inside
import rocks
import stadium
import wrecks
from draw import LIGHTS, PRINT, STONE
from wrecks import BORDER, GROW

SIZE = 2048
# How far the box around each mesh reaches from the middle of its piece. A wreck stands up to 5,100 studs from the middle of the
# arena and a camera up to 8,000 on its other side, and it can be turned any way.
STILL, MOVED = 8400, 13300
LOW, HIGH = -1200, 5500
# Roblox takes no mesh wider than this.
WIDEST = 2040
# The cells of Roblox's terrain along one side of the arena, and how many of its columns real_ground.luau measures at once.
CELLS, COLUMNS = 4000, 125
# So many triangles for the ground, for each boulder, for each rock to hide behind, and for each wreck by its name.
GROUND, BOULDER, ROCK = 12500, 70, 200
WRECK, OTHERS = {"FallenGiant": 11000, "PlateWall": 500, "PlateWall2": 500, "GiantHand": 800, "ScrapHeap": 500, "GiantLeg": 700}, 2600
WRECK.update(FallenPlate=300, FallenRib=300, **{f"LostMech{kind}": 400 for kind in range(1, 6)})
# A boulder that is stretched less than this is too small to see from far away, and so is the scrap beside the roads.
SEEN = 0.3
# What ends below this height is left out, in studs of the map.
LOWEST = 1.5
# A loose bit whose share is smaller than this is left out, unless it is the largest one.
LEAST = 8
# All trees of a map together get so many, and each at least so few.
TREES, TREE = 12000, 16
# The stands go up to here, right under the roof. Of the roof one sees only thin girders from far away.
STANDS = 377
# On so much of a real piece its backdrop may show, seen from all sides together.
SHOWS = 0.03
# How far the ground stays below the real one, and the pieces inside of the real ones, in studs of the game.
UNDER, INSIDE = 8, 2.5
# Notches narrower than twice this are full in the backdrop, in studs of the game. The crown of a tree is full of holes, and
# nothing would be left of it, so there they may be wider, and it shows a little between the leaves.
NOTCH, CROWN = 7, 40
# The ground has a pit under each lift, a little wider and deeper than its shaft. Otherwise the mech would come up through it.
PIT, PIT_DEEP = 380, 480
# How the kinds of ground look, in the order of KINDS in arena_ground.luau: its colors, a fifth darker, because its pictures
# (ground_textures.py) are that much darker than white. Checked on 2026-12-26 against Roblox pictures of the arena in the sun, next
# to the sand: dry grass, whose picture is Roblox's own, looks as bright as the sand there.
COLORS = [
    (106, 85, 58),  # sand
    (85, 73, 58),  # dark gravel (WIDE_LOOKS in arena_export.py)
    (77, 62, 48),  # road
    (111, 98, 78),  # salt
    (109, 66, 47),  # rock
    (99, 59, 43),
    (125, 86, 62),  # flat tops of rock
    (106, 88, 60),  # dry grass
    (102, 72, 47),  # crust
    (106, 77, 52),  # gravel
    (99, 74, 53),  # warm layers of rock, which only arena_ground.luau adds
    (86, 67, 44),  # shade
    (67, 50, 35),  # its darkest step
]
# The layers of rock from the bottom up: how thick each is in studs, and how much brighter than the rock's color.
LAYERS = ((140, 1), (34, 0.91), (230, 1), (22, 0.91), (200, 1), (34, 1.2), (24, 1))
# The crowd sits in the shade of the roof and of the deck above it, and the backdrop has no shadows.
CROWD, SHADE = ("crowd", "fans"), 0.32
# The boulders take their colors from squares in the empty corner of the ground's picture, one for each layer.
STONES, SQUARE = sorted({bright for _, bright in LAYERS}), 24
UP = Vector((0, 0, 1))
# What a mesh is made of, as wrecks.pieces gives it after its name and its paint.
SHAPE = ("places", "normals", "uvs", "triangles")
# The photos: the way out of the piece towards the camera, and what is right in the picture.
VIEWS = {
    "south": (Vector((0, -1, 0)), Vector((1, 0, 0))),
    "north": (Vector((0, 1, 0)), Vector((-1, 0, 0))),
    "west": (Vector((-1, 0, 0)), Vector((0, -1, 0))),
    "east": (Vector((1, 0, 0)), Vector((0, 1, 0))),
    "top": (UP, Vector((1, 0, 0))),
}


class Photo:
    """A photo of a piece straight from one side, without perspective."""

    def __init__(self, view, low, high):
        self.out, self.right = VIEWS[view]
        self.up = self.out.cross(self.right)
        ends = [[axis.dot(Vector(p)) for p in (low, high)] for axis in (self.right, self.up)]
        (self.left, right), (self.foot, top) = (sorted(e) for e in ends)
        self.wide, self.high = right - self.left, top - self.foot
        # Everything is seen from far away, but the tops only from the air.
        self.sharp = 0.35 if view == "top" else 1.0
        self.at = self.pixels = None

    def uv(self, p):
        s, t = (self.right.dot(p) - self.left) / self.wide, (self.up.dot(p) - self.foot) / self.high
        (x, y), (w, h) = self.at, self.pixels
        # Half a pixel inside, so no color of the photo beside it gets in.
        s, t = (min(max(c, 0.5 / n), 1 - 0.5 / n) for c, n in ((s, w), (t, h)))
        return ((x + s * w) / SIZE, 1 - (y + (1 - t) * h) / SIZE)

    def sees(self, p, tree):
        """Whether nothing of the piece stands in front of this place, which lies a little inside of it."""
        hit = tree.ray_cast(p + self.out * 4000, -self.out)[0]
        return hit is not None and (hit - p).dot(self.out) < 8


def arrange(photos):
    """Puts the photos on the picture as large as they all fit, the highest first, each where it ends lowest."""
    for sharp in np.arange(2.0, 0.2, -0.02):
        ends = [0] * (SIZE // 4)  # how far down the picture is full, for each strip of 4 pixels
        for photo in sorted(photos, key=lambda p: -p.high * p.sharp):
            photo.pixels = [max(4, round(v * photo.sharp * sharp)) for v in (photo.wide, photo.high)]
            wide, high = (math.ceil((v + 4) / 4) for v in photo.pixels)
            if wide > len(ends):
                break
            top, first = min((max(ends[k : k + wide]), k) for k in range(len(ends) - wide + 1))
            ends[first : first + wide] = [top + high] * wide
            photo.at = (first * 4 + 2, top * 4 + 2)
        else:
            if max(ends) * 4 <= SIZE:
                return round(float(sharp), 2)
    raise ValueError("The photos don't fit on the picture")


class Far:
    """One mesh of the backdrop, in studs of the game with Roblox's axes."""

    def __init__(self, name, picture, reach):
        self.name, self.picture, self.reach = name, picture, reach
        self.places, self.normals, self.uvs, self.triangles = [], [], [], []

    def add(self, corners, normals, uvs):
        """A triangle, in studs of the game with the axes of the map."""
        at = len(self.places)
        self.places += [wrecks.flat(p) for p in corners]
        self.normals += [wrecks.flat(n) for n in normals]
        self.uvs += uvs
        self.triangles.append([at, at + 1, at + 2])

    def keep(self, count):
        """Takes back all but the first `count` triangles."""
        for listed, each in ((self.places, 3), (self.normals, 3), (self.uvs, 3), (self.triangles, 1)):
            del listed[count * each :]

    def finish(self):
        """What wreck_upload.py packs: the name, the places and so on. The box around it gets its two specks here."""
        scale = math.ceil(2 * (self.reach + 4) / WIDEST)
        for x, y in ((-self.reach, LOW), (self.reach, HIGH)):
            speck = [Vector((x, -x, y)), Vector((x + 4, -x, y)), Vector((x, 4 - x, y))]
            self.add(speck, [UP] * 3, [self.uvs[0]] * 3)
        places = np.array(self.places)
        middle = (places.min(0) + places.max(0)) / 2
        about = {"name": self.name, "picture": self.picture, "scale": scale, "middle": [round(float(v), 2) for v in middle]}
        return about, (self.name, None, places / scale, self.normals, self.uvs, self.triangles)


# ---- the pieces with few triangles


# What lies flat on the ground.
LEFT_OUT = ("stain", *BORDER, "print", "worn", "deep", "oil", "soak")


def loaded(wreck):
    """All triangles of a piece as one: the places of its corners and the three corners of each. Pavement and rails are too low to
    be seen from far away, and would take most of the triangles."""
    places, list_ = [], []
    for paint, things in wreck.objects().items():
        for thing in things if paint not in LEFT_OUT else ():
            p, _, _, three = wrecks.triangles(thing)
            three = [t for t in three if max(p[i][1] for i in t) > LOWEST]
            list_ += [[len(places) + i for i in t] for t in three]
            places += [(x, -z, y) for x, y, z in p]
    return places, list_


def with_stain(wreck, places, list_):
    """Adds the stained ground around a wreck, a little below the real ground, so it only shows where that isn't drawn."""
    places, list_ = list(places), list(list_)
    for thing in wreck.objects().get("stain", ()):
        more, three = joined(thing)
        list_ += [tuple(len(places) + i for i in t) for t in three]
        places += [Vector((x, y, z - UNDER / GROW * 0.7)) for x, y, z in more]
    return places, list_


def joined(thing):
    """The same of one object."""
    places, _, _, list_ = wrecks.triangles(thing)
    return [(x, -z, y) for x, y, z in places], list_


def upright(corners):
    """The way out of a triangle. Rocks get flat faces, because smooth ones look like clay."""
    return (corners[1] - corners[0]).cross(corners[2] - corners[0]).normalized()


def kept(places, list_, how, make):
    """The mesh that `make` makes of a piece in the way of `how`. The backdrops of all arenas share the wrecks and rocks, and this
    takes minutes for each, so the results are kept."""
    places, list_ = np.array([tuple(p) for p in places]), np.array(list_)
    key = hashlib.sha1(places.round(3).tobytes() + list_.tobytes() + repr(how).encode()).hexdigest()
    path = os.path.join(tempfile.gettempdir(), "arena-far", key + ".npz")
    if not os.path.exists(path):
        few = make(places, list_)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.savez(path, places=few[0], faces=few[1])
    done = np.load(path)
    return [Vector(p) for p in done["places"].tolist()], [tuple(t) for t in done["faces"].tolist()]


def hidden(places, list_, most, deep=INSIDE, notch=NOTCH):
    """A mesh of up to `most` triangles that the real piece hides from every side, `deep` studs of the game inside."""

    def make(places, list_):
        room = inside.Room(places, list_, notch / GROW)
        under = deep / GROW + room.fine * 0.3
        skin, faces = room.skin(under * 1.3, 3)
        return inside.pressed(room, *fewer(skin, faces, most * 0.75), under, most)

    return kept(places, list_, (most, deep, notch), make)


def fewer(places, list_, most):
    """A mesh of about `most` triangles with the same outline. Each loose bit gets its share of them by its surface, or Blender
    spends nearly all on one and leaves single triangles of the others hanging in the air."""
    places, corners = np.array([tuple(p) for p in places]), np.array(list_)
    _, first, same = np.unique(np.round(places, 2), axis=0, return_index=True, return_inverse=True)
    places, corners = places[first], same.ravel()[corners]
    a, b, c = corners.T
    corners = corners[(a != b) & (b != c) & (c != a)]
    ends = corners[:, [0, 1, 2]].ravel(), corners[:, [1, 2, 0]].ravel()
    _, bits = connected_components(coo_matrix((np.ones(corners.size), ends), (len(places), len(places))), directed=False)
    bits = bits[corners[:, 0]]
    a, b, c = (places[corners[:, k]] for k in range(3))
    areas = np.bincount(bits, np.linalg.norm(np.cross(b - a, c - a), axis=1))
    result, kept = [], []
    for bit in np.flatnonzero(areas):
        mine, few = corners[bits == bit], round(most * areas[bit] / areas.sum())
        if few < LEAST and bit != areas.argmax():
            continue
        used, mine = np.unique(mine, return_inverse=True)
        some, threes = cut(places[used].tolist(), mine.reshape(-1, 3).tolist(), max(few, LEAST))
        kept += [tuple(i + len(result) for i in three) for three in threes]
        result += some
    return result, kept


def cut(places, list_, most):
    """One bit with about `most` triangles."""
    # Blender stops early where an edge can't go, and gets further when it starts again.
    for _ in range(4):
        if len(list_) <= most * 1.1:
            break
        mesh = bpy.data.meshes.new("Far")
        mesh.from_pydata(places, [], list_)
        thing = bpy.data.objects.new("Far", mesh)
        bpy.context.scene.collection.objects.link(thing)
        less = thing.modifiers.new("Fewer", "DECIMATE")
        less.ratio, less.use_collapse_triangulate = most / len(list_), True
        bpy.context.view_layer.update()
        done = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        done.calc_loop_triangles()
        places = [v.co.copy() for v in done.vertices]
        list_ = [tuple(t.vertices) for t in done.loop_triangles]
        bpy.data.objects.remove(thing)
    return [Vector(p) for p in places], list_


def smooth(places, list_):
    """The way out of a mesh at each of its corners."""
    normals = [Vector() for _ in places]
    for three in list_:
        a, b, c = (places[i] for i in three)
        for i in three:
            normals[i] += (b - a).cross(c - a)
    return [n.normalized() for n in normals]


def shown(far, photos, places, list_, tree, frame):
    """Puts a piece into a mesh. Each triangle takes its picture from the photo that sees it best."""
    turned = frame.to_3x3().normalized()
    for three in list_:
        corners = [places[i] for i in three]
        normal = (corners[1] - corners[0]).cross(corners[2] - corners[0])
        if normal.length < 1e-6:
            continue
        normal.normalize()
        middle = sum(corners, Vector()) / 3
        best = max(photos, key=lambda q: normal.dot(q.out) - (0 if q.sees(middle, tree) else 0.6))
        far.add([frame @ p * GROW for p in corners], [turned @ normal] * 3, [best.uv(p) for p in corners])


# ---- the wall around the arena


def relief(tree, columns, rows):
    """The side of the stands that looks at the arena, as a sheet of `columns` by `rows` behind all of it."""
    half = stadium.hw(0)
    fine = 4
    across, up = columns * fine, rows * fine
    depth = np.full((up, across), np.nan)
    for i in range(across):
        for k in range(up):
            spot = Vector((-half + (i + 0.5) / across * 2 * half, -99, (k + 0.5) / up * STANDS))
            hit = tree.ray_cast(spot, Vector((0, 1, 0)))[0]
            depth[k, i] = hit.y if hit else np.nan
    sheet = []
    for k in range(rows + 1):
        for i in range(columns + 1):
            near = slice(max(0, k * fine - fine // 2), k * fine + fine // 2), slice(max(0, i * fine - fine // 2), i * fine + fine // 2)
            y = float(np.nanpercentile(depth[near], 97)) + INSIDE / GROW
            # A little wider than it is, or the sky shows between two pieces.
            x = (i / columns * 2 - 1) * (stadium.RADIUS + y) * stadium.HALF * 1.004
            # Its foot is in the ground, which lies a little lower in the backdrop.
            sheet.append(Vector((x, y, k / rows * STANDS if k else -20)))
    wide = columns + 1
    squares = [(k * wide + i, k * wide + i + 1, (k + 1) * wide + i + 1, (k + 1) * wide + i) for k in range(rows) for i in range(columns)]
    return sheet, [t for a, b, c, d in squares for t in ((a, b, c), (a, c, d))]


def crates(fronts):
    """What hangs in front of the stands, as boxes: a front and sides that go back to a depth."""
    places, list_ = [], []
    for corners, back in fronts:
        first = len(places)
        corners = [Vector((x, y + INSIDE / GROW, z)) for x, y, z in corners]
        places += corners + [Vector((p.x, back, p.z)) for p in corners]
        faces = [(0, 1, 2, 3)] + [((i + 1) % 4, i, i + 4, (i + 1) % 4 + 4) for i in range(4)]
        list_ += [tuple(first + i for i in t) for a, b, c, d in faces for t in ((a, b, c), (a, c, d))]
    return places, list_


# ---- the ground


def heights(source):
    """The height at each corner of a cell in studs of the game, as arena_export.py writes the middles of the cells."""
    side = source["h"].shape[0]
    axis = np.arange(side) * land.CELL - land.RADIUS
    inward = np.maximum(land.RADIUS - np.hypot(axis[None, :], axis[:, None]), 0)
    return np.minimum(land.grown(source["h"].astype(np.float64)), land.EDGE_TOP + land.EDGE_RISE * inward * GROW)


def real(source, high):
    """How high the ground goes without a gap where Roblox builds it, for each cell of its terrain from west to east and from north
    to south, in studs of the game. arena_ground.luau carves ledges and gaps into the cliffs, so it runs here, which takes 20
    minutes shared by all cores. The result is kept."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "land.npz")
        np.savez(path, **source)
        land.main(path, folder)
        os.remove(path)
        here = os.path.dirname(os.path.abspath(__file__))
        scripts = [os.path.join(here, f"{name}_ground.luau") for name in ("arena", "real")]
        key = hashlib.sha1()
        for name in scripts + sorted(os.path.join(folder, name) for name in os.listdir(folder)):
            with open(name, "rb") as file:
                key.update(file.read())
        kept = os.path.join(tempfile.gettempdir(), "arena-far", f"real-{key.hexdigest()}.npy")
        if not os.path.exists(kept):
            print("measuring the ground as Roblox builds it, about 20 minutes shared by all cores", flush=True)
            parts = [os.path.join(folder, f"{first}.bin") for first in range(0, COLUMNS, 5)]
            run = lambda k: subprocess.run(
                ["lune", "run", scripts[1], folder, parts[k], str(k * 5), "5"], check=True, stdout=subprocess.DEVNULL
            )
            with ThreadPoolExecutor(os.cpu_count()) as pool:
                list(pool.map(run, range(len(parts))))
            os.makedirs(os.path.dirname(kept), exist_ok=True)
            np.save(kept, np.concatenate([np.fromfile(part, np.float32) for part in parts]).reshape(CELLS, CELLS))
    lowest = np.load(kept)
    # Around the arena there is only the height map.
    middle = (np.arange(CELLS) + 0.5) * high.shape[0] / CELLS - 0.5
    rows, columns = np.meshgrid(middle[::-1], middle)
    around = ndimage.map_coordinates(high, [rows, columns], order=1, mode="nearest", output=np.float32)
    return np.where(lowest > 1e8, around, lowest)


def ground(lowest):
    """The ground with few triangles, nowhere above or in front of the real one, which `real` gives."""
    cell = 2 * land.RADIUS * GROW / CELLS
    every = 10
    # Corners in the middle of what they stand for, and as low as the lowest place around them.
    side = CELLS // every + 1
    axis = np.arange(side) * every * cell - land.RADIUS * GROW
    at_ = np.clip(np.arange(side) * every, 0, CELLS - 1)
    coarse = ndimage.minimum_filter(lowest, 5)[at_][:, at_]
    away = np.hypot(axis[None, :], axis[:, None])
    inside = away < land.RADIUS * GROW + 2.5 * every * cell
    places = [(axis[i], -axis[k], coarse[i, k]) for i in range(side) for k in range(side)]
    at = lambda i, k: i * side + k
    squares = [(i, k) for i in range(side - 1) for k in range(side - 1) if inside[i, k] and inside[i + 1, k + 1]]
    list_ = [t for i, k in squares for t in ((at(i, k), at(i + 1, k + 1), at(i + 1, k)), (at(i, k), at(i, k + 1), at(i + 1, k + 1)))]
    places, list_ = fewer(places, list_, GROUND)
    # Wherever it is higher than the real ground, the corners there go down until it isn't, the nearest ones the most.
    for _ in range(40):
        lower = {}
        for three in list_:
            over, shares = above([places[i] for i in three], lowest, cell)
            if over + UNDER > 0.5:
                for corner, share in zip(three, shares):
                    lower[corner] = max(lower.get(corner, 0), (over + UNDER) * share / (shares @ shares))
        if not lower:
            return places, list_
        for corner, by in lower.items():
            places[corner].z -= by
    raise ValueError("The ground of the backdrop doesn't get below the real one")


def above(corners, lowest, cell):
    """How far a triangle comes above the real ground at the most, and how near that place is to each of its corners."""
    x, y, z = np.array(corners).T
    x, y = (x + land.RADIUS * GROW) / cell - 0.5, (land.RADIUS * GROW - y) / cell - 0.5
    (x0, x1), (y0, y1) = ((max(math.ceil(v.min()), 0), min(math.floor(v.max()), CELLS - 1) + 1) for v in (x, y))
    size = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
    if x0 >= x1 or y0 >= y1 or abs(size) < 1e-9:
        return -math.inf, None
    a, b = np.arange(x0, x1)[:, None] - x[0], np.arange(y0, y1)[None] - y[0]
    s = (a * (y[2] - y[0]) - b * (x[2] - x[0])) / size
    t = (b * (x[1] - x[0]) - a * (y[1] - y[0])) / size
    over = z[0] + s * (z[1] - z[0]) + t * (z[2] - z[0]) - lowest[x0:x1, y0:y1]
    over[(s < 0) | (t < 0) | (s + t > 1)] = -math.inf
    worst = np.unravel_index(over.argmax(), over.shape)
    return float(over[worst]), np.array([1 - s[worst] - t[worst], s[worst], t[worst]])


def outside(corners, square):
    """What is left of a triangle outside of a square, as (the corners of a piece, which side of the square it lies at)."""
    pieces = []
    for side, (axis, end, way) in enumerate(square):
        within = []
        out = []
        for a, b in zip(corners, corners[1:] + corners[:1]):
            far, next_ = ((p[axis] - end) * way for p in (a, b))
            (out if far > 0 else within).append(a)
            if far * next_ < 0:
                cut = a.lerp(b, far / (far - next_))
                cut[axis] = end
                out.append(cut)
                within.append(cut)
        if len(out) > 2:
            pieces.append((out, side))
        corners = within
        if len(corners) < 3:
            return pieces, []
    return pieces, corners


def pits(places, list_, pads, high):
    """The ground with a pit under each lift. Its walls look like the ground around it, so nobody notices it from far away."""
    corners = [[places[i] for i in three] for three in list_]
    for x, y in pads:
        square = [(axis, middle + way * PIT / 2, way) for axis, middle in ((0, x), (1, y)) for way in (-1, 1)]
        bottom = height_at(high, x, y) - PIT_DEEP
        kept = []
        for three in corners:
            if any(min(way * p[axis] for p in three) >= way * end for axis, end, way in square):
                kept.append(three)
                continue
            pieces, middle = outside(three, square)
            for piece, _ in pieces:
                kept += [[piece[0], piece[k], piece[k + 1]] for k in range(1, len(piece) - 1)]
            if not middle:
                continue
            floor = [Vector((p.x, p.y, bottom)) for p in middle]
            kept += [[floor[0], floor[k], floor[k + 1]] for k in range(1, len(floor) - 1)]
            for i, (a, b) in enumerate(zip(middle, middle[1:] + middle[:1])):
                if any(a[axis] == end and b[axis] == end for axis, end, _ in square):
                    c, d = floor[i], floor[(i + 1) % len(floor)]
                    kept += [[a, d, c], [a, b, d]]
        corners = kept
    numbers = {}
    list_ = [tuple(numbers.setdefault(tuple(p), len(numbers)) for p in three) for three in corners]
    return [Vector(p) for p in numbers], [three for three in list_ if len(set(three)) == 3]


def height_at(high, x, y):
    """The height of the ground at a place of the game."""
    cell = land.CELL * GROW
    i, k = ((v + land.RADIUS * GROW) / cell for v in (x, y))
    return float(ndimage.map_coordinates(high, [[k], [i]], order=1, mode="nearest")[0])


def layered(heights):
    """How bright rock is at these heights in studs of the game."""
    ends = np.cumsum([thick for thick, _ in LAYERS])
    return np.array([bright for _, bright in LAYERS])[np.searchsorted(ends, np.mod(heights, ends[-1]), side="right")]


def stone(bright, color):
    return tuple(int(v) for v in np.clip(np.array(color) * bright, 0, 255))


def shades(colors):
    """The colors of a rock's layers, from dark to bright, and that of its top."""
    return [stone(bright, colors[4]) for bright in STONES] + [stone(1, colors[6]) if len(colors) > 6 else stone(1.15, colors[4])]


def shade_at(height, normal):
    """Which of them a triangle of a rock has."""
    return len(STONES) if normal.z > rocks.UP else STONES.index(layered(height))


def ground_picture(source, colors):
    """The ground from above, a little darker on slopes and in hollows, as the real one looks from far away."""
    middles = land.middles(source["h"])
    second = land.middles(source["second"].astype(float)) >= 0.5 if "second" in source else None
    slope = land.middles(source["slope"])
    earth = source["earth"][:-1, :-1] if "earth" in source else None
    lifts = np.c_[source["pads"], source["faces"]] if "faces" in source else ()
    more = {name: source[name] for name in ("shore", "blown", "yards") if name in source}
    more["meadow"] = "meadow" in source
    kind = land.paint(middles, slope, source["roads"], second, earth=earth, lifts=lifts, **more)
    if len(colors) > 6:
        kind[(kind == 4) & (slope < 9)] = 6
    color = np.array(colors, np.float32)[kind]
    spots = land.noise(kind.shape, 90, 21) * 0.05 + land.noise(kind.shape, 18, 22) * 0.05
    hollow = np.clip((ndimage.gaussian_filter(middles, 14) - middles) / 60, -0.12, 0.22)
    # A cell of a cliff covers several layers.
    side, steps = kind.shape[0], (-0.33, 0, 0.33)
    rows, columns = np.mgrid[0:side, 0:side].astype(np.float32)
    grown = land.grown(middles)
    layers = sum(layered(ndimage.map_coordinates(grown, [rows + a, columns + b], order=1, mode="nearest")) for a in steps for b in steps)
    color = np.clip(color * (1 + spots - hollow)[..., None] * np.where(kind == 4, layers / 9, 1)[..., None], 0, 255)
    # Row by row from the south, but a picture starts in the north.
    picture = Image.fromarray(color[::-1].astype(np.uint8)).resize((SIZE, SIZE), Image.LANCZOS)
    for index, color in enumerate(shades(colors)):
        picture.paste(color, (index * SQUARE, 0, (index + 1) * SQUARE, SQUARE))
    return picture


def ground_uv(p):
    wide = 2 * land.RADIUS * GROW
    return (min(max(p[0] / wide + 0.5, 0), 1), min(max(p[1] / wide + 0.5, 0), 1))


# ---- the photos


def tint_of(code):
    """A color such as #B4AD9C as Blender counts it."""
    linear = lambda c: c / 12.92 if c < 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return [linear(int(code[i : i + 2], 16) / 255) for i in (1, 3, 5)]


# The spilled oil of wrecks.luau.
OIL = (84, 44, 14)


def plain_colors(wreck, cut):
    """The paints that have a material of Roblox's instead of the sheet. The ground's pictures make it a fifth darker."""
    darker = lambda code: "#" + "".join(f"{int(int(code[i : i + 2], 16) * 0.79):02x}" for i in (1, 3, 5))
    brighter = lambda bright: "#" + "".join(f"{min(int(int(cut[i : i + 2], 16) * bright), 255):02x}" for i in (1, 3, 5))
    ground = getattr(wreck, "ground", None)
    own = darker(ground["color"]) if ground else cut
    return {
        "stone": cut,
        "stone_top": brighter(1.14),
        "stone_low": brighter(0.82),
        "sand": "#%02x%02x%02x" % COLORS[0],
        "stain": own,
        **dict.fromkeys(BORDER, own),
        "clod": own,
        # The bottom of a footprint, and the eye that still burns.
        "print": "#352c27",
        "worn": own,
        "oil": own,
        # As `ground` in wrecks.luau mixes it.
        "soak": "#" + "".join(f"{int(int(own[i : i + 2], 16) * 0.6 + oil * 0.79 * 0.4):02x}" for i, oil in zip((1, 3, 5), OIL)),
        "deep": "#1e1916",
        "lamp": "#ffa03c",
        # The middle of the colors of the crowd's sections.
        **dict.fromkeys(CROWD, "#908a83"),
        **LIGHTS,
        # One mesh stands on all sides of the arena, so it can't have the colors of the sectors.
        "tier": LIGHTS["light"],
        "flag": "#a8703c",
        "pale": darker(PRINT),
    }


def material(paint, sheets, plain):
    """The colors of the wrecks' sheet without any light, only darker in corners. A tree has a color instead of a paint, and so
    has what is in `plain`."""
    made = bpy.data.materials.new(paint)
    made.use_nodes = True
    tree = made.node_tree
    tree.nodes.clear()
    node, link = tree.nodes.new, tree.links.new
    picture = node("ShaderNodeTexImage")
    if paint.startswith("#") or (paint in plain and paint not in CROWD):
        color = node("ShaderNodeRGB").outputs[0]
        color.default_value = [*tint_of(plain.get(paint, paint)), 1]
    elif paint == "screen":
        picture.image = bpy.data.images.load(os.path.join(sheets, "screen1.png"), check_existing=True)
        color = picture.outputs["Color"]
    else:
        sheet = "crowd" if paint in CROWD else "cars_color" if paint.startswith("auto_") else "wreck_color"
        picture.image = bpy.data.images.load(os.path.join(sheets, f"{sheet}.png"), check_existing=True)
        # Its alpha says where there is paint.
        picture.image.alpha_mode = "CHANNEL_PACKED"
        tint = node("ShaderNodeMix")
        tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
        tint.inputs[7].default_value = [*tint_of(plain.get(paint) or wrecks.PAINT[paint]), 1]
        link(picture.outputs["Alpha"], tint.inputs[0])
        link(picture.outputs["Color"], tint.inputs[6])
        color = tint.outputs[2]
    corners, dark = node("ShaderNodeAmbientOcclusion"), node("ShaderNodeMix")
    corners.inputs["Distance"].default_value, corners.samples = 14, 8
    dark.data_type, dark.blend_type = "RGBA", "MULTIPLY"
    dark.inputs[0].default_value = 0.7
    link(color, dark.inputs[6])
    link(corners.outputs["Color"], dark.inputs[7])
    light, see, side, both, end = (
        node(f"ShaderNode{k}") for k in ("Emission", "BsdfTransparent", "NewGeometry", "MixShader", "OutputMaterial")
    )
    link(dark.outputs[2], light.inputs[0])
    light.inputs[1].default_value = SHADE if paint in CROWD else 1
    link(light.outputs[0], both.inputs[1])
    link(see.outputs[0], both.inputs[2])
    link(side.outputs["Backfacing"], both.inputs[0])
    link(both.outputs[0], end.inputs["Surface"])
    return made


def take(name, photos, sheets, out):
    """Renders the photos of the piece that stands in the scene, and spreads the colors at its edges into what is empty."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = 16, False, 1
    scene.cycles.transparent_max_bounces = 16
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.color_mode = "RGBA"
    camera = bpy.data.cameras.new("Camera")
    camera.type, camera.clip_end = "ORTHO", 9000
    eye = bpy.data.objects.new("Camera", camera)
    scene.collection.objects.link(eye)
    scene.camera = eye
    pictures = []
    for index, photo in enumerate(photos):
        middle = photo.right * (photo.left + photo.wide / 2) + photo.up * (photo.foot + photo.high / 2) + photo.out * 4000
        eye.matrix_world = Matrix.Translation(middle) @ Matrix((photo.right, photo.up, photo.out)).transposed().to_4x4()
        camera.ortho_scale = max(photo.wide, photo.high)
        scene.render.resolution_x, scene.render.resolution_y = photo.pixels
        scene.render.filepath = os.path.join(out, f"photo_{name}_{index}.png")
        bpy.ops.render.render(write_still=True)
        taken = np.asarray(Image.open(scene.render.filepath).convert("RGBA"))
        os.remove(scene.render.filepath)
        pictures.append(np.pad(taken, ((2, 2), (2, 2), (0, 0))))
    return [spread(p) for p in pictures]


def spread(picture):
    empty = picture[..., 3] < 150
    nearest = ndimage.distance_transform_edt(empty, return_distances=False, return_indices=True)
    return picture[tuple(nearest)][..., :3]


# ---- all of it


def hides(wreck, places, list_, few):
    """Whether the real piece hides `few`."""
    over = inside.shows(*(np.array([tuple(p) for p in m[0]])[np.array(m[1])] for m in ((places, list_), few)))
    print(f"{wreck.name}: the backdrop shows on {over:.1%} of the real one", flush=True)
    return over <= SHOWS


def build(source, fixed, sheets, out, colors=COLORS, landmark=None, trees=None, cut=STONE):
    """Every mesh of the backdrop as (what wrecks.luau has to know, the mesh), and its two pictures into the folder `out`.

    `colors` are those of the ground. `landmark` makes the one that stands in the place of the giant, and `trees` has what makes
    each tree, by its name and the number of its tint. `cut` is the color of the stone in the quarries.
    """
    os.makedirs(out, exist_ok=True)
    trees = trees or {}
    high = heights(source)
    result = []
    album = Image.new("RGB", (SIZE, SIZE), "#5a4a3c")
    fronts = stadium.fronts()
    always = [make for name, make in wrecks.FIXED.items() if name[:4] != "road" and not (landmark and name == "fallen_giant")]
    if landmark:
        always.append(landmark)
    kinds = [
        ("module", wrecks.MODULES),
        ("fixed", dict(enumerate(always))),
        ("tree", trees),
        ("edge", {**stadium.KINDS, "pylon": stadium.pylon}),
    ]
    count = collections.Counter(place["piece"] for place in fixed)
    # All that stands still goes into one mesh. Where there is much of it, each piece gets less, in steps of a tenth, so that maps
    # can share what they have in common.
    wanted = sum(WRECK.get(name, 0) * number for name, number in count.items() if name != "FallenGiant")
    wanted += WRECK["FallenGiant"] if landmark else 0
    share = 10 * wrecks.MOST // wanted / 10
    if landmark:
        share = min(share, 1)
    groves = sum("tint" in place and not place["piece"].startswith(("Stadium", "LiftBank")) for place in fixed)
    pieces = {}
    for group, makes in kinds:
        for key, make in makes.items():
            bpy.ops.wm.read_factory_settings(use_empty=True)
            wreck = wrecks.whole(make())
            places, list_ = loaded(wreck)
            tree = BVHTree.FromPolygons(places, list_)
            box = np.min(places, 0), np.max(places, 0)
            if group == "edge":
                few = crates(fronts[key]) if key in fronts else relief(tree, 4, 13)
                photos = [Photo("south", np.min(few[0], 0), np.max(few[0], 0))]
            elif wreck.name == "FallenGiant":
                # Its photos are only in the album so that every other piece keeps its place there: those meshes are uploaded.
                box[0][2] = max(box[0][2], 0)
                photos = [Photo(view, *box) for view in VIEWS]
                most = far_giant.MESHES * (wrecks.MOST - 2)
                with open(far_giant.__file__) as file:
                    few = kept(places, list_, (most, file.read()), lambda *all_: far_giant.shape(*all_, most))
                if not hides(wreck, places, list_, few):
                    raise ValueError("The giant doesn't hide its backdrop")
            else:
                box[0][2] = max(box[0][2], 0)
                photos = [Photo(view, *box) for view in VIEWS]
                most = WRECK["FallenGiant"] if make is landmark else WRECK.get(wreck.name, OTHERS)
                if group == "fixed":
                    most = int(most * share)
                if group == "tree":
                    most = max(TREE, TREES // groves)
                for deep in (0.6,) if group == "tree" else (INSIDE, INSIDE * 2, INSIDE * 3):
                    few = hidden(places, list_, most, deep, CROWN if group == "tree" else NOTCH)
                    # Nobody sees what is under the ground.
                    few = few[0], [three for three in few[1] if max(few[0][i].z for i in three) > 0]
                    if hides(wreck, places, list_, few):
                        break
                else:
                    # A tree shows a little between its leaves.
                    if group != "tree":
                        raise ValueError(f"{wreck.name} doesn't hide its backdrop")
            few = with_stain(wreck, *few)
            pieces[wreck.name if group in ("module", "fixed") else key] = (group, make, photos, few, tree)
            print(f"{wreck.name}: {len(list_)} triangles, {len(few[1])} in the backdrop", flush=True)
    # The brightness of the rock's layers side by side, as one more photo.
    layers = len(STONES) + 1
    strip = Photo("south", (0, 0, 0), (layers * 8, 0, 8))
    sharp = arrange([strip, *(photo for piece in pieces.values() for photo in piece[2])])
    print(f"photos with {sharp} pixels for each stud of the map")
    for name, (group, make, photos, few, _) in pieces.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        looks, wreck = {}, wrecks.whole(make())
        plain, objects = plain_colors(wreck, cut), wreck.objects()
        for paint, things in objects.items():
            looks[paint] = material(paint, sheets, plain)
            for thing in things:
                thing.data.materials.clear()
                thing.data.materials.append(looks[paint])
        for photo, picture in zip(photos, take(name, photos, sheets, out)):
            album.paste(Image.fromarray(picture), (photo.at[0] - 2, photo.at[1] - 2))
        if name == "FallenGiant":
            giant = np.array([tuple(p) for p in few[0]]), np.array(few[1])
            real_one = [thing for paint, things in objects.items() if paint not in LEFT_OUT for thing in things]
            spots = far_giant.painted(*giant, real_one, os.path.join(out, "far_giant.png"))
    (x, y), (wide, tall) = strip.at, strip.pixels
    for k, color in enumerate(shades(colors)):
        left, right = (x + wide * i // layers for i in (k, k + 1))
        album.paste(color, (left - 2 * (k == 0), y - 2, right + 2 * (k == layers - 1), y + tall + 2))
    album.save(os.path.join(out, "far_wrecks.png"))
    ground_picture(source, colors).save(os.path.join(out, "far_ground.png"))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    cliffs = {}
    for thing in rocks.rocks():
        places, list_ = joined(thing)
        if thing.name != "Track":  # a rut in the ground
            cliffs[thing.name] = hidden(places, list_, ROCK)
    for name, (group, make, photos, few, tree) in pieces.items():
        if group == "module":
            far = Far(f"Far{name}", "FarWrecks", MOVED)
            shown(far, photos, *few, tree, Matrix())
            for kind, frame, size in make().rocks:
                if kind == "Track":
                    continue
                places, list_ = cliffs[kind]
                places = [frame @ Vector(a * b for a, b in zip(p, size)) * GROW for p in places]
                # The backdrop shows no shadow between them, so each is a little brighter or darker than the next.
                first = frame.translation.x * GROW
                for three in list_:
                    corners = [places[i] for i in three]
                    layer = shade_at(first + sum(p.z for p in corners) / 3, upright(corners))
                    far.add(corners, [upright(corners)] * 3, [strip.uv(Vector((layer * 8 + 4, 0, 4)))] * 3)
            result.append(far.finish())

    earth = Far("FarGround", "FarGroundColor", STILL)
    places, list_ = ground(real(source, high))
    print(f"{len(list_)} triangles of ground")
    places, list_ = pits(places, list_, source["pads"] * GROW, high)
    normals = smooth(places, list_)
    for i, p in enumerate(places):
        if any(max(abs(p.x - x), abs(p.y - y)) < PIT / 2 + 0.1 for x, y in source["pads"] * GROW):
            normals[i] = UP
    for three in list_:
        earth.add([places[i] for i in three], [normals[i] for i in three], [ground_uv(places[i]) for i in three])

    still, wood = Far("FarLandmarks", "FarWrecks", STILL), Far("FarTrees", "FarWrecks", STILL)
    # A map with many boulders has less for each.
    lying = sum(1 for place in fixed if place["piece"].startswith("Boulder") and place.get("scale", [1])[0] >= SEEN)
    most = min(BOULDER, (wrecks.MOST - len(earth.triangles)) // max(1, lying))
    boulders, left_out = {}, 0
    for thing in wrecks.boulders():
        places, list_ = joined(thing)
        # Each lies on the ground as Roblox has it, which is a few studs off here.
        few = hidden(places, list_, most, 7.5)
        boulders[thing.name] = [p * GROW for p in few[0]], few[1]
    # The largest trees come first, and those that the mesh has no room for are left out.
    for place in sorted(fixed, key=lambda place: -place.get("scale", [1])[0] if "tint" in place else -math.inf):
        x, y, z, *turn = place["at"]
        m = np.array(turn).reshape(3, 3)
        # From Roblox's axes back to those of the map.
        axes = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
        frame = Matrix.Translation((x, -z, y)) @ (axes @ Matrix(m.tolist()) @ axes.transposed()).to_4x4()
        if place["piece"] in boulders:
            places, list_ = boulders[place["piece"]]
            size = place.get("scale", [1, 1, 1])
            if size[0] < SEEN:
                continue
            places = [Vector((p.x * size[0], p.y * size[2], p.z * size[1])) for p in places]
            spots = np.array(places)
            wide = np.ptp(spots, axis=0)
            # As wrecks.luau seats it.
            sides = [(0, 0), *((math.sin(k * math.pi / 4), math.cos(k * math.pi / 4)) for k in range(8))]
            around = [height_at(high, x + a * wide[0] * 0.35, -z + b * wide[1] * 0.35) for a, b in sides]
            # A little lower, like the ground of the backdrop.
            frame.translation = Vector((x, -z, min(around) + wide[2] / 6 - place.get("sink", 0) - UNDER))
            for three in list_:
                corners = [frame @ places[i] for i in three]
                layer = shade_at(sum(p.z for p in corners) / 3, upright(corners))
                earth.add(corners, [upright(corners)] * 3, [((layer + 0.5) * SQUARE / SIZE, 1 - 0.5 * SQUARE / SIZE)] * 3)
            continue
        if place["piece"].startswith("Stadium"):
            continue  # The wall has a mesh of its own.
        key = (place["piece"], place["tint"]) if "tint" in place else place["piece"]
        if key not in pieces:
            continue
        group, _, photos, few, tree = pieces[key]
        wide, high_, deep = place.get("scale", [1, 1, 1])
        frame = Matrix.Translation(frame.translation / GROW) @ frame.to_3x3().to_4x4() @ Matrix.Diagonal((wide, deep, high_, 1))
        if key == "FallenGiant":
            for part, mine in enumerate(far_giant.halves(*giant), 1):
                half = Far(f"FarGiant{part}", "FarGiantColor", STILL)
                for i in mine:
                    corners = [frame @ Vector(p) * GROW for p in giant[0][giant[1][i]].tolist()]
                    half.add(corners, [upright(corners)] * 3, spots[i].tolist())
                result.append(half.finish())
            continue
        had = len(wood.triangles)
        shown(wood if group == "tree" else still, photos, *few, tree, frame)
        # finish() adds two more.
        if len(wood.triangles) > wrecks.MOST - 2:
            wood.keep(had)
            left_out += 1
    print(f"{left_out} trees have no room")
    result += [far.finish() for far in (earth, still, wood) if far.triangles]

    edge = Far("FarEdge", "FarWrecks", STILL)
    for kind, frame in stadium.ring():
        for key in ("stand", kind) if kind in fronts else ("stand",):
            _, _, photos, few, tree = pieces[key]
            shown(edge, photos, *few, tree, frame)
    for _, frame in stadium.pylons():
        _, _, photos, few, tree = pieces["pylon"]
        shown(edge, photos, *few, tree, frame)
    result.append(edge.finish())
    for about, mesh in result:
        print(f"{about['name']}: {len(mesh[5])} triangles, uploaded at 1 to {about['scale']}")
        if len(mesh[5]) > wrecks.MOST:
            raise ValueError(f"{about['name']} has too many triangles for one mesh")
        if any(about["name"] == other["picture"] for other, _ in result):
            raise ValueError(f"{about['name']} is a mesh and a picture, but models/assets.json has one ID for a name")
    return result


def save(made, listed, path, out):
    """Adds the meshes to the list in the file at `path`, and puts them into far.npz in the folder `out`."""
    listed["far"] = [about for about, _ in made]
    with open(path, "w") as file:
        json.dump(listed, file, separators=(",", ":"))
    kept = {f"{mesh[0]}.{key}": np.array(values) for _, mesh in made for key, values in zip(SHAPE, mesh[2:])}
    np.savez_compressed(os.path.join(out, "far.npz"), **kept)


def main(source, path, sheets, out):
    with open(path) as file:
        listed = json.load(file)
    save(build(np.load(source), listed["fixed"], sheets, out), listed, path, out)


if __name__ == "__main__":
    main(*sys.argv[1:])
