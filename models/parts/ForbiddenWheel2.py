"""Slow Burn: the second Forbidden wheel. A tire of volcanic rock that floats on molten lava, around a whirlpool of it.

Justin approved the look on 2026-12-22 and asked for little movement (docs/models/volcano-wheel.md). It is a showpiece: the
crust breathes in twelve pieces and the whirlpool turns, which src/shared/VolcanoWheel.luau does. The fork on its left side is
the only piece that doesn't roll."""

import math
import random

import numpy as np
from mathutils import Matrix, Vector

from kit.block import LEFT, RIGHT, on
from kit.bones import lighten, object_from
from kit.kit import box
from kit.moving import Moving, ring
from kit.skies import clouds

GRADE = "Forbidden"
# Rock, dark steel, red enamel, the steel of the fork (black and red are shades of it), and pale steel for small pieces.
# The rock is browner and the lava redder than they should look, because the arena is bluer and brighter than the preview.
COLORS = ("#75563f", "#231d27", "#8c1a12", "#8c6464", "#4c4850")
MATERIALS = {"Primary": "Slate"}
# The brightest lava. Darker lava is redder too.
GLOW = "#ff8e2c"
SIZE = (10, 24, 24)
SECTORS = 12
# How far from the axle the lava is, and where the crust starts and ends. It breathes 0.1 studs further out.
LAVA, LOW, HIGH = 9.75, 9.65, 11.25
# The two faces of the lava, right and left, and the hole in the crust that shows them.
RIGHT_FACE, LEFT_FACE, HOLE = 3.2, -2.75, 6.7
DARK, RED = (0.10, 0.10, 0.13), (0.95, 0.10, 0.07)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lava(heat):
    """How much of the paint is left at a heat from 0 to 1: nearly black, dark red, orange, and the paint itself."""
    steps = [0, 0.2, 0.45, 0.72, 1]
    shades = [(0.05, 0.02, 0.03), (0.22, 0.06, 0.10), (0.62, 0.22, 0.30), (1, 0.42, 0.45), (1, 1, 1)]
    return np.stack([np.interp(heat, steps, [s[i] for s in shades]) for i in range(3)], 1)


def ridges(x, y, z=0.0):
    """Bright veins, from 0 to 1."""
    return 1 - np.clip(np.abs(clouds(x, y, z) - 0.5) * 7, 0, 1)


def cells(seeds, low, high, gap, around):
    """The area closest to each seed on a strip that closes after `around`, with half a gap less on every side."""
    made = []
    for i, (sx, sy) in enumerate(seeds):
        shape = [(sx - around / 3, low), (sx + around / 3, low), (sx + around / 3, high), (sx - around / 3, high)]
        for j, (ox, oy) in enumerate(seeds):
            for turn in (-around, 0, around):
                nx, ny = ox + turn - sx, oy - sy
                far = math.hypot(nx, ny)
                if (i == j and turn == 0) or far > around / 2:
                    continue
                nx, ny = nx / far, ny / far
                edge = nx * sx + ny * sy + far / 2 - gap / 2
                cut = []
                for a, b in zip(shape, shape[1:] + shape[:1]):
                    da, db = nx * a[0] + ny * a[1] - edge, nx * b[0] + ny * b[1] - edge
                    if da <= 0:
                        cut.append(a)
                    if (da < 0 < db) or (db < 0 < da):
                        t = da / (da - db)
                        cut.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                shape = cut
        made.append(shape)
    return made


def outward(points, faces, middle):
    """Turns the triangles of a closed shape so that they all look away from its middle."""
    p = np.asarray(points) - middle
    a, b, c = (p[[f[i] for f in faces]] for i in range(3))
    volume = np.einsum("ij,ij->i", a, np.cross(b, c)).sum()
    return faces if volume > 0 else [(f[0], f[2], f[1]) for f in faces]


