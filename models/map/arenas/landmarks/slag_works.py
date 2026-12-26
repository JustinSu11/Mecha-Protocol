"""The Geyser: a tall mound of mineral with an open mouth on top, where the game's particles rise, over broken basins of
acid green water that run into each other down its sides. It follows Fly Geyser in Nevada, whose mound grew from an old well
(https://en.wikipedia.org/wiki/Fly_Geyser), and the terraces of Mammoth Hot Springs
(https://pubs.usgs.gov/bul/1444/report.pdf). The pumps that drew from it stand around its foot, and a mech has walked
through them."""

import math

import numpy as np
from scipy import ndimage as nd

import flora
import folders
from nature import Landmark, Rock, smoothstep
from small import *
from draw import METER, Wreck, along

KINDS = {
    "crust": dict(code="#d9d3b4", rough=0.7, grain=0.16),
    # The water is a murky green with pale foam, and neither glows. Only the streaks and the hot heart are Neon, which comes
    # out 1.7 times brighter, so their colors are dark.
    "murk": dict(code="#4a8034", rough=0.3),
    "froth": dict(code="#b9dd8a", rough=0.5),
    "acid": dict(code="#3f860f", rough=0.3, glow=1.5),
    # The mineral lips of the basins, as at Dallol: sulfur yellow under the pale salt.
    "sulfur": dict(code="#b39440", rough=0.7, grain=0.16),
    "rust": dict(code="#9c6230", rough=0.75, grain=0.16),
    # The lighter water at the edge of a pool, and the wet black rock inside the mouth.
    "shallow": dict(code="#6fa53c", rough=0.3),
    "wet": dict(code="#20221a", rough=0.15),
}
# The burnt trees of this map are charcoal and ash gray. Black forks looked like cut paper.
flora.COLORS["burnt"] = {"wood": "#5a534f", "leaf2": "#aea59a"}
# The landmark's place on the map: LANDMARK has none for this one, so it stands where scene.py and dress.py put it.
TURNED = 17
WHERE = (70 * math.cos(math.radians(TURNED)) + 45 * math.sin(math.radians(TURNED)), 70 * math.sin(math.radians(TURNED)) - 45 * math.cos(math.radians(TURNED)))
# The rings of basins from the foot up: how far out their middles lie (as a share of how far the mound may reach), how high
# their rims are, how many there are and how wide they are.
RINGS = [(0.83, 20, 12, 34, 62), (0.66, 56, 10, 30, 55), (0.53, 98, 9, 26, 50), (0.41, 136, 7, 24, 42), (0.29, 180, 6, 24, 40), (0.22, 232, 5, 22, 34), (0.2, 264, 4, 20, 30)]
# The mouth that the lead's particles rise from: its middle on the map in plan units, and how wide it is.
MOUTH = (56.1, -19.4, 500.0, 44.0)
# The mouth in the landmark's own frame, and two old vents beside it that are dry: x, y, how high, how wide below and on top.
VENT = (-22, 10, 432, 64, 26)
DRY_VENTS = [(46, -30, 300, 42, 13), (-62, -44, 252, 36, 11)]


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


def reach(a):
    """How far out the mound may reach at an angle: much farther to the southwest, where most of the water runs, and never
    more than 40 past where it reached before, or it would shut in the lifts."""
    return 192 * (1 + 0.2 * np.cos(a - 3.9)) + 40


def basins():
    """Broken basins at unlike heights that run into each other, as at Mammoth Hot Springs, from the highest down."""
    pick = np.random.RandomState(9)
    found = []
    for share, high, count, small, wide in RINGS:
        first = pick.uniform(0, 7)
        for n in range(count):
            a = first + (n + pick.uniform(-0.38, 0.38)) * 2 * math.pi / count
            size = pick.uniform(small, wide)
            far = min(reach(a) * share * pick.uniform(0.86, 1.08), reach(a) - size * 0.95)
            found.append(
                dict(x=math.cos(a) * far, y=math.sin(a) * far, out=a, size=size, high=high + pick.uniform(-15, 15),
                     deep=pick.uniform(4, 9), dry=pick.random_sample() < 0.3, lip=pick.uniform(0, 1),
                     phase=pick.uniform(0, 7, 4), seed=pick.randint(1000))
            )  # fmt: skip
    return sorted(found, key=lambda b: b["high"])


def outline(b, t):
    """How far a basin's rim lies from its middle at an angle: drawn out along the slope's contour, and never a circle."""
    side = np.abs(np.sin(t - b["out"]))
    p = b["phase"]
    wobble = 0.17 * np.sin(2 * t + p[0]) + 0.12 * np.sin(3 * t + p[1]) + 0.08 * np.abs(np.sin(4 * t + p[2])) + 0.04 * np.sin(9 * t + p[3])
    return b["size"] * (0.82 + 0.36 * side + wobble)


def at(b, t, inward=0.0, z=0.0):
    far = float(outline(b, t)) - inward
    return Vector((b["x"] + math.cos(t) * far, b["y"] + math.sin(t) * far, z))


