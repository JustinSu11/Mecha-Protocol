"""Set Living Mountain: a leg that is a mountain. Water springs from under the peak and falls from ledge to ledge, and tiny pines make
the rock look huge.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect."""

import math
import random

import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

from kit.fine import between, blend, grain
from kit.kit import Part, _curve, along, box, frame
from kit.scratch import lug, wander
from kit.shell import KEEL, SQUARE, shell

GRADE = "Colossus"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 8800
# Weathered steel, the snow on the rock, brass, black steel and pine green. The rock is a darker share of the snow.
COLORS = ("#5a5a55", "#dfe6ea", "#9a7b45", "#16171a", "#2f4a2c")
GLOW = "#a6d2ee"
# Metal would make the rock shine.
MATERIALS = {"Secondary": "Slate", "Detail": "SmoothPlastic"}

# Browner than it should look, because daylight in Roblox turns brown rock gray.
ROCK = (0.62, 0.28, 0.13)

TAU = math.tau
X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))
# The joints of a four-legged leg, as in src/shared/LegSkin.luau.
HIP, KNEE, ANKLE, TIP = Vector((-20, 0, 0)), Vector((-2.1, 0, 7.9)), Vector((13.1, 0, -13.2)), Vector((14.9, 0, -21.5))
# Every peak: from where to where, how wide at its foot, and its shape.
PEAKS = [
    ((1.4, 0, 5.0), (4.0, 0.4, 20.6), 6.0, 21),
    ((4.6, 2.4, 2.6), (8.4, 3.8, 13.6), 4.3, 5),
    ((4.8, -2.6, 2.2), (8.8, -4.0, 11.4), 4.1, 9),
    ((8.0, 0.4, -3.0), (12.8, 0.8, 6.6), 3.9, 13),
    ((9.4, -1.4, -6.6), (14.2, -2.4, -0.4), 3.1, 17),
    ((10.2, 1.4, -8.4), (15.2, 2.4, -3.6), 2.7, 25),
    ((-1.0, 2.6, 7.4), (-1.2, 4.2, 14.8), 3.2, 29),
    ((-1.2, -2.6, 7.2), (-1.8, -4.4, 13.2), 3.1, 33),
]
# The water down the outer face, out, to the side and up, and how wide it is.
WATER = [(4.6, 5.4, 10.4), (5.3, 6.4, 9.2), (5.6, 6.9, 7.6), (5.8, 7.0, 1.4), (6.6, 7.0, 0.5), (7.8, 6.7, -0.1)]
WATER += [(8.3, 6.6, -1.2), (8.6, 6.4, -6.2), (9.2, 6.0, -6.9), (10.2, 5.4, -7.3), (10.6, 5.1, -8.2), (10.9, 4.6, -11.6)]
WIDE = [0.7, 1.2, 1.5, 1.9, 1.9, 1.7, 1.5, 1.9, 1.8, 1.4, 1.2, 1.5]


def mix(a, b, t):
    t = max(0, min(1, t))
    return tuple(p + (q - p) * t for p, q in zip(a, b, strict=True))


def stone(point, facing):
    """Layers of rock, moss on what faces up, and snow on the high places. The plate under the thigh is steel."""
    if point.x < -4.2 and point.z < 4.5:
        return 0.3
    layer = point.z * 1.5 + 1.1 * wander(point, 0.5)
    band = 0.6 * wander(Vector((layer * 1.3, 1, 2)), 1) + 0.4 * wander(Vector((layer * 3.7, 5, 2)), 1)
    grain = wander(point, 3)
    look = tuple(c * (0.42 + 0.83 * band) * (0.8 + 0.4 * grain) for c in ROCK)
    moss = (facing.z - 0.35) / 0.45 * 0.55 * max(0, min(1, (12 - point.z - 3 * wander(point, 1)) / 4))
    look = mix(look, (0.075, 0.11, 0.05), moss)
    high = max(0, min(1, (point.z + 3.5 * wander(point, 0.8) - 9.5) / 3.5))
    return mix(look, (1, 1, 1), high * max(0, min(1, (facing.z + 0.3 * grain + 0.1) / 0.45)))


