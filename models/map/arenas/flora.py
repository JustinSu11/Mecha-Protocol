"""Trees for the arena maps, and what grows on a map without any: crystals and coral. Real geometry only (they ship as Roblox meshes).

How they are built follows the usual stylized low-poly game tree: a tapered trunk with a flared, lobed root, a few big
limbs, and the crown as several noisy clumps of different size with leaf tufts that break the outline, never balls.
Searched 2026-12-24: https://blenderartists.org/t/improving-the-structure-of-my-low-poly-trees/1653723.md (thread on
trunk and crown structure), https://devforum.roblox.com/t/feedback-for-stylised-trees-2/2781952 (Roblox feedback).
The coral on the dried-out sea follows staghorn coral, whose thick branches fork and end in pale tips
(https://www.nationalgeographic.com/animals/invertebrates/facts/staghorn-coral), and the tables of its relatives.

KINDS[kind] = [fn, ...]; fn() -> [(role, bpy mesh)], one mesh per role ("wood", "leaf", "leaf2", "snow"), base at z = 0,
trunk sunk to z = -4, design studs, smooth with sharp creases, at most 1000 triangles together.
COLORS[kind] has a hex color per role; autumn and green also have "leaves": [(leaf, leaf2), ...].
Test picture: python3 flora.py  ->  log/flora.jpg
"""

import math, random
import bpy, bmesh
from mathutils import Vector, Matrix, noise

TAU = math.tau


class Tree:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.geo = {}

    def add(self, role, verts, faces):
        V, F = self.geo.setdefault(role, ([], []))
        n = len(V)
        V.extend(Vector(v) for v in verts)
        F.extend([i + n for i in f] for f in faces)

    def tube(self, path, radii, sides, role="wood", flare=0.0, tip=True, jag=0.0, cap_role=None):
        """A tapered limb along `path`. flare: root lobes on the first two rings. tip: ends in a point, else in a
        broken end with splinters (jag high)."""
        path = [Vector(p) for p in path]
        rings, turn = [], self.r.uniform(0, TAU)
        side = None
        for i, (p, rad) in enumerate(zip(path, radii)):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            if side is None:
                side = d.orthogonal().normalized()
            side = (side - d * side.dot(d)).normalized()
            other = d.cross(side)
            ring = []
            for k in range(sides):
                a = TAU * k / sides + turn + i * 0.12
                m = rad * self.r.uniform(0.86, 1.14)
                if flare and i < 2:
                    m *= 1 + flare * (1.0 if i == 0 else 0.45) * max(0, math.cos(a * 3))
                q = p + (side * math.cos(a) + other * math.sin(a)) * m
                if jag and i == len(path) - 1:
                    q += d * (jag * self.r.uniform(0.1, 1.0) * (1 if k % 2 else 0.15))
                ring.append(q)
            rings.append(ring)
        V = [v for ring in rings for v in ring]
        F = []
        for i in range(len(rings) - 1):
            for k in range(sides):
                a, b = i * sides + k, i * sides + (k + 1) % sides
                F.append([a, b, b + sides, a + sides])
        last = (len(rings) - 1) * sides
        end_d = (path[-1] - path[-2]).normalized()
        if tip:
            V.append(path[-1] + end_d * radii[-1] * 1.6)
            F += [[last + k, last + (k + 1) % sides, len(V) - 1] for k in range(sides)]
            self.add(role, V, F)
        else:
            self.add(role, V, F)
            top = rings[-1] + [path[-1] + end_d * (jag * 0.25)]
            self.add(cap_role or role, top, [[k, (k + 1) % sides, sides] for k in range(sides)])

    def clump(self, role, centre, size, tufts=8):
        """A ragged clump of leaves: a noisy, flat-bottomed lump with pointed tufts around it."""
        c, r = Vector(centre), self.r
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        off = Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))
        rot = Matrix.Rotation(r.uniform(0, TAU), 3, "Z") @ Matrix.Rotation(r.uniform(-0.35, 0.35), 3, "X")
        bm.verts.ensure_lookup_table()
        V = []
        for v in bm.verts:
            u = v.co.normalized()
            m = 1 + 0.75 * noise.noise(u * 1.9 + off) + r.uniform(-0.2, 0.22)
            p = rot @ (u * m)
            p = Vector((p.x * size[0], p.y * size[1], p.z * size[2] * (0.62 if p.z < 0 else 1.0)))
            V.append(c + p)
        F = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
        self.add(role, V, F)
        for f in r.sample(F, tufts):
            a, b, d = (V[i] for i in f)
            mid = (a + b + d) / 3
            n = (b - a).cross(d - a).normalized()
            out = (mid - c).normalized()
            tip = (
                mid
                + (n + out).normalized() * r.uniform(1.9, 3.5)
                + Vector((r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5), r.uniform(-2.2, 0.8)))
            )
            base = [mid + (p - mid) * 0.82 - n * 0.3 for p in (a, b, d)]
            self.add(role, base + [tip], [[0, 1, 3], [1, 2, 3], [2, 0, 3]])

    def meshes(self, round_leaves=False):
        out = []
        for role, (V, F) in self.geo.items():
            me = bpy.data.meshes.new(f"tree_{role}")
            me.from_pydata([tuple(v) for v in V], [], F)
            me.validate()
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(62 if role == "wood" else 180 if round_leaves else 50))
            me.update()
            out.append((role, me))
        return out


