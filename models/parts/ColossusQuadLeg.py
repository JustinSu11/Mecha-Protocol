"""Set Living Mountain: a leg that is a mountain. Water springs from under the peak and falls from ledge to ledge, and tiny pines make
the rock look huge.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect."""

import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

from kit.fine import between, blend, close_up, grain
from kit.kit import Part, _curve, along, box, frame
from kit.scratch import lug, wander
from kit.shell import KEEL, SQUARE, shell

GRADE = "Colossus"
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


def level(place, t, side, step):
    """A plane that lies flat on a plate at `t`, on its ridge (0) or on a flank, also where the plate gets wider."""
    here = place(t, side)
    ahead = (place(t + step, side).translation - place(t - step, side).translation).normalized()
    right = here.col[0].to_3d()
    right = (right - ahead * right.dot(ahead)).normalized()
    middle = (place(t + step, side).translation + place(t - step, side).translation) / 2
    out = here.col[2].to_3d()
    # As far out as the highest of the three spots.
    return frame(middle + out * max(0, (here.translation - middle).dot(out)), right, ahead)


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

    steps()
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

        rows()

        def fittings():
            middle = start + span * 0.5
            a, b = size(middle)
            top = level(place, middle, 0, span * 0.2)
            if i == 1:
                p.slab("Hardware", top, box(-2.0, -1.45, 2.0, 1.45, 0.4), 0.16, 0.06)
                p.vent(top @ Matrix.Translation((0, 0, 0.12)), 3.4, 2.4, 5, "Accent")
            else:
                # A hatch in the grey of the armor, on a dark seal.
                p.slab("Hardware", top, box(-a * 0.42 - 0.2, -1.45, a * 0.42 + 0.2, 1.45, 0.45), 0.2, 0.06)
                p.slab("Primary", top, box(-a * 0.42, -1.25, a * 0.42, 1.25, 0.4), 0.42, 0.1)
                p.slab("Hardware", top @ Matrix.Translation((0, 0, 0.36)), box(-0.9, -0.28, 0.9, 0.28, 0.12), 0.24, 0.06)
            for side in (-1, 1):
                flank = level(place, middle, side, span * 0.22) @ Matrix.Translation((0, 0, a * 0.05 - 0.02))
                long = span * 15 * 0.27
                p.slab("Hardware", flank, box(-b * 0.3, -long, b * 0.3, long, 0.2), 0.3, 0.08)
                for y in (-0.55, 0, 0.55):
                    p.slab("Accent", flank @ Matrix.Translation((0, y * long, 0.24)), box(-b * 0.22, -0.16, b * 0.22, 0.16, 0.05), 0.18, 0.04)

        fittings()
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

        chain()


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


def mountain(p):
    crag(p, (-1.2, 0, 5.0), (12.6, 0, -13.6), 5.4, 2.3, 2, 0.95, 24, 50)
    for base, top, wide, seed in PEAKS:
        crag(p, base, top, wide, 0.22, seed)


def pine_spots():
    """Where `pines` puts each pine on the bare rock, and how high it is."""
    bare = Part("bare", (40, 18, 43))
    mountain(bare)
    pines(bare)
    corners = [v.co.copy() for v in bare.mesh["Detail"].verts]
    found = []
    # Three skirts of three rings of eight.
    for i in range(0, len(corners), 72):
        high = (corners[i + 71].z - corners[i].z) / 0.96
        middle = sum(corners[i : i + 8], Vector()) / 8
        found.append((middle - Vector((0, 0, 0.1 * high)), high))
    return found


