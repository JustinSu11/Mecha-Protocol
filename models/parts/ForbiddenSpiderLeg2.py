"""Set World's End: a black claw that crushes a small world. Its crust is broken, and the core burns in the gaps.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect."""

import math
import random

import bmesh
import numpy as np
from mathutils import Matrix, Vector

from kit.fine import between, blend, grain
from kit.kit import Part
from kit.scratch import burn, lug, rim, rock, share, wander
from kit.shell import KEEL, SQUARE, shell

GRADE = "Forbidden"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 15000
# Black lacquer, the brightest stone of the world, gold, black steel and dark steel.
COLORS = ("#1d2028", "#c9ccc4", "#a5813f", "#0f1013", "#3b3f4a")
GLOW = "#ffc9a8"
# Metal would make the sea and the land dark.
MATERIALS = {"Secondary": "SmoothPlastic"}

TAU = math.tau
X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))
# The joints of a spider leg, as in src/shared/LegSkin.luau.
ANKLE, TIP = Vector((12, 0, -13.2)), Vector((14, 0, -19.97))
WORLD, SIZE = Vector((0.4, 0, 8.6)), 5.75
SUN = Vector((-0.75, 0.5, 0.45)).normalized()


def mix(a, b, t):
    t = max(0, min(1, t))
    return tuple(p + (q - p) * t for p, q in zip(a, b, strict=True))


def world(point, facing):
    """Dark sea, brown land and thin clouds. The broken edges of the crust are rock that gets hot toward the core."""
    way = point - WORLD
    r = way.length
    if facing.dot(way) < 0.8 * r:
        return mix((0.16, 0.12, 0.1), (1, 0.16, 0.03), (5.4 - r) / 1.0)
    way /= r
    high = 0.7 * wander(way, 1.9) + 0.3 * wander(way, 5)
    look = mix((0.03, 0.27, 0.4), mix((0.42, 0.3, 0.16), (1, 0.8, 0.5), (high - 0.5) * 6), (high - 0.485) / 0.03)
    look = mix(look, (1, 1, 1), (wander(way + Vector((9, 0, 4)), 2.6) - 0.62) * 4)
    return tuple(c * (0.28 + 0.72 * max(0, min(1, 0.65 + 0.9 * way.dot(SUN)))) for c in look)


def crack(point):
    """Thin lines where the crust burst. They only run through some regions."""
    way = (point - WORLD).normalized()
    wide = 0.018 * max(0, min(1, (wander(way + Vector((5, 2, 0)), 1.5) - 0.5) / 0.12))
    line = wander(way + 0.12 * Vector((wander(way, 9), wander(way, 8), 0)), 3.4) - 0.5
    return wide - line - 0.001, wide + line - 0.001


def heat(point, _facing):
    """The core has dark crusts that swim on it. The light on the blade is even."""
    r = (point - WORLD).length
    if r > 5.1:
        # The cracks in the crust are redder than the light on the blade.
        return (1.0, 0.5, 0.34) if r < 7.5 and point.x < 5.8 else (1.0, 0.92, 0.88)
    hot = max(0, min(1, (wander(point, 1.1) - 0.36) / 0.26))
    return 0.5 + 0.5 * hot, 0.08 + 0.6 * hot**1.6, 0.03 + 0.5 * hot**2.6


SHADES = {"Secondary": world, "Glow": heat}


def rough(points):
    """Four sizes of noise on top of each other, as on a real coast."""
    return 0.52 * grain(points) + 0.27 * grain(points, 2.1) + 0.14 * grain(points, 4.3) + 0.07 * grain(points, 8.7)


