"""Finds what hangs in the air: small things of a wreck that neither stand on the ground nor touch anything that does.

In the first look at the arena in Studio (2026-12-25) a whole train hung 40 studs over the ground.
"""

import functools

from props import made
from rocks import rocks
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# What is this close to the ground or to the top of something counts as standing on it, in studs of the map.
CLOSE = 0.8


class Heap:
    """Places and faces of many things in one."""

    def __init__(self):
        self.places, self.faces = [], []

    def add(self, places, faces):
        n = len(self.places)
        self.places += places
        self.faces += [tuple(n + i for i in face) for face in faces]

    def tree(self):
        return BVHTree.FromPolygons(self.places, self.faces) if self.faces else None


@functools.cache
def stones():
    """Places and faces of each rock by its name. Its Blender objects go away again, so they can't take a name from others."""
    shapes = {}
    for rock in rocks():
        mesh = rock.data
        shapes[rock.name.split(".")[0]] = [v.co.copy() for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons]
        bpy.data.objects.remove(rock)
        bpy.data.meshes.remove(mesh)
    return shapes


@functools.cache
def shape(name):
    """Places and faces of a small thing, as it is before a wreck puts it somewhere."""
    heap, thing = Heap(), made(name)
    for places, faces, *_ in thing.meshes.values():
        heap.add([thing.base.inverted() @ Vector(p) for p in places], faces)
    return heap


def stands(heap, held):
    if min(p.z for p in heap.places) <= CLOSE:
        return True
    if not held:
        return False
    drops = (held.ray_cast(p, Vector((0, 0, -1)), CLOSE)[0] for p in heap.places)
    return bool(any(drops) or held.overlap(heap.tree()))


def hanging(wreck, hills=()):
    """The small things of the wreck that hang in the air, as (name, x, y, z) in studs of the map. `hills` are the places and
    faces of the large pieces that it shares with others."""
    held, left = Heap(), []
    for places, faces in hills:
        held.add(places, faces)
    for places, faces, *_ in wreck.meshes.values():
        held.add([Vector(p) for p in places], faces)
    for name, at, size in wreck.rocks:
        places, faces = stones()[name]
        held.add([at @ Matrix.Diagonal((*size, 1)) @ p for p in places], faces)
    for name, at, _ in wreck.props:
        heap = Heap()
        heap.add([at @ p for p in shape(name).places], shape(name).faces)
        left.append((name, at, heap))
    while left:
        tree = held.tree()
        found = [thing for thing in left if stands(thing[2], tree)]
        if not found:
            break
        for _, _, heap in found:
            held.add(heap.places, heap.faces)
        left = [thing for thing in left if thing not in found]
    return [(name, *(round(v) for v in at.translation)) for name, at, _ in left]
