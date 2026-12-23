"""The close-up skin of a part: stains, veins, grain and streaks as colors of its points, on a surface that is only finer where the
color changes. Players paint parts, so a picture on the mesh is no way to do this. The game shows this model (`<ID>Full`) on
the closest parts, and the plain one on all others."""

import math
import random

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# Edges don't get shorter than this, in studs.
SHORTEST = 0.1
# Where each triangle gets checked for small spots that none of its edges touches.
INSIDE = np.array([(i + 0.5, j + 0.5, 6 - i - j) for i in range(6) for j in range(6 - i)]) / 7
# A color that is this far off in the middle of an edge is worth a point there. Colors go from 0 to 1.
SEEN = 0.012


def between(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def grain(points, scale=1.0):
    """Smooth random numbers from 0 to 1, one for each point."""
    q = np.asarray(points, float) * scale
    low = np.floor(q)
    f = q - low
    f = f * f * (3 - 2 * f)

    def at(*step):
        s = np.sin((low + step) @ np.array([127.1, 311.7, 74.7])) * 43758.5
        return s - np.floor(s)

    def line(y, z):
        return at(0, y, z) * (1 - f[:, 0]) + at(1, y, z) * f[:, 0]

    def sheet(z):
        return line(0, z) * (1 - f[:, 1]) + line(1, z) * f[:, 1]

    return sheet(0) * (1 - f[:, 2]) + sheet(1) * f[:, 2]


def stains(points, scale):
    """How dirty old stone, bone or metal is at each point, from 0 to 1."""
    much = 0.5 * grain(points, scale) + 0.3 * grain(points, scale * 2.7) + 0.2 * grain(points, scale * 8)
    return between(0.35, 0.75, much)


def blend(a, b, t):
    """From color a to color b. Each is one color or one for each point."""
    t = np.asarray(t, float)[:, None]
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def shaded(shade, points, skin):
    """The colors of these points. A shade gets the points, the ways they face and the colors of the plain model."""
    return np.clip(shade(points, skin[:, :3], skin[:, 3:]), 0, 1)


def dirty(color, scale, much):
    """The usual shade of old stone, bone or brass: the plain model with stains in this color, a share of the paint."""
    return lambda points, _facing, base: blend(base, color, stains(points, scale) * much)


def soup(mesh):
    """Every triangle of a mesh: its three points, and for each one its normal and then its color so far."""
    mesh.calc_loop_triangles()
    corners = np.empty(len(mesh.loop_triangles) * 3, int)
    mesh.loop_triangles.foreach_get("loops", corners)
    of_corner = np.empty(len(mesh.loops), int)
    mesh.loops.foreach_get("vertex_index", of_corner)
    points = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", points)
    normals = np.empty(len(mesh.loops) * 3)
    mesh.corner_normals.foreach_get("vector", normals)
    colors = np.ones(len(mesh.loops) * 4)
    layer = mesh.color_attributes.get("Color")
    if layer:
        layer.data.foreach_get("color", colors)
    skin = np.concatenate([normals.reshape(-1, 3), colors.reshape(-1, 4)[:, :3]], 1)
    return points.reshape(-1, 3)[of_corner[corners]].reshape(-1, 3, 3), skin[corners].reshape(-1, 3, 6)


def facing(points):
    """The way each triangle faces, for all three of its points."""
    out = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
    return np.repeat(out[:, None], 3, 1)


def edges_of(points):
    """A number for each edge of each triangle. Triangles that touch have the same number there, so no gap opens between them."""
    flat = np.round(points.reshape(-1, 3), 3)
    ids = np.unique(flat, axis=0, return_inverse=True)[1].reshape(-1, 3)
    pairs = np.sort(np.stack([ids, np.roll(ids, -1, 1)], 2).reshape(-1, 2), 1)
    return np.unique(pairs, axis=0, return_inverse=True)[1].reshape(-1, 3)


def split(points, skin, marked):
    """Cuts every triangle in the middle of its marked edges."""
    middle = (points + np.roll(points, -1, 1)) / 2
    half = (skin + np.roll(skin, -1, 1)) / 2
    half[:, :, :3] /= np.maximum(np.linalg.norm(half[:, :, :3], axis=2, keepdims=True), 1e-9)
    count = marked.sum(1)
    made = [(points[count == 0], skin[count == 0])]

    def cut(which, turn, pieces):
        """Triangles from the corners 0 to 2 and the middles 3 to 5, counted from corner `turn`."""
        p = np.concatenate([np.roll(points[which], -turn, 1), np.roll(middle[which], -turn, 1)], 1)
        n = np.concatenate([np.roll(skin[which], -turn, 1), np.roll(half[which], -turn, 1)], 1)
        made.extend((p[:, piece], n[:, piece]) for piece in pieces)

    for turn in range(3):
        one = (count == 1) & marked[:, turn]
        cut(one, turn, ([0, 3, 2], [3, 1, 2]))
        two = (count == 2) & ~marked[:, turn]
        cut(two, turn, ([4, 2, 5], [0, 1, 4], [0, 4, 5]))
    cut(count == 3, 0, ([0, 3, 5], [3, 1, 4], [5, 4, 2], [3, 4, 5]))
    return tuple(np.concatenate(part) for part in zip(*made, strict=True))


def missed(points, skin, shade):
    """How far off the color is somewhere inside each triangle."""
    ends = shaded(shade, points.reshape(-1, 3), skin.reshape(-1, 6)).reshape(-1, 3, 3)
    off = np.zeros(len(points))
    for spot in INSIDE:
        own = shaded(shade, np.einsum("k,nkd->nd", spot, points), np.einsum("k,nkd->nd", spot, skin))
        off = np.maximum(off, np.abs(own - np.einsum("k,nkd->nd", spot, ends)).max(1))
    return off


def refine(points, skin, shade, limit):
    """Adds points where the color between two of them is off, the worst places first, up to `limit` triangles."""
    for _ in range(40):
        room = limit - len(points)
        if room < 40:
            break
        ends = np.roll(points, -1, 1)
        long = np.linalg.norm(ends - points, axis=2)
        edges = edges_of(points)
        first = np.unique(edges, return_index=True)[1]
        a, b = points.reshape(-1, 3)[first], ends.reshape(-1, 3)[first]
        na, nb = skin.reshape(-1, 6)[first], np.roll(skin, -1, 1).reshape(-1, 6)[first]
        far = long.reshape(-1)[first]
        ca, cb = shaded(shade, a, na), shaded(shade, b, nb)
        off = np.zeros(len(first))
        for t in (0.25, 0.5, 0.75):
            own = shaded(shade, a + (b - a) * t, na + (nb - na) * t)
            off = np.maximum(off, np.abs(own - (ca * (1 - t) + cb * t)).max(1))
        wide = long.argmax(1)
        big = long.max(1) > SHORTEST * 4
        np.maximum.at(off, edges[np.arange(len(edges)), wide][big], missed(points[big], skin[big], shade))
        off[far < SHORTEST * 2] = 0
        # The same mistake shows more on a long edge.
        worth = off * np.sqrt(far)
        worst = np.argsort(-worth)[: max(20, min(room // 5, len(points) // 2))]
        worst = worst[off[worst] > SEEN]
        if not len(worst):
            break
        hit = np.zeros(len(first), bool)
        hit[worst] = True
        # A triangle is always cut on its longest edge too, so none gets thin.
        for _ in range(4):
            touched = hit[edges].any(1)
            hit[edges[np.arange(len(edges)), wide][touched]] = True
        marked = hit[edges]
        if len(points) + marked.sum() > limit:
            break
        points, skin = split(points, skin, marked)
    return points, skin


def flakes(points, count, seed):
    """Small spots where the paint came off, flat on the outside of a surface. A spot costs far less than cutting its shape
    into the surface. Returns their triangles and normals."""
    dice = random.Random(seed)
    tree = BVHTree.FromPolygons(points.reshape(-1, 3).tolist(), np.arange(len(points) * 3).reshape(-1, 3).tolist())
    ways = facing(points)[:, 0]
    areas = np.linalg.norm(np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0]), axis=1).cumsum()
    made, normals = [], []
    for _ in range(count * 20):
        if len(made) == count:
            break
        at = min(int(np.searchsorted(areas, dice.random() * areas[-1])), len(points) - 1)
        u, v = sorted((dice.random(), dice.random()))
        middle, way = Vector(points[at].T @ np.array([u, v - u, 1 - v])), Vector(ways[at])
        # Nobody sees the inside of a plate.
        if tree.ray_cast(middle + way * 0.05, way, 2.5)[0]:
            continue
        along = way.orthogonal().normalized()
        across = way.cross(along)
        size = 0.05 + 0.24 * dice.random() ** 2.6
        turn, thin = dice.uniform(0, math.tau), dice.uniform(0.45, 0.9)
        rim = []
        for k in range(8):
            a = math.tau * k / 8
            x, y = math.cos(a) * size, math.sin(a) * size * thin
            r = dice.uniform(0.6, 1.25)
            off = along * (x * math.cos(turn) - y * math.sin(turn)) + across * (x * math.sin(turn) + y * math.cos(turn))
            rim.append(middle + off * r)
        # A spot stays on one flat face.
        found = [tree.find_nearest(point) for point in rim]
        if any(near[3] > 0.02 or near[1].dot(way) < 0.96 for near in found):
            continue
        rim = [np.array(near[0] + way * 0.015) for near in found]
        made.append([[rim[0], rim[k], rim[k + 1]] for k in range(1, 7)])
        normals.append([[np.array(way)] * 3] * 6)
    return np.array(made).reshape(-1, 3, 3), np.array(normals).reshape(-1, 3, 3)


def close_up(o, shade, limit, flat=False, chips=0, bare=(0.08, 0.08, 0.08)):
    """Gives an object its fine surface and the colors on it. `flat` shows every facet, as on broken rock. `chips` spots show
    the `bare` metal, a share of the paint."""
    points, skin = soup(o.data)
    if flat:
        skin[:, :, :3] = facing(points)
    points, skin = refine(points, skin, shade, limit)
    big = np.linalg.norm(np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0]), axis=1) > 1e-6
    points, skin = points[big], skin[big]
    colors = shaded(shade, points.reshape(-1, 3), skin.reshape(-1, 6))
    if chips:
        spots, ways = flakes(points, chips, len(o.name))
        points = np.concatenate([points, spots])
        skin = np.concatenate([skin, np.concatenate([ways, ways], 2)])
        colors = np.concatenate([colors, np.tile(bare, (len(spots) * 3, 1))])
    unique, ids = np.unique(np.round(points.reshape(-1, 3), 4), axis=0, return_inverse=True)
    faces = ids.reshape(-1, 3)
    whole = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])
    keep = np.repeat(whole, 3)
    mesh = bpy.data.meshes.new(o.data.name)
    mesh.from_pydata(unique.tolist(), [], faces[whole].tolist())
    for material in o.data.materials:
        mesh.materials.append(material)
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.normals_split_custom_set(skin.reshape(-1, 6)[keep, :3].tolist())
    layer = mesh.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    rows = np.concatenate([colors[keep], np.ones((keep.sum(), 1))], 1)
    layer.data.foreach_set("color", rows.ravel())
    o.data = mesh
    return len(mesh.polygons)
