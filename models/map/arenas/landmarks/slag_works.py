"""The Geyser: a broad gray mound of mineral on wide terraces with one tall vent and two lower ones, where the game's particles
rise, and lime acid that runs from each of them down to the foot. It follows the picture of this map that was approved, Fly
Geyser in Nevada, whose mound grew from an old well (https://en.wikipedia.org/wiki/Fly_Geyser), and the terraces of Mammoth
Hot Springs (https://pubs.usgs.gov/bul/1444/report.pdf). The pumps that drew from it stand around its foot, and a mech has
walked through them."""

import math

import numpy as np
from scipy import ndimage as nd

import folders
from nature import Landmark, Rock, smoothstep
from small import *
from draw import METER, Wreck, along

KINDS = {
    # Gray mineral, and the same with a yellow-green hue on the rims, as on the picture that was approved. Both are Roblox's
    # rock: plastic shines white against the sun.
    "rock": dict(code="#686b60", rough=0.75, grain=0.14),
    "bed": dict(code="#7c7a41", rough=0.75, grain=0.14),
    # Neon comes out 1.7 times brighter and glows, so the yellow-lime of the middle of a stream is dark here.
    "acid": dict(code="#59932a", rough=0.3, glow=1.5),
    # The thin edges of a stream and of a pool, where the rock shows through: darker and greener, and not glowing. They are called
    # snow only so that pieces.py makes them of Roblox's rough snow: its plastic shines white against the sun.
    "snow": dict(code="#486827", rough=0.6),
}


# The landmark's place on the map: LANDMARK has none for this one, so it stands where scene.py and dress.py put it.
TURNED = 17
WHERE = (70 * math.cos(math.radians(TURNED)) + 45 * math.sin(math.radians(TURNED)), 70 * math.sin(math.radians(TURNED)) - 45 * math.cos(math.radians(TURNED)))
# The terraces from the foot up: how far out the middles of their basins lie (as a share of how far the mound may reach), how
# high their rims are, how many there are and how wide they are. Few and broad, so the basins of one terrace run into each other.
RINGS = [(0.66, 30, 7, 70, 96), (0.5, 68, 6, 58, 80), (0.33, 106, 5, 50, 66), (0.16, 146, 4, 42, 54)]
# The three vents in the landmark's own frame: x, y, how high and how wide the mouth is. The tall one first. The southwest,
# where the first picture looks from, sees them side by side.
VENTS = [(-24, 14, 396, 22), (62, -52, 322, 13), (-10, -48, 270, 12)]
# The mouths that the game's particles rise from: their middles on the map in plan units, and how wide they are.
MOUTHS = [
    (
        round(WHERE[0] + x * math.cos(math.radians(TURNED)) - y * math.sin(math.radians(TURNED)), 1),
        round(WHERE[1] + x * math.sin(math.radians(TURNED)) + y * math.cos(math.radians(TURNED)), 1),
        68.0 + high,
        wide,
    )
    for (x, y, high, _), wide in zip(VENTS, (44.0, 24.0, 22.0))
]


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
                     deep=pick.uniform(3, 5.5), dry=pick.random_sample() < 0.3, lip=pick.uniform(0, 1),
                     phase=pick.uniform(0, 7, 4), seed=pick.randint(1000))
            )  # fmt: skip
    return sorted(found, key=lambda b: b["high"])


def outline(b, t):
    """How far a basin's rim lies from its middle at an angle: drawn out along the slope's contour, and never a circle."""
    side = np.abs(np.sin(t - b["out"]))
    p = b["phase"]
    wobble = 0.17 * np.sin(2 * t + p[0]) + 0.12 * np.sin(3 * t + p[1]) + 0.08 * np.abs(np.sin(4 * t + p[2])) + 0.04 * np.sin(9 * t + p[3])
    return b["size"] * (0.82 + 0.36 * side + wobble)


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
        hollow = np.maximum(np.maximum(out - rim + 10.0, high - b["deep"] - r.z), r.z - high - 16)
        r.d = np.maximum(r.d, -hollow.astype(np.float32))