def planted(p):
    """The same pines on the rock, the snow and the ledges that are there now, as (foot, height): each one next to its old spot,
    where it stands free of the rock and the water."""
    ground, wet = BVHTree.FromBMesh(p.mesh["Secondary"]), BVHTree.FromBMesh(p.mesh["Glow"])

    def surface(x, y):
        hit = ground.ray_cast(Vector((x, y, 40)), Vector((0, 0, -1)))[0]
        high = hit.z if hit else -99
        # Some have always stood on the drum of the knee, or beside its cap.
        for r, half in ((2.9, 4.5), (1.6, 4.8)):
            if abs(y) < half and abs(x - KNEE.x) < r:
                high = max(high, KNEE.z + math.sqrt(r * r - (x - KNEE.x) ** 2))
        return high

    done = []
    for spot, high in pine_spots():
        best = None
        for reach in (0, 0.25, 0.5, 0.75, 1.0, 1.3, 1.6, 2.0, 2.4, 3.0):
            for k in range(12 if reach else 1):
                x, y = spot.x + math.cos(TAU * k / 12) * reach, spot.y + math.sin(TAU * k / 12) * reach
                z = surface(x, y)
                at = Vector((x, y, z))
                if abs(z - spot.z) > 3.4 or any((at - other).length < 0.75 for other, _ in done):
                    continue
                if wet.find_nearest(at + Vector((0, 0, 0.4 * high)))[3] < 0.36 * high + 0.1:
                    continue
                # Not in the drum of the ankle.
                if abs(y) < 3.2 and math.hypot(x - ANKLE.x, z - ANKLE.z) < 1.9:
                    continue
                around = [surface(x + math.cos(TAU * i / 12) * 0.36 * high, y + math.sin(TAU * i / 12) * 0.36 * high) for i in range(12)]
                for lift in (0, 0.12, 0.24, 0.36):
                    sunk = sum(max(0, min(1, (g - z - lift - 0.15 * high) / 0.3)) for g in around)
                    cost = reach + 0.35 * abs(z - spot.z) + 0.8 * lift + 0.5 * sunk
                    if best is None or cost < best[0]:
                        best = (cost, at + Vector((0, 0, lift)), z)
        if best is None:
            print("KIT no room for the pine at", [round(c, 1) for c in spot])
            continue
        done.append((best[1], high))
    return done


def forest(p):
    """Three ragged skirts on a stem that stands on the ground."""
    for at, high in planted(p):
        p.turned("Hardware", at - Vector((0, 0, 0.6)), at + Vector((0, 0, 0.4 * high)), [(0, 0.13), (1, 0.09)], 6)
        for k in range(3):
            z, r = at.z + high * (0.14 + 0.27 * k), high * (0.34 - 0.09 * k)
            rings = []
            for share, up in ((1, 0), (0.5, 0.2), (0.02 / r, 0.42)):
                ragged = [r * share * (1.18 if i % 2 else 0.82) for i in range(8)]
                rings.append([(at.x + math.cos(TAU * i / 8 + k) * q, at.y + math.sin(TAU * i / 8 + k) * q, z + high * up) for i, q in enumerate(ragged)])
            p.loft("Detail", Matrix.Identity(4), rings)


def snowy_shin(p):
    mountain(p)
    path = falls_path()
    floors = cut_beds(p, path)
    snow(p)
    lug(p, ANKLE - Y * 2.9, ANKLE + Y * 2.9, 1.8)
    water(p, path, floors)
    foam(p, path, floors)
    forest(p)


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


# The paint of each mesh, and how fine it gets close up.
PAINTED = {"Secondary": rock_paint, "Glow": water_paint}
CLOSE = {"Secondary.Shin": (fine_rock_paint, 19500, True), "Secondary.Foot": (fine_rock_paint, 5000, True), "Glow": (fine_water_paint, 9000)}


def painted(objects, shades):
    """Lays the colors on the points of these meshes, the way build.py does it with `SHADES`."""
    for o in objects:
        shade = shades.get(o.name) or shades.get(o.name.split(".")[0])
        if not shade:
            continue
        layer = o.data.color_attributes.get("Color") or o.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        for face in o.data.polygons:
            for i in face.loop_indices:
                v = o.data.vertices[o.data.loops[i].vertex_index]
                much = shade(v.co, v.normal)
                layer.data[i].color = (*(much if isinstance(much, tuple) else (much,) * 3), 1)


class CloseUp(Part):
    """The whole model, with its colors and its fine surface. The one that every mech carries is not made out of it: `light` draws
    that one again with few corners, because taking corners out of this one tore it."""

    painted, close = {}, {}

    def finish(self):
        from kit.build import shadows

        objects, removed = super().finish()
        shadows(objects)
        painted(objects, self.painted)
        for o in objects:
            fine = self.close.get(o.name) or self.close.get(o.name.split(".")[0])
            if fine:
                close_up(o, *fine)
        return objects, removed


def instead(objects, part, shades):
    """The meshes of `part` with the names, paints and marks of `objects`, which it takes the place of."""
    looks = {o.name: (list(o.data.materials), dict(o.items())) for o in objects}
    for o in objects:
        bpy.data.meshes.remove(o.data)
    made = part.finish()[0]
    painted(made, shades)
    for o in made:
        materials, marks = looks.pop(o.name)
        for material in materials:
            o.data.materials.append(material)
        for key, value in marks.items():
            if key != "shadow":
                o[key] = value
    if looks:
        raise SystemExit(f"The far model has no {', '.join(looks)}")
    return made


