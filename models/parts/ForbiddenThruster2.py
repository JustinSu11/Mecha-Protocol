"""Dead Star: the second Forbidden thruster. A dying star in a cage of plates, whose fire is drawn off into the nozzle.

Justin approved the look on 2026-12-22 and asked for little movement (docs/models/star-thruster.md). It is a showpiece: the star
and the streams turn, the plates breathe and light runs along the spars, which src/shared/DyingStar.luau does."""

import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from kit.bones import ROOT, join, lighten, object_from
from kit.kit import Part, _curve, _tree, box, frame
from kit.moving import Moving
from kit.shell import GROOVE
from kit.skies import clouds

GRADE = "Forbidden"
# Nearly black steel, dark steel, pale gold, the steel of the nozzle, and pale steel for small pieces.
# The steel is brown and dull, because shiny metal mirrors the blue sky of the arena and turned blue there.
COLORS = ("#38200f", "#44281a", "#eaa860", "#462814", "#8d86a0")
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic", "Hardware": "SmoothPlastic"}
# The brightest fire. Darker fire is redder too.
GLOW = "#ffb056"
SIZE = (12, 20, 12)
# Where the star is on the long axis and how big it is. Its fire runs from there to the mouth of the nozzle.
STAR, RADIUS, MOUTH = 2.9, 2.7, -2.9
SPARS = 3
# How much darker the star of the light model is made, 1 for not at all.
DARKER = 1.7
# The lights on the spars: where the first one starts, how far apart they are and how many there are.
FIRST, STEP, LIGHTS = 6.3, 2.6, 3
# Where the wires on the spars are.
WIRE = 5.0
GROUPS = 8
# Where the four pipes are, each next to a spar, and how much of the gold is left on them.
PIPES = tuple(math.radians(a) for a in (79.5, 100.5, 220.5, 319.5))
BRONZE = (0.42, 0.3, 0.2)


def rad(a, r, y):
    """A spot at an angle around the long axis."""
    return Vector((r * math.cos(a), y, r * math.sin(a)))


def tan(a):
    return Vector((-math.sin(a), 0, math.cos(a)))


def spar(i):
    return math.tau * (i + 0.75) / SPARS


def fire(heat):
    """How much of the paint is left at a heat from 0 to 1: dark red, orange, yellow, and the paint itself."""
    steps = [0, 0.3, 0.55, 0.8, 1]
    shades = [(0.20, 0.01, 0.01), (0.62, 0.07, 0.03), (1, 0.28, 0.07), (1, 0.62, 0.35), (1, 1, 1)]
    return np.stack([np.interp(heat, steps, [s[i] for s in shades]) for i in range(3)], 1)


def veins(x, y, z):
    """Bright lines between dark patches, from 0 to 1."""
    return 1 - np.clip(np.abs(clouds(x, y, z) - 0.5) * 6, 0, 1)