def spires(r):
    """Three knotty vents on the top terrace: each has a waist, a swollen head and lumps where the water built it up."""
    top = Rock(tuple(r.low), tuple(r.low + (np.array(r.d.shape) - 1) * r.step), r.step, seed=67)
    pick = top.random
    for n, (vx, vy, high, mouth) in enumerate(VENTS):
        fx, fy = vx * 0.6, vy * 0.6
        thick = (1.0, 0.82, 0.8)[n]
        foot = 100
        up = lambda t: foot + (high - foot) * t
        top.limb(
            [
                (fx, fy, foot, 72 * thick),
                (vx * 0.8, vy * 0.8, up(0.22), 56 * thick),
                (vx * 0.95, vy * 0.95, up(0.48), 34 * thick),
                (vx * 1.1, vy, up(0.62), 41 * thick),
                (vx, vy, up(0.78), 26 * thick),
                (vx, vy, up(0.9), 32 * thick),
                (vx, vy, high - 6, mouth * 1.05),
            ],
            9,
        )
        for _ in range(14 if n == 0 else 9):
            t, a = pick.uniform(0.15, 0.9), pick.uniform(0, 2 * math.pi)
            far = (58 - 34 * t) * thick
            px, py, z = fx + (vx - fx) * t + math.cos(a) * far, fy + (vy - fy) * t + math.sin(a) * far, up(t)
            size = pick.uniform(11, 19) * (1.1 - 0.45 * t) * thick
            top.limb([(px, py, z, size), (px - math.cos(a) * 4, py - math.sin(a) * 4, z - size * 2.0, size * 0.55)], 6)
    # One ridge ties the tall vent to the one on its right.
    a, b = VENTS[0], VENTS[1]
    top.limb([(a[0], a[1], 225, 30), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 188, 24), (b[0], b[1], 225, 26)], 14)
    # Broken lips that hang out around the tall vent, with drips of stone under them, so it is no smooth knob.
    vx, vy, high, _ = VENTS[0]
    for t, turned, spread, out in ((0.5, -2.7, 2.2, 47), (0.72, -1.2, 2.0, 44), (0.89, 2.7, 1.8, 45)):
        z = 100 + (high - 100) * t
        arc = [turned + spread * (k / 5 - 0.5) for k in range(6)]
        rim = [(vx + math.cos(a) * out * pick.uniform(0.85, 1.12), vy + math.sin(a) * out * pick.uniform(0.85, 1.12), z + pick.uniform(-5, 5)) for a in arc]
        top.limb([(*p, 9.5) for p in rim], 5)
        for (px, py, pz), a in zip(rim, arc):
            top.limb([(vx + math.cos(a) * 20, vy + math.sin(a) * 20, pz - 8, 12), (px, py, pz, 9)], 4)
            top.limb([(px, py, pz, 7), (px - math.cos(a) * 3, py - math.sin(a) * 3, pz - pick.uniform(18, 34), 3.2)], 3)
    top.warp(48, 5)
    top.layers((14, 34), 2.2, (0.06, -0.04), 14)
    top.wear(((34, 3.6), (14, 2.0)))
    for vx, vy, high, mouth in VENTS:  # their open mouths, ragged
        turn = np.arctan2(top.y - vy, top.x - vx)
        ragged = mouth * (0.72 + 0.12 * np.sin(turn * 3 + high) + 0.07 * np.sin(turn * 7))
        d = np.hypot(top.x - vx, top.y - vy) - ragged
        top.cut(np.maximum(d, (high - 14) - top.z), 3)
        for a in (high * 0.07, high * 0.07 + 2.3, high * 0.07 + 3.9):  # pieces broke out of its lip
            gone = np.sqrt((top.x - vx - math.cos(a) * mouth) ** 2 + (top.y - vy - math.sin(a) * mouth) ** 2 + ((top.z - high - 2) * 0.7) ** 2)
            top.cut(gone - mouth * pick.uniform(0.34, 0.5), 2)
    r.add(top.d, 8.0)


def solid_at(r, p):
    """Whether there is rock at a point."""
    return nd.map_coordinates(r.d, ((np.array(p) - r.low) / r.step)[:, None], order=1, mode="nearest")[0] < 0


def top_of(r, x, y):
    """How high the highest rock stands over a place, or nothing."""
    z = np.arange(455, -22, -1.0)
    p = np.stack([np.full(len(z), x), np.full(len(z), y), z])
    inside = np.nonzero(nd.map_coordinates(r.d, (p - r.low[:, None]) / r.step, order=1, mode="nearest") < 0)[0]
    return float(z[inside[0]]) if len(inside) else None


