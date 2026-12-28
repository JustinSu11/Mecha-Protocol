"""Fits a mesh with few triangles inside a detailed one, so that the detailed one hides it from every side (arena_far.py).

A place counts as hidden if nearly no camera outside can see it. That also takes care of loose plates, of holes and of gaps
between parts, which a skin around the piece would close and so show in front of it.
"""

import math

import numba
import numpy as np
from scipy import ndimage
from skimage.measure import marching_cubes

# From so many sides a piece is looked at, and what fewer than this share of them see counts as hidden.
SIDES, SELDOM = 130, 0.03
# The piece is divided into cells: the longest side has at most so many, all together there are at most as many as fit into 6 GB
# of memory, and none is smaller than this, in studs of the map.
CELLS, ALL, CELL = 900, 1.1e8, 0.8


def ways(count):
    """Directions towards a camera, spread evenly over a ball: out, right and up for each."""
    k = np.arange(count) + 0.5
    high = 1 - 2 * k / count
    turn = math.pi * (1 + 5**0.5) * k
    out = np.stack([np.sqrt(1 - high**2) * np.cos(turn), np.sqrt(1 - high**2) * np.sin(turn), high], 1)
    right = np.cross(np.where(np.abs(out[:, 2:]) > 0.9, (1.0, 0, 0), (0, 0, 1.0)), out)
    right /= np.linalg.norm(right, axis=1, keepdims=True)
    return out, right, np.cross(out, right)


@numba.njit(cache=True)
def front(corners, left, foot, pixel, wide, tall):
    """How near the first surface is to a camera far away, for each pixel. `corners` are right, up and towards the camera."""
    seen = np.full((tall, wide), -np.inf, np.float32)
    for t in range(len(corners)):
        ax, ay, az = corners[t, 0]
        bx, by, bz = corners[t, 1]
        cx, cy, cz = corners[t, 2]
        whole = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(whole) < 1e-9:
            continue
        first = max(0, int((min(ax, bx, cx) - left) / pixel - 0.5))
        last = min(wide - 1, int((max(ax, bx, cx) - left) / pixel + 0.5))
        low = max(0, int((min(ay, by, cy) - foot) / pixel - 0.5))
        high = min(tall - 1, int((max(ay, by, cy) - foot) / pixel + 0.5))
        for k in range(low, high + 1):
            y = foot + (k + 0.5) * pixel
            for i in range(first, last + 1):
                x = left + (i + 0.5) * pixel
                b = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / whole
                c = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / whole
                if b >= -1e-6 and c >= -1e-6 and b + c <= 1 + 1e-6:
                    z = az + b * (bz - az) + c * (cz - az)
                    if z > seen[k, i]:
                        seen[k, i] = z
    return seen


def look(corners, axes, pixel, box):
    """The picture of the triangles from one side, and where it starts. `axes` are right, up and towards the camera, and `box` has
    two corners of what has to fit on it."""
    ends = np.array([[x, y, z] for x in box[:, 0] for y in box[:, 1] for z in box[:, 2]]) @ axes.T
    left, foot = ends[:, :2].min(0) - pixel
    wide, tall = np.ceil((np.ptp(ends[:, :2], axis=0) + 2 * pixel) / pixel).astype(int) + 1
    return front(corners @ axes.T, left, foot, pixel, wide, tall), left, foot


@numba.njit(parallel=True, cache=True)
def notice(count, low, fine, seen, left, foot, pixel, axes):
    """Adds one to each cell that this side sees."""
    for i in numba.prange(count.shape[0]):
        for j in range(count.shape[1]):
            for k in range(count.shape[2]):
                x, y, z = low[0] + (i + 0.5) * fine, low[1] + (j + 0.5) * fine, low[2] + (k + 0.5) * fine
                a = int((axes[0, 0] * x + axes[0, 1] * y + axes[0, 2] * z - left) / pixel)
                b = int((axes[1, 0] * x + axes[1, 1] * y + axes[1, 2] * z - foot) / pixel)
                if axes[2, 0] * x + axes[2, 1] * y + axes[2, 2] * z > seen[b, a]:
                    count[i, j, k] += 1