def broadleaf(seed, height, lean, spread, limbs, lumps):
    """lumps: (x, y, z, rx, ry, rz, role) in shares of the height."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        fork = Vector((lean * H * 0.5, r.uniform(-0.02, 0.02) * H, H * 0.36))
        top = Vector((lean * H, 0, H * 0.68))
        mid = Vector((lean * H * 0.15, 0.015 * H, H * 0.16))
        t.tube(
            [(0, 0, -4), (0, 0, 2.2), mid, fork, top],
            [H * 0.11, H * 0.082, H * 0.062, H * 0.048, H * 0.022],
            8,
            flare=1.25,
        )
        for x, y, z, start in limbs:
            end = Vector((x, y, z)) * H
            a = Vector((lean * H * 0.5 * start, 0, H * 0.36 * start + H * 0.04))
            elbow = a.lerp(end, 0.55) + Vector((0, 0, -0.04 * H))
            t.tube([a, elbow, end], [H * 0.03, H * 0.021, H * 0.009], 5)
        for x, y, z, rx, ry, rz, role in lumps:
            t.clump(
                role,
                Vector((x, y, z)) * H * 1.0,
                (rx * H * spread * 1.3, ry * H * spread * 1.3, rz * H * 1.35),
                tufts=13,
            )
        return t.meshes()

    return make


# Leaves darker than the top hang low and wide, the light ones lie over them, and sky shows between the limbs.
A = broadleaf(
    3,
    60,
    0.05,
    1.0,
    [(-0.34, 0.05, 0.40, 0.7), (0.36, -0.08, 0.50, 0.9), (0.04, 0.30, 0.56, 1.1), (-0.10, -0.28, 0.44, 0.8)],
    [
        (0.06, 0.02, 0.84, 0.21, 0.17, 0.11, "leaf2"),
        (-0.37, 0.05, 0.42, 0.17, 0.13, 0.08, "leaf"),
        (0.38, -0.08, 0.53, 0.20, 0.15, 0.08, "leaf"),
        (0.02, 0.31, 0.60, 0.17, 0.15, 0.09, "leaf2"),
        (-0.10, -0.30, 0.47, 0.17, 0.14, 0.08, "leaf"),
        (-0.17, 0.02, 0.67, 0.19, 0.16, 0.08, "leaf"),
        (0.20, -0.02, 0.70, 0.13, 0.12, 0.07, "leaf2"),
    ],
)
B = broadleaf(
    11,
    74,
    -0.12,
    0.86,
    [(-0.34, -0.08, 0.50, 0.85), (0.20, 0.10, 0.44, 0.7), (-0.06, 0.24, 0.62, 1.1), (0.10, -0.20, 0.60, 1.0)],
    [
        (-0.15, 0.0, 0.92, 0.12, 0.11, 0.12, "leaf2"),
        (-0.36, -0.08, 0.53, 0.19, 0.14, 0.08, "leaf"),
        (0.22, 0.10, 0.46, 0.17, 0.14, 0.08, "leaf"),
        (-0.17, 0.04, 0.74, 0.19, 0.17, 0.10, "leaf2"),
        (0.10, -0.22, 0.63, 0.16, 0.14, 0.08, "leaf"),
        (-0.06, 0.26, 0.64, 0.16, 0.14, 0.08, "leaf"),
    ],
)
C = broadleaf(
    27,
    44,
    0.16,
    1.2,
    [(-0.40, 0, 0.46, 0.8), (0.46, 0.04, 0.62, 1.0), (0.10, -0.32, 0.56, 0.95), (0.06, 0.30, 0.50, 0.9)],
    [
        (0.16, 0.0, 0.88, 0.26, 0.20, 0.10, "leaf2"),
        (-0.42, 0, 0.50, 0.20, 0.16, 0.09, "leaf"),
        (0.48, 0.04, 0.68, 0.19, 0.16, 0.08, "leaf"),
        (0.10, -0.34, 0.60, 0.18, 0.15, 0.08, "leaf"),
        (0.05, 0.32, 0.54, 0.18, 0.15, 0.08, "leaf"),
        (-0.14, 0.02, 0.74, 0.20, 0.17, 0.09, "leaf2"),
    ],
)


def bough(t, root, way, long, wide, droop, snowy):
    """One heavy branch of a fir: ragged needles, green on top and dark below, with the snow that lies on it."""
    r = t.r
    out, side = Vector((math.cos(way), math.sin(way), 0)), Vector((-math.sin(way), math.cos(way), 0))

    def at(u, v):
        return root + out * (long * u) + side * (wide * v) + Vector((0, 0, -droop * u * u - abs(v) * wide * 0.25))

    ragged = [(0.3, 0.5), (0.36, 0.3), (0.56, 1.0), (0.62, 0.52), (0.8, 0.72), (0.84, 0.3)]
    ring = [root]
    ring += [at(u + r.uniform(-0.04, 0.04), -v * r.uniform(0.75, 1.2)) for u, v in ragged]
    ring += [at(1.0, 0) + Vector((0, 0, long * 0.07))]  # the tip turns up
    ring += [at(u + r.uniform(-0.04, 0.04), v * r.uniform(0.75, 1.2)) for u, v in ragged[::-1]]
    top, under = at(0.45, 0) + Vector((0, 0, wide * 0.34)), at(0.45, 0) - Vector((0, 0, wide * 0.5))
    m = len(ring)
    t.add("leaf", [top, *ring], [[0, 1 + k, 1 + (k + 1) % m] for k in range(m)])
    t.add("leaf2", [under, *ring], [[0, 1 + (k + 1) % m, 1 + k] for k in range(m)])
    if snowy:
        lift, reach = Vector((0, 0, wide * 0.16)), r.uniform(0.62, 0.86)
        lips = [top.lerp(p, reach if k % 3 else reach * 0.7) + lift for k, p in enumerate(ring)]
        foot = [p - lift * 1.9 for p in lips]
        faces = [[0, 1 + k, 1 + (k + 1) % m] for k in range(m)]
        faces += [[1 + k, 1 + m + k, 1 + m + (k + 1) % m, 1 + (k + 1) % m] for k in range(m)]
        t.add("snow", [top + lift * 1.7, *lips, *foot], faces)


def frond(t, root, way, long, wide, droop, snowy):
    """One hanging frond of a fir: a ragged blade with a ridge along it, green on top, blue-green below, and the snow on it."""
    r = t.r
    out, side = Vector((math.cos(way), math.sin(way), 0)), Vector((-math.sin(way), math.cos(way), 0))

    def at(u, v):
        return root + out * (long * u) + side * (wide * v) + Vector((0, 0, -droop * u * u - abs(v) * wide * 0.45))

    ragged = [(0.24, 0.75), (0.36, 0.36), (0.6, 1.0), (0.68, 0.34)]
    ring = [root]
    ring += [at(u + r.uniform(-0.05, 0.05), -v * r.uniform(0.7, 1.25)) for u, v in ragged]
    ring += [at(r.uniform(0.92, 1.1), r.uniform(-0.15, 0.15))]
    ring += [at(u + r.uniform(-0.05, 0.05), v * r.uniform(0.7, 1.25)) for u, v in ragged[::-1]]
    m = len(ring)
    top, under = at(0.42, 0) + Vector((0, 0, wide * 0.4)), at(0.42, 0) - Vector((0, 0, wide * 0.3))
    t.add("leaf", [top, *ring], [[0, 1 + k, 1 + (k + 1) % m] for k in range(m)])
    t.add("leaf2", [under, *ring], [[0, 1 + (k + 1) % m, 1 + k] for k in range(m)])
    if snowy:
        lift, reach = Vector((0, 0, wide * 0.2)), r.uniform(0.7, 0.94)
        lips = [top.lerp(p, reach if k % 2 else reach * 0.75) + lift for k, p in enumerate(ring)]
        t.add("snow", [top + lift * 2.4, *lips], [[0, 1 + k, 1 + (k + 1) % m] for k in range(m)])


def pine(seed, height, width, tiers, lean, bare=0.0):
    """A fir of the far north, as heavy and uneven as the old spruces under snow in Finnish Lapland (Riisitunturi): many whorls of
    hanging fronds of unlike lengths, some missing. `bare` is the share of the fronds that broke off on one side."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        t.tube(
            [(0, 0, -6), (0, 0, 3), (lean * H * 0.2, 0, H * 0.3), (lean * H, 0, H * 0.9)],
            [H * 0.062, H * 0.044, H * 0.032, H * 0.008],
            9,
            flare=0.9,
        )
        for i in range(tiers):
            f = i / (tiers - 1)
            z = H * (0.17 + 0.73 * f)
            R = H * width * (1 - 0.8 * f) * r.uniform(0.85, 1.15)
            count, turned = max(6, round(10 - 4 * f)), i * 2.4 + r.uniform(-0.3, 0.3)
            for k in range(count):
                way = turned + TAU * k / count + r.uniform(-0.22, 0.22)
                if math.cos(way - 1.3) > 0.2 and r.random() < bare:
                    continue
                root = Vector((lean * H * z / H, 0, z + r.uniform(-0.02, 0.02) * H))
                long = R * r.uniform(0.7, 1.2)
                wide = long * r.uniform(1.6, 2.1) / count + H * 0.008
                frond(t, root, way, long, wide, long * r.uniform(0.25, 0.55), r.random() < 0.85)
        # the tip: a few short fronds stand up
        for k in range(5):
            root = Vector((lean * H * 0.93, 0, H * 0.93))
            frond(t, root, k * TAU / 5 + seed, H * 0.06, H * 0.02, H * 0.035, k % 2 == 0)
        t.tube([(lean * H * 0.9, 0, H * 0.88), (lean * H, 0, H * 1.03)], [H * 0.026, H * 0.003], 6, role="leaf")
        return t.meshes()

    return make