def falls(point, _facing):
    """White streaks in the water."""
    streak = wander(Vector((point.x * 3.1 - point.z * 0.9, point.z * 0.55, point.y * 2)), 1)
    much = max(0.12, min(1, (streak - 0.25) / 0.5))
    # Close together, because Roblox draws Neon with much more contrast by day.
    return 0.32 + 0.24 * much, 0.29 + 0.13 * much, 0.31 + 0.07 * much


SHADES = {"Secondary": stone, "Glow": falls}


def fine_stone(points, facing, base):
    """The same rock close up: thin layers, grain, and moss and snow with ragged edges."""

    def line(rows, x, y):
        return grain(np.stack([rows, np.full(len(rows), x), np.full(len(rows), y)], 1))

    layer = points[:, 2] * 1.5 + 1.1 * grain(points, 0.5)
    band = 0.6 * line(layer * 1.3, 1, 2) + 0.4 * line(layer * 3.7, 5, 2)
    rough = 0.5 * grain(points, 3) + 0.5 * grain(points, 9)
    found = np.array(ROCK) * ((0.42 + 0.83 * band) * (0.8 + 0.4 * rough))[:, None]
    moss = between(0.35, 0.8, facing[:, 2]) * between(12, 8, points[:, 2] + 3 * grain(points)) * 0.55
    found = blend(found, np.array([0.13, 0.19, 0.085]) * (0.7 + 0.7 * rough)[:, None], moss)
    snow = between(9.5, 13, points[:, 2] + 3.5 * grain(points, 0.8)) * between(-0.1, 0.35, facing[:, 2] + 0.3 * rough)
    found = blend(found, (0.7, 0.72, 0.74), snow * 0.9)
    steel = (points[:, 0] < -4.2) & (points[:, 2] < 4.5)
    return np.where(steel[:, None], base, found)


def fine_falls(points, _facing, _base):
    x, y, z = points.T
    streak = 0.55 * grain(np.stack([x * 3.1 - z * 0.9, z * 0.55, y * 2], 1)) + 0.45 * grain(np.stack([x * 7, z * 1.4, y * 5], 1))
    return blend((0.32, 0.29, 0.31), (0.56, 0.42, 0.38), between(0.36, 0.72, streak))


FINE = {"Secondary.Shin": (fine_stone, 19500, True), "Secondary.Foot": (fine_stone, 5000, True), "Glow": (fine_falls, 9000)}


def crag(p, base, top, wide, tip, seed, flat=1.0, sides=18, steps=36):
    """A steep rock with ledges: ridges run down it, and ledges run across it at uneven heights."""
    base, top = Vector(base), Vector(top)
    long = (top - base).length
    rings = []
    for j in range(steps + 1):
        t = j / steps
        r = wide + (tip - wide) * (t**1.2 * 0.5 + t * 0.5)
        ring = []
        for i in range(sides):
            a = TAU * i / sides
            way = Vector((math.cos(a), math.sin(a), 0))
            at = way * 1.7 + Vector((seed * 3.1, seed, t * long * 0.16))
            k = 1 + 0.6 * (0.5 - abs(noise.noise(at))) - 0.3 + 0.3 * noise.noise(at * 2.3 + Vector((0, 0, t * long * 0.25)))
            k *= 1 + 0.07 * noise.noise(Vector((seed, 1, t * long * 1.1)))
            ledge = 0.5 * noise.noise(at * 1.9) if 0 < j < steps else 0
            ring.append((way.x * r * k, way.y * r * k * flat, t * long + ledge))
        rings.append(ring)
    p.loft("Secondary", along(base, top), rings)


def pines(p):
    """Three ragged skirts on a stem, wherever the rock is flat enough."""
    dice = random.Random(5)
    rock = p.mesh["Secondary"]
    bmesh.ops.recalc_face_normals(rock, faces=rock.faces)
    tree = BVHTree.FromBMesh(rock)
    spots = [f.calc_center_median() for f in rock.faces if f.normal.z > 0.35 and f.calc_area() > 0.08]
    # Not inside of another peak.
    spots = [spot for spot in spots if not tree.ray_cast(spot + Vector((0, 0, 0.1)), Vector((0, 0, 1)))[0]]
    dice.shuffle(spots)
    done = []
    for spot in spots:
        if len(done) > 60:
            break
        if spot.z > 12.5 or any((spot - other).length < 1 for other in done):
            continue
        done.append(spot)
        high = dice.uniform(1.0, 1.9)
        for k in range(3):
            z, r = spot.z + high * (0.1 + 0.27 * k), high * (0.34 - 0.09 * k)
            rings = []
            for share, up in ((1, 0), (0.5, 0.2), (0.02 / r, 0.42)):
                ragged = [r * share * (1.18 if i % 2 else 0.82) for i in range(8)]
                rings.append([(spot.x + math.cos(TAU * i / 8 + k) * q, spot.y + math.sin(TAU * i / 8 + k) * q, z + high * up) for i, q in enumerate(ragged)])
            p.loft("Detail", Matrix.Identity(4), rings)