def sphere(parts):
    """The points and faces of an icosahedron, with each edge cut into this many parts."""
    g = (1 + math.sqrt(5)) / 2
    points = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
    points = [Vector(p).normalized() for p in points]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8)]
    faces += [(3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    index, spots, made = {}, [], []

    def spot(corners, i, j):
        at = (corners[0] * (parts - i - j) + corners[1] * i + corners[2] * j).normalized()
        key = tuple(round(v, 5) + 0.0 for v in at)
        if key not in index:
            index[key] = len(spots)
            spots.append(at)
        return index[key]

    for face in faces:
        corners = [points[k] for k in face]
        for i in range(parts):
            for j in range(parts - i):
                made.append((spot(corners, i, j), spot(corners, i + 1, j), spot(corners, i, j + 1)))
                if i + j < parts - 1:
                    made.append((spot(corners, i + 1, j), spot(corners, i + 1, j + 1), spot(corners, i, j + 1)))
    return spots, made


def star():
    """The skin of the star: bright veins around dark patches, and a few lumps."""
    # Roblox takes at most 20,000 triangles in a mesh, and everything that glows is one.
    points, faces = sphere(24)
    p = np.array(points)
    x, y, z = p.T
    warp = clouds(x * 2, y * 2, z * 2 + 7)
    vein = veins(x * 6 + warp * 3, y * 6, z * 6)
    soft = clouds(x * 13 + warp * 3, y * 13, z * 13 + 3)
    dark = np.clip((clouds(x * 1.6 + 11, y * 1.6, z * 1.6) - 0.52) * 5, 0, 1)
    heat = np.clip(0.20 + 0.46 * vein + 1.6 * (soft - 0.48), 0.03, 0.92) * (1 - 0.4 * dark)
    p = p * (RADIUS * (1 + 0.05 * (soft - 0.5)))[:, None] + np.array([0, STAR, 0])
    return p, faces, fire(heat)


def rope(line, sizes, heat, sides, flat=1.0):
    """A band of fire along a line. `flat` squeezes it towards the long axis."""
    points, shades, n = [], [], len(line)
    for i, q in enumerate(line):
        t = (line[min(i + 1, n - 1)] - line[max(i - 1, 0)]).normalized()
        out = Vector((q.x, 0, q.z))
        out = (out - t * out.dot(t)).normalized()
        side = t.cross(out)
        for k in range(sides):
            a = math.tau * k / sides
            points.append(q + (side * math.cos(a) + out * math.sin(a) * flat) * sizes[i])
            shades.append(heat[i] * (1 if k % 2 else 0.85))
    faces = []
    for i in range(n - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, b, b + sides), (a, b + sides, a + sides)]
    faces += [(0, k + 1, k) for k in range(1, sides - 1)]
    faces += [((n - 1) * sides, (n - 1) * sides + k, (n - 1) * sides + k + 1) for k in range(1, sides - 1)]
    # Away from the line that it follows.
    p = np.array(points)
    a, b, c = (p[[f[i] for f in faces]] for i in range(3))
    if np.einsum("ij,ij->i", a - p.mean(0), np.cross(b - p.mean(0), c - p.mean(0))).sum() < 0:
        faces = [(f[0], f[2], f[1]) for f in faces]
    return points, faces, fire(np.clip(shades, 0, 1))


def streams():
    """What is drawn off the star: a whirling funnel into the nozzle, and three loose streams around it. They wind the way that makes
    them run into the nozzle when they turn."""
    r, made = random.Random(5), []
    for q in range(11):
        line, sizes, heat, turn = [], [], [], math.tau * q / 11 + r.uniform(-0.12, 0.12)
        for i in range(17):
            v = i / 16
            wide = RADIUS * 0.80 + (1.15 - RADIUS * 0.80) * (1 - (1 - v) ** 2.1)
            line.append(rad(turn + v * 2.6, wide * (1 + 0.06 * math.sin(v * 9 + q)), STAR - RADIUS * 0.62 + (MOUTH - STAR + RADIUS * 0.62) * v))
            sizes.append((0.30 if q % 3 == 0 else 0.15) * (1 - 0.35 * v) * (0.75 + 0.35 * math.sin(v * 8 + q * 2.4)) * min(1, 0.3 + v * 5))
            heat.append((0.40 if q % 3 == 0 else 0.55) + 0.18 * v + 0.14 * math.sin(v * 14 + q * 1.7))
        made.append(rope(line, sizes, heat, 4, 0.3))
    for q in range(3):
        for k in range(4):
            line, sizes, heat = [], [], []
            for i in range(25):
                v = i / 24
                wide = RADIUS * 0.97 + (0.8 - RADIUS * 0.97) * v * v + 0.85 * math.sin(math.pi * min(1, v * 1.15)) * (1 - v * 0.4)
                around = k * math.tau / 4 + v * 6
                apart = 0.34 * (1 - 0.6 * v) * math.sin(math.pi * min(1, 0.12 + v))
                at = rad(math.tau * q / 3 + v * 3.4 + apart * math.cos(around) / wide, wide + apart * math.sin(around), STAR - 0.4 + (MOUTH - STAR + 0.4) * v)
                line.append(at)
                sizes.append((0.075 if k else 0.17) * (1 - 0.35 * v) * (1 + 0.3 * math.sin(v * 14 + q + k)) * min(1, 0.25 + v * 6))
                heat.append(0.50 + 0.14 * math.sin(v * 12 + k * 2 + q) + 0.05 * v)
            made.append(rope(line, sizes, heat, 4, 0.45))
    return made


def loops():
    """Arcs of fire that stand on the star."""
    r, made = random.Random(8), []
    for i in range(8):
        y = 1 - 2 * (i + 0.5) / 8
        q = math.sqrt(1 - y * y)
        n = Vector((q * math.cos(i * 2.4), y, q * math.sin(i * 2.4)))
        side = n.cross(Vector((0.3, 0.2, 1))).normalized() if i % 2 else n.cross(Vector((1, 0.4, 0))).normalized()
        wide, high = r.uniform(0.7, 1.2), r.uniform(0.6, 0.95)
        line, sizes = [], []
        for k in range(13):
            a = math.pi * k / 12
            line.append(Vector((0, STAR, 0)) + n * (RADIUS * 0.9 + high * math.sin(a)) + side * wide * math.cos(a))
            sizes.append(0.06 + 0.05 * abs(math.cos(a)))
        made.append(rope(line, sizes, [0.82] * 13, 4))
    return made


def turned(profile, sides, heat):
    """A lathed piece of fire around the long axis, seen from behind. The profile lists (where, radius), and goes to the back."""
    points, shades = [], []
    for (y, r), h in zip(profile, heat):
        for k in range(sides):
            points.append(rad(math.tau * k / sides, max(r, 0.01), y))
            shades.append(h)
    faces = []
    for i in range(len(profile) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, b + sides, a + sides), (a, b, b + sides)]
    return points, faces, fire(np.array(shades))