def dead(seed, height, form, socks=False):
    """A dead tree with real branches: tall with a broken crown (0), three trunks from one foot (1), snapped off (2) or fallen, with its
    stump beside it (3). socks: a pale crust of minerals around its foot."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        steps, sides, share = (6, 4, 3, 2), (10, 7, 5, 3), (0.0, 0.62, 0.56, 0.5)

        def grow(start, way, long, wide, level, boughs, snapped=False, lift=0.35, crust=0.0):
            """One crooked limb, and thinner ones that leave it: the farther out, the steeper and the shorter."""
            points, radii, way = [Vector(start)], [wide], Vector(way).normalized()
            count = steps[level]
            for n in range(1, count + 1):
                bend = 0.1 if level == 0 and n < 3 else 0.3
                way = (way + Vector((r.uniform(-bend, bend), r.uniform(-bend, bend), lift * 0.35))).normalized()
                points.append(points[-1] + way * long / count)
                radii.append(wide * (1 - (0.5 if snapped else 0.72) * n / count))
            t.tube(
                points,
                radii,
                sides[level],
                tip=not snapped,
                jag=wide * 0.9 if snapped else 0,
                cap_role="leaf2",
                flare=0.5 if level == 0 else 0,
            )
            if crust and socks:  # the crust follows the trunk and ends in a ragged edge
                up = [points[0], points[0].lerp(points[1], 0.45), points[1], points[1].lerp(points[2], crust)]
                t.tube(
                    up,
                    [wide * w for w in (1.75, 1.45, 1.17, 1.02)],
                    11,
                    role="leaf2",
                    flare=0.5,
                    tip=False,
                    jag=wide * 1.5,
                )
            if level == 3:
                return
            turn = r.uniform(0, 6.28)
            for n in range(boughs):
                at = 0.42 + 0.5 * (n + 0.5) / boughs
                spot = at * count
                base = points[int(spot)].lerp(points[int(spot) + 1], spot % 1)
                along = (points[int(spot) + 1] - points[int(spot)]).normalized()
                a = turn + n * 2.4
                out = along.orthogonal().normalized()
                out = (Matrix.Rotation(a, 3, along) @ out + along * r.uniform(0.35, 0.8)).normalized()
                thick = radii[int(spot)] * share[level + 1] * r.uniform(0.85, 1.15)
                grow(
                    base,
                    out,
                    long * r.uniform(0.42, 0.62) * (1.1 - 0.35 * at),
                    thick,
                    level + 1,
                    (3, 2, 0)[level],
                    r.random() < 0.3,
                )

        if form == 0:  # tall, its crown broken
            grow((0, 0, -4), (0.05, 0, 1), H * 0.92, H * 0.075, 0, 6, True, crust=0.2)
        elif form == 1:  # low and wide: three trunks from one foot
            for k in range(3):
                grow(
                    (0, 0, -4),
                    (math.cos(k * 2.1 + 0.4) * 0.55, math.sin(k * 2.1 + 0.4) * 0.55, 1),
                    H * r.uniform(0.6, 0.8),
                    H * 0.055,
                    0,
                    3,
                    k == 1,
                    crust=0.1,
                )
        elif form == 2:  # snapped off, with the boughs that are left
            grow((0, 0, -4), (-0.04, 0.03, 1), H * 0.55, H * 0.1, 0, 3, True, crust=0.6)
        else:  # fallen, held up by its boughs, and its stump beside it
            grow((-0.5 * H, 0, 0.09 * H), (1, 0.05, 0.02), H, H * 0.085, 0, 5, True, 0.0)
            t.tube(
                [(-0.47 * H, 0, 0.09 * H), (-0.54 * H, 0, 0.09 * H)],
                [H * 0.1, H * 0.09],
                10,
                tip=False,
                jag=H * 0.07,
                cap_role="leaf2",
            )
            t.tube(
                [(-0.72 * H, 0.08 * H, -4), (-0.72 * H, 0.08 * H, 1), (-0.72 * H, 0.08 * H, 0.17 * H)],
                [H * 0.17, H * 0.12, H * 0.09],
                10,
                flare=0.6,
                tip=False,
                jag=H * 0.08,
                cap_role="leaf2",
            )
        return t.meshes()

    return make


def crystals(seed, height, count, spread=1.0, lean_by=1.0, arc=TAU):
    """A cluster like the ones at the foot of The Crevasse's landmark: one thick crystal, the others lean away from it, by
    `lean_by` and as far out as `spread`, all around or within `arc` of one side. Loose splinters lie around it. Each is a shade deeper at its foot, has thin pale edges, some are snapped off
    and jagged rock that they split stands around them."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        t.clump("wood", (0, 0, -H * 0.07), (H * 0.36, H * 0.32, H * 0.13), tufts=0)
        for i in range(count):
            around = arc * i / (count - 1) + r.uniform(-0.3, 0.3)
            out = Vector((math.cos(around), math.sin(around), 0))
            lean = math.radians(r.uniform(2, 8) if i == 0 else min(42, r.uniform(20, 38) * lean_by))
            way = (out * math.sin(lean) + Vector((0, 0, math.cos(lean)))).normalized()
            long = H * (1.0 if i == 0 else r.uniform(0.46, 0.76))
            thick = long * r.uniform(0.13, 0.17)
            foot = out * (0 if i == 0 else H * r.uniform(0.18, 0.3) * spread) - way * H * 0.16
            u = way.orthogonal().normalized()
            u = (
                Matrix.Rotation(math.atan2(out.dot(way.cross(u)), out.dot(u)), 3, way) @ u
            )  # its first side looks outward
            v = way.cross(u)
            ring = [
                u * math.cos(TAU * k / 6 - TAU / 12) * thick * 1.15
                + v * math.sin(TAU * k / 6 - TAU / 12) * thick * 0.85
                for k in range(6)
            ]
            # Tints in soft steps from a dark foot to a pale tip, a slanted shoulder, and a blade on top.
            slant = r.uniform(-0.05, 0.05)
            steps = ((0, 0.92), (0.2, 0.98), (0.36, 1.04), (0.5, 1.06), (0.52, 0.9), (0.66, 0.87))
            rows = [[foot + p * wide + way * long * up for p in ring] for up, wide in steps]
            rows.append([foot + p * 0.82 + way * long * (0.82 + slant * p.dot(u) / thick) for p in ring])
            broken = i % 3 == 2
            if broken:  # snapped off in jagged steps
                rows.append(
                    [foot + p * 0.5 + way * long * (0.86 + (0.1 if k % 2 else -0.02)) for k, p in enumerate(ring)]
                )
                middle = sum(rows[-1], Vector()) / 6 - way * long * 0.02
                for k in range(6):
                    t.add("tip", [rows[-1][k], rows[-1][(k + 1) % 6], middle], [[0, 1, 2]])
            else:
                rows.append([foot + u * p.dot(u) * 0.3 + way * long * (1 + slant * p.dot(u) / thick) for p in ring])
                t.add("tip", rows[-1], [[0, k, k + 1] for k in range(1, 5)])
            # The two lowest rows stand in the collar of rock and share its color: a model of this size has 4 meshes at most.
            tones = ("wood", "wood", "leaf2", "leaf", "tip")
            for j in range(len(rows) - 1):
                tone = (0, 1, 2, 2, 2, 3, 3)[j]
                for k in range(6):
                    a, b = k, (k + 1) % 6
                    quad = [rows[j][a], rows[j][b], rows[j + 1][b], rows[j + 1][a]]
                    # Every other face is a tint lighter.
                    t.add(tones[min(4, tone + k % 2)], quad, [[0, 1, 2], [0, 2, 3]])
                    if j != 3:  # a thin bright cut along the edge, a little outside it
                        out_ = ((quad[0] + quad[3]) / 2 - foot - way * long * 0.5).normalized() * thick * 0.02
                        p, q, s, w = quad
                        t.add(
                            tones[min(4, tone + 2)],
                            [x + out_ for x in (p, p.lerp(q, 0.09), w.lerp(s, 0.09), w)],
                            [[0, 1, 2], [0, 2, 3]],
                        )
            for up in (0.28, 0.44):  # growth lines: thin steps that stand out of the faces
                for k in range(0, 6, 2):
                    p, q = ring[(k + i) % 6] * 1.09, ring[(k + i + 1) % 6] * 1.09
                    low = [foot + p + way * long * up, foot + q + way * long * (up + 0.01)]
                    high = [foot + q * 0.93 + way * long * (up + 0.03), foot + p * 0.93 + way * long * (up + 0.02)]
                    t.add("leaf", low + high, [[0, 1, 2], [0, 2, 3]])
        for i in range(17):  # the collar of broken rock, sunk deep so that no edge of it hangs over a slope
            around = TAU * i / 17 + r.uniform(-0.25, 0.25)
            out = Vector((math.cos(around), math.sin(around), 0))
            side = Vector((-out.y, out.x, 0))
            middle = out * H * r.uniform(0.2, 0.36) * spread
            wide = H * r.uniform(0.09, 0.16)
            tip = middle + out * wide * r.uniform(0.2, 1.0) + Vector((0, 0, H * r.uniform(0.11, 0.27)))
            low = [middle + side * wide, middle + out * wide, middle - side * wide, middle - out * wide]
            low = [p - Vector((0, 0, H * 0.16)) for p in low]
            # a broken block: its top is a tilted face with corners of their own height, never a point
            top = [tip.lerp(p, r.uniform(0.3, 0.6)) + Vector((0, 0, H * r.uniform(-0.01, 0.05))) for p in low]
            sides = [[k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4] for k in range(4)]
            t.add("wood", low + top, sides + [[4, 5, 6], [4, 6, 7]])
        for i in range(14):  # loose splinters that broke off and lie around it
            around = r.uniform(0, TAU)
            middle = Vector((math.cos(around), math.sin(around), 0)) * H * r.uniform(0.38, 0.8) * max(1, spread * 0.7)
            turned = r.uniform(0, TAU)
            way = Vector((math.cos(turned), math.sin(turned), r.uniform(0.05, 0.35))).normalized()
            long, thick = H * r.uniform(0.1, 0.24), H * r.uniform(0.022, 0.045)
            u = way.orthogonal().normalized()
            ring = [
                middle + (u * math.cos(TAU * k / 4) + way.cross(u) * math.sin(TAU * k / 4)) * thick for k in range(4)
            ]
            ends = [middle - way * long * 0.4, middle + way * long * 0.6]
            faces = [[k, (k + 1) % 4, 5] for k in range(4)] + [[(k + 1) % 4, k, 4] for k in range(4)]
            t.add("leaf" if i % 3 else "leaf2", ring + ends, faces)
        return t.meshes()

    return make


