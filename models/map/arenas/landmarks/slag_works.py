"""The Geyser: a mound of mineral with cones on top that still throw acid green water, which runs down through basins that
step down its sides. It follows Fly Geyser in Nevada, whose mound grew from an old well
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
    "froth": dict(code="#dfeec4", rough=0.5),
    "acid": dict(code="#3f860f", rough=0.3, glow=1.5),
    # The mineral lips of the basins, as at Dallol: sulfur yellow under the pale salt.
    "sulfur": dict(code="#b39440", rough=0.7, grain=0.16),
}
# The burnt trees of this map are charcoal and ash gray. Black forks looked like cut paper.
flora.COLORS["burnt"] = {"wood": "#5a534f", "leaf2": "#aea59a"}
# The landmark's place on the map: LANDMARK has none for this one, so it stands where scene.py and dress.py put it.
TURNED = 17
WHERE = (70 * math.cos(math.radians(TURNED)) + 45 * math.sin(math.radians(TURNED)), 70 * math.sin(math.radians(TURNED)) - 45 * math.cos(math.radians(TURNED)))
# Each step of the terraces: how far out it reaches, how high it is, how many basins go around it and where they start.
STEPS = [(192, 11, 12, 0.3), (170, 27, 10, 1.7), (143, 60, 9, 0.9), (124, 74, 8, 2.4), (97, 108, 7, 0.2)]
DEEP = 5.0  # of a basin under its rim
# The cones on top: x, y, how high its mouth is, how wide it is below and at the mouth.
CONES = [(-38, 16, 292, 48, 14), (60, -26, 240, 39, 12), (-66, -38, 204, 32, 11), (34, 68, 238, 31, 11)]
WIND = 3.6  # where it blows the water, in radians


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


# By how much the basins of one step stand higher or lower than each other, or each step is one round disc.
WAVE = (4, 6, 7, 6, 7)


def turned_in(step, a):
    """Where an angle falls among a step's basins: a half turn of this for each basin."""
    _, _, count, first = STEPS[step]
    return a * count / 2 + first + 1.5 * np.sin(a * 2 + step * 1.3) + 0.4 * np.sin(a * 5 + step)


def basin_of(step, a):
    """The number of the basin at an angle, and two numbers from 0 to 1 that are its own."""
    n = np.mod(np.floor(turned_in(step, a) / math.pi), STEPS[step][2])
    return n, np.mod(np.sin(n * 12.9898 + step * 78.233) * 43758.5453, 1), np.mod(np.sin(n * 39.425 + step * 11.135) * 24634.6345, 1)


def top_of(step, a):
    return STEPS[step][1] + (basin_of(step, a)[1] - 0.5) * 2 * WAVE[step]


def edge_of(step, a):
    """How far out a step's rim lies at an angle, and how far it is from the wall between two basins (0 at the wall)."""
    far = STEPS[step][0]
    # No basin is as wide as the next one, or reaches as far.
    lobe = np.abs(np.sin(turned_in(step, a)))
    # It reaches much farther to the southwest, where most of the water runs, and is steep on the other side.
    lean = 1 + 0.2 * np.cos(a - 3.9) + 0.09 * np.sin(a * 2 + step * 2.1) + 0.05 * np.sin(a * 3 + step * 4.4)
    return far * lean * (0.75 + 0.26 * lobe**0.5) * (0.92 + 0.11 * basin_of(step, a)[2]), lobe


def terraces(r):
    a, out = np.arctan2(r.y, r.x), np.hypot(r.x, r.y)
    out = out + (r.noise.rough(r.x / 45, r.y / 45, r.z / 70, 2) - 0.5) * 9
    for k in range(len(STEPS)):
        rim, lobe = edge_of(k, a)
        high = top_of(k, a)
        basin = smoothstep(5.0, 8.0, rim - out) * smoothstep(0.08, 0.2, lobe)
        top = high - DEEP * basin
        # Under its lip the wall goes back and hangs in flutes, as dripstone does.
        below = smoothstep(1.0, 9.0, high - r.z)
        flutes = np.abs(np.sin(a * rim / 7.5 + r.noise.rough(r.x / 30, r.y / 30, r.z / 90, 2) * 5))
        inset = below * (3 + 5.5 * flutes) - smoothstep(13.0, 24.0, high - r.z) * 7
        r.d = np.minimum(r.d, np.maximum(out - rim + inset, r.z - top).astype(np.float32))