def heated():
    """The inside of the bell, red with dark patches where the flame leaves it. It fades into the steel."""
    sides, rows, points, heat = 72, 10, [], []
    for i in range(rows):
        t = i / (rows - 1)
        y = -5.42 - 3.0 * t
        # The steel behind it starts 0.05 studs further out.
        inner = float(np.interp(-(y + 4.6) / 5.4, [0.12, 0.35, 0.6, 0.84, 1], [2.0, 3.05, 4.05, 4.75, 5.05])) - 0.12
        for k in range(sides):
            a = math.tau * k / sides
            at = [np.array([v]) for v in (math.cos(a) * 2.6, math.sin(a) * 2.6, t * 2.2)]
            points.append(rad(a, inner, y))
            heat.append(max(0, (0.5 + 1.7 * (float(clouds(*at)[0]) - 0.5)) * (1 - t) ** 0.8))
    faces = []
    for i in range(rows - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, b + sides, b), (a, a + sides, b + sides)]
    return points, faces, fire(np.array(heat))


def lathe(p, channel, line, sides=24):
    """A lathed piece around the long axis, from (y, radius) points that run from the front to the back."""
    p.turned(channel, (0, 0, 0), (0, -1, 0), [(-y, r) for y, r in line], sides)


def outside(a, r, y):
    """A plane on the hull at an angle: its x goes around, its y to the back and its height away from the axis."""
    return frame(rad(a, r, y), tan(a), (0, -1, 0))


def poly_at(z, points):
    return [(x, y, z) for x, y in points]


def block(p, channel, place, outline, depth, soft=0.05, low=0.0):
    """A plate with cut edges. The light model gets it without them."""
    if p.far:
        p.loft(channel, place, [poly_at(z, outline) for z in (low, depth)])
    else:
        p.slab(channel, place @ Matrix.Translation((0, 0, low)), outline, depth - low, soft)


def tube(p, channel, points, r, sides):
    """A pipe through these points, with one ring at each. It stays round in its bends."""
    line, rings, last = [Vector(q) for q in points], [], None
    for i, q in enumerate(line):
        t = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        u = last or Vector((q.x, 0, q.z)).normalized()
        u = (u - t * u.dot(t)).normalized()
        last, v = u, t.cross(u)
        rings.append([tuple(q + (u * math.cos(math.tau * k / sides) + v * math.sin(math.tau * k / sides)) * r) for k in range(sides)])
    p.loft(channel, Matrix.Identity(4), rings)


def sleeve(p, channel, a, b, r, sides):
    """A coupling, a clamp or a nut around a pipe."""
    a, b = Vector(a), Vector(b)
    p.turned(channel, a, b, [(0, r), (1, r)] if p.far else [(0, r * 0.86), (0.18, r), (0.82, r), (1, r * 0.86)], sides)


def nut(p, place, x, y, r=0.2, washer=False):
    """A hexagon head, cheaper than the one of the kit. `washer` puts a round one under it."""
    at = place @ Matrix.Translation((x, y, 0))
    a, b = at @ Vector((0, 0, -0.05)), at @ Vector((0, 0, r * 1.05))
    if washer and not p.far:
        p.turned("Detail", a, at @ Vector((0, 0, r * 0.3)), [(0, r * 1.35), (1, r * 1.3)], 10)
    bm = p.mesh["Detail"]
    p.turned("Detail", a, b, [(0, r), (0.8, r), (1, r * 0.74)] if r > 0.22 and not p.far else [(0, r * 1.2), (1, r)] if p.far else [(0, r * 1.1), (1, r * 0.9)], 6)
    # Nobody sees what it stands on.
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[-2]], context="FACES_ONLY")


class Showpiece(Moving):
    """A showpiece that is built twice: with bones, and `far`, the light model that every mech carries. That one gets the same pieces
    with fewer edges. Nothing of its steel is reduced afterward, so it stays clean."""

    far = False

    def finish(self):
        """Faces that nobody can see go, also where a piece in another shade covers them. What moves apart doesn't cover each other."""
        groups = {}
        for bone, part in [(ROOT, self), *((bone, part) for bone, _, part in self.moving)]:
            groups.setdefault(ROOT if self.far else bone, []).append(part)
        for parts in groups.values():
            cover = _tree([(c, bm) for part in parts for c, bm in part.mesh.items() if c != "Detail"])
            for part in parts:
                part.trim_hidden = lambda part=part, cover=cover: uncover(part, cover)
        return super().finish()


def uncover(part, cover):
    part.random.seed(7)
    removed = 0
    for bm in part.mesh.values():
        gone = [f for f in bm.faces if f.calc_area() <= 2 and not Part._seen(part, f, cover, part.rays)]
        removed += sum(len(f.verts) - 2 for f in gone)
        bmesh.ops.delete(bm, geom=gone, context="FACES")
    return removed