def build():
    p = CloseUp("ColossusQuadLeg", (40, 18, 43), seed=5)
    p.painted, p.close = PAINTED, CLOSE
    # The soft edge was too narrow to see and tripled the triangles of every small piece.
    p.bevel = 0
    p.raw = ("Secondary.Shin", "Secondary.Foot")
    for name, make in (("Thigh", iron_thigh), ("Shin", snowy_shin), ("Foot", foot)):
        with p.piece(name):
            make(p)
    return p


# The far model: the same leg out of few clean shapes.

# The color of the rock and the snow at each point of the far model.
FAR_PAINT = {}


def key_of(point):
    return tuple(round(c, 2) for c in point)


def block(p, channel, place, outline, depth):
    p.loft(channel, place, [[(x, y, z) for x, y in outline] for z in (0, depth)])


def low_lug(p, a, b, r, sides=16):
    """The joint of `lug` without its small bolts."""
    p.turned("Hardware", a, b, [(0, r * 0.7), (0.05, r), (0.2, r), (0.23, r * 0.86), (0.77, r * 0.86), (0.8, r), (0.95, r), (1, r * 0.7)], sides)
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    for end, out in ((a, -way), (b, way)):
        p.turned("Accent", end - out * 0.1, end + out * 0.25, [(0, r * 0.55), (0.7, r * 0.55), (1, r * 0.46)], 14)
        p.turned("Detail", end + out * 0.2, end + out * 0.42, [(0, r * 0.26), (1, r * 0.22)], 6)


def low_shell(p, channel, points, sizes, out, start, end, side, section, cuts=3):
    """The armor shell of kit.shell with fewer cuts along it. It returns the same function."""
    from kit.shell import EDGE

    place = shell(Part("spots", (1, 1, 1)), channel, points, sizes, out, start, end, side, section)
    path = _curve([Vector(q) for q in points], 6)
    long = sum((b - a).length for a, b in zip(path, path[1:]))
    edge = min(EDGE / long, (end - start) / 4)
    rings = []
    for t, shrink in [(start, EDGE), *((start + edge + (end - start - 2 * edge) * i / cuts, 0) for i in range(cuts + 1)), (end, EDGE)]:
        x = min(max(t, 0), 1) * (len(sizes) - 1)
        i = min(int(x), len(sizes) - 2)
        f = (x - i) ** 2 * (3 - 2 * (x - i))
        a, b = (lo + (hi - lo) * f for lo, hi in zip(sizes[i], sizes[i + 1]))
        ridge = place(t).col[2].to_3d()
        middle = place(t).translation - ridge * (b * 0.85)
        a, b = max(a - shrink, 0.1), max(b - shrink, 0.1)
        rings.append([middle + Vector(side) * (u * a) + ridge * (v * b) for u, v in section])
    p.loft(channel, Matrix.Identity(4), rings)
    return place