@numba.njit(parallel=True, cache=True)
def across(square):
    """One step of steps(): counts in the ways along the last axis, as Felzenszwalb and Huttenlocher do it with parabolas
    (https://cs.brown.edu/people/pfelzens/papers/dt-final.pdf)."""
    n = square.shape[2]
    for i in numba.prange(square.shape[0]):
        line, foot, start = np.empty(n, np.float32), np.empty(n, np.int32), np.empty(n + 1, np.float32)
        for j in range(square.shape[1]):
            line[:] = square[i, j]
            last, foot[0], start[0], start[1] = 0, 0, -np.inf, np.inf
            for q in range(1, n):
                while True:
                    p = foot[last]
                    at = ((line[q] + q * q) - (line[p] + p * p)) / (2 * (q - p))
                    if at > start[last] or last == 0:
                        break
                    last -= 1
                if at > start[last]:
                    last += 1
                    foot[last], start[last] = q, at
                else:
                    foot[0] = q
                start[last + 1] = np.inf
            k = 0
            for q in range(n):
                while start[k + 1] < q:
                    k += 1
                square[i, j, q] = (q - foot[k]) ** 2 + line[foot[k]]


def steps(full):
    """How many cells each full cell is away from the nearest empty one. SciPy's distance_transform_edt says the same, but needs
    eight times the memory, and with it only one map at a time fits into 16 GB."""
    square = np.where(full, np.float32(1e7), np.float32(0))
    for axes in ((0, 1, 2), (0, 2, 1), (2, 1, 0)):
        turned = np.ascontiguousarray(square.transpose(axes))
        across(turned)
        square = np.ascontiguousarray(turned.transpose(axes))
    return np.sqrt(square)


class Room:
    """How deep inside of a piece each place is: more than 0 where nobody sees it. Notches narrower than twice `notch` count as
    filled, because what lies in them, with the photo of the piece on it, looks like the notch."""

    def __init__(self, places, list_, notch):
        corners = np.array(places, float)[np.array(list_)]
        box = np.array([corners.min((0, 1)), corners.max((0, 1))])
        sides = np.ptp(box, axis=0)
        self.fine = fine = max(float(sides.max()) / CELLS, float(sides.prod() / ALL) ** (1 / 3), CELL)
        edge = math.ceil(notch / fine) + 3
        self.low = box[0] - edge * fine
        size = np.ceil(sides / fine).astype(int) + 2 * edge
        around = np.array([self.low, self.low + size * fine])
        above, below = np.zeros(size, np.uint8), np.zeros(size, np.uint8)
        for out, right, up in zip(*ways(SIDES)):
            axes = np.stack([right, up, out])
            notice(above if out[2] > 0 else below, self.low, fine, *look(corners, axes, fine, around), fine, axes)
        # Most pieces have no floor, and nobody looks into them from under the ground.
        below[above == 0] = 0
        hidden = above.astype(np.uint16) + below < SIDES * SELDOM
        del above, below
        wide = steps(~hidden) * fine <= notch
        self.deep = np.where(wide, steps(wide) * fine - notch, 0).astype(np.float32)
        self.deep -= (steps(self.deep <= 0) * fine).astype(np.float32)
        self.slope = None

    def skin(self, deep, least):
        """A closed surface this deep inside, without loose bits that are smaller than `least`."""
        solid, bits = ndimage.label(self.deep > deep, np.ones((3, 3, 3)))
        wide = [0, *(max(k.stop - k.start for k in box) for box in ndimage.find_objects(solid))]
        kept = np.where((np.array(wide) * self.fine > least)[solid] | (self.deep <= deep), self.deep, 0.0)
        around = np.pad(np.minimum(kept, 6 * self.fine), 1, constant_values=-self.fine)
        places, faces, _, _ = marching_cubes(around, max(deep, 1e-3))
        return (places - 0.5) * self.fine + self.low, faces[:, ::-1]

    def at(self, spots, slopes=False):
        """How deep these places are, and which way is deeper."""
        where = (((spots - self.low) / self.fine) - 0.5).T
        deep = ndimage.map_coordinates(self.deep, where, order=1, mode="nearest")
        if not slopes:
            return deep, None
        if self.slope is None:
            soft = ndimage.gaussian_filter(self.deep, 1)
            self.slope = [s.astype(np.float32) for s in np.gradient(soft, self.fine)]
        way = np.stack([ndimage.map_coordinates(s, where, order=1, mode="nearest") for s in self.slope], 1)
        return deep, way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)