def rubble(t, H):
    """Broken pieces of coral at the foot of a living one: a few short lengths of branch that lie in the sand."""
    r = t.r
    for i in range(4):
        a = TAU * i / 4 + r.uniform(-0.5, 0.5)
        foot = Vector((math.cos(a), math.sin(a), 0)) * H * r.uniform(0.34, 0.52) + Vector((0, 0, H * 0.015))
        turned = r.uniform(0, TAU)
        way = Vector((math.cos(turned), math.sin(turned), r.uniform(-0.05, 0.2))).normalized()
        long, thick = H * r.uniform(0.12, 0.2), H * r.uniform(0.04, 0.055)
        t.tube([foot, foot + way * long * 0.5, foot + way * long], [thick, thick * 0.95, thick * 0.7], 6, role=("leaf", "leaf2")[i % 2])


# Where along a branch, from its foot to its tip, the color changes: only the last 12% are pale.
BANDS = ((0.3, "leaf2"), (0.64, "leaf"), (0.88, "wood"), (2.0, "leaf3"))


def band(share):
    return next(role for upto, role in BANDS if share < upto)


def coral_limb(t, path, radii, shares, sides=7, end=True):
    """One thick branch of coral. `shares` says for each of its points how far it is from the foot to the tip, which gives its
    color. With `end` it closes in a round, knobbly tip."""
    points, wide, along = [path[0]], [radii[0]], [shares[0]]
    for k in range(len(path) - 1):
        cuts = {0.5, 1.0}
        for edge, _ in BANDS[:-1]:  # the color changes at the same share on every branch
            if shares[k] < edge < shares[k + 1]:
                cuts.add((edge - shares[k]) / (shares[k + 1] - shares[k]))
        for c in sorted(cuts):
            points.append(path[k].lerp(path[k + 1], c))
            wide.append(radii[k] + (radii[k + 1] - radii[k]) * c)
            along.append(shares[k] + (shares[k + 1] - shares[k]) * c)
    start = 0
    for i in range(1, len(points)):
        last = i == len(points) - 1
        role = band((along[i - 1] + along[i]) / 2)
        if last or band((along[i] + along[i + 1]) / 2) != role:
            run, rad = points[start : i + 1], wide[start : i + 1]
            if last and end:  # a round end, a little swollen
                way = (points[-1] - points[-2]).normalized()
                run = [*run, run[-1] + way * rad[-1] * 0.55, run[-1] + way * rad[-1] * 0.92]
                rad = [*rad[:-1], rad[-1] * 1.04, rad[-1] * 0.84, rad[-1] * 0.45]
            t.tube(run, rad, sides, role=role, tip=False)
            start = i