class Thruster(Showpiece):

    def finish(self):
        names = ["Root", "Star", "Flow"]

        def mesh(made, bone):
            n = len(made[0])
            return object_from("Glow", made[0], made[1], np.full((n, 1), bone), np.ones((n, 1)), names, made[2])

        def fewer(objects, most):
            """One object with fewer triangles than these had."""
            whole = join(objects)[0]
            less = whole.modifiers.new("Less", "DECIMATE")
            less.ratio = most / len(whole.data.polygons)
            with bpy.context.temp_override(active_object=whole, object=whole):
                bpy.ops.object.modifier_apply(modifier=less.name)
            whole.data.validate()
            return whole

        ball, drawn = mesh(star(), 1), [mesh(m, 1) for m in loops()] + [mesh(m, 2) for m in streams()]
        # The mouth that swallows the fire, the flame inside of the bell, and the red heat on the bell around it.
        fires = [mesh(turned([(MOUTH - 0.12, 0), (MOUTH - 0.1, 1.0), (MOUTH + 0.02, 1.9), (MOUTH + 0.02, 2.35)], 24, [1.0, 0.9, 0.62, 0.45]), 0)]
        fires.append(mesh(turned([(-5.3, 1.3), (-6.5, 1.1), (-8.0, 0.85), (-9.4, 0.6), (-9.9, 0)], 20, [0.75, 0.92, 1, 0.95, 0.9]), 0))
        fires.append(mesh(heated(), 0))
        if self.far:
            full = shades(ball)
            ball = fewer([ball], 1450)
            darker(ball, full)
            self.glass = [ball, fewer(drawn, 770), fewer(fires, 300)]
        else:
            self.glass = [ball, *drawn, *fires]
        return super().finish()


def front(p):
    """The side that joins the mech: a raised rim, a round lock in the middle, and ribs and bolts between them. All of it ends at
    the edge of the block, and the field between them lies 0.28 studs deeper."""
    field = 9.72
    line = [(field, 4.3), (10, 4.42), (10, 5.02), (9.86, 5.3), (9.42, 5.3), (9.32, 5.14), (8.96, 5.14), (8.86, 5.3), (8.74, 5.3), (8.2, 4.6)]
    lathe(p, "Hardware", [line[i] for i in (0, 1, 2, 3, 4, 6, 9)] if p.far else line, 12)
    place = frame((0, field, 0), (0, 0, 1), (1, 0, 0))
    n = 14 if p.far else 20
    lock = [(9.6, 2.12), (9.9, 2.12), (9.98, 2.02), (9.98, 1.62), (9.78, 1.52), (9.78, 1.12), (9.92, 1.02), (9.92, 0.5), (9.84, 0.44)]
    lathe(p, "Primary", [lock[i] for i in (7, 5, 4, 3, 1, 0)] if p.far else lock[::-1], n)
    with p.on_bone(shade=BRONZE):
        lathe(p, "Accent", [(field - 0.05, 2.42), (field + 0.16, 2.36), (field + 0.16, 2.08), (field - 0.05, 2.42)], n)
    for i in range(6):
        # The dogs of the lock, and the bar that turns it.
        a = math.tau * (i + 0.5) / 6
        block(p, "Accent", place @ Matrix.Rotation(a, 4, "Z"), box(1.14, -0.17, 1.56, 0.17), 0.2)
    block(p, "Accent", place, box(-0.42, -0.13, 0.42, 0.13), 0.25)
    for i in range(12):
        spin = place @ Matrix.Rotation(math.tau * (i + 0.5) / 12, 4, "Z")
        # Ribs from the lock to the flats of the rim.
        block(p, "Primary", spin, [(2.36, -0.24), (4.3, -0.15), (4.3, 0.15), (2.36, 0.24)], 0.2)
        at = place @ Matrix.Rotation(math.tau * i / 12, 4, "Z")
        nut(p, at, 3.62, 0, 0.26, True)
    # Clamps that hold the plate to the drum behind it, one on each flat of the rim.
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        block(p, "Primary", outside(a, 5.1, 9.14), box(-0.55, -0.42, 0.55, 0.42, 0.0 if p.far else 0.12), 0.17, 0.06, -0.12)
        if not p.far:
            nut(p, outside(a, 5.27, 9.14), 0, 0, 0.17)


def gold(p, y, r, wide, count, start=0.0, deep=0.4):
    """A gold ring with two lips. Dark cleats cross the groove between them and hold it to the hull."""
    n = 24 if p.far else 28
    line = [(y, r - deep), (y, r - 0.08), (y - 0.08, r), (y - wide * 0.27, r), (y - wide * 0.36, r - 0.15), (y - wide * 0.64, r - 0.15)]
    line += [(y - wide * 0.73, r), (y - wide + 0.08, r), (y - wide, r - 0.08), (y - wide, r - deep), (y, r - deep)]
    if p.far:
        line = [line[i] for i in (0, 2, 7, 9)]
        p.turned("Accent", (0, 0, 0), (0, -1, 0), [(-q, s) for q, s in line], n)
    else:
        lathe(p, "Accent", line, n)
    for i in range(count):
        a = math.tau * (i + 0.5) / count + start
        block(p, "Primary", outside(a, r - 0.2, y - wide / 2), box(-0.36, -wide / 2 - 0.07, 0.36, wide / 2 + 0.07), 0.29)
        if not p.far:
            nut(p, outside(a, r + 0.09, y - wide / 2), 0, 0, 0.13)


