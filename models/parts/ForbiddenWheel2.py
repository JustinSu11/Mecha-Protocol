"""Slow Burn: the second Forbidden wheel. A tire of volcanic rock that floats on molten lava, around a whirlpool of it.

Justin approved the look on 2026-12-22 and asked for little movement (docs/models/volcano-wheel.md). It is a showpiece: the
crust breathes in twelve pieces and the whirlpool turns, which src/shared/VolcanoWheel.luau does. The fork on its left side is
the only piece that doesn't roll."""

import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from kit.block import LEFT, RIGHT, on
from kit.bones import lighten, object_from
from kit.kit import _curve, box, frame
from kit.moving import Moving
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
# The lighter black of the covers on the fork, and its bare steel.
COVER, STEEL = (0.19, 0.19, 0.24), (0.55, 0.62, 0.72)
# The cracks between the twelve plates of crust are wide, and the ones inside a plate narrow.
WIDE, NARROW = 0.3, 0.2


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


def cells(seeds, low, high, plates, around):
    """The area closest to each seed on a strip that closes after `around`, with half a crack less on every side. `plates` says which
    of the twelve big plates each one belongs to."""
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
                gap = NARROW if plates[i] == plates[j] else WIDE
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

    def __init__(self, fine):
        self.random, self.fine = random.Random(16), fine
        self.rock, self.fire = ([], [], [], []), ([], [], [], [])

    def add(self, into, points, faces, shades, sector):
        start = len(into[0])
        into[0].extend(points)
        into[1].extend(tuple(start + i for i in f) for f in faces)
        into[2].extend(shades)
        into[3].extend([sector] * len(points))

    def slab(self, shape, place, high, rough, sector, flow=None):
        """One slab of cooled lava. `place` puts a spot of the flat strip and a height from 0 to `high` onto the wheel. Its edges sink
        toward the cracks. With `flow`, the way the lava ran, three folds lie on its lower half, each on top of the one before."""
        r = self.random
        middle, outline = np.mean(shape, 0), []
        step = 1.5 if self.fine else 2.6
        for a, b in zip(shape, shape[1:] + shape[:1]):
            long = math.hypot(b[0] - a[0], b[1] - a[1])
            if long < 0.3:
                continue
            count = max(1, round(long / step))
            for k in range(count):
                t, off = k / count, r.uniform(-0.16, 0.16) if k else 0
                outline.append((a[0] + (b[0] - a[0]) * t - (b[1] - a[1]) / long * off, a[1] + (b[1] - a[1]) * t + (b[0] - a[0]) / long * off))
        n, outline = len(outline), np.array(outline)
        tone, seed = r.uniform(0.58, 1.0), r.uniform(0, 50)
        if self.fine:
            self.top(outline, middle, place, high, rough, sector, flow, tone, seed)
        else:
            self.low_top(outline, middle, place, high, rough, sector, flow, tone, seed)
        # The lava lights the foot of the slab: bright at the bottom, dark red where it ends.
        inside = np.array(place(*middle, high * 0.4))
        points, shades = [], []
        for size, up, heat in ((1.0, 0.0, 0.62), (1.01, 0.24, 0.42), (1.02, 0.5, 0.08)):
            for x, y in outline:
                points.append(place(middle[0] + (x - middle[0]) * size, middle[1] + (y - middle[1]) * size, high * up))
                shades.append(lava(np.array([heat * r.uniform(0.6, 1.2)]))[0])
        band = [t for k in range(2) for i in range(n) for a, b in ((k * n + i, k * n + (i + 1) % n),) for t in ((a, b, b + n), (a, b + n, a + n))]
        self.add(self.fire, points, outward(points, band, inside), shades, sector)
        self.cracks(sector)

    def top(self, outline, middle, place, high, rough, sector, flow, tone, seed):
        """The rock of a slab, for the close model."""
        r, n = self.random, len(outline)
        # Two rings for the sides, one for the rounded edge, and then the top.
        points, light = [], []
        for size, up, jitter, much in ((1, 0, 0, 0.2), (1, 0.46, 0.07, 0.4), (0.9, 0.84, 0.1, 0.95)):
            for x, y in outline:
                k = size * (r.uniform(0.95, 1.0) if up else 0.99)
                points.append((middle[0] + (x - middle[0]) * k, middle[1] + (y - middle[1]) * k, high * up + r.uniform(-jitter, jitter) * rough))
                light.append(much)
        edge = np.array(points[2 * n :])[:, :2]
        for x, y, up, much in self.folds(edge, high, rough, flow) if flow is not None else self.broken(edge, high, rough):
            points.append((x, y, up))
            light.append(much)
        faces = [t for k in range(2) for i in range(n) for a, b in ((k * n + i, k * n + (i + 1) % n),) for t in ((a, b, b + n), (a, b + n, a + n))]
        flat = [Vector(q[:2]) for q in points[2 * n :]]
        found = delaunay_2d_cdt(flat, [], [list(range(n))], 1, 1e-4)
        # Two spots that fall together come back as one.
        names = [2 * n + first[0] for first in found[3]]
        way = np.cross(outline[1] - outline[0], middle - outline[0])
        faces += [tuple(names[i] for i in (f if way > 0 else f[::-1])) for f in found[2]]
        kind = [i // (2 * n) for i in range(4 * n)] + [2] * len(found[2])
        points = [place(*q) for q in points]
        inside = np.array(place(*middle, high * 0.4))
        faces = outward(points, faces, inside)
        p = np.array(points)
        # Broken and folded rock is never one even brown.
        spots = clouds(p[:, 0] * 0.9 + seed, p[:, 1] * 0.9, p[:, 2] * 0.9)
        shades = tone * np.array(light) * (0.35 + 1.25 * spots)
        self.add(self.rock, points, faces, [(c, c * 0.93, c * 0.97) for c in np.clip(shades, 0.05, 1)], sector)
        self.found = faces, p[np.array(faces)], kind

    def low_top(self, outline, middle, place, high, rough, sector, flow, tone, seed):
        """The rock of a slab, for the model on every mech. Its folds are built low instead of taking points out of the close ones:
        two or three long ropes across the slab. Each one rises slowly, drops at a hard edge, and has a dark hollow at its foot."""
        r, n = self.random, len(outline)
        points, light = [], []
        # The foot is hidden behind the glow, so the sides start halfway up.
        for size, up, jitter, much in ((1, 0.42, 0.05, 0.34), (0.9, 0.84, 0.08, 0.92)):
            for x, y in outline:
                k = size * r.uniform(0.96, 1.0)
                points.append((middle[0] + (x - middle[0]) * k, middle[1] + (y - middle[1]) * k, high * up + r.uniform(-jitter, jitter) * rough))
                light.append(much * r.uniform(0.9, 1.05))
        edge = np.array(points[n:])[:, :2]
        ropes, lines = self.ropes(edge, high, rough, flow), []
        crest, foot = {}, {}
        for k, (tops, feet) in enumerate(ropes):
            for own, chain, much in ((crest, tops, 1.0), (foot, feet, 0.1)):
                start = len(points)
                points.extend(chain)
                light.extend([much] * len(chain))
                own.update({start + i: k for i in range(len(chain))})
                lines += [(start + i - n, start + i + 1 - n) for i in range(len(chain) - 1)]
        found = delaunay_2d_cdt([Vector(q[:2]) for q in points[n:]], lines, [list(range(n))], 1, 1e-4)
        names = [n + first[0] for first in found[3]]
        way = np.cross(outline[1] - outline[0], middle - outline[0])
        faces = [t for i in range(n) for a, b in ((i, (i + 1) % n),) for t in ((a, b, b + n), (a, b + n, a + n))]
        faces += [tuple(names[i] for i in (f if way > 0 else f[::-1])) for f in found[2]]
        points = [place(*q) for q in points]
        faces = outward(points, faces, np.array(place(*middle, high * 0.4)))
        # The drop of each rope has points of its own, so its edges stay hard and its dark doesn't run onto the plate.
        p, twins, own = np.array(points), {}, []
        for f in faces:
            drop = {crest[i] for i in f if i in crest} & {foot[i] for i in f if i in foot}
            corners = []
            for i in f:
                if (drop and i in crest) or (not drop and i in foot):
                    if i not in twins:
                        twins[i] = len(points)
                        points.append(points[i])
                        light.append(0.42 if i in crest else 0.7)
                    i = twins[i]
                corners.append(i)
            own.append(tuple(corners))
        q = np.array(points)
        spots = clouds(q[:, 0] * 0.9 + seed, q[:, 1] * 0.9, q[:, 2] * 0.9)
        shades = tone * np.array(light) * (0.72 + 0.5 * spots)
        self.add(self.rock, points, own, [(c, c * 0.93, c * 0.97) for c in np.clip(shades, 0.05, 1)], sector)
        self.found = faces, p[np.array(faces)], [1] * (2 * n) + [2] * len(found[2])

    def ropes(self, edge, high, rough, flow):
        """The crest and the foot of each low rope, from side to side of a slab, as two rows of points."""
        r = self.random
        turn = r.uniform(-0.25, 0.25)
        flow = np.array(flow) / np.linalg.norm(flow)
        flow = np.array((flow[0] * math.cos(turn) - flow[1] * math.sin(turn), flow[0] * math.sin(turn) + flow[1] * math.cos(turn)))
        across = np.array((-flow[1], flow[0]))
        middle = edge.mean(0)
        low, reach = ((edge - middle) @ flow).min(), ((edge - middle) @ flow).max()
        half = abs((edge - middle) @ across).max()
        long = reach - low
        made = []
        for t in (0.27, 0.53, 0.79) if long > 3.1 else (0.36, 0.72) if long > 1.7 else (0.55,):
            start, wave = low + long * (t + r.uniform(-0.035, 0.035)), r.uniform(0, 6)

            def at(s, off, start=start, wave=wave):
                sag = 0.72 * min(1, half / 2.3) * (0.45 - (s / half) ** 2 * 1.5)
                return middle + across * s + flow * (start + sag + 0.13 * math.sin(s * 2.1 + wave) + off)

            runs, run = [], []
            for s in np.linspace(-half, half, 61):
                if self.within(edge, *at(s, 0), 0.16) and self.within(edge, *at(s, -0.28), 0.16):
                    run.append(s)
                elif run:
                    runs.append(run)
                    run = []
            run = max([*runs, run], key=len)
            if len(run) < 2 or run[-1] - run[0] < 0.9:
                continue
            count = min(6, max(2, round((run[-1] - run[0]) / 0.8)))
            tops, feet = [], []
            for k in range(count + 1):
                q = k / count
                s = run[0] + (run[-1] - run[0]) * (q + (r.uniform(-0.1, 0.1) / count if 0 < k < count else 0))
                fade = (0.6 + 0.4 * rough) * (1 - 0.6 * abs(2 * q - 1) ** 2.5) * r.uniform(0.85, 1.15)
                tops.append((*at(s, -0.27), high * 0.93 + 0.24 * fade))
                feet.append((*at(s, 0), high * 0.93 - 0.28 * fade))
            made.append((tops, feet))
        return made

    def cracks(self, sector):
        """The hairline cracks of the slab that was built last."""
        faces, corners, kind = self.found
        if self.fine:
            self.veins(faces, corners, kind, sector)
        else:
            self.low_veins(faces, corners, kind, sector)

    def low_veins(self, faces, p, kind, sector):
        """One jagged crack across a slab, as wide as in the close model. It bends every half stud, also inside a big face."""
        r, sharing = self.random, {}
        for i, f in enumerate(faces):
            for k in range(3):
                sharing.setdefault(frozenset((f[k], f[(k + 1) % 3])), []).append(i)
        starts, best = [i for i in range(len(faces)) if kind[i] > 1], []
        # The longest of a few tries.
        for _ in range(6):
            i, seen, steps = r.choice(starts), set(), []
            first = spot = p[i].mean(0)
            while np.linalg.norm(spot - first) < 2.6:
                seen.add(i)
                ways = []
                for k in range(3):
                    for j in sharing[frozenset((faces[i][k], faces[i][(k + 1) % 3]))]:
                        if j not in seen:
                            t = r.uniform(0.25, 0.75)
                            ways.append((j, p[i][k] * (1 - t) + p[i][(k + 1) % 3] * t))
                if not ways or len(steps) > 8:
                    break
                j, end = max(ways, key=lambda w: np.linalg.norm(w[1] - first))
                steps.append((i, spot, end))
                spot, i = end, j
            if not best or np.linalg.norm(spot - first) > np.linalg.norm(best[-1][2] - best[0][1]):
                best = steps
        heat, wide, turn = r.uniform(0.16, 0.25), 0.075, r.choice((-1, 1))
        for i, spot, end in best:
            out = np.cross(p[i][1] - p[i][0], p[i][2] - p[i][0])
            out /= np.linalg.norm(out) + 1e-9
            side = np.cross(out, end - spot)
            far = np.linalg.norm(side)
            if far < 0.08:
                continue
            side /= far
            bends, way = max(0, round(far / 0.42) - 1), [spot]
            for k in range(bends):
                turn = -turn
                way.append(spot + (end - spot) * (k + 1 + r.uniform(-0.2, 0.2)) / (bends + 1) + side * turn * r.uniform(0.1, 0.2))
            way.append(end)
            strip = [q + side * wide * s + out * 0.05 for q in way for s in (-1, 1)]
            flat = [t for k in range(len(way) - 1) for t in ((2 * k, 2 * k + 1, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 2))]
            facing = np.cross(strip[1] - strip[0], strip[3] - strip[0]) @ out
            flat = flat if facing > 0 else [(a, c, b) for a, b, c in flat]
            self.add(self.fire, [tuple(q) for q in strip], flat, [lava(np.array([heat * r.uniform(0.8, 1.15)]))[0]] * len(strip), sector)
            wide *= 0.94

    def within(self, edge, x, y, room):
        """If a spot lies inside this ring of points, at least `room` from its sides."""
        a, b = edge, np.roll(edge, -1, 0)
        way = (b - a) / np.linalg.norm(b - a, axis=1)[:, None]
        far = way[:, 0] * (y - a[:, 1]) - way[:, 1] * (x - a[:, 0])
        turn = np.sign((edge[:, 0] * b[:, 1] - edge[:, 1] * b[:, 0]).sum())
        return (far * turn).min() > room

    def folds(self, edge, high, rough, flow):
        """The skin that the flow pushed together: three ropes across the lower half of a slab, each lying over the next one."""
        r = self.random
        middle, flow = edge.mean(0), np.array(flow) / np.linalg.norm(flow)
        across = np.array((-flow[1], flow[0]))
        reach = ((edge - middle) @ flow).max()
        # The ropes are arcs around a spot above the slab, so they sag toward the flow and run out at its sides.
        back = 0.9 * abs((edge - middle) @ across).max()
        made = []
        for down in (-0.12, 0.3, 0.7):
            turn, sag = r.uniform(0, 6), back + reach * down
            # The top of the rope, and the hollow right below it.
            for off, up, much in ((-0.14, 0.16, 1.0), (0.2, -0.17, 0.22)):
                count = max(4, round(1.9 * sag / 0.5))
                for i in range(count + 1):
                    a = -1.15 + 2.3 * i / count + r.uniform(-0.04, 0.04)
                    far = sag + off + 0.13 * math.sin(a * 4.3 + turn) + 0.05 * math.sin(a * 11 + turn * 2)
                    x, y = middle + flow * (math.cos(a) * far - back) + across * math.sin(a) * far
                    fade = 1 - 0.75 * abs(a / 1.15) ** 2
                    if self.within(edge, x, y, 0.12):
                        made.append((x, y, high * 0.93 + up * fade * (0.6 + 0.4 * rough), 0.72 + (much - 0.72) * fade))
        x, y = middle - flow * reach * 0.55
        if self.within(edge, x, y, 0.2):
            made.append((x, y, high * 0.96, 0.85))
        return made

    def broken(self, edge, high, rough):
        """A slab whose top layer has broken off along a crooked line, and dents in the rest."""
        r = self.random
        middle, a = edge.mean(0), r.uniform(0, math.tau)
        along, over = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        off = r.uniform(0.1, 0.45) * ((edge - middle) @ over).max()
        made, line, wide = [], [], ((edge - middle) @ along)
        t = wide.min()
        while t < wide.max():
            line.append((t, off + r.uniform(-0.28, 0.28)))
            t += r.uniform(0.5, 0.9)
        for t, y in line:
            for step, up, much in ((0, 0.12, 1.0), (0.17, -0.2, 0.22)):
                q = middle + along * t + over * (y + step)
                if self.within(edge, *q, 0.1):
                    made.append((*q, high * 0.92 + up * rough, much))
        for _ in range(80):
            q = middle + along * r.uniform(wide.min(), wide.max()) + over * r.uniform(-1, 1) * abs((edge - middle) @ over).max()
            lower = (q - middle) @ over > off
            if self.within(edge, *q, 0.3) and all(math.hypot(q[0] - m[0], q[1] - m[1]) > 0.52 for m in made):
                made.append((*q, high * 0.92 + (r.uniform(-0.26, -0.1) if lower else r.uniform(-0.1, 0.18)) * rough, r.uniform(0.4, 0.7) if lower else r.uniform(0.6, 1.0)))
        return made

    def veins(self, faces, corners, kind, sector):
        """Hairline cracks that glow a dull red, for the close model. Each one runs from edge to edge over a few faces of the slab's top."""
        r = self.random
        p = np.array(corners).reshape(-1, 3, 3)
        sharing = {}
        for i, f in enumerate(faces):
            if kind[i] > 0:
                for k in range(3):
                    sharing.setdefault(frozenset((f[k], f[(k + 1) % 3])), []).append((i, k))
        starts = [i for i in range(len(faces)) if kind[i] > 1]
        for _ in range(2):
            i, seen = r.choice(starts), set()
            spot, heat, long = p[i].mean(0), r.uniform(0.14, 0.25), r.uniform(1.4, 3.2)
            first = spot
            for step in range(12):
                seen.add(i)
                ways = []
                for k in range(3):
                    for j, _ in sharing.get(frozenset((faces[i][k], faces[i][(k + 1) % 3])), []):
                        if j not in seen:
                            t = r.uniform(0.25, 0.75)
                            ways.append((j, p[i][k] * (1 - t) + p[i][(k + 1) % 3] * t))
                if not ways or np.linalg.norm(spot - first) > long:
                    break
                # It keeps going away from where it started, so it never curls up.
                j, end = max(ways, key=lambda w: np.linalg.norm(w[1] - first))
                out = np.cross(p[i][1] - p[i][0], p[i][2] - p[i][0])
                out /= np.linalg.norm(out) + 1e-9
                # A bend halfway, so that it looks torn and not drawn with a ruler.
                side = np.cross(out, end - spot)
                far = np.linalg.norm(side)
                if far > 0.05:
                    side /= far
                    bend = (spot + end) / 2 + side * r.uniform(-0.16, 0.16)
                    way = [(spot, 0.05), (bend, 0.075), (end, 0.05)]
                    strip = [q + side * w * (1 - 0.06 * step) * s + out * 0.045 for q, w in way for s in (-1, 1)]
                    flat = [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]
                    facing = np.cross(strip[1] - strip[0], strip[3] - strip[0]) @ out
                    flat = flat if facing > 0 else [(a, c, b) for a, b, c in flat]
                    self.add(self.fire, [tuple(q) for q in strip], flat, [lava(np.array([heat * r.uniform(0.7, 1.15)]))[0]] * len(strip), sector)
                spot, i = end, j


def crust(fine):
    made, r = Crust(fine), random.Random(3)

    def folded(shapes, plates, count):
        """The biggest slab of each plate, for as many plates as get folds."""
        size = [abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(q, q[1:] + q[:1]))) for q in shapes]
        best = {k: max((i for i in range(len(shapes)) if plates[i] == k), key=lambda i: size[i]) for k in set(plates)}
        return set(sorted(best.values(), key=lambda i: -size[i])[:count])

    around = math.tau * 10.4
    seeds = [((i + (j % 2) * 0.5 + r.uniform(-0.22, 0.22)) / 13 * around, -3.6 + 7.4 * (j + 0.5 + r.uniform(-0.2, 0.2)) / 3) for i in range(13) for j in range(3)]
    plates = [int((u / around * SECTORS) % SECTORS) for u, _ in seeds]

    def tread(u, v, h):
        a, far = u / 10.4, LOW + h
        # The shoulders of the tire are lower than its middle.
        far -= max(0, abs(v - 0.1) - 2.8) * 0.15 * h
        return (v, math.cos(a) * far, math.sin(a) * far)

    shapes = cells(seeds, -3.6, 3.8, plates, around)
    folds = folded(shapes, plates, SECTORS)
    for i, shape in enumerate(shapes):
        flow = (1, 0.35 * (-1) ** plates[i]) if i in folds or not fine else None
        made.slab(shape, tread, (HIGH - LOW) + r.uniform(-0.6, 0.35), 1.0, plates[i], flow)
    for side, start, deep in ((1, RIGHT_FACE - 0.05, 1.05), (-1, LEFT_FACE + 0.05, 0.85)):
        around = math.tau * 8.6
        seeds = [((i + r.uniform(-0.2, 0.2)) / 11 * around, r.uniform(7.3, 9.4)) for i in range(11)]
        seeds += [((i + 0.5 + r.uniform(-0.15, 0.15)) / 7 * around, 9.9) for i in range(7)]
        plates = [int(((u / 8.6 + 0.2) / math.tau * SECTORS) % SECTORS) for u, _ in seeds]

        def wall(u, far, h, side=side, start=start):
            a = u / 8.6 + 0.2
            return (start + side * h, math.cos(a) * far, math.sin(a) * far)

        shapes = cells(seeds, HOLE, 10.45, plates, around)
        folds = folded(shapes, plates, 7)
        for i, shape in enumerate(shapes):
            flow = (0.5 * (-1) ** plates[i], 1) if i in folds or not fine else None
            made.slab(shape, wall, deep + r.uniform(-0.25, 0.25), 0.6, plates[i], flow)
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