def fine_world(points, facing, _base):
    """The world close up: coasts, dry highlands, thin clouds and cities on the night side. The broken edges show their layers."""
    way = points - np.array(WORLD)
    r = np.linalg.norm(way, axis=1)
    d = way / r[:, None]
    ground = rough(d * 1.7 + 4)
    land = between(0.485, 0.5, ground)
    lit = d @ np.array(SUN)
    day = between(-0.85, 0.3, lit)
    hills = 0.7 + 0.6 * rough(d * 7 + 31)
    sea = blend((0.03, 0.05, 0.07), (0.1, 0.36, 0.5), day)
    dry = blend((0.42, 0.34, 0.2), (0.95, 0.78, 0.55), between(0.55, 0.66, ground)) * hills[:, None]
    found = blend(sea, blend((0.03, 0.03, 0.03), dry, day), land)
    cloud = between(0.52, 0.72, rough(d * 3.2 + 9)) * 0.6
    found = blend(found, blend((0.04, 0.04, 0.045), (0.8, 0.8, 0.8), day), cloud)
    cities = between(0.52, 0.66, grain(d, 13)) * land * (1 - day)
    found = blend(found, (1, 0.8, 0.45), cities)
    layers = grain(np.stack([r * 5, d[:, 0] * 2, d[:, 1] * 2], 1))
    hot = between(0.75, 0.1, (r - 3.2) / 2.6 + 0.35 * (rough(points * 1.3) - 0.5))
    edge = blend(blend((0.08, 0.07, 0.075), (0.27, 0.22, 0.2), layers), (1, 0.2, 0.05), hot)
    outside = (facing * d).sum(1) > 0.8
    return np.where(outside[:, None], found, edge)


def fine_heat(points, _facing, base):
    """Dark crusts swim on the core, and bright veins run between them."""
    core = np.linalg.norm(points - np.array(WORLD), axis=1) < 5.1
    much = 0.55 * grain(points, 0.9) + 0.45 * grain(points, 2.3)
    lava = blend((0.5, 0.09, 0.03), (1, 0.4, 0.2), between(0.35, 0.65, much))
    lava = blend(lava, (1, 0.95, 0.9), between(0.1, 0, np.abs(much - 0.5)) * 0.9)
    return np.where(core[:, None], lava, base)


FINE = {"Secondary": (fine_world, 19500), "Glow.Thigh": (fine_heat, 19500)}


