"""The Spine: a needle of lava eleven mechs high, pushed out of the crater's lake and still hot in its cracks. It broke into
columns as it cooled, as at the Devils Postpile (https://en.wikipedia.org/wiki/Columnar_jointing). Its broken points and the glow inside its cracks, hot in the middle
and dull at the rim, are from the crust of Kilauea's lava: https://www.usgs.gov/volcanoes/kilauea/photo-and-video-chronology
Drill crews came for its
heat and lie flat around it. It follows the spine that grew 1,000 feet out of Mount Pelee in 1903:
https://www.usgs.gov/media/images/volcanic-spine-mt-pelee"""

import math

import numpy as np
from mathutils.bvhtree import BVHTree

from nature import Landmark, Rock
from small import *

# The needle has the warm dark gray-brown of the cliffs around it, with darker beds in fine layers. Its feet are scorched by the lake. What glows is Neon, which Roblox draws much lighter, so it's kept deep.
KINDS = {
    "rock": dict(code="#957d74"),
    "bed": dict(code="#7b665f"),
    "scorched": dict(code="#7c4a3a"),
    "lava": dict(code="#d8480a", glow=1.2),
    "ember": dict(code="#8e2a08", glow=1.2),
    "melt": dict(code="#f06a10", glow=1.2),
}
# The wounds with lava: degrees around the needle, how high it starts, and how wide it is at the foot.
CRACKS = ((-148, 600, 56), (-62, 330, 36), (40, 640, 48), (160, 420, 40))
# The middle of the needle at each height: it leans as it rises.
LEAN = ((-60, -14, 0), (70, -10, 0), (220, -2, 2), (400, 20, 0), (560, 42, -4), (700, 62, -7), (830, 86, -10))


def middle(z):
    heights, x, y = zip(*LEAN)
    return np.interp(z, heights, x), np.interp(z, heights, y)


def path(pick, start, highest):
    """Where a wound runs: heights, and how far aside of the needle's middle."""
    knees = [(-60.0, 0.0)]
    while knees[-1][0] < highest:
        z, aside = knees[-1]
        knees.append((z + pick.uniform(34, 70), aside * 0.5 + pick.uniform(-20, 20)))
    heights, asides = (np.array(v) for v in zip(*knees))
    return lambda z: np.interp(z, heights, asides)


def body(paths):
    """The needle: a broad foot, one leaning point, a few horns at its sides and teeth of rock in the lake. The wounds are cut
    into it, so the lava lies deep inside the rock."""
    r = Rock((-280, -280, -80), (280, 280, 870), 4.0, seed=23)
    radii = (190, 118, 84, 64, 46, 29, 9)
    r.limb([(x, y, z, radius) for (z, x, y), radius in zip(LEAN, radii)], 18, 0.85, 0.5)
    r.limb([(-98, 46, -60, 74), (-112, 52, 130, 36), (-124, 58, 250, 20), (-134, 62, 372, 3)], 14)
    r.limb([(108, -70, -60, 64), (124, -80, 80, 28), (138, -88, 205, 3)], 14)
    r.limb([(30, 100, -60, 66), (50, 108, 180, 28), (70, 114, 430, 3)], 14)
    r.limb([(12, -34, 250, 60), (-4, -62, 420, 22), (-10, -70, 500, 3)], 12)
    pick = np.random.default_rng(31)
    for k in range(13):
        a = k / 13 * math.tau + pick.uniform(-0.18, 0.18)
        far, high = pick.uniform(172, 228), pick.uniform(-18, 40)
        x, y = math.cos(a) * far, math.sin(a) * far
        r.limb([(x, y, -75, pick.uniform(20, 36)), (x + pick.uniform(-18, 18), y + pick.uniform(-18, 18), high, 3)], 8)
    r.warp(150, 17)
    r.joints(46, 13)
    r.layers((13, 30), 4.5)
    r.wear(((58, 8.0), (23, 5.0), (11, 2.2)))
    cx, cy = middle(r.z)
    for (way, highest, foot), run in zip(CRACKS, paths):
        a = math.radians(way)
        c, s = math.cos(a), math.sin(a)
        ahead = (r.x - cx) * c + (r.y - cy) * s
        aside = (r.y - cy) * c - (r.x - cx) * s - run(r.z)
        share = np.clip(r.z / highest, 0, 1)
        half = (foot * (1 - share) ** 1.2 + 6) * 0.8
        inside = (1 - np.clip((np.abs(aside) - half) / 9, 0, 1)) * (ahead > 0) * np.clip((highest + 25 - r.z) / 50, 0, 1)
        r.d += (inside * (11 + 9 * (1 - share))).astype(np.float32)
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