def drum(fine):
    """The lava under the tread. It only shows between the slabs."""
    sides, points, heat = 84 if fine else 48, [], []
    steps = np.linspace(LEFT_FACE, RIGHT_FACE, 7 if fine else 4)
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


def rock_and_fire(fine):
    """The crust and all of the lava, as (channel, points, triangles, shades, the number of the bone of each point)."""
    made = crust(fine)
    found = [(channel, *part[:3], [s + 2 for s in part[3]]) for channel, part in (("Primary", made.rock), ("Glow", made.fire))]
    under = drum(fine)
    found.append(("Glow", *under, [0] * len(under[0])))
    # The left side is mostly behind the fork, so it gets fewer points.
    for face, deep, bone, seed, rings, sides in ((RIGHT_FACE, 1.5, 1, 0, 13, 84 if fine else 76), (LEFT_FACE, 0.5, 0, 9, 7 if fine else 6, 48 if fine else 40)):
        own = disk(face, deep, rings, sides, 0.45, HOLE + 0.1, 0.42, seed)
        found.append(("Glow", *own, [bone] * len(own[0])))
        # Behind the slabs on the side.
        under = disk(face, 0, 2, 60 if fine else 34, HOLE, LAVA, 0.1, seed + 4)
        last = len(under[0]) - 1
        found.append(("Glow", under[0][:-1], [f for f in under[1] if max(f) < last], under[2][:-1], [0] * last))
    return found


