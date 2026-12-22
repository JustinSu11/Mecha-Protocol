"""Dead Star: the second Forbidden thruster. A dying star in a cage of plates, whose fire is drawn off into the nozzle.

Justin approved the look on 2026-12-22 and asked for little movement (docs/models/star-thruster.md). It is a showpiece: the star
and the streams turn, the plates breathe and light runs along the spars, which src/shared/DyingStar.luau does."""

import math
import random

import numpy as np
from mathutils import Matrix, Vector

from kit.bones import lighten, object_from
from kit.kit import frame
from kit.moving import Moving
from kit.shell import GROOVE, KEEL, shell
from kit.skies import clouds

GRADE = "Forbidden"
# Nearly black steel, dark steel, pale gold, the steel of the nozzle, and pale steel for small pieces.
# The steel is brown and dull, because shiny metal mirrors the blue sky of the arena and turned blue there.
COLORS = ("#3a2a22", "#4a342a", "#eaa860", "#40332e", "#8d86a0")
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


class Thruster(Moving):
    def finish(self):
        names = ["Root", "Star", "Flow"]

        def mesh(made, bone):
            n = len(made[0])
            return object_from("Glow", made[0], made[1], np.full((n, 1), bone), np.ones((n, 1)), names, made[2])

        self.glass = [mesh(star(), 1), *(mesh(m, 1) for m in loops()), *(mesh(m, 2) for m in streams())]
        # The mouth that swallows the fire, the flame inside of the bell, and the red heat on the bell around it.
        self.glass.append(mesh(turned([(MOUTH - 0.12, 0), (MOUTH - 0.1, 1.0), (MOUTH + 0.02, 1.9), (MOUTH + 0.02, 2.35)], 24, [1.0, 0.9, 0.62, 0.45]), 0))
        self.glass.append(mesh(turned([(-5.3, 1.3), (-6.5, 1.1), (-8.0, 0.85), (-9.4, 0.6), (-9.9, 0)], 20, [0.75, 0.92, 1, 0.95, 0.9]), 0))
        self.glass.append(mesh(heated(), 0))
        return super().finish()


def steel(p):
    """The foot that bolts on, the nozzle, and the three spars between them, which leave a wide window on every side."""
    p.turned("Hardware", (0, 10, 0), (0, 8.2, 0), [(0, 4.9), (0.12, 5.3), (0.7, 5.3), (1, 4.6)], 12)
    p.turned("Primary", (0, 8.8, 0), (0, 6.4, 0), [(0, 4.4), (0.25, 4.7), (0.6, 4.7), (1, 4.0), (1, 3.3), (0.45, 1.2), (0.4, 0.01)], 24)
    p.turned("Accent", (0, 7.7, 0), (0, 7.2, 0), [(0, 4.6), (0.1, 4.95), (0.9, 4.95), (1, 4.6)], 24)
    p.ring_of_bolts(frame((0, 8.2, 0), (1, 0, 0), (0, 0, 1)), 4.98, 12, 0, 0.2)
    p.turned("Primary", (0, -3.0, 0), (0, -5.4, 0), [(0, 2.4), (0, 3.9), (0.25, 4.5), (0.6, 4.5), (1, 3.0)], 24)
    p.turned("Accent", (0, -3.6, 0), (0, -4.05, 0), [(0, 4.3), (0.1, 4.75), (0.9, 4.75), (1, 4.3)], 24)
    bell = [(0, 2.5), (0.12, 2.6), (0.35, 3.6), (0.62, 4.6), (0.86, 5.25), (1, 5.5), (1, 5.05), (0.84, 4.75), (0.6, 4.05), (0.35, 3.05), (0.12, 2.0), (0, 1.8), (0, 2.5)]
    p.turned("Hardware", (0, -4.6, 0), (0, -9.92, 0), bell, 32)
    for t, r in ((0.30, 3.45), (0.52, 4.32), (0.74, 5.0)):
        p.turned("Secondary", (0, -4.6 - 5.4 * t, 0), (0, -5.02 - 5.4 * t, 0), [(0, r), (0.1, r + 0.32), (0.9, r + 0.42), (1, r + 0.1), (0, r)], 32)
    p.turned("Accent", (0, -9.55, 0), (0, -10, 0), [(0, 5.2), (0, 5.45), (0.15, 5.72), (1, 5.8), (1, 5.1), (0, 5.2)], 32)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        shell(p, "Primary", [rad(a, 3.1, -5.0), rad(a, 4.1, -6.7), rad(a, 5.1, -9.0)], [(0.5, 0.4), (0.62, 0.45), (0.4, 0.3)], rad(a, 1, 0), side=tan(a), section=KEEL)
    last = FIRST - STEP * LIGHTS
    for i in range(SPARS):
        a = spar(i)
        p.horn("Hardware", [rad(a, 4.7, 7.6), rad(a, 5.25, 6.0), rad(a, 5.5, 2.5), rad(a, 5.25, -1.2), rad(a, 4.2, -4.0)], [0.28], 8)
        shell(p, "Primary", [rad(a, 5.4, 5.2), rad(a, 5.6, 2.5), rad(a, 5.4, -0.2)], [(0.35, 0.2), (0.7, 0.34), (0.35, 0.2)], rad(a, 1, 0), side=tan(a), section=GROOVE)
        # Clamps that also hide where the lights start and end.
        for y in (FIRST, last):
            p.turned("Accent", rad(a, WIRE, y + 0.5), rad(a, WIRE, y - 0.5), [(0, 0.42), (0.1, 0.62), (0.9, 0.62), (1, 0.42)], 10)
        with p.on_bone("Root", (1, 0.22, 0.06)):
            p.turned("Glow", rad(a, WIRE, FIRST), rad(a, WIRE, last), [(0, 0.11), (1, 0.11)], 6)
        with p.on_bone("Lights", (1, 0.75, 0.5)):
            for k in range(LIGHTS):
                y = FIRST - STEP * k
                p.turned("Glow", rad(a, WIRE, y + 0.38), rad(a, WIRE, y - 0.38), [(0, 0.12), (0.3, 0.2), (0.7, 0.2), (1, 0.12)], 6)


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