def thigh(p):
    p.turned("Hardware", HIP, (-16.4, 0, 0), [(0, 4.6), (0.25, 4.6), (0.35, 3.8), (1, 3.4)], 28)
    lug(p, (-15.4, -4.2, 0.4), (-15.4, 4.2, 0.4), 2.8)
    p.horn("Hardware", [(-15.4, 0, 0.4), (-9, 0, 5), KNEE], [2.5, 2.4, 2.1], 12)
    lug(p, KNEE - Y * 4.6, KNEE + Y * 4.6, 2.9)
    up = Vector((-0.45, 0, 1)).normalized()
    for start, end in ((0, 0.46), (0.49, 1)):
        shell(p, "Primary", [(-17, 0, 4.0), (-11, 0, 8.4), (-4.6, 0, 11.6)], [(3.4, 1.6), (5.0, 2.6), (4.6, 2.5), (3.2, 1.6)], up, start, end, Y, SQUARE)
    shell(p, "Secondary", [(-14.5, 0, -3.2), (-9, 0, -0.2), (-4.4, 0, 3.4)], [(2.6, 1.0), (3.6, 1.7), (2.4, 1.0)], -up, 0, 1, Y, KEEL)
    for s in (1, -1):
        p.piston((-14.2, s * 4.4, -2.2), (-5.0, s * 4.0, 5.2), 0.95)


def shin(p):
    crag(p, (-1.2, 0, 5.0), (12.6, 0, -13.6), 5.4, 2.3, 2, 0.95, 24, 50)
    for base, top, wide, seed in PEAKS:
        crag(p, base, top, wide, 0.22, seed)
    pines(p)
    lug(p, ANKLE - Y * 2.9, ANKLE + Y * 2.9, 1.8)
    for s in (1, -1):
        p.bent("Glow", [(x, s * y, z) for x, y, z in WATER], WIDE, 0.22, X)


def foot(p):
    p.horn("Hardware", [ANKLE, (14.2, 0, -17), TIP + Vector((-0.05, 0, 0.5))], [1.5, 1.2, 0.1], 10)
    for s in (1, -1):
        shell(p, "Primary", [(12.6, s * 1.4, -11.9), (14.0, s * 1.7, -16), (14.8, s * 0.35, -21.2)], [(1.7, 0.8), (1.7, 0.9), (0.35, 0.2)], Y * s, 0, 1, X, KEEL)
    crag(p, (14.6, 0, -14.0), (16.6, 0, -20.0), 1.7, 0.25, 41, 1.1, 18, 15)


# What the repair added: an iron thigh with plates that overlap, a bed cut into the rock for each waterfall and snow as a layer of
# its own. The functions above stay as they are.

# The rock as it is after the beds are cut, to tell the snow that lies on it apart.
ROCKS = {}
# Where each fall lands: there it foams.
LANDINGS = [3, 7, 11]


def marked(p, names, mark, make):
    """Marks what `make` adds to these meshes, as `keep` or `ornament` for the far model."""
    before = {c: len(p.mesh[c].faces) for c in names}
    make()
    for c in names:
        bm = p.mesh[c]
        layer = bm.faces.layers.int.get(mark) or bm.faces.layers.int.new(mark)
        bm.faces.ensure_lookup_table()
        for face in bm.faces[before[c] :]:
            face[layer] = 1


def head(p, place, x, y, z, r):
    """A rivet head of black steel."""
    p.turned("Hardware", place @ Vector((x, y, z - 0.08)), place @ Vector((x, y, z + r * 0.85)), [(0, r), (0.6, r * 0.9), (1, r * 0.45)], 6)


