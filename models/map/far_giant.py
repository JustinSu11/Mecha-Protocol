"""The far copy of the fallen giant, for weak phones.

At Roblox's lowest graphics levels a phone draws only the far backdrop beyond 500 studs (arena_far.py). The giant is 5,600 studs long
and fills half of the view from the lifts beside it, so it has meshes and a picture of its own. Thinned out as one skin, it looked like
crumpled foil from there (Studio, 2026-12-27). Here each plate, pipe and rib is thinned out by itself, so flat plates stay flat. What
lies flat on another plate is only in the picture, and what nobody can see is left out.
"""

import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy import ndimage
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from wrecks import GROW

# The width of its picture, and how many meshes it is. With one, its cables turned into wide triangles.
WIDE, MESHES = 2048, 2
# How far the copy lies inside the real one, in studs of the game.
INSIDE = 3
# A piece that is thicker than this gets a shape, in studs of the game. A thinner one is only in the picture.
THICK = 11
# The second longest side of the smallest piece that is still there, in studs of the game: 5 pixels from 700 studs on a phone.
SMALL = 16
# A piece gets triangles by its surface and by how many it has, each to its power, and at least so few. The largest are flat and need
# fewer than their share. Round ones have the most, and looked like torn paper with as few as a plate.
SURFACE, ROUND, FEWEST = 0.55, 0.35, 10
# How many sides a ring or a pipe gets from which radius on, in studs of the game, unless it never had so many.
SIDES = ((100, 12), (40, 10), (0, 8))
# Players look at it from all sides, from a little below up to right above.
LOOKS = 48


def looks():
    ways = []
    for k in range(LOOKS):
        up, turn = -0.2 + 1.18 * (k + 0.5) / LOOKS, k * 2.39996
        flat = math.sqrt(1 - up * up)
        ways.append((flat * math.cos(turn), flat * math.sin(turn), up))
    return np.array(ways)


def sizes(places, list_):
    """The way out of each triangle and its surface."""
    a, b, c = (places[list_[:, k]] for k in range(3))
    out = np.cross(b - a, c - a)
    twice = np.linalg.norm(out, axis=1)
    return out / np.maximum(twice, 1e-9)[:, None], twice / 2


def seen(places, list_, tree):
    """From how many sides a player can see each triangle: its middle or one of three spots near its corners."""
    ways, (outs, _) = looks(), sizes(places, list_)
    count = np.zeros(len(list_), int)
    for i, (three, out) in enumerate(zip(list_, outs)):
        corners = places[three]
        middle = corners.mean(0)
        for spot in (middle, *(middle * 0.3 + corners * 0.7)):
            start = Vector(spot + out * 0.15)
            count[i] += sum(tree.ray_cast(start, Vector(way))[0] is None for way in ways[ways @ out > 0.05])
            if count[i]:
                break
    return count


def bits(places, list_):
    """The number of the loose piece that each triangle belongs to."""
    ends = list_.ravel(), list_[:, [1, 2, 0]].ravel()
    _, bit = connected_components(coo_matrix((np.ones(list_.size), ends), (len(places), len(places))), directed=False)
    return np.unique(bit[list_[:, 0]], return_inverse=True)[1]


def welded(places, list_):
    places, list_ = np.asarray(places, float), np.asarray(list_)
    _, first, same = np.unique(places.round(2), axis=0, return_index=True, return_inverse=True)
    list_ = same.ravel()[list_]
    a, b, c = list_.T
    return places[first], list_[(a != b) & (b != c) & (c != a)]


def thickness(places, list_, bit, outs, areas, tree):
    """How far each piece stands out over what lies behind it, in studs of the map, near the corners of its larger triangles. Over a
    third of them count: the wide band of a rib lies on a narrow beam, and only its middle has something behind it."""
    result = np.zeros(bit.max() + 1)
    order = np.argsort(bit, kind="stable")
    for mine in np.split(order, np.flatnonzero(np.diff(bit[order])) + 1):
        deep, weight = [], []
        for i in mine[np.argsort(-areas[mine])[:16]]:
            corners, way = places[list_[i]], Vector(-outs[i])
            for spot in corners * 0.85 + corners.mean(0) * 0.15:
                start, far = Vector(spot - outs[i] * 0.05), 0
                for _ in range(8):
                    hit, _, other, on = tree.ray_cast(start, way)
                    if hit is None:
                        far = 1e3
                        break
                    far += on + 0.05
                    if bit[other] != bit[i]:
                        break
                    start = hit + way * 0.05
                deep.append(far)
                weight.append(areas[i])
        rank = np.argsort(deep)
        shares = np.cumsum(np.array(weight)[rank])
        result[bit[mine[0]]] = np.array(deep)[rank][np.searchsorted(shares, shares[-1] * 0.67)]
    return result


