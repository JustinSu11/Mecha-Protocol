"""The Spine: a needle of lava eleven mechs high, pushed out of the crater's lake and still hot in its cracks. It broke into
columns as it cooled, as at the Devils Postpile (https://en.wikipedia.org/wiki/Columnar_jointing). Its broken points and the glow inside its cracks, hot in the middle
and dull at the rim, are from the crust of Kilauea's lava: https://www.usgs.gov/volcanoes/kilauea/photo-and-video-chronology
Drill crews came for its
heat and lie flat around it. It follows the spine that grew 1,000 feet out of Mount Pelee in 1903:
https://www.usgs.gov/media/images/volcanic-spine-mt-pelee"""

import math

import numpy as np
from mathutils.bvhtree import BVHTree

import arena_export
import lava
from nature import Landmark, Rock
from small import *

# The needle has the warm dark gray-brown of the cliffs around it, with darker beds in fine layers. Its feet are scorched by the lake. What glows is Neon, which Roblox draws much lighter, so it's kept deep.
KINDS = {
    "rock": dict(code="#a28777"),
    "bed": dict(code="#927a6e"),
    "scorched": dict(code="#b0673e"),
    "crust": dict(code="#5e4e4c"),
    "lava": dict(code="#d8480a", glow=1.2),
    "ember": dict(code="#8e2a08", glow=1.2),
    "melt": dict(code="#f08c16", glow=1.2),
}
# The wounds with lava: degrees around the needle, how high it starts and ends, how wide it is where it starts and how far
# aside of the middle. They are cracks that are widest and hottest where they leave the lake, and close as they climb. A few
# short ones open higher up.
CRACKS = (
    (-150, -60, 380, 44, -18),
    (-118, -60, 170, 34, 34),
    (-62, -60, 210, 30, -20),
    (38, -60, 400, 48, 10),
    (78, -60, 150, 28, -44),
    (158, -60, 260, 36, 16),
    (-135, 430, 560, 10, 4),
    (-20, 250, 350, 9, 22),
    (60, 470, 590, 9, -6),
)
# The middle of the needle at each height: it leans as it rises.
LEAN = ((-60, -14, 0), (70, -10, 0), (220, -2, 2), (400, 20, 0), (560, 42, -4), (700, 62, -7), (830, 86, -10))


def middle(z):
    heights, x, y = zip(*LEAN)
    return np.interp(z, heights, x), np.interp(z, heights, y)