def bell_at(y):
    """How wide the outside of the bell is there."""
    return float(np.interp(-(y + 4.6) / 5.32, [0, 0.12, 0.35, 0.62, 0.86, 1], [2.5, 2.6, 3.6, 4.6, 5.25, 5.5]))


# The hoops around the bell. They stand closer together toward the throat, where the pressure is highest.
HOOPS = (-5.42, -5.94, -6.54, -7.22, -7.98, -8.7)


def bell(p):
    outer = [(0, 2.5), (0.12, 2.6), (0.35, 3.6), (0.62, 4.6), (0.86, 5.25), (1, 5.5)]
    inner = [(1, 5.05), (0.84, 4.75), (0.6, 4.05), (0.35, 3.05), (0.12, 2.0), (0, 1.8)]
    if p.far:
        # A little wider, because the coarse skin of fire in front of it cuts its corners.
        outer.pop(1)
        inner = [(t, r + 0.1) for t, r in (inner[i] for i in (0, 1, 3, 5))]
    n = 24 if p.far else 28
    with p.on_bone(shade=(0.62, 0.62, 0.62)):
        p.turned("Hardware", (0, -4.6, 0), (0, -9.92, 0), [*outer, *inner, (0, 2.5)], n)
    for i, y in enumerate(HOOPS):
        half = 0.13 + 0.012 * i
        a, b = bell_at(y + half), bell_at(y - half)
        high = 0.3
        if p.far:
            p.turned("Secondary", (0, 0, 0), (0, -1, 0), [(-y - half - 0.04, a - 0.06), (-y, (a + b) / 2 + high + 0.04), (-y + half + 0.08, b - 0.06), (-y - half - 0.04, a - 0.06)], n)
        else:
            line = [(y + half + 0.05, a - 0.08), (y + half - 0.05, a + high), (y - half + 0.05, b + high), (y - half - 0.05, b - 0.08), (y + half + 0.05, a - 0.08)]
            lathe(p, "Secondary", line, n)
        # Where the two ends of a hoop are bolted together.
        for k in range(2):
            at = math.tau * (0.5 + (i % 4) * 0.25 + k * 2) / 4 + math.pi / 8 * (i % 2)
            place = outside(at, (a + b) / 2 + high - 0.1, y)
            block(p, "Accent", place, box(-0.3, -half - 0.09, 0.3, half + 0.09), 0.2, 0.05)
    # Ribs along the bell, with a foot on the throat.
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        rings = []
        for y, r, w, h in ((-4.9, 2.95, 0.36, 0.3), (-5.1, 3.15, 0.5, 0.4), (-6.7, 4.1, 0.62, 0.45), (-8.8, 5.0, 0.42, 0.32), (-9.0, 5.05, 0.3, 0.2)):
            if p.far and y in (-5.1, -8.8):
                continue
            ridge = [(0, y, r + h)] if p.far else [(-w * 0.12, y, r + h), (w * 0.12, y, r + h)]
            rings.append([(-w, y, r - 0.3), (-w * 0.96, y, r), *ridge, (w * 0.96, y, r), (w, y, r - 0.3)])
        p.loft("Primary", Matrix((tan(a), (0, 1, 0), rad(a, 1, 0))).transposed().to_4x4(), rings)
    # The mouth: a gold ring with a step inside, and the pipe that cools it.
    n = 24 if p.far else 32
    if p.far:
        lathe(p, "Accent", [(-9.5, 5.2), (-9.56, 5.8), (-10, 5.76), (-10, 5.1), (-9.5, 5.2)], n)
    else:
        line = [(-9.5, 5.2), (-9.5, 5.5), (-9.57, 5.74), (-9.66, 5.8), (-9.93, 5.8), (-10, 5.73), (-10, 5.56), (-9.87, 5.5), (-9.87, 5.12), (-9.5, 5.2)]
        lathe(p, "Accent", line, n)
        for i in range(18):
            nut(p, frame((0, -9.87, 0), (1, 0, 0), (0, 0, 1)) @ Matrix.Rotation(math.tau * (i + 0.5) / 18, 4, "Z"), 5.31, 0, 0.12)
    n = 24 if p.far else 32
    with p.on_bone(shade=BRONZE):
        sides, r = 4 if p.far else 7, 0.25
        rings = []
        for i in range(n):
            a = math.tau * i / n
            rings.append([rad(a, 5.5 + r * math.cos(math.tau * k / sides), -9.2 + r * math.sin(math.tau * k / sides)) for k in range(sides)])
        p.loft("Accent", Matrix.Identity(4), rings, caps=False)
    for i in range(8):
        a = math.tau * i / 8
        if min(abs((a - q + math.pi) % math.tau - math.pi) for q in PIPES) > 0.2:
            block(p, "Primary", outside(a, 5.3, -9.2), box(-0.24, -0.36, 0.24, 0.36, 0.0 if p.far else 0.08), 0.46, 0.08)
    # What holds the flame inside of the bell, as in an afterburner: a ring and eight struts, dark in front of the fire.
    n = 12 if p.far else 24
    with p.on_bone(shade=(0.5, 0.5, 0.5)):
        lathe(p, "Hardware", [(-7.5, 2.3), (-7.5, 2.5), (-8.02, 2.72), (-8.02, 2.2), (-7.5, 2.3)], n)
        for i in range(8):
            a = math.tau * i / 8
            rings = []
            for r, w in ((2.45, 0.17), (4.12, 0.22)):
                rings.append([tuple(rad(a, r, y) + tan(a) * x) for x, y in ((0, -7.45), (w, -7.98), (0, -7.86), (-w, -7.98))])
            p.loft("Hardware", Matrix.Identity(4), rings)


