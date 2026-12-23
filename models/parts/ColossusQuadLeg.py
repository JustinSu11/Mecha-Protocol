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
from kit.kit import Part, along
from kit.scratch import lug, wander
from kit.shell import KEEL, SQUARE, shell

GRADE = "Colossus"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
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


def build():
    p = Part("ColossusQuadLeg", (40, 18, 43), seed=5)
    p.bevel = 0.05
    p.raw = ("Secondary.Shin", "Secondary.Foot")
    for name, make in (("Thigh", thigh), ("Shin", shin), ("Foot", foot)):
        with p.piece(name):
            make(p)
    return p
