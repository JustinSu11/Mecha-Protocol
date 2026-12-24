"""Set World's End: a black claw that crushes a small world. Its crust is broken, and the core burns in the gaps.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect."""

import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from kit.fine import between, blend, grain
from kit.kit import CREASE, Part, _curve, _turn_out, along
from kit.scratch import burn, lug, rim, rock, share, wander
from kit.shell import EDGE, KEEL, SQUARE
from kit.shell import shell as fine_shell

GRADE = "Forbidden"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 10250
# Black lacquer, the brightest stone of the world, gold, black steel and dark steel.
COLORS = ("#1d2028", "#c9ccc4", "#a5813f", "#0f1013", "#3b3f4a")
GLOW = "#ffc4c4"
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


class Skin:
    """The surface of a shell, to lay plates and edges on. It takes the same path and sizes as `shell`. A spot on it is a share of
    the length, a place on the cut (0 is the first corner of its section, 1 the second) and how many studs it lies over the shell."""

    def __init__(self, points, sizes, out, side, section):
        self.path = _curve([Vector(q) for q in points], 6)
        self.sizes, self.out, self.side, self.section = sizes, Vector(out), Vector(side), section
        self.long = sum((b - a).length for a, b in zip(self.path, self.path[1:]))

    def along(self, t):
        x = min(max(t, 0), 1) * (len(self.path) - 1)
        i = min(int(x), len(self.path) - 2)
        return self.path[i].lerp(self.path[i + 1], x - i)

    def cut(self, t):
        """The corners of the section there, in studs."""
        x = min(max(t, 0), 1) * (len(self.sizes) - 1)
        i = min(int(x), len(self.sizes) - 2)
        f = (x - i) ** 2 * (3 - 2 * (x - i))
        a, b = (p + (q - p) * f for p, q in zip(self.sizes[i], self.sizes[i + 1], strict=True))
        return [Vector((u * a, v * b)) for u, v in self.section]

    def at(self, t, k, up=0.0):
        corners = self.cut(t)
        i = min(int(k + 1e-6), len(corners) - 2)
        spot = corners[i].lerp(corners[i + 1], k - i)

        def outside(j):
            way = (corners[j + 1] - corners[j]).normalized()
            return Vector((-way.y, way.x))

        over = outside(i)
        if abs(k - i) < 1e-6 and i > 0:
            # On a corner it lies over both sides.
            both = outside(i - 1) + over
            over = both * (2 / both.length_squared)
        spot += over * up
        ahead = (self.along(t + 0.02) - self.along(t - 0.02)).normalized()
        ridge = ahead.cross(self.side).normalized()
        ridge = ridge if ridge.dot(self.out) > 0 else -ridge
        return self.along(t) + self.side * spot.x + ridge * spot.y

    def bends(self, start, end):
        """In how many straight pieces the far model follows it. Plates and edges use the same ones, so nothing sinks in."""
        first, last = (self.along(t + 0.05) - self.along(t - 0.05) for t in (start, end))
        return 3 if (end - start) * self.long > 7 or first.angle(last) > 0.6 else 2

    def studs(self, t, k):
        """How many studs one step of the cut is there."""
        corners = self.cut(t)
        i = min(int(k), len(corners) - 2)
        return (corners[i + 1] - corners[i]).length


def shell(p, channel, points, sizes, out, start, end, side, section):
    """The shell of the kit. The far model gets the same one with as few rings as its curve needs."""
    if not p.low:
        return fine_shell(p, channel, points, sizes, out, start, end, side, section)
    skin = Skin(points, sizes, out, side, section[:6])
    edge = min(EDGE / skin.long, (end - start) / 4)
    inner = skin.bends(start, end) - 1
    middle = [start + edge + (end - start - 2 * edge) * i / (inner + 1) for i in range(inner + 2)]
    rings = [[skin.at(t, k, -shrink) for k in range(6)] for t, shrink in ((start, EDGE), *((t, 0) for t in middle), (end, EDGE))]
    p.loft(channel, Matrix.Identity(4), rings)


def sheet(bm, rows, rim_only=False):
    """A skin over rows of points that looks away from the shell."""
    made = [[bm.verts.new(q) for q in row] for row in rows]
    for j, (a, b) in enumerate(zip(made, made[1:])):
        for i in range(len(a) - 1):
            if rim_only and 1 < j < len(made) - 3 and 1 < i < len(a) - 3:
                continue
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))