class Crust:
    """All slabs of rock and the glow at their feet, with the sector that each point moves with."""

    def __init__(self):
        self.random = random.Random(11)
        self.rock, self.fire = ([], [], [], []), ([], [], [], [])

    def add(self, into, points, faces, shades, sector):
        start = len(into[0])
        into[0].extend(points)
        into[1].extend(tuple(start + i for i in f) for f in faces)
        into[2].extend(shades)
        into[3].extend([sector] * len(points))

    def slab(self, shape, place, high, rough):
        """One slab. `place` puts a spot of the flat strip and a height from 0 to `high` onto the wheel."""
        r = self.random
        middle = np.mean(shape, 0)
        outline = []
        for a, b in zip(shape, shape[1:] + shape[:1]):
            long = math.hypot(b[0] - a[0], b[1] - a[1])
            if long < 0.3:
                continue
            count = max(1, round(long / 1.5))
            for k in range(count):
                t, off = k / count, r.uniform(-0.16, 0.16) if k else 0
                outline.append((a[0] + (b[0] - a[0]) * t - (b[1] - a[1]) / long * off, a[1] + (b[1] - a[1]) * t + (b[0] - a[0]) / long * off))
        n = len(outline)
        at = place(*middle, 0)
        sector = int((math.atan2(at[2], at[1]) / math.tau * SECTORS) % SECTORS)
        tone = r.uniform(0.7, 1.0)
        points = []
        # A foot, a broken side, a sharp shoulder, and a top of big uneven faces.
        for size, up, jitter in ((0.98, 0, 0), (1, 0.52, 0.16), (0.82, 0.86, 0.30), (0.42, 1.0, 0.26)):
            for x, y in outline:
                k = size * r.uniform(0.95, 1.0) if up else size
                h = high * up + r.uniform(-jitter, jitter) * rough
                points.append(place(middle[0] + (x - middle[0]) * k, middle[1] + (y - middle[1]) * k, min(h, high + 0.35 * rough)))
        points += [place(*middle, high * r.uniform(0.98, 1.12)), place(*middle, 0)]
        faces, kind = [], []
        for ring_at in range(3):
            for i in range(n):
                a, b = ring_at * n + i, ring_at * n + (i + 1) % n
                faces += [(a, b, b + n), (a, b + n, a + n)]
                kind += [ring_at] * 2
        faces += [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)]
        faces += [((i + 1) % n, i, 4 * n + 1) for i in range(n)]
        kind += [3] * n + [4] * n
        inside = np.mean(points, 0)
        faces = outward(points, faces, inside)
        # Every face is broken at another angle, so it has a shade of its own. The sides are the coldest and darkest rock.
        own, shades = [], []
        for f, k in zip(faces, kind):
            much = tone * r.uniform(0.55, 1.0) * (0.42, 0.62, 1.0, 0.95, 0.3)[k]
            for at_point in f:
                low = 0.45 if k == 0 and at_point < n else 1
                own.append(points[at_point])
                shades.append((much * low, much * low * 0.93, much * low * 0.97))
        self.add(self.rock, own, [(i, i + 1, i + 2) for i in range(0, len(own), 3)], shades, sector)
        # The lava lights the foot of the slab: bright at the bottom, dark red where it ends.
        points, shades = [], []
        for size, up, heat in ((1.0, 0.0, 0.62), (1.012, 0.24, 0.42), (1.03, 0.5, 0.08)):
            for x, y in outline:
                points.append(place(middle[0] + (x - middle[0]) * size, middle[1] + (y - middle[1]) * size, high * up))
                shades.append(lava(np.array([heat * r.uniform(0.6, 1.2)]))[0])
        band = [t for k in range(2) for i in range(n) for a, b in ((k * n + i, k * n + (i + 1) % n),) for t in ((a, b, b + n), (a, b + n, a + n))]
        self.add(self.fire, points, outward(points, band, inside), shades, sector)
        self.veins(faces, own, kind, sector)

    def veins(self, faces, corners, kind, sector):
        """Hairline cracks that glow a dull red. Each one runs from edge to edge over a few faces of the slab's top."""
        r = self.random
        p = np.array(corners).reshape(-1, 3, 3)
        sharing = {}
        for i, f in enumerate(faces):
            if kind[i] in (1, 2, 3):
                for k in range(3):
                    sharing.setdefault(frozenset((f[k], f[(k + 1) % 3])), []).append((i, k))
        starts = [i for i in range(len(faces)) if kind[i] in (2, 3)]
        for _ in range(2):
            i, seen = r.choice(starts), set()
            spot, heat = p[i].mean(0), r.uniform(0.14, 0.27)
            for step in range(r.randint(4, 7)):
                seen.add(i)
                ways = []
                for k in range(3):
                    for j, _ in sharing.get(frozenset((faces[i][k], faces[i][(k + 1) % 3])), []):
                        if j not in seen:
                            ways.append((j, k))
                if not ways:
                    break
                j, k = r.choice(ways)
                t = r.uniform(0.25, 0.75)
                end = p[i][k] * (1 - t) + p[i][(k + 1) % 3] * t
                out = np.cross(p[i][1] - p[i][0], p[i][2] - p[i][0])
                out /= np.linalg.norm(out) + 1e-9
                # A bend halfway, so that it looks torn and not drawn with a ruler.
                side = np.cross(out, end - spot)
                far = np.linalg.norm(side)
                if far > 0.05:
                    side /= far
                    bend = (spot + end) / 2 + side * r.uniform(-0.16, 0.16)
                    wide = [w * (1 - 0.1 * step) for w in (0.05, 0.075, 0.05)]
                    strip = [q + side * w * s + out * 0.035 for q, w in zip((spot, bend, end), wide) for s in (-1, 1)]
                    flat = [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]
                    facing = np.cross(strip[1] - strip[0], strip[3] - strip[0]) @ out
                    flat = flat if facing > 0 else [(a, c, b) for a, b, c in flat]
                    self.add(self.fire, [tuple(q) for q in strip], flat, [lava(np.array([heat * r.uniform(0.7, 1.15)]))[0]] * 6, sector)
                spot, i = end, j


