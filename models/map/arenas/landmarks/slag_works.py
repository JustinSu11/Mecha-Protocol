"""The Geyser: a mound of mineral with cones on top that still throw acid green water, which runs down through basins that
step down its sides. It follows Fly Geyser in Nevada, whose mound grew from an old well
(https://en.wikipedia.org/wiki/Fly_Geyser), and the terraces of Mammoth Hot Springs
(https://pubs.usgs.gov/bul/1444/report.pdf). The pumps that drew from it stand around its foot, and a mech has walked
through them."""

import math

import numpy as np
from scipy import ndimage as nd

import folders
from nature import Landmark, Rock, smoothstep
from small import *
from wrecks import METER, Wreck, along

KINDS = {
    "cream": dict(code="#dccb9a", rough=0.75, grain=0.14),
    "crust": dict(code="#f1ead0", rough=0.55, grain=0.08),
    "ochre_stone": dict(code="#c08a35", rough=0.75, grain=0.18),
    "rust_stone": dict(code="#99492a", rough=0.75, grain=0.18),
    "moss": dict(code="#6f8430", rough=0.6, grain=0.2),
    "acid": dict(code="#93d80c", rough=0.08, glow=0.34),
    "deep_acid": dict(code="#4f9a08", rough=0.05, glow=0.22),
    "foam": dict(code="#e2ff86", rough=0.3, glow=0.55),
}
# The landmark's place on the map: LANDMARK has none for this one, so it stands where scene.py and dress.py put it.
TURNED = 17
WHERE = (70 * math.cos(math.radians(TURNED)) + 45 * math.sin(math.radians(TURNED)), 70 * math.sin(math.radians(TURNED)) - 45 * math.cos(math.radians(TURNED)))
# Each step of the terraces: how far out it reaches, how high it is, how many basins go around it and where they start.
STEPS = [(196, 17, 13, 0.3), (172, 37, 12, 1.7), (146, 58, 11, 0.9), (121, 81, 9, 2.4), (99, 105, 8, 0.2)]
DEEP = 5.0  # of a basin under its rim
# The cones on top: x, y, how high its mouth is, how wide it is below and at the mouth.
CONES = [(-38, 16, 292, 48, 14), (60, -26, 240, 39, 12), (-66, -38, 204, 32, 11), (34, 68, 238, 31, 11)]


class Mound(Landmark):
    """A Landmark that is told where it stands."""

    def __init__(self, name, key, seed, x, y, turned):
        Wreck.__init__(self, name, seed)
        self.stones, self.gathered = {}, {}
        land = np.load(folders.run(key) + "ground.npz")
        self.heights, self.crust = land["h"], (land["look"] > 0).astype(np.float32)
        self.place = Matrix.Translation((x, y, self._height(x, y))) @ Matrix.Rotation(math.radians(turned), 4, "Z")


def mesh(w, kind, points, triangles):
    all_points, all_triangles = w.gathered.setdefault(kind, ([], []))
    n = len(all_points)
    all_points.extend(points)
    all_triangles.extend([(n + a, n + b, n + c) for a, b, c in triangles])


def edge_of(step, a):
    """How far out a step's rim lies at an angle, and how far it is from the wall between two basins (0 at the wall)."""
    far, _, count, first = STEPS[step]
    lobe = np.abs(np.sin(a * count / 2 + first + 0.5 * np.sin(a * 3 + step)))
    # It reaches farther to the southwest, where most of the water runs.
    lean = 1 + 0.09 * np.cos(a - 3.9) + 0.04 * np.sin(a * 2 + step * 2.1)
    return far * lean * (0.9 + 0.13 * lobe**0.55), lobe


def terraces(r):
    a, out = np.arctan2(r.y, r.x), np.hypot(r.x, r.y)
    out = out + (r.noise.rough(r.x / 45, r.y / 45, r.z / 70, 2) - 0.5) * 9
    for k, (_, high, _, _) in enumerate(STEPS):
        rim, lobe = edge_of(k, a)
        basin = smoothstep(5.0, 8.0, rim - out) * smoothstep(0.08, 0.2, lobe)
        top = high - DEEP * basin
        # Under its lip the wall goes back and hangs in flutes, as dripstone does.
        below = smoothstep(1.0, 9.0, high - r.z)
        flutes = np.abs(np.sin(a * rim / 7.5 + r.noise.rough(r.x / 30, r.y / 30, r.z / 90, 2) * 5))
        inset = below * (3 + 5.5 * flutes) - smoothstep(13.0, 24.0, high - r.z) * 7
        r.d = np.minimum(r.d, np.maximum(out - rim + inset, r.z - top).astype(np.float32))