def plate(p, channel, skin, start, end, left, right, up, low=-0.05, edge=0.1, steps=1, vent=None, covered=False):
    """A plate with cut edges that lies on a shell, from `start` to `end` and between two places on its cut. `vent` is an opening in
    it: from, to, left and right. Of a `covered` one only the rim gets built, because another plate lies on it."""
    middle = (start + end) / 2
    across = [(left, low), (left + edge / skin.studs(middle, left), up)]
    across += [(k, up) for k in range(math.ceil(left + 0.08), math.floor(right - 0.08) + 1)]
    if vent:
        across += [(vent[2], up), (vent[2] + 0.02, 0.02), (vent[3] - 0.02, 0.02), (vent[3], up)]
    across += [(right - edge / skin.studs(middle, right - 0.01), up), (right, low)]
    d = edge / skin.long
    ahead = [(start, low), *((start + d + (end - start - 2 * d) * i / steps, up) for i in range(steps + 1)), (end, low)]
    if vent:
        ahead[2:-2] = [(vent[0], up), (vent[0] + 0.01, 0.02), (vent[1] - 0.01, 0.02), (vent[1], up)]
    rows = []
    for t, high in ahead:
        row = []
        for k, over in across:
            both = min(high, over)
            if vent and both == 0.02 and max(high, over) == up:
                both = up
            row.append(skin.at(t, k, both))
        rows.append(row)
    if skin.side.cross(skin.along(end) - skin.along(start)).dot(skin.out) < 0:
        rows.reverse()
    sheet(p.trim.mesh[channel], rows, covered)


def edging(p, skin, start, end, left, right, steps=1):
    """A gold edge 0.2 studs wide. The far model gets it as a bead with two sides."""
    if not p.low:
        return plate(p, "Accent", skin, start, end, left, right, 0.09, edge=0.05, steps=steps)
    if right - left > 1:
        rows = [[skin.at(t, k, up) for k in (left, 2, 3, right)] for t, up in ((start, 0), ((start + end) / 2, 0.1), (end, 0))]
    else:
        rows = [[skin.at(start + (end - start) * i / steps, k, up) for k, up in ((left, 0), ((left + right) / 2, 0.1), (right, 0))] for i in range(steps + 1)]
    if skin.side.cross(skin.along(end) - skin.along(start)).dot(skin.out) < 0:
        rows.reverse()
    sheet(p.trim.mesh["Accent"], rows)


def armor(p, points, sizes, out, start, end, side, section):
    """A black shell with a thin gold edge all around it. Gives its surface back, to lay more on."""
    shell(p, "Primary", points, sizes, out, start, end, side, section)
    skin = Skin(points, sizes, out, side, section)
    d = 0.2 / skin.long
    low = 1.04 if section is KEEL else 1.3
    wide = 0.24 / skin.studs((start + end) / 2, low)
    for t in (start + d, end - 2.1 * d):
        edging(p, skin, t, t + 1.1 * d, low, 5 - low)
    for left in (low, 5 - low - wide):
        edging(p, skin, start + 1.6 * d, end - 1.6 * d, left, left + wide, skin.bends(start, end) if p.low else 4)
    return skin


def rivets(p, skin, start, end, places, count, r=0.13):
    """Rows of rivets along a shell. The far model has every second one."""
    for i in range(0, count, 2 if p.low else 1):
        t = start + (end - start) * (i + 0.5) / count
        for k in places:
            stud(p, skin.at(t, k), skin.at(t, k, 1) - skin.at(t, k), r, 0.12, 5 if p.low else 7)