def terraces(r, found):
    for b in found:
        dx, dy = r.x - b["x"], r.y - b["y"]
        t, out = np.arctan2(dy, dx), np.hypot(dx, dy)
        out = out + (r.noise.rough(r.x / 28, r.y / 28, r.z / 50, 2) - 0.5) * 11
        rim = outline(b, t)
        high = b["high"]
        # Under its lip the wall goes back and hangs in flutes, as dripstone does, and it flares out again at its foot.
        below = smoothstep(1.0, 9.0, high - r.z)
        flutes = np.abs(np.sin(t * rim / 7.0 + r.noise.rough(r.x / 30, r.y / 30, r.z / 90, 2) * 5))
        inset = below * (2.5 + 6 * flutes) - smoothstep(10.0, 34.0, high - r.z) * 9
        wall = np.maximum(out - rim + inset, r.z - high)
        r.d = np.minimum(r.d, wall.astype(np.float32))
        # Its hollow, cut out of whatever stands there: the higher basins that come later stand in it and break its edge.
        hollow = np.maximum(np.maximum(out - rim + 5.5, high - b["deep"] - r.z), r.z - high - 16)
        r.d = np.maximum(r.d, -hollow.astype(np.float32))


def cones(r):
    top = Rock(tuple(r.low), tuple(r.low + (np.array(r.d.shape) - 1) * r.step), r.step, seed=67)
    pick = top.random
    x, y, high, wide, mouth = VENT
    top.limb([(0, 0, -10, 140), (0, 0, 70, 104), (-6, 3, 170, 68), (-14, 6, 270, 45), (x, y, high - 80, 34)], 30)
    for vx, vy, vhigh, vwide, vmouth in [VENT, *DRY_VENTS]:
        foot = (vx * 0.4, vy * 0.4, 90)
        vwide *= 0.85
        middle = (vx * 1.1, vy * 0.8, 90 + (vhigh - 90) * 0.55)
        top.limb([(*foot, vwide * 1.25), (*middle, vwide * 0.74), (vx, vy, vhigh - 30, vmouth * 1.2), (vx, vy, vhigh - 5, vmouth * 1.1)], 12)
        for _ in range(26):  # knobs and hanging crusts where the water built it up
            t, a = pick.uniform(0.08, 0.93), pick.uniform(0, 2 * math.pi)
            far = vwide * (1.05 - 0.6 * t)
            px, py, z = vx * (0.5 + 0.5 * t) + math.cos(a) * far, vy * (0.5 + 0.5 * t) + math.sin(a) * far, 90 + (vhigh - 100) * t
            size = pick.uniform(8, 17) * (1.15 - 0.55 * t)
            top.limb([(px, py, z, size), (px + math.cos(a) * 3, py + math.sin(a) * 3, z - size * 1.6, size * 0.4)], 5)
    top.warp(48, 7)
    top.layers((9, 26), 3.4, (0.06, -0.04), 14)
    top.wear(((38, 4.5), (15, 2.6), (8, 1.1)))
    for vx, vy, vhigh, _, vmouth in [VENT, *DRY_VENTS]:  # their open mouths, ragged
        turn = np.arctan2(top.y - vy, top.x - vx)
        ragged = vmouth * (0.86 + 0.14 * np.sin(turn * 3 + vhigh) + 0.08 * np.sin(turn * 7))
        deep = 46 if vhigh == high else 18
        d = np.hypot(top.x - vx, top.y - vy) - ragged * np.clip(0.45 + 0.55 * (top.z - (vhigh - deep)) / deep, 0.3, 1.15)
        top.cut(np.maximum(d, (vhigh - deep) - top.z), 3)
    r.add(top.d, 8.0)


def surface(r, cx, cy, z, a, far=260.0):
    """How far from an upright axis the rock's skin lies, at one height and angle."""
    out = np.arange(far, 0, -0.8)
    p = np.stack([cx + np.cos(a) * out, cy + np.sin(a) * out, np.full(len(out), z)])
    at_ = (p - r.low[:, None]) / r.step
    inside = np.nonzero(nd.map_coordinates(r.d, at_, order=1, mode="nearest") < 0)[0]
    return float(out[inside[0]]) if len(inside) else 0.0


def solid_at(r, p):
    """Whether there is rock at a point."""
    return nd.map_coordinates(r.d, ((np.array(p) - r.low) / r.step)[:, None], order=1, mode="nearest")[0] < 0


def ribbon(w, kind, rows):
    """A sheet of water through rows of points across it."""
    n = len(rows[0])
    points = [p for row in rows for p in row]
    triangles = []
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            a = i * n + j
            triangles += [(a, a + n + 1, a + 1), (a, a + n, a + n + 1)]  # Roblox draws only the side that looks out
    mesh(w, kind, points, triangles)