def antler(t, H, start, way, long, thick, share, left):
    """A branch of staghorn coral: thick, bent upward, with stubby knobs, and forked `left` more times."""
    r = t.r
    bend = Vector((r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25), 0.55))
    elbow = start + way * long * 0.5
    up = (way + bend).normalized()
    end = elbow + up * long * 0.55
    step = (1.0 - share) / (left + 1)
    thin = thick * (0.78 if left else 0.8)
    coral_limb(t, [start, elbow, end], [thick, thick * 0.88, thin], [share, share + step / 2, share + step], end=not left)
    side = Matrix.Rotation(r.uniform(0, TAU), 3, up) @ up.orthogonal().normalized()
    for k, at in enumerate((elbow, elbow.lerp(end, 0.55))):  # knobs
        out = (side * (1 if k else -1) + Vector((0, 0, 0.7))).normalized()
        size = thick * r.uniform(0.36, 0.48)
        here = share + step * (0.5 + 0.28 * k)
        coral_limb(t, [at + out * thick * 0.4, at + out * (thick + size * 1.1)], [size, size * 0.85], [here, here + 0.06], sides=5)
    if not left:
        return
    for s in (-1, 1):
        next_way = (up * 0.75 + side * s * r.uniform(0.6, 0.85)).normalized()
        antler(t, H, end, next_way, long * r.uniform(0.66, 0.82), thin, share + step, left - 1)


def staghorn(seed, height, stems, lean=0.0):
    """A thicket of staghorn coral: thick branches from one broad foot that fork and end in round tips."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        rubble(t, H)
        coral_limb(t, [Vector((0, 0, -H * 0.1)), Vector((0, 0, H * 0.09))], [H * 0.2, H * 0.14], [0.0, 0.1], sides=9, end=False)
        for i in range(stems):
            around = TAU * i / stems + r.uniform(-0.3, 0.3)
            out = r.uniform(0.55, 1.0)
            way = Vector((math.cos(around) * out + lean, math.sin(around) * out, r.uniform(0.65, 1.15))).normalized()
            foot = Vector((math.cos(around) * H * 0.07, math.sin(around) * H * 0.07, H * 0.03))
            antler(t, H, foot, way, H * r.uniform(0.44, 0.56), H * 0.09, 0.08, 1)
        return t.meshes()

    return make


def fan(seed, height, stems):
    """A sea fan: one thick wavy sheet with a scalloped rim on a short foot, and ribs that stand out of both its sides."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        rubble(t, H)
        neck = Vector((0, 0, H * 0.12))
        coral_limb(t, [Vector((0, 0, -H * 0.1)), neck], [H * 0.16, H * 0.11], [0.0, 0.2], sides=9, end=False)
        across, up = 6 * stems + 1, 8
        reach = [H * 0.86 * (1 - 0.12 * abs(2 * i / (across - 1) - 1) ** 2) * (1.0 if i % 3 else 0.9) * r.uniform(0.9, 1.08) for i in range(across)]

        def at(i, k, out):
            a = -1.25 + 2.5 * i / (across - 1)
            far = reach[i] * k / up
            x, z = math.sin(a) * far, neck.z + math.cos(a) * far
            wave = H * 0.07 * math.sin(x / H * 6.0) * k / up
            thick = H * 0.04 * (1 - 0.45 * k / up)
            return Vector((x, wave + out * thick, z))

        for k in range(up):
            role = band((k + 0.5) / up)
            verts = [at(i, j, side) for side in (-1, 1) for j in (k, k + 1) for i in range(across)]
            n, faces = across, []
            for i in range(across - 1):
                faces.append([i, i + 1, n + i + 1, n + i])
                faces.append([2 * n + i + 1, 2 * n + i, 3 * n + i, 3 * n + i + 1])
                if k == up - 1:
                    faces.append([n + i, n + i + 1, 3 * n + i + 1, 3 * n + i])
            faces += [[0, n, 3 * n, 2 * n], [n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1]]
            t.add(role, verts, faces)
        for i in range(2, across - 1, 4):
            for side in (-1, 1):
                path = [at(i, k, side * 1.0) for k in (0, 2, 4, 6, 8)]
                coral_limb(t, path, [H * (0.05 - 0.005 * k) for k in range(5)], [0.1, 0.33, 0.55, 0.77, 0.98], sides=5)
        return t.meshes()

    return make


