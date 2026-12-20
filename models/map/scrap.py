"""The scrap kit of the map: a few modeled pieces that get repeated, turned and scaled all over the yard.

Every piece is one mesh, fills a box of SIZE studs around its middle, and shows strips of the shared trim sheet of textures.py.
Blender --background --factory-startup --python scrap.py -- <out folder> writes scrap/<name>.glb for each piece.
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

ROWS = {"plate": (0, 320), "bolts": (320, 448), "ribs": (448, 608), "steel": (608, 768), "rubber": (768, 864), "torn": (864, 1024)}
TILE = 64  # studs that the sheet covers sideways
CREASE = math.radians(35)


class Piece:
    def __init__(self, seed=1):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.r = random.Random(seed)

    def strip(self, faces, row, scale=1.0):
        """Lays a strip of the sheet over faces: the longest way of each face runs along it, its other way fills it."""
        low, high = ROWS[row]
        low, high = 1 - (high - 4) / 1024, 1 - (low + 4) / 1024
        shift = self.r.random()
        for f in faces:
            f.normal_update()
            n = f.normal
            e = max(f.edges, key=lambda e: e.calc_length())
            u = (e.verts[1].co - e.verts[0].co).normalized()
            if max(u, key=abs) < 0:
                u.negate()
            v = n.cross(u)
            across = [loop.vert.co.dot(v) for loop in f.loops]
            a, b = min(across), max(across)
            # A narrow face shows part of the strip, so that bolts and scratches keep their size.
            whole = (high - low) * TILE * scale
            part = min((b - a) / whole, 1)
            for loop, at in zip(f.loops, across):
                t = (at - a) / max(b - a, 1e-6)
                t = 0.5 + (t - 0.5) * part
                loop[self.uv].uv = (loop.vert.co.dot(u) / (TILE * scale) + shift, low + (high - low) * t)

    def grid_uv(self, faces, row, at, scale=1.0):
        """Like strip, but for a surface of many faces. `at` gives (along in studs, across from 0 to 1) for a vertex."""
        low, high = ROWS[row]
        low, high = 1 - (high - 4) / 1024, 1 - (low + 4) / 1024
        for f in faces:
            for loop in f.loops:
                u, v = at[loop.vert]
                loop[self.uv].uv = (u / (TILE * scale), low + (high - low) * v)

    def loft(self, rings, row="steel", caps="torn", closed=True, scale=1.0, round=False):
        """Joins rings of points. A `round` one gets one strip wrapped around it instead of one strip for each side."""
        made = [[self.bm.verts.new(p) for p in ring] for ring in rings]
        n, faces = len(made[0]), []
        for low, high in zip(made, made[1:]):
            for i in range(n if closed else n - 1):
                faces.append(self.bm.faces.new((low[i], low[(i + 1) % n], high[(i + 1) % n], high[i])))
        if round:
            a, b = ROWS[row]
            a, b = 1 - (b - 4) / 1024, 1 - (a + 4) / 1024
            u, shift = 0, self.r.random()
            for k, (low, high) in enumerate(zip(rings, rings[1:])):
                long = (sum(high, Vector()) - sum(low, Vector())).length / n
                for i in range(n):
                    for loop, (x, y) in zip(faces[k * n + i].loops, ((u, i), (u, i + 1), (u + long, i + 1), (u + long, i))):
                        # There and back again, so that no seam shows.
                        loop[self.uv].uv = (x / (TILE * scale) + shift, a + (b - a) * (1 - abs(2 * y / n - 1)))
                u += long
        else:
            self.strip(faces, row, scale)
        if caps:
            self.strip([self.bm.faces.new(list(reversed(made[0]))), self.bm.faces.new(made[-1])], caps, scale)
        return faces

    def slab(self, place, w, d, h, row="plate", side="steel", cut=0.0, c=0.35, scale=1.0):
        """A chamfered block, w by d, from 0 to h. `cut` takes off its corners."""
        c = min(c, w * 0.2, d * 0.2, h * 0.3)

        def outline(k, z):
            x, y = w / 2 - k, d / 2 - k
            q = max(cut - k * 0.4, 0.01) if cut else 0
            if not q:
                pts = [(-x, -y), (x, -y), (x, y), (-x, y)]
            else:
                pts = [(-x + q, -y), (x - q, -y), (x, -y + q), (x, y - q), (x - q, y), (-x + q, y), (-x, y - q), (-x, -y + q)]
            return [place @ Vector((a, b, z)) for a, b in pts]

        rings = [outline(c, 0), outline(0, c), outline(0, h - c), outline(c, h)]
        self.loft(rings, side, row, scale=scale)

    def bar(self, path, w, h, row="bolts", profile="I", t=None, caps="torn", up=Vector((0, 0, 1)), scale=1.0):
        """A rolled steel section along a path: an I, an angle (L), or a hollow-looking box (O) with a lip."""
        t = t or min(w, h) * 0.17
        x, y = w / 2, h / 2
        if profile == "I":
            shape = [(-x, -y), (x, -y), (x, -y + t), (t / 2, -y + t * 1.5), (t / 2, y - t * 1.5), (x, y - t), (x, y), (-x, y), (-x, y - t), (-t / 2, y - t * 1.5), (-t / 2, -y + t * 1.5), (-x, -y + t)]
        elif profile == "L":
            shape = [(-x, -y), (x, -y), (x, -y + t), (-x + t * 1.4, -y + t), (-x + t, -y + t * 1.4), (-x + t, y), (-x, y)]
        else:
            k = min(x, y) * 0.22
            shape = [(-x + k, -y), (x - k, -y), (x, -y + k), (x, y - k), (x - k, y), (-x + k, y), (-x, y - k), (-x, -y + k)]
        self.loft(self.along(path, shape, up), row, caps, scale=scale)

    def along(self, path, shape, up=Vector((0, 0, 1)), grow=None):
        rings = []
        path = [Vector(p) for p in path]
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            side = d.cross(up)
            side = side.normalized() if side.length > 0.05 else d.orthogonal().normalized()
            top = side.cross(d)
            k = grow(i / (len(path) - 1)) if grow else 1
            rings.append([p + side * a * k + top * b * k for a, b in shape])
        return rings

    def tube(self, path, radius, sides=10, row="steel", wall=0.0, caps="torn", grow=None, scale=1.0):
        circle = [(math.cos(2 * math.pi * i / sides) * radius, math.sin(2 * math.pi * i / sides) * radius) for i in range(sides)]
        rings = self.along(path, circle, grow=grow)
        if wall:
            inner = [[(p + (sum(ring, Vector()) / sides - p) * (wall / radius)) for p in ring] for ring in rings]
            self.loft(rings + [inner[-1]], row, None, scale=scale, round=True)
            self.loft(list(reversed([rings[0]] + inner)), "torn", None, scale=scale)
        else:
            self.loft(rings, row, caps, scale=scale, round=True)

    def lathe(self, place, profile, sides=20, rows="steel", caps="steel", scale=1.0):
        """Turns (radius, height) pairs around the z axis of `place`. `rows` is one strip or one for each step."""
        rings = [[place @ Vector((math.cos(2 * math.pi * i / sides) * a, math.sin(2 * math.pi * i / sides) * a, z)) for i in range(sides)] for a, z in profile]
        made = [[self.bm.verts.new(p) for p in ring] for ring in rings]
        for k, (low, high) in enumerate(zip(made, made[1:])):
            faces = [self.bm.faces.new((low[i], low[(i + 1) % sides], high[(i + 1) % sides], high[i])) for i in range(sides)]
            row = rows if isinstance(rows, str) else rows[k]
            a, b = ROWS[row]
            a, b = 1 - (b - 4) / 1024, 1 - (a + 4) / 1024
            radius = max(profile[k][0], profile[k + 1][0])
            around = max(round(2 * math.pi * radius / (TILE * scale) * 4) / 4, 0.25)
            length = math.hypot(profile[k + 1][0] - profile[k][0], profile[k + 1][1] - profile[k][1])
            part = min(length / ((b - a) * TILE * scale), 1)
            for i, f in enumerate(faces):
                for loop, (u, v) in zip(f.loops, ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))):
                    loop[self.uv].uv = (u / sides * around, a + (b - a) * (0.5 + (v - 0.5) * part))
        if caps:
            self.strip([self.bm.faces.new(list(reversed(made[0]))), self.bm.faces.new(made[-1])], caps, scale)

    def bolt(self, place, r):
        self.lathe(place, [(r * 1.5, -0.2 * r), (r * 1.3, r * 0.4), (r * 0.9, r * 1.2)], 6, "steel", None)
        top = self.bm.verts[:][-6:]
        self.strip([self.bm.faces.new(top)], "steel")

    def sheet(self, w, d, thick, nx, ny, bend, row="plate", tear=None, scale=1.0):
        """A buckled plate. bend(x, y) moves a point of it. tear(i, j) leaves a hole in the grid."""
        top, low = {}, {}
        at = {}
        for i in range(nx + 1):
            for j in range(ny + 1):
                x, y = (i / nx - 0.5) * w, (j / ny - 0.5) * d
                e = 0.001 * max(w, d)
                p, px, py = bend(x, y), bend(x + e, y), bend(x, y + e)
                n = (px - p).cross(py - p).normalized()
                top[i, j], low[i, j] = self.bm.verts.new(p + n * thick / 2), self.bm.verts.new(p - n * thick / 2)
                at[top[i, j]] = at[low[i, j]] = (x + w / 2, j / ny)
        here = {(i, j) for i in range(nx) for j in range(ny) if not (tear and tear(i, j))}
        upper, under, rim = [], [], []
        for i, j in here:
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            upper.append(self.bm.faces.new([top[k] for k in q]))
            under.append(self.bm.faces.new([low[k] for k in reversed(q)]))
            for (a, b), side in zip(zip(q, q[1:] + q[:1]), ((i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j))):
                if side not in here:
                    rim.append(self.bm.faces.new((top[b], top[a], low[a], low[b])))
        self.grid_uv(upper, row, at, scale)
        self.grid_uv(under, "steel", at, scale)
        self.strip(rim, "torn", scale)
        for v in [v for v in self.bm.verts if not v.link_faces]:
            self.bm.verts.remove(v)

    def finish(self, name, size=None):
        """Makes the object, shaded smooth with hard creases, and fits it into `size` around its middle."""
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if size:
            low = [min(v.co[i] for v in bm.verts) for i in range(3)]
            high = [max(v.co[i] for v in bm.verts) for i in range(3)]
            for v in bm.verts:
                v.co = [(v.co[i] - (low[i] + high[i]) / 2) * size[i] / (high[i] - low[i]) for i in range(3)]
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < CREASE
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(o)
        return o


def turned(x, y, z, rx=0.0, ry=0.0, rz=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")


def buckle(seed, strength, curl=0.0, size=24.0):
    def bend(x, y):
        n = noise.noise(Vector((x / size * 1.7 + seed * 7.3, y / size * 1.7, seed)))
        m = noise.noise(Vector((x / size * 4, y / size * 4 + seed * 3.1, seed + 9)))
        z = n * strength + m * strength * 0.3 + curl * (x / size) ** 2
        return Vector((x - abs(n) * 0.6, y + m * 0.8, z))

    return bend


def plate(seed, curl):
    """A hull plate torn off its frame, buckled, with the ribs still bolted to its back."""
    p = Piece(seed)
    bend = buckle(seed, 4.2, curl)
    gone = {(0, 0), (1, 0), (0, 1), (11, 6), (11, 7), (10, 7)} | ({(5, 7), (6, 7), (6, 6)} if seed % 2 else {(8, 0), (9, 0), (9, 1)})
    p.sheet(44, 26, 1.1, 12, 8, bend, tear=lambda i, j: (i, j) in gone)
    for x in (-13, 1, 14):
        path = [bend(x, y) + Vector((0, 0, -1.6)) for y in (-11, -5, 0, 6, 12.5)]
        p.bar(path, 2.2, 2.4, "steel", "L")
        for y in (-8, -1, 7):
            p.bolt(Matrix.Translation(bend(x, y) + Vector((0, 0, 0.5))), 0.55)
    return p


def beam(seed):
    """A girder that snapped: one clean end with a splice plate, one end peeled open."""
    p = Piece(seed)
    path = [(-30, 0, 0), (-18, 0.4, 0.2), (-6, 0.2, 0.8), (6, 0.8, 2.2), (15, 2.4, 5.2), (21, 4.8, 9.4)]
    p.bar(path, 6.5, 8.0)
    for z in (-1, 1):
        p.slab(turned(-25, z * 0.9 if z > 0 else z * 0.9, 0, rx=-z * math.pi / 2), 8, 5, 0.7, "steel", "torn", 1.0)
        for x in (-27.5, -22.5):
            for y in (-1.4, 1.4):
                p.bolt(turned(x, z * 1.55, y, rx=-z * math.pi / 2), 0.5)
    p.sheet(9, 6, 0.8, 4, 3, lambda x, y: Vector((23.5 + x * 0.7, 5.5 + y, 13.5 + 0.12 * (x + 4) ** 2 - y * 0.35)), "torn", lambda i, j: (i, j) in {(3, 0), (3, 2)})
    p.bar([(20, 3.5, 5), (24, 2, 3.4), (28, -1, 4.2)], 4.2, 0.9, "torn", "O")
    return p


def pipe(seed):
    """A big pipe, squashed in the middle, with bolted flanges and a burst end."""
    p = Piece(seed)
    sides, rings = 16, []
    for k in range(11):
        x = -28 + k * 5.6
        dent = math.exp(-(((k - 6) / 1.7) ** 2))
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            y, z = math.cos(a) * 6 * (1 + 0.28 * dent), math.sin(a) * 6 * (1 - 0.55 * dent)
            fray = (1.6 * p.r.random() if i % 2 else -0.4) if k == 10 else 0
            ring.append(Vector((x - fray * 1.6, y * (1 + fray * 0.09), z * (1 + fray * 0.09) - dent * 1.4)))
        rings.append(ring)
    inner = [[Vector((v.x, v.y * 0.86, (v.z + 1.4 * math.exp(-(((k - 6) / 1.7) ** 2))) * 0.86 - 1.4 * math.exp(-(((k - 6) / 1.7) ** 2)))) for v in ring] for k, ring in enumerate(rings)]
    p.loft(rings + [inner[-1]], "plate", None, round=True)
    p.loft(list(reversed([rings[0]] + inner)), "torn", None, round=True)
    for x in (-28, -10.5):
        p.lathe(turned(x, 0, 0, ry=math.pi / 2), [(5.8, -0.2), (7.9, 0), (8.2, 0.4), (8.2, 1.4), (7.9, 1.8), (5.8, 2)], 20, "steel", None)
        for i in range(10):
            a = 2 * math.pi * i / 10
            p.bolt(turned(x + 1.8, math.cos(a) * 7.05, math.sin(a) * 7.05, ry=math.pi / 2), 0.45)
    return p


def gear(seed):
    """A drive wheel: toothed rim, web with holes, stepped hub with bolts."""
    p = Piece(seed)
    teeth, outer, web = 18, [], []
    for i in range(teeth):
        for part, radius in ((0.0, 14), (0.22, 14), (0.34, 16.4), (0.62, 16.4), (0.76, 14)):
            a = 2 * math.pi * (i + part) / teeth
            broken = i in (3, 4) and radius > 15
            outer.append((a, 14.3 if broken else radius))
    half = 5.0

    def ring(scale, z, flat=None):
        return [Vector((math.cos(a) * (flat or r * scale), math.sin(a) * (flat or r * scale), z)) for a, r in outer]

    p.loft([ring(1, 0, 11.6), ring(0.975, -half), ring(1, -half + 0.5), ring(1, half - 0.5), ring(0.975, half), ring(1, 0, 11.6)], "steel", None)
    for z in (-1, 1):
        p.lathe(turned(0, 0, 0, rx=0 if z > 0 else math.pi), [(11.9, 1.2), (6.2, 2.0), (6.0, 4.6), (5.4, 5.2), (4.2, 5.2), (4.0, 6.6), (3.5, 7.0), (2.2, 7.0), (2.0, 5.5)], 24, ["plate", "steel", "steel", "steel", "steel", "steel", "steel", "torn"], "torn")
        for i in range(6):
            a = 2 * math.pi * i / 6
            p.bolt(turned(math.cos(a) * 4.8, math.sin(a) * 4.8, z * 5.2, rx=0 if z > 0 else math.pi), 0.5)
            p.bar([(math.cos(a) * 5.8, math.sin(a) * 5.8, z * 2.6), (math.cos(a) * 12, math.sin(a) * 12, z * 2.6)], 1.3, 2.6, "steel", "O", caps=None)
    return p


def hull(seed):
    """A chunk of some robot's torso: two layers of armor on a broken frame, with hoses and a vent."""
    p = Piece(seed)
    r = p.r
    p.slab(turned(0, 0, -7, ry=0.05), 25, 17, 10, "ribs", "steel", 3.2, 0.5)
    p.slab(turned(-2.5, 0.5, 3.2, rx=0.06, ry=-0.08), 21, 18.5, 2.6, "plate", "bolts", 4.2, 0.5)
    p.slab(turned(-5, 0, 5.9, rx=0.06, ry=-0.08), 11, 11, 1.5, "plate", "steel", 2.6, 0.35)
    p.slab(turned(0, -8.4, -2, rx=math.pi / 2 + 0.1), 19, 10, 2.0, "plate", "bolts", 2.4, 0.4)
    p.slab(turned(1, 8.4, -2, rx=-math.pi / 2 - 0.14), 16, 10, 1.8, "plate", "bolts", 2.4, 0.4)
    for y in (-6, 0, 6):
        p.bar([(9, y, -2), (14, y * 1.1, -1.4 + r.random()), (18 + r.uniform(-2, 1), y * 1.2, r.uniform(-1, 3))], 1.8, 2.6, "steel", "I")
    for i, (y, z) in enumerate(((-3.5, -4.5), (2.6, -5), (4.4, 0.6))):
        p.tube([(10, y, z), (14, y, z + 0.4), (17, y + 1.5, z - 1.5), (18 + i, y + 2.2, z - 4.5)], 0.85, 8, "rubber")
    for x in (-10, -5, 0, 5):
        p.slab(turned(x, -10.6, -2.2, rx=math.pi / 2 + 0.5), 4.2, 5, 0.5, "steel", "torn", 0, 0.15)
    for x, y in ((-11, -6.5), (-11, 6.5), (5.5, -6.5), (5.5, 6.5)):
        p.bolt(turned(x, y, 5.9 + x * 0.08 + y * 0.06), 0.7)
    return p