def soften(mesh):
    """Lava that cooled has round folds, and an edge only where it broke."""
    for e in mesh.edges:
        e.use_edge_sharp = False
    mesh.set_sharp_from_angle(angle=math.radians(42))


class Wheel(Moving):
    def finish(self):
        names = ["Root", "Whirl", *(f"Crust{i + 1}" for i in range(SECTORS))]
        for channel, points, faces, shades, bones in rock_and_fire(True):
            n = len(points)
            self.glass.append(object_from(channel, points, faces, np.asarray(bones).reshape(n, 1), np.ones((n, 1)), names, np.asarray(shades)))
        soften(self.glass[0].data)
        objects, removed = super().finish()
        for o in objects:
            if o.name == "Hardware":
                o.name = "Hardware.Fork"
        return objects, removed


def nut(p, channel, place, x, y, z, r, high=0.16):
    """A plain hexagon head."""
    p.turned(channel, place @ Vector((x, y, z)), place @ Vector((x, y, z + high)), [(0, r), (1, r * 0.84)], 6)


def hoop(p, channel, place, steps, sides):
    """The sides of a ring that show, as (radius, height) from its inside over its top to its outside."""
    turns = [(math.cos(math.tau * i / sides), math.sin(math.tau * i / sides)) for i in range(sides)]
    bm = p.mesh[channel]
    rows = [[bm.verts.new(place @ Vector((c * r, s * r, z))) for c, s in turns] for r, z in steps]
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))