def split_clump(t, centre, size, tufts):
    """A cluster of leaves with a dark underside: the same ragged lump as Tree.clump, but what looks down is in the dark
    color ("leaf") and what looks up in the light one ("leaf2")."""
    whole = Tree(t.r.randrange(10**6))
    whole.clump("all", centre, size, tufts=tufts)
    verts, faces = whole.geo["all"]
    dark, light = [], []
    for face in faces:
        a, b, c = (verts[i] for i in face[:3])
        (light if (b - a).cross(c - a).normalized().z > -0.05 else dark).append(face)
    for role, part in (("leaf", dark), ("leaf2", light)):
        used = sorted({i for face in part for i in face})
        number = {old: new for new, old in enumerate(used)}
        t.add(role, [verts[i] for i in used], [[number[i] for i in face] for face in part])


def oak(seed, height, spread):
    """A broad oak: a short thick trunk that forks into heavy limbs, and a wide round crown of many clusters of leaves."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        fork = Vector((0, 0, H * 0.3))
        t.tube(
            [(0, 0, -4), (0, 0, 2.2), (H * 0.02, 0, H * 0.17), fork],
            [H * 0.1, H * 0.08, H * 0.058, H * 0.05],
            8,
            flare=1.1,
        )
        clusters = [(0.0, 0.0, 0.84, 0.2)]
        clusters += [
            (math.cos(k * TAU / 4) * 0.34 * spread, math.sin(k * TAU / 4) * 0.34 * spread, 0.55 + 0.05 * (k % 2), 0.2)
            for k in range(4)
        ]
        clusters += [
            (math.cos(k * TAU / 3 + 0.8) * 0.2 * spread, math.sin(k * TAU / 3 + 0.8) * 0.2 * spread, 0.7, 0.21)
            for k in range(3)
        ]
        for x, y, z, wide in clusters:
            end = Vector((x, y, z)) * H
            if x or y:
                elbow = fork.lerp(end, 0.55) + Vector((0, 0, -0.03 * H))
                t.tube([fork, elbow, end], [H * 0.036, H * 0.024, H * 0.008], 4)
            wide *= r.uniform(0.85, 1.15)
            split_clump(t, end, (wide * H, wide * H, wide * H * 0.58), 6)
        return t.meshes()

    return make


def puff(t, role, centre, size, detail=2):
    """A round lumpy bunch of leaves of one green, so it stays smooth all over."""
    c, r = Vector(centre), t.r
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1.0)
    bm.verts.ensure_lookup_table()
    off = Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))
    V = []
    for v in bm.verts:
        u = v.co.normalized()
        m = 1 + 0.6 * noise.noise(u * 2.3 + off) + r.uniform(-0.07, 0.09)
        V.append(c + Vector((u.x * size[0], u.y * size[1], u.z * size[2] * (0.65 if u.z < 0 else 1.0))) * m)
    F = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    t.add(role, V, F)


def meadow_tree(seed, height, wide, lift, bunches):
    """A round leafy tree of the chalk hills: a forked trunk and a full, broken crown of bunches, with small sprigs that stick
    out of its outline. `wide` and `lift` are its half width and the height of the middle of its crown, in shares of the height."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        fork = Vector((r.uniform(-0.03, 0.03) * H, 0, H * (lift - 0.28)))
        t.tube(
            [(0, 0, -4), (0, 0, 2.2), (H * 0.02, H * 0.01, H * 0.14), fork],
            [H * 0.075, H * 0.056, H * 0.046, H * 0.04],
            7,
            flare=0.8,
        )
        middle = Vector((0, 0, H * lift))
        ends = [middle + Vector((0, 0, H * 0.17))]
        for k in range(bunches):
            a = k * 2.4 + r.uniform(-0.4, 0.4)
            far = wide * H * r.uniform(0.55, 0.95)
            ends.append(middle + Vector((math.cos(a) * far, math.sin(a) * far, H * r.uniform(-0.16, 0.14))))
        for number, end in enumerate(ends):
            if number % 2:
                elbow = fork.lerp(end, 0.55) + Vector((0, 0, -0.03 * H))
                t.tube([fork, elbow, end], [H * 0.03, H * 0.019, H * 0.006], 4)
            size = H * wide * r.uniform(0.4, 0.62)
            # Dark bunches hang low and fresh ones catch the light on top.
            high = (end.z - middle.z) / H
            role = "leaf" if high < -0.05 else "leaf3" if high > 0.06 else "leaf2"
            puff(t, role, end, (size, size, size * 0.8), 3)
            for _ in range(4):  # smaller bunches that break the outline
                out = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.6, 1))).normalized()
                small = size * r.uniform(0.3, 0.48)
                puff(t, role, end + out * size * 0.98, (small, small, small * 0.8), 1)
        return t.meshes(round_leaves=True)

    return make


def blown(make, much):
    """The tree that `make` makes, bent over by the wind of a ridge: the higher, the further it leans, and its crown is drawn out
    that way."""

    def bent():
        out = make()
        high = max(v.co.z for _, mesh in out for v in mesh.vertices)
        for _, mesh in out:
            for v in mesh.vertices:
                up = max(0.0, v.co.z) / high
                v.co.x += much * high * up**2 + max(0.0, v.co.x) * up * 0.35
                v.co.z *= 1 - 0.16 * up
            mesh.update()
        return out

    return bent


def poplar(seed, height):
    """A slim poplar, a column of upright clusters on a straight trunk."""

    def make():
        t = Tree(seed)
        r, H = t.r, height
        t.tube(
            [(0, 0, -4), (0, 0, 2.2), (0, 0, H * 0.45), (0, 0, H * 0.9)],
            [H * 0.045, H * 0.033, H * 0.022, H * 0.006],
            7,
            flare=0.7,
        )
        for k, wide in enumerate((0.1, 0.135, 0.14, 0.125, 0.1, 0.07)):
            a = k * 2.4
            centre = Vector((math.cos(a) * 0.03, math.sin(a) * 0.03, 0.27 + 0.135 * k)) * H
            wide *= r.uniform(0.9, 1.1)
            split_clump(t, centre, (wide * H, wide * H, H * 0.11), 12)
        return t.meshes()

    return make