def crust(p, dice):
    """An even spread of plates. Each is a piece of a ball, cut halfway to its neighbors and hollow inside, a little off its place."""
    count = 26
    seeds = []
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        a = i * 2.39996 + dice.uniform(-0.35, 0.35)
        wide = math.sqrt(1 - z * z)
        seeds.append(Vector((math.cos(a) * wide, math.sin(a) * wide, z + dice.uniform(-0.1, 0.1))).normalized())
    # Five plates are gone, so everybody sees into the fire.
    gone = [max(seeds, key=Vector(way).dot) for way in ((0.1, 1, 0.3), (0.1, -1, 0.3), (0.35, 0.2, 1), (1, -0.1, 0.4), (-0.5, -0.6, 0.6))]
    for seed in seeds:
        if seed in gone:
            continue
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=SIZE)
        cuts = [(Vector(), (other - seed).normalized()) for other in seeds if other != seed and (other - seed).length < 1.25]
        cuts.append((seed * SIZE * (0.6 + 0.1 * dice.random()), -seed))
        for at, way in cuts:
            everything = bm.verts[:] + bm.edges[:] + bm.faces[:]
            cut = bmesh.ops.bisect_plane(bm, geom=everything, plane_co=at, plane_no=way, clear_outer=True)
            edges = [e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if edges:
                bmesh.ops.contextual_create(bm, geom=edges)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        # The world comes apart at the top and in front. To the sides there is no room in the block.
        apart = max(0, min(1, seed.x * 0.8 + seed.z * 0.45 + 0.2))
        lift = seed * 0.1 + Vector((seed.x, 0, seed.z)) * apart * dice.uniform(0.7, 1.9)
        middle = seed * SIZE * 0.85
        made = {v: p.mesh["Secondary"].verts.new(WORLD + lift + middle + (v.co - middle) * 0.86) for v in bm.verts}
        for f in bm.faces:
            p.mesh["Secondary"].faces.new([made[v] for v in f.verts])
        bm.free()


def claw(p, base, start):
    """Four fingers that hold the world, each with two joints and a gold nail."""
    base = Vector(base)
    ahead = (WORLD - base).normalized()
    aside = ahead.cross(Y).normalized()
    for i in range(4):
        a = start + TAU * i / 4
        out = aside * math.cos(a) + Y * math.sin(a)
        wide = ahead.cross(out).normalized()

        def at(turn, over, out=out):
            return WORLD + (out * math.sin(turn) - ahead * math.cos(turn)) * (SIZE + over * 0.85)

        back = out * math.sin(0.75) - ahead * math.cos(0.75)
        shell(p, "Primary", [at(0.42, 0.5), at(0.75, 1.0), at(1.12, 0.8)], [(1.0, 0.6), (1.2, 0.8), (0.9, 0.5)], back, 0, 1, wide, KEEL)
        joint = at(1.16, 0.75)
        p.turned("Hardware", joint - wide, joint + wide, [(0, 0.4), (0.1, 0.62), (0.9, 0.62), (1, 0.4)], 16)
        shell(p, "Detail", [at(1.2, 0.8), at(1.4, 0.85), at(1.6, 0.35)], [(0.85, 0.6), (0.95, 0.7), (0.35, 0.3)], out, 0, 1, wide, KEEL)
        p.horn("Accent", [at(1.52, 0.7), at(1.7, 0.5), at(1.86, -0.1)], [0.42, 0.32, 0.03], 8)
    p.turned("Hardware", base - ahead * 0.3, WORLD - ahead * (SIZE + 0.15), [(0, 1.7), (0.3, 2.5), (0.8, 2.9), (1, 2.2)], 24)
    ring = WORLD - ahead * (SIZE + 0.7)
    p.turned("Accent", ring - ahead * 0.35, ring + ahead * 0.25, rim(2.4, 2.8, 0.6, 0.1), 32)


def thigh(p, dice):
    p.turned("Hardware", (-15, 0, 0), (-11.8, 0, 0), [(0, 4.6), (0.25, 4.6), (0.35, 3.7), (1, 3.1)], 28)
    lug(p, (-10.8, -3.8, 0.3), (-10.8, 3.8, 0.3), 2.6)
    p.horn("Hardware", [(-10.8, 0, 0.3), (-7.6, 0, 3.6), (-5.6, 0, 5.4)], [2.3, 2.0, 1.4], 12)
    claw(p, (-6.6, 0, 4.4), 0.62)
    crust(p, dice)
    burn(p, ["Secondary"], "Glow", crack, lambda point: (point - WORLD).length > SIZE - 0.15 and min(crack(point)) > -0.03, 0.42)
    p.ball("Glow", WORLD, 4.8, 48)
    for start, end in ((0, 0.47), (0.5, 1)):
        shell(p, "Primary", [(-12.6, 0, 3.0), (-9.6, 0, 6.0), (-6.6, 0, 8.0)], [(2.6, 1.2), (3.6, 2.0), (3.0, 1.5), (2.0, 1.0)], (-0.6, 0, 1), start, end, Y, SQUARE)
    shell(p, "Detail", [(-11.0, 0, -2.4), (-8.2, 0, 0.4), (-5.6, 0, 1.6)], [(2.0, 0.9), (2.7, 1.3), (1.6, 0.8)], (0.6, 0, -1), 0, 1, Y, KEEL)


def shin(p, _dice):
    """The hook: a spine of black steel under long blades, with a line of fire on both sides."""
    claw(p, (5.9, 0, 3.0), 0.95)
    p.horn("Hardware", [(5.2, 0, 3.8), (9.0, 0, -2.6), (11.4, 0, -9), ANKLE], [2.1, 1.6, 1.3, 1.2], 12)
    for start, end in ((0, 0.34), (0.37, 0.68), (0.71, 1)):
        shell(p, "Primary", [(7.6, 0, 4.6), (12.1, 0, -2.4), (13.1, 0, -12.6)], [(2.4, 1.2), (3.3, 2.1), (2.9, 1.8), (1.7, 1.0)], (1, 0, 0.42), start, end, Y, KEEL)
    for s in (1, -1):
        shell(p, "Detail", [(6.4, s * 2.0, 0.8), (9.6, s * 2.2, -5.4), (11.4, s * 1.6, -12)], [(1.3, 0.6), (1.7, 0.9), (1.0, 0.5)], (0, s, 0), 0, 1, (1, 0, 0.4), KEEL)
        p.horn("Glow", [(7.7, s * 2.95, 0.2), (10.3, s * 3.1, -5.4), (11.7, s * 2.3, -11.4)], [0.08, 0.16, 0.05], 6)
        p.horn("Accent", [(8.6, s * 2.3, 2.6), (12.2, s * 2.3, -3.4), (13.2, s * 1.5, -11.6)], [0.16, 0.2, 0.12], 7)
    lug(p, ANKLE - Y * 2.5, ANKLE + Y * 2.5, 1.6)


def foot(p, _dice):
    shell(p, "Primary", [(13.0, 0, -12.4), (14.2, 0, -16), (14.1, 0, -19.9)], [(1.6, 0.9), (1.5, 0.8), (0.2, 0.15)], X, 0, 1, Y, KEEL)
    shell(p, "Detail", [(10.8, 0, -13), (12.4, 0, -16.4), (13.9, 0, -19.7)], [(1.3, 0.6), (1.2, 0.7), (0.2, 0.12)], (-1, 0, -0.3), 0, 1, Y, KEEL)
    p.horn("Hardware", [ANKLE, (13.4, 0, -16.6), TIP], [1.1, 0.8, 0.04], 10)


def rubble():
    """The belt of rubble around the world, and its small moon. The game turns it."""
    p = Part("WorldRing", (20, 20, 4), seed=4)
    dice = random.Random(17)
    for i in range(300):
        a, r = i * 2.39996, dice.uniform(7.7, 8.7) if i % 4 else dice.uniform(7.0, 9.6)
        size = 0.14 + 0.4 * dice.random() ** 3
        place = Matrix.Translation((math.cos(a) * r, math.sin(a) * r, dice.uniform(-0.2, 0.2)))
        rock(p, "Secondary", place, (size * 1.3, size, size * 0.8), i, 0)
    rock(p, "Secondary", Matrix.Translation((6.4, 6.4, 1.7)), (0.75, 0.72, 0.7), 99, 2)
    return loose(p, "#948678")


def trail():
    """Pieces of the crust that hang in the air over the blade, on their way down. The game lets them float."""
    p = Part("WorldTrail", (30, 14, 40), seed=6)
    dice = random.Random(29)
    path = [Vector(q) for q in ((5, 0, 13.0), (10.4, 0, 7.6), (13.9, 0, 0.6), (15.2, 0, -7), (15.4, 0, -14))]
    for i in range(26):
        u = (i + 0.5) / 26 * (len(path) - 1)
        at = path[int(u)].lerp(path[int(u) + 1], u % 1)
        at += Vector((dice.uniform(-0.2, 1.6), dice.uniform(-2.6, 2.6), dice.uniform(-1, 1)))
        size = (0.26 + 0.7 * dice.random() ** 2.2) * (1 - 0.4 * i / 26)
        rock(p, "Secondary", Matrix.Translation(at), (size * 1.25, size, size * 0.8), 200 + i, 1)
    return loose(p, "#5a524e")


def loose(p, color):
    """Bare rock in one color, whatever the crust is painted with."""
    p.bevel = 0
    objects = p.finish()[0]
    for o in objects:
        points = o.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        for corner in points.data:
            corner.color = (*share(color, COLORS[1]), 1)
    return objects


# What the game turns around the world, and what floats over the blade.
EFFECTS = {"WorldRing": rubble, "WorldTrail": trail}


def build():
    p = Part("ForbiddenSpiderLeg2", (30, 12, 40), seed=12)
    p.bevel = 0.05
    p.raw = ("Secondary.Thigh", "Accent.Thigh", "Accent.Shin")
    dice = random.Random(21)
    for name, make in (("Thigh", thigh), ("Shin", shin), ("Foot", foot)):
        with p.piece(name):
            make(p, dice)
    return p