def pipes(p):
    """Four pipes that carry what is left of the star's fuel from the front ring past the cage to the throat, and on along the bell
    to the pipe around its mouth."""
    sides = 4 if p.far else 7
    for a in PIPES:
        cage = [(6.9, 4.5), (6.55, 4.95), (6.0, 5.25), (4.3, 5.46), (2.7, 5.52), (0.6, 5.42), (-1.2, 5.18), (-2.2, 4.86), (-2.75, 4.4), (-3.2, 4.1)]
        tail = [(-4.7, 4.1), (-5.1, 3.72), (-5.6, 3.72), (-7.0, 4.5), (-8.3, 5.2), (-8.85, 5.52), (-9.2, 5.5)]
        near = min(range(SPARS), key=lambda i: abs((a - spar(i) + math.pi) % math.tau - math.pi))
        with p.on_bone(shade=BRONZE):
            tube(p, "Accent", [rad(a, r, y) for y, r in (cage if not p.far else [cage[i] for i in (0, 2, 4, 6, 7, 9)])], 0.19, sides)
            tube(p, "Accent", [rad(a, r, y) for y, r in (tail if not p.far else [tail[i] for i in (0, 1, 2, 4, 6)])], 0.17, sides)
        # A flange where it starts and ends, and a coupling in the middle.
        for (y, r), (z, q) in ((cage[0], cage[1]), (cage[8], cage[9]), ((-4.75, 4.05), (-5.02, 3.8))):
            sleeve(p, "Accent", rad(a, r, y), rad(a, q, z), 0.36, sides)
        sleeve(p, "Accent", rad(a, 5.42, 0.55), rad(a, 5.39, -0.05), 0.31, 5 if p.far else 6)
        # Clamps that tie it to the spar next to it.
        for y, r in ((5.1, 5.36), (1.5, 5.46), (-0.9, 5.21)):
            here, there = rad(a, r, y), rad(spar(near), r + 0.02, y)
            way = (there - here).normalized()
            m = frame(here, way, (0, -1, 0))
            block(p, "Hardware", m @ Matrix.Translation((0, 0, -0.14)), box(-0.32, -0.24, (there - here).length, 0.24), 0.28, 0.05)
            sleeve(p, "Hardware", rad(a, r, y + 0.27), rad(a, r, y - 0.27), 0.29, sides)
        # Where it lies on the bell.
        for y, r in ((-6.4, 4.17), (-7.8, 4.94)):
            block(p, "Hardware", outside(a, bell_at(y) - 0.05, y), box(-0.3, -0.2, 0.3, 0.2), r - bell_at(y) + 0.27, 0.07)


