"""The Spine: a needle of lava eleven mechs high, pushed out of the crater's lake and still hot in its cracks. It broke into
columns as it cooled, as at the Devils Postpile (https://en.wikipedia.org/wiki/Columnar_jointing). Its broken points and the glow inside its cracks, hot in the middle
and dull at the rim, are from the crust of Kilauea's lava: https://www.usgs.gov/volcanoes/kilauea/photo-and-video-chronology
Drill crews came for its
heat and lie flat around it. It follows the spine that grew 1,000 feet out of Mount Pelee in 1903:
https://www.usgs.gov/media/images/volcanic-spine-mt-pelee"""

import math

import numpy as np
from mathutils.bvhtree import BVHTree
from scipy import ndimage

from nature import Landmark, Rock
from small import *

# Fresh rock is darker than the old cliffs around the crater, but not black: black, the needle was a flat cut-out in Studio. Pale
# ash lies on its broken heads and ledges, and its feet are scorched red by the lake. What glows is Neon, and it fades upward.
KINDS = {
    "rock": dict(code="#76635c"),
    "ash": dict(code="#88736b"),
    "scorched": dict(code="#86493a"),
    # The two walls of a groove with lava in it, a little darker than the columns.
    "bed": dict(code="#584742"),
    "lava": dict(code="#ff6410", glow=1.2),
    "ember": dict(code="#b83a0c", glow=1.2),
    "melt": dict(code="#ffb42a", glow=1.2),
}
# Where the cracks with lava run up, in degrees around the needle.
CRACKS = (-148, -32, 76, 168)
BOTTOM = -60


def body():
    """The shape that the columns are broken out of."""
    r = Rock((-250, -250, -50), (250, 250, 830), 3.2, seed=23)
    r.limb([(0, 0, -60, 168), (-6, 4, 14, 154), (-12, 6, 146, 132), (-6, 8, 347, 104), (8, 4, 510, 76), (22, -1, 633, 40), (33, -5, 710, 23), (43, -10, 798, 3)], 24, 0.8, 0.5)
    r.limb([(-100, 66, -60, 74), (-106, 64, 84, 46), (-102, 58, 246, 31), (-92, 50, 347, 7)], 22)
    r.limb([(114, -62, -60, 70), (116, -66, 56, 46), (108, -68, 189, 28), (100, -64, 266, 7)], 22)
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
        high = z + pick.uniform(75, 180)
        last = high > top - 30
        high = top if last else high
        a, b = x + pick.uniform(-1.6, 1.6) + lean[0] * (z - bottom), y + pick.uniform(-1.6, 1.6) + lean[1] * (z - bottom)
        wide = radius * pick.uniform(0.94, 1.05)
        # What reaches highest ends in a point.
        thin = 0.45 if last and top > 615 else 0.9 if last else 1.0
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
        tone = pick.uniform(0.6, 1.0)
        if last:  # its head broke off in a jagged point, off to one side: no flat six-sided end that looks like a loose plate
            sides = rings[-1]
            sides[:, 2] += np.array([pick.uniform(-0.8, 0.5) * head for _ in range(6)], np.float32)
            apex = ring(a + pick.uniform(-0.4, 0.4) * head, b + pick.uniform(-0.4, 0.4) * head, high + head * pick.uniform(-0.35, 0.3), 0.6, turned)
            rings.append(apex)
            points, faces = prism(rings)
            points[:, 0] += lean[0] * np.clip(points[:, 2] - z, 0, None)
            points[:, 1] += lean[1] * np.clip(points[:, 2] - z, 0, None)
        # Each block is a little darker or paler, and darker at its foot.
        shade = np.clip(tone - 0.3 * (points[:, 2] < z + 4), 0.3, 1)
        put(w, "scorched" if z < 0 and pick.random() < 0.6 else "rock", points, faces, shade)
        if not last and pick.random() < 0.4:  # a ledge where a piece of the column next to it stayed behind
            c, d = a + pick.uniform(-0.25, 0.25) * wide, b + pick.uniform(-0.25, 0.25) * wide  # out on one side only
            slab = [ring(a, b, high - 7, wide * 0.9, turned), ring(c, d, high - 1, wide * 1.15, turned)]
            slab.append(ring(c, d, high + 2, wide * 1.02, turned, tilt=(pick.uniform(-0.25, 0.25), pick.uniform(-0.25, 0.25))))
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


def strip(w, kind, samples, out):
    """A skin on the rock, `out` studs in front of it at its left and right edge, its back sunk into the stone."""
    if len(samples) < 2:
        return
    left_out, right_out = out
    rings = [
        np.array([left + ahead * left_out, right + ahead * right_out, right - ahead * 3, left - ahead * 3], np.float32)
        for left, right, ahead in samples
    ]
    points, faces = prism(rings)
    # A turn the other way around would show its inside only.
    a, b, c = (points[faces[:, k]] - points.mean(0) for k in range(3))
    if (a * np.cross(b, c)).sum() < 0:
        faces = faces[:, ::-1]
    put(w, kind, points, faces, 1.0)