def crust():
    made, r = Crust(), random.Random(3)
    around = math.tau * 10.4
    seeds = [((i + (j % 2) * 0.5 + r.uniform(-0.22, 0.22)) / 13 * around, -3.6 + 7.4 * (j + 0.5 + r.uniform(-0.2, 0.2)) / 3) for i in range(13) for j in range(3)]

    def tread(u, v, h):
        a, far = u / 10.4, LOW + h
        # The shoulders of the tire are lower than its middle.
        far -= max(0, abs(v - 0.1) - 2.8) * 0.15 * h
        return (v, math.cos(a) * far, math.sin(a) * far)

    for shape in cells(seeds, -3.6, 3.8, 0.24, around):
        made.slab(shape, tread, (HIGH - LOW) + r.uniform(-0.6, 0.35), 1.0)
    for side, start, deep in ((1, RIGHT_FACE - 0.05, 1.05), (-1, LEFT_FACE + 0.05, 0.85)):
        around = math.tau * 8.6
        seeds = [((i + r.uniform(-0.2, 0.2)) / 11 * around, r.uniform(7.3, 9.4)) for i in range(11)]
        seeds += [((i + 0.5 + r.uniform(-0.15, 0.15)) / 7 * around, 9.9) for i in range(7)]

        def wall(u, far, h, side=side, start=start):
            a = u / 8.6 + 0.2
            return (start + side * h, math.cos(a) * far, math.sin(a) * far)

        for shape in cells(seeds, HOLE, 10.45, 0.22, around):
            made.slab(shape, wall, deep + r.uniform(-0.25, 0.25), 0.6)
    return made


def disk(face, deep, rings, sides, inner, outer, twist, seed):
    """A flat bowl of lava. The lines between its points follow the streaks."""
    points, heat = [], []
    for i in range(rings + 1):
        t = i / rings
        far = inner + (outer - inner) * t
        x = face - deep * (1 - min(1, far / HOLE)) ** 0.8
        for k in range(sides):
            a = math.tau * k / sides
            b = a - far * twist
            points.append((x, math.cos(b) * far, math.sin(b) * far))
            # Long streaks along the whirl, and small ones across.
            streak = ridges(np.array([math.cos(a) * 2.1]), np.array([math.sin(a) * 2.1 + seed]), far * 0.16)[0]
            soft = clouds(np.array([math.cos(b) * far * 0.8]), np.array([math.sin(b) * far * 0.8]), seed)[0]
            core = float(smooth(5.0, 1.8, np.array(far)))
            heat.append((0.04 + 0.86 * streak**1.4 + 0.6 * (soft - 0.42)) * (1.15 - 0.4 * t) + 0.8 * core)
    faces = []
    for i in range(rings):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, a + sides, b + sides), (a, b + sides, b)]
    if inner > 0 and rings > 1:
        points.append((face - deep, 0, 0))
        heat.append(1)
        faces += [(k, (k + 1) % sides, len(points) - 1) for k in range(sides)]
    # Everything looks along x, to the side that this face is on.
    p = np.asarray(points)
    a, b, c = (p[[f[i] for f in faces]] for i in range(3))
    flips = np.cross(b - a, c - a)[:, 0].sum() * np.sign(face) < 0
    return points, [(f[0], f[2], f[1]) if flips else f for f in faces], lava(np.clip(heat, 0, 1))