def brake(p, place, low, high):
    """A brake disc like that of a motorcycle: a wavy edge, ten slanted slots and ten rivets. Only its outside gets built, because
    the lava is behind it."""
    bm, count = p.mesh["Detail"], 20
    spots = {}

    def at(r, k, z):
        # The outer half is turned on a bit, so the slots are slanted.
        k %= count * 2 if r == 3 else count
        key = (r, k, z)
        if key not in spots:
            a = math.tau * ((k / 2 if r == 3 else k) + (0.55 if r > 1 else 0)) / count
            far = (2.8, 3.02, 3.42, 3.68)[r] + (0.11 if r == 3 and k % 4 in (1, 2) else 0)
            spots[key] = bm.verts.new(place @ Vector((math.cos(a) * far, math.sin(a) * far, z)))
        return spots[key]

    for k in range(count):
        bm.faces.new((at(0, k, high), at(1, k, high), at(1, k + 1, high), at(0, k + 1, high)))
        # The edge has twice as many points, so its waves are round.
        bm.faces.new((at(2, k, high), at(3, 2 * k, high), at(3, 2 * k + 1, high)))
        bm.faces.new((at(2, k, high), at(3, 2 * k + 1, high), at(2, k + 1, high)))
        bm.faces.new((at(2, k + 1, high), at(3, 2 * k + 1, high), at(3, 2 * k + 2, high)))
        for j in (2 * k, 2 * k + 1):
            bm.faces.new((at(3, j, high), at(3, j, low), at(3, j + 1, low), at(3, j + 1, high)))
        if k % 2:
            # A slot: its four walls.
            for a, b in (((1, k), (1, k + 1)), ((1, k + 1), (2, k + 1)), ((2, k + 1), (2, k)), ((2, k), (1, k))):
                bm.faces.new((at(*a, high), at(*b, high), at(*b, low), at(*a, low)))
        else:
            bm.faces.new((at(1, k, high), at(2, k, high), at(2, k + 1, high), at(1, k + 1, high)))
            a = math.tau * (k + 0.78) / count
            nut(p, "Secondary", place, math.cos(a) * 3.22, math.sin(a) * 3.22, high - 0.02, 0.17, 0.14)