def rims(w, r, found):
    """The rim of each basin, none as thick as the next one and nowhere the same all round: a crest of pale salt, and under
    it a ragged curtain of sulfur, or of rust where it dried."""
    for b in found:
        run = []
        kind = "rust" if b["dry"] and b["seed"] % 2 else "sulfur"
        for i in range(73):
            t = i * math.pi / 36
            high = b["high"]
            thick = 3 * max(0.0, math.sin(t * 2 + b["phase"][1]) * 0.6 + math.sin(t * 5 + b["phase"][2]) * 0.3 + b["lip"])
            thick = min(3.0, thick)
            # Where a higher basin stands in it or a lower one was cut through it, there is no rim.
            there = not solid_at(r, at(b, t, 3.0, high + 4)) and solid_at(r, at(b, t, 3.5, high - 3))
            if there and thick > 0.25:
                wide, up = 1.2 + 1.9 * thick, 0.5 + 0.9 * thick
                drip = 2 + 4 * thick * abs(math.sin(t * 17 + b["seed"]) * math.sin(t * 7 + b["seed"] * 2))
                run.append([at(b, t, -0.4, high - 2 - drip), at(b, t, -1.6, high - 0.6), at(b, t, wide * 0.3, high + up), at(b, t, wide + 2.5, high - 1.2)])
            if (not there or thick <= 0.25 or i == 72) and run:
                if len(run) > 2:
                    ribbon(w, kind, [row[:2] for row in run])
                    ribbon(w, "crust", [row[1:] for row in run])
                run = []


def pools(w, r, found):
    """What lies in the basins: green water in most, pale dried crust in the others, and bubbles in three sizes."""
    pick = w.random
    for b in found:
        level = b["high"] - b["deep"] * (0.95 if b["dry"] else 0.4)
        if b["dry"]:
            level = b["high"] - b["deep"] + 0.7
        rings = (0.0, 0.34, 0.64, 1.0)
        n = 30
        points = []
        for share in rings[1:]:
            for i in range(n):
                t = i * 2 * math.pi / n
                far = (float(outline(b, t)) - 4.0) * share
                points.append(Vector((b["x"] + math.cos(t) * far, b["y"] + math.sin(t) * far, level)))
        middle = len(points)
        points.append(Vector((b["x"], b["y"], level)))
        wet_tris, edge_tris = [], []
        floored = [solid_at(r, (p.x, p.y, b["high"] - b["deep"] - 2.5)) for p in points]
        for i in range(n):
            j = (i + 1) % n
            for k, tris in ((0, None),):
                if floored[middle] and floored[i] and floored[j]:
                    wet_tris.append((middle, i, j))
            for ring, tris in ((0, wet_tris), (1, edge_tris)):
                a, c = ring * n + i, ring * n + j
                d, e = a + n, c + n
                for tri in ((a, d, e), (a, e, c)):
                    if all(floored[v] for v in tri):
                        tris.append(tri)
        if b["dry"]:
            mesh(w, "crust", points, wet_tris + edge_tris)
            continue
        mesh(w, "murk", points, wet_tris)
        mesh(w, "shallow", points, edge_tris)
        for size in (4.6, 2.6, 2.6, 1.3, 1.3, 1.3, 1.3):
            t, far = pick.uniform(0, 2 * math.pi), pick.uniform(0.1, 0.72)
            x, y = b["x"] + math.cos(t) * outline(b, t) * far, b["y"] + math.sin(t) * outline(b, t) * far
            if solid_at(r, (x, y, b["high"] - b["deep"] - 2.5)) and not solid_at(r, (x, y, level + 3)):
                bubble(w, x, y, level + 0.2, size * pick.uniform(0.8, 1.2))


def bubble(w, x, y, z, size):
    """A low dome on the water, with a small bright cap."""
    for kind, wide, up, lift in (("shallow", 1.0, 0.45, -0.2), ("froth", 0.34, 0.2, 0.34)):
        points = [Vector((x + math.cos(k * math.pi / 5) * size * wide, y + math.sin(k * math.pi / 5) * size * wide, z + size * lift)) for k in range(10)]
        mesh(w, kind, points + [Vector((x, y, z + size * (lift + up)))], [(k, (k + 1) % 10, 10) for k in range(10)])


def falls(w, r, found):
    """Where a basin runs over, its water hangs down the wall into what lies below, and leaves a splash there."""
    pick = w.random
    for b in found:
        if b["dry"]:
            continue
        for _ in range(1 if pick.random() < 0.6 else 0):
            t = b["out"] + pick.uniform(-0.8, 0.8)
            high = b["high"]
            if solid_at(r, at(b, t, 3.0, high + 4)) or not solid_at(r, at(b, t, 3.5, high - 3)):
                continue
            wide = pick.uniform(3.5, 8) / b["size"]
            rows, last, before = [], {}, 0.0
            for i in range(30):
                z = high - 0.4 - (i - 1) * 4.5 if i else high - b["deep"] * 0.4
                row = []
                for j, off in enumerate((-1.0, 0.0, 1.0)):
                    u = t + off * wide * (1 + 0.012 * i) + 0.03 * math.sin(i * 0.9 + b["seed"])
                    if i == 0:
                        far = float(outline(b, u)) - 7
                    elif i == 1:
                        far = float(outline(b, u)) + 0.7
                        z = high + 1.0
                    else:
                        skin = surface(r, b["x"], b["y"], z, u, last[j] + 10) + 1.2 + (0.8 if not off else 0)
                        far = max(skin, last[j])
                    last[j] = far
                    row.append(Vector((b["x"] + math.cos(u) * far, b["y"] + math.sin(u) * far, z)))
                # Where the skin jumps outward, the water has come onto the basin below.
                if i > 2 and (last[1] - before > 7 or z < w.ground_at(row[1].x, row[1].y) + 1):
                    break
                before = last[1]
                rows.append(row)
            if len(rows) < 4:
                continue
            ribbon(w, "murk", rows)
            ribbon(w, "shallow", [[left.lerp(mid, 0.6) + (mid - Vector((b["x"], b["y"], mid.z))).normalized() * 0.7, mid + (mid - Vector((b["x"], b["y"], mid.z))).normalized() * 1.3] for left, mid, _ in rows[1:]])
            end = rows[-1][1]
            ground = w.ground_at(end.x, end.y)
            puddle(w, end.x, end.y, pick.uniform(7, 13), None if end.z < ground + 6 else end.z, "murk")