def drum():
    """The lava under the tread. It only shows between the slabs."""
    sides, points, heat = 84, [], []
    steps = np.linspace(LEFT_FACE, RIGHT_FACE, 7)
    for x in steps:
        for k in range(sides):
            a = math.tau * k / sides
            points.append((x, math.cos(a) * LAVA, math.sin(a) * LAVA))
            q = np.array([math.cos(a) * 5]), np.array([math.sin(a) * 5]), x * 0.5
            heat.append(0.24 + 0.62 * ridges(*q)[0] ** 1.5)
    faces = []
    for i in range(len(steps) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, b, b + sides), (a, b + sides, a + sides)]
    return points, outward(points, faces, np.zeros(3)), lava(np.clip(heat, 0, 1))


class Wheel(Moving):
    def finish(self):
        names = ["Root", "Whirl", *(f"Crust{i + 1}" for i in range(SECTORS))]

        def mesh(channel, points, faces, shades, bones):
            n = len(points)
            return object_from(channel, points, faces, np.asarray(bones).reshape(n, 1), np.ones((n, 1)), names, np.asarray(shades))

        made = crust()
        extra = [mesh(channel, part[0], part[1], part[2], [s + 2 for s in part[3]]) for channel, part in (("Primary", made.rock), ("Glow", made.fire))]
        # Broken rock has an edge between any two of its faces.
        for e in extra[0].data.edges:
            e.use_edge_sharp = True
        extra.append(mesh("Glow", *drum(), [0] * (84 * 7)))
        # The left side is mostly behind the fork, so it gets fewer points.
        for face, deep, bone, seed, rings, sides in ((RIGHT_FACE, 1.5, 1, 0, 13, 84), (LEFT_FACE, 0.5, 0, 9, 7, 48)):
            own = disk(face, deep, rings, sides, 0.45, HOLE + 0.1, 0.42, seed)
            extra.append(mesh("Glow", *own, [bone] * len(own[0])))
            # Behind the slabs on the side.
            under = disk(face, 0, 2, 60, HOLE, LAVA, 0.1, seed + 4)
            extra.append(mesh("Glow", under[0][:-1], [f for f in under[1] if max(f) < len(under[0]) - 1], under[2][:-1], [0] * (len(under[0]) - 1)))
        self.glass = extra
        objects, removed = super().finish()
        for o in objects:
            if o.name == "Hardware":
                o.name = "Hardware.Fork"
        return objects, removed


def rim(p):
    """The steel around the whirlpool on the right side: a ring, five spokes and a hub."""
    face = on(RIGHT, 0)
    ring(p, "Secondary", face, HOLE + 0.02, HOLE - 0.42, 2.9, 3.75, 48, 0.12)
    ring(p, "Accent", face, HOLE - 0.36, HOLE - 0.48, 3.3, 3.82, 48, 0.04)
    ring(p, "Secondary", on(LEFT, 0), HOLE + 0.35, HOLE - 0.6, 2.5, 3.6, 40, 0.14)
    for i in range(5):
        turn = face @ Matrix.Rotation(math.tau * i / 5 + math.pi / 2, 4, "Z")
        arm = [(0.9, -0.95), (2.6, -0.78), (4.6, -0.46), (6.3, -0.72), (6.3, 0.72), (4.6, 0.46), (2.6, 0.78), (0.9, 0.95)]
        p.slab("Secondary", turn @ Matrix.Translation((0, 0, 3.55)), arm, 0.78, 0.16, both=True)
        p.slab("Accent", turn @ Matrix.Translation((0, 0, 4.25)), [(2.2, -0.19), (5.0, -0.09), (5.0, 0.09), (2.2, 0.19)], 0.26, 0.07)
        # Heavy lugs that clamp the ring to the rock.
        lug = turn @ Matrix.Rotation(math.tau / 10, 4, "Z")
        p.slab("Secondary", lug @ Matrix.Translation((0, 0, 3.6)), box(5.95, -0.5, 6.85, 0.5, 0.16), 0.55, 0.12)
        p.bolt(lug, 6.4, 0, 4.1, 0.27)
    # An open hub: a collar with a red edge, a dark well in it, and a hexagonal axle with five studs.
    ring(p, "Secondary", face, 1.98, 1.3, 2.2, 4.62, 28, 0.12)
    ring(p, "Accent", face, 2.02, 1.72, 4.5, 4.76, 32, 0.06)
    p.turned("Secondary", face @ Vector((0, 0, 2.0)), face @ Vector((0, 0, 3.9)), [(0, 1.35), (1, 1.35)], 24)
    p.turned("Detail", face @ Vector((0, 0, 3.8)), face @ Vector((0, 0, 4.86)), [(0, 0.62), (0.7, 0.62), (0.8, 0.5), (1, 0.42)], 6)
    for i in range(5):
        a = math.tau * (i + 0.5) / 5
        p.bolt(face, 0.98 * math.cos(a), 0.98 * math.sin(a), 3.88, 0.2)