def far_thigh(p):
    p.turned("Hardware", HIP, (-16.4, 0, 0), [(0.15, 3.6), (0, 3.75), (0, 4.6), (0.25, 4.6), (0.35, 3.8), (1, 3.4)], 22)
    p.turned("Accent", (-19.4, 0, 0), (-19.85, 0, 0), [(0, 2.05), (0, 2.65), (1, 2.6), (1, 2.15), (0, 2.05)], 20)
    p.turned("Accent", (-19.4, 0, 0), (-19.97, 0, 0), [(0, 1.35), (0.5, 1.35), (0.6, 1.05), (1, 0.85)], 14)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        at = Vector((0, math.cos(a), math.sin(a)))
        p.turned("Detail", at * 3.15 + X * -19.45, at * 3.15 + X * -19.97, [(0, 0.46), (1, 0.36)], 6)
        p.turned("Detail", at * 4.18 + X * -19.15, at * 4.18 + X * -18.6, [(0, 0.34), (1, 0.24)], 5)
    low_lug(p, (-15.4, -4.2, 0.4), (-15.4, 4.2, 0.4), 2.8)
    low_lug(p, KNEE - Y * 4.6, KNEE + Y * 4.6, 2.9)
    arm = _curve([Vector((-15.4, 0, 0.4)), Vector((-9, 0, 5)), KNEE], 2)
    rings = []
    for i, at in enumerate(arm):
        way = (arm[min(i + 1, len(arm) - 1)] - arm[max(i - 1, 0)]).normalized()
        up = way.cross(Y).normalized()
        r = 2.5 - 0.4 * i / (len(arm) - 1)
        rings.append([at + (Y * math.cos(TAU * k / 14) + up * math.sin(TAU * k / 14)) * r for k in range(14)])
    p.loft("Hardware", Matrix.Identity(4), rings)
    up = Vector((-0.45, 0, 1)).normalized()
    line = [(-17, 0, 4.0), (-11, 0, 8.4), (-4.6, 0, 11.6)]
    sizes = [(3.4, 1.6), (5.0, 2.6), (4.6, 2.5), (3.2, 1.6)]
    # Half width of a hatch and half height of a flank on each of the three plates.
    for i, (start, end, grow, a, b) in enumerate(((0.0, 0.4, 1.0, 4.6, 2.36), (0.34, 0.71, 1.09, 5.2, 2.75), (0.65, 1.0, 1.0, 4.0, 2.15))):
        place = low_shell(p, "Primary", line, [(x * grow, y * grow) for x, y in sizes], up, start, end, Y, SQUARE)
        span, middle = end - start, (start + end) / 2
        top = level(place, middle, 0, span * 0.2)
        if i == 1:
            block(p, "Hardware", top, box(-2.0, -1.45, 2.0, 1.45, 0.4), 0.2)
            rim = [box(-1.7 + d, -1.2 + d, 1.7 - d, 1.2 - d, 0.3 - d * 0.4) for d in (0, 0.28)]
            rings = [[(x, y, z) for x, y in rim[k]] for k, z in ((0, 0.1), (0, 0.42), (1, 0.42), (1, 0.1))]
            p.loft("Accent", top, rings, caps=False)
            for k in range(5):
                y = -0.76 + 0.38 * k
                p.loft("Detail", top, [[(x, y - 0.17, 0.1), (x, y + 0.17, 0.1), (x, y + 0.17, 0.24), (x, y - 0.17, 0.34)] for x in (-1.45, 1.45)])
        else:
            block(p, "Hardware", top, box(-a * 0.42 - 0.2, -1.45, a * 0.42 + 0.2, 1.45, 0.45), 0.2)
            block(p, "Primary", top, box(-a * 0.42, -1.25, a * 0.42, 1.25, 0.4), 0.42)
            block(p, "Hardware", top, box(-0.9, -0.28, 0.9, 0.28), 0.6)
        for side in (-1, 1):
            flank = level(place, middle, side, span * 0.22) @ Matrix.Translation((0, 0, a * 0.05 - 0.02))
            long = span * 15 * 0.27
            block(p, "Hardware", flank, box(-b * 0.3, -long, b * 0.3, long, 0.2), 0.3)
            for y in (-0.55, 0, 0.55):
                block(p, "Accent", flank @ Matrix.Translation((0, y * long, 0.24)), box(-b * 0.22, -0.16, b * 0.22, 0.16), 0.2)
    belly = low_shell(p, "Secondary", [(-14.5, 0, -3.2), (-9, 0, -0.2), (-4.4, 0, 3.4)], [(2.6, 1.0), (3.6, 1.7), (2.4, 1.0)], -up, 0, 1, Y, KEEL, 4)
    for t in (0.2, 0.5, 0.8):
        a = 3.6 - abs(t - 0.5) * 2
        block(p, "Hardware", belly(t) @ Matrix.Translation((0, 0, -0.05)), box(-a * 0.62, -0.35, a * 0.62, 0.35), 0.5)
        for x in (-0.45, 0, 0.45):
            at = belly(t)
            p.turned("Detail", at @ Vector((x * a, 0, 0.4)), at @ Vector((x * a, 0, 0.7)), [(0, 0.27), (1, 0.2)], 6)
    for s in (1, -1):
        a, b, r = Vector((-14.2, s * 4.4, -2.2)), Vector((-5.0, s * 4.0, 5.2)), 0.95
        m = a.lerp(b, 0.55)
        p.turned("Hardware", a, m, [(0, r * 0.7), (0.06, r), (0.1, r * 0.88), (0.82, r * 0.88), (0.84, r * 1.12), (0.95, r * 1.12), (1, r * 0.8)], 12)
        p.turned("Detail", m, b, [(0, r * 0.5), (0.86, r * 0.5), (0.88, r * 0.85), (1, r * 0.8)], 10)
        start, end = Vector((-9.4, s * 4.7, 10.2)), Vector((-2.3, s * 4.25, 10.6))
        hang = [start.lerp(end, k / 7) - Vector((0, 0, 1.5 * math.sin(math.pi * k / 7))) for k in range(8)]
        for k in range(7):
            way = (hang[k + 1] - hang[k]).normalized()
            side = way.cross(Vector((0, 0, 1))).normalized()
            side = side if k % 2 else way.cross(side).normalized()
            half, middle = (hang[k + 1] - hang[k]).length * 0.7, (hang[k] + hang[k + 1]) / 2
            p.loop("Hardware", [middle + way * (x * half) + side * (y * 0.42) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))], 0.17, 3)
        for at in (start, end):
            p.turned("Accent", Vector((at.x, s * 3.3, at.z - 0.5)), at + Y * s * 0.1, [(0, 0.55), (0.7, 0.5), (1, 0.3)], 8)