def rim(p):
    """The steel around the whirlpool on the right side: a ring, five spokes, a hub and the brake disc behind them."""
    face = on(RIGHT, 0)
    hoop(p, "Secondary", face, [(6.28, 2.9), (6.28, 3.75), (6.6, 3.75), (6.72, 3.63), (6.72, 3.0)], 44)
    hoop(p, "Accent", face, [(6.22, 3.2), (6.22, 3.82), (6.34, 3.82), (6.34, 3.7)], 44)
    hoop(p, "Secondary", on(LEFT, 0), [(6.1, 2.5), (6.1, 3.5), (6.2, 3.6), (6.91, 3.6), (7.05, 3.46), (7.05, 2.8)], 40)
    for i in range(5):
        turn = face @ Matrix.Rotation(math.tau * i / 5 + math.pi / 2, 4, "Z")
        arm = [(2.5, -0.8), (4.6, -0.46), (6.3, -0.72), (6.3, 0.72), (4.6, 0.46), (2.5, 0.8)]
        p.slab("Secondary", turn @ Matrix.Translation((0, 0, 3.55)), arm, 0.78, 0.16, both=True)
        p.slab("Accent", turn @ Matrix.Translation((0, 0, 4.25)), [(3.1, -0.17), (5.3, -0.09), (5.3, 0.09), (3.1, 0.17)], 0.26, 0.07)
        # Heavy lugs that clamp the ring to the rock.
        lug = turn @ Matrix.Rotation(math.tau / 10, 4, "Z")
        p.slab("Secondary", lug @ Matrix.Translation((0, 0, 3.6)), box(5.95, -0.5, 6.85, 0.5), 0.55, 0.14)
        nut(p, "Detail", lug, 6.4, 0, 4.12, 0.3, 0.26)
    # The hub: a collar with a red edge and ten bolts, and in its dish five webs, five wheel nuts and the big nut of the axle.
    hoop(p, "Secondary", face, [(2.12, 3.6), (2.12, 4.42), (2.2, 4.5), (2.85, 4.5), (2.85, 2.6)], 30)
    hoop(p, "Accent", face, [(2.68, 4.46), (2.7, 4.58), (2.84, 4.58), (2.91, 4.51), (2.91, 4.32)], 30)
    for i in range(10):
        a = math.tau * (i + 0.5) / 10
        nut(p, "Detail", face, 2.38 * math.cos(a), 2.38 * math.sin(a), 4.48, 0.16)
    hoop(p, "Secondary", face, [(0.4, 4.4), (1.05, 4.4), (1.15, 4.3), (1.15, 3.72), (2.2, 3.72)], 20)
    for i in range(5):
        turn = face @ Matrix.Rotation(math.tau * i / 5 + math.pi / 2, 4, "Z")
        p.slab("Secondary", turn @ Matrix.Translation((0, 0, 3.6)), [(1.0, -0.22), (2.2, -0.16), (2.2, 0.16), (1.0, 0.22)], 0.6, 0.07)
        a = math.tau * (i + 0.5) / 5 + math.pi / 2
        at = face @ Vector((1.62 * math.cos(a), 1.62 * math.sin(a), 3.7))
        p.turned("Detail", at, at + Vector((0.55, 0, 0)), [(0, 0.38), (0.25, 0.32), (0.27, 0.27), (1, 0.21)], 6)
    hoop(p, "Accent", face, [(0.7, 4.5), (0.92, 4.5), (0.98, 4.44), (0.98, 4.3)], 20)
    p.turned("Detail", face @ Vector((0, 0, 4.4)), face @ Vector((0, 0, 4.92)), [(0, 0.76), (0.6, 0.76), (0.72, 0.6), (0.75, 0.42), (1, 0.36)], 6)
    brake(p, face, 2.95, 3.2)
    # The same disc on the other side, where the fork brakes it, and what carries it.
    side = on(LEFT, 0)
    brake(p, side, 3.2, 3.42)
    hoop(p, "Secondary", side, [(1.0, 3.36), (2.86, 3.36), (2.86, 3.1), (1.7, 2.9), (1.7, 2.3)], 24)