def thinned(places, list_, most):
    """One piece with about `most` triangles, a flat side at a time."""
    for _ in range(3):
        if len(list_) <= most * 1.1:
            break
        mesh = bpy.data.meshes.new("Bit")
        mesh.from_pydata(places.tolist(), [], list_.tolist())
        thing = bpy.data.objects.new("Bit", mesh)
        bpy.context.scene.collection.objects.link(thing)
        less = thing.modifiers.new("Fewer", "DECIMATE")
        less.ratio, less.use_collapse_triangulate = most / len(list_), True
        bpy.context.view_layer.update()
        done = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        done.calc_loop_triangles()
        places = np.array([v.co[:] for v in done.vertices])
        list_ = np.array([t.vertices[:] for t in done.loop_triangles])
        bpy.data.objects.remove(thing)
        bpy.data.meshes.remove(mesh)
    return places, list_


def turned(places, list_, most):
    """A ring, a drum or a pipe with about `most` triangles, or nothing if the piece isn't round. Blender takes corners away wherever
    it likes, which bends a ring. This one keeps its outline and gets fewer sides, all of the same width."""
    outs, areas = sizes(places, list_)
    middle = (places[list_].mean(1) * areas[:, None]).sum(0) / areas.sum()
    for along in np.linalg.eigh((outs * areas[:, None]).T @ outs)[1].T:
        across = np.linalg.svd(along[None])[2][1:]
        high, (x, y) = (places - middle) @ along, across @ (places - middle).T
        wide = np.hypot(x, y)
        rim = wide > wide.max() * 0.97
        first = np.arctan2(y[rim][0], x[rim][0])
        angle = np.degrees(np.arctan2(y, x) - first)
        steps = np.diff(np.sort(angle[rim] % 360))
        steps = steps[steps > 2]
        count = round(360 / np.median(steps)) if len(steps) > 4 else 0
        if count < 6:
            continue
        side = angle * count / 360
        near = wide < wide.max() * 0.01
        # Its outer corners stand on the same few lines, or it is something else that is about as wide on all sides.
        if np.abs(side - np.round(side))[wide > wide.max() * 0.85].max() > 0.1:
            continue
        side = np.round(side).astype(int) % count
        side[near] = 0
        fewer = min(count, next(sides for least, sides in SIDES if wide.max() * GROW > least))
        side = side * fewer // count
        outline = np.stack([high, wide], 1)
        for close in (0.5, 1.5, 3, 5, 8, 12, 18):
            spot = fcluster(linkage(outline, "complete"), close, "distance") - 1
            # The widest corner of each group stays.
            order = np.lexsort((-wide, spot))
            best = order[np.unique(spot[order], return_index=True)[1]]
            _, same = np.unique(spot * fewer + side, return_inverse=True)
            threes = same[list_]
            a, b, c = threes.T
            threes = threes[(a != b) & (b != c) & (c != a)]
            _, once = np.unique(np.sort(threes, axis=1), axis=0, return_index=True)
            if len(once) <= most:
                break
        if len(once) < 8:
            return None
        spots, sides = np.zeros(same.max() + 1, int), np.zeros(same.max() + 1, int)
        spots[same], sides[same] = spot, side
        turn = first + sides * 2 * math.pi / fewer
        flat = outline[best[spots]]
        ways = np.cos(turn)[:, None] * across[0] + np.sin(turn)[:, None] * across[1]
        return middle + flat[:, :1] * along + flat[:, 1:] * ways, threes[once]
    return None


def sunk(places, list_, deep):
    """The same shape, with each side `deep` further in."""
    outs, areas = sizes(places, list_)
    square, wanted = np.zeros((len(places), 3, 3)), np.zeros((len(places), 3))
    for k in range(3):
        np.add.at(square, list_[:, k], outs[:, :, None] * outs[:, None, :] * areas[:, None, None])
        np.add.at(wanted, list_[:, k], -deep * outs * areas[:, None])
    square += np.eye(3) * (np.trace(square, axis1=1, axis2=2)[:, None, None] * 0.02 + 1e-9)
    move = np.linalg.solve(square, wanted[..., None])[..., 0]
    far = np.linalg.norm(move, axis=1)
    return places + move * np.minimum(1, 2.5 * deep / np.maximum(far, 1e-9))[:, None]