def terraces(p, base, top, wide, tip, seed, flat=1.0, sides=10, levels=6, hanging=False, slim=False):
    """The rock of `crag` as a few big steps: each layer has a steep wall and a ledge on it. The walls are lighter and darker by
    turns, so that the layers show from far away. A `slim` one gets smoother toward its tip. It returns its rings."""
    base, top = Vector(base), Vector(top)
    long, place, dice = (top - base).length, along(base, top), random.Random(seed)
    cuts = [0.0]
    for _ in range(levels):
        cuts.append(cuts[-1] + dice.uniform(0.75, 1.25))
    cuts = [t / cuts[-1] for t in cuts]

    def reach(t, i):
        """The radius of `crag` there, and how far its ledge lies off."""
        a = TAU * i / sides
        r = wide + (tip - wide) * (t**1.2 * 0.5 + t * 0.5)
        at = Vector((math.cos(a), math.sin(a), 0)) * 1.7 + Vector((seed * 3.1, seed, t * long * 0.16))
        k = 1 + 0.6 * (0.5 - abs(noise.noise(at))) - 0.3 + 0.3 * noise.noise(at * 2.3 + Vector((0, 0, t * long * 0.25)))
        return r * k, 1.1 * noise.noise(at * 1.9) if 0 < t < 1 else 0

    rings = []
    for j in range(levels):
        low, high = cuts[j], cuts[j + 1]
        shade = (0.6 if j % 2 else 1.05) + dice.uniform(-0.08, 0.08)
        for t, upper in ((low, False), (high, True)):
            ring = []
            for i in range(sides):
                (r, up), (r0, _) = reach(t, i), reach(low, i)
                # Broken unevenly: the ledge is wide on one side and nearly gone on another.
                much = min(1, max(0, 0.5 + 1.6 * noise.noise(Vector((math.cos(TAU * i / sides) * 1.3, math.sin(TAU * i / sides) * 1.3, seed + j * 1.7)))))
                much *= 1 - 0.7 * t if slim else 1
                if hanging:
                    # It gets narrower downward: every layer sticks out at its lower end.
                    r *= 1 + (0.09 if upper else -0.07) * much
                elif t == 1:
                    r = tip * 0.4
                elif upper:
                    r += (r0 - r) * 0.7 * much if r0 > r else 0.1 * much
                a = TAU * i / sides
                point = place @ Vector((math.cos(a) * r, math.sin(a) * r * flat, t * long + up))
                FAR_PAINT[key_of(point)] = shade * dice.uniform(0.9, 1.1)
                ring.append(point)
            rings.append(ring)
    p.loft("Secondary", Matrix.Identity(4), rings)
    return rings