def runs(step, around=300):
    """The angles of a whole turn, cut where one basin ends and the next one starts."""
    found, last = [], None
    for a in np.linspace(0, 2 * math.pi, around + 1):
        n = float(basin_of(step, a)[0])
        if n != last:
            found.append([])
            last = n
        found[-1].append(float(a))
    return [one for one in found if len(one) > 1]


def lips(w, r):
    """The rim of each basin: a sharp crest of pale salt, and under it a ragged curtain of sulfur."""
    for k in range(len(STEPS)):
        for number, run in enumerate(runs(k)):
            rows = []
            for a in run:
                rim, top = float(edge_of(k, a)[0]), float(top_of(k, a))
                # Never far from the rim: where the wall is worn through, the search came out at another step.
                far = min(rim + 5, max(rim - 6, surface(r, 0, 0, top - 1.5, a, rim + 12)))
                drip = 3.5 + 7 * abs(math.sin(a * 23 + k) * math.sin(a * 9 + k * 2))
                rows.append(
                    [
                        Vector((math.cos(a) * d, math.sin(a) * d, z))
                        for d, z in ((far + 0.5, top - drip), (far + 1.5, top - 0.8), (far - 1.6, top + 1.1), (far - 4.6, top - 2.3))
                    ]
                )
            ribbon(w, "sulfur", [row[:2] for row in rows])
            ribbon(w, "crust", [row[1:] for row in rows])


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
            triangles += [(a, a + n + 1, a + 1), (a, a + n, a + n + 1)]  # Roblox draws only the side that looks out
    mesh(w, kind, points, triangles)


def streams(w, r):
    """The water that runs from the cones' mouths down to the highest basins, and the pool in each mouth."""
    pick = w.random
    for x, y, high, _, mouth in CONES:
        ring = [Vector((x + math.cos(k * math.pi / 8) * mouth * 0.95, y + math.sin(k * math.pi / 8) * mouth * 0.95, high - 3)) for k in range(16)]
        mesh(w, "murk", ring + [Vector((x, y, high - 1.5))], [(k, (k + 1) % 16, 16) for k in range(16)])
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
            # A broad dark stream, one of them with a thin bright streak down its middle.
            ribbon(w, "murk", rows)
            if n == 0:
                glint(w, rows)


def glint(w, rows, share=0.3):
    """A thin bright streak down the middle of a sheet of water, a little in front of it."""
    thin = []
    for left, middle, right in rows:
        out = Vector((middle.x, middle.y, 0)).normalized() * 0.5
        thin.append([middle.lerp(left, share) + out, middle + out * 1.4, middle.lerp(right, share) + out])
    ribbon(w, "acid", thin)


def jets(w):
    """What the cones throw up, as at Strokkur: a column that is dense at its foot, frays into spears of water and breaks
    up into clots and drops at the top, which the wind carries to one side."""
    pick = w.random
    wind = Vector((math.cos(WIND), math.sin(WIND), 0))
    for k, (x, y, high, _, mouth) in enumerate(CONES):
        up, clots, spears, drops = ((180, 270, 11, 190), (110, 130, 7, 90), (68, 75, 5, 50), (82, 90, 6, 60))[k]

        def middle(t):
            return Vector((x, y, high - 4 + up * t)) + wind * up * 0.16 * t * t

        def around(a):
            return Vector((math.cos(a), math.sin(a), 0))

        # The dense heart: a bright core inside a ragged dark body.
        path = [middle(i / 14 * 0.72) for i in range(15)]
        tube(w, "acid", path, [mouth * (0.62 - 0.035 * i + 0.1 * math.sin(i * 2.3 + k)) for i in range(15)], 8)
        # Clots of water, many and thick low down, smaller, paler and farther apart toward the top.
        for n in range(clots):
            t = pick.random() ** 1.3 * 0.95
            a = pick.uniform(0, 2 * math.pi)
            # It swells toward the top into a head of spray, in bursts one over the other.
            wide = mouth * (0.6 + 1.5 * t**1.6) * (1 + 0.3 * math.sin(t * 17 + k))
            p = middle(t) + around(a) * wide * pick.uniform(0.3, 1.0)
            size = mouth * pick.uniform(0.24, 0.5) * (1.1 - 0.45 * t)
            # Dark water at the foot, white spray above: dark lumps high up looked like leaves.
            kind = pick.choice(("murk", "froth") if t < 0.25 else ("froth", "froth", "froth", "froth", "acid") if t < 0.7 else ("froth",))
            clot(w, p, Z + around(a) * (0.12 + 0.4 * t), size, pick.uniform(1.3, 2.0), kind)
        # Spears of water that shoot past the rest, so that its top is ragged and no leaf hangs from it.
        for n in range(spears):
            a = pick.uniform(0, 2 * math.pi)
            start = pick.uniform(0.45, 0.85)
            foot = middle(start) + around(a) * mouth * 0.5
            end = middle(min(1.15, start + pick.uniform(0.2, 0.35))) + around(a) * mouth * pick.uniform(0.7, 1.9)
            thick = mouth * pick.uniform(0.14, 0.27)
            tube(w, "froth", [foot, foot.lerp(end, 0.55), end], [thick, thick * 0.7, 0.2], 5)
        for n in range(drops):
            t = pick.uniform(0.45, 1.3)
            a = pick.uniform(0, 2 * math.pi)
            p = middle(t) + around(a) * mouth * pick.uniform(0.6, 2.9) + wind * mouth * pick.uniform(0, 2.2) * t
            size = pick.choice((0.7, 0.9, 1.1, 1.6, 2.3)) * (0.5 + mouth / 28)
            drop(w, p, Vector((wind.x * 0.3, wind.y * 0.3, -1 if n % 3 else 1)), size, "froth")
        # Where it breaks out it boils over its mouth.
        for n in range(22):
            a = n / 22 * 2 * math.pi + pick.uniform(-0.15, 0.15)
            p = Vector((x, y, high + pick.uniform(-1, 6))) + around(a) * mouth * pick.uniform(0.8, 1.15)
            clot(w, p, around(a) * 0.5 + Z, mouth * pick.uniform(0.22, 0.4), 1.5, "froth")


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
        far = float(edge_of(0, a)[0]) + pick.uniform(14, 34)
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