def steel(p):
    """The foot that bolts on, the nozzle, and the three spars between them, which leave a wide window on every side."""
    front(p)
    n = 24 if p.far else 28
    lathe(p, "Primary", [(8.8, 4.4), (8.2, 4.7), (7.36, 4.7), (6.4, 4.0), (6.4, 3.3), (7.72, 1.2), (7.84, 0.01)], n)
    gold(p, 7.72, 4.95, 0.56, 9)
    if not p.far:
        for i in range(12):
            a = math.tau * (i + 0.5) / 12
            nut(p, frame(rad(a, 4.8, 8.46), tan(a), rad(a, -0.7, -0.54)), 0, 0, 0.19)
    lathe(p, "Primary", [(-3.0, 2.4), (-3.0, 3.9), (-3.6, 4.5), (-4.44, 4.5), (-5.4, 3.0)], n)
    gold(p, -3.56, 4.75, 0.54, 9)
    # Fins around the hole that swallows the fire, and bolted pads on the cone behind it.
    for i in range(12):
        a = math.tau * i / 12
        spin = frame((0, -3.0, 0), (0, 0, 1), (1, 0, 0)) @ Matrix.Rotation(a, 4, "Z")
        block(p, "Primary", spin, [(2.44, -0.09), (3.86, -0.2), (3.86, 0.2), (2.44, 0.09)], 0.2)
    for i in range(8):
        a = math.tau * i / 8
        m = frame(rad(a, 3.86, -4.85), tan(a), rad(a, -1.5, -0.96))
        block(p, "Hardware", m, [(-0.75, -0.42), (0.75, -0.42), (0.58, 0.42), (-0.58, 0.42)], 0.16)
        if not p.far:
            for x in (-0.42, 0.42):
                nut(p, m @ Matrix.Translation((0, 0, 0.15)), x, 0, 0.13)
    bell(p)
    pipes(p)
    last = FIRST - STEP * LIGHTS
    for i in range(SPARS):
        a = spar(i)
        line = [(4.7, 7.6), (5.25, 6.0), (5.5, 2.5), (5.25, -1.2), (4.2, -4.0)]
        # A round bar, and armor with a groove along it.
        across = Matrix((tan(a), (0, -1, 0), rad(a, 1, 0))).transposed().to_4x4()
        if p.far:
            tube(p, "Hardware", [rad(a, r, y) for r, y in line], 0.28, 5)
            sizes = ((5.2, 5.4, 0.35, 0.16), (2.5, 5.6, 0.7, 0.31), (-0.2, 5.4, 0.35, 0.16))
            p.loft("Primary", across, [[(-w, -y, r - 0.08), (-w * 0.85, -y, r + h), (0, -y, r + h * 0.7), (w * 0.85, -y, r + h), (w, -y, r - 0.08)] for y, r, w, h in sizes])
        else:
            tube(p, "Hardware", _curve([rad(a, r, y) for r, y in line], 2), 0.28, 8)
            sizes = ((5.2, 5.4, 0.2, 0.06), (4.98, 5.43, 0.38, 0.2), (3.9, 5.54, 0.56, 0.28), (2.5, 5.6, 0.7, 0.33), (1.1, 5.54, 0.56, 0.28), (0.02, 5.43, 0.38, 0.2), (-0.2, 5.4, 0.2, 0.06))
            p.loft("Primary", across, [[(u * w, -y, r + v * h) for u, v in GROOVE] for y, r, w, h in sizes])
        # Clamps that also hide where the lights start and end.
        for y in (FIRST, last):
            p.turned("Accent", rad(a, WIRE, y + 0.5), rad(a, WIRE, y - 0.5), [(0.05, 0.6), (0.95, 0.6)] if p.far else [(0, 0.42), (0.1, 0.62), (0.9, 0.62), (1, 0.42)], 6 if p.far else 10)
        with p.on_bone("Root", (1, 0.22, 0.06)):
            p.turned("Glow", rad(a, WIRE, FIRST), rad(a, WIRE, last), [(0, 0.11), (1, 0.11)], 4 if p.far else 6)
        with p.on_bone("Lights", (1, 0.75, 0.5)):
            for k in range(LIGHTS):
                y = FIRST - STEP * k
                steps = [(0, 0.12), (0.5, 0.21), (1, 0.12)] if p.far else [(0, 0.12), (0.3, 0.2), (0.7, 0.2), (1, 0.12)]
                p.turned("Glow", rad(a, WIRE, y + 0.38), rad(a, WIRE, y - 0.38), steps, 4 if p.far else 6)