def ribbon(w, kind, rows):
    """A sheet through rows of points across it."""
    n = len(rows[0])
    points = [p for row in rows for p in row]
    triangles = []
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            a = i * n + j
            triangles += [(a, a + n + 1, a + 1), (a, a + n, a + n + 1)]  # Roblox draws only the side that looks out
    mesh(w, kind, points, triangles)


def pools(w, r, found):
    """Acid stands in more than half of the basins."""
    for k, b in enumerate(found):
        if b["dry"] and k % 3:
            continue
        level = b["high"] - b["deep"] * 0.4
        n = 30
        points = []
        for share in (0.74, 1.0):
            for i in range(n):
                t = i * 2 * math.pi / n
                far = (float(outline(b, t)) - 6.0) * share
                points.append(Vector((b["x"] + math.cos(t) * far, b["y"] + math.sin(t) * far, level)))
        middle = len(points)
        points.append(Vector((b["x"], b["y"], level)))
        floored = [solid_at(r, (p.x, p.y, b["high"] - b["deep"] - 2.5)) and not solid_at(r, (p.x, p.y, level + 3)) for p in points]
        inner, outer = [], []
        for i in range(n):
            j = (i + 1) % n
            for tri, into in (((middle, i, j), inner), ((i, n + i, n + j), outer), ((i, n + j, j), outer)):
                if all(floored[v] for v in tri):
                    into.append(tri)
        for kind, tris in (("acid", inner), ("snow", outer)):
            if tris:
                used = sorted({v for tri in tris for v in tri})
                again = {v: k for k, v in enumerate(used)}
                mesh(w, kind, [points[v] for v in used], [tuple(again[v] for v in tri) for tri in tris])


def skin(r, cx, cy, z, a, far):
    """How far from an upright axis the rock's outer side lies, at one height and angle."""
    out = np.arange(far, 0, -1.0)
    p = np.stack([cx + np.cos(a) * out, cy + np.sin(a) * out, np.full(len(out), z)])
    inside = np.nonzero(nd.map_coordinates(r.d, (p - r.low[:, None]) / r.step, order=1, mode="nearest") < 0)[0]
    return float(out[inside[0]]) if len(inside) else 0.0