def build():
    places = {"Star": (0, STAR, 0), "Flow": (0, 0, 0), "Lights": (0, 0, 0)}
    for i in range(GROUPS):
        a = math.tau * (i % 4 + 0.5) / 4
        places[f"Plates{i + 1}"] = tuple(rad(a, 3.2, STAR + (2.4 if i >= 4 else -2.4)))
    p = Thruster("ForbiddenThruster2", SIZE, places, seed=3)
    steel(p)
    for outline, place, group in plates():
        name = f"Plates{group + 1}"
        with p.on_bone(name):
            p.slab("Secondary", place, outline, 0.24, 0.08, both=True)
            p.slab("Accent", place @ Matrix.Translation((0, 0, 0.2)), [(x * 0.62, y * 0.62) for x, y in outline], 0.12, 0.05)
        with p.on_bone(name, (0.85, 0.20, 0.04)):
            p.slab("Glow", place @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation((0, 0, -0.02)), [(x * 0.84, -y * 0.84) for x, y in reversed(outline)], 0.08, 0.03)
    return p


def shades(o):
    """The color of each point on the skin of the star."""
    middle, points = Vector((0, STAR, 0)), o.data.vertices
    found = {}
    for loop, color in zip(o.data.loops, o.data.color_attributes["Color"].data):
        if abs((points[loop.vertex_index].co - middle).length - RADIUS) < 0.15:
            found[loop.vertex_index] = tuple(color.color)
    return found


def light(objects):
    """What every mech carries. It looks right on every side of a mech, so nothing turns on a wall."""
    for o in objects:
        o.vertex_groups.clear()
    full = shades(next(o for o in objects if o.name == "Glow"))
    made = lighten(objects, {"Primary": 1500, "Secondary": 1500, "Accent": 1500, "Hardware": 900, "Glow": 4200, "Detail": 200})
    for o in made:
        o.data.set_sharp_from_angle(angle=math.radians(30))
        if o.name.startswith("Glow"):
            # Fewer triangles mix the dark red pools into the bright veins. This gives the star as much of each shade as the full one,
            # and a little more of the dark, because a big triangle blends its corners.
            few = shades(o)
            order = sorted(few, key=lambda i: few[i][1])
            colors = sorted(full.values(), key=lambda c: c[1])
            new = {v: colors[int((rank / len(order)) ** DARKER * len(colors))] for rank, v in enumerate(order)}
            for loop, color in zip(o.data.loops, o.data.color_attributes["Color"].data):
                if loop.vertex_index in new:
                    color.color = new[loop.vertex_index]
    return made