def put(w, kind, points, faces, shade):
    count = len(points)
    w.stones.setdefault(kind, []).append((points, faces, np.broadcast_to(shade, count), np.zeros(count), np.zeros(count)))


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


def layered(w, r):
    """The needle's mesh, split by what each face is: rock, its darker beds and a scorched foot."""
    v, f = r.mesh(19000)
    dark, edge = r.shade(v)
    a, b, c = (v[f[:, k]] for k in range(3))
    mid = (a + b + c) / 3
    wave = mid[:, 2] + mid[:, 0] * 0.06 + 9 * np.sin(mid[:, 0] / 61) + 9 * np.sin(mid[:, 1] / 47)
    kind = np.where((np.sin(wave / 7.5) + np.sin(wave / 17.0)) > 0.95, 1, 0)
    kind[mid[:, 2] < -48 + 14 * np.sin(mid[:, 0] / 33) * np.sin(mid[:, 1] / 29)] = 2
    for number, name in enumerate(("rock", "bed", "scorched")):
        faces = f[kind == number]
        used, faces = np.unique(faces, return_inverse=True)
        points = v[used]
        w.stones.setdefault(name, []).append(
            (points, faces.reshape(-1, 3), dark[used], edge[used], np.zeros(len(used)))
        )
    return v, f


def wounds(w, v, f, paths):
    """The lava in the wounds: a broad stream that is hot in its middle and dull at its rims, wider at the bottom, and it runs
    down into the lake."""
    rock = BVHTree.FromPolygons(v.tolist(), f.tolist())
    for (way, highest, foot), run in zip(CRACKS, paths):
        a = math.radians(way)
        line = []
        for z in np.arange(-72.0, highest, 6.0):
            share = max(0.0, z / highest)
            x, y = middle(z)
            aside = float(run(z) + y * math.cos(a) - x * math.sin(a))
            wide = foot * (1 - share) ** 1.2 + 4 + 2.5 * math.sin(z / 23 + way)
            line.append((aside, float(z), float(wide)))
        crack(w, rock, a, line, (("ember", (1.0, 1.0)),))
        crack(w, rock, a, line, (("lava", (2.0, 2.0)),), 0.0, 0.66)
        crack(w, rock, a, line[: len(line) * 2 // 3], (("melt", (3.0, 3.0)),), 0.08, 0.24)
        for index in range(14, len(line) - 8, 19):
            aside, z, wide = line[index]
            turn = 1 if index % 2 else -1
            branch = [(aside + turn * (wide * 0.3 + 6.5 * k), z + 5.5 * k + 3 * math.sin(k * 2.3), wide * 0.3 * (1 - k / 9)) for k in range(8)]
            crack(w, rock, a, branch, (("lava", (1.5, 1.5)),))


def spine(w):
    pick = np.random.default_rng(12)
    paths = [path(pick, -60, highest) for _, highest, _ in CRACKS]
    r = body(paths)
    v, f = layered(w, r)
    wounds(w, v, f, paths)
    # What mechs and shots touch.
    for centre, size in r.boxes(18.0):
        w.solid.append({"shape": "Block", "size": [round(float(s), 2) for s in size], "frame": Matrix.Translation(centre.tolist())})


def camp(w):
    pick = w.random
    # The lake reaches to 370 studs and the road runs around it at 440. The crews stand outside the road.
    around = lambda a, far: (math.cos(math.radians(a)) * (far + 240), math.sin(math.radians(a)) * (far + 240))
    for k, a in enumerate(range(-140, 220, 60)):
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
    w.tracks([(*around(a, 250 + 22 * math.sin(math.radians(a * 5))), 0) for a in range(-150, 170, 12)], 20, 11)


def landmark():
    w = Landmark("Spine", "caldera", 23)
    spine(w)
    camp(w)
    return w