def course(w, r, vent, angle, far, phase):
    """The way of a stream: from a mouth over its lip, down the side of the vent, then over the terraces to the foot. Each step
    is how far it has run, its angle, how far out it is, how high, and whether it lies on a level or clings to a side."""
    vx, vy, high, mouth = vent

    def turned(run):
        return angle + (0.3 * math.sin(run / 34 + phase) + 0.11 * math.sin(run / 12.5 + phase * 2)) * min(1.0, run / 55)

    s, z, run = mouth * 0.95, high - 2, 0.0
    steps = [(0.0, turned(0), mouth * 0.45, high - 9, True), (0.0, turned(0), mouth * 0.9, high + 0.5, True)]
    # Down the side of the vent, until it reaches the top terrace.
    while z > 40:
        z -= 5.0
        run += 5.0
        here = skin(r, vx, vy, z, turned(run), s + 15)
        if here > s + 13:
            z += 5.0
            break
        s = max(here, s - 2.2) if here > 0 else s - 2.2
        steps.append((run, turned(run), s, z, False))
    # Then outward and down over the terraces.
    start = s
    while s < max(far, start + 40):
        s += 4.0
        run += 4.0
        a = turned(run)
        x, y = vx + math.cos(a) * s, vy + math.sin(a) * s
        ground = w.ground_at(x, y)
        here = top_of(r, x, y)
        here = ground if here is None else max(here, ground)
        down = min(z + 1.0, here)
        if z - down > 7:  # over a rim: down its front
            for k in range(1, int((z - down) // 8) + 1):
                steps.append((run, a, s - 1.0 + 0.5 * k, z - 8 * k, False))
        z = down
        steps.append((run, a, s, z, True))
        if here < ground + 3:
            break
    return steps


def half_width(run, total, wide, phase):
    """A stream grows wider on its way, and swells and narrows."""
    swell = 1 + 0.34 * math.sin(run / 21 + phase * 3) + 0.16 * math.sin(run / 8.5 + phase)
    return (3.2 + wide * min(1.0, run / total) ** 0.8) * swell


def groove(r, vent, steps, total, wide, phase):
    """Water that ran so long has worn itself a bed 3 to 6 studs deep."""
    vx, vy = vent[:2]
    for run, a, s, z, level in steps[1:]:
        hw = half_width(run, total, wide, phase) * 1.15
        deep = 3.5 + 2.5 * min(1.0, run / total)
        out = np.array((math.cos(a), math.sin(a), 0.0))
        p = np.array((vx, vy, z)) + out * s
        p = p + (np.array((0.0, 0.0, 1.0)) if level else out) * (hw - deep)
        low = np.maximum(((p - hw - 4 - r.low) / r.step).astype(int), 0)
        top = np.minimum(((p + hw + 4 - r.low) / r.step).astype(int) + 2, r.d.shape)
        if np.any(top <= low):
            continue
        window = tuple(slice(i, j) for i, j in zip(low, top))
        x, y, h = np.meshgrid(*(r.low[k] + np.arange(low[k], top[k]) * r.step for k in range(3)), indexing="ij")
        ball = np.sqrt((x - p[0]) ** 2 + (y - p[1]) ** 2 + (h - p[2]) ** 2) - hw
        r.d[window] = np.maximum(r.d[window], -ball.astype(np.float32))


def stream(w, r, vent, steps, total, wide, phase, aside=lambda run: 0.0, thin=1.0):
    """Acid in its bed: a yellow-lime middle between two darker edges, in one piece from the lip to where it ends."""
    vx, vy = vent[:2]
    rows = []
    for run, a, s, z, level in steps:
        hw = half_width(run, total, wide, phase) * thin
        # The bright water pinches between mineral lips, then fans out on each shelf.
        # Keep both wet edges on the same vertices as the flow, with no extra faces.
        span = (0.54 if level else 0.39) + 0.12 * math.sin(run / 13 + phase)
        drift = 0.16 * math.sin(run / 23 + phase * 2)
        shares = (-1.2, drift - span, drift - span / 3, drift + span / 3, drift + span, 1.2)
        a = a + aside(run) / max(s, 20.0)
        row = []
        for share in shares:
            u = a + share * hw / max(s, hw + 6)
            if run == 0:
                row.append(Vector((vx + math.cos(u) * s, vy + math.sin(u) * s, z)))
            elif level:
                here = top_of(r, vx + math.cos(u) * s, vy + math.sin(u) * s)
                h = z if here is None else min(z + 4, max(z - 7, here))
                row.append(Vector((vx + math.cos(u) * s, vy + math.sin(u) * s, h + 1.7)))
            else:
                side = skin(r, vx, vy, z, u, s + 10)
                side = s if side <= 0 else min(s + 5, max(s - 8, side))
                row.append(Vector((vx + math.cos(u) * (side + 1.9), vy + math.sin(u) * (side + 1.9), z)))
        rows.append(row)
    ribbon(w, "snow", [row[:2] for row in rows])
    ribbon(w, "acid", [row[1:5] for row in rows])
    ribbon(w, "snow", [row[4:] for row in rows])


def basin(w, x, y, radius, level=None):
    """Where a stream ends: a pool in a rim of dried crust."""
    puddle(w, x, y, radius, level)
    pick = w.random
    ring = []
    for i in range(21):
        a = (i % 20) * math.pi / 10
        far = radius * (1.06 + 0.2 * math.sin(3 * a + x) + 0.1 * math.sin(7 * a + y))
        px, py = x + math.cos(a) * far, y + math.sin(a) * far
        ring.append(Vector((px, py, (w.ground_at(px, py) if level is None else level) + 0.2)))
    tube(w, "bed", ring, [pick.uniform(1.6, 4.2) for _ in ring], 6)


def streams(w, r, ways):
    """The streams in their beds, each to a basin. Some part in two and meet again."""
    for k, (vent, steps, total, wide, phase) in enumerate(ways):
        stream(w, r, vent, steps, total, wide, phase)
        if k in (0, 2, 4, 6):
            first, last = total * 0.34, total * 0.74
            part = [step for step in steps if first <= step[0] <= last]
            aside = lambda run: (26 if k % 4 else -26) * math.sin(math.pi * (run - first) / (last - first))
            if len(part) > 3:
                stream(w, r, vent, part, total, wide, phase + 2, aside, 0.5)
        run, a, s, z, _ = steps[-1]
        x, y = vent[0] + math.cos(a) * (s + 7), vent[1] + math.sin(a) * (s + 7)
        basin(w, x, y, half_width(run, total, wide, phase) * 1.5, None if z < w.ground_at(x, y) + 8 else z + 0.6)
    for vx, vy, high, mouth in VENTS:
        points = [Vector((vx + math.cos(k * math.pi / 8) * mouth * 0.95, vy + math.sin(k * math.pi / 8) * mouth * 0.95, high - 8)) for k in range(16)]
        mesh(w, "acid", points + [Vector((vx, vy, high - 7))], [(k, (k + 1) % 16, 16) for k in range(16)])


def beds(w, r):
    """Each vent spills: most of it to the side that the first picture looks from. Angles are in the landmark's frame. Gives the
    way of each stream, after it has cut their beds into the rock."""
    main, right, front = VENTS
    ways = []
    for vent, angle, far, wide, phase in (
        (main, -2.55, 250, 13, 0.3),
        (main, -1.95, 215, 9, 2.2),
        (main, 2.6, 225, 11, 4.0),
        (main, 0.75, 220, 12, 1.1),
        (right, -0.95, 190, 11, 3.1),
        (right, -1.95, 160, 7, 5.0),
        (front, -2.2, 195, 12, 1.7),
    ):
        steps = course(w, r, vent, angle, far, phase)
        ways.append((vent, steps, max(steps[-1][0], 1.0), wide, phase))
    for vent, steps, total, wide, phase in ways:
        groove(r, vent, steps, total, wide, phase)
    return ways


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
            tube(w, ("rock", "rock", "bed")[(group + n) % 3], path, radii, 7)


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


def puddle(w, x, y, radius, level=None):
    """A shallow splash of acid with a ragged edge, on the ground or at a level."""
    r = w.random
    points = []
    for i in range(18):
        a = i * math.pi / 9
        far = radius * r.uniform(0.6, 1.25)
        px, py = x + math.cos(a) * far, y + math.sin(a) * far
        points.append(Vector((px, py, w.ground_at(px, py) + 0.5 if level is None else level)))
    points.append(Vector((x, y, w.ground_at(x, y) + 0.7 if level is None else level + 0.3)))
    mesh(w, "acid", points, [(i, (i + 1) % 18, 18) for i in range(18)])


def geyser_stone(w, r, found):
    """The mound is gray rock. Where the water ran longest, on the rims of its basins and the heads of its vents, it left a
    yellow-green skin, ragged and not of one depth."""
    w.stone(r, most=44000, solid=20.0)
    v, f, dark, edge, crust = w.stones["rock"].pop()
    drip = 3 + 26 * r.noise(v[:, 0] / 19, v[:, 1] / 19, v[:, 2] * 0) ** 2
    hue = np.zeros(len(v), bool)
    for b in found:
        dx, dy = v[:, 0] - b["x"], v[:, 1] - b["y"]
        near = np.hypot(dx, dy) - outline(b, np.arctan2(dy, dx))
        hue |= (near > -10) & (near < 8) & (v[:, 2] > b["high"] - drip) & (v[:, 2] < b["high"] + 3)
    for _, _, high, _ in VENTS:
        hue |= (v[:, 2] > high - 8 - drip * 0.8) & (v[:, 2] < high + 8)
    of = hue[f].sum(1) >= 2
    for kind, faces in (("rock", f[~of]), ("bed", f[of])):
        used, again = np.unique(faces, return_inverse=True)
        w.stones.setdefault(kind, []).append((v[used], again.reshape(-1, 3), dark[used], edge[used], crust[used]))


def geyser(w):
    r = Rock((-304, -304, -24), (304, 304, 456), 3.8, seed=31)
    found = basins()
    terraces(r, found)
    spires(r)
    far = np.hypot(r.x, r.y) - reach(np.arctan2(r.y, r.x))
    r.d = np.maximum(r.d, far.astype(np.float32))
    r.wear(((12, 0.8), (7, 0.4)))
    ways = beds(w, r)
    geyser_stone(w, r, found)
    pools(w, r, found)
    streams(w, r, ways)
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
