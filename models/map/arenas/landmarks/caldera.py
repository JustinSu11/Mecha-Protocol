"""The Spine: a needle of lava eleven mechs high, pushed out of the crater's lake and still hot in its cracks. It broke into
columns as it cooled, as at the Devils Postpile (https://en.wikipedia.org/wiki/Columnar_jointing). Drill crews came for its
heat and lie flat around it. It follows the spine that grew 1,000 feet out of Mount Pelee in 1903:
https://www.usgs.gov/media/images/volcanic-spine-mt-pelee"""

import math

import numpy as np
from scipy import ndimage

from nature import Landmark, Rock
from small import *

# Fresh rock is nearly black, so it stands out from the old cliffs around the crater. What glows is Neon.
KINDS = {
    "rock": dict(code="#3b3234"),
    "lava": dict(code="#ff6410", glow=1.2),
    "melt": dict(code="#ffb42a", glow=1.2),
}
# How far the columns stand apart, and where the cracks with lava run up, in degrees around the needle.
APART = 27
CRACKS = (-148, -32, 76, 168)
BOTTOM = -60


def body():
    """The shape that the columns are broken out of."""
    r = Rock((-240, -240, -50), (240, 240, 590), 3.0, seed=23)
    r.limb([(0, 0, -60, 150), (-6, 4, 10, 114), (-12, 6, 104, 92), (-6, 8, 248, 70), (8, 4, 364, 50), (22, -1, 452, 30), (33, -5, 507, 18), (43, -10, 570, 3)], 24, 0.8, 0.5)
    r.limb([(-92, 60, -60, 70), (-96, 58, 60, 40), (-92, 52, 176, 26), (-84, 46, 248, 6)], 22)
    r.limb([(104, -58, -60, 66), (104, -60, 40, 40), (98, -62, 135, 24), (92, -60, 190, 6)], 22)
    r.warp(150, 13)
    return r


def prism(rings):
    """A closed piece with a flat side along each edge of its rings, all with their points in the same order, from the bottom
    up. Its two ends are closed with a point in their middle."""
    count = len(rings[0])
    points = [p for ring in rings for p in ring] + [np.mean(rings[0], 0), np.mean(rings[-1], 0)]
    faces = []
    for level in range(len(rings) - 1):
        for k in range(count):
            a, b = level * count + k, level * count + (k + 1) % count
            faces += [(a, b, b + count), (a, b + count, a + count)]
    low, high, top = len(points) - 2, len(points) - 1, (len(rings) - 1) * count
    for k in range(count):
        faces += [(low, (k + 1) % count, k), (high, top + k, top + (k + 1) % count)]
    return np.array(points, np.float32), np.array(faces)


def ring(x, y, z, radius, turned, tilt=(0.0, 0.0)):
    """A six-sided cut through a column at height z, or slanted by `tilt` for each stud. Its corners are creases."""
    out = []
    for k in range(6):
        u, v = math.cos(turned + k * math.pi / 3) * radius, math.sin(turned + k * math.pi / 3) * radius
        out.append((x + u, y + v, z + u * tilt[0] + v * tilt[1]))
    return np.array(out, np.float32)


def put(w, kind, points, faces, shade):
    count = len(points)
    w.stones.setdefault(kind, []).append((points, faces, np.broadcast_to(shade, count), np.zeros(count), np.zeros(count)))


def column(w, x, y, top, pick):
    """A column that broke in a few places: its blocks are a little off each other, and its head broke off slanted."""
    turned, radius = pick.uniform(-0.09, 0.09), APART / math.sqrt(3) * pick.uniform(1.0, 1.08)
    z = BOTTOM
    while z < top - 1:
        high = z + pick.uniform(55, 130)
        last = high > top - 30
        high = top if last else high
        a, b = x + pick.uniform(-1.6, 1.6), y + pick.uniform(-1.6, 1.6)
        wide = radius * pick.uniform(0.92, 1.05)
        # What reaches highest ends in a point.
        thin = 0.45 if last and top > 440 else 0.9 if last else 1.0
        tilt = (pick.uniform(-0.45, 0.45), pick.uniform(-0.45, 0.45)) if last else (0.0, 0.0)
        head = wide * thin
        rings = [
            ring(a, b, z, wide * 0.93, turned),
            ring(a, b, z + 2.5, wide, turned),
            ring(a, b, max(z + 3, high - 3 - (head * 0.5 if last else 0)), wide * (0.5 + thin / 2), turned),
            ring(a, b, high, head * 0.86, turned, tilt=tilt),
        ]
        points, faces = prism(rings)
        # Each block is a little darker or paler, and darker at its foot.
        shade = np.clip(pick.uniform(0.6, 1.0) - 0.3 * (points[:, 2] < z + 4), 0.3, 1)
        put(w, "rock", points, faces, shade)
        z = high