def engine(seed):
    """An engine block: crankcase, two banks of finned cylinders, manifold pipes and a flywheel."""
    p = Piece(seed)
    p.slab(turned(0, 0, -9), 26, 14, 9, "ribs", "bolts", 2.5, 0.6)
    p.slab(turned(0, 0, -10.6), 28, 11, 2.2, "steel", "torn", 1.5, 0.4)
    for side in (-1, 1):
        for i in range(4):
            place = turned(-9 + i * 6, side * 3.6, -1.5, rx=-side * 0.55)
            profile = [(2.5, 0)]
            for k in range(5):
                z = 1 + k * 1.5
                profile += [(2.1, z), (2.8, z + 0.15), (2.8, z + 0.75), (2.1, z + 0.9)]
            p.lathe(place, profile + [(2.5, 8.6), (2.5, 9.8), (1.9, 10.4)], 12, "steel", "torn")
            x, y = -9 + i * 6, side * 9.2
            p.tube([(x, y * 0.82, 4.2), (x, y + side * 1.2, 3.4), (x + 0.6, y + side * 1.6, 0.5), (x + 1.2, y + side * 1.0, -2.5)], 0.95, 8, "torn", caps=None)
        p.tube([(-12, side * 10.3, -2.8), (0, side * 10.5, -2.9), (12, side * 10.2, -2.5), (15, side * 8, -1.5)], 1.5, 10, "torn")
    p.lathe(turned(13, 0, -4, ry=math.pi / 2), [(6.4, 0), (6.8, 0.4), (6.8, 2.2), (6.3, 2.6), (3.2, 2.0), (2.8, 3.6), (1.6, 3.9)], 24, "steel", "steel")
    p.slab(turned(0, 0, 3), 17, 4, 2.2, "plate", "bolts", 1, 0.35)
    p.slab(turned(-3, 0, 5), 7, 5.4, 3.2, "ribs", "steel", 1, 0.35)
    return p