def snow_cap(p, rings, lows, windows=None, thick=0.32):
    """A closed layer of snow over the rings of a rock, from its lower edge to the tip. `lows` says for each column how far down it
    comes, as a place in the list of rings. `windows` lists the spots, as (column, ring), where the rock shows: with None all of it,
    and with a number only the half at that corner."""
    windows = windows or {}
    bm, count = p.mesh["Secondary"], len(lows)
    share = count // len(rings[0])
    middles = [sum(ring, Vector()) / len(ring) for ring in rings]
    axis = (middles[-1] - middles[0]).normalized()

    def spot(c, s, high):
        j = min(int(s), len(rings) - 2)
        i, f = (c % count) // share, (c % share) / share
        n = len(rings[0])
        a, b = (ring[i].lerp(ring[(i + 1) % n], f) for ring in (rings[j], rings[j + 1]))
        at = a.lerp(b, s - j)
        out = at - middles[j].lerp(middles[j + 1], s - j)
        out = (out - axis * out.dot(axis)).normalized()
        # It comes to a point.
        wide = 0.94 if s < len(rings) - 1 else 0.2
        return at + (out * wide + axis * 0.34) * high

    found, top, bottom, polygons = {}, {}, {}, []

    def corner(c, j):
        s = max(j, lows[c % count])
        name = (c % count, round(s, 3))
        if name not in found:
            edge = s == lows[c % count]
            found[name] = (c, s, thick * 0.55 if edge else thick)
        return name

    for j in range(len(rings) - 1):
        for c in range(count):
            around = [corner(c, j), corner(c + 1, j), corner(c + 1, j + 1), corner(c, j + 1)]
            if (c, j) in windows:
                # Its sides are slanted: one corner of the outer spots stays free of snow.
                gone = windows[(c, j)]
                if gone is None:
                    continue
                around.pop(gone)
            corners = []
            for name in around:
                if name not in corners:
                    corners.append(name)
            if len(corners) > 2:
                polygons.append(corners)
    polygons.append([corner(c, len(rings) - 1) for c in range(count)])
    for polygon in polygons:
        for name in polygon:
            if name not in top:
                c, s, high = found[name]
                top[name] = bm.verts.new(spot(c, s, high))
                bottom[name] = bm.verts.new(spot(c, s, -0.12))
                for v in (top[name], bottom[name]):
                    FAR_PAINT[key_of(v.co)] = "snow"
    edges = {(a, b) for polygon in polygons for a, b in zip(polygon, polygon[1:] + polygon[:1])}
    for polygon in polygons:
        bm.faces.new([top[name] for name in polygon])
        bm.faces.new([bottom[name] for name in reversed(polygon)])
    for a, b in edges:
        if (b, a) not in edges:
            bm.faces.new((top[b], top[a], bottom[a], bottom[b]))


def tongues(count, long, short, waves, seed):
    """The lower edge of the snow: `waves` rounded tongues of uneven length, as places in the list of rings."""
    dice = random.Random(seed)
    deep = [dice.uniform(0.55, 1.0) for _ in range(waves)]
    out = []
    for c in range(count):
        x = c / count * waves
        out.append(short - (short - long) * deep[int(x)] * math.sin(math.pi * (x - int(x))) ** 0.8)
    return out