def iron_thigh(p):
    # The stepped mount: a rim, a floor set back with eight bolts, and a hub.
    p.turned("Hardware", HIP, (-16.4, 0, 0), [(0.15, 3.6), (0, 3.75), (0, 4.6), (0.25, 4.6), (0.35, 3.8), (1, 3.4)], 28)

    def steps():
        ring = [(0, 2.05), (0, 2.65), (0.7, 2.65), (1, 2.5), (1, 2.2), (0, 2.05)]
        p.turned("Accent", (-19.4, 0, 0), (-19.85, 0, 0), ring, 20)
        p.turned("Accent", (-19.4, 0, 0), (-19.97, 0, 0), [(0, 1.35), (0.5, 1.35), (0.6, 1.05), (1, 0.85)], 16)
        for i in range(8):
            a = TAU * i / 8 + 0.2
            at = Vector((0, math.cos(a), math.sin(a)))
            p.turned("Detail", at * 3.15 + X * -19.45, at * 3.15 + X * -19.97, [(0, 0.46), (0.45, 0.46), (0.5, 0.32), (1, 0.28)], 6)
            # And eight on the step that looks out.
            p.turned("Detail", at * 4.18 + X * -19.15, at * 4.18 + X * -18.55, [(0, 0.34), (0.5, 0.34), (0.6, 0.24), (1, 0.2)], 6)

    marked(p, ("Accent", "Detail"), "keep", steps)
    lug(p, (-15.4, -4.2, 0.4), (-15.4, 4.2, 0.4), 2.8)
    p.horn("Hardware", [(-15.4, 0, 0.4), (-9, 0, 5), KNEE], [2.5, 2.4, 2.1], 12)
    lug(p, KNEE - Y * 4.6, KNEE + Y * 4.6, 2.9)
    up = Vector((-0.45, 0, 1)).normalized()
    line = [(-17, 0, 4.0), (-11, 0, 8.4), (-4.6, 0, 11.6)]
    sizes = [(3.4, 1.6), (5.0, 2.6), (4.6, 2.5), (3.2, 1.6)]
    # Three plates, each one over the end of the one below it.
    for i, (start, end, grow) in enumerate(((0.0, 0.4, 1.0), (0.34, 0.71, 1.09), (0.65, 1.0, 1.0))):
        wide = [(a * grow, b * grow) for a, b in sizes]
        place = shell(p, "Primary", line, wide, up, start, end, Y, SQUARE)
        span = end - start

        def size(t):
            x = min(max(t, 0), 1) * (len(wide) - 1)
            k = min(int(x), len(wide) - 2)
            f = (x - k) ** 2 * (3 - 2 * (x - k))
            return [lo + (hi - lo) * f for lo, hi in zip(wide[k], wide[k + 1])]

        def rows():
            # A row of rivets along every edge, on the top and on both flanks.
            for t in (start + 0.09 * span, end - 0.09 * span):
                a, _ = size(t)
                for k in range(-3, 4):
                    head(p, place(t), k * a * 0.21, 0, 0.0, 0.22)
            for k in range(4):
                t = start + span * (0.22 + 0.19 * k)
                a, b = size(t)
                for x in (-0.68, 0.68):
                    head(p, place(t), a * x, 0, 0.0, 0.22)
                for side in (-1, 1):
                    # The flank's frame sits a little inside the flat side.
                    head(p, place(t, side), 0, 0, a * 0.05, 0.2)

        marked(p, ("Hardware",), "ornament", rows)

        def fittings():
            middle = start + span * 0.5
            a, b = size(middle)
            if i == 1:
                p.slab("Hardware", place(middle), box(-2.0, -1.45, 2.0, 1.45, 0.4), 0.16, 0.06)
                p.vent(place(middle) @ Matrix.Translation((0, 0, 0.12)), 3.4, 2.4, 5, "Accent")
            else:
                p.slab("Secondary", place(middle), box(-a * 0.42, -1.25, a * 0.42, 1.25, 0.4), 0.3, 0.1)
                p.slab("Hardware", place(middle) @ Matrix.Translation((0, 0, 0.24)), box(-0.9, -0.28, 0.9, 0.28, 0.12), 0.24, 0.06)
            for side in (-1, 1):
                flank = place(middle, side) @ Matrix.Translation((0, 0, a * 0.04))
                long = span * 15 * 0.27
                p.slab("Hardware", flank, box(-b * 0.3, -long, b * 0.3, long, 0.2), 0.3, 0.08)
                for y in (-0.55, 0, 0.55):
                    p.slab("Accent", flank @ Matrix.Translation((0, y * long, 0.24)), box(-b * 0.22, -0.16, b * 0.22, 0.16, 0.05), 0.18, 0.04)

        marked(p, ("Hardware", "Accent", "Secondary"), "keep", fittings)
    belly = shell(p, "Secondary", [(-14.5, 0, -3.2), (-9, 0, -0.2), (-4.4, 0, 3.4)], [(2.6, 1.0), (3.6, 1.7), (2.4, 1.0)], -up, 0, 1, Y, KEEL)
    for t in (0.2, 0.5, 0.8):
        a = 3.6 - abs(t - 0.5) * 2
        p.slab("Hardware", belly(t) @ Matrix.Translation((0, 0, -0.05)), box(-a * 0.62, -0.35, a * 0.62, 0.35, 0.12), 0.5, 0.1)
        for x in (-0.45, 0, 0.45):
            p.bolt(belly(t), x * a, 0, 0.45, 0.22)
    for s in (1, -1):
        p.piston((-14.2, s * 4.4, -2.2), (-5.0, s * 4.0, 5.2), 0.95)

        # A chain from the plates to an eye on the knee, which leads over to the mountain.
        def chain():
            start, end = Vector((-9.4, s * 4.7, 10.2)), Vector((-2.3, s * 4.25, 10.6))
            hang = [start.lerp(end, k / 9) - Vector((0, 0, 1.5 * math.sin(math.pi * k / 9))) for k in range(10)]
            for k in range(9):
                a, b = hang[k], hang[k + 1]
                way = (b - a).normalized()
                side = way.cross(Vector((0, 0, 1))).normalized()
                side = side if k % 2 else way.cross(side).normalized()
                half = (b - a).length * 0.72
                ring = [(math.cos(TAU * j / 6), math.sin(TAU * j / 6)) for j in range(6)]
                p.loop("Hardware", [(a + b) / 2 + way * (x * half) + side * (y * 0.34) for x, y in ring], 0.14, 3)
            for at in (start, end):
                inward = Vector((at.x, s * 3.3, at.z - 0.5))
                p.turned("Accent", inward, at + Vector((0, s * 0.1, 0)), [(0, 0.55), (0.7, 0.5), (1, 0.3)], 8)

        marked(p, ("Hardware", "Accent"), "keep", chain)