def bale(seed):
    """Scrap that a press crushed into one lump: crumpled sheet, beams, pipes and wheels that stick out of it."""
    p = Piece(seed)
    r = p.r
    for k in range(9):
        a, b = k * 2.4 + r.random(), r.uniform(-0.75, 0.75)
        place = Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(b, 4, "X") @ Matrix.Translation((0, 0, r.uniform(6.5, 11)))
        bend = buckle(seed * 10 + k, 4.5, r.uniform(-5, -2), 14)
        p.sheet(r.uniform(16, 25), r.uniform(12, 19), 0.8, 6, 5, lambda x, y: place @ bend(x, y), r.choice(["plate", "ribs", "plate", "torn"]), lambda i, j: (i, j) in {(0, 0), (5, 4)} or (i, j) == (k % 6, 0))
    for k in range(5):
        a, z = r.uniform(0, 6.3), r.uniform(-8, 10)
        d = Vector((math.cos(a), math.sin(a), r.uniform(-0.2, 0.5)))
        s = Vector((0, 0, z)) - d * 12
        p.bar([s, s + d * 13, s + d * 20 + Vector((1, 1, 0)), s + d * r.uniform(25, 29) + Vector((2.5, 1, 1.5))], 3.2, 4, "steel", r.choice("IL"))
    for k in range(3):
        a, z = r.uniform(0, 6.3), r.uniform(-5, 9)
        d = Vector((math.cos(a), math.sin(a), 0.2))
        p.tube([Vector((0, 0, z)) - d * 6, Vector((0, 0, z)) + d * 9, Vector((0, 0, z)) + d * 16.5], r.uniform(1.6, 2.6), 10, "plate", 0.35)
    p.lathe(turned(8, -6, 6, rx=1.0, ry=0.5), [(3, -2), (6.5, -2), (7, -1.5), (7, 1.5), (6.5, 2), (3, 2), (2.6, 1)], 16, "steel", "torn")
    for k in range(5):
        p.slab(turned(r.uniform(-4, 4), r.uniform(-4, 4), -14 + k * 2.6, r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), k * 1.3), r.uniform(20, 25), r.uniform(15, 20), r.uniform(3, 5), r.choice(["plate", "torn"]), r.choice(["ribs", "bolts", "torn"]), r.uniform(1, 5), 0.5)
    return p