def plates():
    """The plates of the cage around the star, each with its outline, its place and the group that it moves with. They stand open like
    shutters. There are none where the star is tapped."""
    points, faces = sphere(2)
    middles = {}
    for f in faces:
        m = sum((points[i] for i in f), Vector()).normalized()
        for i in f:
            middles.setdefault(i, []).append(m)
    made, back = [], Vector((0, -1, 0))
    for i, near in sorted(middles.items()):
        n = points[i]
        if n.dot(back) > 0.72:
            continue
        u = back.cross(n)
        u = u.normalized() if u.length > 0.3 else Vector((1, 0, 0))
        w = n.cross(u)
        a = math.atan2(n.z, n.x)
        off = min(abs((a - spar(k) + math.pi) % math.tau - math.pi) for k in range(SPARS))
        # The ones under a spar are smaller and sit deeper, so they don't cut into it.
        far, size = (3.95, 0.66) if off < 0.3 and abs(n.y) < 0.8 else (4.36, 0.96)
        flat = [q * (4.45 / q.dot(n)) - n * 4.45 for q in near]
        outline = sorted(((q.dot(u) * size, q.dot(w) * size) for q in flat), key=lambda q: math.atan2(q[1], q[0]))
        turn = Matrix.Rotation(1.45 if n.x > 0 else -1.45, 4, "X")
        place = frame(Vector((0, STAR, 0)) + n * far, u, w) @ turn @ Matrix.Translation((0, 0, -0.12))
        group = int(((a / math.tau) % 1) * GROUPS / 2) + (GROUPS // 2 if n.y > 0 else 0)
        made.append((outline, place, group))
    return made


def tile(p, name, place, outline):
    """One plate of the cage that broke off: dark armor over a gold edge, a darker layer under it that glows on its back, and what is
    left of the pin that held it, at the corner that shows best and stays inside the block."""
    place = place @ Matrix.Translation((0, 0, -0.2))
    levels = lambda *steps: [[(x * k, y * k, z) for x, y in outline] for k, z in steps]
    with p.on_bone(name):
        if p.far:
            p.loft("Secondary", place, levels((1, 0.42), (0.86, 0.62)))
            p.loft("Accent", place, levels((1, 0.26), (1, 0.42)))
            p.loft("Accent", place, levels((0.62, 0.6), (0.56, 0.72)))
        else:
            p.loft("Secondary", place, levels((0.95, 0.4), (0.96, 0.54), (0.88, 0.62)))
            p.loft("Accent", place, levels((0.97, 0.26), (1, 0.33), (0.97, 0.42)))
            p.loft("Accent", place, levels((0.62, 0.6), (0.62, 0.67), (0.57, 0.72)))
        corners = [place @ Vector((x * 1.12, y * 1.12, 0.3)) for x, y in outline]
        far = [math.hypot(c.x, c.z) for c in corners]
        best = max(range(len(far)), key=lambda i: far[i] if far[i] < 5.2 else -far[i])
        x, y = outline[best]
        way = Vector((x, y, 0)).normalized()
        turn = place @ frame((x * 0.86, y * 0.86, 0.33), way.cross(Vector((0, 0, 1))), (0, 0, 1))
        # The pin is torn off at a slant.
        n, r = (3, 0.19) if p.far else (4, 0.16)
        long = Vector((x, y)).length * 0.14 + 0.3
        ends = [(math.cos(math.tau * k / n + 0.4) * r, math.sin(math.tau * k / n + 0.4) * r) for k in range(n)]
        p.loft("Detail", turn @ Matrix.Rotation(math.pi, 4, "Y") if (turn.to_3x3() @ Vector((0, 0, 1))).dot(place.to_3x3() @ way) < 0 else turn, [[(u, v, 0) for u, v in ends], [(u, v, long + u * 0.9) for u, v in ends]])
        if not p.far:
            lug = frame((x * 0.93, y * 0.93, 0.12), way, Vector((0, 0, 1)).cross(way))
            p.loft("Secondary", place @ lug, [poly_at(z, box(-0.16, -0.27, 0.14, 0.27)) for z in (0, 0.44)])
    with p.on_bone(name, (0.5, 0.5, 0.5)):
        p.loft("Secondary", place, levels((0.82, 0.02), (0.88, 0.28)))
        if p.far:
            # The fire fills this side, and what is under it would only flicker through.
            bm = p.mesh["Secondary"]
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[-2]], context="FACES_ONLY")
    with p.on_bone(name, (0.85, 0.20, 0.04)):
        p.loft("Glow", place, levels((0.82, 0.02), (0.5, 0.12)) if p.far else levels((0.7, -0.05), (0.76, 0.04)))


def build(far=False):
    places = {"Star": (0, STAR, 0), "Flow": (0, 0, 0), "Lights": (0, 0, 0)}
    for i in range(GROUPS):
        a = math.tau * (i % 4 + 0.5) / 4
        places[f"Plates{i + 1}"] = tuple(rad(a, 3.2, STAR + (2.4 if i >= 4 else -2.4)))
    p = Thruster("ForbiddenThruster2", SIZE, places, seed=3)
    p.far = far
    steel(p)
    for outline, place, group in plates():
        tile(p, f"Plates{group + 1}", place, outline)
    return p


def shades(o):
    """The color of each point on the skin of the star."""
    middle, points = Vector((0, STAR, 0)), o.data.vertices
    found = {}
    for loop, color in zip(o.data.loops, o.data.color_attributes["Color"].data):
        if abs((points[loop.vertex_index].co - middle).length - RADIUS) < 0.15:
            found[loop.vertex_index] = tuple(color.color)
    return found


def darker(o, full):
    """Fewer triangles mix the dark red pools into the bright veins. This gives the star as much of each shade as the full one, and a
    little more of the dark, because a big triangle blends its corners."""
    few = shades(o)
    order = sorted(few, key=lambda i: few[i][1])
    colors = sorted(full.values(), key=lambda c: c[1])
    new = {v: colors[int((rank / len(order)) ** DARKER * len(colors))] for rank, v in enumerate(order)}
    for loop, color in zip(o.data.loops, o.data.color_attributes["Color"].data):
        if loop.vertex_index in new:
            color.color = new[loop.vertex_index]


def low_model(objects, part):
    """The light model of a showpiece, built once more with fewer edges instead of reduced, in the paint of the full one. `part` is
    built, and what hangs on its Root stays the foot."""
    looks = {o.name: (o.data.materials[0], o["material"]) for o in objects}
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    made, _ = part.finish()
    for o in made:
        o.name = o.data.name.split(".")[0]
        paint, material = looks[o.name]
        o.data.materials.clear()
        o.data.materials.append(paint)
        o["channel"], o["material"] = o.name, material
    made = lighten(made, {o.name: 10**6 for o in made})
    for o in made:
        o.data.set_sharp_from_angle(angle=math.radians(30))
    return made


def light(objects):
    """What every mech carries. It looks right on every side of a mech, so nothing turns on a wall."""
    part = build(far=True)
    finish = part.finish

    def without_foot():
        made, removed = finish()
        for o in made:
            o.vertex_groups.clear()
        return made, removed

    part.finish = without_foot
    return low_model(objects, part)