def falls_path():
    """Spots along each waterfall as (x, z, width)."""
    spots = _curve([Vector((x, z, WIDE[i])) for i, (x, _, z) in enumerate(WATER)], 3)
    return [(v.x, v.y, v.z) for v in spots]


def nearest(path, x, z):
    """How far (x, z) is from a waterfall, and how far along it the closest spot is."""
    best = (1e9, 0.0)
    here = Vector((x, z))
    for i in range(len(path) - 1):
        a, b = Vector(path[i][:2]), Vector(path[i + 1][:2])
        t = min(max((here - a).dot(b - a) / max((b - a).length_squared, 1e-6), 0), 1)
        d = (here - a - (b - a) * t).length
        if d < best[0]:
            best = (d, i + t)
    return best


def bed_floor(tree, path, s):
    """How far out the floor of a bed lies at each spot: under the rock that is there now."""
    found = []
    for i, (x, z, wide) in enumerate(path):
        ahead = Vector((path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0], path[min(i + 1, len(path) - 1)][1] - path[max(i - 1, 0)][1]))
        ahead.normalize()
        hits = []
        for u in (-0.45, 0, 0.45):
            hit = tree.ray_cast(Vector((x - ahead.y * u * wide, s * 30, z + ahead.x * u * wide)), Vector((0, -s, 0)))[0]
            if hit:
                hits.append(s * hit.y)
        found.append(sorted(hits)[len(hits) // 2] - 0.55 if hits else None)
    for i, value in enumerate(found):
        if value is None:
            near = [v for v in found[max(i - 4, 0) : i + 5] if v is not None]
            found[i] = sum(near) / len(near) if near else 5.0
    return [sum(found[max(i - 1, 0) : i + 2]) / len(found[max(i - 1, 0) : i + 2]) for i in range(len(found))]


def at_(values, where):
    i = min(int(where), len(values) - 2)
    return values[i] + (values[i + 1] - values[i]) * (where - i)


def cut_beds(p, path):
    rock = p.mesh["Secondary"]
    bmesh.ops.recalc_face_normals(rock, faces=rock.faces)
    tree = BVHTree.FromBMesh(rock)
    floors = {s: bed_floor(tree, path, s) for s in (1, -1)}
    widths = [w for _, _, w in path]
    # Finer rock along the falls, so that a narrow bed can be cut into it.
    for _ in range(2):
        edges = []
        for e in rock.edges:
            mid = (e.verts[0].co + e.verts[1].co) / 2
            if abs(mid.y) > 2 and e.calc_length() > 0.8:
                d, where = nearest(path, mid.x, mid.z)
                if d < at_(widths, where) / 2 + 0.7:
                    edges.append(e)
        bmesh.ops.subdivide_edges(rock, edges=edges, cuts=1)
        bmesh.ops.triangulate(rock, faces=rock.faces)
    for v in rock.verts:
        s = 1 if v.co.y > 0 else -1
        if abs(v.co.y) < 1.5:
            continue
        d, where = nearest(path, v.co.x, v.co.z)
        half = at_(widths, where) / 2 + 0.2
        if d < half + 0.6:
            limit = at_(floors[s], where) + max(0, d - half) * 2.2
            v.co.y = s * min(s * v.co.y, limit)
    bmesh.ops.recalc_face_normals(rock, faces=rock.faces)
    rock.normal_update()
    # Pines that stood where the water runs now.
    wood = p.mesh["Detail"]
    gone = []
    for f in wood.faces:
        c = f.calc_center_median()
        s = 1 if c.y > 0 else -1
        d, where = nearest(path, c.x, c.z)
        if d < at_(widths, where) / 2 + 0.7 and s * c.y > at_(floors[s], where) - 0.6:
            gone.append(f)
    seen, islands = set(), []
    for f in gone:
        if f in seen:
            continue
        piece = [f]
        seen.add(f)
        for g in piece:
            for other in (h for e in g.edges for h in e.link_faces):
                if other not in seen:
                    seen.add(other)
                    piece.append(other)
        islands += piece
    bmesh.ops.delete(wood, geom=islands, context="FACES")
    # A pine whose rock went with the bed goes too.
    bmesh.ops.recalc_face_normals(rock, faces=rock.faces)
    tree = BVHTree.FromBMesh(rock)
    seen, floating = set(), []
    for f in wood.faces:
        if f in seen:
            continue
        piece = [f]
        seen.add(f)
        for g in piece:
            for other in (h for e in g.edges for h in e.link_faces):
                if other not in seen:
                    seen.add(other)
                    piece.append(other)
        corners = {v for g in piece for v in g.verts}
        low = min(v.co.z for v in corners)
        middle = sum((v.co for v in corners), Vector()) / len(corners)
        middle.z = low + 0.1
        if tree.find_nearest(middle)[3] > 0.45:
            floating += piece
    bmesh.ops.delete(wood, geom=floating, context="FACES")
    return floors


def snow_line(at, facing):
    """Above zero where snow lies: long tongues in the gullies, short ones on the ridges, bare rock that breaks it and a few
    patches below."""
    tongue = max(0, noise.noise(Vector((at.x * 0.7, at.y * 0.7, at.z * 0.09 + 3))) + 0.1)
    much = at.z - 11.6 + 5.0 * tongue - 0.8 * noise.noise(at * 1.3)
    much = min(much, (facing.z + 0.3) * 5)
    bare = noise.noise(at * 0.62 + Vector((7.3, 2.1, 0.4)))
    if at.z < 17:
        much = min(much, (0.36 - bare) * 7)
    patch = noise.noise(at * 0.85 + Vector((1.7, 9.2, 5.5)))
    if at.z > 5.5:
        much = max(much, min((patch - 0.4) * 9, (facing.z - 0.1) * 5, at.z - 5.5))
    return much


def snow(p):
    """A layer on the rock, thick in the middle and thin at its lower edge."""
    rock = p.mesh["Secondary"]
    rock.normal_update()
    tree = BVHTree.FromBMesh(rock)
    ROCKS["tree"] = tree

    def key(v):
        return (round(v.x, 3), round(v.y, 3), round(v.z, 3))

    normals = {key(v.co): v.normal.copy() for v in rock.verts}
    triangles = []
    for f in rock.faces:
        corners = [v.co.copy() for v in f.verts]
        if max(c.z for c in corners) < 5.5:
            continue
        for i in range(1, len(corners) - 1):
            a, b, c = corners[0], corners[i], corners[i + 1]
            middle = (a + b + c) / 3
            # Not inside of another peak.
            if tree.ray_cast(middle + f.normal * 0.05, f.normal, 1.2)[0]:
                continue
            ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
            for x, y in ((a, b), (b, c), (c, a)):
                normals.setdefault(key((x + y) / 2), (normals[key(x)] + normals[key(y)]).normalized())
            # Only the triangles that the edge of the snow crosses get finer.
            signs = {snow_line(co, normals[key(co)]) > 0 for co in (a, b, c, ab, bc, ca)}
            triangles += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)] if len(signs) > 1 else [(a, b, c)]
    values, where, ways, polygons = {}, {}, {}, []

    def point(co, normal, value):
        k = key(co)
        where[k], ways[k], values[k] = co, normal, value
        return k

    for triangle in triangles:
        found = []
        for co in triangle:
            k = key(co)
            normal = normals[k]
            found.append((co, normal, values[k] if k in values else snow_line(co, normal)))
        out = []
        for i, (co, normal, value) in enumerate(found):
            next_co, next_normal, next_value = found[(i + 1) % 3]
            if value > 0:
                out.append(point(co, normal, value))
            if (value > 0) != (next_value > 0):
                t = value / (value - next_value)
                out.append(point(co.lerp(next_co, t), normal.lerp(next_normal, t).normalized(), 0.0))
        out = [k for i, k in enumerate(out) if k != out[i - 1]]
        if len(out) >= 3:
            polygons.append(out)
    # Smaller than this would only be crumbs.
    top, bottom = {}, {}
    for polygon in polygons:
        for k in polygon:
            if k not in top:
                high = -0.02 + 0.34 * min(1, values[k] / 1.1) ** 0.6
                top[k] = rock.verts.new(where[k] + ways[k] * high)
                bottom[k] = rock.verts.new(where[k] - ways[k] * 0.1)
    edges = {}
    for polygon in polygons:
        for i, k in enumerate(polygon):
            edges[(k, polygon[(i + 1) % len(polygon)])] = True

    def face(verts):
        if len(set(verts)) == len(verts) and not rock.faces.get(verts):
            rock.faces.new(verts)

    for polygon in polygons:
        face([top[k] for k in polygon])
        face([bottom[k] for k in reversed(polygon)])
    for a, b in edges:
        if (b, a) not in edges:
            face([top[b], top[a], bottom[a], bottom[b]])