def cones(r):
    top = Rock(tuple(r.low), tuple(r.low + (np.array(r.d.shape) - 1) * r.step), r.step, seed=67)
    pick = top.random
    top.limb([(0, 0, 40, 100), (-3, 0, 100, 76), (-8, 3, 132, 48)], 18)
    for x, y, high, wide, mouth in CONES:
        foot = (x * 0.5, y * 0.5, 60)
        middle = (x * 0.9, y * 0.9, 60 + (high - 60) * 0.55)
        top.limb([(*foot, wide * 1.35), (*middle, wide * 0.72), (x, y, high - 14, mouth * 1.15), (x, y, high, mouth)], 10)
        for _ in range(16):  # knobs where the water built it up
            t, a = pick.uniform(0.1, 0.85), pick.uniform(0, 2 * math.pi)
            far = wide * (1.15 - 0.75 * t)
            px, py, z = x * (0.6 + 0.4 * t) + math.cos(a) * far, y * (0.6 + 0.4 * t) + math.sin(a) * far, 70 + (high - 70) * t
            size = pick.uniform(7, 14) * (1.1 - 0.5 * t)
            top.limb([(px, py, z, size), (px + math.cos(a) * 3, py + math.sin(a) * 3, z - size * 1.1, size * 0.45)], 5)
    top.warp(48, 6)
    top.layers((7, 18), 2.6, (0.03, -0.02), 9)
    top.wear(((38, 4.0), (15, 2.2), (8, 0.9)))
    for x, y, high, _, mouth in CONES:  # their open mouths
        d = np.sqrt((top.x - x) ** 2 + (top.y - y) ** 2 + ((top.z - high - 6) * 0.95) ** 2) - mouth * 1.05
        top.cut(d, 3)
    r.add(top.d, 7.0)


def surface(r, cx, cy, z, a, far=260.0):
    """How far from an upright axis the rock's skin lies, at one height and angle."""
    out = np.arange(far, 0, -0.8)
    p = np.stack([cx + np.cos(a) * out, cy + np.sin(a) * out, np.full(len(out), z)])
    at = (p - r.low[:, None]) / r.step
    inside = np.nonzero(nd.map_coordinates(r.d, at, order=1, mode="nearest") < 0)[0]
    return float(out[inside[0]]) if len(inside) else 0.0


def ribbon(w, kind, rows):
    """A sheet of water through rows of points across it."""
    n = len(rows[0])
    points = [p for row in rows for p in row]
    triangles = []
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            a = i * n + j
            triangles += [(a, a + 1, a + n + 1), (a, a + n + 1, a + n)]
    mesh(w, kind, points, triangles)


def streams(w, r):
    """The water that runs from the cones' mouths down to the highest basins, and the pool in each mouth."""
    pick = w.random
    for x, y, high, _, mouth in CONES:
        ring = [Vector((x + math.cos(k * math.pi / 8) * mouth * 0.95, y + math.sin(k * math.pi / 8) * mouth * 0.95, high - 3)) for k in range(16)]
        mesh(w, "acid", ring + [Vector((x, y, high - 1.5))], [(k, (k + 1) % 16, 16) for k in range(16)])
        for n in range(3):
            a = math.radians(228) + (n - 1) * 1.8 + pick.uniform(-0.5, 0.5)
            rows = []
            steps = 34
            end = 100
            last = mouth
            for i in range(steps + 1):
                t = i / steps
                z = high + 1 - (high + 1 - end) * t
                aa = a + 0.22 * math.sin(t * 9 + n * 2 + x) * t
                half = 2.2 + 4.5 * t + math.sin(t * 23 + n) * 1.0
                lean = min(1, 0.6 + 0.4 * (z - 70) / (high - 70))
                cx, cy = x * lean, y * lean
                # Looked for just outside where it was a step higher, so that it never jumps to the next cone.
                middle = surface(r, cx, cy, z, aa, last + 9) if i else mouth * 0.7
                last = max(middle, mouth * 0.7)
                row = []
                for j in (-1, 0, 1):
                    turned = aa + j * half / max(last, 8)
                    far = (surface(r, cx, cy, z, turned, last + 3) if i and j else middle) + (1.6 if j == 0 else 0.5)
                    row.append(Vector((cx + math.cos(turned) * far, cy + math.sin(turned) * far, z)))
                rows.append(row)
            ribbon(w, "acid", rows)
            ribbon(w, "foam", [[row[1].lerp(row[0], 0.2), row[1].lerp(row[2], 0.2)] for row in rows[2:]])