def stains(w, r):
    """What the water left as it ran down: streaks of sulfur, salt and rust that lie on the rock's own skin, follow the
    slope and fray out to a point."""
    pick = w.random
    for n in range(84):
        a = n * 2.39996 + pick.uniform(-0.2, 0.2)
        z = pick.uniform(30, 415)
        long, wide = pick.uniform(30, 120), pick.uniform(4, 13)
        kind = ("sulfur", "sulfur", "crust", "rust")[n % 4]
        rows, before = [], None
        steps = int(long / 4) + 2
        for i in range(steps):
            t = i / (steps - 1)
            high = z - long * t
            turned = a + 0.06 * math.sin(t * 7 + n)
            middle = surface(r, 0, 0, high, turned, 340 if before is None else before + 16)
            # It ends where the skin turns into a ledge, or in the ground.
            if middle <= 0 or high < w.ground_at(math.cos(turned) * middle, math.sin(turned) * middle) + 2 or (before is not None and abs(middle - before) > 9):
                break
            before = middle
            half = wide * (0.35 + 0.65 * math.sin(math.pi * min(0.9, 0.15 + t * 0.85))) * (1 + 0.25 * math.sin(i * 1.9 + n))
            row = []
            for j in (-1, -0.45, 0, 0.45, 1):
                u = turned + j * half / max(middle, 20)
                far = surface(r, 0, 0, high, u, middle + 10)
                if abs(far - middle) > 14:
                    far = middle
                row.append(Vector((math.cos(u) * (far + 1.7), math.sin(u) * (far + 1.7), high)))
            rows.append(row)
        if len(rows) > 2:
            ribbon(w, kind, rows)


def mouth_of(w):
    """The mouth: dark wet rock inside, a bright green glow deep down, and a rim of sulfur crust in unlike lumps."""
    x, y, high, _, mouth = VENT
    pick = w.random
    n = 28
    rows = []
    for k, (share, down) in enumerate(((1.2, -6), (0.95, 1), (0.82, -5), (0.66, -12), (0.56, -20), (0.34, -30))):
        row = []
        for i in range(n + 1):
            t = (i % n) * 2 * math.pi / n
            far = mouth * share * (0.86 + 0.14 * math.sin(t * 3 + high) + 0.08 * math.sin(t * 7) + 0.07 * math.sin(t * 11 + k * 2))
            row.append(Vector((x + math.cos(t) * far, y + math.sin(t) * far, high + down + 2.2 * math.sin(t * 5 + k) + (1.5 if k == 1 else 0))))
        rows.append(row)
    # From the lip down, the faces look into the hole.
    for upper, lower, kind in zip(rows, rows[1:], ("sulfur", "sulfur", "wet", "acid", "acid")):
        ribbon(w, kind, [lower, upper])
    mesh(w, "acid", rows[-1][:n] + [Vector((x, y, high - 33))], [(i, (i + 1) % n, n) for i in range(n)])
    for i in range(22):
        t = i * 2 * math.pi / 22 + pick.uniform(-0.1, 0.1)
        far = mouth * (0.86 + 0.14 * math.sin(t * 3 + high) + 0.08 * math.sin(t * 7)) * pick.uniform(1.0, 1.22)
        foot = Vector((x + math.cos(t) * far, y + math.sin(t) * far, high - 9))
        size = pick.uniform(2.5, 6.5)
        out = Vector((math.cos(t), math.sin(t), 0))
        top = foot + out * pick.uniform(-1, 2) + Z * pick.uniform(5, 12) * (1 if i % 3 else 1.5)
        tube(w, ("sulfur", "sulfur", "crust", "rust")[i % 4], [foot, foot.lerp(top, 0.55) + out * 1.5, top], [size * 1.3, size, size * 0.25], 7)