def water(p, path, floors):
    for s in (1, -1):
        rings = []
        for i, (x, z, wide) in enumerate(path):
            ahead = Vector((path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0], path[min(i + 1, len(path) - 1)][1] - path[max(i - 1, 0)][1]))
            ahead.normalize()
            out = floors[s][i]
            ring = [(-0.5, 0.1), (-0.25, 0.32), (0.05, 0.22), (0.3, 0.34), (0.5, 0.1), (0.3, -0.12), (-0.3, -0.12)]
            rings.append([(x - ahead.y * u * wide, s * (out + h), z + ahead.x * u * wide) for u, h in ring])
        p.loft("Glow", Matrix.Identity(4), rings)


def foam(p, path, floors):
    dice = random.Random(23)
    for s in (1, -1):
        for index in LANDINGS:
            x, _, z = WATER[index]
            _, where = nearest(path, x, z)
            out = at_(floors[s], min(where, len(path) - 1.001))
            for k in range(9):
                r = dice.uniform(0.4, 0.75)
                at = Vector((x + dice.uniform(-1.0, 1.0), s * (out + dice.uniform(0.25, 0.55)), z + dice.uniform(-0.45, 0.6)))
                p.turned("Glow", at - Vector((0, 0, r * 0.7)), at + Vector((0, 0, r * 0.7)), [(0, r * 0.4), (0.35, r), (0.75, r * 0.75), (1, r * 0.2)], 6)
            # The ledge it breaks on juts out on both sides of the water.
            for side in (-1, 1):
                at = Vector((x + side * 1.25, s * (out + 0.05), z - 0.35))
                p.boulder("Secondary", at, (0.8, 0.7, 0.45))