def shape(places, list_, most):
    """The giant with up to `most` triangles."""
    places, list_ = welded(places, list_)
    tree = BVHTree.FromPolygons(places.tolist(), list_.tolist())
    bit, (outs, areas) = bits(places, list_), sizes(places, list_)
    visible = seen(places, list_, tree) > 0
    surface = np.bincount(bit, areas * visible)
    order = np.argsort(bit, kind="stable")
    pieces = np.split(order, np.flatnonzero(np.diff(bit[order])) + 1)
    wide = np.array([np.sort(np.ptp(places[list_[mine]].reshape(-1, 3), axis=0))[1] for mine in pieces])
    kept = (surface > 0) & (wide > SMALL / GROW) & (thickness(places, list_, bit, outs, areas, tree) > THICK / GROW)
    print(f"{kept.sum()} of {len(kept)} pieces of the giant get a shape", flush=True)
    weight = np.where(kept, surface, 0) ** SURFACE * np.array([len(mine) for mine in pieces]) ** ROUND
    wanted = most * 1.5
    for _ in range(6):
        result, corners, count = [], [], 0
        for k in np.flatnonzero(kept):
            used, mine = np.unique(list_[pieces[k]], return_inverse=True)
            few = max(FEWEST, round(wanted * weight[k] / weight.sum()))
            some, threes = turned(places[used], mine.reshape(-1, 3), few) or thinned(places[used], mine.reshape(-1, 3), few)
            if len(threes):
                result.append(sunk(some, threes, INSIDE / GROW))
                corners.append(threes + count)
                count += len(some)
        whole, threes = np.concatenate(result), np.concatenate(corners)
        # What is under the ground or behind something else goes.
        shows = seen(whole, threes, BVHTree.FromPolygons(whole.tolist(), threes.tolist())) > 0
        threes = threes[shows & (whole[threes][:, :, 2].max(1) > 0)]
        print(f"{len(threes)} triangles of {round(wanted)}", flush=True)
        if len(threes) <= most:
            if len(threes) > most * 0.94:
                break
            wanted *= min(1.3, most * 0.97 / len(threes))
        else:
            wanted *= most * 0.96 / len(threes)
    if len(threes) > most:
        raise ValueError("The far giant has too many triangles")
    return whole, threes


def spread_out(places, list_):
    """The copy as an object in the scene, with a place on the picture for each of its flat sides."""
    mesh = bpy.data.meshes.new("FarGiant")
    mesh.from_pydata(places.tolist(), [], list_.tolist())
    thing = bpy.data.objects.new("FarGiant", mesh)
    bpy.context.scene.collection.objects.link(thing)
    mesh.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = thing
    thing.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0, area_weight=0.3)
    bpy.ops.uv.average_islands_scale()
    # One pixel between two pieces. More of it would take more of the picture than the 15,000 pieces themselves.
    bpy.ops.uv.pack_islands(shape_method="CONVEX", margin_method="FRACTION", margin=1 / WIDE)
    bpy.ops.object.mode_set(mode="OBJECT")
    return thing


def painted(places, list_, real, path):
    """Copies the colors of the real one's objects, which stand in the scene, onto the picture of the copy. Returns the three places
    of each triangle on it."""
    thing = spread_out(places, list_)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 24, False
    picture = bpy.data.images.new("FarGiantColor", WIDE, WIDE, alpha=True)
    picture.generated_color = (0, 0, 0, 0)
    made = bpy.data.materials.new("FarGiant")
    made.use_nodes = True
    node = made.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = picture
    made.node_tree.nodes.active = node
    thing.data.materials.append(made)
    bpy.ops.object.select_all(action="DESELECT")
    for one in real:
        one.select_set(True)
    thing.select_set(True)
    bpy.context.view_layer.objects.active = thing
    bpy.ops.object.bake(
        type="EMIT", use_selected_to_active=True, cage_extrusion=(THICK + INSIDE + 3) / GROW, margin=0, use_clear=False
    )
    picture.filepath_raw, picture.file_format = path, "PNG"
    picture.save()
    taken = np.asarray(Image.open(path).convert("RGBA"))
    # A ray that started inside of another plate found nothing: those take the color beside them, and so do the gaps between.
    empty = (taken[..., 3] < 128) | (taken[..., :3].max(-1) < 4)
    if empty.all():
        raise ValueError("Nothing was painted: the real one's objects have no materials")
    nearest = ndimage.distance_transform_edt(empty, return_distances=False, return_indices=True)
    Image.fromarray(taken[tuple(nearest)][..., :3]).save(path)
    mesh = thing.data
    mesh.calc_loop_triangles()
    spots = np.empty(len(mesh.loops) * 2)
    mesh.uv_layers[0].data.foreach_get("uv", spots)
    return spots.reshape(-1, 2)[np.array([three.loops[:] for three in mesh.loop_triangles])]


def halves(places, list_):
    """The triangles of each mesh, from one end of the giant to the other."""
    middles = places[list_].mean(1)
    return np.array_split(np.argsort(middles[:, np.ptp(places, axis=0).argmax()]), MESHES)