GOLD = (1 + 5**0.5) / 2
ICO = [Vector(v).normalized() for a in (-1, 1) for b in (-GOLD, GOLD) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
ICO_FACES = [
    (i, j, k)
    for i in range(12)
    for j in range(i + 1, 12)
    for k in range(j + 1, 12)
    if all((ICO[p] - ICO[q]).length < 1.2 for p, q in ((i, j), (j, k), (i, k)))
]


def clot(w, p, way, size, long, kind):
    """A torn lump of water, drawn out along its way."""
    way = way.normalized()
    points = []
    for v in ICO:
        out = v * size * w.random.uniform(0.55, 1.45)
        points.append(p + out + way * out.dot(way) * (long - 1))
    triangles = []
    for a, b, c in ICO_FACES:
        outward = (ICO[b] - ICO[a]).cross(ICO[c] - ICO[a]).dot(ICO[a]) > 0
        triangles.append((a, b, c) if outward else (a, c, b))
    mesh(w, kind, points, triangles)


def chimneys(w):
    """Around the foot stand small chimneys of salt that hot water built ring by ring, as on the flats of Dallol."""
    pick = w.random
    for group in range(22):
        a = group / 22 * 2 * math.pi + pick.uniform(-0.1, 0.1)
        far = float(reach(a)) - pick.uniform(2, 22)
        for n in range(pick.randint(2, 5)):
            x = math.cos(a) * far + pick.uniform(-13, 13)
            y = math.sin(a) * far + pick.uniform(-13, 13)
            z = w.ground_at(x, y)
            tall, wide = pick.uniform(5, 19) * (1 if n else 1.25), pick.uniform(2.2, 4.6)
            lean = Vector((pick.uniform(-0.15, 0.15), pick.uniform(-0.15, 0.15), 0)) * tall
            path, radii = [], []
            for i, (t, r) in enumerate(((-0.15, 1.7), (0.08, 1.05), (0.3, 1.2), (0.42, 0.72), (0.68, 0.9), (0.78, 0.55), (1, 0.7), (0.93, 0.3))):
                path.append(Vector((x, y, z + tall * t)) + lean * t)
                radii.append(wide * r * pick.uniform(0.85, 1.15))
            tube(w, ("crust", "crust", "sulfur")[(group + n) % 3], path, radii, 7)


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


def puddle(w, x, y, radius, level=None, kind="murk"):
    """A shallow splash of water with a ragged edge, on the ground or at a level."""
    r = w.random
    points = []
    for i in range(18):
        a = i * math.pi / 9
        far = radius * r.uniform(0.6, 1.25)
        px, py = x + math.cos(a) * far, y + math.sin(a) * far
        points.append(Vector((px, py, w.ground_at(px, py) + 0.2 if level is None else level)))
    points.append(Vector((x, y, w.ground_at(x, y) + 0.3 if level is None else level + 0.2)))
    fan = [(i, (i + 1) % 18, 18) for i in range(18)]
    mesh(w, kind, points, fan)
    if level is None:
        inner = [p.lerp(points[18], 0.45) + Z * 0.08 for p in points[:18]]
        mesh(w, "murk", inner + [points[18] + Z * 0.1], fan)
        mesh(w, "crust", [points[18].lerp(p, 1.18) - Z * 0.1 for p in points[:18]] + [points[18] - Z * 0.1], fan)


def geyser_stone(w, r, found):
    """The mound is made of the map's own rock, whose beds of sulfur are yellow. The rims of its basins are paler still."""
    w.stone(r, most=52000, solid=20.0)
    v, f, dark, edge, crust = w.stones["rock"].pop()
    for b in found:
        dx, dy = v[:, 0] - b["x"], v[:, 1] - b["y"]
        near = np.abs(np.hypot(dx, dy) - outline(b, np.arctan2(dy, dx))) < 9
        drip = 4 + 12 * r.noise(v[:, 0] / 7, v[:, 1] / 7, v[:, 2] * 0) ** 2
        rim = smoothstep(b["high"] - drip - 2, b["high"] - drip + 1, v[:, 2]) * (1 - smoothstep(b["high"] + 1, b["high"] + 3, v[:, 2]))
        edge = np.maximum(edge, 1.6 * rim * near)
    w.stones["rock"].append((v, f, dark, edge, crust))


def geyser(w):
    r = Rock((-304, -304, -24), (304, 304, 456), 3.8, seed=31)
    found = basins()
    cones(r)
    terraces(r, found)
    far = np.hypot(r.x, r.y) - reach(np.arctan2(r.y, r.x))
    r.d = np.maximum(r.d, far.astype(np.float32))
    r.wear(((12, 0.8), (7, 0.4)))
    geyser_stone(w, r, found)
    pools(w, r, found)
    falls(w, r, found)
    rims(w, r, found)
    stains(w, r)
    mouth_of(w)
    chimneys(w)
    return r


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
    spots = [Vector((x, y, w.ground_at(x, y) + z)) for x, y, z in points]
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
                ground = w.ground_at(m.x, m.y)
                if m.z - ground > 1.6:
                    top = METERS @ m
                    foot = METERS @ Vector((m.x, m.y, ground - 1))
                    w.bar("slate", "steel", foot, top, 0.3)
                    w.box("slate", "machine", (0.9, 0.9, 0.3), Matrix.Translation(foot + Z * 1.0))


def acid_pump(w):
    """A pump on its skid: the motor, the round pump housing, the pipe down into the ground and its box of switches."""
    w.box("slate", "slab", (6.4, 3.6, 0.5), move(0, 0, 0.15), (0.94, 0.9), bare="b")
    lie = lambda x, z=1.4: move(x, 0, z) @ turn(90, "Y")
    w.tube("any", "calm", [(0.8, -1.3), (0.95, -1.1), (0.95, 1.1), (0.7, 1.35)], lie(-1.2), 2, 6, caps="vents")
    for x in (-0.8, -0.3, 0.2, 0.7):
        w.tube("slate", "steel", [(0.95, x - 0.06), (1.08, x), (0.95, x + 0.06)], lie(-1.2), 1, 10)
    w.tube("slate", "calm", [(0.6, -0.55), (1.15, -0.4), (1.15, 0.4), (0.6, 0.55)], lie(1.2, 1.45), 2, 6, caps="steel")
    w.bar("slate", "steel", (0, 0, 1.4), (0.7, 0, 1.4), 0.35)
    w.tube("slate", "calm", [(0.45, 1.4), (0.45, 3.2)], move(1.2, 0, 0), 1, 8, caps="steel")
    w.tube("slate", "steel", [(0.45, 3.0), (0.7, 3.05), (0.7, 3.3), (0.45, 3.35)], move(1.2, 0, 0), 1, 10)
    wheel_valve(w, move(2.6, 0, 1.45))
    w.tube("slate", "calm", [(0.4, 1.5), (0.4, 3.0)], lie(0, 1.45), 1, 8, caps="steel")
    w.box("bone", "machine", (0.8, 0.5, 1.2), move(-2.6, -1.4, 1.2), cut=0.06)


def pump_house(w):
    """A small shed over a well, open at one side."""
    w.box("bone", "calm", (6, 5, 3.6), move(0, 0, 1.8), bare="b")
    for side in (-1, 1):
        w.box("any", "ribbed", (6.8, 3.1, 0.2), move(0, side * 1.35, 4.15) @ turn(-side * 22, "X"))
    for x in (-1.8, 0):
        w.box("slate", "machine", (1.1, 0.12, 1.0), move(x, -2.52, 2.2))
    door(w, move(1.9, -2.5) @ turn(-90), "slate")
    w.tube("any", "calm", [(0.45, 3.4), (0.45, 6.4)], move(2.0, 1.2, 0), 1, 8)
    w.tube("slate", "steel", [(0.45, 6.2), (0.75, 6.5), (0.3, 6.9)], move(2.0, 1.2, 0), 1, 8, caps="steel")


def well(w, frame, roof):
    """A shed over a well with two pumps beside it."""
    w.put("pump_house", frame, roof)
    w.put("acid_pump", frame @ move(0, -5.4, 0), "ochre")
    w.put("acid_pump", frame @ move(-7.4, -0.4, 0) @ turn(90), "red")


def pipe_rack(w):
    """Twelve meters of three pipes side by side on portals."""
    for x in (-3, 3):
        for y in (-2.0, 2.0):
            w.bar("slate", "steel", (x, y, -0.6), (x, y, 4.6), 0.34)
        for z in (3.0, 4.6):
            w.bar("slate", "steel", (x, -2.2, z), (x, 2.2, z), 0.28)
    for y, paint, z in ((-1.2, "any", 4.95), (0.2, "bone", 4.95), (1.3, "red", 3.35)):
        for x in (-6, 0):
            here = move(x, y, z) @ turn(90, "Y")
            w.tube(paint, "calm", [(0.36, 0), (0.36, 6)], here, 1, 8, caps="machine")
            w.tube("slate", "steel", [(0.36, 0.1), (0.52, 0.2), (0.52, 0.4), (0.36, 0.5)], here, 1, 8)


def rack(w, frame, broken):
    """Three sections of the rack. A mech walked through number `broken`."""
    for k in range(3):
        f = frame @ move(k * 12 - 12)
        w.put("pipe_rack", f @ FLAT if k == broken else f, "teal")


def pipe_stack(w):
    """Spare pipes on two bearers, with their collars."""
    for x in (-1.8, 1.8):
        w.box("slate", "steel", (0.4, 3.6, 0.35), move(x, 0, 0.12), bare="b")
    for k, (side, up) in enumerate(((-1.1, 0), (0, 0), (1.1, 0), (-0.55, 0.9), (0.55, 0.9), (0, 1.8))):
        a = Vector((-3 + (k % 3) * 0.3, side, 0.8 + up))
        b = a + Vector((6, 0, 0))
        w.tube("slate" if k % 4 == 3 else "any", "calm", [(0.5, 0), (0.5, 6)], along(a, b), 1, 8, caps="machine")
        w.tube("slate", "steel", [(0.5, 0), (0.66, 0.1), (0.66, 0.35), (0.5, 0.45)], along(a, b), 1, 8)


own(acid_pump, pump_house, pipe_rack, pipe_stack)


def works(w):
    r = w.random
    # The main station, southwest of the mound.
    well(w, w.at(-276, -108, -12, 8), "teal")
    w.put("acid_pump", w.at(-240, -150, 36, 6), "ochre")
    w.put("acid_pump", w.at(-286, -176, 70, 6) @ FLAT, "red")
    pipeline(w, [(-258, -112, 3), (-236, -104, 3), (-214, -96, 5), (-190, -86, 22)])
    pipeline(w, [(-236, -156, 3), (-206, -148, 3), (-176, -126, 24)], "bone", 0.45)
    pipeline(w, [(-276, -122, 1), (-262, -140, 2.6), (-240, -154, 2.6)], "teal", 0.4)
    wheel_valve(w, w.at(-226, -102, -20, 1) @ move(0, 0, 2.6))
    for x, y, high, paint, pressed in ((-328, -96, 7, "bone", False), (-336, -52, 8, "sage", False), (-318, -10, 6, "teal", True)):
        w.put("tall_tank", w.at(x, y, 0, 9) @ (FLAT if pressed else Matrix()), paint)
    pipeline(w, [(-322, -96, 2), (-296, -108, 2.4), (-282, -112, 3)], "red", 0.4)
    rack(w, w.at(-268, -36, 96, 20), 1)
    for x, y, t, paint in ((-322, -172, 24, "ochre"), (-256, -214, 186, "red"), (-214, -186, 130, "teal")):
        w.put("truck", w.at(x, y, t, 9) @ (FLAT if paint == "teal" else Matrix()), paint)
    w.put("cabin", w.at(-322, -134, 82, 7), "bone")
    w.put("cabin", w.at(-214, -228, 16, 7), "sage")
    for x, y, t, roof in ((-290, -226, -30, "red"), (-236, -46, 80, "teal"), (-332, 40, 10, "red")):
        w.put("cottage", w.at(x, y, t, 9), roof)
    for x, y, t, gone in ((-250, -122, 20, False), (-300, -146, 110, True), (-228, -200, 200, False), (-296, -70, 0, False), (-204, -124, 0, True), (-340, -200, 40, False)):
        w.put("street_lamp", w.at(x, y, t, 1) @ (turn(84, "Y") if gone else Matrix()), "slate")
    for x, y in ((-262, -168), (-312, -208), (-232, -126), (-296, -92), (-268, -196)):
        crates(w, w.at(x, y, r.uniform(0, 90), 6), 9, 4)
    for x, y, paint in ((-236, -212, "red"), (-304, -192, "bone"), (-206, -160, "ochre")):
        w.put("sedan", w.at(x, y, r.uniform(0, 180), 4) @ (FLAT if x > -280 else Matrix()), paint)
    for x, y, radius in ((-286, -178, 16), (-270, -38, 13), (-202, -170, 10)):
        puddle(w, x, y, radius)

    # The last pipe to the southwest, which the mech tore up.
    pipeline(w, [(-336, -196, 1.4), (-318, -200, 1.4), (-300, -212, 2.6)], "teal", 0.5)
    pipeline(w, [(-290, -204, 0.6), (-270, -196, 1), (-244, -190, 3)], "teal", 0.5, False)
    puddle(w, -298, -207, 14)
    w.put("acid_pump", w.at(-322, -222, 150, 6), "ochre")
    wheel_valve(w, w.at(-312, -196, 10, 1) @ move(0, 0, 1.2))
    crates(w, w.at(-314, -228, 20, 5), 8, 4)
    crates(w, w.at(-330, -190, 60, 5), 7, 3)

    w.put("cabin", w.at(-318, -190, 40, 7), "ochre")
    w.put("cottage", w.at(-298, -232, -16, 9) @ FLAT, "teal")
    w.put("truck", w.at(-292, -206, 196, 9), "red")
    w.put("tall_tank", w.at(-340, -176, 0, 9) @ FLAT, "sage")
    w.put("sedan", w.at(-330, -212, 70, 4), "teal")
    w.put("street_lamp", w.at(-322, -240, 30, 1), "slate")
    crates(w, w.at(-340, -238, 0, 3), 6, 3)

    # The wells that are left, with their drill towers: the mound began as one of these.
    w.put("bent_derrick", w.at(-278, -140, 30, 12), "red")
    w.put("derrick", w.at(-232, -178, 200, 12), "ochre")
    # Where the crews lived, and what they stored.
    for x, y, t, paint, roof in ((-264, -232, 36, "bone", "red"), (-344, -126, 96, "sage", "teal")):
        w.put("house", w.at(x, y, t, 9), roof)
    for x, y, t, roof in ((-262, -150, 118, "red"), (-322, -224, 50, "slate"), (-296, -160, -8, "teal")):
        w.put("cottage", w.at(x, y, t, 8) @ (FLAT if roof == "slate" else Matrix()), roof)
    for x, y, t, paint in ((-352, -158, 92, "red"), (-238, -84, 14, "teal"), (-276, -212, 140, "ochre")):
        w.put("box", w.at(x, y, t, 11), paint)
    for x, y, t in ((-336, -224, 30), (-250, -196, 120), (-310, -142, 80)):
        w.put("pipe_stack", w.at(x, y, t, 7), "red")
    for x, y, t, gone in ((-348, -190, 70, False), (-270, -168, 200, True), (-308, -240, 10, False)):
        w.put("street_lamp", w.at(x, y, t, 1) @ (turn(84, "Y") if gone else Matrix()), "slate")
    for x, y in ((-334, -200), (-304, -218), (-282, -186), (-256, -130), (-340, -148)):
        crates(w, w.at(x, y, r.uniform(0, 90), 5), 8, 3.5)
    for x, y in ((302, 20), (264, 90), (286, -16)):
        w.put("pipe_stack", w.at(x, y, r.uniform(0, 180), 7), "red")
    w.put("derrick", w.at(282, 150, 300, 12), "red")
    w.put("box", w.at(322, 4, 70, 11), "red")

    for x, y in ((-352, -224), (-334, -250)):
        crates(w, w.at(x, y, 15, 3), 5, 2.5)
    puddle(w, -318, -232, 9)

    # A station to the east.
    well(w, w.at(272, 66, 168, 8), "red")
    pipeline(w, [(250, 62, 3), (222, 52, 3), (184, 40, 24)])
    w.put("acid_pump", w.at(264, 20, 200, 6) @ FLAT, "ochre")
    pipeline(w, [(256, 18, 2), (224, 6, 3), (188, -2, 24)], "bone", 0.45)
    for x, y, high, paint in ((318, 36, 7, "bone"), (322, 82, 8, "red"), (300, 124, 6, "sage")):
        w.put("tall_tank", w.at(x, y, 0, 9) @ (FLAT if high == 6 else Matrix()), paint)
    pipeline(w, [(312, 40, 2), (290, 52, 2.6), (280, 62, 2.6)], "red", 0.4)
    w.put("truck", w.at(254, 112, 250, 9), "teal")
    w.put("truck", w.at(292, -36, 20, 9) @ FLAT, "ochre")
    w.put("cabin", w.at(312, -6, 94, 7), "ochre")
    w.put("cottage", w.at(250, -52, 30, 9) @ FLAT, "slate")
    for x, y, gone in ((240, 90, False), (296, 6, True), (246, -16, False)):
        w.put("street_lamp", w.at(x, y, 180, 1) @ (turn(84, "Y") if gone else Matrix()), "slate")
    crates(w, w.at(278, 100, 30, 6), 10, 4)
    puddle(w, 262, 16, 14)

    # The tank farm to the north, fed by a long rack of pipes.
    rack(w, w.at(96, 278, -14, 24), 2)
    for x, y, high, paint, pressed in ((168, 282, 7, "bone", False), (206, 264, 8, "teal", False), (190, 320, 6, "bone", True)):
        w.put("tall_tank", w.at(x, y, 0, 9) @ (FLAT if pressed else Matrix()), paint)
    pipeline(w, [(62, 284, 5), (40, 246, 3), (36, 196, 22)])
    w.put("acid_pump", w.at(34, 270, 100, 6), "red")
    w.put("cabin", w.at(136, 326, 186, 7), "bone")
    w.put("cottage", w.at(74, 318, -40, 9) @ FLAT, "red")
    w.put("truck", w.at(132, 244, 160, 9), "red")
    for x, y in ((150, 260), (100, 312)):
        w.put("street_lamp", w.at(x, y, 90, 1) @ (turn(84, "Y") if x > 120 else Matrix()), "slate")
    w.put("mast", w.at(236, 306, 0, 2), "red")
    w.put("bent_mast", w.at(-346, 6, 0, 2), "red")
    puddle(w, 80, 270, 15)

    # A mech walked in from the southwest, through the pumps and on around.
    w.tracks([(-340, -300, 0), (-300, -222, 0), (-266, -178, 0), (-258, -124, 0), (-266, -40, 0), (-250, 40, 0), (-282, 130, 0)], 26, 11)
    w.tracks([(360, -96, 0), (292, -38, 0), (262, 16, 0), (240, 130, 0), (190, 240, 0), (100, 280, 0)], 26, 11)


def landmark():
    w = Mound("Geyser", "slag_works", 31, *WHERE, TURNED)
    r = geyser(w)
    # What stood where the mound has grown is under its stone now: it is left out, and nothing else moves.
    put, buried = w.put, []

    def clear(name, frame, *more, **words):
        p = frame.translation
        here = METER @ p
        high = w.ground_at(here.x, here.y) - w.place.translation.z + 14
        if any(solid_at(r, (here.x + dx, here.y + dy, high)) for dx in (-9, 0, 9) for dy in (-9, 0, 9)):
            buried.append(name)
        else:
            put(name, frame, *more, **words)

    w.put = clear
    works(w)
    w.put = put
    print("under the mound:", buried)
    for kind, (points, triangles) in w.gathered.items():
        v = np.array(points, np.float32)
        n = len(v)
        w.stones.setdefault(kind, []).append((v, np.array(triangles), np.ones(n), np.zeros(n), np.full(n, float(kind == "acid"))))
    return w