def snowy_shin(p):
    crag(p, (-1.2, 0, 5.0), (12.6, 0, -13.6), 5.4, 2.3, 2, 0.95, 24, 50)
    for base, top, wide, seed in PEAKS:
        crag(p, base, top, wide, 0.22, seed)
    pines(p)
    path = falls_path()
    floors = cut_beds(p, path)
    snow(p)
    lug(p, ANKLE - Y * 2.9, ANKLE + Y * 2.9, 1.8)
    marked(p, ("Glow",), "keep", lambda: water(p, path, floors))
    foam(p, path, floors)


def on_snow(at):
    near = ROCKS["tree"].find_nearest(at)
    return near[0] is not None and near[3] > 0.07 and at.z > 5 and (at - near[0]).dot(near[1]) > 0


def rock_paint(point, facing):
    """The rock as before, but only the snow that lies on it is white."""
    if on_snow(point):
        return (1.0, 1.0, 1.0)
    if point.x < -4.2 and point.z < 4.5:
        return 0.3
    # The same as `stone` without its snow, which followed the triangles.
    layer = point.z * 1.5 + 1.1 * wander(point, 0.5)
    band = 0.6 * wander(Vector((layer * 1.3, 1, 2)), 1) + 0.4 * wander(Vector((layer * 3.7, 5, 2)), 1)
    look = tuple(c * (0.42 + 0.83 * band) * (0.8 + 0.4 * wander(point, 3)) for c in ROCK)
    moss = (facing.z - 0.35) / 0.45 * 0.55 * max(0, min(1, (12 - point.z - 3 * wander(point, 1)) / 4))
    return mix(look, (0.075, 0.11, 0.05), moss)


