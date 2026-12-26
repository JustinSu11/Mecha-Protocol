"""The Spine: a needle of lava eleven mechs high, pushed out of the crater's lake and still hot in its cracks. It broke into
columns as it cooled, as at the Devils Postpile (https://en.wikipedia.org/wiki/Columnar_jointing). Drill crews came for its
heat and lie flat around it. It follows the spine that grew 1,000 feet out of Mount Pelee in 1903:
https://www.usgs.gov/media/images/volcanic-spine-mt-pelee"""

import math

import numpy as np
from scipy import ndimage

from nature import Landmark, Rock
from small import *

# Fresh rock is darker than the old cliffs around the crater, but not black: black, the needle was a flat cut-out in Studio. Pale
# ash lies on its broken heads and ledges, and its feet are scorched red by the lake. What glows is Neon, and it fades upward.
KINDS = {
    "rock": dict(code="#66534d"),
    "ash": dict(code="#9a8276"),
    "scorched": dict(code="#7e4535"),
    "lava": dict(code="#ff6410", glow=1.2),
    "ember": dict(code="#b83a0c", glow=1.2),
    "melt": dict(code="#ffb42a", glow=1.2),
}
# Where the cracks with lava run up, in degrees around the needle.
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


def column(w, x, y, top, radius, pick, lean=(0.0, 0.0), bottom=BOTTOM):
    """A column that broke in a few places: its blocks are a little off each other, and its head broke off slanted. `lean` is
    how far it goes aside for each stud that it rises."""
    turned = pick.uniform(-0.09, 0.09) + pick.choice((0, 0.5))
    z = bottom
    while z < top - 1:
        high = z + pick.uniform(55, 130)
        last = high > top - 30
        high = top if last else high
        a, b = x + pick.uniform(-1.6, 1.6) + lean[0] * (z - bottom), y + pick.uniform(-1.6, 1.6) + lean[1] * (z - bottom)
        wide = radius * pick.uniform(0.94, 1.05)
        # What reaches highest ends in a point.
        thin = 0.45 if last and top > 440 else 0.9 if last else 1.0
        tilt = (pick.uniform(-0.9, 0.9), pick.uniform(-0.9, 0.9)) if last else (0.0, 0.0)
        head = wide * thin
        rings = [
            ring(a, b, z, wide * 0.93, turned),
            ring(a, b, z + 2.5, wide, turned),
            ring(a, b, max(z + 3, high - 3 - (head * 0.9 if last else 0)), wide * (0.5 + thin / 2), turned),
            ring(a, b, high, head * 0.86, turned, tilt=tilt),
        ]
        points, faces = prism(rings)
        points[:, 0] += lean[0] * np.clip(points[:, 2] - z, 0, None)
        points[:, 1] += lean[1] * np.clip(points[:, 2] - z, 0, None)
        # Each block is a little darker or paler, and darker at its foot.
        shade = np.clip(pick.uniform(0.6, 1.0) - 0.3 * (points[:, 2] < z + 4), 0.3, 1)
        put(w, "scorched" if z < 0 and pick.random() < 0.6 else "rock", points, faces, shade)
        if last:  # the pale face where its head broke off
            crown = [
                ring(a, b, high - 1.2, head * 0.9, turned, tilt=tilt),
                ring(a, b, high + 1.6, head * 0.72, turned, tilt=tilt),
            ]
            points, faces = prism(crown)
            points[:, 0] += lean[0] * np.clip(points[:, 2] - z, 0, None)
            points[:, 1] += lean[1] * np.clip(points[:, 2] - z, 0, None)
            put(w, "ash", points, faces, 1.0)
        elif pick.random() < 0.4:  # a ledge where a piece of the column next to it stayed behind
            slab = [ring(a, b, high - 7, wide * 0.95, turned), ring(a, b, high - 1, wide * 1.22, turned)]
            slab.append(ring(a, b, high + 2, wide * 1.12, turned, tilt=(pick.uniform(-0.1, 0.1), pick.uniform(-0.1, 0.1))))
            points, faces = prism(slab)
            points[:, :2] += np.array(lean) * (high - z)
            put(w, "ash", points, faces, 0.75)
        z = high