def jets(w):
    """What the cones throw up: arcs of water that break into drops."""
    pick = w.random
    for k, (x, y, high, _, mouth) in enumerate(CONES):
        up = (62, 40, 30, 34)[k]
        for n in range(9 if k == 0 else 6):
            a = n * 2.4 + pick.uniform(-0.3, 0.3)
            out = pick.uniform(8, 30) * (up / 45) if n else 3.0
            peak = up * (pick.uniform(0.55, 0.9) if n else 1.15)
            path = [Vector((x + math.cos(a) * out * t, y + math.sin(a) * out * t, high - 3 + peak * (4 * t * (1 - t * 0.78)))) for t in [i / 9 * 0.98 for i in range(10)]]
            wide = [(mouth * 0.34 if n else mouth * 0.62) * (1 - i / 11) for i in range(10)]
            tube(w, "foam", path, wide, 6)
            for _ in range(7):  # drops
                p = path[pick.randrange(5, 10)] + Vector((pick.uniform(-7, 7), pick.uniform(-7, 7), pick.uniform(-12, 5)))
                size = pick.uniform(0.9, 2.2)
                around = [p + Vector((math.cos(i * 2.09) * size, math.sin(i * 2.09) * size, 0)) for i in range(3)]
                mesh(w, "foam", around + [p + Vector((0, 0, size * 2.2)), p - Vector((0, 0, size))], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)])