def drop(w, p, way, size, kind="froth"):
    """A drop of water, drawn out along its way."""
    way = way.normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    around = [p + (u * math.cos(i * math.pi / 2) + v * math.sin(i * math.pi / 2)) * size for i in range(4)]
    faces = [(i, (i + 1) % 4, 4) for i in range(4)] + [((i + 1) % 4, i, 5) for i in range(4)]
    mesh(w, kind, around + [p + way * size * 1.3, p - way * size * 2.0], faces)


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
    for k in range(len(STEPS)):
        for run in runs(k, 260):
            rows = []
            for a in run:
                rim = float(edge_of(k, a)[0])
                inner = float(edge_of(k + 1, a)[0]) - 22 if k + 1 < len(STEPS) else 62.0
                level = float(top_of(k, a)) - 2.0
                # A line of foam of unlike width along its rim, the murky water inside it.
                foam = 2.5 + 2.0 * abs(math.sin(a * 11 + k * 2)) + 1.2 * math.sin(a * 29 + k)
                rows.append([Vector((math.cos(a) * far, math.sin(a) * far, level)) for far in (rim - 4.0, rim - 4.0 - foam, inner)])
            ribbon(w, "froth", [row[:2] for row in rows])
            ribbon(w, "murk", [row[1:] for row in rows])
        for _ in range(34 - 4 * k):  # where it boils: groups of small bright bubbles
            a = w.random.uniform(0, 2 * math.pi)
            rim = float(edge_of(k, a)[0])
            inner = float(edge_of(k + 1, a)[0]) if k + 1 < len(STEPS) else 70.0
            if rim - inner < 16:
                continue
            far = w.random.uniform(inner + 4, rim - 12)
            for _ in range(3):
                x, y = math.cos(a) * far + w.random.uniform(-4, 4), math.sin(a) * far + w.random.uniform(-4, 4)
                bubble(w, x, y, float(top_of(k, a)) - 1.7, w.random.uniform(0.9, 2.4))


def bubble(w, x, y, z, size):
    """A low dome on the water."""
    points = [Vector((x + math.cos(k * math.pi / 3) * size, y + math.sin(k * math.pi / 3) * size, z - 0.3)) for k in range(6)]
    mesh(w, "acid", points + [Vector((x, y, z + size * 0.55))], [(k, (k + 1) % 6, 6) for k in range(6)])