def vein(w, kind, path, wide, deep):
    """A crack that glows: a flat bar that runs along places, thin at its far end."""
    rings = []
    for index, (p, out) in enumerate(path):
        share = 1 - 0.65 * (index / max(len(path) - 1, 1)) ** 2
        side = np.array((-out[1], out[0], 0.0))
        ahead = np.array((out[0], out[1], 0.0))
        half, far = wide * share / 2, deep * share / 2
        rings.append(
            np.array(
                [p + side * half - ahead * far, p + side * half * 0.5 + ahead * far, p - side * half * 0.5 + ahead * far, p - side * half - ahead * far],
                np.float32,
            )
        )
    points, faces = prism(rings)
    # A turn the other way around would show its inside only.
    a, b, c = (points[faces[:, k]] - points.mean(0) for k in range(3))
    if (a * np.cross(b, c)).sum() < 0:
        faces = faces[:, ::-1]
    put(w, kind, points, faces, 1.0)


def spine(w):
    r = body()
    pick = w.random
    columns = []
    reach = int(230 / APART) + 1
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            x, y = APART * (i + j / 2), APART * j * math.sqrt(3) / 2
            if math.hypot(x, y) > 215:
                continue
            x, y = x + pick.uniform(-3, 3), y + pick.uniform(-3, 3)
            u, v = ((a - low) / r.step for a, low in zip((x, y), r.low))
            line = ndimage.map_coordinates(r.d, [np.full(r.d.shape[2], u), np.full(r.d.shape[2], v), np.arange(r.d.shape[2])], order=1)
            inside = np.flatnonzero(line < 0)
            if len(inside):
                top = float(r.low[2] + inside.max() * r.step) + pick.uniform(-22, 16)
                if top > -40:
                    columns.append((x, y, top))
    for x, y, top in columns:
        column(w, x, y, top, pick)
    # The cracks: up the face of the needle, along the outermost column that still stands as high.
    for number, way in enumerate(CRACKS):
        path, z, a = [], -52.0, math.radians(way)
        highest = (470, 330, 410, 250)[number]
        while z < highest:
            ahead = np.array((math.cos(a), math.sin(a)))
            far = [
                (x * ahead[0] + y * ahead[1], x, y)
                for x, y, top in columns
                if top > z + 8 and abs(x * -ahead[1] + y * ahead[0]) < APART * 0.62
            ]
            if not far:
                break
            along, x, y = max(far)
            aside = x * -ahead[1] + y * ahead[0]
            # Just outside of the flat side of that column, zigzagging across it.
            at = ahead * (along + APART * 0.53) + np.array((-ahead[1], ahead[0])) * (aside + pick.uniform(-7, 7))
            path.append((np.array((at[0], at[1], z)), ahead))
            z += pick.uniform(20, 34)
            a += math.radians(pick.uniform(-4, 4))
        vein(w, "lava", path, 11.0, 6.0)
        vein(w, "melt", [(p + np.array((o[0], o[1], 0)) * 2.6, o) for p, o in path[: len(path) * 3 // 5]], 4.5, 3.0)
    # Its tip still glows.
    x, y, top = max(columns, key=lambda c: c[2])
    rings = [ring(x, y, top - 16, 10, 0), ring(x, y, top, 8, 0.3), ring(x + 2, y - 1, top + 22, 1.5, 0.6)]
    put(w, "melt", *prism(rings), 1.0)
    # What mechs and shots touch is the rock that the columns were broken out of.
    r.joints(48, 13)
    for middle, size in r.boxes(18.0):
        w.solid.append({"shape": "Block", "size": [round(float(s), 2) for s in size], "frame": Matrix.Translation(middle.tolist())})


def camp(w):
    pick = w.random
    # The road runs around the lake at 300 to 480 studs. The crews stand between it and the lava.
    around = lambda a, far: (math.cos(math.radians(a)) * far, math.sin(math.radians(a)) * far)
    for k, a in enumerate(range(-140, 220, 40)):
        x, y = around(a, 272)
        w.put("bent_derrick" if k % 5 in (1, 4) else "derrick", w.at(x, y, a + 180, 12), ("red", "old_ochre", "old_orange")[k % 3])
        for j, (da, far, gone) in enumerate(((6, 268, 0), (9.5, 270, 1), (13, 276, 0))):
            p = around(a + da, far)
            w.put("tall_tank", w.at(*p, a, 9) @ (FLAT if (j + k) % 4 == 1 else Matrix()), ("rusted", "brick", "old_sage")[(j + k) % 3])
        p = around(a - 7, 276)
        w.put(("truck", "dumper")[k % 2], w.at(*p, a + 80 + pick.uniform(-20, 20), 6) @ (FLAT if k % 3 == 1 else Matrix()), ("old_ochre", "old_teal", "red")[k % 3])
        p = around(a - 11, 268)
        if k % 3 == 2:
            w.put("cottage", w.at(*p, a + 90, 8) @ FLAT, "old_slate")
        else:
            w.put("cabin", w.at(*p, a + 90, 7), ("old_slate", "old_sage")[k % 2])
        crates(w, w.at(*around(a + 3, 284), 0, 2), 9, 7)
    w.put("bent_mast", w.at(*around(-122, 280), 0, 2), "red")
    w.put("mast", w.at(*around(20, 280), 0, 2), "red")
    w.tracks([(*around(a, 262 + 22 * math.sin(math.radians(a * 5))), 0) for a in range(-150, 170, 12)], 20, 11)


def landmark():
    w = Landmark("Spine", "caldera", 23)
    spine(w)
    camp(w)
    return w