def far_water(p, tree):
    """The falls follow the steps of the far rock, between low banks, and break into one round patch of foam at each landing."""
    spots = [(v.x, v.y, v.z) for v in _curve([Vector((x, z, WIDE[i])) for i, (x, _, z) in enumerate(WATER)], 2)]
    dice = random.Random(3)
    for s in (1, -1):
        found = []
        for i, (x, z, wide) in enumerate(spots):
            ahead = Vector((spots[min(i + 1, len(spots) - 1)][0] - spots[max(i - 1, 0)][0], spots[min(i + 1, len(spots) - 1)][1] - spots[max(i - 1, 0)][1]))
            ahead.normalize()
            hits = []
            # The highest rock around, also halfway to the spots before and after it, so that no ledge covers the water.
            for other in (i - 1, i, i + 1):
                x2, z2, _ = spots[min(max(other, 0), len(spots) - 1)]
                for t in (0.25, 0.5):
                    mid = Vector((x + (x2 - x) * t, 0, z + (z2 - z) * t))
                    for u in (-0.42, 0, 0.42):
                        hit = tree.ray_cast(mid + Vector((-ahead.y * u * wide, s * 30, ahead.x * u * wide)), Vector((0, -s, 0)))[0]
                        if hit:
                            hits.append(s * hit.y)
            found.append((x, z, wide, ahead, max(hits) if hits else None))
        outs = [f[4] for f in found]
        outs = [o if o is not None else next(q for q in outs[i:] + outs[::-1] if q is not None) for i, o in enumerate(outs)]
        rings = []
        for (x, z, wide, ahead, _), out in zip(found, outs):
            ring = [(-0.5, 0.02), (-0.22, 0.2), (0.22, 0.2), (0.5, 0.02), (0.35, -1.0), (-0.35, -1.0)]
            rings.append([(x - ahead.y * u * wide, s * (out + h), z + ahead.x * u * wide) for u, h in ring])
        p.loft("Glow", Matrix.Identity(4), rings)
        # The banks: rock that stands a little higher than the water on both sides.
        for side in (-1, 1):
            rings, stations = [], []
            for (x, z, wide, ahead, _), out in list(zip(found, outs))[3::2]:
                here = (x, z, wide, ahead, out, dice.uniform(0.55, 0.95), dice.uniform(0.2, 0.4))
                if stations and math.hypot(x - stations[-1][0], z - stations[-1][1]) > 3:
                    # A long fall has a ledge halfway: the bank below it stands further out.
                    last = stations[-1]
                    for t, more, up in ((0.44, last[5], last[6]), (0.5, 1.35, 0.55)):
                        x2, z2, wide2, out2 = (a + (b - a) * t for a, b in zip((last[0], last[1], last[2], last[4]), (x, z, wide, out)))
                        stations.append((x2, z2, wide2, ahead, out2, more, up))
                stations.append(here)
            for x, z, wide, ahead, out, more, up in stations:
                near, far_ = wide * 0.5 - 0.06, wide * 0.5 + more
                ring = [(near, -1.2), (near + 0.1, up), (far_, -1.2)]
                points = [Vector((x - ahead.y * u * side, s * (out + h), z + ahead.x * u * side)) for u, h in ring]
                for q in points:
                    FAR_PAINT[key_of(q)] = dice.uniform(0.62, 0.8)
                rings.append(points)
            p.loft("Secondary", Matrix.Identity(4), rings)
        for index in LANDINGS:
            # The middle ledge of this side sinks into the rock and only a torn tip of its foam would show.
            if (index, s) == (7, 1):
                continue
            x, _, z = WATER[index]
            i = min(range(len(spots)), key=lambda k: (spots[k][0] - x) ** 2 + (spots[k][1] - z) ** 2)
            place = frame((x, s * (outs[i] + 0.1), z - 0.15), X, (0, 0, 1))
            rings = []
            for share, high in ((1, -0.3), (0.94, 0.12), (0.6, 0.38), (0.2, 0.46)):
                ring = []
                for k in range(12):
                    r = share * (1.0 if k % 3 else 0.8)
                    ring.append((math.cos(TAU * k / 12) * 1.3 * r, math.sin(TAU * k / 12) * 0.85 * r, high * (-s)))
                rings.append(ring)
            p.loft("Glow", place, rings)


def far_pines(p):
    """The same pines as two simple cones each. The far rock is coarser, so one that would hang over its edge moves into the slope
    and down until its whole bottom is in it, or is left out."""
    bm = p.mesh["Secondary"]
    bm.normal_update()
    rock, wet = BVHTree.FromBMesh(bm), BVHTree.FromBMesh(p.mesh["Glow"])
    bm = p.mesh["Detail"]

    def held(q):
        """Whether rock or snow lies right under this point, or it is inside of it."""
        hit = rock.ray_cast(q + Vector((0, 0, 0.3)), Vector((0, 0, -1)), 1.1)[0]
        if hit:
            return True
        near, normal = rock.find_nearest(q)[:2]
        if (q - near).dot(normal) < 0 and rock.ray_cast(q, Vector((0, 0, 1)))[0]:
            return True
        # The drum of the knee.
        return any(abs(q.y) < half and math.hypot(q.x - KNEE.x, q.z - KNEE.z) < r + 0.25 for r, half in ((2.9, 4.5), (1.6, 4.8)))

    def hanging(at, high):
        """How many of ten points around its bottom have nothing under them."""
        return sum(not held(at + Vector((math.cos(TAU * k / 10) * 0.36 * high, math.sin(TAU * k / 10) * 0.36 * high, 0.04 * high))) for k in range(10))

    done = []
    for at, high in planted(p):
        if hanging(at, high) > 3:
            best = None
            for reach in (0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.3, 1.6):
                for k in range(16 if reach else 1):
                    for down in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
                        q = at + Vector((math.cos(TAU * k / 16) * reach, math.sin(TAU * k / 16) * reach, -down))
                        cost = reach + down
                        if (best and cost >= best[0]) or hanging(q, high) > 2:
                            continue
                        if wet.find_nearest(q + Vector((0, 0, 0.4 * high)))[3] < 0.36 * high + 0.1:
                            continue
                        # Not buried: its middle shows, and it does not melt into another one.
                        if rock.ray_cast(q + Vector((0, 0, 0.5 * high)), Vector((0, 0, 1)))[0] or any((q - o).length < 0.7 for o in done):
                            continue
                        best = (cost, q)
            if best is None:
                print("KIT far pine left out at", [round(c, 1) for c in at])
                continue
            print("KIT far pine moved", [round(c, 1) for c in at], round(best[0], 1))
            at = best[1]
        done.append(at)
        for low, top, r in ((0.04, 0.74, 0.38), (0.42, 1.1, 0.27)):
            ring = [bm.verts.new((at.x + math.cos(TAU * k / 5 + low) * r * high, at.y + math.sin(TAU * k / 5 + low) * r * high, at.z + low * high)) for k in range(5)]
            if low < 0.1:
                # Its lowest skirt reaches down to the slope, so that no sky shows under it.
                for v in ring:
                    hit = rock.ray_cast(v.co + Vector((0, 0, 0.3)), Vector((0, 0, -1)), 0.3 + 0.6 * high)[0]
                    if hit:
                        v.co.z = min(v.co.z, hit.z - 0.05)
            tip = bm.verts.new((at.x, at.y, at.z + top * high))
            for k in range(5):
                bm.faces.new((ring[k], ring[(k + 1) % 5], tip))
            bm.faces.new(ring[::-1])


