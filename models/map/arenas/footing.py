"""Keeps the feet of the shared wrecks on the ground of a map: says how far one hangs, and puts earth under it."""

import functools

import folders  # noqa: F401  it says where the first arena's scripts are

import bpy  # noqa: F401  before the first arena's scripts, which take mathutils from it
import numpy as np
from mathutils import Matrix
from scipy import ndimage

import arena_places
import hanging
import wrecks

CELL, RADIUS = arena_places.CELL, arena_places.RADIUS
# Earth against a foot is no steeper than sand can lie, and no higher than a mech steps.
SLOPE, HIGHEST = 0.4, 10


def raised(height, solids):
    """The ground with everything solid on it, as it hides the view."""
    height = height.copy()
    for x, y, far, top in solids:
        rows, columns = (
            slice(max(int((v - far + RADIUS) / CELL), 0), int((v + far + RADIUS) / CELL) + 2) for v in (y, x)
        )
        height[rows, columns] = np.maximum(height[rows, columns], top)
    return height


@functools.cache
def feet(piece):
    """Where a wreck of wrecks.FIXED touches level ground, as x and y: its lowest point in each square of 6 studs."""
    wreck = wrecks.FIXED[piece]()
    points = [np.array([tuple(p) for p in places]).reshape(-1, 3) for places, *_ in wreck.meshes.values()]
    for things in wreck.objects().values():
        points += [np.array([tuple(thing.matrix_world @ v.co) for v in thing.data.vertices]) for thing in things]
    for name, frame, _ in wreck.props:
        points.append(np.array([tuple(frame @ p) for p in hanging.shape(name).places]))
    points = np.concatenate(points)
    points = points[points[:, 2] < 2, :2]
    return points[np.unique(np.round(points / 6), axis=0, return_index=True)[1]]


def over_sea(height, x, y):
    return ndimage.map_coordinates(height, ((y + RADIUS) / CELL, (x + RADIUS) / CELL), order=1, mode="nearest")


def hang(piece, frame, height):
    """The feet of a wreck on the map, as x, y and how far each is over the ground."""
    x, y = feet(piece).T
    points = np.c_[x, y, np.zeros(len(x)), np.ones(len(x))] @ np.array(frame).T
    return np.c_[points[:, :2], points[:, 2] - over_sea(height, points[:, 0], points[:, 1])]


def drop(piece, frame, height):
    return hang(piece, frame, height)[:, 2].max()


def steadier(piece, frame, height):
    """The wreck as it stands, or turned around if its props reach the ground better that way."""
    around = frame @ Matrix.Rotation(np.pi, 4, "Z")
    return min((frame, around), key=lambda one: max(drop(piece, one, height), 2))


def earth(height, standing):
    """The ground with earth under the feet of the wrecks that hang. `standing` has the name and frame of each."""
    height, axis = height.copy(), arena_places.AXIS
    for piece, frame in standing:
        found = hang(piece, frame, height)
        tops = over_sea(height, found[:, 0], found[:, 1]) + found[:, 2]
        for (x, y, over), top in zip(found, tops):
            if not 1 < over < HIGHEST:
                continue
            far = over / SLOPE + 8
            rows, columns = (
                slice(max(int((v - far + RADIUS) / CELL), 0), int((v + far + RADIUS) / CELL) + 2) for v in (y, x)
            )
            away = np.hypot(axis[columns][None] - x, axis[rows][:, None] - y)
            height[rows, columns] = np.maximum(height[rows, columns], top - SLOPE * np.maximum(away - 8, 0))
    return height
