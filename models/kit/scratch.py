"""Tools for the parts that are designed from scratch together with their effects: rings, joints, rocks, and light in the cracks
of a rock. The rest comes from kit.py and shell.py."""

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from kit.kit import along

X = (1, 0, 0)


def share(color, paint):
    """How much of a paint is left where a model shows this color. Both are hex colors, and the paint is the lighter one."""

    def light(hexed):
        parts = [int(hexed[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]

    return tuple(min(1, a / b) for a, b in zip(light(color), light(paint), strict=True))


def rim(inner, outer, high, cut=0.18):
    """The profile of a ring with cut edges, for `turned`."""
    low, top = cut / high, 1 - cut / high
    a, b, c, d = inner + cut, outer - cut, outer, inner
    return [(0, a), (0, b), (low, c), (top, c), (1, b), (1, a), (top, d), (low, d), (0, a)]


def arc(p, channel, inner, outer, start, end, low, high, cut=0.2, steps=10, place=None):
    """A thick piece of a ring around z with cut edges, or the whole ring if it goes once around. `place` puts it somewhere else."""
    rings = []
    for k in range(steps + 1):
        a = start + (end - start) * k / steps
        c = min(cut, (outer - inner) * 0.4, (high - low) * 0.4)
        corners = [(inner + c, low), (outer - c, low), (outer, low + c), (outer, high - c)]
        corners += [(outer - c, high), (inner + c, high), (inner, high - c), (inner, low + c)]
        rings.append([(math.cos(a) * r, math.sin(a) * r, z) for r, z in corners])
    p.loft(channel, place or Matrix.Identity(4), rings)


def rock_points(size, seed, detail):
    """The points and triangles of a meteorite around 0: scooped out by its fall, not round."""
    r = random.Random(seed)
    dents = []
    for _ in range(13):
        way = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        dents.append((way, r.uniform(0.12, 0.34), r.uniform(0.35, 0.75)))
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=detail, radius=1)
    points = []
    for v in ball.verts:
        way, out = v.co.normalized(), 1.0
        for dent, deep, wide in dents:
            near = (way - dent).length / wide
            if near < 1:
                out -= deep * (1 - near * near)
        out = min(out, 0.98) * 1.12
        points.append(Vector([max(-0.82, min(0.82, way[i] * out)) * size[i] for i in range(3)]))
    faces = [[v.index for v in f.verts] for f in ball.faces]
    ball.free()
    return points, faces


def add(p, channel, triangles):
    """Puts loose triangles, as lists of points, into a channel as one skin."""
    bm = bmesh.new()
    seen = {}
    for triangle in triangles:
        corners = []
        for point in triangle:
            key = tuple(round(c, 4) for c in point)
            if key not in seen:
                seen[key] = bm.verts.new(point)
            if seen[key] not in corners:
                corners.append(seen[key])
        if len(corners) > 2 and not bm.faces.get(corners):
            bm.faces.new(corners)
    mesh = bpy.data.meshes.new("skin")
    bm.to_mesh(mesh)
    p.mesh[channel].from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    bm.free()


def rock(p, channel, place, size, seed, detail=2):
    points, faces = rock_points(size, seed, detail)
    points = [place @ point for point in points]
    add(p, channel, [[points[i] for i in face] for face in faces])


def split(corners, values):
    """Cuts a flat piece where the value of its corners goes through 0. Gives the piece above 0 and the piece below it."""
    above, below = [], []
    for i in range(len(corners)):
        a, b = corners[i], corners[(i + 1) % len(corners)]
        u, v = values[i], values[(i + 1) % len(corners)]
        (above if u > 0 else below).append(a)
        if (u > 0) != (v > 0):
            cut = a.lerp(b, u / (u - v))
            above.append(cut)
            below.append(cut)
    return above, below


def veins(corners, light):
    """Splits a flat piece into the vein that crosses it and what is left. `light` gives two numbers for a point, how far it is
    inside each edge of the vein. So a vein stays whole even where it is thinner than the piece."""
    hot, cold = corners, []
    for edge in (0, 1):
        if len(hot) > 2:
            hot, left = split(hot, [light(point)[edge] for point in hot])
            if len(left) > 2:
                cold.append(left)
    return ([hot] if len(hot) > 2 else []), cold


def glowing_rock(p, stone, glow, place, size, seed, detail, light, sink=0.12):
    """A rock whose cracks are meshes of their own, so that they can be Neon. `light` is the one of `veins`.
    The cracks lie a little deeper than the stone."""
    points, faces = rock_points(size, seed, detail)
    at = [place @ point for point in points]
    middle = place.translation
    cold, hot = [], []
    for face in faces:
        glows, left = veins([at[i] for i in face], light)
        cold += left
        hot += [[point - (point - middle).normalized() * sink for point in piece] for piece in glows]
    add(p, stone, cold)
    add(p, glow, hot)


def burn(p, channels, glow, light, warm, fine=0.6):
    """Lets finished pieces glow the way `glowing_rock` does: their cracks move into a mesh of their own. `warm` says for a point
    if cracks can come near it. Only there the surface gets finer, down to edges of `fine`."""

    def cut(triangle):
        edges = [(triangle[i] - triangle[(i + 1) % 3]).length for i in range(3)]
        at = edges.index(max(edges))
        if edges[at] < fine or not any(warm(point) for point in (*triangle, (triangle[0] + triangle[1] + triangle[2]) / 3)):
            return [triangle]
        a, b, c = triangle[at], triangle[(at + 1) % 3], triangle[(at + 2) % 3]
        middle = a.lerp(b, 0.5)
        return cut([a, middle, c]) + cut([middle, b, c])

    for channel in channels:
        bm = p.mesh[channel]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        cold, hot = [], []
        for face in bm.faces:
            for piece in cut([v.co.copy() for v in face.verts]):
                glows, left = veins(piece, light)
                cold += left
                hot += glows
        bm.clear()
        add(p, channel, cold)
        add(p, glow, hot)


def between(a, b, x):
    x = max(0, min(1, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def wander(point, scale):
    """Smooth noise from 0 to 1."""
    q = point * scale
    return 0.5 + 0.6 * (0.6 * noise.noise(q) + 0.28 * noise.noise(q * 2.5) + 0.12 * noise.noise(q * 6))


def lug(p, a, b, r, cap="Accent", bolts="Detail"):
    """A joint of the calm legs: a black drum with a steel rim, and a bolted cap at each end."""
    drum = [(0, 0.7), (0.03, 0.94), (0.12, 1), (0.2, 1), (0.23, 0.86), (0.77, 0.86), (0.8, 1), (0.88, 1), (0.97, 0.94), (1, 0.7)]
    p.turned("Hardware", a, b, [(t, r * wide) for t, wide in drum], 28)
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    for end, out in ((a, -way), (b, way)):
        p.turned(cap, end - out * 0.1, end + out * 0.25, [(0, r * 0.55), (0.7, r * 0.55), (1, r * 0.46)], 28)
        p.turned(bolts, end + out * 0.2, end + out * 0.42, [(0, r * 0.26), (0.8, r * 0.26), (1, r * 0.18)], 6)
        face = along(end, end + out)
        for i in range(6):
            t = math.tau * i / 6 + 0.3
            at = face @ Vector((math.cos(t) * r * 0.72, math.sin(t) * r * 0.72, -0.12))
            p.turned(bolts, at, at + out * 0.28, [(0, r * 0.075), (1, r * 0.06)], 6)


def tube(p, channel, profile, sides=48):
    """A lathed ring around the y axis, for barrels. The profile lists (y, radius) and closes by itself."""
    rings = [[(math.cos(math.tau * i / sides) * r, y, math.sin(math.tau * i / sides) * r) for i in range(sides)] for y, r in profile]
    p.loft(channel, Matrix.Identity(4), rings, caps=False)


def hoop(p, channel, start, end, inner, outer, cut=0.16, sides=48):
    """A ring around a barrel with cut outer edges."""
    tube(p, channel, [(start, inner), (start, outer - cut), (start + cut, outer), (end - cut, outer), (end, outer - cut), (end, inner)], sides)


def across(a):
    """The directions out of a barrel and around it at this angle."""
    return Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))


def merge(p, channel, into):
    """Puts one channel into another one."""
    mesh = bpy.data.meshes.new("merged")
    p.mesh[channel].to_mesh(mesh)
    p.mesh[into].from_mesh(mesh)
    p.mesh[channel].clear()
    bpy.data.meshes.remove(mesh)