def brain(seed, radius):
    """A brain coral: a low smooth dome with thick ridges that wind over it, and darker grooves between them."""

    def make():
        t = Tree(seed)
        r, R = t.r, radius
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.3], context="VERTS")
        off = Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))

        def on(u, out=0.0):
            """A point of the dome in the direction u, `out` radii above it."""
            u = u.normalized()
            m = R * (1 + 0.16 * noise.noise(u * 1.3 - off) + out)
            return Vector((u.x * m, u.y * m, max(u.z, -0.3) * m * 0.72 + R * 0.1))

        points = [on(v.co) for v in bm.verts]
        faces = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
        t.add("leaf2", points, faces)
        for i in range(20):
            # start points spread evenly, then each ridge meanders on its way
            high = 1 - 1.05 * (i + 0.5) / 24
            a = i * 2.4
            u = Vector((math.cos(a) * math.sqrt(1 - high * high), math.sin(a) * math.sqrt(1 - high * high), high))
            way = u.orthogonal().normalized()
            way.rotate(Matrix.Rotation(r.uniform(0, TAU), 3, u))
            path = []
            for k in range(9):
                path.append(on(u, 0.015))
                way.rotate(Matrix.Rotation(math.sin(k * 1.9 + i) * 0.9 + r.uniform(-0.25, 0.25), 3, u))
                u = (u + way * 0.13).normalized()
                way = (way - u * way.dot(u)).normalized()
                if u.z < -0.1:
                    break
            if len(path) > 2:
                wide = [R * 0.12 * (0.45 if k in (0, len(path) - 1) else 1) for k in range(len(path))]
                top = sum(p.z for p in path) / len(path) / (R * 0.82)
                t.tube(path, wide, 6, role="leaf3" if top > 0.9 else "wood" if top > 0.52 else "leaf")
        return t.meshes(round_leaves=True)

    return make


def ribs(seed, high):
    """The ribs of a ship that the sea left: a keel half under the sand with curved frames on both sides, most of them broken.
    `high` is the tallest one in studs of the plan."""

    def make():
        t = Tree(seed)
        r, H = t.r, high
        long = H * 3.4
        t.tube(
            [
                (-long / 2, 0, -H * 0.1),
                (-long / 6, H * 0.04, H * 0.07),
                (long / 5, -H * 0.03, H * 0.05),
                (long / 2, 0, -H * 0.12),
            ],
            [H * 0.08, H * 0.11, H * 0.1, H * 0.06],
            8,
            role="rust",
        )
        for i in range(8):
            x = -long * 0.42 + long * 0.84 * i / 7
            size = H * (1 - 0.5 * abs(i / 7 - 0.42) * 1.6) * r.uniform(0.85, 1.05)
            for side in (-1, 1):
                share = r.choice((1.0, 0.85, 0.6, 0.35))
                path = []
                for k in range(6):
                    a = k / 5 * share * 1.75
                    path.append(
                        (
                            x + r.uniform(-0.02, 0.02) * H + k * H * 0.012,
                            side * size * 0.82 * math.sin(a),
                            size * (1 - math.cos(a)) * 0.88 - H * 0.04,
                        )
                    )
                radii = [H * (0.075 - 0.008 * k) for k in range(6)]
                t.tube(path, radii, 6, role="rib", tip=share == 1.0, jag=0 if share == 1.0 else H * 0.09)
        return t.meshes()

    return make


def plates(seed, high):
    """Three pieces of a hull that stand half sunk in the sand and lean back: a dark shell with a torn upper edge, plates of paint on its
    outside with gaps between them, and frames on its inside that go on past the tear.

    One bent sheet of a single color was a flat brown cut-out in Roblox wherever its front lay in the shade (hero, 2026-12-27). The plates
    of the wing in the sand in Mad Max (mm-02 in critic/SOURCES.txt) show what holds up from far away."""

    def make():
        t = Tree(seed)
        r, H = t.r, high
        for x, y, turned, size, lean in (
            (0, 0, 0.1, 1.0, 0.5),
            (H * 1.0, H * 1.05, 3.5, 0.78, 0.8),  # it looks the other way, so both sides of the group have one in the light
            (-H * 1.15, -H * 0.5, -0.6, 0.55, 1.0),
        ):
            tall, wide = H * 1.35 * size, H * 1.7 * size
            along = Vector((math.cos(turned), math.sin(turned), 0))
            back = Vector((-along.y, along.x, 0))
            up = (Vector((0, 0, 1)) + back * lean).normalized()
            out = along.cross(up).normalized()  # to the front, and a little to the sky
            foot = Vector((x, y, -H * 0.16))
            columns = 4
            rows = (0.5, 0.95) if size < 0.9 else (0.33, 0.7, 0.96)
            top = [r.uniform(0.62, 1.0) for _ in range(columns + 1)]

            def at(u, v, off=0.0):
                bow = wide * 0.26 * (0.25 - (u - 0.5) ** 2)
                return foot + along * (u - 0.5) * wide + up * v * tall + out * (bow + off)

            def slab(role, four, low, high_):
                """A plate with six sides, from `low` to `high_` over the shell."""
                corners = [at(u, v, low) for u, v in four] + [at(u, v, high_) for u, v in four]
                sides = [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)]
                t.add(role, corners, [[4, 5, 6, 7], [3, 2, 1, 0], *sides])

            thick = H * 0.05
            for i in range(columns):
                a, b = i / columns, (i + 1) / columns
                peak = (top[i] + top[i + 1]) / 2 + r.uniform(-0.1, 0.12)
                m = (a + b) / 2  # each strip of the shell ends in a tooth
                slab("rust", ((a, 0), (m, 0), (m, peak), (a, top[i])), -thick, 0)
                slab("rust", ((m, 0), (b, 0), (b, top[i + 1]), (m, peak)), -thick, 0)
                low = 0.02
                for row, share in enumerate(rows):
                    end = min(top[i], top[i + 1], peak) * share
                    gone = r.random() < (0.0, 0.1, 0.3)[row]
                    if not gone:
                        lift = thick * r.uniform(0.7, 1.5)
                        role = "leaf3" if (i + row) % 5 == 3 else "hull"
                        slab(role, ((a + 0.012, low), (b - 0.012, low), (b - 0.02, end - 0.015), (a + 0.02, end - 0.015)), 0.02, lift)
                    low = end + 0.015
                if i % 2 == 0:  # what is left of its inner wall, between the frames
                    end = min(top[i], top[i + 1]) * r.uniform(0.55, 0.85)
                    wall = ((b - 0.03, 0.03), (a + 0.03, 0.03), (a + 0.03, end), (b - 0.03, end * 0.8))
                    slab("hull" if i else "leaf3", wall, -thick, -thick * 1.7)
            for i in range(columns + 1):  # frames
                u = min(max(i / columns, 0.03), 0.97)
                more = top[i] + r.uniform(0.02, 0.2)
                path = [at(u, v, -thick * 1.8) for v in (0, more * 0.5, more)]
                t.tube(path, [H * 0.05, H * 0.045, H * 0.03], 5, role="rib")
            for v in (0.24, 0.5):
                t.tube([at(u, v, -thick * 1.7) for u in (0.0, 0.33, 0.66, 1.0)], [H * 0.035] * 4, 5, role="rib")
        return t.meshes()

    return make