def tube(w, kind, path, radii, sides):
    points = []
    for i, p in enumerate(path):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        u = way.orthogonal().normalized()
        v = way.cross(u)
        points += [p + (u * math.cos(k * 2 * math.pi / sides) + v * math.sin(k * 2 * math.pi / sides)) * radii[i] for k in range(sides)]
    triangles = []
    for i in range(len(path) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            triangles += [(a, b, b + sides), (a, b + sides, a + sides)]
    last = (len(path) - 1) * sides
    triangles += [(last, last + k, last + k + 1) for k in range(1, sides - 1)]
    mesh(w, kind, points, triangles)


def pools(w):
    """The water in the basins: flat, a little under each rim."""
    around = 260
    for k, (_, high, _, _) in enumerate(STEPS):
        rows = []
        for i in range(around + 1):
            a = i / around * 2 * math.pi
            rim = float(edge_of(k, a)[0])
            inner = float(edge_of(k + 1, a)[0]) - 16 if k + 1 < len(STEPS) else 62.0
            level = high - 2.0
            # Deep where it comes from under the next step, shallow and pale toward its rim.
            middle = inner + (rim - inner) * (0.62 + 0.1 * math.sin(a * 17 + k))
            rows.append([Vector((math.cos(a) * far, math.sin(a) * far, level)) for far in (rim - 4.5, middle, inner)])
        ribbon(w, "acid", [row[:2] for row in rows])
        ribbon(w, "deep_acid", [row[1:] for row in rows])


def falls(w, r):
    """Where a basin runs over, its water hangs down the wall into the next one."""
    pick = w.random
    for k, (_, high, _, _) in enumerate(STEPS):
        low = STEPS[k - 1][1] - 2.0 if k else None
        angles = [a for a in np.linspace(0, 2 * math.pi, 720, endpoint=False) if edge_of(k, a)[1] > 0.995]
        spots = [a for i, a in enumerate(angles) if i == 0 or a - angles[i - 1] > 0.1]
        for n, a in enumerate(spots):
            facing = math.cos(a - 3.9)
            if pick.random() > 0.45 + 0.4 * facing:
                continue
            a += pick.uniform(-0.07, 0.07)
            rim = float(edge_of(k, a)[0])
            bottom = low if low is not None else w.ground(math.cos(a) * rim, math.sin(a) * rim) + 0.6
            # A few strands of unlike width, with the wall showing between them.
            for strand, off in enumerate((-9, 0, 8)):
                wide = pick.uniform(1.4, 4.6) if strand != 1 else pick.uniform(3, 6)
                if strand != 1 and pick.random() < 0.3:
                    continue
                middle = a + (off + pick.uniform(-2, 2)) / rim
                rows = []
                for i, t in enumerate([-0.2, -0.05] + [i / 8 for i in range(9)]):
                    row = []
                    for j in (-1.0, 0.0, 1.0):
                        swell = 1 + 0.5 * max(t, 0) + 0.25 * math.sin(i * 2.1 + strand * 2 + n)
                        b = middle + j * wide * swell / rim + 0.6 * math.sin(i * 0.9 + n) / rim
                        if i == 0:
                            far, z = float(edge_of(k, b)[0]) - 8, high - 1.6
                        elif i == 1:
                            far, z = surface(r, 0, 0, high - 1.0, b) + 0.4, high + 0.6
                        else:
                            z = high - 1.5 - (high - 1.5 - bottom) * t
                            far = max(surface(r, 0, 0, z, b), surface(r, 0, 0, high - 2.0, b) - 1) + 1.0 + (1.2 if not j else 0) + 5 * t * t
                        row.append(Vector((math.cos(b) * far, math.sin(b) * far, z)))
                    rows.append(row)
                ribbon(w, "acid", rows)
                if strand == 1:
                    ribbon(w, "foam", [[row[1].lerp(row[0], 0.3) * 1.004, row[1].lerp(row[2], 0.3) * 1.004] for row in rows[1:]])
            puddle(w, math.cos(a) * (rim + 9), math.sin(a) * (rim + 9), pick.uniform(9, 16), None if low is None else low + 0.3, "acid")
            puddle(w, math.cos(a) * (rim + 6), math.sin(a) * (rim + 6), pick.uniform(3, 6), None if low is None else low + 0.7, "foam")


def puddle(w, x, y, radius, level=None, kind="acid"):
    """A shallow splash of water with a ragged edge, on the ground or at a level."""
    r = w.random
    points = []
    for i in range(18):
        a = i * math.pi / 9
        far = radius * r.uniform(0.6, 1.25)
        px, py = x + math.cos(a) * far, y + math.sin(a) * far
        points.append(Vector((px, py, w.ground(px, py) + 0.2 if level is None else level)))
    points.append(Vector((x, y, w.ground(x, y) + 0.3 if level is None else level + 0.2)))
    fan = [(i, (i + 1) % 18, 18) for i in range(18)]
    mesh(w, kind, points, fan)
    if level is None:
        inner = [p.lerp(points[18], 0.45) + Z * 0.08 for p in points[:18]]
        mesh(w, "deep_acid", inner + [points[18] + Z * 0.1], fan)
        mesh(w, "crust", [points[18].lerp(p, 1.18) - Z * 0.1 for p in points[:18]] + [points[18] - Z * 0.1], fan)


def banded(w, r):
    """The mound's mesh, painted in the streaks that minerals leave: beds of cream, ochre and rust, and green where the
    water keeps it wet."""
    v, f = r.mesh(46000)
    middle = v[f].mean(1)
    normal = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    up = normal[:, 2] / np.maximum(np.linalg.norm(normal, axis=1), 1e-6)
    x, y, z = middle.T
    a = np.arctan2(y, x)
    n = r.noise
    height = z + (n.rough(x / 90, y / 90, z / 90, 2) - 0.5) * 16
    # Streaks that run down: the noise changes around the mound and hardly with height.
    run = n.rough(np.cos(a) * 9 + 3, np.sin(a) * 9, z / 110, 2)
    wet = n.rough(np.cos(a) * 6 + 19, np.sin(a) * 6 + 5, z / 80, 2)
    bed = np.mod(height, 47)
    kinds = np.full(len(f), "cream", "<U12")
    kinds[(bed > 10) & (bed < 21)] = "ochre_stone"
    kinds[(bed > 21) & (bed < 25)] = "rust_stone"
    kinds[(bed > 36) & (bed < 39)] = "rock"
    kinds[(run > 0.64) & (bed < 30)] = "rust_stone"
    kinds[wet > 0.73] = "moss"
    for _, high, _, _ in STEPS:  # every rim is crusted white, with drips down from it
        drip = 2.5 + 7 * n(x / 7, y / 7, z * 0) ** 2
        kinds[(z > high - drip) & (z < high + 1) & (np.hypot(x, y) > 70)] = "crust"
    kinds[up > 0.72] = "crust"
    dark, edge = r.shade(v)
    for kind in np.unique(kinds):
        faces = f[kinds == kind]
        used, again = np.unique(faces, return_inverse=True)
        w.stones.setdefault(str(kind), []).append((v[used], again.reshape(-1, 3), dark[used], edge[used], np.zeros(len(used))))
    for middle_, size in r.boxes(20.0):
        w.solid.append({"shape": "Block", "size": [round(float(s), 2) for s in size], "frame": Matrix.Translation(middle_.tolist())})


def geyser(w):
    r = Rock((-240, -240, -24), (240, 240, 312), 3.0, seed=31)
    terraces(r)
    cones(r)
    r.wear(((12, 0.8), (7, 0.4)))
    banded(w, r)
    pools(w)
    falls(w, r)
    streams(w, r)
    jets(w)


# --- the pumps, in meters -------------------------------------------------------------------------------------------


def wheel_valve(w, frame):
    """A valve with its hand wheel on top of a pipe."""
    w.tube("red", "calm", [(0.55, -0.4), (0.7, -0.25), (0.7, 0.25), (0.55, 0.4)], frame @ turn(90, "Y"), 1, 8, caps="steel")
    w.bar("slate", "steel", frame @ Vector((0, 0, 0.3)), frame @ Vector((0, 0, 1.25)), 0.16)
    at = lambda k: frame @ Vector((math.cos(k * math.pi / 4) * 0.6, math.sin(k * math.pi / 4) * 0.6, 1.25))
    for k in range(8):
        w.bar("red", "steel", at(k), at(k + 1), 0.1)
        if k % 2 == 0:
            w.rod("red", frame @ Vector((0, 0, 1.25)), at(k), 0.07)


def pipeline(w, points, paint="teal", thick=0.55, legs=True):
    """A pipe through places in studs (x, y, height over the ground there), with a flange at every joint and legs."""
    METERS = METER.inverted()
    spots = [Vector((x, y, w.ground(x, y) + z)) for x, y, z in points]
    for i, (p, q) in enumerate(zip(spots, spots[1:])):
        a, b = METERS @ p, METERS @ q
        long = (b - a).length
        frame = along(a, b)
        w.tube(paint, "calm", [(thick, 0), (thick, long)], frame, 2, 5)
        for z in [0.15] + [k for k in range(6, int(long) - 2, 6)] + [long - 0.15]:
            w.tube("slate", "steel", [(thick, z - 0.18), (thick * 1.35, z - 0.1), (thick * 1.35, z + 0.1), (thick, z + 0.18)], frame, 1, 10)
        if legs:
            for t in (0.25, 0.75):
                m = p.lerp(q, t)
                ground = w.ground(m.x, m.y)
                if m.z - ground > 1.6:
                    top = METERS @ m
                    foot = METERS @ Vector((m.x, m.y, ground - 1))
                    w.bar("slate", "steel", foot, top, 0.3)
                    w.box("slate", "machine", (0.9, 0.9, 0.3), Matrix.Translation(foot + Z * 1.0))


def pump(w, frame, paint="ochre", wrecked=False):
    """A pump on its skid: the motor, the round pump housing, the pipe down into the ground and its box of switches."""
    f = frame @ PRESSED if wrecked else frame
    w.box("slate", "slab", (6.4, 3.6, 0.5), f @ move(0, 0, 0.15), (0.94, 0.9), bare="b")
    w.tube(paint, "calm", [(0.8, -1.3), (0.95, -1.1), (0.95, 1.1), (0.7, 1.35)], f @ move(-1.2, 0, 1.4) @ turn(90, "Y"), 2, 6, caps="vents")
    for x in (-2.0, -1.5, -1.0, -0.5):
        w.tube("slate", "steel", [(0.95, x + 1.2 - 0.06), (1.08, x + 1.2), (0.95, x + 1.2 + 0.06)], f @ move(-1.2, 0, 1.4) @ turn(90, "Y"), 1, 10)
    w.tube("teal", "calm", [(0.6, -0.55), (1.15, -0.4), (1.15, 0.4), (0.6, 0.55)], f @ move(1.2, 0, 1.45) @ turn(90, "Y"), 2, 6, caps="steel")
    w.bar("slate", "steel", f @ Vector((0, 0, 1.4)), f @ Vector((0.7, 0, 1.4)), 0.35)
    w.tube("teal", "calm", [(0.45, 1.4), (0.45, 3.2)], f @ move(1.2, 0, 0), 1, 8, caps="steel")
    w.tube("slate", "steel", [(0.45, 3.0), (0.7, 3.05), (0.7, 3.3), (0.45, 3.35)], f @ move(1.2, 0, 0), 1, 10)
    wheel_valve(w, f @ move(2.6, 0, 1.45))
    w.tube("teal", "calm", [(0.4, 1.5), (0.4, 3.0)], f @ move(0, 0, 1.45) @ turn(90, "Y"), 1, 8, caps="steel")
    w.box("bone", "machine", (0.8, 0.5, 1.2), f @ move(-2.6, -1.4, 1.2), cut=0.06)


def pump_house(w, frame, paint="bone", roof="teal"):
    """A small shed over a well, open at one side, with two pumps beside it."""
    w.box(paint, "calm", (6, 5, 3.6), frame @ move(0, 0, 1.8), bare="b")
    for side in (-1, 1):
        w.box(roof, "ribbed", (6.8, 3.1, 0.2), frame @ move(0, side * 1.35, 4.15) @ turn(-side * 22, "X"))
    for x in (-1.8, 0):
        w.box("slate", "machine", (1.1, 0.12, 1.0), frame @ move(x, -2.52, 2.2))
    door(w, frame @ move(1.9, -2.5) @ turn(-90), "slate")
    w.tube("rust", "calm", [(0.45, 3.4), (0.45, 6.4)], frame @ move(2.0, 1.2, 0), 1, 8)
    w.tube("slate", "steel", [(0.45, 6.2), (0.75, 6.5), (0.3, 6.9)], frame @ move(2.0, 1.2, 0), 1, 8, caps="steel")
    pump(w, frame @ move(0, -5.4, 0), "ochre")
    pump(w, frame @ move(-7.4, -0.4, 0) @ turn(90), "red")


def pipe_rack(w, frame, long=24.0, broken=None):
    """Portals that carry three pipes side by side. At `broken`, a mech walked through."""
    count = int(long // 6)
    down = lambda i: broken is not None and abs(i - broken) <= 0
    for i in range(count + 1):
        at = frame @ move(i * 6 - long / 2)
        f = at @ turn(64, "X") if down(i) else at
        for y in (-2.0, 2.0):
            w.bar("slate", "steel", f @ Vector((0, y, -0.6)), f @ Vector((0, y, 4.6)), 0.34)
        for z in (3.0, 4.6):
            w.bar("slate", "steel", f @ Vector((0, -2.2, z)), f @ Vector((0, 2.2, z)), 0.28)
    for y, paint, z in ((-1.2, "teal", 4.95), (0.2, "bone", 4.95), (1.3, "rust", 3.35)):
        for i in range(count):
            a = Vector((i * 6 - long / 2, y, 0.3 if down(i) else z))
            b = Vector(((i + 1) * 6 - long / 2, y, 0.3 if down(i + 1) else z))
            if broken is not None and i == broken:
                b = a.lerp(b, 0.55) + Vector((0, w.random.uniform(-1.2, 1.2), -0.6))
            p, q = frame @ a, frame @ b
            w.tube(paint, "calm", [(0.36, 0), (0.36, (q - p).length)], along(p, q), 1, 8, caps="machine")
            w.tube("slate", "steel", [(0.36, 0.1), (0.52, 0.2), (0.52, 0.4), (0.36, 0.5)], along(p, q), 1, 8)


def pipe_stack(w, frame):
    """Spare pipes on two bearers, with their collars."""
    for y in (-1.8, 1.8):
        w.box("slate", "steel", (0.4, 3.6, 0.35), frame @ move(y, 0, 0.12), bare="b")
    for k, (side, up) in enumerate(((-1.1, 0), (0, 0), (1.1, 0), (-0.55, 0.9), (0.55, 0.9), (0, 1.8))):
        a = frame @ Vector((-3 + (k % 3) * 0.3, side, 0.8 + up))
        b = frame @ Vector((3 + (k % 3) * 0.3, side, 0.8 + up))
        paint = ("rust", "teal", "rust", "slate")[k % 4]
        w.tube(paint, "calm", [(0.5, 0), (0.5, (b - a).length)], along(a, b), 1, 8, caps="machine")
        w.tube("slate", "steel", [(0.5, 0), (0.66, 0.1), (0.66, 0.35), (0.5, 0.45)], along(a, b), 1, 8)


def lamp_post(w, frame, fallen=False):
    f = frame @ turn(84, "Y") if fallen else frame
    w.bar("slate", "steel", f @ Vector((0, 0, -0.5)), f @ Vector((0, 0, 7)), 0.24)
    w.bar("slate", "steel", f @ Vector((0, 0, 7)), f @ Vector((1.6, 0, 7.5)), 0.16)
    w.box("bone", "calm", (1.2, 0.55, 0.3), f @ move(1.8, 0, 7.45), (0.7, 0.7))


def works(w):
    r = w.random
    # The main station, southwest of the mound.
    pump_house(w, w.at(-276, -108, -12, 8))
    pump(w, w.at(-240, -150, 36, 6), "ochre")
    pump(w, w.at(-286, -176, 70, 6), "red", True)
    pipeline(w, [(-258, -112, 3), (-236, -104, 3), (-214, -96, 5), (-190, -86, 22)])
    pipeline(w, [(-236, -156, 3), (-206, -148, 3), (-176, -126, 24)], "bone", 0.45)
    pipeline(w, [(-276, -122, 1), (-262, -140, 2.6), (-240, -154, 2.6)], "teal", 0.4)
    wheel_valve(w, w.at(-226, -102, -20, 1) @ move(0, 0, 2.6))
    for x, y, high, paint, pressed in ((-328, -96, 7, "bone", False), (-336, -52, 8, "sage", False), (-318, -10, 6, "teal", True)):
        tank(w, w.at(x, y, 0, 9), 3.6, high, paint, pressed)
    pipeline(w, [(-322, -96, 2), (-296, -108, 2.4), (-282, -112, 3)], "rust", 0.4)
    pipe_rack(w, w.at(-268, -36, 96, 20), 24, 2)
    for x, y, t, paint in ((-322, -172, 24, "ochre"), (-256, -214, 186, "red"), (-214, -186, 130, "teal")):
        truck(w, w.at(x, y, t, 9) @ (PRESSED if paint == "teal" else Matrix()), paint, "tank")
    hut(w, "bone", w.at(-322, -134, 82, 7), 2)
    hut(w, "sage", w.at(-214, -228, 16, 7))
    for x, y, t, roof in ((-290, -226, -30, "red"), (-236, -46, 80, "teal"), (-332, 40, 10, "red")):
        flat_house(w, w.at(x, y, t, 9), 9, 6, "bone", roof)
    for x, y, t, gone in ((-250, -122, 20, False), (-300, -146, 110, True), (-228, -200, 200, False), (-296, -70, 0, False), (-204, -124, 0, True), (-340, -200, 40, False)):
        lamp_post(w, w.at(x, y, t, 1), gone)
    for x, y in ((-262, -168), (-312, -208), (-232, -126), (-296, -92), (-268, -196)):
        crates(w, w.at(x, y, r.uniform(0, 90), 6), 9, 4)
    for x, y, paint in ((-236, -212, "red"), (-304, -192, "bone"), (-206, -160, "ochre")):
        car(w, paint, w.at(x, y, r.uniform(0, 180), 4), x > -280)
    for x, y, radius in ((-286, -178, 16), (-270, -38, 13), (-202, -170, 10)):
        puddle(w, x, y, radius)

    # The last pipe to the southwest, which the mech tore up.
    pipeline(w, [(-336, -196, 1.4), (-318, -200, 1.4), (-300, -212, 2.6)], "teal", 0.5)
    pipeline(w, [(-290, -204, 0.6), (-270, -196, 1), (-244, -190, 3)], "teal", 0.5, False)
    puddle(w, -298, -207, 14)
    pump(w, w.at(-322, -222, 150, 6), "ochre")
    wheel_valve(w, w.at(-312, -196, 10, 1) @ move(0, 0, 1.2))
    crates(w, w.at(-314, -228, 20, 5), 8, 4)
    crates(w, w.at(-330, -190, 60, 5), 7, 3)

    hut(w, "ochre", w.at(-318, -190, 40, 7))
    flat_house(w, w.at(-298, -232, -16, 9), 9, 6, "bone", "teal")
    truck(w, w.at(-292, -206, 196, 9), "red", "tank")
    tank(w, w.at(-340, -176, 0, 9), 3.4, 6, "sage", True)
    car(w, "teal", w.at(-330, -212, 70, 4))
    lamp_post(w, w.at(-322, -240, 30, 1))
    crates(w, w.at(-340, -238, 0, 3), 6, 3)

    # The wells that are left, with their drill towers: the mound began as one of these.
    derrick(w, w.at(-278, -140, 30, 12), 15, "rust", 102)
    derrick(w, w.at(-232, -178, 200, 12), 14, "ochre")
    # Where the crews lived, and what they stored.
    for x, y, t, paint, roof in ((-264, -232, 36, "bone", "red"), (-344, -126, 96, "sage", "teal")):
        house(w, w.at(x, y, t, 9), 9, 6, 2, paint, roof)
    for x, y, t, roof in ((-262, -150, 118, "red"), (-322, -224, 50, "slate"), (-296, -160, -8, "teal")):
        flat_house(w, w.at(x, y, t, 8), 8, 5, "bone", roof)
    for x, y, t, paint in ((-352, -158, 92, "rust"), (-238, -84, 14, "teal"), (-276, -212, 140, "ochre")):
        container(w, paint, w.at(x, y, t, 11))
    for x, y, t in ((-336, -224, 30), (-250, -196, 120), (-310, -142, 80)):
        pipe_stack(w, w.at(x, y, t, 7))
    for x, y, t, gone in ((-348, -190, 70, False), (-270, -168, 200, True), (-308, -240, 10, False)):
        lamp_post(w, w.at(x, y, t, 1), gone)
    for x, y in ((-334, -200), (-304, -218), (-282, -186), (-256, -130), (-340, -148)):
        crates(w, w.at(x, y, r.uniform(0, 90), 5), 8, 3.5)
    for x, y in ((302, 20), (264, 90), (286, -16)):
        pipe_stack(w, w.at(x, y, r.uniform(0, 180), 7))
    derrick(w, w.at(282, 150, 300, 12), 15, "red")
    container(w, "rust", w.at(322, 4, 70, 11))

    for x, y in ((-352, -224), (-334, -250)):
        crates(w, w.at(x, y, 15, 3), 5, 2.5)
    puddle(w, -318, -232, 9)

    # A station to the east.
    pump_house(w, w.at(272, 66, 168, 8), "sage", "red")
    pipeline(w, [(250, 62, 3), (222, 52, 3), (184, 40, 24)])
    pump(w, w.at(264, 20, 200, 6), "ochre", True)
    pipeline(w, [(256, 18, 2), (224, 6, 3), (188, -2, 24)], "bone", 0.45)
    for x, y, high, paint in ((318, 36, 7, "bone"), (322, 82, 8, "rust"), (300, 124, 6, "sage")):
        tank(w, w.at(x, y, 0, 9), 3.6, high, paint, high == 6)
    pipeline(w, [(312, 40, 2), (290, 52, 2.6), (280, 62, 2.6)], "rust", 0.4)
    truck(w, w.at(254, 112, 250, 9), "teal", "tank")
    truck(w, w.at(292, -36, 20, 9) @ PRESSED, "ochre", "tank")
    hut(w, "ochre", w.at(312, -6, 94, 7))
    flat_house(w, w.at(250, -52, 30, 9), 9, 6, "sage", "slate")
    for x, y, gone in ((240, 90, False), (296, 6, True), (246, -16, False)):
        lamp_post(w, w.at(x, y, 180, 1), gone)
    crates(w, w.at(278, 100, 30, 6), 10, 4)
    puddle(w, 262, 16, 14)

    # The tank farm to the north, fed by a long rack of pipes.
    pipe_rack(w, w.at(96, 278, -14, 24), 30, 3)
    for x, y, high, paint, pressed in ((168, 282, 7, "bone", False), (206, 264, 8, "teal", False), (190, 320, 6, "bone", True)):
        tank(w, w.at(x, y, 0, 9), 4.0, high, paint, pressed)
    pipeline(w, [(62, 284, 5), (40, 246, 3), (36, 196, 22)])
    pump(w, w.at(34, 270, 100, 6), "red")
    hut(w, "bone", w.at(136, 326, 186, 7), 2)
    flat_house(w, w.at(74, 318, -40, 9), 9, 6, "bone", "red")
    truck(w, w.at(132, 244, 160, 9), "red", "tank")
    for x, y in ((150, 260), (100, 312)):
        lamp_post(w, w.at(x, y, 90, 1), x > 120)
    mast(w, w.at(236, 306, 0, 2), 26, "red")
    mast(w, w.at(-346, 6, 0, 2), 22, "red", 108)
    puddle(w, 80, 270, 15)

    # A mech walked in from the southwest, through the pumps and on around.
    w.tracks([(-340, -300, 0), (-300, -222, 0), (-266, -178, 0), (-258, -124, 0), (-266, -40, 0), (-250, 40, 0), (-282, 130, 0)], 26, 11)
    w.tracks([(360, -96, 0), (292, -38, 0), (262, 16, 0), (240, 130, 0), (190, 240, 0), (100, 280, 0)], 26, 11)


def landmark():
    w = Mound("Geyser", "slag_works", 31, *WHERE, TURNED)
    geyser(w)
    works(w)
    for kind, (points, triangles) in w.gathered.items():
        v = np.array(points, np.float32)
        n = len(v)
        w.stones.setdefault(kind, []).append((v, np.array(triangles), np.ones(n), np.zeros(n), np.zeros(n)))
    return w
