"""Models the wrecks of the arena: python wrecks.py -- <out folder>

Every wreck is a function that adds pieces to a Wreck. Sizes are studs, z is up, and the middle of the ground under the
wreck is the origin. A mech is about 100 studs tall, and the biggest is 330.

The faces lie on the cells of one picture sheet (wreck_textures.py): a plate shows a whole cell, a long or small face a
piece of one. So one set of pictures dresses all wrecks, and each has the paint of its own meshes. `solid` boxes are what
mechs and shots touch.
"""

import json
import math
import os
import random
import sys

import bpy  # before bmesh, which it brings along
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wreck_textures import CELLS

# How many studs a cell covers on faces that show only a piece of it.
COVER = 80
# From this size on, a face gets a cell of its own, unless it is this much longer than wide.
WHOLE, LONG = 20, 2.7
# Kinds of faces that pick from several cells. Calm ones come up more often, so a busy one stands out.
KINDS = {
    "armor": ["calm"] * 5 + ["split"] * 3 + ["hatch", "cross", "cross", "band", "patched", "vents", "code"],
    "plain": ["calm"],
    "old": ["patched", "calm", "rust", "split"],
    "wall": ["concrete"] * 4 + ["slab"],
    "lining": ["concrete"] * 11 + ["slab"],
    "ribbed": ["corrugated"],
}
# Cells without letters on them can be shown the other way around.
MIRRORED = {"calm", "split", "cross", "patched", "vents", "rust", "steel", "concrete", "slab"}
PAINT = {
    "bone": "#C4BDAB", "ochre": "#C98F2A", "red": "#8E3B28", "teal": "#3E7074", "sage": "#8A9A8C", "slate": "#66717A",
    "orange": "#C4602A",
}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def move(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def turn(degrees, axis="Z"):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def along(p, q):
    """A frame at p whose Z points at q."""
    return Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("Z", "Y").to_matrix().to_4x4()


class Wreck:
    def __init__(self, name, seed=1):
        self.name, self.random = name, random.Random(seed)
        self.meshes = {}  # (paint, how wide its edges are cut): points, faces, uvs and which faces are round
        self.solid = []
        self.spots = []
        self.base = Matrix()

    def _mesh(self, paint, cut):
        return self.meshes.setdefault((paint, cut), ([], [], [], []))

    def _rect(self, kind, wide, tall):
        """The part of the sheet for a face, as left, bottom, right and top from 0 to 1."""
        names = KINDS.get(kind, [kind])
        if kind == "ribbed" or kind == "corrugated" and wide > tall * 1.6:  # half a cell: the upper one has letters
            column, row = CELLS["corrugated"]
            b = 0.03 if kind == "ribbed" else self.random.choice((0.03, 0.51))
            c = 0.988 if wide > tall * 1.6 else 0.5
            return (column + 0.012) / 4, (3 - row + b) / 4, (column + c) / 4, (3 - row + b + 0.46) / 4
        whole = min(wide, tall) >= WHOLE and max(wide, tall) / min(wide, tall) <= LONG
        name = self.random.choice(names) if whole else names[0]
        column, row = CELLS[name]
        a, b, c, d = 0.012, 0.012, 0.988, 0.988
        if not whole:
            w, h = min(wide / COVER, 0.9), min(tall / COVER, 0.9)
            a, b = self.random.uniform(0.05, 0.95 - w), self.random.uniform(0.05, 0.95 - h)
            c, d = a + w, b + h
        if name in MIRRORED and self.random.random() < 0.5:
            a, c = c, a
        return (column + a) / 4, (3 - row + b) / 4, (column + c) / 4, (3 - row + d) / 4

    def face(self, paint, kind, points, cut=1.0):
        """A flat face of four points, from the lower left one on, as seen from outside."""
        p = [self.base @ Vector(q) for q in points]
        wide = ((p[1] - p[0]).length + (p[2] - p[3]).length) / 2
        tall = ((p[3] - p[0]).length + (p[2] - p[1]).length) / 2
        if wide < 0.01 or tall < 0.01:
            return
        a, b, c, d = self._rect(kind, wide, tall)
        verts, faces, uvs, round_ = self._mesh(paint, cut)
        n = len(verts)
        verts.extend(p)
        faces.append((n, n + 1, n + 2, n + 3))
        uvs.append(((a, b), (c, b), (c, d), (a, d)))
        round_.append(False)

    def box(self, paint, kind, size, frame=Matrix(), taper=(1, 1), shift=(0, 0), cut=1.0, sides=None):
        """A box on its middle. `taper` is how wide its top is, and `sides` another kind for its narrow faces."""
        x, y, z = (v / 2 for v in size)
        low = [Vector((a * x, b * y, -z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        high = [Vector((a * x * taper[0] + shift[0], b * y * taper[1] + shift[1], z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        p = [frame @ v for v in low + high]
        verts, faces, uvs, round_ = self._mesh(paint, cut)
        n = len(verts)
        verts.extend(self.base @ v for v in p)
        widest = sorted((size[0] * size[1], size[1] * size[2], size[0] * size[2]))[1]
        for q, area in (
            ((0, 1, 5, 4), size[0] * size[2]), ((1, 2, 6, 5), size[1] * size[2]), ((2, 3, 7, 6), size[0] * size[2]),
            ((3, 0, 4, 7), size[1] * size[2]), ((4, 5, 6, 7), size[0] * size[1]), ((3, 2, 1, 0), size[0] * size[1]),
        ):
            w = [verts[n + i] for i in q]
            wide = ((w[1] - w[0]).length + (w[2] - w[3]).length) / 2
            tall = ((w[3] - w[0]).length + (w[2] - w[1]).length) / 2
            a, b, c, d = self._rect(sides if sides and area < widest else kind, max(wide, 0.1), max(tall, 0.1))
            faces.append(tuple(n + i for i in q))
            uvs.append(((a, b), (c, b), (c, d), (a, d)))
            round_.append(False)

    def bar(self, paint, kind, p, q, thick, deep=None, cut=0.0):
        length = (Vector(q) - Vector(p)).length
        if length > 0.01:
            # Turned so that the length lies along the width of the picture, where the lines of the steel run.
            frame = along(p, q) @ move(0, 0, length / 2) @ turn(-90, "Y")
            self.box(paint, kind, (length, deep or thick, thick), frame, cut=cut)

    def truss(self, paint, p, q, wide, step, thick, kind="steel"):
        """A girder of four rails with braces between them."""
        length = (Vector(q) - Vector(p)).length
        frame = along(p, q)
        count, h = max(1, round(length / step)), wide / 2
        corners = [(-h, -h), (h, -h), (h, h), (-h, h)]
        at = lambda x, y, z: frame @ Vector((x, y, z))
        for x, y in corners:
            self.bar(paint, kind, at(x, y, 0), at(x, y, length), thick * 1.5)
        for i in range(count + 1):
            for a in range(4):
                (x0, y0), (x1, y1) = corners[a], corners[(a + 1) % 4]
                low, high = i * length / count, (i + 1) * length / count
                self.bar(paint, kind, at(x0, y0, low), at(x1, y1, low), thick)
                if i < count:
                    if (i + a) % 2:
                        x0, y0, x1, y1 = x1, y1, x0, y0
                    self.bar(paint, kind, at(x0, y0, low), at(x1, y1, high), thick * 0.8)

    def tube(self, paint, kind, rings, frame=Matrix(), panels=8, faces=6, keep=None, inside=False, caps=None):
        """A round wall through rings of (radius, height). It has `panels` plates around, each of `faces` flat faces.

        `keep(angle, index)` can leave faces out, `inside` turns it to face its axis, and `caps` closes the ends with a kind.
        """
        verts, polygons, uvs, round_ = self._mesh(paint, 0.0)
        count = panels * faces
        n = len(verts)
        for radius, z in rings:
            for i in range(count):
                a = 2 * math.pi * i / count
                verts.append(self.base @ frame @ Vector((math.cos(a) * radius, math.sin(a) * radius, z)))
        for j in range(len(rings) - 1):
            tall = math.hypot(rings[j + 1][0] - rings[j][0], rings[j + 1][1] - rings[j][1])
            for k in range(panels):
                a, b, c, d = self._rect(kind, 2 * math.pi * max(rings[j][0], rings[j + 1][0], 1) / panels, max(tall, 0.1))
                for i in range(faces):
                    m = k * faces + i
                    if keep and not keep(2 * math.pi * (m + 0.5) / count, j):
                        continue
                    u0, u1 = a + (c - a) * i / faces, a + (c - a) * (i + 1) / faces
                    q = (n + j * count + m, n + j * count + (m + 1) % count, n + (j + 1) * count + (m + 1) % count, n + (j + 1) * count + m)
                    uv = ((u0, b), (u1, b), (u1, d), (u0, d))
                    if inside:
                        q, uv = tuple(reversed(q)), tuple(reversed(uv))
                    polygons.append(q)
                    uvs.append(uv)
                    round_.append(True)
        for j, up in ((0, False), (len(rings) - 1, True)) if caps else ():
            radius = rings[j][0]
            a, b, c, d = self._rect(caps, radius * 1.8, radius * 1.8)
            ring = [n + j * count + i for i in range(count)]
            uv = [((a + c) / 2 + (c - a) / 2 * math.cos(2 * math.pi * i / count), (b + d) / 2 + (d - b) / 2 * math.sin(2 * math.pi * i / count)) for i in range(count)]
            polygons.append(tuple(ring if up else reversed(ring)))
            uvs.append(tuple(uv if up else reversed(uv)))
            round_.append(True)

    def surface(self, paint, kind, grid, panel=(3, 3), keep=None, back=None):
        """A bent sheet through rows of points. Each `panel` of faces shows one cell, and `back` is the kind on its other side."""
        tall = len(grid[0])

        def under(i, j):  # the same place on the other side of the sheet, which is 2 studs thick
            a = Vector(grid[min(i + 1, len(grid) - 1)][j]) - Vector(grid[max(i - 1, 0)][j])
            b = Vector(grid[i][min(j + 1, tall - 1)]) - Vector(grid[i][max(j - 1, 0)])
            return Vector(grid[i][j]) - a.cross(b).normalized() * 2

        for turned, look in ((False, kind), (True, back)) if back else ((False, kind),):
            verts, polygons, uvs, round_ = self._mesh(paint, 0.0)
            n = len(verts)
            verts.extend(self.base @ (under(i, j) if turned else Vector(grid[i][j])) for i in range(len(grid)) for j in range(tall))
            for i0 in range(0, len(grid) - 1, panel[0]):
                for j0 in range(0, tall - 1, panel[1]):
                    a, b, c, d = self._rect(look, WHOLE * 2, WHOLE * 2)
                    for i in range(i0, min(i0 + panel[0], len(grid) - 1)):
                        for j in range(j0, min(j0 + panel[1], tall - 1)):
                            if keep and not keep(i, j):
                                continue
                            u = [a + (c - a) * (i + k - i0) / panel[0] for k in (0, 1)]
                            v = [b + (d - b) * (j + k - j0) / panel[1] for k in (0, 1)]
                            q = [n + i * tall + j, n + (i + 1) * tall + j, n + (i + 1) * tall + j + 1, n + i * tall + j + 1]
                            uv = [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])]
                            polygons.append(tuple(reversed(q)) if turned else tuple(q))
                            uvs.append(tuple(reversed(uv)) if turned else tuple(uv))
                            round_.append(True)

    def pipe(self, paint, kind, p, q, radius, panels=2, faces=6, flange=0.0):
        """A closed pipe, with a flange at every `flange` studs."""
        length = (Vector(q) - Vector(p)).length
        frame = along(p, q)
        parts = max(1, round(length / (radius * 6)))
        self.tube(paint, kind, [(radius, length * i / parts) for i in range(parts + 1)], frame, panels, faces, caps="steel")
        if flange:
            for i in range(int(length // flange) + 1):
                z = min(i * flange, length - 1)
                self.tube(paint, "steel", [(radius, z - 3), (radius * 1.28, z - 2), (radius * 1.28, z + 2), (radius, z + 3)], frame, panels, faces)

    def armor(self, paint, size, frame=Matrix(), taper=(1, 1), thick=0.06, holes=0.07, cut=1.0):
        """A big armored block: a dark core, large plates of two depths with gaps on every side, and a cap."""
        w = self.random
        half = [v / 2 for v in size]
        self.box(paint, "machine", tuple(v * 0.93 for v in size), frame, taper, cut=0.0)
        deep = min(size) * thick
        ideal = min(size) * 0.62
        rows = max(1, min(3, round(size[2] / ideal)))
        # The rows differ in height, or a block reads as a stack of bricks.
        edges = {1: (-0.5, 0.5), 2: (-0.5, 0.1, 0.5), 3: (-0.5, -0.08, 0.27, 0.5)}[rows]
        for axis in (0, 1):
            for side in (-1, 1):
                wide, out, lean_by, narrow = (size[1], half[0], taper[0], taper[1]) if axis == 0 else (size[0], half[1], taper[1], taper[0])
                lean = math.atan2(out * (1 - lean_by), size[2]) * side
                for j, (low, high) in enumerate(zip(edges, edges[1:])):
                    count = max(1, min(4, round(wide / ideal / 1.15)))
                    if count > 1 and j % 2:
                        count -= 1
                    for i in range(count):
                        if w.random() < holes:
                            continue
                        middle = (low + high) / 2
                        shrink = 1 + (middle + 0.5) * (narrow - 1)
                        at = out * (1 + (middle + 0.5) * (lean_by - 1))
                        across = ((i + 0.5) / count - 0.5) * wide * shrink
                        extra = deep * (1.35 if (i + j) % 2 else 1.0)
                        plate = (wide * shrink / count * 0.965, extra * 2, size[2] * (high - low) * 0.965)
                        if axis == 0:
                            t = move(side * at, across, middle * size[2]) @ turn(math.degrees(-lean), "Y") @ turn(90)
                        else:
                            t = move(across, side * at, middle * size[2]) @ turn(math.degrees(lean), "X")
                        self.box(paint, "armor", plate, frame @ t, cut=cut, sides="plain")
        top = (size[0] * taper[0], size[1] * taper[1])
        self.box(paint, "armor", (top[0] * 0.9, top[1] * 0.9, deep * 2), frame @ move(0, 0, half[2]), (0.9, 0.9), cut=cut, sides="plain")
        self.box(paint, "machine", (top[0] * 0.5, top[1] * 0.4, deep * 2.4), frame @ move(0, 0, half[2] + deep), (0.85, 0.85), cut=cut)

    def block(self, size, frame=Matrix(), shape="Block"):
        """What mechs and shots touch: an invisible box, or a cylinder along Z."""
        self.solid.append({"shape": shape, "size": [round(v, 2) for v in size], "frame": self.base @ frame})

    def spot(self, x, y, z=4.0):
        self.spots.append(tuple(self.base @ Vector((x, y, z))))

    def center(self, x, y):
        """Moves the whole wreck so that this point becomes its middle."""
        by = move(-x, -y)
        for verts, *_ in self.meshes.values():
            verts[:] = [by @ v for v in verts]
        for box in self.solid:
            box["frame"] = by @ box["frame"]
        self.spots = [tuple(by @ Vector(p)) for p in self.spots]

    def objects(self):
        """One Blender object for each paint, with cut edges and soft shading."""
        made = {}
        for (paint, cut), (verts, faces, uvs, round_) in self.meshes.items():
            mesh = bpy.data.meshes.new(f"{self.name}_{paint}")
            mesh.from_pydata([tuple(v) for v in verts], [], faces)
            layer = mesh.uv_layers.new(name="UVMap")
            layer.data.foreach_set("uv", [v for face in uvs for corner in face for v in corner])
            mesh.shade_smooth()
            mesh.set_sharp_from_angle(angle=math.radians(32))
            thing = bpy.data.objects.new(mesh.name, mesh)
            bpy.context.scene.collection.objects.link(thing)
            if cut:
                edge = thing.modifiers.new("cut", "BEVEL")
                edge.width, edge.segments, edge.limit_method = cut, 1, "ANGLE"
                edge.angle_limit, edge.harden_normals = math.radians(40), True
            made.setdefault(paint, []).append(thing)
        return made


# --- the wrecks -------------------------------------------------------------------------------------------------------


def container(w, paint, frame, open_=False):
    """A freight container, 130 by 53 by 51 studs."""
    # The letters are white, so white containers have none.
    w.box(paint, "ribbed" if paint == "bone" else "corrugated", (124, 47, 47), frame, cut=0.0)
    for x in (-62, 62):
        for y in (-24, 24):
            w.box(paint, "plain", (6, 6, 51), frame @ move(x, y), cut=0.8)
    for z in (-23.5, 23.5):
        for y in (-24.5, 24.5):
            w.box(paint, "plain", (120, 4.5, 5), frame @ move(0, y, z), cut=0.8)
        for x in (-63, 63):
            w.box(paint, "plain", (4.5, 44, 5), frame @ move(x, 0, z), cut=0.8)
    w.box(paint, "doors", (2, 43, 42), frame @ move(63.4), cut=0.4)
    for y in (-15, -6, 6, 15):
        w.bar(paint, "steel", frame @ Vector((65.4, y, -21)), frame @ Vector((65.4, y, 21)), 1.8)
    w.block((130, 53, 51), frame)


def container_yard():
    w = Wreck("ContainerYard", 3)
    colors = ["ochre", "red", "teal", "bone"]
    stacks = [(-145, -165, 3), (0, -172, 4), (145, -160, 2), (-155, 5, 2), (160, 15, 4), (-142, 154, 4), (10, 166, 1), (140, 156, 3)]
    for x, y, high in stacks:
        for level in range(high):
            lean = turn(w.random.uniform(-7, 7))
            frame = move(x + w.random.uniform(-9, 9), y + w.random.uniform(-6, 6), 26 + level * 51.5) @ lean
            container(w, w.random.choice(colors), frame)
    # One that slid off its stack.
    container(w, "red", move(-40, 60, 46) @ turn(38) @ turn(33, "Y"))
    for x, y in ((0, -15), (90, -80), (-90, 95), (80, 95)):
        w.spot(x, y)
    w.center(4, -6)
    return w


def cooling_tower():
    """A cooling tower with its side torn open, wide enough to walk in."""
    w = Wreck("CoolingTower", 4)
    high, foot = 640, 245
    rings = []
    for i in range(15):
        t = i / 14
        rings.append((foot * (0.62 + 0.38 * abs(1 - t / 0.72) ** 1.7 if t < 0.72 else 0.62 + 0.10 * ((t - 0.72) / 0.28) ** 1.5), 92 + (high - 92) * t))

    def keep(a, j):
        return j <= 13 - 14 * math.exp(-(((a - 1.2) / 0.42) ** 2)) - 2.2 * math.sin(a * 7) ** 2 * (a > 3.4)

    for inside, less in ((False, 0), (True, 13)):
        shell = [(r - less, z) for r, z in rings]
        for first, last, paint, kind in ((0, 10, "bone", "wall"), (10, 12, "ochre", "hazard"), (12, 14, "bone", "wall")):
            w.tube(paint, "lining" if inside else kind, shell[first : last + 1], panels=16, faces=5, inside=inside, keep=lambda a, j, first=first: keep(a, j + first))
    # The broken edge shows how thick the wall is.
    count = 80
    for j in range(14):
        for i in range(count):
            a0, a1 = 2 * math.pi * i / count, 2 * math.pi * (i + 1) / count
            here, beside, above = (keep((a0 + a1) / 2, j), keep((a1 + a1 + a1 - a0) / 2 % (2 * math.pi), j), j < 13 and keep((a0 + a1) / 2, j + 1))
            at = lambda a, k, less: (math.cos(a) * (rings[k][0] - less), math.sin(a) * (rings[k][0] - less), rings[k][1])
            if here and not above:
                w.face("bone", "concrete", [at(a0, j + 1, 0), at(a1, j + 1, 0), at(a1, j + 1, 13), at(a0, j + 1, 13)], 0.0)
            if here != beside:
                q = [at(a1, j, 13), at(a1, j, 0), at(a1, j + 1, 0), at(a1, j + 1, 13)]
                w.face("bone", "concrete", q if here else [q[1], q[0], q[3], q[2]], 0.0)
    r = rings[0][0]
    for i in range(24):
        a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 0.5) / 24
        if abs(b - 1.2) < 0.3:
            continue
        for c in (a, 2 * math.pi * (i + 1) / 24):
            w.bar("bone", "concrete", (math.cos(b) * (r + 20), math.sin(b) * (r + 20), -8), (math.cos(c) * (r - 4), math.sin(c) * (r - 4), 96), 14, cut=1.5)
    w.tube("bone", "concrete", [(r + 7, 84), (r + 7, 102)], panels=16, faces=5, keep=lambda a, j: abs(a - 1.2) > 0.3)
    for i in range(24):
        a = 2 * math.pi * (i + 0.5) / 24
        if abs(a - 1.2) < 0.42:
            continue
        tall = high - 60 if math.sin(a * 7) ** 2 < 0.5 or a < 3.4 else high - 150
        low = 90 if i % 2 else -8
        # The wall leans in, so its solid shape is two boxes on top of each other.
        for z0, z1, at in ((low, 320, r * 0.92), (320, tall, r * 0.68)):
            w.block((22, 2 * math.pi * at / 24 + 4, z1 - z0), turn(math.degrees(a)) @ move(at, 0, (z0 + z1) / 2) @ turn(-12 if z1 <= 320 else -4, "Y"))
    # What fell out of the hole.
    for x, y, z, s, t in ((150, 235, 24, 70, 24), (60, 260, 16, 52, 70), (190, 170, 14, 44, 10)):
        frame = move(x, y, z) @ turn(t) @ turn(16, "X")
        w.box("bone", "slab", (s, s * 0.8, 30), frame, (0.86, 0.9), cut=2)
        w.block((s, s * 0.8, 30), frame)
    for x, y in ((0, 0), (70, -40), (-70, 40), (90, 250)):
        w.spot(x, y)
    w.center(14, 19)
    return w


def tank(w, x, y, radius, high, paint, lean=0.0):
    frame = move(x, y, -4) @ turn(lean, "X")
    courses = max(2, round(high / 62))
    w.tube(paint, "armor", [(radius, high * i / courses) for i in range(courses + 1)], frame, max(6, round(radius / 11)), 5)
    w.tube(paint, "plain", [(radius, high), (radius * 0.97, high + 6), (radius * 0.6, high + radius * 0.16), (radius * 0.12, high + radius * 0.23)], frame, 8, 6, caps="steel")
    for i in range(courses + 1):
        z = high * i / courses
        w.tube(paint, "steel", [(radius, z - 4), (radius + 4, z - 3), (radius + 4, z + 3), (radius, z + 4)], frame, 8, 6)
    # A stair winds up around it: steps between two beams, with a rail on the outer one.
    steps = int((high - 6) / 6)
    at = lambda i, out, z: frame @ turn(math.degrees(0.4 + i * 9 / (radius + 9))) @ Vector((radius + out, 0, 6 + i * 6 + z))
    for i in range(steps):
        w.box(paint, "steel", (17, 9, 2), frame @ turn(math.degrees(0.4 + i * 9 / (radius + 9))) @ move(radius + 11, 0, 6 + i * 6), cut=0.0)
    for i in range(0, steps - 1, 3):
        j = min(i + 3, steps - 1)
        w.bar(paint, "steel", at(i, 20, 0), at(j, 20, 0), 2.6, 7)
        w.bar(paint, "steel", at(i, 2, 0), at(j, 2, 0), 2.6, 7)
        w.bar(paint, "steel", at(i, 20, 17), at(j, 20, 17), 1.8)
        w.bar(paint, "steel", at(i, 20, 0), at(i, 20, 17), 1.8)
    w.block((radius * 2, radius * 2, high + 6), frame @ move(0, 0, high / 2 + 3), "Cylinder")


def tank_farm():
    w = Wreck("TankFarm", 5)
    tank(w, -140, 60, 105, 215, "bone")
    tank(w, 110, 130, 88, 180, "bone")
    tank(w, 70, -140, 76, 255, "ochre")
    for z in (68, 100):
        for p, q in (((-140, 60), (70, -140)), ((70, -140), (110, 130)), ((110, 130), (245, 60)), ((245, 60), (235, -165))):
            w.pipe("red", "plain", (*p, z), (*q, z), 14, flange=70)
    for x, y in ((180, 94), (245, 60), (241, -52), (235, -165), (-30, -45)):
        w.truss("red", (x, y, -6), (x, y, 58), 26, 28, 3.4)
        w.box("red", "steel", (50, 34, 6), move(x, y, 58), cut=0.8)
        w.block((30, 30, 110), move(x, y, 50))
    # The last one burst and lies on its side.
    lying = move(-80, -190, 58) @ turn(24) @ turn(90, "Y")
    w.tube("red", "old", [(62, -110), (62, -40), (62, 30), (62, 96)], lying, 7, 5, keep=lambda a, j: not (j == 2 and 0.6 < a < 2.3))
    w.tube("red", "rust", [(58, -110), (58, -40), (58, 30), (58, 96)], lying, 7, 5, inside=True, keep=lambda a, j: not (j == 2 and 0.6 < a < 2.3))
    w.tube("red", "steel", [(62, -114), (67, -112), (67, -106), (62, -104)], lying, 7, 5)
    w.tube("red", "plain", [(20, -134), (50, -124), (62, -110)], lying, 7, 5, caps="steel")
    w.block((124, 124, 206), lying @ move(0, 0, -7), "Cylinder")
    for x, y in ((-20, 40), (0, -60), (180, 0), (-200, -90)):
        w.spot(x, y)
    w.center(10, -34)
    return w


def crushed_cars():
    """Walls of pressed cars: a maze a mech can duck behind."""
    w = Wreck("CrushedCars", 6)
    for x, y, t, count in ((-118, -168, 0, 3), (24, -188, 90, 2), (160, -108, 0, 3), (-190, 60, 90, 4), (30, -5, 0, 4), (210, 60, 90, 3), (-20, 200, 0, 4)):
        for i in range(count):
            tall = w.random.choice((2, 3, 3, 4))
            row = move(x, y) @ turn(t) @ move((i - (count - 1) / 2) * 57)
            for level in range(tall):
                frame = row @ move(w.random.uniform(-3, 3), w.random.uniform(-5, 5), 21 + level * 43) @ turn(w.random.uniform(-6, 6))
                paint = w.random.choice(("red", "teal", "bone", "ochre", "slate"))
                for sheet in range(4):
                    wide, deep = 54 - w.random.uniform(0, 8), 54 - w.random.uniform(0, 9)
                    lean = turn(w.random.uniform(-5, 5), "X") @ turn(w.random.uniform(-4, 4), "Y")
                    w.box(paint, w.random.choice(("old", "armor", "rust")), (wide, deep, 10.5), frame @ move(w.random.uniform(-3, 3), w.random.uniform(-3, 3), -15.5 + sheet * 10.4) @ lean, (0.94, 0.95), cut=1.4)
                w.box(paint, "machine", (40, 40, 40), frame, cut=0.0)
                for _ in range(3):  # a bumper, an axle or a pipe that sticks out
                    side, at, z = w.random.choice((-1, 1)), w.random.uniform(-20, 20), w.random.uniform(-14, 14)
                    w.bar(paint, "steel", frame @ Vector((at - 13, side * 27, z)), frame @ Vector((at + 13, side * 28, z + w.random.uniform(-5, 5))), 4, cut=0.6)
            w.block((58, 58, tall * 43), row @ move(0, 0, tall * 21.5))
    for x, y in ((0, -110), (130, 60), (-110, 130), (-120, -60)):
        w.spot(x, y)
    return w


def bucket_wheel():
    """A bucket wheel excavator, the biggest machine of a strip mine."""
    w = Wreck("BucketWheel", 7)
    w.base = move(-70, 0) @ turn(28)
    for side in (-1, 1):
        for i in range(13):
            w.box("ochre", "steel", (20, 54, 11), move(-138 + i * 23, side * 88, 6) @ turn(w.random.uniform(-2, 2), "X"), cut=1.2)
        w.armor("ochre", (300, 40, 44), move(0, side * 88, 38), (0.86, 1), cut=1.2)
        for i in range(7):
            w.tube("ochre", "steel", [(21, -29), (21, 29)], move(-114 + i * 38, side * 88, 24) @ turn(90, "X"), 4, 4, caps="machine")
        w.block((300, 58, 64), move(0, side * 88, 32))
    w.armor("ochre", (216, 150, 46), move(0, 0, 78), (0.82, 0.85))
    w.tube("ochre", "machine", [(74, 98), (70, 122)], panels=8, faces=5)
    w.armor("ochre", (190, 116, 96), move(-18, 0, 170), (0.84, 0.9))
    w.armor("bone", (58, 40, 52), move(76, 44, 210), (0.84, 0.92), holes=0)
    w.block((216, 150, 130), move(0, 0, 90))
    w.block((190, 116, 100), move(-18, 0, 170))
    w.truss("ochre", (50, 0, 186), (318, 0, 150), 50, 46, 7)
    w.truss("ochre", (-80, 0, 206), (-250, 0, 262), 40, 44, 6)
    w.truss("ochre", (-12, 0, 216), (-12, 0, 420), 34, 38, 5.5)
    for x, z in ((300, 178), (170, 196), (-240, 282)):
        for side in (-10, 10):
            w.bar("ochre", "steel", (-12, side, 416), (x, side, z), 4)
    w.armor("ochre", (76, 78, 56), move(-240, 0, 232), (0.9, 0.9), holes=0)
    w.block((280, 54, 56), move(182, 0, 168) @ turn(7.6, "Y"))
    w.block((190, 46, 50), move(-165, 0, 234) @ turn(18, "Y"))
    w.block((38, 38, 206), move(-12, 0, 318))
    # The wheel, with a bucket on every spoke.
    wheel = move(322, 0, 146) @ turn(90, "X")
    w.tube("ochre", "plain", [(74, -14), (88, -12), (88, 12), (74, 14)], wheel, 12, 4)
    w.tube("ochre", "steel", [(74, 14), (74, -14)], wheel, 12, 4)
    w.tube("ochre", "machine", [(30, -24), (30, 24)], wheel, 6, 5, caps="machine")
    for i in range(12):
        t = turn(i * 30)
        w.bar("ochre", "steel", wheel @ t @ Vector((26, 0, 0)), wheel @ t @ Vector((78, 0, 0)), 14, 9, cut=1)
        w.box("ochre", "steel", (34, 32, 42), wheel @ t @ move(98), (0.6, 1), cut=1.6)
        w.box("ochre", "hazard", (5, 34, 44), wheel @ t @ move(116, 0) @ turn(12), cut=0.8)
    w.block((230, 230, 40), wheel, "Cylinder")
    w.base = Matrix()
    for x, y in ((185, -185), (-150, 210), (205, 165), (-200, -170)):
        w.spot(x, y)
    return w


def tower_block():
    """A bombed-out building: floors on columns, one corner gone."""
    w = Wreck("TowerBlock", 8)
    storey, across, deep = 78, 104, 98
    gone = lambda f, i, j: f > 1 and i + j > 8 - f
    for f in range(6):
        z = f * storey
        for i in range(5):
            for j in range(4):
                if gone(f, i, j):
                    continue
                x, y = (i - 2) * across, (j - 1.5) * deep
                w.box("bone", "concrete", (24, 24, storey), move(x, y, z + storey / 2 - 4), cut=1.6)
                if f < 3 or i in (0, 4) or j in (0, 3):
                    w.block((24, 24, storey), move(x, y, z + storey / 2 - 4))
                if i < 4 and j < 3 and not gone(f + 1, i + 1, j):
                    w.box("bone", "wall", (across, deep, 11), move(x + across / 2, y + deep / 2, z + storey - 6), cut=1.2, sides="concrete")
                if j in (0, 3) and i < 4 and not gone(f, i + 1, j) and w.random.random() < 0.66:
                    w.box("bone", "wall", (across - 26, 9, 34), move(x + across / 2, y, z + 14), cut=1, sides="concrete")
                    if w.random.random() < 0.5:
                        for k in (-0.25, 0.25):
                            w.box("teal", "steel", (4, 5, 38), move(x + across / 2 + k * across, y, z + 49), cut=0.0)
                        w.box("teal", "steel", (across - 26, 5, 3), move(x + across / 2, y, z + 50), cut=0.0)
                if i in (0, 4) and j < 3 and not gone(f, i, j + 1) and w.random.random() < 0.6:
                    w.box("bone", "wall", (deep - 26, 9, 34), move(x, y + deep / 2, z + 14) @ turn(90), cut=1, sides="concrete")
        # The floor as a few solid slabs, and torn steel at the broken corner.
        for j in range(3):
            count = sum(not gone(f + 1, i + 1, j) for i in range(4))
            if count:
                w.block((count * across, deep, 11), move((count / 2 - 2) * across, (j - 1) * deep, z + storey - 6))
                if count < 4:
                    for _ in range(6):
                        y = (j - 1) * deep + w.random.uniform(-40, 40)
                        x = (count - 2) * across
                        w.bar("red", "rust", (x - 4, y, z + storey - 6), (x + w.random.uniform(14, 40), y + w.random.uniform(-9, 9), z + storey - w.random.uniform(0, 44)), 2.4)
    for x, y, s, t in ((140, 190, 74, 20), (215, 105, 60, 64), (60, 225, 50, 41), (198, 160, 40, 10)):
        frame = move(x, y, 12) @ turn(t) @ turn(14, "X")
        w.box("bone", "slab", (s, s * 0.8, 20), frame, (0.9, 0.88), cut=2)
        w.block((s, s * 0.8, 20), frame)
    w.box("ochre", "code", (150, 6, 58), move(-104, -154, 5.6 * storey + 34) @ turn(4, "Y"), cut=1)
    for x in (-160, -50):
        w.bar("ochre", "steel", (x, -147, 5 * storey + 20), (x, -147, 6 * storey + 10), 7)
    for x, y in ((0, 0), (-104, 0), (-20, 200), (-150, 210)):
        w.spot(x, y)
    return w


def ship_hull():
    """The front half of a cargo ship, on its keel in the dirt and leaning."""
    w = Wreck("ShipHull", 9)
    w.base = turn(32) @ move(-20, 0, -30) @ turn(9, "X")
    long, count, rows = 530, 30, 16

    def side(t, a):
        wide = 96 * (1 - max(0, (t - 0.55) / 0.45) ** 2.2) + 2
        high = 205 + 48 * max(0, (t - 0.6) / 0.4) ** 2
        rake = 62 * max(0, (t - 0.75) / 0.25)
        return Vector((-long / 2 + long * t + rake * a**1.5, wide * min(1, (a * 1.9) ** 0.42), high * a))

    for flip in (1, -1):
        grid = [[Vector((p.x, p.y * flip, p.z)) for p in (side(i / count, j / rows) for j in range(rows + 1))] for i in range(count + 1)]
        # The red of the bottom, a rusty waterline, and the slate of the sides, with a hole that shows the frames.
        for first, last, paint, kind in ((0, 6, "red", "old"), (6, 8, "red", "rust"), (8, 16, "slate", "armor")):
            part = [row[first : last + 1] for row in (grid if flip < 0 else grid[::-1])]
            hole = lambda i, j, first=first: flip > 0 or not (9 <= i <= 14 and 5 <= j + first <= 11 and (i + j) % 7)
            w.surface(paint, kind, part, (3, 4), hole, "steel")
    for i in range(1, 15):
        t = i / 15
        if t > 0.9:
            break
        for flip in (-1, 1):
            points = [side(t, a / 6) * 0.985 for a in range(7)]
            for p, q in zip(points, points[1:]):
                w.bar("red", "rust", (p.x, p.y * flip * 0.93, p.z + 3), (q.x, q.y * flip * 0.93, q.z + 3), 7, 9)
        top = side(t, 1)
        if i % 2:
            w.bar("slate", "steel", (top.x, -top.y * 0.96, top.z - 6), (top.x, top.y * 0.96, top.z - 6), 11, cut=0.8)
    w.box("slate", "old", (200, 184, 9), move(-70, 0, 199), cut=1)
    w.box("slate", "old", (150, 176, 9), move(120, 0, 202), cut=1)
    for i in range(24):  # the rail
        t = 0.04 + i * 0.039
        for flip in (-1, 1):
            p, q = side(t, 1), side(t + 0.039, 1)
            w.bar("bone", "steel", (p.x, p.y * flip, p.z), (p.x, p.y * flip, p.z + 15), 2)
            w.bar("bone", "steel", (p.x, p.y * flip, p.z + 15), (q.x, q.y * flip, q.z + 15), 2)
    # The bridge.
    for z, long_, wide, tall in ((221, 112, 150, 36), (259, 100, 142, 36), (299, 78, 166, 40)):
        w.box("bone", "armor", (long_, wide, tall), move(20, 0, z), (0.98, 0.99), cut=1.6, sides="calm")
        w.box("bone", "steel", (long_ + 14, wide + 12, 3.5), move(22, 0, z + tall / 2), cut=0.8)
        panes = int(wide // 24)
        for i in range(panes):
            y = (i - (panes - 1) / 2) * 24
            w.box("bone", "machine", (3, 17, 13), move(20 + long_ / 2, y, z + 5) @ turn(-1, "Y"), cut=0.4)
        for flip in (-1, 1):
            for i in range(3):
                w.box("bone", "machine", (14, 3, 12), move((i - 1) * 26 + 20, flip * wide / 2, z + 5), cut=0.4)
    w.armor("red", (34, 40, 84), move(-8, 0, 356), (0.8, 0.8), holes=0)
    w.box("red", "hazard", (30, 36, 14), move(-8, 0, 392), cut=1)
    w.truss("bone", (40, 0, 320), (40, 0, 410), 14, 18, 3)
    w.block((100, 146, 80), move(20, 0, 240))
    w.block((72, 162, 50), move(26, 0, 303))
    w.block((34, 40, 80), move(-8, 0, 360))
    for k in range(6):
        t = (k + 0.5) / 6
        p, high = side(t, 1), side(t, 1).z
        w.block((long / 6 + 6, max(p.y * 2, 20), high), move(-long / 2 + long * t + (22 if k == 5 else 0), 0, high / 2))
    w.base = Matrix()
    for x, y in ((-150, 130), (190, -170), (-60, 190), (90, -230)):
        w.spot(x, y)
    w.center(28, -61)
    return w


def crane_yard():
    """A tower crane with a wreck on its hook, over its own scrap."""
    w = Wreck("CraneYard", 10)
    w.base = move(-130, -120) @ turn(42)
    high, reach = 470, 350
    w.box("ochre", "concrete", (150, 150, 34), move(0, 0, 12), (0.94, 0.94), cut=3)
    w.block((150, 150, 34), move(0, 0, 12))
    w.truss("ochre", (0, 0, 28), (0, 0, high), 50, 50, 6, "calm")
    w.block((54, 54, high), move(0, 0, high / 2))
    w.truss("ochre", (-130, 0, high + 10), (reach, 0, high + 24), 36, 40, 4.4, "calm")
    w.truss("ochre", (0, 0, high), (0, 0, high + 106), 26, 30, 4, "calm")
    for x, z in ((reach * 0.85, 30), (reach * 0.45, 24), (-122, 18)):
        w.bar("ochre", "steel", (0, 0, high + 104), (x, 0, high + z), 4)
    w.armor("ochre", (44, 38, 48), move(34, -40, high - 14), (0.9, 0.9), holes=0)
    w.box("bone", "machine", (4, 32, 22), move(57, -40, high - 8), cut=0.5)
    for i in range(3):
        w.box("bone", "concrete", (24, 56, 62), move(-122 + i * 27, 0, high - 24), cut=1.6)
    w.block((480, 42, 42), move(110, 0, high + 16))
    # The load: the torso of a mech on its cables.
    hook = reach * 0.72
    for x, y in ((-34, -22), (34, -22), (34, 22), (-34, 22)):
        w.bar("ochre", "steel", (hook, 0, high), (hook + x, y, 300), 2.6)
    load = move(hook, 0, 256) @ turn(24) @ turn(5, "Y")
    w.armor("red", (120, 80, 76), load, (0.84, 0.88))
    w.armor("red", (54, 48, 40), load @ move(-24, 0, 60), (0.78, 0.8), holes=0)
    for side in (-1, 1):
        w.armor("red", (50, 40, 52), load @ move(0, side * 62, 12), (0.8, 0.8))
    w.bar("red", "steel", load @ Vector((20, -60, -10)), load @ Vector((44, -74, -78)), 18, cut=1.5)
    w.block((130, 160, 100), load)
    w.base = Matrix()
    for x, y, t, paint in ((155, -140, 12, "teal"), (170, -80, 4, "red"), (-190, 135, 70, "bone"), (-120, 155, 76, "teal"), (195, 90, 84, "bone")):
        container(w, paint, move(x, y, 26) @ turn(t))
    container(w, "ochre", move(163, -112, 77) @ turn(8))
    container(w, "red", move(-156, 143, 77) @ turn(68))
    container(w, "bone", move(161, -118, 128) @ turn(-3))
    for x, y in ((60, 60), (150, 170), (-60, 180), (60, -200)):
        w.spot(x, y)
    return w


def smelter():
    """A blast furnace with its stoves, pipes and the ramp that fed it."""
    w = Wreck("Smelter", 11)
    body = [(92, 0), (92, 70), (104, 90), (84, 210), (66, 300), (66, 330), (40, 372), (40, 410)]
    w.tube("red", "armor", body[:4], panels=10, faces=5)
    w.tube("red", "old", body[3:], panels=8, faces=5, caps="machine")
    for z in (70, 90, 210, 300):
        r = next(r for r, h in body if h == z)
        w.tube("red", "steel", [(r, z - 6), (r + 9, z - 4), (r + 9, z + 4), (r, z + 6)], panels=10, faces=5)
    w.block((206, 206, 210), move(0, 0, 105), "Cylinder")
    w.block((150, 150, 210), move(0, 0, 305), "Cylinder")
    for z in (120, 212, 302):  # galleries
        r = {120: 100, 212: 86, 302: 68}[z]
        w.tube("ochre", "steel", [(r, z), (r + 26, z), (r + 26, z + 4), (r, z + 4)], panels=10, faces=4)
        for i in range(20):
            a, b = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
            p, q = ((math.cos(v) * (r + 25), math.sin(v) * (r + 25)) for v in (a, b))
            w.bar("ochre", "calm", (*p, z + 4), (*p, z + 20), 2)
            w.bar("ochre", "calm", (*p, z + 20), (*q, z + 20), 2)
    w.tube("red", "rust", [(116, 40), (124, 46), (124, 58), (116, 64)], panels=10, faces=5)
    for i in range(10):
        a = 2 * math.pi * i / 10
        w.pipe("red", "rust", (math.cos(a) * 120, math.sin(a) * 120, 52), (math.cos(a) * 92, math.sin(a) * 92, 34), 9, 2, 5)
    # Four pipes rise from its throat and meet in the downcomer.
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        w.pipe("red", "plain", (x * 34, y * 34, 352), (x * 58, y * 58, 470), 14)
        w.pipe("red", "plain", (x * 58, y * 58, 470), (0, 0, 520), 14)
    w.pipe("red", "plain", (0, 0, 520), (-195, 113, 250), 20, 3, 5, flange=90)
    w.tube("bone", "armor", [(48, 0), (48, 80), (48, 160), (48, 230), (30, 262), (20, 262)], move(-205, 118), 6, 5, caps="steel")
    w.block((96, 96, 262), move(-205, 118, 131), "Cylinder")
    for i, high in enumerate((290, 290, 230)):  # the stoves
        x, y = -190 + i * 96, -195
        w.tube("bone", "armor", [(40, 72 * k) for k in range(high // 72 + 1)] + [(40, high), (34, high + 18), (18, high + 30)], move(x, y), 5, 5, caps="steel")
        for z in (72, 216):
            w.tube("bone", "steel", [(40, z - 4), (45, z - 3), (45, z + 3), (40, z + 4)], move(x, y), 5, 5)
        w.block((82, 82, high + 20), move(x, y, high / 2 + 10), "Cylinder")
        w.pipe("red", "plain", (x, y + 38, 96), (x * 0.4, -92, 96), 13, flange=60)
    # The skip bridge.
    w.truss("ochre", (262, 60, 0), (52, 12, 372), 44, 46, 5.5, "calm")
    w.block((40, 44, 420), along((262, 60, 0), (52, 12, 372)) @ move(0, 0, 210))
    w.truss("ochre", (165, 38, -4), (165, 38, 168), 30, 34, 4.4, "calm")
    w.block((34, 34, 170), move(165, 38, 85))
    w.box("ochre", "hazard", (40, 40, 34), along((262, 60, 0), (52, 12, 372)) @ move(-26, 0, 160), cut=1.5)
    for x, y in ((180, -150), (100, 190), (-90, 10), (-120, 220)):
        w.spot(x, y)
    w.center(-26, -20)
    return w


def radar_dish():
    """A giant dish that came off its mount and leans on the ground."""
    w = Wreck("RadarDish", 12)
    # The mount: a drum on four legs, with one fork still up.
    mount = move(-120, 40)
    for a in range(4):
        x, y = math.cos(math.pi / 4 + a * math.pi / 2), math.sin(math.pi / 4 + a * math.pi / 2)
        w.bar("bone", "wall", mount @ Vector((x * 122, y * 122, -8)), mount @ Vector((x * 56, y * 56, 128)), 32, cut=3)
        w.block((34, 34, 150), mount @ move(x * 92, y * 92, 62) @ turn(45 + a * 90) @ turn(-26, "Y"))
    w.tube("bone", "armor", [(84, 112), (84, 176)], mount, 8, 5, caps="steel")
    w.tube("bone", "steel", [(84, 170), (98, 174), (98, 190), (84, 194)], mount, 8, 5, caps="machine")
    w.block((180, 180, 82), mount @ move(0, 0, 150), "Cylinder")
    w.armor("bone", (56, 40, 170), mount @ move(0, 66, 268), (0.7, 0.8))
    w.block((56, 40, 170), mount @ move(0, 66, 268))
    w.armor("bone", (60, 42, 70), mount @ move(4, -66, 216) @ turn(14, "X"), (0.8, 0.8))
    w.tube("bone", "machine", [(26, -30), (26, 30)], mount @ move(0, 66, 332) @ turn(90, "X"), 4, 5, caps="steel")
    w.block((60, 42, 70), mount @ move(4, -66, 216))
    # The dish: petals of a bowl, some gone, on its ribs.
    radius, depth = 215, 74
    dish = move(118, -40, 150) @ turn(-28) @ turn(62, "Y")
    rows = 7
    bowl = lambda a, k, off=0.0: Vector((math.cos(a) * radius * k / rows, math.sin(a) * radius * k / rows, depth * (k / rows) ** 2 - off))
    for s in range(20):
        lost = [k for k in range(rows) if (s in (3, 4) and k > 2) or (s == 12 and k > 4) or (s in (5, 11) and k == 6)]
        grid = [[bowl(2 * math.pi * (s + i / 3) / 20, 0.6 + k * (rows - 0.6) / rows) for k in range(rows + 1)] for i in range(4)]
        grid = [[dish @ p for p in row] for row in grid]
        w.surface("bone", "armor", grid[::-1], (3, 3), lambda i, k, lost=lost: k not in lost, "old")
        a = 2 * math.pi * s / 20
        points = [dish @ bowl(a, k, 7) for k in range(1, rows + 1)]
        for p, q in zip(points, points[1:]):
            w.bar("red", "steel", p, q, 7, 5)
        for k in (3, 5, 7):
            w.bar("red", "steel", dish @ bowl(a, k, 7), dish @ bowl(a + math.pi / 10, k, 7), 6, 5)
    for a in (0.5, 2.6, 4.7):
        w.bar("red", "calm", dish @ bowl(a, 5), dish @ Vector((0, 0, 196)), 7)
    w.tube("ochre", "hazard", [(20, 176), (26, 186), (26, 214), (14, 226)], dish, 4, 5, caps="steel")
    w.tube("bone", "machine", [(42, -58), (52, -20), (44, 2)], dish, 6, 5, caps="steel")
    for s in range(10):
        a = 2 * math.pi * (s + 0.5) / 10
        if s != 2:
            slope = math.degrees(math.atan2(depth * 0.95, radius * 0.6))
            w.block((radius * 0.72, 2 * math.pi * radius * 0.64 / 10 + 4, 10), dish @ turn(math.degrees(a)) @ move(radius * 0.63, 0, depth * 0.42 - 6) @ turn(-slope * 0.85, "Y"))
    w.block((150, 150, 26), dish @ move(0, 0, -6), "Cylinder")
    for x, y in ((-120, 40), (60, 190), (-60, -190), (-250, -60)):
        w.spot(x, y)
    return w


def limb(w, paint, frame, sizes, joints="ochre"):
    """A leg or an arm as armored pieces on ball joints. sizes: (length, width, depth, taper) from the body outward."""
    z = 0.0
    for index, (long, wide, deep, narrow) in enumerate(sizes):
        w.tube(paint, "machine", [(wide * 0.36, -deep * 0.62), (wide * 0.42, -deep * 0.5), (wide * 0.42, deep * 0.5), (wide * 0.36, deep * 0.62)], frame @ move(0, 0, z) @ turn(90, "X"), 5, 5, caps="steel")
        w.tube(joints, "hazard" if index else "steel", [(wide * 0.2, -deep * 0.68), (wide * 0.2, deep * 0.68)], frame @ move(0, 0, z) @ turn(90, "X"), 4, 4, caps="steel")
        body = frame @ move(0, 0, z + long * 0.52)
        w.armor(paint, (wide, deep, long * 0.78), body, (narrow, narrow), thick=0.07)
        w.block((wide, deep, long * 0.9), body)
        for side in (-1, 1):  # pistons beside the joint
            w.pipe(paint, "steel", frame @ Vector((wide * 0.34 * side, -deep * 0.56, z + long * 0.1)), frame @ Vector((wide * 0.3 * side, -deep * 0.5, z + long * 0.5)), wide * 0.07, 2, 5)
        z += long
    return frame @ move(0, 0, z)


def hand(w, paint, frame, size):
    """A fist that lies open: a palm, four fingers and a thumb."""
    w.armor(paint, (size, size * 0.62, size * 0.7), frame @ move(0, 0, size * 0.35), (1.05, 0.9), thick=0.08, holes=0)
    w.block((size, size * 0.62, size * 0.8), frame @ move(0, 0, size * 0.38))
    for i in range(4):
        at = frame @ move((i - 1.5) * size * 0.27, 0, size * 0.72) @ turn(-9 * (i - 1.5), "Y")
        for k, bend in enumerate((22, 30, 26)):
            at = at @ turn(bend + i * 4, "X")
            long = size * (0.34 - k * 0.05)
            w.box(paint, "armor", (size * 0.2, size * 0.24, long * 0.86), at @ move(0, 0, long / 2), (0.9, 0.9), cut=size * 0.02, sides="plain")
            w.tube(paint, "steel", [(size * 0.1, -size * 0.12), (size * 0.1, size * 0.12)], at @ turn(90, "Y"), 3, 4, caps="steel")
            at = at @ move(0, 0, long)
    thumb = frame @ move(size * 0.56, 0, size * 0.2) @ turn(46, "Y") @ turn(18, "X")
    for k in range(2):
        w.box(paint, "armor", (size * 0.22, size * 0.24, size * 0.3), thumb @ move(0, 0, size * 0.15), (0.9, 0.9), cut=size * 0.02, sides="plain")
        thumb = thumb @ move(0, 0, size * 0.32) @ turn(-24, "Y")


def robot_wreck():
    """A mech three times our size that sat down for good, with one arm torn off."""
    w = Wreck("RobotWreck", 13)
    w.base = move(-40, -10) @ turn(-35)
    w.armor("teal", (130, 170, 84), move(-40, 0, 46), (0.9, 0.86))
    w.block((130, 170, 84), move(-40, 0, 46))
    lean = move(-52, 0, 92) @ turn(-9, "Y")
    w.tube("teal", "machine", [(44, -10), (38, 34)], lean, 5, 5)
    w.armor("teal", (150, 206, 130), lean @ move(0, 0, 96), (1.0, 1.08), thick=0.055)
    w.armor("bone", (40, 120, 84), lean @ move(80, 0, 96), (0.8, 0.8), holes=0)
    w.box("ochre", "hazard", (12, 74, 26), lean @ move(104, 0, 62), cut=1.5)
    w.armor("teal", (90, 150, 80), lean @ move(-86, 0, 110), (0.8, 0.86))
    for y in (-46, 0, 46):
        w.pipe("red", "rust", lean @ Vector((-116, y, 126)), lean @ Vector((-140, y, 206)), 14, 3, 5)
    w.block((190, 214, 140), lean @ move(-20, 0, 96))
    head = lean @ move(28, 0, 186) @ turn(26, "Y") @ turn(16)
    w.armor("teal", (78, 84, 62), head @ move(0, 0, 14), (0.76, 0.74), holes=0)
    w.box("bone", "machine", (8, 62, 16), head @ move(38, 0, 12), cut=1)
    w.box("ochre", "calm", (60, 16, 26), head @ move(0, 0, 52), (0.7, 0.6), cut=1.5)
    w.block((80, 86, 76), head @ move(0, 0, 18))
    for side in (-1, 1):
        w.armor("teal", (104, 84, 88), lean @ move(0, side * 146, 136) @ turn(-side * 8, "X"), (0.74, 0.7))
        w.block((104, 84, 88), lean @ move(0, side * 146, 136))
    arm = limb(w, "teal", lean @ move(10, -152, 96) @ turn(152, "Y") @ turn(90), ((92, 58, 60, 0.9), (104, 66, 64, 1.15)))
    hand(w, "teal", arm, 66)
    for side in (-1, 1):  # torn cables where the other arm was, and the legs out in front
        spread = side * 17
        end = limb(w, "teal", move(18, side * 66, 46) @ turn(spread) @ turn(74 if side < 0 else 86, "Y") @ turn(90), ((118, 72, 74, 0.9), (124, 84, 80, 0.8)))
        w.armor("teal", (92, 116, 40), end @ move(0, -34, 10) @ turn(80, "X"), (0.9, 0.8), holes=0)
        w.block((92, 60, 116), end @ move(0, -20, 14))
    for i in range(6):
        p = lean @ Vector((-12 + i * 7, 172, 110 - i % 3 * 6))
        w.bar("red", "rust", p, p + Vector((w.random.uniform(-14, 14), w.random.uniform(8, 20), w.random.uniform(-60, -34))), 5)
    # The arm that came off.
    off = limb(w, "teal", move(60, 235, 34) @ turn(-20) @ turn(92, "Y"), ((104, 66, 64, 1.12),))
    hand(w, "teal", off, 66)
    w.base = Matrix()
    for x, y in ((180, 60), (-210, 120), (60, -230), (-205, -145)):
        w.spot(x, y)
    return w


def wagon(w, paint, frame, kind):
    """A freight wagon or, for kind "engine", a locomotive. 170 studs long, wheels down."""
    w.box(paint, "steel", (168, 46, 13), frame @ move(0, 0, 28), cut=1.4)
    for x in (-54, 54):
        w.box(paint, "machine", (52, 40, 15), frame @ move(x, 0, 15), cut=1.2)
        for wheel in (-16, 16):
            for side in (-1, 1):
                w.tube(paint, "steel", [(12, -4), (14, -3), (14, 1), (12, 4)], frame @ move(x + wheel, side * 23, 12) @ turn(90 * side, "X"), 4, 5, caps="steel")
    for x in (-88, 88):
        w.box(paint, "steel", (12, 12, 10), frame @ move(x, 0, 27), cut=1)
    if kind == "engine":
        w.armor(paint, (120, 50, 60), frame @ move(-20, 0, 66), (1, 0.86), holes=0.02)
        w.armor(paint, (46, 54, 76), frame @ move(58, 0, 74), (0.86, 0.88), holes=0)
        w.box("bone", "machine", (4, 42, 18), frame @ move(79, 0, 90) @ turn(-5, "Y"), cut=0.6)
        w.box("ochre", "hazard", (6, 52, 22), frame @ move(83, 0, 44), cut=1)
        for x in (-50, -14):
            w.tube(paint, "machine", [(15, 94), (15, 104)], frame @ move(x), 4, 5, caps="steel")
    elif kind == "tank":
        w.tube(paint, "armor", [(28, -78), (28, -26), (28, 26), (28, 78)], frame @ move(0, 0, 62) @ turn(90, "Y"), 5, 5)
        for side in (-1, 1):
            w.tube(paint, "plain", [(28, 0), (22, 8), (8, 11)], frame @ move(side * 78, 0, 62) @ turn(90 * side, "Y"), 5, 5, caps="steel")
        w.tube(paint, "steel", [(11, 86), (11, 97)], frame, 3, 5, caps="steel")
    else:
        for side in (-1, 1):
            w.box(paint, "ribbed", (160, 5, 52), frame @ move(0, side * 24, 60), cut=0.8)
            for x in range(-3, 4):
                w.box(paint, "steel", (5, 5, 54), frame @ move(x * 26, side * 28, 60), cut=0.6)
        for x in (-80, 80):
            w.box(paint, "doors", (5, 48, 52), frame @ move(x, 0, 60) @ turn(0), cut=0.8)
        w.box(paint, "rust", (152, 44, 26), frame @ move(0, 0, 50), (0.9, 0.6), cut=2)
    w.block((176, 56, 92), frame @ move(0, 0, 47))


def train_wreck():
    """A freight train that jumped its rails and folded up, with a stub of the bridge it fell from."""
    w = Wreck("TrainWreck", 14)
    # Two pillars of the bridge with the end of its deck.
    for x in (-230, -110):
        w.box("bone", "wall", (44, 100, 190), move(x, -190, 90), (0.8, 0.86), cut=3)
        w.box("bone", "concrete", (62, 124, 24), move(x, -190, 192), cut=2)
        w.block((44, 100, 208), move(x, -190, 100))
    for side in (-1, 1):
        w.truss("red", (-290, -190 + side * 42, 222), (-20, -190 + side * 42, 222), 40, 44, 6)
    w.box("bone", "wall", (268, 74, 10), move(-156, -190, 208), cut=1)
    w.block((280, 124, 48), move(-156, -190, 226))
    # The train, from the wagon that still hangs off the bridge to the engine.
    wagon(w, "teal", move(34, -182, 122) @ turn(4) @ turn(52, "Y"), "open")
    wagon(w, "red", move(150, -96, -2) @ turn(66) @ turn(-7, "X"), "tank")
    wagon(w, "bone", move(112, 62, 30) @ turn(150) @ turn(78, "X"), "open")
    wagon(w, "ochre", move(-46, 84, -4) @ turn(204) @ turn(5, "X"), "tank")
    wagon(w, "teal", move(-190, 32, -4) @ turn(152), "open")
    wagon(w, "ochre", move(-120, 204, 6) @ turn(14) @ turn(17, "X"), "engine")
    for x0, y0, x1, y1 in ((20, 240, 250, 190), (30, 262, 258, 212)):
        w.bar("red", "rust", (x0, y0, 5), ((x0 + x1) / 2, (y0 + y1) / 2 + 8, 14), 5, 8)
        w.bar("red", "rust", ((x0 + x1) / 2, (y0 + y1) / 2 + 8, 14), (x1, y1, 46), 5, 8)
    for x, y in ((0, -40), (150, 60), (30, 170), (-240, -90)):
        w.spot(x, y)
    w.center(-57, -63)
    return w


# --- what stands in the same place in every match -----------------------------------------------------------------------


def fallen_giant():
    """The wreck in the middle: a mech ten times our size that fell across the gully. Its chest is a tunnel."""
    w = Wreck("FallenGiant", 20)
    # Its length runs along X with the head at +X. The arena turns it, and the ground is 92 studs lower at its middle.
    scale = 1.55
    w.base = turn(90) @ move(0, 0, -92) @ Matrix.Scale(scale, 4)
    z = 168
    for i in range(5):  # hoops of ribs over the gully, tall enough to walk through
        x, r = -210 + i * 108, 150 - 1.92 * (i * 2 - 5) ** 2
        angles = [math.radians(-32 + k * 16.3) for k in range(16)]
        on = lambda a, r_, x=x: Vector((x, math.cos(a) * r_ * 1.08, z - 70 + math.sin(a) * r_))
        for k, (a0, a1) in enumerate(zip(angles, angles[1:])):
            middle = (a0 + a1) / 2
            w.bar("slate", "steel", on(a0, r), on(a1, r), 20, 15, cut=1.6)
            w.block((20, 15, (on(a1, r) - on(a0, r)).length + 4), along(on(a0, r), on(a1, r)) @ move(0, 0, (on(a1, r) - on(a0, r)).length / 2))
            if k in (4, 6, 8, 10):  # a clamp with bolts on each hoop
                w.box("ochre", "hazard", (28, 26, 8), Matrix.Translation(on(middle, r + 9)) @ turn(math.degrees(middle) - 90, "X"), cut=1.4)
            shown = k in (4, 5, 6, 7, 8, 9) or (k in (3, 10, 11) and (i * 7 + k) % 4)
            if i < 4 and shown:
                plate = Matrix.Translation(on(middle, r + 14) + Vector((54, 0, 0))) @ turn(math.degrees(middle) - 90, "X")
                w.box("sage", "armor", (101, 46, 13), plate, (0.95, 0.93), cut=2.6, sides="plain")
                w.box("slate", "machine", (96, 40, 8), plate @ move(0, 0, -9), cut=0.0)
                w.block((101, 46, 18), plate)
    # The spine lies on a beam from the hips to the shoulders, which stands on the hoops.
    for x in (-137, 133):
        w.box("slate", "steel", (270, 34, 26), move(x, 0, z + 80), cut=2)
    for i in range(5):
        x, r = -210 + i * 108, 150 - 1.92 * (i * 2 - 5) ** 2
        w.box("slate", "machine", (30, 48, 154 - r), move(x, 0, z + 2 + r / 2), cut=1.6)
    for i in range(17):
        x = -235 + i * 29.5
        w.box("slate", "machine", (25, 62, 26), move(x, 0, z + 97), (0.8, 0.62), cut=2)
        w.box("sage", "calm", (13, 26, 22), move(x, 0, z + 114), (0.5, 0.6), (-4, 0), cut=1.6)
    w.block((540, 60, 52), move(-2, 0, z + 92))
    for side in (-1, 1):  # shoulders and hips
        w.armor("sage", (170, 150, 150), move(262, side * 196, z + 18), (0.72, 0.7), cut=2.4)
        w.armor("sage", (138, 112, 40), move(262, side * 210, z + 104), (0.74, 0.66), cut=2.4)
        w.block((160, 145, 150), move(262, side * 196, z + 18))
        w.tube("slate", "machine", [(48, -36), (58, -30), (58, 30), (48, 36)], move(262, side * 128, z + 8) @ turn(90, "X"), 8, 5, caps="steel")
        w.tube("slate", "machine", [(42, -32), (50, -26), (50, 26), (42, 32)], move(-262, side * 100, z - 26) @ turn(90, "X"), 8, 5, caps="steel")
        w.box("ochre", "hazard", (120, 8, 34), move(262, side * 274, z - 8) @ turn(-side * 9, "X"), cut=2)
    w.armor("slate", (90, 250, 70), move(262, 0, z + 50), (0.85, 0.9), cut=2.4)
    w.block((90, 250, 80), move(262, 0, z + 50))
    w.armor("sage", (110, 250, 96), move(-268, 0, z), (0.8, 0.8), cut=2.4)
    w.box("slate", "machine", (76, 120, 30), move(-268, 0, z + 56), (0.7, 0.7), cut=2.4)
    w.block((110, 250, 100), move(-268, 0, z))
    # The head lies face down at the far bank.
    w.tube("slate", "machine", [(46, 0), (40, 20), (44, 40), (38, 60), (42, 92)], move(296, 0, z + 30) @ turn(98.5, "Y"), 7, 5)
    head = move(440, 0, z + 44)
    w.armor("sage", (150, 130, 118), head, (0.74, 0.72), cut=2.4, holes=0)
    w.box("sage", "patched", (120, 34, 44), head @ move(12, 0, 72), (0.6, 0.5), cut=2.4)
    w.box("sage", "vents", (34, 96, 62), head @ move(68, 0, -30), (0.7, 0.8), cut=2.4)
    w.box("red", "rust", (6, 78, 16), head @ move(86, 0, 0), cut=1)
    for side in (-1, 1):
        w.box("sage", "armor", (74, 22, 74), head @ move(-10, side * 72, 2), (0.7, 0.8), cut=2.4)
        w.box("sage", "calm", (18, 14, 90), head @ move(-40, side * 80, 78), (0.3, 0.3), (-26, side * 12), cut=1.4)
        w.tube("ochre", "steel", [(17, -6), (20, -3), (20, 3), (15, 7)], head @ move(-6, side * 84, 6) @ turn(-90 * side, "X"), 4, 5, caps="machine")
    w.block((170, 170, 130), head)
    # The legs go up the south bank, and the arms lie along the north one.
    for side, bend in ((-1, 12), (1, 2)):
        hip = move(-262, side * 118, z + 6) @ turn(bend) @ turn(-90, "Y") @ turn(90)
        end = limb(w, "sage", hip, ((150, 88, 92, 0.9), (170, 104, 100, 0.8)))
        w.armor("sage", (112, 150, 62), end @ move(0, -30, 24) @ turn(74, "X"), (0.88, 0.78), cut=2)
        w.block((112, 80, 150), end @ move(0, -20, 24))
    for side in (-1, 1):
        x = 330 if side < 0 else 372
        shoulder = move(x - 60, side * 262, z - 30) @ turn(-side * 7) @ turn(90 if side < 0 else 96, "Y") @ turn(90)
        end = limb(w, "sage", shoulder, ((120, 78, 80, 0.92), (140, 96, 92, 1.12)))
        hand(w, "sage", end, 100)
    w.base = Matrix()
    return w


def plate_wall():
    """Armor of something huge, standing on its edge on two props."""
    w = Wreck("PlateWall", 21)
    for i, high in enumerate((150, 124, 160, 132)):
        x = (i - 1.5) * 42
        w.box("sage", "armor", (39, 13, high), move(x, 0, high / 2 - 8) @ turn(3, "X"), (0.95, 0.8), cut=1.8, sides="plain")
        w.box("slate", "steel", (8, 14, high * 0.86), move(x - 12, 10, high * 0.43 - 8) @ turn(3, "X"), (1, 0.7), cut=1)
        w.block((42, 20, high), move(x, 3, high / 2 - 8))
    for z in (38, 96):
        w.box("slate", "steel", (158, 9, 12), move(0, 11 - z * 0.05, z), cut=1)
    for side in (-1, 1):
        w.bar("slate", "steel", (side * 44, 8, 100), (side * 50, 62, -8), 11, cut=1)
        w.box("slate", "rust", (26, 26, 8), move(side * 50, 60, 1), cut=1)
    return w


def giant_pipe():
    w = Wreck("GiantPipe", 22)
    lying = move(0, 0, 66) @ turn(90, "Y")
    gone = lambda a, j: not (j == 3 and 2.2 < a < 3.6)
    w.tube("bone", "old", [(78, -72), (78, -36), (78, 0), (78, 36), (78, 72)], lying, 9, 5, keep=gone)
    w.tube("bone", "rust", [(71, -72), (71, -36), (71, 0), (71, 36), (71, 72)], lying, 9, 5, inside=True, keep=gone)
    for x in (-72, -2, 66):
        w.tube("bone", "steel", [(71, x), (84, x), (84, x + 9), (71, x + 9)], lying, 9, 5)
    for i in range(18):
        a = turn(i * 20)
        w.tube("bone", "steel", [(3.4, 0), (3.4, 3)], lying @ a @ move(78, 0, 75), 2, 3, caps="steel")
    count = 10  # a ring of boxes, open at the ends, so a small mech can stand in it
    for i in range(count):
        w.block((9, 2 * math.pi * 75 / count + 3, 144), lying @ turn(i * 360 / count) @ move(75))
    return w


def mine_wheels():
    """Wheels of a mining truck that lean on each other."""
    w = Wreck("MineWheels", 23)
    for x, lean, face in ((-66, 7, 1), (66, -6, -1)):
        wheel = move(x, 0, 68) @ turn(90 + lean, "X")
        w.tube("ochre", "machine", [(46, 24), (66, 27), (78, 18), (78, -18), (66, -27), (46, -24)][::-1], wheel, 10, 5)
        for i in range(24):
            for side in (-1, 1):
                w.box("ochre", "steel", (9, 12, 21), wheel @ turn(i * 15 + side * 3.7) @ move(80, 0, side * 10) @ turn(side * 22, "X"), cut=1)
        w.tube("ochre", "armor", [(47, -16), (47, 16)], wheel, 5, 6, caps="calm")
        w.tube("ochre", "steel", [(22, -26), (24, -22), (24, 22), (22, 26)], wheel, 4, 6, caps="machine")
        for i in range(10):
            for side in (-1, 1):
                w.tube("ochre", "steel", [(3.2, 0), (3.2, 4)], wheel @ turn(i * 36) @ move(35, 0, 16 * side) @ turn(0 if side > 0 else 180, "X"), 2, 3, caps="steel")
        w.block((166, 166, 48), wheel, "Cylinder")
    return w


def fallen_tower():
    """A girder tower on its side, with some of its sheets still on."""
    w = Wreck("FallenTower", 24)
    w.truss("red", (-82, 0, 42), (82, 0, 48), 84, 55, 7, "calm")
    for x, side, z, high, paint in (
        (-56, -1, 58, 96, "teal"), (-8, -1, 46, 78, "bone"), (52, -1, 62, 104, "teal"),
        (-50, 1, 50, 92, "bone"), (2, 1, 55, 100, "teal"), (54, 1, 45, 84, "bone"),
    ):
        w.box(paint, "ribbed" if paint == "bone" else "corrugated", (52, 6, high), move(x, side * 47, z) @ turn(3, "Y"), (0.98, 1), cut=0.8)
    w.box("bone", "ribbed", (72, 78, 6), move(20, 0, 96) @ turn(4, "Y"), cut=0.8)
    w.block((168, 90, 92), move(0, 0, 45) @ turn(-2, "Y"))
    return w


def blast_wall():
    """One side of the walls that come up around a lift (src/server/BlastWalls.luau), like the blast deflectors that rise
    out of the deck of an aircraft carrier. Its top edge is the origin, and it faces -Y. Six panels of 60 studs side by side.
    Most of it stays in the ground for a mech of normal size, so the lower half has larger plates."""
    w = Wreck("BlastWall", 25)
    w.box("slate", "machine", (360, 7, 340), move(0, 0, -174), cut=0.0)
    rows = [(-16, 50), (-68, 50), (-120, 50), (-172, 82), (-256, 84)]  # top edge and height
    for i in range(6):
        x = (i - 2.5) * 60
        for side in (-1, 1):
            back = turn(0 if side < 0 else 180)
            for k, (top, tall) in enumerate(rows):
                kind = "armor" if side < 0 and k < 3 else "calm"
                w.box("slate", kind, (51, 4, tall - 2), back @ move(x, -3.2, top - tall / 2), (1, 1), cut=1.2, sides="plain")
            w.box("ochre", "hazard", (58, 5, 13), back @ move(x, -3.4, -7.5), cut=1.0)
    for i in range(7):  # guide rails between the panels, with a cap
        x = (i - 3) * 60 * 0.985
        w.box("slate", "steel", (7, 11, 345), move(x, 0, -172.5), cut=0.8)
        w.box("ochre", "steel", (10, 13, 10), move(x, 0, -5), (0.8, 0.8), cut=1.0)
    w.block((360, 10, 345), move(0, 0, -172.5))
    return w


def boulders():
    """Six rocks. They have no picture of their own: they take the rock of the cliffs."""
    from mathutils import noise

    made = []
    for k in range(6):
        pick = random.Random(40 + k)
        ball = bmesh.new()
        bmesh.ops.create_icosphere(ball, subdivisions=4, radius=1)
        cuts = [(Vector((pick.gauss(0, 1), pick.gauss(0, 1), pick.gauss(0, 0.8))).normalized(), pick.uniform(0.6, 0.9)) for _ in range(15)]
        for v in ball.verts:
            for way, far in cuts:
                over = v.co.dot(way) - far
                if over > 0:
                    v.co -= way * over
            v.co += v.co.normalized() * (noise.noise(v.co * 2.2 + Vector((k * 7.3, 0, 0))) * 0.1 + noise.noise(v.co * 6) * 0.035)
            v.co *= 50
        mesh = bpy.data.meshes.new(f"Boulder{k + 1}")
        ball.to_mesh(mesh)
        ball.free()
        mesh.uv_layers.new(name="UVMap")
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(34))
        made.append(bpy.data.objects.new(mesh.name, mesh))
        bpy.context.scene.collection.objects.link(made[-1])
    return made


MODULES = {
    f.__name__: f
    for f in (
        container_yard, cooling_tower, tank_farm, crushed_cars, bucket_wheel, tower_block, ship_hull, crane_yard, smelter,
        radar_dish, robot_wreck, train_wreck,
    )
}
FIXED = {f.__name__: f for f in (fallen_giant, plate_wall, giant_pipe, mine_wheels, fallen_tower)}
WALL = {blast_wall.__name__: blast_wall}


# The ground is level in a circle of this radius around the middle of a module.
LEVEL = 285


def reach(wreck):
    """How far from the middle a module stands on the ground or has a place for Scrap."""
    far = [Vector(p).xy.length for p in wreck.spots]
    for box in wreck.solid:
        x, y, z = (v / 2 for v in box["size"])
        round_ = box["shape"] == "Cylinder"
        sides = [turn(a) @ Vector((x, 0, 0)) for a in range(0, 360, 15)] if round_ else [Vector((i * x, j * y, 0)) for i in (-1, 1) for j in (-1, 1)]
        corners = [box["frame"] @ (p + Vector((0, 0, k * z))) for p in sides for k in (-1, 1)]
        low = min(p.z for p in corners)
        if low < 14:
            far += [p.xy.length for p in corners if p.z < low + 4]
    return max(far)


# --- out of Blender ---------------------------------------------------------------------------------------------------

# Roblox takes at most 20,000 triangles in one mesh, and a part of at most 2,048 studs.
MOST, LONGEST = 19000, 2000
# The arena is designed on a map of 6,400 studs across and stands in the game this many times as large.
GROW = 2.5


def flat(v):
    """From Blender's axes to Roblox's, where y is up."""
    return (v[0], v[2], -v[1])


def triangles(thing):
    """The corners of a finished object: places, normals, places on the sheet, and three corners for each triangle."""
    bpy.context.view_layer.update()
    mesh = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mesh.calc_loop_triangles()
    uv = mesh.uv_layers.active.data
    corners, list_ = {}, []
    for t in mesh.loop_triangles:
        three = []
        for corner in t.loops:
            p = flat(mesh.vertices[mesh.loops[corner].vertex_index].co)
            n = flat(mesh.corner_normals[corner].vector)
            key = tuple(round(v, 3) for v in p) + tuple(round(v, 2) for v in n) + tuple(round(v, 5) for v in uv[corner].uv)
            three.append(corners.setdefault(key, len(corners)))
        if len(set(three)) == 3:
            list_.append(three)
    keys = list(corners)
    return [k[:3] for k in keys], [k[3:6] for k in keys], [k[6:8] for k in keys], list_


def pieces(wreck, grow):
    """The meshes of a wreck, as (name, paint, places, normals, uvs, triangles), `grow` times as large. A paint with too
    many triangles gets several, and so does one that is too long for a part."""
    for paint, things in wreck.objects().items():
        places, normals, uvs, list_ = [], [], [], []
        for thing in things:
            p, n, u, t = triangles(thing)
            list_ += [[len(places) + i for i in three] for three in t]
            places, normals, uvs = places + [tuple(v * grow for v in q) for q in p], normals + n, uvs + u
        parts = [list_]
        while any(len(part) > MOST or max(sides(places, part)) > LONGEST for part in parts):
            parts = [half for part in parts for half in halves(places, part)]
        for k, mine in enumerate(parts):
            used = {i: m for m, i in enumerate(dict.fromkeys(i for three in mine for i in three))}
            pick = lambda values: [values[i] for i in used]
            name = f"{wreck.name}_{paint}" + (str(k + 1) if len(parts) > 1 else "")
            yield name, paint, pick(places), pick(normals), pick(uvs), [[used[i] for i in three] for three in mine]


def sides(places, part):
    """How long the box around some triangles is along each axis."""
    used = {i for three in part for i in three}
    return [max(places[i][k] for i in used) - min(places[i][k] for i in used) for k in range(3)]


def halves(places, part):
    """Cuts some triangles in two across their longest side, if they are too many or too long for one mesh."""
    long_ = sides(places, part)
    if len(part) <= MOST and max(long_) <= LONGEST:
        return [part]
    k = long_.index(max(long_))
    ordered = sorted(part, key=lambda three: sum(places[i][k] for i in three))
    return [ordered[: len(part) // 2], ordered[len(part) // 2 :]]


def frame(matrix):
    """A place and a turn for CFrame.new: x, y, z and the nine numbers of its rotation."""
    axes = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    turned = axes @ matrix.to_3x3().normalized() @ axes.transposed()
    return [round(v, 4) for v in (*flat(matrix.translation), *turned[0], *turned[1], *turned[2])]


# What a shot hits, for the sound and the sparks. Everything else is metal.
CONCRETE = {"CoolingTower", "TowerBlock"}


def describe(wreck, grow):
    """What Roblox has to know besides the meshes: the solid shapes and the places for Scrap, `grow` times as large."""
    scale = lambda box: box["frame"].to_scale()[0] * grow

    def place(matrix):
        at = frame(matrix)
        return [round(v * grow, 4) for v in at[:3]] + at[3:]
    return {
        "name": wreck.name,
        "material": "Concrete" if wreck.name in CONCRETE else "Metal",
        "solid": [
            {"shape": b["shape"], "size": [round(b["size"][i] * scale(b), 2) for i in (0, 2, 1)], "at": place(b["frame"])}
            for b in wreck.solid
        ],
        "scrap": [[round(v * grow, 1) for v in flat(p)] for p in wreck.spots],
    }


def build():
    """Every model of the arena as (what Roblox has to know, its meshes). Rocks come last and have no solid shapes: they
    collide as they are."""
    for group, wrecks in (("module", MODULES), ("fixed", FIXED), ("wall", WALL)):
        for make in wrecks.values():
            wreck = make()
            if group == "module" and reach(wreck) > LEVEL:
                raise ValueError(f"{wreck.name} reaches {reach(wreck):.0f} studs from its middle, over the edge of the level ground")
            # The walls come up around a lift, and the lifts keep their size.
            grow = 1 if group == "wall" else GROW
            yield {"group": group, **describe(wreck, grow)}, list(pieces(wreck, grow))
    for rock in boulders():
        places, *rest = triangles(rock)
        places = [tuple(v * GROW for v in p) for p in places]
        yield {"group": "rock", "name": rock.name, "material": "Rock", "solid": [], "scrap": []}, [(rock.name, None, places, *rest)]


def save(path, meshes):
    """Writes the meshes of a model into one .glb, for `lune run models`."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for title, _, places, normals, uvs, list_ in meshes:
        mesh = bpy.data.meshes.new(title)
        mesh.from_pydata([(x, -z, y) for x, y, z in places], [], list_)
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", [v for three in list_ for i in three for v in uvs[i]])
        mesh.shade_smooth()
        mesh.normals_split_custom_set_from_vertices([(x, -z, y) for x, y, z in normals])
        thing = bpy.data.objects.new(title, mesh)
        bpy.context.scene.collection.objects.link(thing)
        thing.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_materials="NONE")


def middle(places):
    """The middle of the box around a mesh, which is where Roblox puts the mesh's own middle."""
    return [round((min(axis) + max(axis)) / 2, 3) for axis in zip(*places)]


def main(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    listed = []
    for about, meshes in build():
        size = "small" if about["group"] == "rock" else "large"
        save(os.path.join(folder, "map", size, about["name"] + ".glb"), meshes)
        about["meshes"] = [{"name": m[0], "paint": m[1], "middle": middle(m[2])} for m in meshes]
        listed.append(about)
        print(about["name"], len(meshes), "meshes", sum(len(m[5]) for m in meshes), "triangles", len(about["solid"]), "solid shapes")
    with open(os.path.join(folder, "wrecks.json"), "w", encoding="utf-8") as f:
        json.dump({"paints": PAINT, "models": listed}, f, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