def fallen(w):
    """What broke off the needle lies around its foot: stumps of columns and pieces that toppled into the lake. All of it is low."""
    pick = w.random
    for k in range(34):
        a = k / 34 * math.tau + pick.uniform(-0.1, 0.1)
        far = pick.uniform(150, 225)
        x, y = math.cos(a) * far, math.sin(a) * far
        radius = pick.uniform(7, 15)
        kind = ("rock", "scorched", "rock")[k % 3]
        if k % 2:
            top = pick.uniform(-2, 18)
            tilt = (pick.uniform(-0.6, 0.6), pick.uniform(-0.6, 0.6))
            put(w, kind, *prism([ring(x, y, -30, radius, a), ring(x, y, top, radius * 0.9, a, tilt=tilt)]), 0.8)
            put(w, "ash", *prism([ring(x, y, top - 1, radius * 0.8, a, tilt=tilt), ring(x, y, top + 1.5, radius * 0.6, a, tilt=tilt)]), 1.0)
            continue
        # A piece that lies: a column turned on its side, pointing away from the needle.
        way = a + pick.uniform(-0.7, 0.7)
        long = pick.uniform(34, 70)
        rings = [ring(0, 0, 0, radius * 0.8, 0), ring(0, 0, 3, radius, 0), ring(0, 0, long, radius * 0.85, 0, tilt=(0.5, 0.2))]
        points, faces = prism(rings)
        turn = Matrix.Rotation(way, 3, "Z") @ Matrix.Rotation(math.radians(pick.uniform(82, 96)), 3, "Y")
        points = points @ np.array(turn, np.float32).T + np.array((x, y, pick.uniform(-8, 0)), np.float32)
        put(w, kind, points, faces, pick.uniform(0.7, 1.0))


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
    # Columns of very unlike widths, three to one: the wide ones first, then thinner ones into what is left between them.
    columns = []
    for radius, tries in ((27, 120), (20, 250), (14, 700), (9.5, 1500)):
        for _ in range(tries):
            x, y = pick.uniform(-200, 200), pick.uniform(-200, 200)
            if math.hypot(x, y) > 215:
                continue
            if any(math.hypot(x - a, y - b) < (radius + other) * 0.8 for a, b, _, other in columns):
                continue
            u, v = ((a - low) / r.step for a, low in zip((x, y), r.low))
            line = ndimage.map_coordinates(r.d, [np.full(r.d.shape[2], u), np.full(r.d.shape[2], v), np.arange(r.d.shape[2])], order=1)
            inside = np.flatnonzero(line < 0)
            if len(inside):
                top = float(r.low[2] + inside.max() * r.step) + pick.uniform(-30, 20)
                if top > -40:
                    columns.append((x, y, top, radius))
    for x, y, top, radius in columns:
        column(w, x, y, top, radius * pick.uniform(1.0, 1.1), pick)
    fallen(w)
    # Shoulders that jut out of the needle, high over the mechs, each a few columns that lean away from it.
    for way, low, high, far in ((-100, 90, 215, 62), (20, 180, 300, 40), (128, 130, 262, 52), (-10, 40, 130, 100)):
        a = math.radians(way)
        out, side = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        for aside, shorter, radius in ((0, 0, 21), (24, 34, 13), (-20, 52, 15)):
            x, y = out[0] * far * 0.55 + side[0] * aside, out[1] * far * 0.55 + side[1] * aside
            lean = 0.55 * far / (high - low)
            column(w, x, y, high - shorter, radius, pick, lean=(out[0] * lean, out[1] * lean), bottom=low - 30)
    # The cracks: up the face of the needle, along the outermost column that still stands as high, with branches.
    for number, way in enumerate(CRACKS):
        path, z, a = [], -52.0, math.radians(way)
        highest = (470, 330, 410, 250)[number]
        while z < highest:
            ahead = np.array((math.cos(a), math.sin(a)))
            far = [
                (x * ahead[0] + y * ahead[1] + radius * 0.95, x, y, radius)
                for x, y, top, radius in columns
                if top > z + 8 and abs(x * -ahead[1] + y * ahead[0]) < max(radius, 14)
            ]
            if not far:
                break
            along, x, y, radius = max(far)
            aside = x * -ahead[1] + y * ahead[0]
            # Just outside of the flat side of that column, zigzagging across it.
            at = ahead * (along + 1.5) + np.array((-ahead[1], ahead[0])) * (aside + pick.uniform(-7, 7))
            path.append((np.array((at[0], at[1], z)), ahead))
            z += pick.uniform(18, 32)
            a += math.radians(pick.uniform(-5, 5))
        # Bright and wide below, thin and dull at its end.
        upper = len(path) * 2 // 3
        vein(w, "lava", path[: upper + 1], 9.0, 6.0)
        if len(path) - upper > 1:
            vein(w, "ember", path[upper:], 4.5, 4.0)
        vein(w, "melt", [(p + np.array((o[0], o[1], 0)) * 2.4, o) for p, o in path[: len(path) * 3 // 5]], 3.6, 3.0)
        for index in range(2, len(path) - 1, 3):
            p, ahead = path[index]
            side = np.array((-ahead[1], ahead[0], 0.0)) * (1 if (index + number) % 2 else -1)
            back = np.array((ahead[0], ahead[1], 0.0))
            branch = [(p, ahead)]
            for step in (1, 2):
                branch.append((p + side * (13 * step) + np.array((0, 0, 11 * step + pick.uniform(-5, 5))) - back * (3 * step), ahead))
            vein(w, "lava" if index < upper else "ember", branch, 5.5, 4.0)
    # Its tip still glows.
    x, y, top, _ = max(columns, key=lambda c: c[2])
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