def tire(seed):
    """A blown crawler tire with lugs and a steel rim."""
    p = Piece(seed)
    p.lathe(Matrix.Identity(4), [(7.2, -3.2), (9.5, -4.0), (12.6, -3.6), (13.6, -2.6), (13.8, 0), (13.6, 2.6), (12.6, 3.6), (9.5, 4.0), (7.2, 3.2)], 28, "rubber", None)
    for i in range(22):
        a = 2 * math.pi * i / 22
        place = Matrix.Rotation(a, 4, "Z") @ turned(13.5, 1.5 if i % 2 else -1.5, 0, ry=math.pi / 2) @ Matrix.Rotation(0.4 if i % 2 else -0.4, 4, "Z")
        p.slab(place, 4.2, 1.7, 1.2, "rubber", "rubber", 0, 0.25)
    p.lathe(Matrix.Identity(4), [(7.6, -3.3), (7.3, -3.5), (6.6, -3.3), (6.2, -1.2), (3.0, -0.4), (2.6, -1.2), (1.6, -1.2), (1.6, 1.2), (2.6, 1.2), (3.0, 0.4), (6.2, 1.2), (6.6, 3.3), (7.3, 3.5), (7.6, 3.3)], 24, "steel", None)
    for i in range(6):
        a = 2 * math.pi * i / 6
        p.bolt(turned(math.cos(a) * 4.5, math.sin(a) * 4.5, 0.75), 0.5)
    return p