def crack(w, rock, way, line, layers, beside=0.0, wide_as=1.0):
    """A strip along `line`, places of (aside, height, width of the crack) as seen from `way`: `beside` widths off its middle
    and `wide_as` widths wide. Every edge of it is cast onto the columns, and it breaks off where the rock steps back, so no
    piece of it hangs in the air."""
    ahead = np.array((math.cos(way), math.sin(way), 0.0))
    side = np.array((-ahead[1], ahead[0], 0.0))
    for kind, out in layers:
        run, before = [], None
        for aside, z, wide in line:
            edges, depths = [], []
            for edge in (-0.5, 0.5):
                start = ahead * 500 + side * (aside + (beside + edge * wide_as) * wide) + np.array((0.0, 0.0, z))
                hit = rock.ray_cast(Vector(start.tolist()), Vector((-ahead).tolist()))[0]
                if hit is not None:
                    edges.append(np.array(hit))
                    depths.append(float(edges[-1] @ ahead))
            if len(edges) == 2 and abs(depths[0] - depths[1]) > 9:  # one edge past the rim of a column: stay on the front one
                front = int(depths[1] > depths[0])
                narrow = edges[1 - front] + ahead * (depths[front] - depths[1 - front])
                edges[1 - front] = edges[front] * 0.8 + narrow * 0.2
                depths[1 - front] = depths[front]
            depth = sum(depths) / 2 if len(edges) == 2 else None
            if depth is None or (before is not None and abs(depth - before) > 11):
                strip(w, kind, run, out)
                run = []
            if depth is not None:
                run.append((edges[0], edges[1], ahead))
            before = depth
        strip(w, kind, run, out)


def groove(w, rock, way, line, hot=True):
    """A crack that lies in a groove: two walls of dark rock stand out on its sides, the lava lies deep between them, and
    only the inner edge of each wall glows."""
    for turn in (-1, 1):
        # Each wall rises toward the crack and fades into the column on its other side.
        outer, inner = 0.6, 5.0
        crack(w, rock, way, line, (("bed", (outer, inner) if turn < 0 else (inner, outer)),), turn * 1.15, 1.3)
        crack(w, rock, way, line, (("ember", (inner - 0.8, inner - 0.8)),), turn * 0.53, 0.14)
    crack(w, rock, way, line, (("lava", (1.0, 1.0)),))
    if hot:
        crack(w, rock, way, line, (("melt", (1.6, 1.6)),), 0.0, 0.4)


def veins(w):
    """The cracks with lava: 20 game studs wide at the foot and 3 at the top, and they branch."""
    pick = w.random
    points, faces = [], []
    for stones in w.stones.values():
        for p, f, *_ in stones:
            faces += (f + len(points)).tolist()
            points += p.tolist()
    rock = BVHTree.FromPolygons(points, faces)
    for number, way in enumerate(CRACKS):
        highest = (690, 470, 590, 350)[number]
        knees = [(-52.0, 0.0, 1.0)]  # height, aside, how wide here next to what is usual
        while knees[-1][0] < highest:
            z, aside, _ = knees[-1]
            knees.append((z + pick.uniform(18, 40), aside * 0.6 + pick.uniform(-15, 15), pick.uniform(0.75, 1.2)))
        heights, asides, widths = (np.array(v) for v in zip(*knees))
        line = []
        for z in np.arange(-52.0, highest, 5.0):
            share = max(0.0, z / highest)
            wide = (8.0 - 6.8 * share) * float(np.interp(z, heights, widths))
            line.append((float(np.interp(z, heights, asides)), float(z), wide))
        split = len(line) * 3 // 5
        groove(w, rock, math.radians(way), line[: split + 1])
        groove(w, rock, math.radians(way), line[split:], hot=False)
        for index in range(12, len(line) - 6, 17):
            aside, z, wide = line[index]
            turn = 1 if (index + number) % 2 else -1
            branch = [(aside + turn * 4.2 * k, z + 5.0 * k + pick.uniform(-2, 2), wide * 0.65 * (1 - k / 10)) for k in range(9)]
            groove(w, rock, math.radians(way), branch, hot=False)


def spine(w):
    r = body()
    pick = w.random
    # Columns of very unlike widths, three to one: the wide ones first, then thinner ones into what is left between them.
    columns = []
    for radius, tries in ((38, 100), (23, 300), (14, 700), (8, 1800)):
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
    # Shoulders that jut out of the needle, high over the mechs, each a few columns that lean away from it.
    for way, low, high, far in ((-100, 126, 300, 70), (20, 250, 420, 46), (128, 180, 366, 60), (-10, 56, 182, 110)):
        a = math.radians(way)
        out, side = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        for aside, shorter, radius in ((0, 0, 21), (24, 34, 13), (-20, 52, 15)):
            x, y = out[0] * far * 0.55 + side[0] * aside, out[1] * far * 0.55 + side[1] * aside
            lean = 0.55 * far / (high - low)
            column(w, x, y, high - shorter, radius, pick, lean=(out[0] * lean, out[1] * lean), bottom=low - 30)
    veins(w)
    fallen(w)  # after the cracks, or they would be cast onto what lies in front of the needle
    # Its tip still glows.
    x, y, top, _ = max(columns, key=lambda c: c[2])
    rings = [ring(x, y, top - 22, 3, 0), ring(x, y, top - 4, 6.5, 0.3), ring(x + 2, y - 1, top + 15, 0.8, 0.6)]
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