def falls(w, r):
    """Where a basin runs over, its water hangs down the wall into the next one."""
    pick = w.random
    for k in range(len(STEPS)):
        angles = [a for a in np.linspace(0, 2 * math.pi, 720, endpoint=False) if edge_of(k, a)[1] > 0.995]
        spots = [a for i, a in enumerate(angles) if i == 0 or a - angles[i - 1] > 0.1]
        for n, a in enumerate(spots):
            facing = math.cos(a - 3.9)
            if pick.random() > 0.3 + 0.35 * facing:
                continue
            a += pick.uniform(-0.07, 0.07)
            high = float(top_of(k, a))
            low = float(top_of(k - 1, a)) - 2.0 if k else None
            rim = float(edge_of(k, a)[0])
            bottom = low if low is not None else w.ground_at(math.cos(a) * rim, math.sin(a) * rim) + 0.6
            # A few strands of unlike width, with the wall showing between them.
            for strand, off in enumerate((-9, 0, 8)):
                wide = pick.uniform(1.4, 4.6) if strand != 1 else pick.uniform(3, 6)
                if strand != 1 and pick.random() < 0.3:
                    continue
                middle = a + (off + pick.uniform(-2, 2)) / rim
                rows, reached = [], {}
                for i, t in enumerate([-0.2, -0.05] + [i / 8 for i in range(9)]):
                    row = []
                    for j in (-1.0, 0.0, 1.0):
                        swell = 1 + 0.5 * max(t, 0) + 0.25 * math.sin(i * 2.1 + strand * 2 + n)
                        b = middle + j * wide * swell / rim + 0.6 * math.sin(i * 0.9 + n) / rim
                        if i == 0:
                            far, z = float(edge_of(k, b)[0]) - 8, high - 1.6
                        elif i == 1:
                            own, z = float(edge_of(k, b)[0]), float(top_of(k, b))
                            far, z = min(own + 5, max(own - 6, surface(r, 0, 0, z - 1.0, b))) + 0.4, z + 0.6
                        else:
                            z = high - 1.5 - (high - 1.5 - bottom) * t
                            far = max(surface(r, 0, 0, max(z, -99 if low is None else low + 5), b), surface(r, 0, 0, high - 2.0, b) - 1) + 1.0 + (1.2 if not j else 0) + 5 * t * t
                            # Near its foot the rim of the basin below reaches that height, and the water ran out to it as a stripe.
                            far = min(far, float(edge_of(k, b)[0]) + 5 + 5 * t * t, reached[j] + 3.0)
                            far = max(far, min(float(edge_of(k, b)[0]) - 5, reached[j]))
                        reached[j] = far
                        row.append(Vector((math.cos(b) * far, math.sin(b) * far, z)))
                    rows.append(row)
                ribbon(w, "murk", rows)
                if strand == 1:
                    glint(w, rows)
            puddle(w, math.cos(a) * (rim + 9), math.sin(a) * (rim + 9), pick.uniform(9, 16), None if low is None else low + 0.3, "murk")
            puddle(w, math.cos(a) * (rim + 6), math.sin(a) * (rim + 6), pick.uniform(3, 6), None if low is None else low + 0.7, "froth")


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


def geyser_stone(w, r):
    """The mound is made of the map's own rock, whose beds of sulfur are yellow. The rims of its basins are paler still."""
    w.stone(r, most=46000, solid=20.0)
    v, f, dark, edge, crust = w.stones["rock"].pop()
    around = np.arctan2(v[:, 1], v[:, 0])
    for k in range(len(STEPS)):
        high = top_of(k, around)
        drip = 3 + 8 * r.noise(v[:, 0] / 7, v[:, 1] / 7, v[:, 2] * 0) ** 2
        rim = smoothstep(high - drip - 2, high - drip + 1, v[:, 2]) * (1 - smoothstep(high + 1, high + 3, v[:, 2]))
        edge = np.maximum(edge, 1.7 * rim * (np.hypot(v[:, 0], v[:, 1]) > 70))
    w.stones["rock"].append((v, f, dark, edge, crust))


def geyser(w):
    r = Rock((-240, -240, -24), (240, 240, 312), 3.0, seed=31)
    terraces(r)
    cones(r)
    r.wear(((12, 0.8), (7, 0.4)))
    geyser_stone(w, r)
    pools(w)
    falls(w, r)
    streams(w, r)
    lips(w, r)
    jets(w)
    chimneys(w)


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
    geyser(w)
    works(w)
    for kind, (points, triangles) in w.gathered.items():
        v = np.array(points, np.float32)
        n = len(v)
        w.stones.setdefault(kind, []).append((v, np.array(triangles), np.ones(n), np.zeros(n), np.full(n, float(kind == "acid"))))
    return w