def fork(p):
    """What holds the wheel: an arm on its left side, from the axle up to the mech. It has a window, so the lava shows."""
    side = on(LEFT, 4.08)
    with p.on_bone("Root", DARK):
        p.turned("Hardware", side @ Vector((0, 0, -1.4)), side @ Vector((0, 0, 0.8)), [(0, 1.2), (0.55, 1.2), (0.62, 2.0), (0.92, 2.0), (1, 1.8)], 20)
        for s in (-1, 1):
            leg = [(0.9, 0.6), (2.0, 0.1), (4.4, 8.9), (4.9, 11.1), (3.0, 11.1), (2.6, 9.2)]
            leg = [(x * s, y) for x, y in leg]
            p.slab("Hardware", side, leg if s > 0 else leg[::-1], 0.62, 0.14, both=True)
        p.slab("Hardware", side, box(-3.0, 8.9, 3.0, 10.0, 0.2), 0.5, 0.12, both=True)
        p.slab("Hardware", side, box(-5.6, 10.5, 5.6, 12.0, 0.45), 0.9, 0.18, both=True)
    with p.on_bone("Root", RED):
        for s in (-1, 1):
            strip = [(1.85 * s, 2.4), (2.35 * s, 2.3), (3.85 * s, 8.3), (3.3 * s, 8.4)]
            p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.58)), strip if s > 0 else strip[::-1], 0.22, 0.06)
        ring(p, "Hardware", side, 1.55, 1.05, 0.7, 0.92, 24, 0.06)
        p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.38)), box(-5.2, 10.85, 5.2, 11.75, 0.3), 0.3, 0.07)
    with p.on_bone("Root", (0.55, 0.62, 0.72)):
        p.turned("Hardware", side @ Vector((0, 0, 0.6)), side @ Vector((0, 0, 0.9)), [(0, 0.8), (0.6, 0.8), (1, 0.55)], 6)
        for x in (-4.4, -1.6, 1.6, 4.4):
            p.turned("Hardware", side @ Vector((x, 11.35, 0.7)), side @ Vector((x, 11.35, 0.92)), [(0, 0.34), (0.6, 0.34), (1, 0.24)], 6)


def build():
    places = {"Whirl": (0, 0, 0)}
    for i in range(SECTORS):
        a = math.tau * (i + 0.5) / SECTORS
        places[f"Crust{i + 1}"] = (0, 10 * math.cos(a), 10 * math.sin(a))
    p = Wheel("ForbiddenWheel2", SIZE, places, seed=2)
    rim(p)
    fork(p)
    return p


def light(objects):
    """What every mech carries. All of it rolls except the fork, and nothing turns on a wall."""
    for o in objects:
        o.vertex_groups.clear()
    made = lighten(objects, {"Primary": 6200, "Secondary": 1400, "Accent": 600, "Hardware.Fork": 600, "Glow": 9000, "Detail": 260})
    for o in made:
        o.data.set_sharp_from_angle(angle=math.radians(3 if o.name.startswith("Primary") else 30))
        if o.name.startswith("Hardware"):
            o.name = "Hardware.Fork"
            del o["scene"]
    return made
