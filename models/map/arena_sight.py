"""What a mech sees on the land of an arena. All places are studs on the 6,400-stud map that arena_land.py draws."""

import numba
import numpy as np

RADIUS, CELL = 3200, 4
# How far a view goes, and how far from the middle of the arena it ends.
FAR, EDGE = 2400, 3150


@numba.njit(cache=True)
def height(land, x, y):
    row, column = (y + RADIUS) / CELL, (x + RADIUS) / CELL
    if int(row) < 0 or int(column) < 0 or int(row) >= land.shape[0] - 1 or int(column) >= land.shape[1] - 1:
        return -1e9
    return land[int(row + 0.5), int(column + 0.5)]


@numba.njit(parallel=True, cache=True)
def openness(land, tops, spots, eye, far, directions):
    """For each spot, in how many directions one sees at least `far` studs from `eye` studs over the ground, and how many
    studs one sees in each. `tops` is the land with everything on it that blocks a view."""
    count = np.zeros(len(spots), np.int64)
    reach = np.zeros((len(spots), directions))
    for spot in numba.prange(len(spots)):
        x, y = spots[spot]
        z = height(land, x, y) + eye
        for direction in range(directions):
            angle = 2 * np.pi * direction / directions
            studs = 0
            while studs < FAR:
                studs += 10
                px, py = x + np.cos(angle) * studs, y + np.sin(angle) * studs
                if np.hypot(px, py) > EDGE or height(tops, px, py) > z:
                    break
            reach[spot, direction] = studs
            count[spot] += studs >= far
    return count, reach


@numba.njit(cache=True)
def sees(tops, x0, y0, x1, y1, eye):
    """True if nothing is in the way between two spots, both `eye` studs over what is there."""
    z0, z1 = height(tops, x0, y0) + eye, height(tops, x1, y1) + eye
    steps = int(np.hypot(x1 - x0, y1 - y0) / 6) + 1
    for step in range(1, steps):
        t = step / steps
        if height(tops, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) > z0 + (z1 - z0) * t:
            return False
    return True