def spread(longest, fine):
    """Shares of the three corners at places all over a triangle."""
    n = int(min(max(math.ceil(longest / fine), 1), 40))
    return np.array([(i, k, n - i - k) for i in range(n + 1) for k in range(n + 1 - i)], float) / n


def lacking(room, places, faces, deep, slopes=False):
    """The place of each triangle that is farthest from being `deep` inside: by how much, its corners' shares, and the way in."""
    corners = places[faces]
    longest = np.linalg.norm(corners - np.roll(corners, 1, axis=1), axis=2).max(1)
    steps = np.minimum(np.maximum(np.ceil(longest / room.fine), 1), 40)
    lack, shares, way = np.zeros(len(faces)), np.zeros((len(faces), 3)), np.zeros((len(faces), 3))
    for step in np.unique(steps):
        mine = np.flatnonzero(steps == step)
        share = spread(step, 1)
        for part in np.array_split(mine, math.ceil(len(mine) * len(share) / 2e6)):
            spots = np.einsum("sk,tkx->tsx", share, corners[part])
            depth = room.at(spots.reshape(-1, 3))[0].reshape(len(part), -1)
            worst = depth.argmin(1)
            lack[part] = deep - depth[np.arange(len(part)), worst]
            shares[part] = share[worst]
            if slopes:
                way[part] = room.at(spots[np.arange(len(part)), worst], True)[1]
    return lack, shares, way


def split(places, faces, bad):
    """Cuts the longest edge of each bad triangle in two, and so its neighbor there."""
    places, faces = list(places), [tuple(f) for f in faces]
    edges = {}
    for t in bad:
        three = faces[t]
        ends = max(((three[i], three[(i + 1) % 3]) for i in range(3)), key=lambda e: np.sum((places[e[0]] - places[e[1]]) ** 2))
        edges[frozenset(ends)] = None
    for edge in edges:
        a, b = edge
        edges[edge] = len(places)
        places.append((places[a] + places[b]) / 2)
    result = []
    open_ = faces
    while open_:
        rest = []
        for three in open_:
            cuts = [i for i in range(3) if frozenset((three[i], three[(i + 1) % 3])) in edges]
            if not cuts:
                result.append(three)
                continue
            i = max(cuts, key=lambda i: np.sum((places[three[i]] - places[three[(i + 1) % 3]]) ** 2))
            a, b, c = three[i], three[(i + 1) % 3], three[(i + 2) % 3]
            new = edges[frozenset((a, b))]
            rest += [(a, new, c), (new, b, c)]
        open_ = rest
    return np.array(places), np.array(result)


def pressed(room, places, faces, deep, most, rounds=60):
    """Moves the corners until all of each triangle is `deep` inside. Triangles that still stick out are cut in two, as long as
    there are fewer than `most`."""
    places, faces = np.array([tuple(p) for p in places], float), np.array(faces)
    for turn in range(rounds):
        lack, shares, way = lacking(room, places, faces, deep, True)
        bad = lack > deep * 0.25
        if not bad.any():
            break
        if turn % 6 == 5 and len(faces) < most:
            worst = np.flatnonzero(bad)[np.argsort(-lack[bad])]
            places, faces = split(places, faces, worst[: max(1, (most - len(faces)) // 2)])
            continue
        push = (lack / np.sum(shares**2, 1))[bad, None, None] * shares[bad, :, None] * way[bad, None, :]
        moved, count = np.zeros_like(places), np.zeros(len(places))
        np.add.at(moved, faces[bad], push)
        np.add.at(count, faces[bad], 1.0 * (shares[bad] > 0.02))
        step = moved / np.maximum(count, 1)[:, None] * 1.2
        size = np.linalg.norm(step, axis=1, keepdims=True)
        places = places + step * np.minimum(1, 4 * room.fine / np.maximum(size, 1e-9))
    return places, faces


def shows(real, few, sides=60, pixels=700, least=1.2):
    """The share of the real piece on which the other one stands in front of it by more than `least`, seen from many sides."""
    box = np.array([real.min((0, 1)), real.max((0, 1))])
    pixel = float(np.ptp(box, axis=0).max()) / pixels
    whole = over = 0
    for out, right, up in zip(*ways(sides)):
        if out[2] > 0:
            a, b = (look(corners, np.stack([right, up, out]), pixel, box)[0] for corners in (real, few))
            whole += np.isfinite(a).sum()
            over += (np.isfinite(a) & (b > a + least)).sum()
    return over / whole