def fork(p):
    """What holds the wheel: an arm on its left side, from the axle up to the mech. It has a window, so the lava shows. It carries the
    caliper of the brake, and its foot is slit and pinched around the axle."""
    side = on(LEFT, 4.08)

    def leg(s, points):
        """An outline on one of the two legs."""
        points = [(x * s, y) for x, y in points]
        return points if s > 0 else points[::-1]

    def along_leg(y, off=0.0):
        """The middle of a leg at this height, and `off` to its outside."""
        return 1.55 + (y - 0.6) * 0.236 + off, y

    with p.on_bone("Root", DARK):
        p.turned("Hardware", side @ Vector((0, 0, -1.4)), side @ Vector((0, 0, 0.8)), [(0, 1.2), (0.55, 1.2), (0.62, 2.0), (0.93, 2.0), (1, 1.86)], 20)
        for s in (-1, 1):
            # Each leg is a beam with a raised rib along both edges and three across.
            p.slab("Hardware", side, leg(s, [(0.9, 0.6), (2.0, 0.1), (4.4, 8.9), (4.9, 11.1), (3.0, 11.1), (2.6, 9.2)]), 0.42, 0.1, both=True)
            p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.32)), leg(s, [(1.74, 0.4), (2.02, 0.3), (4.4, 8.9), (4.85, 10.7), (4.56, 10.7), (4.1, 8.95)]), 0.4, 0.09)
            p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.32)), leg(s, [(0.95, 0.8), (1.24, 0.7), (2.9, 9.15), (3.3, 10.7), (3.0, 10.7), (2.6, 9.2)]), 0.4, 0.09)
            for y in (4.35, 6.35, 8.4):
                x, _ = along_leg(y)
                p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.32)), leg(s, [(x - 0.75, y - 0.02), (x + 0.75, y - 0.36), (x + 0.82, y - 0.08), (x - 0.7, y + 0.26)]), 0.36, 0.07)
        p.slab("Hardware", side, box(-3.0, 8.9, 3.0, 10.0, 0.2), 0.5, 0.12, both=True)
        p.slab("Hardware", side, box(-5.6, 10.5, 5.6, 11.75, 0.35), 0.74, 0.14, both=True)
        # The plate that lies against the mech. The two pads end at the edge of the block.
        top = frame((-4.4, 0, 0), (0, -1, 0), (1, 0, 0))
        top = top if (top.to_3x3() @ Vector((0, 0, 1))).z > 0 else frame((-4.4, 0, 0), (0, 1, 0), (1, 0, 0)) @ Matrix.Rotation(math.pi, 4, "X")
        p.slab("Hardware", top @ Matrix.Translation((0, 0, 11.55)), box(-5.75, -0.58, 5.75, 0.62, 0.2), 0.3, 0.09, both=True)
        p.slab("Hardware", top @ Matrix.Translation((0, 0, 11.8)), box(-3.3, -0.5, 3.3, 0.54, 0.14), 0.2, 0.06)
        # The two ears of the pinch, with the slit between them.
        for s in (-1, 1):
            p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.02)), leg(s, [(0.11, -2.85), (0.5, -2.85), (0.68, -2.6), (0.68, -1.7), (0.11, -1.7)]), 0.66, 0.1, both=True)
        # The hose of the brake, and the two clips that hold it.
        path = [(3.62, 2.2, 0.1), (3.3, 3.2, 0.24), (3.32, 4.4, 0.2), (3.82, 6.4, 0.2), (4.36, 8.4, 0.2), (4.88, 9.7, 0.24), (4.95, 10.7, 0.24)]
        line, rings = _curve([Vector(q) for q in path], 2), []
        for k, q in enumerate(line):
            t = (line[min(k + 1, len(line) - 1)] - line[max(k - 1, 0)]).normalized()
            u = t.cross(Vector((0, 0, 1))).normalized()
            rings.append([q + (u * math.cos(a) + t.cross(u) * math.sin(a)) * 0.17 for a in (math.tau * i / 6 for i in range(6))])
        p.loft("Hardware", side, rings)
        for y in (4.9, 7.5):
            x, _ = along_leg(y, 0.62)
            p.slab("Hardware", side @ Matrix.Translation((x, y, 0.02)) @ Matrix.Rotation(-0.26, 4, "Z"), box(-0.3, -0.2, 0.62, 0.2), 0.46, 0.08)
    with p.on_bone("Root", COVER):
        # Bolted covers on both legs and on the cross beam.
        for s in (-1, 1):
            low, high = along_leg(2.2), along_leg(4.0)
            p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.4)), leg(s, [(low[0] - 0.44, low[1]), (low[0] + 0.44, low[1] - 0.2), (high[0] + 0.44, high[1] - 0.2), (high[0] - 0.44, high[1])]), 0.26, 0.08)
        p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.44)), box(-1.7, 9.08, 1.7, 9.82, 0.16), 0.24, 0.08)
        # What holds the caliper on the leg.
        p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.1)), [(1.5, 1.2), (2.9, 0.5), (3.3, 1.0), (3.1, 2.2), (2.2, 2.5)], 0.5, 0.1)
    with p.on_bone("Root", RED):
        for s in (-1, 1):
            for low, high in ((4.7, 6.0), (6.72, 8.05)):
                a, b = along_leg(low), along_leg(high)
                p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.4)), leg(s, [(a[0] - 0.24, a[1]), (a[0] + 0.24, a[1] - 0.1), (b[0] + 0.24, b[1] - 0.1), (b[0] - 0.24, b[1])]), 0.24, 0.06)
        hoop(p, "Hardware", side, [(1.05, 0.7), (1.05, 0.9), (1.5, 0.9), (1.55, 0.84), (1.55, 0.7)], 24)
        p.slab("Hardware", side @ Matrix.Translation((0, 0, 0.56)), box(-5.2, 10.78, 5.2, 11.42), 0.24, 0.07)
        # The caliper reaches over the edge of the disc: a block on the outside and a bridge.
        rings = []
        for k in range(6):
            a = math.radians(-14 + 9.6 * k)
            end = 0.12 if k in (0, 5) else 0
            shape = [(2.95 + end, 3.62), (2.95 + end, 4.3 - end), (3.15, 4.5 - end), (4.1, 4.5 - end), (4.42 - end, 4.25 - end), (4.42 - end, 3.0), (3.95, 3.0), (3.95, 3.62)]
            rings.append([(math.cos(a) * r, math.sin(a) * r, h) for r, h in shape])
        p.loft("Hardware", on(LEFT, 0), rings)
    with p.on_bone("Root", DARK):
        # Cooling ribs on the caliper: one between its two bolts, from its face over its edge, and four that only cross the edge.
        for a, start in ((8, 3.12), (-9, 4.13), (-0.5, 4.13), (16.5, 4.13), (25, 4.13)):
            shape = [(start, 4.44), (4.06, 4.44), (4.36, 4.2), (4.36, 3.06), (4.58, 3.06), (4.58, 4.32), (4.17, 4.68), (start + 0.1, 4.68)]
            sides = [(math.radians(a) + s * 0.045, s) for s in (-1, 1)]
            p.loft("Hardware", on(LEFT, 0), [[(math.cos(b) * r, math.sin(b) * r, h) for r, h in shape] for b, _ in sides])
    with p.on_bone("Root", STEEL):
        p.turned("Hardware", side @ Vector((0, 0, 0.6)), side @ Vector((0, 0, 0.9)), [(0, 0.8), (0.6, 0.8), (1, 0.55)], 6)
        for x in (-4.4, -1.6, 1.6, 4.4):
            nut(p, "Hardware", side, x, 11.1, 0.78, 0.26, 0.12)
        for a in (-3, 19):
            a = math.radians(a)
            at = on(LEFT, 0) @ Vector((math.cos(a) * 3.66, math.sin(a) * 3.66, 4.44))
            p.turned("Hardware", at, at - Vector((0.24, 0, 0)), [(0, 0.44), (0.55, 0.44), (1, 0.32)], 10)
        for s in (-1, 1):
            for y in (2.42, 3.7):
                x, _ = along_leg(y - 0.1)
                nut(p, "Hardware", side, s * (x - 0.24), y, 0.63, 0.13, 0.12)
                nut(p, "Hardware", side, s * (x + 0.24), y - 0.12, 0.63, 0.13, 0.12)
            nut(p, "Hardware", side, s * 1.35, 9.45, 0.65, 0.18)
            # The four bolts into the mech.
            for x in (3.85, 5.05):
                nut(p, "Hardware", top, s * x, 0, 11.82, 0.36, 0.16)
        for i in range(6):
            a = math.tau * i / 6 + 0.2
            nut(p, "Hardware", side, 1.76 * math.cos(a), 1.76 * math.sin(a), 0.74, 0.13, 0.12)
        p.turned("Hardware", side @ Vector((-1.0, -2.3, 0.36)), side @ Vector((1.0, -2.3, 0.36)), [(0, 0.26), (0.16, 0.26), (0.17, 0.15), (0.83, 0.15), (0.84, 0.26), (1, 0.26)], 6)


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
    """What every mech carries. All of it rolls except the fork, and nothing turns on a wall. The crust and the lava are built again
    with fewer points, because making them coarser crumpled them. The steel is the same."""
    looks = {o.name: (list(o.data.materials), dict(o.items())) for o in objects}
    parts = {"Primary": [], "Glow": []}
    for channel, points, faces, shades, _ in rock_and_fire(False):
        n = len(points)
        parts[channel].append(object_from(channel, points, faces, np.zeros((n, 1), int), np.zeros((n, 1)), ["Root"], np.asarray(shades)))
    for o in objects:
        o.vertex_groups.clear()
    made = lighten(objects, {"Primary": 0, "Glow": 0, "Secondary": 9999, "Accent": 9999, "Detail": 9999, "Hardware.Fork": 9999})
    for o in made:
        if o.name.startswith("Hardware"):
            o.name = "Hardware.Fork"
            del o["scene"]
    soften(parts["Primary"][0].data)
    for channel, group in parts.items():
        with bpy.context.temp_override(active_object=group[0], object=group[0], selected_objects=group, selected_editable_objects=group):
            bpy.ops.object.join()
        o = group[0]
        o.name = f"{channel}.Scene"
        for material in looks[channel][0]:
            o.data.materials.append(material)
        for key, value in {**looks[channel][1], "scene": 1}.items():
            o[key] = value
        made.append(o)
    return made