def together(one, other, at, round_leaves=False):
    """Two corals or trees that grew side by side, as one piece."""

    def make():
        parts = {}
        for shift, maker in (((0, 0), one), (at, other)):
            for role, mesh in maker():
                verts, faces = parts.setdefault(role, ([], []))
                n = len(verts)
                verts.extend((v.co.x + shift[0], v.co.y + shift[1], v.co.z) for v in mesh.vertices)
                faces.extend([i + n for i in p.vertices] for p in mesh.polygons)
        whole = Tree(1)
        for role, (verts, faces) in parts.items():
            whole.add(role, verts, faces)
        return whole.meshes(round_leaves)

    return make


KINDS = {
    "autumn": [A, B, C],
    # Watch Hill: a full round tree, a tall one, a low wide one, a dead one, a small one, a double crown and one that the wind of
    # the ridge bent (chalk_trees in open_ground.py).
    "green": [
        meadow_tree(31, 58, 0.36, 0.66, 8),
        meadow_tree(7, 70, 0.34, 0.66, 8),
        meadow_tree(44, 42, 0.5, 0.64, 9),
        dead(19, 56, 0),
        meadow_tree(12, 46, 0.42, 0.68, 6),
        together(meadow_tree(63, 60, 0.34, 0.66, 7), meadow_tree(5, 38, 0.44, 0.62, 6), (19, -9), round_leaves=True),
        blown(meadow_tree(27, 52, 0.4, 0.6, 8), 0.34),
    ],
    "snow": [
        pine(5, 86, 0.27, 20, 0.015),
        pine(9, 60, 0.36, 15, -0.03),
        pine(14, 74, 0.22, 20, 0.06, bare=0.75),
        dead(4, 66, 0),
    ],
    "burnt": [dead(4, 62, 0), dead(12, 46, 2)],
    # Slag Works: hot water with minerals killed these, and what it left is a pale crust around the foot, like the "bobby socks" of the
    # dead pines at Yellowstone's geysers
    # (https://www.usgs.gov/media/images/view-dead-lodgepole-pine-trees-bobby-socks-lower-geyser-basin-yellowstone-national).
    "crusted": [dead(seed, 62, form, socks=True) for form, seed in enumerate((4, 12, 23, 31))],
    # A tall spire with a few stubs at its foot, a low wide bed, and two or three that lean to one side.
    "crystal": [
        crystals(3, 126, 5, 1.1, 0.9),
        crystals(8, 44, 9, 2.2, 1.2),
        crystals(21, 86, 4, 1.9, 1.6, TAU / 4),
        crystals(34, 104, 3, 0.7, 0.5, TAU / 2),  # a close pair and a half
        crystals(55, 62, 7, 1.5, 1.9, TAU / 2),  # a fan that leans far out to one side
    ],
    # The first three are coral, that groves take. The others lie out on the open floor (wreckage() in open_ground.py).
    "coral": [
        together(staghorn(5, 66, 6), brain(2, 17), (38, -24)),
        together(brain(8, 27), staghorn(23, 44, 5), (-42, 20)),
        together(fan(14, 58, 3), brain(6, 19), (30, 26)),
        ribs(31, 17),
        plates(47, 16),
    ],
}

_autumn = [("#b5592a", "#d08a3e"), ("#8f3530", "#b5523c"), ("#b8943a", "#d8b458")]
# A fifth duller than the landmark's, so the one in the middle stays special.
_crystal = [("#c99be4", "#ae80d8"), ("#d8a2dc", "#bc86d4"), ("#b9a0e8", "#9e84da")]
# Deep raspberry, orange or rose red at the foot to a warm pale peach at the tips, each as (body, foot, tips, upper).
# Soft steps between the four, or the tips look like caps.
_coral = [("#a83050", "#741c3a", "#eba48c", "#cf6068"), ("#bd5a2c", "#843418", "#eeb27e", "#da8444"), ("#a83c66", "#74224c", "#e9a496", "#cc6a78")]
_green = [("#3d6a28", "#54933a", "#81b650"), ("#346238", "#468543", "#6da44e")]
COLORS = {
    "autumn": {"wood": "#6b4330", "leaf": _autumn[0][0], "leaf2": _autumn[0][1], "leaves": _autumn},
    "green": {"wood": "#71492f", "leaf": _green[0][0], "leaf2": _green[0][1], "leaf3": _green[0][2], "leaves": _green},
    "snow": {"wood": "#6a4a38", "leaf": "#33614b", "leaf2": "#244a42", "snow": "#e6eef8"},
    "burnt": {"wood": "#2e2724", "leaf2": "#a8704a"},
    # Gray-brown, not black: thin black forks looked like cut paper.
    "crusted": {"wood": "#6c5f54", "leaf2": "#b0a496"},
    "crystal": {
        "wood": "#775f9a",
        "tip": "#e6c4ee",
        "snow": "#c99be4",
        "leaves": _crystal,
    },
    "coral": {"rib": "#cfae98", "rust": "#bd7a62", "hull": "#e08a34", "leaves": _coral},
}


def tints(kind):
    """The colors that a tree of this kind can have: for each choice, a color for every role."""
    colors = {role: color for role, color in COLORS[kind].items() if role != "leaves"}
    leaves = COLORS[kind].get("leaves", [])
    return [dict(colors, **dict(zip(("leaf", "leaf2", "leaf3", "wood"), greens))) for greens in leaves] or [colors]


def grove(x, y):
    """Trees with the same number stand together and share their leaves' color. One in four has another one."""
    return (int((x + 3200) // 700 + 3 * ((y + 3200) // 700)) + (int(x * 7 + y * 13) % 4 == 0)) % 3


def _mat(hexcode, rough=0.85):
    c = [int(hexcode[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    m = bpy.data.materials.new(hexcode)
    m.use_nodes = True
    n = m.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = (*c, 1)
    n.inputs["Roughness"].default_value = rough
    return m