def path(pick, start, highest, aside):
    """Where a wound runs: heights, and how far aside of the needle's middle. It turns at uneven steps and drifts, so it's no
    zigzag."""
    knees, drift = [(float(start), float(aside))], pick.uniform(-7, 7)
    while knees[-1][0] < highest:
        z, far = knees[-1]
        drift = float(np.clip(drift + pick.uniform(-8, 8), -13, 13))
        knees.append((z + pick.uniform(14, 44), far * 0.86 + aside * 0.14 + drift + pick.uniform(-7, 7)))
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
    # Shoulders and lower spires against its flanks, so it is a mountain of stone and no pole.
    r.limb([(-30, -96, -60, 72), (-22, -92, 120, 44), (-12, -76, 300, 4)], 18)
    r.limb([(60, 40, -60, 84), (48, 34, 190, 46), (44, 24, 340, 8)], 24)
    r.limb([(-66, -22, -60, 80), (-54, -14, 170, 48), (-30, -6, 330, 10)], 24)
    pick = np.random.default_rng(31)
    for k in range(13):
        a = k / 13 * math.tau + pick.uniform(-0.18, 0.18)
        far, high = pick.uniform(172, 228), pick.uniform(-18, 40)
        x, y = math.cos(a) * far, math.sin(a) * far
        r.limb([(x, y, -75, pick.uniform(20, 36)), (x + pick.uniform(-18, 18), y + pick.uniform(-18, 18), high, 3)], 8)
    r.warp(150, 17)
    r.joints(46, 13)
    r.veins(95, 0.05, 13, 0.22)
    r.layers((18, 44), 5.5)
    r.wear(((58, 8.0), (23, 5.0), (11, 2.2)))
    cx, cy = middle(r.z)
    for (way, start, highest, foot, _), run in zip(CRACKS, paths):
        a = math.radians(way)
        c, s = math.cos(a), math.sin(a)
        ahead = (r.x - cx) * c + (r.y - cy) * s
        aside = (r.y - cy) * c - (r.x - cx) * s - run(r.z)
        share = np.clip((r.z - start) / (highest - start), 0, 1)
        half = foot * (1 - share) * 0.45 + 3
        inside = (1 - np.clip((np.abs(aside) - half) / 8, 0, 1)) * (ahead > 0)
        inside *= np.clip((highest + 20 - r.z) / 40, 0, 1) * np.clip((r.z - start + 20) / 40, 0, 1)
        r.d += (inside * (7 + 9 * (1 - share))).astype(np.float32)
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
    """The lava in the wounds: thin crooked cracks of uneven width, dull at their rims. Only low down, where they are widest,
    they are hot and bright. Upward they cool and close."""
    rock = BVHTree.FromPolygons(v.tolist(), f.tolist())
    pick = np.random.default_rng(57)
    for (way, start, highest, foot, _), run in zip(CRACKS, paths):
        a = math.radians(way)
        heights = np.arange(start - 12.0 if start < 0 else start, highest, 6.0)
        uneven = np.interp(heights, heights[::4], pick.uniform(0.35, 1.45, len(heights[::4])))
        line = []
        for z, much in zip(heights, uneven):
            share = float(np.clip((z - start) / (highest - start), 0, 1))
            x, y = middle(z)
            aside = float(run(z) + y * math.cos(a) - x * math.sin(a))
            swell = 1.0 if start < 0 else 0.3 + 0.7 * math.sin(math.pi * share)
            # Toward its foot the lava spreads out, as it does where it leaves a crack on Kilauea.
            flare = 1.0 + 1.3 * max(0.0, 1 - (z + 60) / 210) if start < 0 else 1.0
            line.append((aside, float(z), float((foot * (1 - share) ** 1.5 * much * flare + 3.5) * swell)))
        low = len(line) if start > 0 else len(line) * 2 // 3
        crack(w, rock, a, line, (("ember", (0.8, 0.8)),))
        crack(w, rock, a, line[:low], (("lava", (1.6, 1.6)),), 0.0, 0.68)
        if start < 0:
            crack(w, rock, a, line[: len(line) // 2], (("melt", (2.4, 2.4)),), 0.06, 0.36)
        # Fine cracks leave it to the sides.
        for index in range(6, len(line) * 3 // 4, 11):
            aside, z, wide = line[index]
            turn = 1 if pick.random() < 0.5 else -1
            out, up = aside + turn * wide * 0.3, z
            branch = []
            for k in range(int(pick.integers(3, 7))):
                branch.append((out, up, max(5.5 - k, 1.2)))
                out, up = out + turn * pick.uniform(2, 11), up + pick.uniform(1, 12)
            crack(w, rock, a, branch, (("ember" if z > 180 else "lava", (1.3, 1.3)),))


def lump(pick, at, size, tall, sides, lean=0.0, turned=0.0):
    """A broken block or column: `sides` flat sides, a chamfered top that broke off aslant and a foot that spreads."""
    rings = []
    angles = turned + np.arange(sides) / sides * math.tau + pick.uniform(-0.16, 0.16, sides)
    far = size * pick.uniform(0.84, 1.14, sides)
    tip = pick.uniform(-0.28, 0.28, 2)
    for high, wide in ((-0.3, 1.2), (0.08, 1.0), (0.55, 0.96), (0.93, 0.93), (1.0, 0.7)):
        x, y = np.cos(angles) * far * wide, np.sin(angles) * far * wide
        z = high * tall + (x * tip[0] + y * tip[1]) * max(high, 0) ** 3 + pick.uniform(-0.04, 0.04, sides) * size
        rings.append(np.c_[x + at[0] + z * lean * math.cos(turned), y + at[1] + z * lean * math.sin(turned), z + at[2]])
    return prism([np.array(ring, np.float32) for ring in rings])


def rubble(w):
    """Broken columns of basalt in clusters at the foot, and talus between them."""
    pick = np.random.default_rng(64)
    for a in (-158, -100, -38, 12, 62, 112, 176):
        a = math.radians(a + pick.uniform(-9, 9))
        far = pick.uniform(168, 205)
        cx, cy = math.cos(a) * far, math.sin(a) * far
        for n in range(int(pick.integers(6, 11))):
            x, y = cx + pick.uniform(-34, 34), cy + pick.uniform(-34, 34)
            inward = max(0.0, far + 40 - math.hypot(x, y)) / 70
            tall = float(pick.uniform(26, 62) + 95 * inward * pick.random())
            size = float(pick.uniform(11, 17))
            points, faces = lump(pick, (x, y, -78), size, tall, 6, pick.uniform(0.02, 0.16), a + math.pi)
            put(w, "bed" if n % 3 else "rock", points, faces, pick.uniform(0.78, 1.0))
            if tall > 50:
                w.solid.append({"shape": "Block", "size": [round(size * 1.6, 2), round(size * 1.6, 2), round(tall, 2)], "frame": Matrix.Translation((x, y, -78 + tall / 2))})
        for n in range(16):
            x, y = cx + pick.uniform(-75, 75), cy + pick.uniform(-75, 75)
            size = float(pick.uniform(5, 17) if n else 24)
            points, faces = lump(pick, (x, y, -73), size, size * pick.uniform(0.7, 1.3), int(pick.integers(5, 8)), pick.uniform(-0.4, 0.4), pick.uniform(0, 6.3))
            put(w, ("scorched", "bed", "rock")[n % 3], points, faces, pick.uniform(0.75, 1.0))


def cooled(w):
    """The crusted rim of the lake and the tongues of lava that ran over it and set in ropes, as pahoehoe does:
    https://en.wikipedia.org/wiki/P%C4%81hoehoe. They lie on the ground that lava.lake() makes."""
    cells = w.heights.shape
    grid = lambda size, seed: arena_export.noise(cells, size, seed)
    wobble = grid(130, 88) * 34 + grid(40, 89) * 12
    pick = np.random.default_rng(73)

    def reach(a):
        far = lava.LAKE_REACH
        for _ in range(3):
            p = w.place @ Vector((math.cos(a) * far, math.sin(a) * far, 0))
            far = lava.LAKE_REACH + w._height(p.x, p.y, wobble)
        return far

    def land(x, y, shore):
        bank = lava.LAKE + lava.PLATE + max(0.0, math.hypot(x, y) - shore) * 0.3 - w.place.translation.z
        return min(w.ground_at(x, y), bank)

    def flow(spine, halves, high, waves):
        """A flat tongue along points: its rims lie in the ground, and ropes run across it, bowed downstream."""
        across = np.linspace(-1, 1, 9)
        points, length = [], 0.0
        for k, (at, half) in enumerate(zip(spine, halves)):
            way = spine[min(k + 1, len(spine) - 1)] - spine[max(k - 1, 0)]
            way = way / np.linalg.norm(way)
            side = np.array((-way[1], way[0]))
            length += float(np.linalg.norm(at - spine[max(k - 1, 0)]))
            for u in across:
                x, y = at + side * u * half
                rope = math.sin((length - 14 * (1 - u * u)) / waves * math.tau) * 1.5
                lift = -2.5 if abs(u) == 1 or k in (0, len(spine) - 1) else high * (1 - u**4) + rope
                points.append((x, y, land(x, y, reach(math.atan2(y, x))) + lift))
        faces = []
        for k in range(len(spine) - 1):
            for j in range(8):
                a = k * 9 + j
                faces += [(a, a + 9, a + 10), (a, a + 10, a + 1)]
        points, faces = np.array(points, np.float32), np.array(faces)
        a, b, c = (points[faces[:, k]] for k in range(3))
        if np.cross(b - a, c - a)[:, 2].sum() < 0:
            faces = faces[:, ::-1]
        put(w, "crust", points, faces, pick.uniform(0.8, 1.0))

    # The rim: overlapping slabs along the shore, with gaps where the lava spilled.
    a = 0.0
    while a < math.tau - 0.2:
        long = pick.uniform(0.2, 0.42)
        spine = [np.array((math.cos(t), math.sin(t))) * (reach(t) + 9 + pick.uniform(-4, 4)) for t in np.linspace(a, a + long, 14)]
        halves = (6 + 15 * np.sin(np.linspace(0.12, math.pi - 0.12, 14))) * pick.uniform(0.7, 1.2, 14)
        flow(spine, halves, pick.uniform(3.5, 6.5), 19)
        a += long + pick.uniform(-0.05, 0.09)
    for k in range(11):
        t = k / 11 * math.tau + pick.uniform(-0.2, 0.2)
        start = reach(t)
        long, bend = pick.uniform(60, 165), pick.uniform(-0.2, 0.2)
        share = np.linspace(0, 1, 26)
        spine = [np.array((math.cos(t + bend * s * s), math.sin(t + bend * s * s))) * (start - 6 + long * s) for s in share]
        wide = pick.uniform(20, 38)
        halves = wide * (0.55 + 0.45 * np.sin(share * math.pi * 2.6 + k) ** 2) * (1 - share**6 * 0.7)
        flow(spine, halves, pick.uniform(3, 5), 15)


def spine(w):
    pick = np.random.default_rng(12)
    paths = [path(pick, start, highest, aside) for _, start, highest, _, aside in CRACKS]
    r = body(paths)
    v, f = layered(w, r)
    wounds(w, v, f, paths)
    rubble(w)
    cooled(w)
    # What mechs and shots touch.
    for centre, size in r.boxes(18.0):
        w.solid.append({"shape": "Block", "size": [round(float(s), 2) for s in size], "frame": Matrix.Translation(centre.tolist())})


def steam_vent(w):
    """A steam vent, in meters: a low torn cone of rusty cinder with a crust of pale sulfur around its dark mouth, and smaller
    ones beside it, as at Sulphur Banks on Kilauea."""
    r = w.random
    count = 11
    for x, y, size in ((0, 0, 2.0), (7.4, 3.6, 1.1), (-4.6, 6.4, 0.8), (-6.8, -4.0, 0.6)):
        torn = [r.uniform(0.7, 1.3) for _ in range(count)]
        lifted = [r.uniform(0.85, 1.15) for _ in range(count)]
        rings = []
        for wide, high in ((4.2, -0.3), (2.9, 0.5), (1.8, 1.5), (1.2, 2.0), (0.7, 1.2), (0.15, 0.8)):
            rings.append([
                (x + math.cos(k / count * math.tau) * wide * torn[k] * size, y + math.sin(k / count * math.tau) * wide * torn[k] * size,
                 high * size * (lifted[k] if high > 0 else 1))
                for k in range(count)
            ])
        for paint, low, top in zip(("rusted", "old_ochre", "bone", "bone", "dark"), rings, rings[1:]):
            faces = [(k, (k + 1) % count, count + (k + 1) % count, count + k) for k in range(count)]
            w.flat(paint, [Vector(p) for p in low + top], faces)


own(steam_vent)


def camp(w):
    pick = w.random
    for x, y in lava.VENTS:
        w.put("steam_vent", w.at(x, y, pick.uniform(0, 360), 8), "rusted")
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