def cable(seed):
    """Torn cables that spill out of a clamp."""
    p = Piece(seed)
    r = p.r
    p.lathe(turned(-13, 0, 2.6, ry=math.pi / 2), [(2.2, -1.5), (3.1, -1.2), (3.1, 1.2), (2.2, 1.5)], 12, "steel", "torn")
    for k in range(6):
        a = k * 1.05
        pts = [(-18 - r.random() * 3, math.cos(a) * 1.8, 2.6 + math.sin(a) * 1.8), (-13, math.cos(a) * 1.5, 2.6 + math.sin(a) * 1.5)]
        y, z, spread = math.cos(a) * 1.5, 2.6 + math.sin(a) * 1.5, (k - 2.5) * 1.1
        for i in range(1, 8):
            pts.append((-13 + i * r.uniform(3.4, 4.6), y + spread * i * 0.35 + math.sin(i * 1.3 + k) * 1.6, max(z * (1 - i / 4), 0.8) + abs(math.sin(i * 0.9 + k)) * 1.1))
        p.tube(pts, r.uniform(0.6, 0.95), 8, "rubber" if k % 3 else "torn")
    return p


# name: (shape, studs along x, y and z)
KIT = {
    "PlateA": (lambda: plate(3, 1.5), (44, 26, 9)),
    "PlateB": (lambda: plate(6, 6.0), (40, 26, 14)),
    "Beam": (lambda: beam(2), (58, 9, 20)),
    "Pipe": (lambda: pipe(4), (58, 16, 16)),
    "Gear": (lambda: gear(5), (32, 32, 14)),
    "Hull": (lambda: hull(7), (32, 23, 17)),
    "Engine": (lambda: engine(8), (33, 25, 21)),
    "Bale": (lambda: bale(9), (38, 36, 32)),
    "Tire": (lambda: tire(10), (28, 28, 8)),
    "Cable": (lambda: cable(11), (34, 12, 5)),
}


def build():
    return {name: shape().finish(name, size) for name, (shape, size) in KIT.items()}


def main():
    out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
    os.makedirs(os.path.join(out, "scrap"), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, o in build().items():
        print("SCRAP", name, "triangles", sum(len(f.vertices) - 2 for f in o.data.polygons), "size", [round(x, 1) for x in o.dimensions])
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, "scrap", name + ".glb"), export_format="GLB", export_yup=True, use_selection=True)


if __name__ == "__main__":
    main()