def far_shin(p):
    terraces(p, (-1.2, 0, 5.0), (12.6, 0, -13.6), 5.4, 2.3, 2, 0.95, 16, 11, True)
    main, *others = [terraces(p, base, top, wide, 0.22, seed, 1.0, 16 if i == 0 else 10, 9 if i == 0 else 5, slim=True) for i, (base, top, wide, seed) in enumerate(PEAKS)]
    rock = p.mesh["Secondary"]
    bmesh.ops.recalc_face_normals(rock, faces=rock.faces)
    tree = BVHTree.FromBMesh(rock)
    far_water(p, tree)
    # Where the rock breaks through: slanted walls, some with a piece of the ledge under them.
    windows = {}
    for c, j, wide, left, right in ((1, 10, 4, 2, 3), (8, 12, 4, 1, 3), (12, 10, 4, 1, 0), (18, 12, 4, 2, 0), (24, 10, 4, 2, 3), (29, 12, 4, 1, 3)):
        windows.update({(c + k, j): left if k == 0 else right if k == wide - 1 else None for k in range(wide)})
        windows.update({(c + 1, j - 1): 3, (c + 2, j - 1): 2})
    snow_cap(p, main, tongues(32, 4.2, 8.8, 6, 5), windows)
    for i, long, short, waves in ((1, 5.2, 7.6, 4), (2, 6.4, 8.2, 3), (6, 3.4, 6.4, 4), (7, 3.6, 6.6, 4)):
        snow_cap(p, others[i - 1], tongues(20, long, short, waves, i), thick=0.26)
    far_pines(p)
    low_lug(p, ANKLE - Y * 2.9, ANKLE + Y * 2.9, 1.8, 14)


def far_foot(p):
    p.horn("Hardware", [ANKLE, (14.2, 0, -17), TIP + Vector((-0.05, 0, 0.5))], [1.5, 1.2, 0.1], 8)
    for s in (1, -1):
        low_shell(p, "Primary", [(12.6, s * 1.4, -11.9), (14.0, s * 1.7, -16), (14.8, s * 0.35, -21.2)], [(1.7, 0.8), (1.7, 0.9), (0.35, 0.2)], Y * s, 0, 1, X, KEEL, 4)
    terraces(p, (14.6, 0, -14.0), (16.6, 0, -20.0), 1.7, 0.25, 41, 1.1, 10, 4)


def far_rock(point, facing):
    """Snow, or the rock in light and dark layers with moss on its ledges."""
    much = FAR_PAINT.get(key_of(point))
    if much == "snow":
        return (1.0, 1.0, 1.0)
    if much is None:
        return 0.3
    look = tuple(c * 0.95 * much for c in ROCK)
    return mix(look, (0.075, 0.11, 0.05), max(0, min(0.5, (facing.z - 0.5) * 1.4)) if point.z < 10 else 0)


def light(objects):
    """What every mech carries."""
    p = Part("ColossusQuadLeg", (40, 18, 43), seed=5)
    # The faces are big, so also the big ones that nobody sees have to go, and it has to look harder for them.
    p.rays, p.keeps = 3000, 4.0
    for name, make in (("Thigh", far_thigh), ("Shin", far_shin), ("Foot", far_foot)):
        with p.piece(name):
            make(p)
    return instead(objects, p, {"Secondary": far_rock, "Glow": water_paint})