def stud(p, foot, out, r, high, sides):
    """The head of a rivet or a bolt, without the side that nobody sees."""
    place = along(foot, foot + out)
    bm, rings = p.trim.mesh["Detail"], []
    for wide, up in ((1, -0.05), (0.62, high)) if p.low else ((1, -0.05), (1, high * 0.7), (0.62, high)):
        rings.append([bm.verts.new(place @ Vector((math.cos(TAU * i / sides) * r * wide, math.sin(TAU * i / sides) * r * wide, up))) for i in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    bm.faces.new(rings[-1])


def lugs(p, spot, base, way, r):
    """The two ears that hold the end of a piston, with their pin. They stand at `base`, in the metal below."""
    spot, base, way = Vector(spot), Vector(base), Vector(way).normalized()
    out = (spot - base).normalized()
    ahead = way.cross(out).normalized()
    for s in (1, -1):
        rings = []
        for off in (r * 1.1, r * 1.75):
            outline = [(-r * 1.6, 0), (-r * 0.8, 1), (r * 0.8, 1), (r * 1.6, 0)]
            rings.append([tuple(base + ahead * x + (spot + out * r * 0.95 - base) * y + way * s * off) for x, y in outline])
        p.trim.loft("Hardware", Matrix.Identity(4), rings)
    p.trim.turned("Detail", spot - way * r * 2.05, spot + way * r * 2.05, [(0, r * 0.62), (1, r * 0.62)], 5 if p.low else 10)


def piston(p, a, b, r, way, bases):
    """A cylinder and a rod between two pairs of lugs."""
    a, b = Vector(a), Vector(b)
    m = a.lerp(b, 0.62)
    sides = 7 if p.low else 18
    long = (m - a).length
    barrel = [(0, r * 0.6), (0.6 * r / long, r), (1 - 0.7 * r / long, r), (1, r * 0.8)]
    p.trim.turned("Detail", a, m, barrel[1::2] if p.low else barrel, sides)
    p.trim.turned("Accent", a.lerp(m, 0.84), a.lerp(m, 0.9), [(0, r * 1.2), (1, r * 1.2)] if p.low else [(0, r * 0.95), (0.1, r * 1.16), (0.9, r * 1.16), (1, r * 0.95)], sides)
    p.trim.turned("Detail", m, b, [(0, r * 0.52), (1, r * 0.52)], sides - 2)
    if not p.low:
        p.trim.turned("Detail", b - way * r, b + way * r, [(0, r * 0.8), (1, r * 0.8)], sides)
    for spot, base in ((a, bases[0]), (b, bases[1])):
        lugs(p, spot, base, way, r)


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
        finger = [at(0.42, 0.5), at(0.75, 1.0), at(1.12, 0.8)], [(1.0, 0.6), (1.2, 0.8), (0.9, 0.5)], back
        shell(p, "Primary", *finger, 0, 1, wide, KEEL)
        skin = Skin(*finger, wide, KEEL)
        edging(p, skin, 0.84, 0.9, 1.04, 3.96)
        if not p.low:
            rivets(p, skin, 0.3, 0.8, (1.4, 3.6), 4, 0.1)
        joint = at(1.16, 0.75)
        p.turned("Hardware", joint - wide, joint + wide, [(0, 0.4), (0.1, 0.62), (0.9, 0.62), (1, 0.4)], 16)
        shell(p, "Detail", [at(1.2, 0.8), at(1.4, 0.85), at(1.6, 0.35)], [(0.85, 0.6), (0.95, 0.7), (0.35, 0.3)], out, 0, 1, wide, KEEL)
        p.horn("Accent", [at(1.52, 0.7), at(1.7, 0.5), at(1.86, -0.1)], [0.42, 0.32, 0.03], 8)
    p.turned("Hardware", base - ahead * 0.3, WORLD - ahead * (SIZE + 0.15), [(0, 1.7), (0.3, 2.5), (0.8, 2.9), (1, 2.2)], 32)
    ring = WORLD - ahead * (SIZE + 0.7)
    p.turned("Accent", ring - ahead * 0.16, ring + ahead * 0.16, rim(2.4, 3.02, 0.32, 0.06), 32)


def thigh(p, dice):
    # The mount: a flange in two steps, a ring of bolts on each side, and a hub that sits in its recess.
    steps = [(0, 1.7), (0.09, 1.9), (0.09, 3.5), (0, 3.7), (0, 4.45), (0.05, 4.6), (0.22, 4.6), (0.26, 4.45), (0.26, 3.95), (0.42, 3.95), (0.46, 3.6), (1, 3.1)]
    p.turned("Hardware", (-15, 0, 0), (-11.8, 0, 0), steps, 32)
    p.trim.turned("Accent", (-14.07, 0, 0), (-13.87, 0, 0), [(0, 3.9), (0.1, 4.08), (0.9, 4.08), (1, 3.9)], 16 if p.low else 32)
    for face, r, count in ((along((-14.17, 0, 0), (0, 0, 0)), 4.24, 12), (along((-14.72, 0, 0), (-16, 0, 0)), 2.7, 8)):
        for i in range(count):
            a = TAU * (i + 0.5) / count
            foot = face @ Vector((math.cos(a) * r, math.sin(a) * r, 0))
            stud(p, foot, face.to_3x3() @ Vector((0, 0, 1)), 0.22, 0.2, 6)
    lug(p, (-10.8, -3.8, 0.3), (-10.8, 3.8, 0.3), 2.6)
    p.horn("Hardware", [(-10.8, 0, 0.3), (-7.6, 0, 3.6), (-5.6, 0, 5.4)], [2.3, 2.0, 1.4], 12)
    claw(p, (-6.6, 0, 4.4), 0.62)
    if p.low:
        # The far model gets the world of the whole one, with fewer points.
        return thigh_armor(p)
    crust(p, dice)
    burn(p, ["Secondary"], "Glow", crack, lambda point: (point - WORLD).length > SIZE - 0.15 and min(crack(point)) > -0.03, 0.42)
    p.ball("Glow", WORLD, 4.8, 48)
    thigh_armor(p)


def thigh_armor(p):
    top = [(-12.6, 0, 3.0), (-9.6, 0, 6.0), (-6.6, 0, 8.0)], [(2.6, 1.2), (3.6, 2.0), (3.0, 1.5), (2.0, 1.0)], (-0.6, 0, 1)
    skin = armor(p, *top, 0, 0.47, Y, SQUARE)
    rivets(p, skin, 0.06, 0.43, (0.82, 4.18), 6)
    plate(p, "Detail", skin, 0.07, 0.42, 2.06, 2.94, 0.08, steps=2, covered=True)
    plate(p, "Primary", skin, 0.095, 0.395, 2.1, 2.9, 0.27, vent=(0.17, 0.33, 2.24, 2.76))
    for i in range(4):
        t = 0.186 + 0.036 * i
        rows = [[skin.at(t + ahead, k, up) for k in (2.25, 2.75)] for ahead, up in ((0, 0.03), (0.004, 0.22), (0.02, 0.17), (0.026, 0.03))]
        sheet(p.trim.mesh["Detail"], rows)
    skin = armor(p, *top, 0.5, 1, Y, SQUARE)
    rivets(p, skin, 0.55, 0.96, (0.82, 4.18), 6)
    plate(p, "Detail", skin, 0.565, 0.935, 2.06, 2.94, 0.08, steps=2, covered=True)
    for start, end in ((0.585, 0.735), (0.76, 0.915)):
        plate(p, "Primary", skin, start, end, 2.1, 2.9, 0.27)
    shell(p, "Detail", [(-11.0, 0, -2.4), (-8.2, 0, 0.4), (-5.6, 0, 1.6)], [(2.0, 0.9), (2.7, 1.3), (1.6, 0.8)], (0.6, 0, -1), 0, 1, Y, KEEL)
    for s in (1, -1):
        piston(p, (-8.6, s * 1.5, -1.85), (-4.4, s * 1.5, 1.9), 0.36, Y, ((-9.5, s * 1.5, -1.0), (-5.0, s * 1.4, 3.0)))


def shin(p, _dice):
    """The hook: a spine of black steel under long blades, with a line of fire on both sides."""
    claw(p, (5.9, 0, 3.0), 0.95)
    p.horn("Hardware", [(5.2, 0, 3.8), (9.0, 0, -2.6), (11.4, 0, -9), ANKLE], [2.1, 1.6, 1.3, 1.2], 12)
    front = [(7.6, 0, 4.6), (12.1, 0, -2.4), (13.1, 0, -12.6)], [(2.4, 1.2), (3.3, 2.1), (2.9, 1.8), (1.7, 1.0)], (1, 0, 0.42)
    for start, end in ((0, 0.34), (0.37, 0.68), (0.71, 1)):
        skin = armor(p, *front, start, end, Y, KEEL)
        rivets(p, skin, start + 0.03, end - 0.03, (1.19, 3.81), 8)
        # Two plates with a groove between them, and the gold line lies in it.
        plate(p, "Detail", skin, start + 0.04, end - 0.05, 1.3, 3.7, 0.08, steps=2)
        for left, right in ((1.35, 1.99), (3.01, 3.65)):
            plate(p, "Primary", skin, start + 0.052, end - 0.062, left, right, 0.27, steps=2)
        plate(p, "Accent", skin, start + 0.05, end - 0.045, 2.36, 2.64, 0.14, low=0.05, edge=0.05, steps=2)
    piston(p, (5.0, 0, 0.2), (9.5, 0, -8.2), 0.5, Y, ((6.2, 0, 1.4), (10.9, 0, -8.0)))
    for s in (1, -1):
        blade = [(6.4, s * 2.0, 0.8), (9.6, s * 2.2, -5.4), (11.4, s * 1.6, -12)], [(1.3, 0.6), (1.7, 0.9), (1.0, 0.5)], (0, s, 0)
        shell(p, "Detail", *blade, 0, 1, (1, 0, 0.4), KEEL)
        skin = Skin(*blade, (1, 0, 0.4), KEEL)
        for start, end in ((0.07, 0.34), (0.37, 0.64), (0.67, 0.93)):
            plate(p, "Primary", skin, start, end, 1.3, 1.86, 0.14, steps=2)
        rivets(p, skin, 0.07, 0.93, (1.15,), 14, 0.1)
        p.horn("Glow", [(7.7, s * 2.95, 0.2), (10.3, s * 3.1, -5.4), (11.7, s * 2.3, -11.4)], [0.08, 0.16, 0.05], 6)
        p.horn("Accent", [(8.6, s * 2.3, 2.6), (12.2, s * 2.3, -3.4), (13.2, s * 1.5, -11.6)], [0.16, 0.2, 0.12], 7)
    lug(p, ANKLE - Y * 2.5, ANKLE + Y * 2.5, 1.6)


def foot(p, _dice):
    blade = [(13.0, 0, -12.4), (14.2, 0, -16), (14.1, 0, -19.9)], [(1.6, 0.9), (1.5, 0.8), (0.2, 0.15)], X
    shell(p, "Primary", *blade, 0, 1, Y, KEEL)
    skin = Skin(*blade, Y, KEEL)
    # Its ridge already touches the side of the block, so the plates only lie on its flanks.
    for left, right in ((1.33, 1.75), (3.25, 3.67)):
        plate(p, "Detail", skin, 0.2, 0.62, left - 0.08, right + 0.08, 0.06, steps=2, covered=True)
        plate(p, "Primary", skin, 0.22, 0.6, left, right, 0.16, steps=2)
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


class Leg(Part):
    """The leg and its trim, which lies on the shells as open skins. The far model is a `low` leg from the same code, with fewer sides."""

    def __init__(self, low=False):
        super().__init__("ForbiddenSpiderLeg2", (30, 12, 40), seed=12)
        self.low, self.trim, self.rows = low, Part(self.name, self.size, 12), {}
        self.bevel = 0 if low else 0.05
        self.raw = ("Secondary.Thigh", "Accent.Thigh", "Accent.Shin")
        dice = random.Random(21)
        for name, make in (("Thigh", thigh), ("Shin", shin), ("Foot", foot)):
            with self.piece(name), self.trim.piece(name):
                make(self, dice)

    def turned(self, channel, a, b, profile, sides=24):
        widest = max(r for _, r in profile)
        if self.low:
            if widest < 0.22:
                return
            sides = min(sides, max(6, round((8.4 if widest > 4 else 6.6) * math.sqrt(widest))))
            if widest < 0.7:
                profile = [(0, widest), (1, widest)]
        super().turned(channel, a, b, profile, sides)

    def horn(self, channel, points, radii, sides=12, flat=1.0, wide=None):
        if not self.low:
            return super().horn(channel, points, radii, sides, flat, wide)
        path = [Vector(q) for q in points] if channel == "Accent" and max(radii) > 0.3 else _curve([Vector(q) for q in points], 2)
        rings = []
        for i, spot in enumerate(path):
            x = i / (len(path) - 1) * (len(radii) - 1)
            k = min(int(x), len(radii) - 2)
            r = radii[k] + (radii[k + 1] - radii[k]) * (x - k)
            ahead = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            u = ahead.cross(Y if abs(ahead.y) < 0.9 else X).normalized()
            v = ahead.cross(u)
            n = max(5, sides * 2 // 3)
            rings.append([tuple(spot + (u * math.cos(TAU * j / n) + v * math.sin(TAU * j / n)) * r) for j in range(n)])
        self.loft(channel, Matrix.Identity(4), rings)

    def finish(self):
        objects, removed = super().finish()
        names = [name for name, bm in self.mesh.items() if bm.faces]
        for name, o in zip(names, objects, strict=True):
            if self.trim.mesh[name].faces:
                dress(o, self.trim.mesh[name])
        if not self.low:
            far = Leg(low=True)
            made = far.finish()[0]
            for name, o in zip([name for name, bm in far.mesh.items() if bm.faces], made, strict=True):
                # The light on the shin has shades of its own.
                if not name.startswith("Glow"):
                    self.rows[name] = (o.data, [Matrix.Identity(4)])
                bpy.data.objects.remove(o)
        return objects, removed


def dress(o, bm):
    """Joins trim to a finished mesh."""
    bm.normal_update()
    _turn_out(bm)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.smooth = True
        i, j = (x for x in range(3) if x != max(range(3), key=lambda q: abs(f.normal[q])))
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co[i] / 8, loop.vert.co[j] / 8)
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < CREASE
    mesh = bpy.data.meshes.new("trim")
    bm.to_mesh(mesh)
    trim = bpy.data.objects.new("trim", mesh)
    bpy.context.scene.collection.objects.link(trim)
    group = [o, trim]
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=group, selected_editable_objects=group):
        bpy.ops.object.join()


def build():
    return Leg()