def fine_rock_paint(points, facing, base):
    layer = points[:, 2] * 1.5 + 1.1 * grain(points, 0.5)

    def line(rows, x, y):
        return grain(np.stack([rows, np.full(len(rows), x), np.full(len(rows), y)], 1))

    band = 0.6 * line(layer * 1.3, 1, 2) + 0.4 * line(layer * 3.7, 5, 2)
    rough = 0.5 * grain(points, 3) + 0.5 * grain(points, 9)
    found = np.array(ROCK) * ((0.42 + 0.83 * band) * (0.8 + 0.4 * rough))[:, None]
    moss = between(0.35, 0.8, facing[:, 2]) * between(12, 8, points[:, 2] + 3 * grain(points)) * 0.55
    found = blend(found, np.array([0.13, 0.19, 0.085]) * (0.7 + 0.7 * rough)[:, None], moss)
    white = np.array([on_snow(Vector(q)) for q in points.tolist()])
    found = np.where(white[:, None], np.array([0.86, 0.89, 0.92]) + 0.08 * grain(points, 1.5)[:, None], found)
    steel = (points[:, 0] < -4.2) & (points[:, 2] < 4.5)
    return np.where(steel[:, None], base, found)


def foaming(point):
    return any((Vector((point.x, point.z)) - Vector((WATER[i][0], WATER[i][2]))).length < 1.25 for i in LANDINGS)


def water_paint(point, facing):
    return (0.56, 0.42, 0.38) if foaming(point) else falls(point, facing)


def fine_water_paint(points, facing, base):
    found = fine_falls(points, facing, base)
    white = np.array([foaming(Vector(q)) for q in points.tolist()])
    return np.where(white[:, None], np.array([0.56, 0.42, 0.38]), found)


SHADES = {"Secondary": rock_paint, "Glow": water_paint}
FINE = {"Secondary.Shin": (fine_rock_paint, 19500, True), "Secondary.Foot": (fine_rock_paint, 5000, True), "Glow": (fine_water_paint, 9000)}


def build():
    p = Part("ColossusQuadLeg", (40, 18, 43), seed=5)
    # The soft edge was too narrow to see and tripled the triangles of every small piece.
    p.bevel = 0
    p.raw = ("Secondary.Shin", "Secondary.Foot")
    for name, make in (("Thigh", iron_thigh), ("Shin", snowy_shin), ("Foot", foot)):
        with p.piece(name):
            make(p)
    return p
